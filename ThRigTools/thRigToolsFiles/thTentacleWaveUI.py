# -*- coding:utf-8 -*-
r"""觸手波動 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

這個檔案只負責「介面與屬性讀寫」，波動的數學全部在 ``thTentacleWave.py``，
不重複實作；UI 也不自行記住參數，每次都先讀場景實際值再顯示。

兩種用法
--------
A) 獨立浮動視窗（給別人測試用）::

    import sys
    sys.path.insert(0, r"<...>\ThRigTools")
    import thRigToolsFiles.thTentacleWaveUI as ui
    ui.thShowTentacleWaveWindowF()

    # shelf 按鈕由主工具 install.py 安裝（主工具「動畫」分頁內建本工具）。

B) 併進主工具列（模組化）::

    在 ``rig/ui/main.py`` 的 ``toolBoxListF()`` 加一行::

        from thRigToolsFiles.thTentacleWaveUI import ThUiToolBoxTentacleWave
        widgetList.append(ThUiToolBoxTentacleWave(layout, False))

    就會跟其他工具一樣出現在 ThUiMain 的分頁裡，右上角 ``+`` 可另外開成小視窗。

設計原則
--------
* 只依賴 ``thTentacleWave`` 的公開 API（6 個函式），不碰內部私有函式。
* 屬性一律用 ``cmds`` 讀寫，滑桿拖動包 undo chunk：拖一整條＝一步 undo。
* 沒有掛波動時參數區變灰（QSS `:disabled`），連「軸向／軸模式」的標籤一起灰，
  避免「改了沒反應」的誤會。
* 鏈清單點一下就選取那一節；列表高度滑桿在清單**下方**（全專案統一）。
* 預覽會轉動**目前層數的每一層**相位（三軸層轉 X／Y／Z），停止後還原成原本的值，不留 key。
"""

# 直接執行（Maya Script Editor File > Open Script／runpy）時沒有 package，必須在任何
# thRigToolsFiles 匯入之前先定位 repo 並把 ThRigTools 加進 sys.path；正常被 main.py
# import 時 _thDevPrepareDirectRunF() 回 False、完全不碰 sys.path。完整定位／去重規則
# 集中在 dev/thDevInstall.py 的 thDevPrepareDirectRunF；這裡只收集 anchors（__file__、
# 目前／最後 focused／所有已開啟 Script Editor 分頁檔名、已載入套件、sys.path、cwd），
# 找到合法 ThRigTools repo 後載入共用 helper 委派處理，不再掃描鄰近資料夾。
def _thDevPrepareDirectRunF():
    """判斷是否直接執行 UI 檔；直接執行時委派共用 dev helper 定位 repo root。"""
    import os, sys
    _g = globals()
    _name = globals().get('__name__')
    _package = globals().get('__package__')
    if (isinstance(_package, str) and _package
            and isinstance(_name, str)
            and _name.startswith(_package + '.')):
        _spec = globals().get('__spec__')
        _parent = sys.modules.get(_package)
        if (_parent is not None
                and getattr(_parent, '__path__', None) is not None
                and _spec is not None
                and getattr(_spec, 'name', None) == _name):
            return False
    filePath = globals().get('__file__')
    _anchors = [filePath]
    try:
        import maya.cmds as _cmds
        import maya.mel as _mel
        _about = getattr(_cmds, 'about', None)
        if not (callable(_about) and _about(batch=True)):
            _anchors.append(_mel.eval('getCurrentExecuterFilename()'))
            _ctrl = _mel.eval(
                '$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter')
            if _ctrl:
                _anchors.append(_cmds.cmdScrollFieldExecuter(
                    _ctrl, q=True, filename=True))
            for _ctrl in (_cmds.lsUI(type='cmdScrollFieldExecuter') or []):
                _anchors.append(_cmds.cmdScrollFieldExecuter(
                    _ctrl, q=True, filename=True))
    except Exception:
        pass
    for _modName in ('thRigToolsFiles', 'dev'):
        _mod = sys.modules.get(_modName)
        if _mod is not None:
            _anchors.append(getattr(_mod, '__file__', None))
            _anchors.extend(getattr(_mod, '__path__', None) or [])
    _anchors.extend(sys.path)
    try:
        _anchors.append(os.getcwd())
    except Exception:
        pass
    for _anchor in _anchors:
        if not isinstance(_anchor, str) or not _anchor:
            continue
        _base = _anchor if os.path.isdir(_anchor) else os.path.dirname(_anchor)
        for _depth in range(4):
            if not _base:
                break
            for _root in (_base, os.path.join(_base, 'ThRigTools')):
                _helper = os.path.join(_root, 'dev', 'thDevInstall.py')
                if (os.path.isdir(os.path.join(_root, 'thRigToolsFiles'))
                        and os.path.isfile(_helper)):
                    import importlib.util
                    _spec = importlib.util.spec_from_file_location(
                        '_thDevDirectRunBootstrap', _helper)
                    _mod = importlib.util.module_from_spec(_spec)
                    _spec.loader.exec_module(_mod)
                    return _mod.thDevPrepareDirectRunF(_g, _anchors, _helper)
            _parent = os.path.dirname(_base)
            if _parent == _base:
                break
            _base = _parent
    return True


_thDevDirectRun = _thDevPrepareDirectRunF()

import maya.cmds as cmds

if not _thDevDirectRun:
    from . import thTentacleWave as tw
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thTentacleWave as tw
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thTentacleWave。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thTentacleWave", "thShowTentacleWaveWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtGui,
        QtWidgets,
        ThI18n,
        tr,
        bindText,
        setKeyText,
        bindCallback,
        addTrItem,
        setItemKeyText,
        registerTrWidget,
        thTrLabelF,
        thTrGroupBoxF,
        thTrCheckBoxF,
        thTrRadioButtonF,
        thTrListItemF,
        ThUiAppPushButton,
        ThUiComboBox,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiLabelAnnotation,
        ThUiListWidget,
        ThUiOther,
        ThUiSeparationLine,
        ThUiSlider,
        ThUiSpinBox,
        ThUiToolBox,
        thUiButtonRowF,
        thUiSectionF,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認 ThRigTools 資料夾在 sys.path 裡，且 thRigToolsFiles\\rig\\ui\\ '
        '完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxTentacleWave',
    'thShowTentacleWaveWindowF',
    'thCloseTentacleWaveWindowF',
    'thGetTentacleWavePresetF',
    'TENTACLE_WAVE_PRESETS',
]

# ------------------------------------------------------------------ 常數

#: 狀態列顏色（全專案一致，見 docs/UI_STYLE.md）
STATUS_COLOR_OK = 'rgb(150,200,170)'
STATUS_COLOR_ERROR = 'rgb(220,150,140)'

#: 預覽計時器間隔（毫秒）；預覽每次 tick 依場景 fps 換算成實際時間速度
PREVIEW_INTERVAL_MS = 40
_FPS_BY_UNIT = {"game": 15.0, "film": 24.0, "pal": 25.0, "ntsc": 30.0,
                "show": 48.0, "palf": 50.0, "ntscf": 60.0}


def _sceneFpsF():
    """目前場景的播放 fps（對應「預覽速度 度／frame」的真實時間換算）。"""
    try:
        unit = cmds.currentUnit(q=True, time=True)
    except Exception:
        return 24.0
    return float(_FPS_BY_UNIT.get(unit, 24.0))


#: 軸向 enum 的整數值與顯示文字（屬性本身的 enum 是 vertical:side:both）
AXIS_ITEMS = (
    (0, 'wave.ui.module.vertical'),
    (1, 'wave.ui.module.side'),
    (2, 'wave.ui.module.both'),
)

#: 建立時的主彎曲軸：第二個軸由工具依鏈方向自動補（必須與鏈垂直）
CREATE_AXIS_ITEMS = (
    ('', 'wave.ui.module.auto'),
    ('x', 'wave.ui.module.x_axis'),
    ('y', 'wave.ui.module.y_axis'),
    ('z', 'wave.ui.module.z_axis'),
)

#: 相位播放方向（屬性 enum forward:reverse）
DIRECTION_ITEMS = (
    (0, 'wave.ui.module.forward'),
    (1, 'wave.ui.module.reverse'),
)

#: 每個浮點參數：(屬性, 標籤, 硬下限, 硬上限, 滑桿下限, 滑桿上限, 小數位)
#: 滑桿範圍跟屬性硬限制刻意不同：滑桿給「常用區間」，spinBox 可打到硬上限。
#: 屬性名稱、硬限、預設全部由模組的 `_attrDefsF(layer)` 推出來——**拉到 6 層不必改這裡**。
_FIELD_LABELS = {
    'Amp': 'wave.ui.module.amplitude',
    'Length': 'wave.ui.module.wavelength',
    'Phase': 'wave.ui.module.phase',
    'TipGain': 'wave.ui.module.tip_gain',
}

#: 各欄位的滑桿常用區間與小數位（硬限一律取自屬性定義）
_FIELD_SLIDER = {
    'Amp': (0.0, 30.0, 2),
    'Length': (0.5, 50.0, 2),
    'Phase': (0.0, 360.0, 0),
    'TipGain': (0.0, 3.0, 2),
}


def layerSpecsF(layer):
    """第 ``layer`` 層的滑桿規格（資料驅動：名稱／硬限來自 ``tw._attrDefsF``）。"""
    prefix = tw._layerPrefixF(layer)
    specs = []
    for name, _default, low, high, _type, _enum in tw._layerAttrsF(layer):
        suffix = name[len(prefix):]
        if suffix not in _FIELD_SLIDER:
            continue
        softMin, softMax, decimals = _FIELD_SLIDER[suffix]
        specs.append((name, _FIELD_LABELS[suffix],
                      low if low is not None else -999999.0,
                      high if high is not None else 999999.0,
                      softMin, softMax, decimals))
    return tuple(specs)


LAYER_SPECS = layerSpecsF(1)
LAYER2_SPECS = layerSpecsF(2)
LAYER3_SPECS = layerSpecsF(3)
LAYER4_SPECS = layerSpecsF(4)

#: 層數下拉（值＝層數；第 3 層以後的屬性按需建立）
LAYER_COUNT_ITEMS = tuple((layer, layer)
                          for layer in range(tw.MIN_LAYERS, tw.MAX_LAYERS + 1))
LAYER_COUNT_TEXT = 'wave.ui.module.d_layers'
#: 第 N 層的分頁標題模板（同上）
LAYER_TITLE_TEXT = 'wave.ui.module.layer_d'

#: 每層的軸模式（0＝legacy 整層挑一個軸、1＝三軸各自）
TRI_MODE_ITEMS = (
    (0, 'wave.ui.module.whole_layer_one_axis'),
    (1, 'wave.ui.module.per_axis'),
)

_TRI_LABELS = {
    'AmpX': 'wave.ui.module.x_amplitude',
    'AmpY': 'wave.ui.module.y_amplitude',
    'AmpZ': 'wave.ui.module.z_amplitude',
    'PhaseX': 'wave.ui.module.x_phase',
    'PhaseY': 'wave.ui.module.y_phase',
    'PhaseZ': 'wave.ui.module.z_phase',
}


def layerTriSpecsF(layer):
    """第 ``layer`` 層的三軸滑桿規格（名稱／硬限一樣由模組的屬性表推出來）。"""
    prefix = tw._layerPrefixF(layer)
    specs = []
    for name, _default, low, high, _type, _enum in tw._layerTriAttrsF(layer):
        suffix = name[len(prefix):]
        softMin, softMax, decimals = _FIELD_SLIDER[suffix[:-1]]
        specs.append((name, _TRI_LABELS[suffix],
                      low if low is not None else -999999.0,
                      high if high is not None else 999999.0,
                      softMin, softMax, decimals))
    return tuple(specs)

#: 所有數值輸入框共用同一個設計寬度（pxSize=1 的 px；實際用 ThUiConfig.pxF）
#: 不可在 import 時乘 pxSize 固化，嵌入主工具／UI Size 改變時要跟著當下倍率走
SPIN_WIDTH = 50

#: 面板按鈕文字（**統一命名**，2026-11-14 使用者定案）。
#: 同一個功能在每個工具都用同一個字，使用者才不用記兩種說法：
#:   重置      只把面板清回預設（清單、參數、狀態列），不動場景
#:   重新掃描  重掃場景裡已安裝的效果（不把目前選取當成安裝）
#:   移除全部  把場景裡所有安裝拆掉（不動控制器／骨架）
LABEL_RESET = 'wave.ui.labels.label_reset'
LABEL_RESCAN = 'wave.ui.labels.label_rescan'
LABEL_REMOVE_ALL = 'wave.ui.labels.label_remove_all'

