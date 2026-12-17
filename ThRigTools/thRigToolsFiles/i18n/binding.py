# -*- coding:utf-8 -*-
"""UI 綁定層：bindText / setKeyText / bindCallback / combo-list item 綁定。

核心設計：
  * 每個 (widget, property) 只保留最新一組 (key, params)；重複呼叫 setKeyText
    會覆寫同一條綁定，因此狀態改變時（例如預覽按鈕）只要重新 setKeyText，
    語系切換時就會自動用「當下狀態」重算，不需要另外保存格式化字串。
  * widget 以 weakref 持有，並接上 QObject.destroyed 自動解除。
  * combo / list item 把 key 與 params 存在 Qt item data（高 UserRole 偏移），
    語系切換時依 index 重寫顯示文字，不動 item 的 userData、currentIndex。
"""
import json
import re
import traceback
import weakref

from .service import ThI18n

try:
    from PySide6 import QtWidgets as _QtWidgets
except ImportError:  # pragma: no cover
    try:
        from PySide2 import QtWidgets as _QtWidgets
    except ImportError:
        _QtWidgets = None

#: 存在 item data 裡的角色（避免和既有 UserRole 資料撞到）
ITEM_KEY_ROLE = 0x0100 + 901
ITEM_PARAMS_ROLE = 0x0100 + 902

_PROP_SETTERS = {
    'text': 'setText',
    'title': 'setTitle',
    'toolTip': 'setToolTip',
    'placeholderText': 'setPlaceholderText',
    'windowTitle': 'setWindowTitle',
    'plainText': 'setPlainText',
    'visibleText': 'setText',
}

_TEXT_BINDINGS = {}      # (id(widget), prop) -> record
_CALLBACK_BINDINGS = []  # records
_ITEM_WIDGETS = {}       # id(widget) -> {'ref': weakref, 'widget': ...}
_DESTROY_CONNECTED = set()  # 已接過 destroyed 的 widget id（避免重複 connect）
_CONNECTED_SERVICE = None


def _makeRefF(obj):
    try:
        return weakref.ref(obj)
    except TypeError:
        # 少數非 Python weakref-able 的 wrapper（保險用）
        return lambda _obj=obj: _obj


def _connectDestroyedF(widget, widgetId):
    if widget is None or widgetId in _DESTROY_CONNECTED:
        return
    destroyed = getattr(widget, 'destroyed', None)
    if destroyed is None:
        return
    try:
        destroyed.connect(lambda *_args, _id=widgetId: _dropWidgetBindingsF(_id))
        _DESTROY_CONNECTED.add(widgetId)
    except Exception:
        pass


def _dropWidgetBindingsF(widgetId):
    for item in [k for k in _TEXT_BINDINGS if k[0] == widgetId]:
        _TEXT_BINDINGS.pop(item, None)
    _ITEM_WIDGETS.pop(widgetId, None)
    _DESTROY_CONNECTED.discard(widgetId)
    _CALLBACK_BINDINGS[:] = [
        rec for rec in _CALLBACK_BINDINGS if rec.get('id') != widgetId]


def _dropCallbackIdF(ownerId):
    _CALLBACK_BINDINGS[:] = [
        rec for rec in _CALLBACK_BINDINGS if rec.get('id') != ownerId]


def clearBindingsF():
    """清掉所有綁定（reload／測試用；正常關窗由 destroyed 自動解除）。"""
    global _CONNECTED_SERVICE
    if _CONNECTED_SERVICE is not None:
        try:
            _CONNECTED_SERVICE.languageChanged.disconnect(_onLanguageChangedF)
        except Exception:
            pass
    _TEXT_BINDINGS.clear()
    _CALLBACK_BINDINGS[:] = []
    _ITEM_WIDGETS.clear()
    _DESTROY_CONNECTED.clear()
    _CONNECTED_SERVICE = None


def _ensureConnectedF():
    global _CONNECTED_SERVICE
    inst = ThI18n.instance()
    if _CONNECTED_SERVICE is inst:
        return
    if _CONNECTED_SERVICE is not None:
        try:
            _CONNECTED_SERVICE.languageChanged.disconnect(_onLanguageChangedF)
        except Exception:
            pass
    try:
        inst.languageChanged.connect(_onLanguageChangedF)
    except Exception:
        pass
    _CONNECTED_SERVICE = inst


def _activeServiceF():
    _ensureConnectedF()
    return ThI18n.instance()


def _resolveParamsF(params):
    if not params:
        return {}
    return {k: (v() if callable(v) else v) for k, v in params.items()}


def _setterF(widget, prop):
    methodName = _PROP_SETTERS.get(prop, prop)
    return getattr(widget, methodName, None)


def _applyRecordF(record, widget=None):
    if widget is None:
        widget = record['ref']()
    if widget is None:
        return
    setter = _setterF(widget, record['prop'])
    if setter is None:
        return
    text = ThI18n.instance().tr(record['key'], **_resolveParamsF(record['params']))
    try:
        setter(text)
    except RuntimeError:
        pass