#: 預設組（鍵＝屬性名，值＝寫入值）。只放有把握的組合，其餘留給使用者調。
TENTACLE_WAVE_PRESETS = {
    'single': {
        'waveEnable': 1.0, 'waveAmp': 8.0, 'waveLength': 18.0,
        'wavePhase': 0.0, 'waveTipGain': 1.0,
        'waveStart': 0.0, 'waveEnd': 1.0, 'waveAxis': 0,
        'wave2Enable': 0.0, 'wave2Amp': 6.0, 'wave2Phase': 90.0, 'wave2Axis': 1,
        'wave2TipGain': 1.0,
    },
    'spiral': {
        'waveEnable': 1.0, 'waveAmp': 8.0, 'waveLength': 18.0,
        'wavePhase': 0.0, 'waveTipGain': 1.0,
        'waveStart': 0.0, 'waveEnd': 1.0, 'waveAxis': 0,
        'wave2Enable': 1.0, 'wave2Amp': 6.0, 'wave2Length': 18.0,
        'wave2Phase': 90.0, 'wave2TipGain': 1.0, 'wave2Axis': 1,
    },
    'drift': {
        'waveEnable': 1.0, 'waveAmp': 4.0, 'waveLength': 30.0,
        'wavePhase': 0.0, 'waveTipGain': 1.2,
        'waveStart': 0.1, 'waveEnd': 1.0, 'waveAxis': 0,
        'wave2Enable': 1.0, 'wave2Amp': 2.5, 'wave2Length': 26.0,
        'wave2Phase': 45.0, 'wave2TipGain': 1.0, 'wave2Axis': 1,
    },
}

PRESET_BUTTONS = (
    ('single', 'wave.ui.module.pendulum'),
    ('spiral', 'wave.ui.module.spiral'),
    ('drift', 'wave.ui.module.drift'),
)

#: WAVE_ATTRS 的預設值表（屬性不存在時的後備顯示值）
#: 只列第 1、2 層：第 3／4 層的面板在未掛載時是隱藏的（層數選單也停用），
#: 掛載後一律從場景讀真值，不需要後備值。這樣也讓舊測試的斷言不用改。
_ATTR_DEFAULTS = {}
for _n, _default, _min, _max, _type, _enum in tw.WAVE_ATTRS:
    _ATTR_DEFAULTS[_n] = 0.0 if _default is None else _default
# 波長預設是「自動＝建立當下的鏈長」，未掛載時給一個看得到的代表值，不要顯示 0.01
_ATTR_DEFAULTS['waveLength'] = 18.0
_ATTR_DEFAULTS['wave2Length'] = 18.0


def thGetTentacleWavePresetF(name):
    """回傳指定預設組的 {屬性: 值}；不認得的名字丟 ValueError。"""
    if name not in TENTACLE_WAVE_PRESETS:
        raise ValueError('不認得的預設：%s（可用：%s）' % (
            name, ', '.join(sorted(TENTACLE_WAVE_PRESETS))))
    return dict(TENTACLE_WAVE_PRESETS[name])


def _readAttrF(root, name):
    """讀 root 上的 wave 屬性；不存在／讀不到就回 WAVE_ATTRS 的預設值。"""
    if root and cmds.objExists(root) and cmds.attributeQuery(name, n=root, ex=True):
        try:
            return cmds.getAttr('%s.%s' % (root, name))
        except Exception:
            pass
    return _ATTR_DEFAULTS.get(name, 0.0)


def _shortNameF(node):
    return node.split('|')[-1]


def _fullNodeF(node):
    """盡量解析成場景中的完整 DAG 路徑（UI_STYLE：UserRole 存完整名）。"""
    if not node:
        return node
    try:
        matches = cmds.ls(node, long=True) or []
        if len(matches) == 1:
            return matches[0]
    except Exception:
        pass
    return node


def wavePhaseAttrsF(root, layers=None):
    """回傳預覽要一起轉動的相位屬性：第 1..N 層**實際存在**的相位。

    ``N`` 預設讀場景上的 ``waveLayerCount``（沒有就是 2 層）。legacy 層用
    ``wave*Phase``；三軸層（``wave*AxisMode``＝1）改抓 ``wave*PhaseX/Y/Z``，
    因為 legacy 的 ``Phase`` 在三軸模式下不參與運算。舊場景缺屬性就跳過。
    """
    if not root or not cmds.objExists(root):
        return ()
    if layers is None:
        layers = int(round(float(_readAttrF(root, 'waveLayerCount'))))
    layers = max(tw.MIN_LAYERS, min(int(layers), tw.MAX_LAYERS))
    out = []
    for layer in range(1, layers + 1):
        prefix = tw._layerPrefixF(layer)
        modeAttr = prefix + tw.AXIS_MODE_SUFFIX
        tri = (cmds.attributeQuery(modeAttr, n=root, ex=True)
               and int(round(float(_readAttrF(root, modeAttr)))) == 1)
        names = ([prefix + suffix for suffix in
                  ('PhaseX', 'PhaseY', 'PhaseZ')] if tri
                 else [prefix + 'Phase'])
        for name in names:
            if cmds.attributeQuery(name, n=root, ex=True):
                out.append(name)
    return tuple(out)


# ------------------------------------------------------------------ 小工具


def _previewAmpTotalF(root, layers):
    """作用中層的振幅總和（三軸層加 X／Y／Z）。0＝相位再轉也不會有動作。"""
    total = 0.0
    try:
        count = max(1, int(layers))
    except (TypeError, ValueError):
        count = 1
    for layer in range(1, count + 1):
        prefix = tw._layerPrefixF(layer)
        if (cmds.attributeQuery(prefix + 'Enable', n=root, ex=True)
                and float(_readAttrF(root, prefix + 'Enable')) <= 0.0):
            continue
        modeAttr = prefix + tw.AXIS_MODE_SUFFIX
        tri = (cmds.attributeQuery(modeAttr, n=root, ex=True)
               and int(round(float(_readAttrF(root, modeAttr)))) == 1)
        names = ([prefix + 'Amp' + axis for axis in 'XYZ'] if tri
                 else [prefix + 'Amp'])
        for name in names:
            if cmds.attributeQuery(name, n=root, ex=True):
                total += abs(float(_readAttrF(root, name)))
    return total


class _SliderRow(QtWidgets.QWidget):
    """一列：標籤＋滑桿＋數值框。滑桿走 0–1000，數值框可超出滑桿範圍。"""

    def __init__(self, label, hardMin, hardMax, softMin, softMax, decimals,
                 onValueChanged, onEmitStart=None, onEmitEnd=None):
        super().__init__()
        self._softMin = float(softMin)
        self._softMax = float(softMax)
        self._onValueChanged = onValueChanged
        self._syncing = False

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout)

        self.label = ThUiFieldLabel(tr_key=label)
        layout.addWidget(self.label)

        self.slider = ThUiSlider(QtCore.Qt.Horizontal)
        self.slider.setRange(0, 1000)
        layout.addWidget(self.slider, 1)

        self.spin = ThUiDoubleSpinBox(min_=hardMin, max_=hardMax, ecimals=decimals)
        self.spin.setObjectName('twSpin')
        self.spin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        layout.addWidget(self.spin)

        self.slider.valueChanged.connect(self._fromSliderF)
        self.spin.valueChanged.connect(self._fromSpinF)
        if onEmitStart is not None:
            self.slider.sliderPressed.connect(onEmitStart)
        if onEmitEnd is not None:
            self.slider.sliderReleased.connect(onEmitEnd)

    def _fromSliderF(self, _value):
        if self._syncing:
            return
        value = self._softMin + (self._softMax - self._softMin) * self.slider.value() / 1000.0
        self._syncing = True
        self.spin.setValue(value)
        self._syncing = False
        self._onValueChanged(value)

    def _fromSpinF(self, value):
        if self._syncing:
            return
        self._syncing = True
        self._setSliderF(value)
        self._syncing = False
        self._onValueChanged(value)

    def _setSliderF(self, value):
        span = self._softMax - self._softMin
        if span <= 0:
            return
        ratio = (float(value) - self._softMin) / span
        ratio = max(0.0, min(1.0, ratio))
        self._syncing = True
        self.slider.setValue(int(round(ratio * 1000)))
        self._syncing = False

    def setValueF(self, value, block=True):
        """外部同步用：預設不觸發回寫。"""
        self._syncing = block
        try:
            self.spin.setValue(float(value))
            self._setSliderF(value)
        finally:
            self._syncing = False


# ------------------------------------------------------------------ 長文字截斷


def _elidedTextF(text, metrics, width, mode=None):
    """把 ``text`` 依 ``metrics`` 截斷到 ``width`` 寬；空字串或寬度不足就照原樣。

    抽成獨立函式是為了在**沒有 GUI** 的 mayapy 裡也能測（測試餵假的 metrics）。
    """
    if not text or width <= 0:
        return text or ''
    if mode is None:
        mode = QtCore.Qt.ElideMiddle
    return metrics.elidedText(text, mode, int(width))


class ThUiElidedLineEdit(QtWidgets.QLineEdit):
    """唯讀單行欄位：內容比欄位長就從**中間**截斷成「頭…尾」。

    為什麼需要它：根控制器記的是完整 DAG 路徑（``|grp1|joint1_ctrl_grp1|…``），
    86 個字在 286px 的欄位裡根本看不完，實際做法就變成把視窗一路拉寬
    （2026-11-13 使用者回報「整個 UI 被拉很長」）。改成中間截斷以後，
    路徑在原寬度就讀得到頭跟尾，完整文字仍在 tooltip。

    寬度另外上三道鎖，任何容器都不會再被這串字撐開：

    * sizePolicy 水平 ``Ignored``：排版不看 sizeHint，寬度只聽版面安排。
    * ``sizeHint``／``minimumSizeHint`` 的寬度上限夾在 ``ELIDE_HINT_CHARS`` 個字。
      實測 Maya 2027（Qt 6.8）的 ``QLineEdit`` 本來就把 sizeHint 夾在 17 個字
      （86 字與 360 字都是 108px），但那是 Qt 版本行為、不是保證，所以還是夾。
    * 顯示文字改用 ``QFontMetrics.elidedText``，完整文字留在 ``fullTextF()``
      與 tooltip（滑鼠移上去就看得到整條路徑）。

    ``setText()`` 收的是**完整文字**、``text()`` 也回完整文字，所以呼叫端不必
    改，程式邏輯拿得到原值，只有畫面是截斷版。
    """

    #: sizeHint 的寬度上限（幾個 'M' 寬）；真正寬度由版面的 stretch 決定
    ELIDE_HINT_CHARS = 16
    #: 至少留這麼寬，視窗變窄時欄位不會縮到看不見
    MIN_WIDTH = 80

    def __init__(self, text='', parent=None):
        super().__init__(parent)
        self._fullText = ''
        policy = QtWidgets.QSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Fixed)
        self.setSizePolicy(policy)
        self.setMinimumWidth(int(self.MIN_WIDTH * ThUiConfig.pxSize))
        if text:
            self.setText(text)

    # ------------------------------------------------------------ 文字

    def setText(self, text):
        self._fullText = text or ''
        self._applyElideF()

    def text(self):
        # 回完整文字：Qt 畫的時候走的是 C++ 那份（截斷版），不受這裡影響
        return self._fullText

    def fullTextF(self):
        """完整文字（畫面顯示的是截斷版）。"""
        return self._fullText

    # ------------------------------------------------------------ 寬度

    def _hintWidthF(self):
        metrics = self.fontMetrics()
        advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
        return max(advance('M') * type(self).ELIDE_HINT_CHARS, 0)

    def _textWidthF(self):
        # contentsRect 已扣框線；再留 4px 內距，最後一個字才不會被切掉
        return max(self.contentsRect().width() - 4 * ThUiConfig.pxSize, 0)

    def sizeHint(self):
        hint = super().sizeHint()
        return QtCore.QSize(min(hint.width(), self._hintWidthF()), hint.height())

    def minimumSizeHint(self):
        hint = super().minimumSizeHint()
        return QtCore.QSize(min(hint.width(), self._hintWidthF()), hint.height())

    # ------------------------------------------------------------ 事件

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._applyElideF()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QtCore.QEvent.FontChange, QtCore.QEvent.StyleChange):
            self._applyElideF()

    def _applyElideF(self):
        shown = _elidedTextF(self._fullText, self.fontMetrics(),
                             self._textWidthF(), QtCore.Qt.ElideMiddle)
        if shown != super().text():
            previous = self.blockSignals(True)
            try:
                super().setText(shown)
            finally:
                self.blockSignals(previous)
            self.setCursorPosition(0)
        self.setToolTip(self._fullText)


# ------------------------------------------------- 長節點名換行（狀態列）


#: 節點／表達式名稱裡的分隔符：QLabel 的 wordWrap 只斷空白，這些字後面
#: 沒有空白，整串會被當成「一個字」而無法換行。
STATUS_BREAK_CHARS = '|_/\\:.'


def _breakableTextF(text, breakChars=None):
    """在分隔符後面插入零寬空白（U+200B），讓長節點名可以在分隔處換行。

    為什麼需要：狀態列會整串印出表達式名（``thTentacleWave_group2_joint1_…``），
    100 字中間沒有空白，QLabel 的最小寬就等於那串字的寬度（實測 505px），
    比視窗內容區還寬 → 內容被撐開、出現橫向捲軸、視窗被拉長（2026-11-13）。

    零寬空白不佔寬度也看不到，只是告訴 Qt「這裡可以斷行」。已經含 U+200B
    的字串會先清掉再插，重複呼叫結果一樣（彈簧工具會把狀態文字讀回來再接）。
    """
    if not text:
        return text or ''
    breaks = STATUS_BREAK_CHARS if breakChars is None else breakChars
    text = text.replace('\u200b', '')
    pieces = []
    for char in text:
        pieces.append(char)
        if char in breaks:
            pieces.append('\u200b')
    return ''.join(pieces)


# ------------------------------------------------------------------ Toolbox