def bindText(widget, key, prop='text', **params):
    """將 widget 的 property 綁到語意 key（立即套用、weakref、destroyed 解除）。"""
    if widget is None:
        return widget
    _ensureConnectedF()
    widgetId = id(widget)
    record = {
        'ref': _makeRefF(widget),
        'prop': prop,
        'key': key,
        'params': dict(params),
        'id': widgetId,
    }
    _TEXT_BINDINGS[(widgetId, prop)] = record
    _connectDestroyedF(widget, widgetId)
    _applyRecordF(record, widget)
    return widget


def setKeyText(widget, key, prop='text', **params):
    """更新 widget property 的 key/params 綁定（同一 widget/property 覆寫）。"""
    return bindText(widget, key, prop=prop, **params)


def _makeCallbackRefF(callback):
    """bound method 以 WeakMethod 持有（不強留 owner）；普通 function 回 None。"""
    try:
        if getattr(callback, '__self__', None) is not None \
                and getattr(callback, '__func__', None) is not None:
            return weakref.WeakMethod(callback)
    except TypeError:
        pass
    return None


def _resolveCallbackF(record):
    callbackRef = record.get('callbackRef')
    if callbackRef is not None:
        return callbackRef()
    return record.get('callback')


def bindCallback(owner, callback, run_now=False):
    """登記狀態相依／版面重算 callback；owner destroyed 或回收時自動解除。

    bound method 以 WeakMethod 持有，不阻止 owner 被 GC；若傳普通 function／
    lambda，callback 本身不可捕獲 owner（否則會形成強參照），需要存取 owner
    時請改用 widget 的 bound method 或搭配弱參照。
    """
    if owner is None or callback is None:
        return None
    _ensureConnectedF()
    ownerId = id(owner)
    callbackRef = _makeCallbackRefF(callback)
    record = {
        'ref': _makeRefF(owner),
        'id': ownerId,
        'callback': None if callbackRef is not None else callback,
    }
    if callbackRef is not None:
        record['callbackRef'] = callbackRef
    _CALLBACK_BINDINGS.append(record)
    _connectDestroyedF(owner, ownerId)
    if run_now:
        try:
            callback()
        except Exception:
            traceback.print_exc()
    return owner


def unbindWidget(widget):
    if widget is None:
        return
    _dropWidgetBindingsF(id(widget))


def _registerItemWidgetF(widget):
    if widget is None:
        return
    widgetId = id(widget)
    _ITEM_WIDGETS[widgetId] = {
        'ref': _makeRefF(widget),
        'widget': None,  # 不強持有；ref 為主
    }
    _connectDestroyedF(widget, widgetId)


def _isListWidgetF(widget):
    # QListWidget 有 item(row) 並回傳帶 data() 的 item；QComboBox 沒有 item(row)
    return hasattr(widget, 'item') and not hasattr(widget, 'itemText')


def _setItemRolesF(item, key, params):
    if item is None:
        return
    item.setData(ITEM_KEY_ROLE, key)
    item.setData(ITEM_PARAMS_ROLE,
                  json.dumps(params, ensure_ascii=False, default=str)
                  if params else '')


def _getItemRolesF(item):
    if item is None:
        return None, {}
    key = item.data(ITEM_KEY_ROLE)
    if not key:
        return None, {}
    raw = item.data(ITEM_PARAMS_ROLE) or ''
    try:
        params = json.loads(raw) if raw else {}
    except (TypeError, ValueError):
        params = {}
    return str(key), params if isinstance(params, dict) else {}


def setItemKeyText(widget, index, key, **params):
    """把 combo/list 的 index 項目綁到語意 key；之後切語言依 index 更新。"""
    if widget is None:
        return
    _ensureConnectedF()
    _registerItemWidgetF(widget)
    text = ThI18n.instance().tr(key, **params)
    if _isListWidgetF(widget):
        item = widget.item(index)
        if item is None:
            return
        item.setText(text)
        _setItemRolesF(item, key, params)
    else:
        if index < 0 or index >= widget.count():
            return
        widget.setItemText(index, text)
        _setItemRolesF(_ComboItemProxy(widget, index), key, params)
    return


class _ComboItemProxy(object):
    """讓 _setItemRolesF 可用在 QComboBox（item data 存在 combo 上）。"""

    def __init__(self, combo, index):
        self._combo = combo
        self._index = index

    def setData(self, role, value):
        self._combo.setItemData(self._index, value, role)

    def data(self, role):
        return self._combo.itemData(self._index, role)


_KEY_SHAPE_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$')


def isTrKeyF(value):
    """判斷字串是否為語意 key 形狀（至少一個 dot、純 ASCII 識別字）。"""
    return isinstance(value, str) and bool(_KEY_SHAPE_RE.match(value))