class ThUiToolBoxTentacleWave(ThUiToolBox):
    """觸手波動工具箱：可獨立成一扇窗，也可直接放進 ThUiMain 的分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(label_key='wave.ui.tentacle_wave.tentacle_wave', check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)

        self._root = None
        self._controls = []
        self._syncing = False
        #: 填「場景中已安裝的效果」下拉時擋回呼（不然每填一格就載入一次）
        self._syncingPicker = False
        #: 只含「標籤＋欄位」兩件式、沒有數值框的列（軸向／軸模式）：
        #: 停用時要連標籤一起停，標籤才會跟著變灰
        self._fieldRows = []

        # 預覽
        self._previewTimer = QtCore.QTimer(self)
        self._previewTimer.setInterval(PREVIEW_INTERVAL_MS)
        self._previewTimer.timeout.connect(self._previewTickF)
        self._previewDelta = 0.0
        self._previewBase = {}
        self._shownOnce = False

        self._rows = {}
        self._triCombos = {}
        self._legacyRows = {}
        self._triRows = {}
        self._modeRows = []
        self._layerCountRow = None
        self._statusState = None
        self._bakeState = None
        self._lastInfo = None
        self._buildUiF()
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._installedSectionF()
        self._chainSectionF()
        # 狀態訊息在「鏈」群組框之外（2026-11-14 使用者要求，與觸手跟隨一致）
        self._statusSectionF()
        self._setChainListF([])
        self._layerSectionF(
            self.layout,
            'wave.ui.tentacle_wave.layer_1_main_wave', LAYER_SPECS,
            enableAttr='waveEnable', axisAttr='waveAxis', layer=1)
        # 第 2 層以後的面板：層數由模組的 MAX_LAYERS 決定，這裡只是迴圈
        self._layerGroups = {}
        for layer in range(2, tw.MAX_LAYERS + 1):
            prefix = tw._layerPrefixF(layer)
            if layer == 2:
                title = 'wave.ui.tentacle_wave.layer_2_secondary_wave_spiral'
                titleParams = {}
            else:
                title = 'wave.ui.module.layer_d'
                titleParams = {'p0': layer}
            self._layerGroups[layer] = self._layerSectionF(
                self.layout, title, layerSpecsF(layer),
                enableAttr=prefix + 'Enable', axisAttr=prefix + 'Axis',
                layer=layer, titleParams=titleParams)
        self._layerCountSectionF()
        self._updateLayerVisibilityF(tw.MIN_LAYERS)
        self._actionSectionF()
        self._bakeSectionF()
        # 所有屬性標籤共用一個欄寬（量測而來），冒號才會排成一條線
        self._alignFieldLabelsF()
        # 說明
        note = ThUiLabelAnnotation(tr_key='wave.ui.tentacle_wave.nothing_moves_on_playback_and_that_is_expected_t')
        self.layout.addWidget(note)
        self._setUnmountedF()
        # picker 在 _installedSectionF 已填入場景安裝（訊號被擋）：這裡主動載入選中的那套
        if self._loadInstalledFromPickerF():
            self.refreshF()

    def _alignFieldLabelsF(self):
        """把這個視窗裡所有 ThUiFieldLabel 設成同一個寬度。

        寬度用**標籤自己的字型**量「最寬的那個標籤」，不是寫死像素：換語言、
        換字型、改字串長度（例如「尖端增益:」比「振幅:」寬）都會自動跟上，
        冒號才會和其他列對齊。第 3、4 層雖然預設隱藏，也一起量，展開時不跳位。

        注意：QSS 的 12px 字要等 widget 被 polish（第一次顯示）才套上，
        所以真正量測放在 showEvent；這裡先跑一次讓尚未顯示時也有合理寬度。
        """
        labels = self.findChildren(ThUiFieldLabel)
        if not labels:
            return
        width = 0
        for label in labels:
            metrics = label.fontMetrics()
            advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
            width = max(width, advance(label.text()))
        width = max(width, ThUiConfig.fieldLabelWidth * ThUiConfig.pxSize)
        width += 3 * ThUiConfig.pxSize          # QSS 的 padding-right
        for label in labels:
            label.setFixedWidth(width)

    def _setUnmountedF(self):
        """沒有讀到鏈／沒掛波動時的狀態：參數區全灰、狀態列給下一步。"""
        for widget in self._rows.values():
            widget.setEnabled(False)
        self._setFieldRowsEnabledF(False)
        if hasattr(self, 'layerCountCombo'):
            self.layerCountCombo.setEnabled(False)
            self._updateLayerVisibilityF(tw.MIN_LAYERS)
        for combo in getattr(self, '_triCombos', {}).values():
            combo.setEnabled(False)
        if hasattr(self, 'rebuildButton'):
            self.rebuildButton.setEnabled(False)
        if hasattr(self, 'bakeButton'):
            self.bakeButton.setEnabled(False)
            self.bakeClearButton.setEnabled(False)
            if hasattr(self, 'phaseKeyButton'):
                self.phaseKeyButton.setEnabled(False)
            for widget in (getattr(self, 'bakeStartSpin', None),
                           getattr(self, 'bakeEndSpin', None),
                           getattr(self, 'bakeLayerCheck', None)):
                if widget is not None:
                    widget.setEnabled(False)
            self.bakeLabel.setText('')
        self.previewButton.setEnabled(False)
        self.removeButton.setEnabled(False)
        if hasattr(self, 'applyButton'):
            self.applyButton.setEnabled(False)
        self._statusKeyF('wave.ui.tentacle_wave.no_chain_loaded_select_the_controllers_from_root')

    def _setFieldRowsEnabledF(self, enabled):
        """軸向／軸模式這兩列（標籤＋下拉）：整列一起停用。

        只把下拉 ``setEnabled(False)`` 的話，左邊的 ``ThUiFieldLabel`` 還是
        奶油色（標籤本身沒被停用，QSS 的 ``:disabled`` 就不會生效），看起來
        跟其他變灰的參數列不一致。
        """
        for row in getattr(self, '_fieldRows', None) or []:
            row.setEnabled(bool(enabled))

    def _installedSectionF(self):
        """「場景中已安裝的效果」：下拉選一套載回面板，或一次全部拆掉。

        為什麼要有：安裝在場景裡的東西本來只靠「開窗時自動挑最近那套」（這裡
        連自動挑都沒有，只能自己重讀選取），有多套時沒辦法指定要編輯哪一套，
        也沒辦法一次清乾淨（使用者 2026-11-14 要求，與觸手跟隨面板一致）。
        """
        group, layout = thUiSectionF(
            self.layout,
            title_key='wave.ui.tentacle_wave.effects_installed_in_scene')

        self.picker = ThUiComboBox()
        setKeyText(self.picker, 'wave.ui.tentacle_wave.lists_chains_with_waves_installed_in_the_scene_p', 'toolTip')
        layout.addWidget(self.picker)

        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * ThUiConfig.pxSize)
        self.rescanButton = ThUiAppPushButton(tr_key='wave.ui.labels.label_rescan')
        setKeyText(self.rescanButton, 'wave.ui.tentacle_wave.rescan_the_scene_press_when_installed_by_script', 'toolTip')
        row.addWidget(self.rescanButton)
        self.removeAllButton = ThUiAppPushButton(tr_key='wave.ui.labels.label_remove_all')
        setKeyText(self.removeAllButton, 'wave.ui.tentacle_wave.remove_all_wave_installations_in_the_scene_expre', 'toolTip')
        row.addWidget(self.removeAllButton)
        layout.addLayout(row)

        # 只用 activated：選不同項或「再點同一項」都會觸發一次，不重複載入
        try:
            self.picker.activated[int].connect(self._pickerChangedF)
        except Exception:
            try:
                self.picker.activated.connect(self._pickerChangedF)
            except Exception:
                pass
        self.rescanButton.clicked.connect(self._rescanF)
        self.removeAllButton.clicked.connect(self._removeAllF)
        self._syncInstalledPickerF()

    def _syncInstalledPickerF(self):
        """把場景裡已掛波動的根填進下拉；載回面板用。"""
        picker = getattr(self, 'picker', None)
        if picker is None:
            return
        roots = tw.thGetInstalledTentacleWaveRootsF()
        current = self._root or (picker.currentData() if picker.count() else None)
        # 下拉存的是**完整路徑**（命名硬規則），面板的 _root 是顯示短名：
        # 不比對轉換後的完整路徑，選取會停在第一套，使用者看到「現在編輯的是別套」
        # （2026-11-14 證據截圖自己抓到）。
        currentLong = None
        if current:
            try:
                currentLong = (cmds.ls(current, long=True) or [current])[0]
            except (ValueError, RuntimeError):
                currentLong = current
        self._syncingPicker = True
        try:
            picker.clear()
            if not roots:
                addTrItem(picker, 'wave.ui.tentacle_wave.not_installed_in_scene', None)
                picker.setEnabled(False)
                self.removeAllButton.setEnabled(False)
                setKeyText(self.removeAllButton, 'wave.ui.tentacle_wave.nothing_is_installed_in_the_scene_so_this_is_dis', 'toolTip')
                return
            picker.setEnabled(True)
            self.removeAllButton.setEnabled(True)
            setKeyText(self.removeAllButton, 'wave.ui.tentacle_wave.remove_all_wave_installations_in_the_scene_expre', 'toolTip')
            index = 0
            for order, root in enumerate(roots):
                info = tw.thGetTentacleWaveInfoF(root) or {}
                addTrItem(picker, 'wave.ui.tentacle_wave.02d_s_d_joints_fmt', root,
                          p0=order + 1, p1=root.rsplit('|', 1)[-1],
                          p2=len(info.get('controls') or []))
                picker.setItemData(order, root, QtCore.Qt.ToolTipRole)
                if root == currentLong:
                    index = order
            picker.setCurrentIndex(index)
        finally:
            self._syncingPicker = False

    def _pickerChangedF(self, _index=None):
        """從下拉載入某一套已掛波動的鏈（可接著改參數、重建、移除）。"""
        if self._syncingPicker:
            return
        root = self.picker.currentData()
        if not root:
            return
        info = tw.thGetTentacleWaveInfoF(root)
        if not info:
            self._statusKeyF('wave.ui.tentacle_wave.this_installation_is_no_longer_in_the_scene_s_fmt', p0=root, error=True)
            self._syncInstalledPickerF()
            return
        self._stopPreviewForChangeF()
        self._setChainListF(info.get('controls') or [])
        if info.get('root'):
            self._root = info['root']
            self.rootEdit.setText(self._root)
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.loaded_scene_installation_s_d_joints_fmt', p0=info.get('root') or root, p1=len(info.get('controls') or []))

    def _loadInstalledFromPickerF(self):
        """目前沒有 root（或 root 已不存在）時，把 picker 選中的安裝載入面板。

        已有手動讀取的非安裝鏈清單（_root 存在但未安裝）時不可自動載入另一套安裝蓋掉。
        """
        if self._root and cmds.objExists(self._root):
            return False
        self._syncInstalledPickerF()
        picker = getattr(self, 'picker', None)
        root = picker.currentData() if picker is not None and picker.count() else None
        if not root:
            roots = tw.thGetInstalledTentacleWaveRootsF()
            if not roots:
                return False
            root = roots[0]
        info = tw.thGetTentacleWaveInfoF(root)
        if not info:
            return False
        self._root = info.get('root') or root
        self._setChainListF(info.get('controls') or [])
        self.rootEdit.setText(self._root or '')
        return True

    def _rescanF(self):
        """重掃「場景中已安裝的效果」，並重讀目前這套的狀態。

        不動下面的鏈清單以外的手動選取：使用者選一個物件按掃描，不該看起來
        像工具把那個物件當成了效果（2026-11-13 回報過）。
        """
        self._stopPreviewForChangeF()
        self._syncInstalledPickerF()
        if self._loadInstalledFromPickerF():
            self.refreshF()
        else:
            self.refreshF()
        roots = tw.thGetInstalledTentacleWaveRootsF()
        if roots:
            self._statusKeyF('wave.ui.tentacle_wave.scan_result_d_installations_in_the_scene_select_fmt', p0=len(roots))
            return
        self._statusKeyF('wave.ui.tentacle_wave.scan_result_no_installation_of_this_tool_in_the', error=True)

    def _removeAllF(self):
        """一次拆掉場景裡所有本工具的安裝。"""
        self._stopPreviewForChangeF()
        self._undoOpenF()
        try:
            result = tw.thRemoveAllTentacleWavesF()
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.remove_all_failed_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        # 拆完就沒有「目前這套」了：根要放掉，不然 refreshF 還會拿著舊路徑
        # 去讀屬性、狀態列會說「根控制器已不在場景」（spring 也這樣做）。
        self._root = None
        self._setChainListF([])
        self.refreshF()
        failed = result.get('failed') or []
        if not result.get('count') and not failed:
            self._statusKeyF('wave.ui.tentacle_wave.no_installation_of_this_tool_in_the_scene', error=True)
            self._syncInstalledPickerF()
            return
        count = result['count']
        failedCount = len(failed)
        firstError = failed[0].get('error') if failed else ''

        def _providerF(_count=count, _failedCount=failedCount, _firstError=firstError):
            text = tr('wave.ui.tentacle_wave.removed_all_d_installations_fmt', p0=_count)
            if _failedCount:
                text += tr('wave.ui.tentacle_wave.d_failed_s_fmt', p0=_failedCount, p1=_firstError)
            return text
        self._statusProviderF(_providerF, error=bool(failed))
        self._syncInstalledPickerF()

    def _chainSectionF(self):
        # 標題與觸手跟隨面板一致（2026-11-14 使用者要求：兩個面板同名才不用重學）
        group = thTrGroupBoxF('wave.ui.tentacle_wave.controllers_selection_order')
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(layout)
        self.layout.addWidget(group)

        self.chainList = ThUiListWidget()
        self.chainList.setHeightFromSliderF(140)
        setKeyText(self.chainList, 'wave.ui.tentacle_wave.click_to_select_this_control_in_the_scene', 'toolTip')
        self.chainList.itemClicked.connect(self._selectChainItemF)
        layout.addWidget(self.chainList)

        # 列表高度滑桿：全專案統一放在清單**下方**（2026-11-13 使用者定案）
        self.listSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.listSlider.setRange(50, 600)
        self.listSlider.setValue(140)
        setKeyText(self.listSlider, 'wave.ui.tentacle_wave.drag_to_resize_the_list_above', 'toolTip')
        layout.addWidget(self.listSlider)
        self.listSlider.valueChanged.connect(self.chainList.setHeightFromSliderF)

        _, chainButtons = thUiButtonRowF(layout, [
            ('wave.ui.tentacle_wave.load_selection', self._loadSelectionF, 1),
            ('wave.ui.tentacle_wave.extend_downstream', self._loadNamingChainF, 1),
            ('wave.ui.tentacle_wave.select_chain', self._selectChainF, 1),
        ])
        setKeyText(chainButtons[1], 'wave.ui.tentacle_wave.extend_this_chain_to_the_next_controller_by_nami', 'toolTip')
        setKeyText(chainButtons[2], 'wave.ui.tentacle_wave.select_the_controllers_in_the_list_in_the_scene', 'toolTip')
        maxButtonWidth = max(b.sizeHint().width() for b in chainButtons)
        for chainButton in chainButtons:
            chainButton.setMinimumWidth(maxButtonWidth)

        row2 = QtWidgets.QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(row2)

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.root_controller')
        row2.addWidget(label)

        self.rootEdit = ThUiElidedLineEdit()
        self.rootEdit.setReadOnly(True)
        setKeyText(self.rootEdit, 'wave.ui.tentacle_wave.not_set', 'placeholderText')
        row2.addWidget(self.rootEdit, 1)

        # 建立時的彎曲軸：控制器不一定沿 X 串，選錯軸會變成扭轉
        # （2026-11-13 使用者要求排在「根控制器」正下方）
        row4 = QtWidgets.QHBoxLayout()
        row4.setContentsMargins(0, 0, 0, 0)
        row4.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(row4)

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.main_bend_axis')
        row4.addWidget(label)

        self.axisCombo = ThUiComboBox()
        for value, text in CREATE_AXIS_ITEMS:
            addTrItem(self.axisCombo, text, value)
        setKeyText(self.axisCombo, 'wave.ui.tentacle_wave.the_group_local_axis_auto_measures_the_chain_and', 'toolTip')
        row4.addWidget(self.axisCombo, 1)

        self.groupCheck = thTrCheckBoxF('wave.ui.tentacle_wave.auto_create_groups')
        self.groupCheck.setChecked(True)
        setKeyText(self.groupCheck, 'wave.ui.tentacle_wave.on_insert_a_ctrl_wave_group_above_each_controlle', 'toolTip')
        layout.addWidget(self.groupCheck)

        row3 = QtWidgets.QHBoxLayout()
        row3.setContentsMargins(0, 0, 0, 0)
        row3.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(row3)

        self.applyButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.install_update')
        setKeyText(self.applyButton, 'wave.ui.tentacle_wave.install_the_wave_on_the_listed_chain_updates_whi', 'toolTip')
        self.applyButton.clicked.connect(self._applyChainF)
        row3.addWidget(self.applyButton)

        self.removeButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.remove')
        self.removeButton.clicked.connect(self._removeChainF)
        row3.addWidget(self.removeButton)

        self.clearButton = ThUiAppPushButton(tr_key='wave.ui.labels.label_reset')
        setKeyText(self.clearButton, 'wave.ui.tentacle_wave.reset_list_parameters_and_status_resets_this_pan', 'toolTip')
        self.clearButton.clicked.connect(self._clearUiF)
        row3.addWidget(self.clearButton)

        self.rebuildButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.rebuild')
        setKeyText(self.rebuildButton, 'wave.ui.tentacle_wave.press_this_after_adding_or_removing_a_segment_or', 'toolTip')
        self.rebuildButton.clicked.connect(self._rebuildF)
        row3.addWidget(self.rebuildButton)

    def _statusSectionF(self):
        """狀態訊息：放在「鏈」group box **外面**（與觸手跟隨面板一致）。

        2026-11-14 使用者要求：狀態訊息留在「鏈」群組框裡時，被邊框框住看起來
        像在講清單本身，而且可用寬度還要扣掉群組內距。改成一條獨立的資訊列，
        排在「鏈」與「第 1 層」之間。
        """
        self.statusLabel = ThUiLabelAnnotation('')
        self.statusLabel.setWordWrap(True)
        # 狀態列印的是完整節點／表達式名（沒有空白，wordWrap 斷不開），
        # 不能讓它用自己的最小寬去決定版面寬度，否則視窗會被那串字撐開。
        self.statusLabel.setMinimumWidth(0)
        self.statusLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.statusLabel)

    def _layerSectionF(self, parentLayout, title, specs, enableAttr, axisAttr,
                       layer=1, titleParams=None):
        group, layout = thUiSectionF(
            parentLayout, title_key=title)
        setKeyText(group, title, 'title', **(titleParams or {}))

        enable = thTrCheckBoxF('wave.ui.tentacle_wave.enable_this_layer')
        enable.toggled.connect(
            lambda value, attr=enableAttr: self._writeF(attr, 1.0 if value else 0.0))
        layout.addWidget(enable)
        self._rows[enableAttr] = enable

        legacyRows = []
        for attr, label, hardMin, hardMax, softMin, softMax, decimals in specs:
            row = _SliderRow(
                label, hardMin, hardMax, softMin, softMax, decimals,
                onValueChanged=lambda value, key=attr: self._writeF(key, value),
                onEmitStart=self._undoOpenF, onEmitEnd=self._undoCloseF)
            layout.addWidget(row)
            self._rows[attr] = row
            if attr.endswith('Amp') or attr.endswith('Phase'):
                legacyRows.append(row)

        axisRow = QtWidgets.QWidget()
        axisLayout = QtWidgets.QHBoxLayout()
        axisLayout.setContentsMargins(0, 0, 0, 0)
        axisLayout.setSpacing(2 * ThUiConfig.pxSize)
        axisRow.setLayout(axisLayout)
        layout.addWidget(axisRow)
        # 標籤跟著整列一起停用，才會和其他參數列一樣變灰
        self._fieldRows.append(axisRow)

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.axis')
        axisLayout.addWidget(label)

        combo = ThUiComboBox()
        for value, text in AXIS_ITEMS:
            addTrItem(combo, text, value)
        combo.currentIndexChanged.connect(
            lambda index, key=axisAttr, box=combo: self._writeF(key, box.itemData(index)))
        axisLayout.addWidget(combo, 1)
        self._rows[axisAttr] = combo

        # 軸模式：整層 legacy（沿用上面那個軸）或三軸各自（X／Y／Z 各自振幅相位）
        modeRow = QtWidgets.QWidget()
        modeLayout = QtWidgets.QHBoxLayout()
        modeLayout.setContentsMargins(0, 0, 0, 0)
        modeLayout.setSpacing(2 * ThUiConfig.pxSize)
        modeRow.setLayout(modeLayout)
        layout.addWidget(modeRow)
        self._fieldRows.append(modeRow)
        self._modeRows.append(modeRow)

        modeLabel = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.axis_mode')
        modeLayout.addWidget(modeLabel)

        modeCombo = ThUiComboBox()
        for value, text in TRI_MODE_ITEMS:
            addTrItem(modeCombo, text, value)
        setKeyText(modeCombo, 'wave.ui.tentacle_wave.whole_layer_reuse_the_axis_above_per_axis_x_y_z', 'toolTip')
        modeCombo.currentIndexChanged.connect(
            lambda index, num=layer: self._triChangedF(num, index))
        modeLayout.addWidget(modeCombo, 1)
        self._triCombos[layer] = modeCombo

        triRows = []
        for attr, label, hardMin, hardMax, softMin, softMax, decimals in \
                layerTriSpecsF(layer):
            row = _SliderRow(
                label, hardMin, hardMax, softMin, softMax, decimals,
                onValueChanged=lambda value, key=attr: self._writeF(key, value),
                onEmitStart=self._undoOpenF, onEmitEnd=self._undoCloseF)
            layout.addWidget(row)
            self._rows[attr] = row
            triRows.append(row)
        self._legacyRows[layer] = legacyRows
        self._triRows[layer] = triRows
        self._updateTriVisibilityF(layer, False)

        # 權重窗口（只給第 1 層用的兩個屬性在第 1 層出現）
        if enableAttr == 'waveEnable':
            # 上面是波形參數（軸向／軸模式），下面是作用範圍（起點／終點），
            # 中間隔一條線，兩組才不會看起來是同一組
            layout.addWidget(ThUiSeparationLine('H'))
            for attr, label in (
                    ('waveStart', 'wave.ui.tentacle_wave.start'),
                    ('waveEnd', 'wave.ui.tentacle_wave.end')):
                row = _SliderRow(
                    label, 0.0, 1.0, 0.0, 1.0, 2,
                    onValueChanged=lambda value, key=attr: self._writeF(key, value),
                    onEmitStart=self._undoOpenF, onEmitEnd=self._undoCloseF)
                layout.addWidget(row)
                self._rows[attr] = row

        return group

    # ---------------------------------------------------------- 層數

    def _layerCountSectionF(self):
        """層數控制：2–4 層。改它會就地重建表達式（不拆波動、不掉 key）。"""
        group = thTrGroupBoxF('wave.ui.tentacle_wave.layers')
        outer = QtWidgets.QVBoxLayout()
        outer.setContentsMargins(
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize)
        outer.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(outer)
        self.layout.addWidget(group)

        rowWidget = QtWidgets.QWidget()
        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        rowWidget.setLayout(layout)
        outer.addWidget(rowWidget)
        self._fieldRows.append(rowWidget)
        self._layerCountRow = rowWidget

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.active_at_once')
        layout.addWidget(label)

        self.layerCountCombo = ThUiComboBox()
        for value, _layer in LAYER_COUNT_ITEMS:
            addTrItem(self.layerCountCombo, 'wave.ui.module.d_layers', value, p0=value)
        setKeyText(self.layerCountCombo, 'wave.ui.tentacle_wave.layers_3_and_4_are_created_on_demand_lowering_th', 'toolTip')
        self.layerCountCombo.currentIndexChanged.connect(self._layersChangedF)
        layout.addWidget(self.layerCountCombo, 1)

    def _updateLayerVisibilityF(self, count):
        """只顯示目前層數用得到的層（第 3、4 層）。"""
        for layer, group in (getattr(self, '_layerGroups', None) or {}).items():
            group.setVisible(int(layer) <= int(count))

    def _layersChangedF(self, index):
        if self._syncing or not self._root:
            return
        count = self.layerCountCombo.itemData(index)
        if count is None:
            return
        count = int(count)
        self._stopPreviewForChangeF()
        self._undoOpenF()
        try:
            out = tw.thSetWaveLayersF(self._root, count)
        except Exception as exc:  # pragma: no cover - 動作失敗要講清楚
            self._statusKeyF('wave.ui.tentacle_wave.changing_the_layer_count_failed_s_fmt', p0=exc, error=True)
            self.refreshF()
            return
        finally:
            self._undoCloseF()
        self._updateLayerVisibilityF(count)
        self.refreshF()
        pruned = list(out.get('prunedLayers') or [])
        kept = list(out.get('keptLayers') or [])

        def _providerF(_count=count, _pruned=pruned, _kept=kept):
            text = tr('wave.ui.tentacle_wave.layer_count_set_to_d_the_expression_was_rebuilt_fmt', p0=_count)
            if _pruned:
                text += tr('wave.ui.tentacle_wave.layer_s_had_no_keys_so_its_attributes_were_delet_fmt',
                           p0='、'.join(str(layer) for layer in _pruned))
            if _kept:
                text += tr('wave.ui.tentacle_wave.layer_s_has_keys_so_its_attributes_were_kept_fmt',
                           p0='、'.join(str(layer) for layer in _kept))
            return text
        self._statusProviderF(_providerF)

    def _updateTriVisibilityF(self, layer, tri):
        """三軸模式：legacy 的振幅／相位列收起來，改顯示 X／Y／Z 六列（反之亦然）。"""
        for row in (self._legacyRows.get(layer) or []):
            row.setVisible(not tri)
        for row in (self._triRows.get(layer) or []):
            row.setVisible(bool(tri))

    def _triChangedF(self, layer, index):
        if self._syncing or not self._root:
            return
        combo = self._triCombos.get(layer)
        if combo is None:
            return
        enabled = bool(combo.itemData(index))
        self._stopPreviewForChangeF()
        self._undoOpenF()
        try:
            result = tw.thSetWaveTriModeF(self._root, layer, enabled)
        except Exception as exc:  # pragma: no cover - 動作失敗要講清楚
            self._statusKeyF('wave.ui.tentacle_wave.switching_the_axis_mode_failed_s_fmt', p0=exc, error=True)
            self.refreshF()
            return
        finally:
            self._undoCloseF()
        self._updateTriVisibilityF(layer, enabled)
        self.refreshF()
        seeded = list(result.get('seededAmps') or [])

        def _providerF(_layer=layer, _enabled=bool(enabled), _seeded=seeded):
            if _seeded:
                return tr('wave.ui.tentacle_wave.layer_d_set_to_s_all_tri_amps_were_0_seeded_s_fr_fmt',
                          p0=_layer, p1=tr('wave.ui.tentacle_wave.per_axis'),
                          p2='、'.join(_seeded))
            modeText = (tr('wave.ui.tentacle_wave.per_axis') if _enabled
                        else tr('wave.ui.tentacle_wave.whole_layer_one_axis'))
            return tr('wave.ui.tentacle_wave.layer_d_set_to_s_the_expression_was_rebuilt_in_p_fmt',
                      p0=_layer, p1=modeText)
        self._statusProviderF(_providerF)

    def _rebuildF(self):
        """手動重建：鏈加減了節點、或直接在 Channel Box 改了軸模式之後按這個。"""
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.this_chain_has_no_wave_installed_load_selection', error=True)
            return
        self._stopPreviewForChangeF()
        self._undoOpenF()
        try:
            info = tw.thRebuildTentacleWaveF(self._root)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._statusKeyF('wave.ui.tentacle_wave.rebuild_failed_s_fmt', p0=exc, error=True)
            self.refreshF()
            return
        finally:
            self._undoCloseF()
        self.refreshF()
        target = {
            'control': tr('wave.ui.tentacle_wave.the_controllers'),
            'group': tr('wave.ui.tentacle_wave.the_chain_grp3_group'),
            'wave': tr('wave.ui.tentacle_wave.the_wave_group'),
        }.get(info.get('targetKind'), info.get('targetKind'))
        self._statusKeyF('wave.ui.tentacle_wave.rebuilt_s_d_segments_d_layers_target_s_attribute_fmt', p0=info['expression'], p1=len(info['groups']), p2=info['layers'], p3=target)

    def _actionSectionF(self):
        group = thTrGroupBoxF('wave.ui.tentacle_wave.preview_and_presets')
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(layout)
        self.layout.addWidget(group)

        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(row)

        for preset, label in PRESET_BUTTONS:
            button = ThUiAppPushButton(tr_key=label)
            setKeyText(button, 'wave.ui.tentacle_wave.apply_preset_s_fmt', 'toolTip', p0=preset)
            button.clicked.connect(lambda _=False, name=preset: self._applyPresetF(name))
            row.addWidget(button)

        self.previewButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.preview_phase')
        setKeyText(self.previewButton, 'wave.ui.tentacle_wave.temporarily_sweeps_the_phase_of_every_active_lay', 'toolTip')
        self.previewButton.clicked.connect(self._togglePreviewF)
        layout.addWidget(self.previewButton)

        line = ThUiSeparationLine('H')
        layout.addWidget(line)

        # 播放方向：波沿鏈前進的方向（正式動畫也吃這個，不只是預覽）
        dirRow = QtWidgets.QWidget()
        dirLayout = QtWidgets.QHBoxLayout()
        dirLayout.setContentsMargins(0, 0, 0, 0)
        dirLayout.setSpacing(2 * ThUiConfig.pxSize)
        dirRow.setLayout(dirLayout)
        layout.addWidget(dirRow)
        self._fieldRows.append(dirRow)

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.playback_direction')
        dirLayout.addWidget(label)

        self.directionCombo = ThUiComboBox()
        for value, text in DIRECTION_ITEMS:
            addTrItem(self.directionCombo, text, value)
        # 未載入／清空時的顯示值＝屬性預設（2026-11-13 起預設反向），
        # 要在接 currentIndexChanged 之前設好，否則會被當成使用者切換而寫場景
        default = int(round(float(_ATTR_DEFAULTS.get('waveDirection', 0))))
        index = self.directionCombo.findData(default)
        self.directionCombo.setCurrentIndex(index if index >= 0 else 0)
        setKeyText(self.directionCombo, 'wave.ui.tentacle_wave.forward_as_the_phase_increases_the_wave_travels', 'toolTip')
        self.directionCombo.currentIndexChanged.connect(
            lambda index: self._writeF(
                'waveDirection', self.directionCombo.itemData(index)))
        dirLayout.addWidget(self.directionCombo, 1)
        self._rows['waveDirection'] = self.directionCombo

        speedRow = QtWidgets.QWidget()
        speedLayout = QtWidgets.QHBoxLayout()
        speedLayout.setContentsMargins(0, 0, 0, 0)
        speedLayout.setSpacing(2 * ThUiConfig.pxSize)
        speedRow.setLayout(speedLayout)
        layout.addWidget(speedRow)

        label = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.preview_speed')
        speedLayout.addWidget(label)

        self.speedSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.speedSlider.setRange(1, 30)
        self.speedSlider.setValue(6)
        setKeyText(self.speedSlider, 'wave.ui.tentacle_wave.degrees_per_frame_preview_converts_it_to_real_ti', 'toolTip')
        speedLayout.addWidget(self.speedSlider, 1)

        # 先建立 QLabel，下一行立刻由 _updateSpeedLabelF 綁到帶 {p0} 的速度值 key
        self.speedLabel = thTrLabelF('wave.ui.tentacle_wave.preview_speed')
        speedLayout.addWidget(self.speedLabel)
        self._updateSpeedLabelF(6)
        self.speedSlider.valueChanged.connect(self._updateSpeedLabelF)

    def _bakeSectionF(self):
        """烘焙：把波動結果寫成 rotate 關鍵影格，並暫停表達式（與觸手跟隨同一套做法）。"""
        group = thTrGroupBoxF('wave.ui.tentacle_wave.bake')
        outer = QtWidgets.QVBoxLayout()
        outer.setContentsMargins(
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize)
        outer.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(outer)
        self.layout.addWidget(group)
        self._bakeGroup = group

        rowRange = QtWidgets.QHBoxLayout()
        rowRange.setContentsMargins(0, 0, 0, 0)
        rowRange.setSpacing(2 * ThUiConfig.pxSize)
        outer.addLayout(rowRange)

        startLabel = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.start_frame')
        self._fieldRows.append(startLabel)
        rowRange.addWidget(startLabel)
        self.bakeStartSpin = ThUiSpinBox(min_=-10000, max_=10000)
        rowRange.addWidget(self.bakeStartSpin)

        endLabel = ThUiFieldLabel(tr_key='wave.ui.tentacle_wave.end_frame')
        self._fieldRows.append(endLabel)
        rowRange.addWidget(endLabel)
        self.bakeEndSpin = ThUiSpinBox(min_=-10000, max_=10000)
        rowRange.addWidget(self.bakeEndSpin)
        try:
            self.bakeStartSpin.setValue(
                int(cmds.playbackOptions(q=True, min=True)))
            self.bakeEndSpin.setValue(
                int(cmds.playbackOptions(q=True, max=True)))
        except Exception:
            self.bakeStartSpin.setValue(1)
            self.bakeEndSpin.setValue(120)

        self.bakeLayerCheck = thTrCheckBoxF('wave.ui.tentacle_wave.bake_to_separate_anim_layer')
        setKeyText(self.bakeLayerCheck, 'wave.ui.tentacle_wave.existing_animation_on_the_base_layer_is_untouche', 'toolTip')
        outer.addWidget(self.bakeLayerCheck)

        rowButtons = QtWidgets.QHBoxLayout()
        rowButtons.setContentsMargins(0, 0, 0, 0)
        rowButtons.setSpacing(2 * ThUiConfig.pxSize)
        outer.addLayout(rowButtons)

        # 波動的動作只來自相位：沒有相位 key 就沒有東西可烤
        self.phaseKeyButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.create_phase_animation')
        setKeyText(self.phaseKeyButton, 'wave.ui.tentacle_wave.key_every_layer_s_phase_across_the_range_at_prev', 'toolTip')
        self.phaseKeyButton.clicked.connect(self._keyPhaseF)
        rowButtons.addWidget(self.phaseKeyButton)

        self.bakeButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.bake')
        setKeyText(self.bakeButton, 'wave.ui.tentacle_wave.bake_each_frame_in_the_range_to_rotate_keyframes', 'toolTip')
        self.bakeButton.clicked.connect(self._bakeF)
        rowButtons.addWidget(self.bakeButton)

        self.bakeClearButton = ThUiAppPushButton(tr_key='wave.ui.tentacle_wave.clear_bake')
        setKeyText(self.bakeClearButton, 'wave.ui.tentacle_wave.remove_only_the_keys_baked_by_this_tool_and_rest', 'toolTip')
        self.bakeClearButton.clicked.connect(self._clearBakeF)
        rowButtons.addWidget(self.bakeClearButton)

        self.bakeLabel = ThUiLabelAnnotation('')
        self.bakeLabel.setWordWrap(True)
        self.bakeLabel.setMinimumWidth(0)
        self.bakeLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        outer.addWidget(self.bakeLabel)

    def _stateTextF(self, state):
        if not state:
            return '', False
        kind = state[0]
        if kind == 'key':
            return tr(state[1], **state[2]), bool(state[3])
        if kind == 'provider':
            try:
                return state[1]() or '', bool(state[2])
            except Exception:
                return '', bool(state[2])
        return state[2] or '', bool(state[3])

    def _renderBakeLabelF(self):
        label = getattr(self, 'bakeLabel', None)
        if label is None:
            return
        text, error = self._stateTextF(getattr(self, '_bakeState', None))
        text = text or ''
        label.setText(_breakableTextF(text))
        label.setToolTip(text)
        label.setStyleSheet(
            'color: %s;' % (STATUS_COLOR_ERROR if error else STATUS_COLOR_OK))

    def _setBakeLabelF(self, text, error=False):
        self._bakeState = ('raw', '', text or '', bool(error))
        self._renderBakeLabelF()

    def _setBakeLabelKeyF(self, key, error=False, **params):
        self._bakeState = ('key', key, dict(params), bool(error))
        self._renderBakeLabelF()

    def _setBakeLabelProviderF(self, provider, error=False):
        self._bakeState = ('provider', provider, bool(error))
        self._renderBakeLabelF()

    def _syncBakeF(self, info):
        self._lastInfo = info
        mounted = bool(info)
        bake = (info or {}).get('bake') or {}
        self.bakeButton.setEnabled(mounted and not bake)
        self.bakeClearButton.setEnabled(bool(bake))
        for widget in (getattr(self, 'bakeStartSpin', None),
                       getattr(self, 'bakeEndSpin', None),
                       getattr(self, 'bakeLayerCheck', None)):
            if widget is not None:
                widget.setEnabled(mounted and not bake)
        if hasattr(self, 'phaseKeyButton'):
            self.phaseKeyButton.setEnabled(mounted and not bake)
        if bake.get('start') is None:
            self._bakeState = None
            self.bakeLabel.setText('')
            self.bakeLabel.setToolTip('')
            return
        start = int(bake.get('start', 0))
        end = int(bake.get('end', 0))
        frames = int(bake.get('frames', 0))
        paused = bool(bake.get('expression'))
        self._bakeState = (
            'key', 'wave.ui.tentacle_wave.baked_s_s_s_frames_s_fmt',
            {'p0': start, 'p1': end, 'p2': frames,
             'p3': (lambda: tr('wave.ui.tentacle_wave.expression_paused')) if paused else ''},
            False)
        self._renderBakeLabelF()

    def _keyPhaseF(self):
        """替目前作用層的相位打一段 0°→360° 的動畫（烘焙前的第一步）。"""
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.not_mounted_cannot_create_phase_animation', error=True)
            return
        start = int(self.bakeStartSpin.value())
        end = int(self.bakeEndSpin.value())
        if end <= start:
            self._statusKeyF('wave.ui.tentacle_wave.invalid_frame_range_s_s_needs_at_least_2_frames_fmt', p0=start, p1=end, error=True)
            return
        self._stopPreviewF()
        self._undoOpenF()
        try:
            out = tw.thKeyTentacleWavePhaseF(
                self._root, start, end,
                degreesPerFrame=float(self.speedSlider.value()))
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.failed_to_create_phase_animation_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.keyed_s_from_s_s_s_frame_s_frames_s_preview_spee_fmt', p0=out.get('start'), p1=out.get('end'), p2='、'.join(out.get('attrs') or []), p3=int(round(float(out.get('degreesPerFrame') or 0))), p4=out.get('frames'), p5=int(round(float(out.get('swing') or 0))))

    # ---------------------------------------------------------- 基本操作

    # ---------------------------------------------------------- 烘焙

    def _bakeF(self):
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.not_mounted_cannot_bake', error=True)
            return
        start = int(self.bakeStartSpin.value())
        end = int(self.bakeEndSpin.value())
        if end < start:
            self._statusKeyF('wave.ui.tentacle_wave.invalid_frame_range_s_s_fmt', p0=start, p1=end, error=True)
            return
        # 烘焙時會自己走到每一格：先把預覽停掉，否則相位會被預覽改動
        self._stopPreviewF()
        self._undoOpenF()
        try:
            result = tw.thBakeTentacleWaveF(
                self._root, start, end, layer=self.bakeLayerCheck.isChecked())
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.bake_failed_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        self.refreshF()
        if not result.get('ok'):
            msg = result.get('message', '')
            self._statusKeyF('wave.ui.tentacle_wave.not_baked_s_fmt', p0=msg, error=True)
            self._setBakeLabelKeyF('wave.ui.tentacle_wave.not_baked_s_fmt', p0=msg, error=True)
            return
        self._statusKeyF('wave.ui.tentacle_wave.baked_s_s_s_frames_expression_paused_fmt', p0=result.get('start'), p1=result.get('end'), p2=result.get('frames'))

    def _clearBakeF(self):
        if not self._root:
            return
        self._undoOpenF()
        try:
            result = tw.thClearTentacleWaveBakeF(self._root)
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.failed_to_clear_bake_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        self.refreshF()
        if result.get('cleared'):
            self._statusKeyF('wave.ui.tentacle_wave.bake_cleared_expression_restored')
        else:
            self._statusKeyF('wave.ui.tentacle_wave.no_bake_result_to_clear')

    def _undoOpenF(self):
        try:
            cmds.undoInfo(openChunk=True)
        except Exception:
            pass

    def _undoCloseF(self):
        try:
            cmds.undoInfo(closeChunk=True)
        except Exception:
            pass

    def _renderStatusF(self):
        text, error = self._stateTextF(getattr(self, '_statusState', None))
        text = text or ''
        self.statusLabel.setText(_breakableTextF(text))
        self.statusLabel.setToolTip(text)
        color = STATUS_COLOR_ERROR if error else STATUS_COLOR_OK
        self.statusLabel.setStyleSheet('color: %s;' % color)

    def _statusF(self, text, error=False):
        self._statusState = ('raw', '', text or '', bool(error))
        self._renderStatusF()

    def _statusKeyF(self, key, error=False, **params):
        self._statusState = ('key', key, dict(params), bool(error))
        self._renderStatusF()

    def _statusProviderF(self, provider, error=False):
        self._statusState = ('provider', provider, bool(error))
        self._renderStatusF()

    def _onLanguageChangedF(self):
        self._alignFieldLabelsF()
        self._renderStatusF()
        self._renderBakeLabelF()

    def _setChainListF(self, nodes):
        self.chainList.clear()
        if not nodes:
            placeholder = thTrListItemF('wave.ui.tentacle_wave.no_chain_loaded_select_root_to_tip_then_press_lo')
            placeholder.setFlags(QtCore.Qt.ItemIsEnabled)
            # 佔位文字顏色交給標準 palette（disabled 文字色），不寫死 QColor
            placeholder.setForeground(self.chainList.palette().brush(
                QtGui.QPalette.Disabled, QtGui.QPalette.Text))
            self.chainList.addItem(placeholder)
            registerTrWidget(self.chainList)
            self.controlsLabelF([])
            if hasattr(self, 'applyButton'):
                self.applyButton.setEnabled(False)
            return
        fullNodes = [_fullNodeF(node) for node in nodes]
        for i, node in enumerate(fullNodes):
            item = QtWidgets.QListWidgetItem(
                '%02d  %s' % (i + 1, _shortNameF(node)))
            # 完整節點名放在 item 上：點清單與選取都用完整名字
            item.setData(QtCore.Qt.UserRole, node)
            item.setToolTip(node)
            self.chainList.addItem(item)
        self.controlsLabelF(fullNodes)
        if hasattr(self, 'applyButton'):
            self.applyButton.setEnabled(len(fullNodes) >= 2)

    def _selectChainItemF(self, item):
        """點清單裡的某一節 → 在場景選取那顆控制器（單選，取代目前選取）。

        跟「列表工具/ 選擇集」一致：點列表＝在場景選它。清單的顯示文字是
        短名，真正拿去 ``cmds.select`` 的是存在 ``UserRole`` 的完整節點名。
        """
        node = item.data(QtCore.Qt.UserRole) if item is not None else None
        if not node:      # 佔位列（還沒讀取鏈）沒有節點，點了什麼都不做
            return
        if not cmds.objExists(node):
            self._statusKeyF('wave.ui.tentacle_wave.s_is_no_longer_in_the_scene_press_rescan_fmt', p0=node, error=True)
            return
        cmds.select(node, r=True)
        self._statusKeyF('wave.ui.tentacle_wave.selected_s_in_the_scene_fmt', p0=node)

    def _selectChainF(self):
        """在場景一次選起清單中的整條鏈（根 → 尾，依清單順序）。"""
        names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                 for i in range(self.chainList.count())]
        names = [n for n in names if n and cmds.objExists(n)]
        if not names:
            self._statusKeyF('wave.ui.tentacle_wave.none_of_the_controllers_in_the_list_exist_in_the', error=True)
            return
        cmds.select(names, r=True)
        self._statusKeyF('wave.ui.tentacle_wave.selected_d_joints_in_the_scene_fmt', p0=len(names))

    def controlsLabelF(self, nodes):
        self._controls = list(nodes or [])
        self._root = self._controls[0] if self._controls else None
        self.rootEdit.setText(self._root or '')

    # ---------------------------------------------------------- 鏈來源

    def _loadSelectionF(self):
        self._stopPreviewForChangeF()
        try:
            nodes = tw.thGetSelectedChainF()
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.loading_the_selection_failed_s_fmt', p0=exc, error=True)
            return
        if not nodes or len(nodes) < 2:
            self._statusKeyF('wave.ui.tentacle_wave.fewer_than_two_segments_selected_select_the_cont', error=True)
            return
        self._setChainListF(nodes)
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.loaded_d_segments_root_to_tip_fmt', p0=len(nodes))

    def _loadNamingChainF(self):
        self._stopPreviewForChangeF()
        sel = cmds.ls(sl=True, type='transform') or []
        if not sel:
            self._statusKeyF('wave.ui.tentacle_wave.select_a_controller_on_the_chain_first', error=True)
            return
        try:
            chain = tw.thGetWaveChainF(sel[0])
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.getting_the_chain_failed_s_fmt', p0=exc, error=True)
            return
        controls = chain.get('controls') or []
        if len(controls) < 2:
            self._statusKeyF('wave.ui.tentacle_wave.the_naming_convention_found_only_d_segments_sele_fmt', p0=len(controls), error=True)
            return
        self._setChainListF(controls)
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.naming_convention_found_d_segments_s_fmt', p0=len(controls), p1=chain.get('grpSuffix', '_grp3'))

    # ---------------------------------------------------------- 掛載／拆除

    def _applyChainF(self):
        if len(self._controls) < 2:
            self._statusKeyF('wave.ui.tentacle_wave.press_load_selection_to_set_the_chain_first', error=True)
            return
        self._stopPreviewForChangeF()
        controls = list(self._controls)
        self._undoOpenF()
        try:
            axis = self.axisCombo.currentData() or None
            createGroup = self.groupCheck.isChecked()
            groups = None
            if not createGroup:
                # 保留既有 <ctrl>_grp3 驅動目標（有 key 的控制器本身不能讓表達式接管）
                try:
                    groups = tw.thResolveWaveGroupsF(controls)
                except Exception:
                    groups = None
            kwargs = dict(
                rootCtrl=self._root,
                controls=controls,
                createGroup=createGroup,
                axis=axis,
                layers=(self.layerCountCombo.currentData()
                        if hasattr(self, 'layerCountCombo') else None),
                replace=True)
            if groups:
                kwargs['groups'] = groups
            info = tw.thAddTentacleWaveF(**kwargs)
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.install_failed_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        # layer 模式插完群組，控制器路徑會變；一律用工具回傳的「現在路徑」。
        # 不要自己拿舊的 _root 當根：那會讓面板以為沒掛上。
        self._setChainListF(info.get('controls') or [info.get('root')])
        if not cmds.objExists(self._root or ''):
            self._root = info.get('root')
            self.rootEdit.setText(self._root or '')
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.installed_s_s_mode_d_joints_chain_axis_s_bend_ax_fmt', p0=info.get('expression'), p1=info.get('mode'), p2=len(info.get('groups') or []), p3=info.get('chainAxis') or '?', p4=info.get('axis'))

    def _removeChainF(self):
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.no_root_controller_was_specified', error=True)
            return
        self._stopPreviewForChangeF()
        # 拆之前先記身分：layer 模式拆完群組，根與控制器路徑都會變回原位
        info = tw.thGetTentacleWaveInfoF(self._root)
        rootUuid = (info or {}).get('rootUuid')
        controlUuids = (info or {}).get('controlUuids') or []
        self._undoOpenF()
        try:
            removed = tw.thRemoveTentacleWaveF(self._root)
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.remove_failed_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        if not removed:
            self._statusKeyF('wave.ui.tentacle_wave.no_wave_is_attached_here_so_nothing_was_removed', error=True)
            return
        newRoot = ((cmds.ls(rootUuid, long=True) or [None])[0]
                   if rootUuid else None)
        chain = [p for p in ((cmds.ls(u, long=True) or [None])[0]
                             for u in controlUuids) if p]
        if newRoot:
            self._root = newRoot
            self.rootEdit.setText(newRoot)
            self._setChainListF(chain or [newRoot])
        else:
            self._setChainListF([])
        self.refreshF()
        self._statusKeyF('wave.ui.tentacle_wave.removed_wave_auto_created_groups_and_wave_attrib')

    def _updateSpeedLabelF(self, value):
        """預覽速度數值（度／frame）走語意 key，切語言時由 i18n binding 重算。"""
        setKeyText(self.speedLabel, 'wave.ui.tentacle_wave.degrees_per_frame_fmt',
                   'text', p0=int(value))

    def _runF(self):
        """主要動作：安裝 / 更新清單中的鏈（對齊新工具 _runF 慣例）。"""
        self._applyChainF()

    def _resetF(self):
        """重置：清空清單、參數與狀態（只動面板，不動場景）。"""
        self._clearUiF()

    def _clearUiF(self):
        """重置：清單、參數、烘焙/層數/預覽控制全部回初始（只動面板，不動場景）。"""
        self._stopPreviewForChangeF()
        self._previewBase = {}
        self._syncing = True
        try:
            self._setChainListF([])
            self.axisCombo.setCurrentIndex(0)
            for attr, widget in self._rows.items():
                default = _ATTR_DEFAULTS.get(attr, 0.0)
                if isinstance(widget, QtWidgets.QComboBox):
                    index = widget.findData(int(round(float(default))))
                    widget.setCurrentIndex(index if index >= 0 else 0)
                elif isinstance(widget, QtWidgets.QCheckBox):
                    widget.setChecked(bool(round(float(default))))
                else:
                    widget.setValueF(default)
                widget.setEnabled(False)
            if hasattr(self, 'layerCountCombo'):
                index = self.layerCountCombo.findData(tw.MIN_LAYERS)
                self.layerCountCombo.setCurrentIndex(index if index >= 0 else 0)
                self.layerCountCombo.setEnabled(False)
            for layer, combo in (getattr(self, '_triCombos', None) or {}).items():
                combo.setCurrentIndex(0)
                combo.setEnabled(False)
                self._updateTriVisibilityF(layer, False)
            self._updateLayerVisibilityF(tw.MIN_LAYERS)
            if hasattr(self, 'groupCheck'):
                self.groupCheck.setChecked(True)
            if hasattr(self, 'speedSlider'):
                self.speedSlider.setValue(6)
            if hasattr(self, 'speedLabel'):
                self._updateSpeedLabelF(6)
            if hasattr(self, 'bakeStartSpin'):
                try:
                    self.bakeStartSpin.setValue(
                        int(cmds.playbackOptions(q=True, min=True)))
                    self.bakeEndSpin.setValue(
                        int(cmds.playbackOptions(q=True, max=True)))
                except Exception:
                    self.bakeStartSpin.setValue(1)
                    self.bakeEndSpin.setValue(120)
                self.bakeLayerCheck.setChecked(False)
            if hasattr(self, 'rebuildButton'):
                self.rebuildButton.setEnabled(False)
            self._setFieldRowsEnabledF(False)
            self.previewButton.setEnabled(False)
            self.removeButton.setEnabled(False)
            if hasattr(self, 'bakeButton'):
                self.bakeButton.setEnabled(False)
                self.bakeClearButton.setEnabled(False)
                for widget in (getattr(self, 'bakeStartSpin', None),
                               getattr(self, 'bakeEndSpin', None),
                               getattr(self, 'bakeLayerCheck', None)):
                    if widget is not None:
                        widget.setEnabled(False)
                if hasattr(self, 'phaseKeyButton'):
                    self.phaseKeyButton.setEnabled(False)
                self.bakeLabel.setText('')
            if hasattr(self, 'applyButton'):
                self.applyButton.setEnabled(False)
        finally:
            self._syncing = False
        self._statusKeyF('wave.ui.tentacle_wave.reset_list_and_parameters_restored_to_defaults_s')

    # ---------------------------------------------------------- 屬性讀寫

    def _upgradeAttrsF(self):
        """舊場景缺新屬性時，就地重掛一次（值沿用）把屬性補齊。

        回傳重掛後的根路徑（失敗回 None）。layer 模式重掛會換一次路徑，
        UI 一定要跟著換，否則後面寫屬性、按移除都會寫到舊路徑。
        """
        if not self._root:
            return None
        if self._previewTimer.isActive() or self._previewBase:
            self._stopPreviewF(refresh=False)
        try:
            info = tw.thGetTentacleWaveInfoF(self._root)
        except Exception:
            return None
        if not info:
            return None
        try:
            result = tw.thAddTentacleWaveF(
                rootCtrl=info.get('root') or self._root,
                createGroup=(info.get('mode') == 'layer'),
                replace=True)
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.updating_the_legacy_attributes_failed_s_fmt', p0=exc, error=True)
            return None
        if result.get('controls'):
            self._setChainListF(result['controls'])
        if result.get('root'):
            self._root = result['root']
            self.rootEdit.setText(self._root)
        return self._root

    def _writeF(self, attr, value):
        if self._syncing:
            return
        root = self._root
        if not root or not cmds.objExists(root):
            return
        upgraded = False
        if not cmds.attributeQuery(attr, n=root, ex=True):
            # 舊場景沒有新屬性（例如 waveDirection）：就地補上再一次寫入，
            # 不要讓使用者看到「改了沒反應」。
            self._stopPreviewForChangeF()
            newRoot = self._upgradeAttrsF()
            if newRoot:
                root = newRoot
            if not newRoot or not cmds.attributeQuery(attr, n=root, ex=True):
                self._statusKeyF('wave.ui.tentacle_wave.this_scene_s_wave_is_an_old_version_missing_s_pr_fmt', p0=attr, error=True)
                return
            upgraded = True
        plug = '%s.%s' % (root, attr)
        try:
            try:
                attrType = cmds.getAttr(plug, type=True)
            except Exception:
                attrType = ''
            if (attr in ('waveAxis', 'wave2Axis', 'wave3Axis', 'wave4Axis',
                         'waveDirection') or attrType == 'enum'):
                cmds.setAttr(plug, int(round(float(value))))
            else:
                cmds.setAttr(plug, float(value))
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.writing_s_failed_s_fmt', p0=attr, p1=exc, error=True)
            return
        if upgraded:
            self.refreshF()
            self._statusKeyF('wave.ui.tentacle_wave.added_the_new_attributes_and_applied_s_s_fmt', p0=attr, p1=round(float(value), 3))
        else:
            self._statusKeyF('wave.ui.tentacle_wave.applied_s_s_fmt', p0=attr, p1=round(float(value), 3))

    # ---------------------------------------------------------- 重新整理

    def refreshF(self):
        """從場景重新讀取：有沒有掛波動、參數值、鏈清單。"""
        # _root 空但場景已有安裝（開窗／重新掃描／嵌入主工具第一次顯示）→ 載入 picker 選中的那套
        if not self._root or not cmds.objExists(self._root):
            self._loadInstalledFromPickerF()
        root = self._root
        info = None
        if root and cmds.objExists(root):
            try:
                info = tw.thGetTentacleWaveInfoF(root)
            except Exception as exc:  # pragma: no cover
                self._statusKeyF('wave.ui.tentacle_wave.reading_the_state_failed_s_fmt', p0=exc, error=True)

        self._syncing = True
        try:
            if info and info.get('controls'):
                self._setChainListF(info.get('controls'))
            elif not self._controls:
                self._setChainListF([])
            mounted = info is not None
            baked = bool(info and info.get('bake'))

            for attr, widget in self._rows.items():
                if attr in ('waveAxis', 'wave2Axis', 'wave3Axis', 'wave4Axis',
                            'waveDirection'):
                    value = int(round(float(_readAttrF(root, attr))))
                    index = widget.findData(value)
                    widget.setCurrentIndex(index if index >= 0 else 0)
                    widget.setEnabled(mounted)
                elif attr in ('waveEnable', 'wave2Enable', 'wave3Enable', 'wave4Enable'):
                    widget.setChecked(bool(round(float(_readAttrF(root, attr)))))
                    widget.setEnabled(mounted)
                else:
                    widget.setValueF(_readAttrF(root, attr))
                    widget.setEnabled(mounted)

            self._setFieldRowsEnabledF(mounted)
            if self._layerCountRow is not None:
                self._layerCountRow.setEnabled(mounted and not baked)
            for modeRow in getattr(self, '_modeRows', None) or []:
                modeRow.setEnabled(mounted and not baked)

            if hasattr(self, 'layerCountCombo'):
                count = int(round(float(_readAttrF(root, 'waveLayerCount'))))
                count = max(tw.MIN_LAYERS, min(count, tw.MAX_LAYERS))
                index = self.layerCountCombo.findData(count)
                if index >= 0:
                    self.layerCountCombo.setCurrentIndex(index)
                self.layerCountCombo.setEnabled(mounted and not baked)
                self._updateLayerVisibilityF(count if mounted else tw.MIN_LAYERS)

            for layer, combo in (getattr(self, '_triCombos', None) or {}).items():
                mode = int(round(float(_readAttrF(
                    root, tw._layerPrefixF(layer) + tw.AXIS_MODE_SUFFIX))))
                index = combo.findData(mode)
                if index >= 0:
                    combo.setCurrentIndex(index)
                combo.setEnabled(mounted and not baked)
                self._updateTriVisibilityF(layer, bool(mode))

            if hasattr(self, 'rebuildButton'):
                self.rebuildButton.setEnabled(mounted and not baked)

            self.previewButton.setEnabled(mounted and not baked)
            self.removeButton.setEnabled(mounted)
            if hasattr(self, 'applyButton'):
                self.applyButton.setEnabled(len(self._controls) >= 2)
            if hasattr(self, 'bakeButton'):
                self._syncBakeF(info)
        finally:
            self._syncing = False

        # 最上面「場景中已安裝的效果」也要跟著更新：按「安裝 / 更新」「移除」
        # 之後如果還要手動按「重新掃描」，那顆按鈕的提示（「用腳本裝完沒有自動
        # 更新時按」）就自相矛盾，使用者也會以為沒裝上（2026-11-14 秘書退回）。
        self._syncInstalledPickerF()

        if info is None:
            if root and not cmds.objExists(root):
                self._statusKeyF('wave.ui.tentacle_wave.root_controller_s_is_no_longer_in_the_scene_move_fmt', p0=root, error=True)
            elif self._controls:
                self._statusKeyF('wave.ui.tentacle_wave.this_chain_has_no_wave_yet_press_install_update', error=True)
            else:
                self._statusKeyF('wave.ui.tentacle_wave.no_chain_loaded_select_the_controllers_from_root')
        else:
            legacy = not cmds.attributeQuery('waveDirection', n=root, ex=True)
            baked = bool(info.get('bake'))

            def _providerF(_info=dict(info), _legacy=legacy, _baked=baked):
                text = tr('wave.ui.tentacle_wave.attached_s_s_s_axis_d_segments_fmt',
                          p0=_info.get('expression'), p1=_info.get('mode'),
                          p2=_info.get('axis'), p3=len(_info.get('groups') or []))
                if _legacy:
                    text += tr('wave.ui.tentacle_wave.legacy_changing_any_parameter_adds_the_new_attri')
                if _baked:
                    text += tr('wave.ui.tentacle_wave.baked_rebuild_layer_count_axis_mode_are_disabled')
                return text
            self._statusProviderF(_providerF)

    def _applyPresetF(self, name):
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.specify_a_chain_and_install_the_wave_first', error=True)
            return
        try:
            values = thGetTentacleWavePresetF(name)
        except ValueError as exc:
            self._statusF(str(exc), error=True)
            return
        self._stopPreviewForChangeF()
        missing = []
        triLayersAdjusted = []
        self._undoOpenF()
        try:
            try:
                info = tw.thGetTentacleWaveInfoF(self._root) or {}
            except Exception:
                info = {}
            for attr, value in values.items():
                if not cmds.attributeQuery(attr, n=self._root, ex=True):
                    missing.append(attr)
                    continue
                plug = '%s.%s' % (self._root, attr)
                try:
                    attrType = cmds.getAttr(plug, type=True)
                    if attrType == 'enum' or attr in (
                            'waveAxis', 'wave2Axis', 'wave3Axis', 'wave4Axis',
                            'waveDirection'):
                        cmds.setAttr(plug, int(round(float(value))))
                    else:
                        cmds.setAttr(plug, float(value))
                except Exception:
                    missing.append(attr)
            # 三軸層：legacy 的 Amp/Phase/Axis 不參與三軸表達式，要同步寫到對應的
            # X／Y／Z 振幅與相位，否則「已套用預設」卻沒效果
            try:
                layerCount = int(round(float(_readAttrF(self._root, 'waveLayerCount') or tw.MIN_LAYERS)))
            except Exception:
                layerCount = tw.MIN_LAYERS
            layerCount = max(tw.MIN_LAYERS, min(layerCount, tw.MAX_LAYERS))
            for layer in range(1, layerCount + 1):
                prefix = tw._layerPrefixF(layer)
                modeAttr = prefix + tw.AXIS_MODE_SUFFIX
                tri = (cmds.attributeQuery(modeAttr, n=self._root, ex=True)
                       and int(round(float(_readAttrF(self._root, modeAttr)))) == 1)
                if not tri:
                    continue
                ampAttr = prefix + 'Amp'
                phaseAttr = prefix + 'Phase'
                if ampAttr not in values and phaseAttr not in values:
                    continue
                axes = tw._legacyLayerAxesF(self._root, layer, info)
                amp = float(values.get(ampAttr, _readAttrF(self._root, ampAttr)))
                phase = float(values.get(phaseAttr, _readAttrF(self._root, phaseAttr)))
                for axis in 'XYZ':
                    ampName = prefix + 'Amp' + axis
                    phaseName = prefix + 'Phase' + axis
                    wantAmp = amp if axis in axes else 0.0
                    wantPhase = phase if axis in axes else 0.0
                    if cmds.attributeQuery(ampName, n=self._root, ex=True):
                        cmds.setAttr('%s.%s' % (self._root, ampName), wantAmp)
                    else:
                        missing.append(ampName)
                    if cmds.attributeQuery(phaseName, n=self._root, ex=True):
                        cmds.setAttr('%s.%s' % (self._root, phaseName), wantPhase)
                    else:
                        missing.append(phaseName)
                triLayersAdjusted.append(layer)
        except Exception as exc:
            self._statusKeyF('wave.ui.tentacle_wave.failed_to_apply_preset_s_fmt', p0=exc, error=True)
            return
        finally:
            self._undoCloseF()
        self.refreshF()
        labelText = dict(PRESET_BUTTONS).get(name, name)
        triLayers = list(triLayersAdjusted)
        missingAttrs = list(missing)

        def _providerF(_label=labelText, _layers=triLayers, _missing=missingAttrs):
            text = tr('wave.ui.tentacle_wave.applied_preset_s_fmt',
                      p0=tr(_label) if _label else '')
            if _layers:
                text += tr('wave.ui.tentacle_wave.layer_s_is_tri_axis_mode_synced_to_its_axes_fmt',
                           p0='、'.join(str(layer) for layer in _layers))
            if _missing:
                text += tr('wave.ui.tentacle_wave.skipped_missing_attributes_s_fmt',
                           p0=', '.join(_missing))
            return text
        self._statusProviderF(_providerF, error=bool(missing))

    def _togglePreviewF(self):
        if self._previewTimer.isActive():
            self._stopPreviewF()
            return
        if not self._root:
            self._statusKeyF('wave.ui.tentacle_wave.install_the_wave_before_previewing', error=True)
            return
        attrs = wavePhaseAttrsF(self._root)
        if not attrs:
            self._statusKeyF('wave.ui.tentacle_wave.no_previewable_phase_attribute_found_on_this_cha', error=True)
            return
        layers = int(round(float(_readAttrF(self._root, 'waveLayerCount') or 2)))
        total = _previewAmpTotalF(self._root, layers)
        if total <= 1e-9:
            # 先檢查振幅再啟動計時器，避免錯誤時 timer 還在跑、按鈕卡在停止預覽
            self._previewTimer.stop()
            self._previewBase = {}
            self._previewDelta = 0.0
            setKeyText(self.previewButton, 'wave.ui.tentacle_wave.preview_phase', 'text')
            self._statusKeyF('wave.ui.tentacle_wave.amplitude_of_all_d_layers_is_0_so_rotating_phase_fmt', p0=layers, error=True)
            return
        self._previewBase = dict(
            (name, float(_readAttrF(self._root, name))) for name in attrs)
        self._previewDelta = 0.0
        self._previewTimer.start()
        setKeyText(self.previewButton, 'wave.ui.tentacle_wave.stop_preview', 'text')
        self._statusKeyF('wave.ui.tentacle_wave.previewing_d_phase_channels_d_layers_together_st_fmt', p0=len(attrs), p1=layers)

    def _undoStateF(self):
        """不 flush undo queue 的狀態查詢（Maya 的 state=True 查詢會 flush）。"""
        try:
            return bool(cmds.undoInfo(q=True, stateWithoutFlush=True))
        except Exception:
            try:
                return bool(cmds.undoInfo(q=True, swf=True))
            except Exception:
                return True

    def _stopPreviewForChangeF(self):
        """更換 / 移除 root 前先停預覽，讓舊 root 相位還原。"""
        if self._previewTimer.isActive() or self._previewBase:
            self._stopPreviewF(refresh=False)

    def _stopPreviewF(self, refresh=True):
        self._previewTimer.stop()
        setKeyText(self.previewButton, 'wave.ui.tentacle_wave.preview_phase', 'text')
        root = self._root
        if root and cmds.objExists(root):
            undoState = self._undoStateF()
            try:
                cmds.undoInfo(swf=False)
            except Exception:
                undoState = None
            try:
                for attr, value in self._previewBase.items():
                    if cmds.attributeQuery(attr, n=root, ex=True):
                        try:
                            cmds.setAttr('%s.%s' % (root, attr), value)
                        except Exception:
                            pass
            finally:
                if undoState is not None:
                    try:
                        cmds.undoInfo(swf=undoState)
                    except Exception:
                        pass
        self._previewBase = {}
        if refresh:
            self.refreshF()

    def _previewTickF(self):
        if not self._root or not cmds.objExists(self._root):
            self._stopPreviewF()
            return
        # 預覽速度是「度／frame」：依場景 fps 換算成實際時間速度（40ms tick）
        dt = self._previewTimer.interval() / 1000.0
        self._previewDelta += (float(self.speedSlider.value())
                               * _sceneFpsF() * dt)
        if self._previewDelta > 1000000:
            # 長時間預覽：整段平移回原點，數值不會無限長大
            for attr in self._previewBase:
                self._previewBase[attr] -= self._previewDelta
            self._previewDelta = 0.0
        undoState = self._undoStateF()
        try:
            cmds.undoInfo(swf=False)
        except Exception:
            undoState = None
        try:
            for attr, base in self._previewBase.items():
                if not cmds.attributeQuery(attr, n=self._root, ex=True):
                    continue
                value = base + self._previewDelta
                try:
                    cmds.setAttr('%s.%s' % (self._root, attr), value)
                except Exception:
                    continue
                row = self._rows.get(attr)
                if row is not None:
                    row.setValueF(value)
        finally:
            if undoState is not None:
                try:
                    cmds.undoInfo(swf=undoState)
                except Exception:
                    pass

    def closeEvent(self, event):
        self._stopPreviewF(refresh=False)
        super().closeEvent(event)

    def hideEvent(self, event):
        # 嵌入主工具時切分頁 / 隱藏 / 關主視窗：先停預覽，不能繼續寫場景
        if self._previewTimer.isActive() or self._previewBase:
            self._stopPreviewF(refresh=False)
        super().hideEvent(event)

    def showEvent(self, event):
        super().showEvent(event)
        self._applySpinWidthStyleF()
        # QSS 的字型這一刻才套上，量出來的欄寬才是畫面上的字
        self._alignFieldLabelsF()
        if not self._shownOnce:
            self._shownOnce = True
            self.refreshF()

    def _applySpinWidthStyleF(self):
        """把所有數值框鎖成同一寬度（跟著當下 pxSize；不改視窗 QSS）。"""
        width = ThUiConfig.pxF(SPIN_WIDTH)
        for row in getattr(self, '_rows', {}).values():
            spin = getattr(row, 'spin', None)
            if spin is not None:
                spin.setMinimumWidth(width)
                spin.setMaximumWidth(width)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None
TITLE_BASE = 'Tentacle Wave'


class _WaveWindow(ThUiOther):
    """獨立視窗：按 X 關閉時也停預覽（Qt 不會觸發子 widget 的 closeEvent）。"""

    def closeEvent(self, event):
        try:
            box = getattr(self, 'toolBox', None)
            if box is not None:
                box._stopPreviewF(refresh=False)
        except Exception:
            pass
        try:
            super().closeEvent(event)
        except Exception:
            event.accept()


def _closeWaveWindowF(win):
    """關掉並回收一扇視窗（含停掉預覽計時器）。"""
    try:
        win.toolBox._stopPreviewF(refresh=False)
    except Exception:
        pass
    try:
        win.close()
        win.deleteLater()
    except RuntimeError:
        pass


def thShowTentacleWaveWindowF(parent=None):
    """開一扇獨立的觸手波動小視窗；已經開著就把它提到前面。回傳視窗。

    版本不同時**關掉重建**：Maya 的視窗活著、模組已 reload 時，重用舊視窗
    會讓使用者對著舊程式操作（標題也會停在舊版號），這是最難查的一種「載到
    舊版」。標題一律帶版本，三秒看得出現在跑哪一版。
    """
    global _WINDOW
    version = getattr(tw, '__version__', '0.0.0')
    try:
        if _WINDOW is not None:
            if _WINDOW.isVisible() and _WINDOW.property('twVersion') == version:
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                _WINDOW.toolBox.refreshF()
                return _WINDOW
            # 已關閉（按 X 隱藏）或舊版：清掉重建，不留下隱藏視窗
            _closeWaveWindowF(_WINDOW)
            _WINDOW = None
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    # 模組被 reload 過時，舊視窗還活著但 _WINDOW 已指不到它 → 用標題找回同一扇；
    # 版本不一樣或已隱藏就關掉，不留著讓它被誤用。
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if not (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(TITLE_BASE)):
                    continue
                if widget.property('twVersion') == version and widget.isVisible():
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    widget.toolBox.refreshF()
                    return widget
                _closeWaveWindowF(widget)
            except RuntimeError:
                continue

    window = _WaveWindow(ThUiToolBoxTentacleWave, True, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (TITLE_BASE, version))
    window.setProperty('twVersion', version)
    # 獨立視窗不需要「+／...／?」這三顆（它們是給主工具列用的）
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    top.show()
    window.show()
    _WINDOW = window
    window.toolBox.refreshF()
    return window


def thCloseTentacleWaveWindowF():
    """關掉所有相關的獨立波動視窗（沒開就什麼都不做；不動主工具內嵌實例）。"""
    global _WINDOW
    windows = []
    if _WINDOW is not None:
        windows.append(_WINDOW)
    _WINDOW = None
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                # 只收獨立視窗（ThUiOther）；主工具內嵌的實例不是頂層視窗
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(TITLE_BASE)):
                    windows.append(widget)
            except RuntimeError:
                continue
    closed = []
    for window in windows:
        if any(window is seen for seen in closed):
            continue
        closed.append(window)
        try:
            box = getattr(window, 'toolBox', None)
            if box is not None and hasattr(box, '_stopPreviewF'):
                box._stopPreviewF(refresh=False)
        except Exception:
            pass
        try:
            window.close()
            window.deleteLater()
        except RuntimeError:
            continue


if _thDevDirectRun:
    from dev.thDevInstall import thDevRunUiF
    thDevRunUiF('thTentacleWave', 'thShowTentacleWaveWindowF')