def addLabelItem(combo, label, userData=None, icon=None):
    """混合清單用：語意 key 形狀 → 綁定翻譯；原始字串 → 原樣 addItem。

    icon 有值時建立含 icon 的 item（維持原本 QComboBox.addItem(icon, text) 形狀）。
    """
    if isTrKeyF(label):
        _ensureConnectedF()
        text = ThI18n.instance().tr(label)
        if icon is not None:
            if userData is not None:
                combo.addItem(icon, text, userData)
            else:
                combo.addItem(icon, text)
        elif userData is not None:
            combo.addItem(text, userData)
        else:
            combo.addItem(text)
        index = combo.count() - 1
        _registerItemWidgetF(combo)
        _setItemRolesF(_ComboItemProxy(combo, index), label, {})
        return index
    text = '' if label is None else str(label)
    if icon is not None:
        if userData is not None:
            combo.addItem(icon, text, userData)
        else:
            combo.addItem(icon, text)
    elif userData is not None:
        combo.addItem(text, userData)
    else:
        combo.addItem(text)
    return combo.count() - 1


def addTrItem(combo, key, userData=None, **params):
    """QComboBox 新增一個翻譯 item 並綁定（保留 userData 不動）。"""
    if combo is None:
        return
    _ensureConnectedF()
    text = ThI18n.instance().tr(key, **params)
    if userData is not None:
        combo.addItem(text, userData)
    else:
        combo.addItem(text)
    index = combo.count() - 1
    _registerItemWidgetF(combo)
    _setItemRolesF(_ComboItemProxy(combo, index), key, params)
    return index


def _refreshItemWidgetF(widget):
    if widget is None:
        return
    if _isListWidgetF(widget):
        for row in range(widget.count()):
            item = widget.item(row)
            key, params = _getItemRolesF(item)
            if key:
                item.setText(ThI18n.instance().tr(key, **params))
    else:
        for row in range(widget.count()):
            key, params = _getItemRolesF(_ComboItemProxy(widget, row))
            if key:
                widget.setItemText(row, ThI18n.instance().tr(key, **params))


def _onLanguageChangedF(_lang=None):
    # 1) 一般 widget text/title/tooltip/placeholder
    for recKey, record in list(_TEXT_BINDINGS.items()):
        widget = record['ref']()
        if widget is None:
            _TEXT_BINDINGS.pop(recKey, None)
            continue
        _applyRecordF(record, widget)
    # 2) combo / list items（依 index 更新，保持 userData / currentIndex）
    for widgetId, info in list(_ITEM_WIDGETS.items()):
        widget = info['ref']()
        if widget is None:
            _ITEM_WIDGETS.pop(widgetId, None)
            continue
        try:
            _refreshItemWidgetF(widget)
        except RuntimeError:
            _ITEM_WIDGETS.pop(widgetId, None)
    # 3) 狀態相依／版面重算 callbacks（在文字都更新後才跑）
    for record in list(_CALLBACK_BINDINGS):
        owner = record['ref']()
        callback = _resolveCallbackF(record)
        if owner is None or callback is None:
            try:
                _CALLBACK_BINDINGS.remove(record)
            except ValueError:
                pass
            continue
        try:
            callback()
        except RuntimeError:
            pass
        except Exception:
            traceback.print_exc()


# ---------------------------------------------------------------------------
# 建構 helper（保持 Qt 原類別名稱，GUI snapshot 的 widget counts 不變）

def thTrWidgetF(widgetCls, key, prop='text', **kwargs):
    widget = widgetCls(**kwargs)
    bindText(widget, key, prop=prop)
    return widget


def thTrLabelF(key, **kwargs):
    if _QtWidgets is None:
        raise RuntimeError('PySide6 不在目前環境，無法建立 QLabel')
    return thTrWidgetF(_QtWidgets.QLabel, key, prop='text', **kwargs)


def thTrGroupBoxF(key, **kwargs):
    if _QtWidgets is None:
        raise RuntimeError('PySide6 不在目前環境，無法建立 QGroupBox')
    return thTrWidgetF(_QtWidgets.QGroupBox, key, prop='title', **kwargs)


def thTrCheckBoxF(key, **kwargs):
    if _QtWidgets is None:
        raise RuntimeError('PySide6 不在目前環境，無法建立 QCheckBox')
    return thTrWidgetF(_QtWidgets.QCheckBox, key, prop='text', **kwargs)


def thTrRadioButtonF(key, **kwargs):
    if _QtWidgets is None:
        raise RuntimeError('PySide6 不在目前環境，無法建立 QRadioButton')
    return thTrWidgetF(_QtWidgets.QRadioButton, key, prop='text', **kwargs)


def thTrListItemF(key, **params):
    if _QtWidgets is None:
        raise RuntimeError('PySide6 不在目前環境，無法建立 QListWidgetItem')
    item = _QtWidgets.QListWidgetItem()
    item.setText(ThI18n.instance().tr(key, **params))
    _setItemRolesF(item, key, params)
    return item


def registerTrWidget(widget):
    """讓 list widget 已存在的 item roles 在語言切換時也被更新。"""
    _ensureConnectedF()
    _registerItemWidgetF(widget)
    return widget
