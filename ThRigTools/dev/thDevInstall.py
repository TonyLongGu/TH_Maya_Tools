# -*- coding:utf-8 -*-
r"""開發中工具（原型）的共用 dev runner／shelf 安裝 helper（ThRigTools/dev/thDevInstall.py）。

預設路徑（direct-run，不需要安裝檔）
----------------------------------
新工具開發預設不新增安裝檔：核心 ``th<Name>.py`` 與 UI ``th<Name>UI.py`` 放進
``ThRigTools/thRigToolsFiles/``，在 Maya Script Editor「File > Open Script」開啟 UI 檔
（新分頁會保留檔名關聯）後執行整份檔案。UI 檔最前面只留約 15 行 bootstrap
``_thDevPrepareDirectRunF()``（``_thDevDirectRun``）：從 Script Editor 分頁檔名／
``__file__`` 找到 repo 後載入本模組的 ``thDevPrepareDirectRunF``；完整 Script Editor
查詢、repo 定位與把 ``ThRigTools`` 正規化去重加進 ``sys.path`` 都由本模組負責（必須
早於頂部核心／widgets import；正常 package import 不碰 sys.path；不再掃描鄰近資料夾，
也不靠已載入模組／cwd／sys.path fallback），尾端 ``if _thDevDirectRun:`` 段呼叫
``thDevRunUiF``（內部走 ``thDevRunF``）：從磁碟
fresh exec／import 本工具核心／UI 模組，只清這支工具相關模組快取並重載 i18n catalog，
關掉舊的同標題獨立視窗，必要時初始化 UI，再呼叫 UI 模組的
``thShow<Name>WindowF()`` 開 ``ThUiOther`` 原型窗；不建立任何 shelf 按鈕。

例外路徑（要把個別 UI 做成獨立安裝檔分享給別人，或需要 dev shelf 按鈕時才用）
----------------------------------------------------------------------------
除了上述 direct-run，本檔也供 ``ThRigTools/dev/install_<Name>.py`` 薄 wrapper（模板
``docs/templates/new_tool/install_dev.py``）呼叫 ``thDevInstallF``：它走同一個
``thDevRunF`` 重載／初始化／關窗流程，額外在目前 Maya shelf 分頁建立／替換**只有這個
dev 工具自己的** shelf 按鈕（annotation 依 repo 慣例、圖示共用
``thRigToolsFiles/files/icons/icon.png``）。按鈕 command 每次從磁碟 fresh exec 本檔再呼叫
``thDevRunF``，與 UI 檔尾端 ``thDevRunUiF`` 共用同一套 helper；重複執行 wrapper 安全替換
自己的舊 dev shelf 按鈕，不會疊按鈕，也不動正式 ``TH RIG TOOLS`` 按鈕。

* 首次在空白 Maya session 直接執行時，若 ``ThUiConfig``／i18n 尚未初始化，
  呼叫既有 ``ThInitUi.initDataF()``；主工具 ``ThUiMain`` 已開著時沿用現有 instance，
  不建立第二個主視窗，也不重載整個 rig 套件。
* 提供 ``thDevUninstallF``／``thDevUninstallAllF`` 移除例外路徑建立的 dev shelf 按鈕與
  對應舊視窗。

用法（UI 檔尾端直接執行是預設；薄 wrapper 只在例外需要時用）::

    # UI 檔尾端（Maya Script Editor File > Open Script 開檔後直接執行，標準 direct-run）：
    if _thDevDirectRun:
        from dev.thDevInstall import thDevRunUiF
        thDevRunUiF('thNewTool', 'thShowNewToolWindowF')

    # 例外：獨立 dev 安裝檔／dev shelf 按鈕的薄 wrapper 才呼叫：
    from dev.thDevInstall import thDevInstallF
    thDevInstallF('thNewTool')

    # 由 Script Editor 移除例外建立的 dev shelf 按鈕與舊視窗：
    from dev.thDevInstall import thDevUninstallF
    thDevUninstallF('thNewTool')

不做的事
--------
* 不註冊正式 shelf 按鈕、不動共用 ``install.py`` 的 ``_TH_INTERNAL_TOOLS``／
  ``_closeOldWindowsF``，也不改 ``rig/ui/main.py`` 分頁。
* 不清理整個 ``rig`` 套件或別支工具的快取；只清 ``thRigToolsFiles.<tool_id>`` 與
  ``thRigToolsFiles.<tool_id>UI``（含父套件屬性），避免污染正式工具。
* 不 evict ``thRigToolsFiles.i18n`` 模組（會讓既有 rig UI 的單例／綁定失聯）；
  改為在原單例上 ``reloadCatalogsF()``，讓 catalog JSON 改動立即生效。
* 不把 ``thRigToolsFiles`` 資料夾本身放進 ``sys.path``，一律以套件名稱匯入，不讓
  ``th<Name>`` 以頂層模組名稱污染 sys.modules。
* 不在 import 時碰 Maya／Qt；``maya``／PySide 都在函式內延遲載入，方便純 Python
  以 mock 測試。
"""

from __future__ import annotations

import importlib
import importlib.machinery
import importlib.util
from functools import partial
import os
import re
import sys

__all__ = [
    'thDevInstallF',
    'thDevRunF',
    'thDevRunUiF',
    'thDevRunUiFileF',
    'thDevPrepareDirectRunF',
    'thDevUninstallF',
    'thDevUninstallAllF',
    'thDevFindShelfButtonsF',
    'thDevShelfMarkerF',
]

_TOOL_ID_RE = re.compile(r'^th[A-Z][A-Za-z0-9_]*$')
_DEV_MARKER_PREFIX = '# thDevInstall tool: '
_DEV_MARKER_RE = re.compile(r'# thDevInstall tool: (th[A-Z][A-Za-z0-9_]*)')
_SHELF_ICON_PARTS = ('thRigToolsFiles', 'files', 'icons', 'icon.png')


# ————————————————————————————————————————————————————————————————————————————————
# 路徑／環境

def _normalizePathF(path):
    return os.path.abspath(path).replace('\\', '/')


def _validateToolIdF(tool_id):
    if not isinstance(tool_id, str) or not _TOOL_ID_RE.match(tool_id):
        raise ValueError(
            'tool_id must be a core module stem like thNewTool: %r' % (tool_id,))
    return tool_id


def _toolsRootF(tools_root=None):
    """回傳 ThRigTools 絕對路徑（正斜線）；tools_root 供測試指定暫存 repo。"""
    if tools_root:
        root = _normalizePathF(tools_root)
    else:
        here = _normalizePathF(__file__)
        root = _normalizePathF(os.path.dirname(os.path.dirname(here)))
    if not os.path.isdir(os.path.join(root, 'thRigToolsFiles')):
        raise IOError(
            'Cannot find thRigToolsFiles under tools root: %s' % root)
    return root


def _isToolsRootF(folder):
    """是否為同時含 thRigToolsFiles/ 與 dev/ 的 ThRigTools repo 根。"""
    if not folder or not isinstance(folder, str):
        return False
    try:
        return (os.path.isdir(os.path.join(folder, 'thRigToolsFiles'))
                and os.path.isdir(os.path.join(folder, 'dev')))
    except Exception:
        return False


def _resolveToolsRootFromF(anchors, helperFile=None):
    """從 helper 檔位置或 anchors 解析 repo root（不做隨機鄰近資料夾掃描）。

    明確指定的 helperFile 優先。其餘依呼叫端傳入的來源順序查找上層目錄。
    """
    if isinstance(helperFile, str) and helperFile:
        try:
            candidate = os.path.dirname(os.path.dirname(
                os.path.abspath(helperFile)))
        except Exception:
            candidate = ''
        if _isToolsRootF(candidate):
            return candidate
    for anchor in list(anchors or []):
        if not isinstance(anchor, str) or not anchor:
            continue
        try:
            start = anchor if os.path.isdir(anchor) else os.path.dirname(anchor)
            if not start:
                continue
            current = os.path.abspath(start)
        except Exception:
            continue
        for _depth in range(6):
            for candidate in (current, os.path.join(current, 'ThRigTools')):
                if _isToolsRootF(candidate):
                    return candidate
            parent = os.path.dirname(current)
            if parent == current:
                break
            current = parent
    return ''


def _scriptEditorAnchorsF():
    """由 Maya Script Editor 查詢目前／focused／所有已開啟分頁檔名（失敗回空清單）。"""
    anchors = []
    try:
        import maya.cmds as cmds
        import maya.mel as mel
    except ImportError:
        return anchors
    try:
        about = getattr(cmds, 'about', None)
        if callable(about) and about(batch=True):
            return anchors
    except Exception:
        pass
    try:
        anchors.append(mel.eval('getCurrentExecuterFilename()'))
    except Exception:
        pass
    try:
        ctrl = mel.eval(
            '$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter')
        if ctrl:
            anchors.append(cmds.cmdScrollFieldExecuter(
                ctrl, q=True, filename=True))
    except Exception:
        pass
    try:
        controls = cmds.lsUI(type='cmdScrollFieldExecuter') or []
    except Exception:
        controls = []
    for ctrl in controls:
        try:
            anchors.append(cmds.cmdScrollFieldExecuter(ctrl, q=True, filename=True))
        except Exception:
            continue
    return anchors


def _collectDirectRunAnchorsF(callerGlobals, anchors=None):
    """收集精簡 direct-run 定位線索：UI 傳入 anchors、caller __file__、Script Editor 分頁。

    不再掃描鄰近資料夾，也不使用已載入模組／sys.path／cwd 等 ambient fallback；
    標準 File > Open Script 流程靠分頁檔名，import／exec 靠 __file__。
    """
    g = callerGlobals if isinstance(callerGlobals, dict) else {}
    collected = []
    if anchors is not None:
        collected.extend(anchors)
    collected.extend(_scriptEditorAnchorsF())
    collected.append(g.get('__file__'))
    return collected


def thDevPrepareDirectRunF(callerGlobals=None, anchors=None, helperFile=None):
    """UI 檔 direct-run bootstrap 的共用定位 helper。

    正常 package import（__package__ 有效、父套件在 sys.modules、__spec__ 相符）
    回 False 且完全不碰 sys.path；直接執行時收集 caller __file__／UI 傳入
    anchors／Maya Script Editor 分頁檔名，以 helperFile 所屬 repo 或 anchors
    找出 ThRigTools repo root，正規化去重插入 sys.path 最前面並回 True。找不到
    線索時仍回 True，讓 UI 頂部核心 import 的 ImportError 提供可執行的修正指示。
    """
    g = callerGlobals if isinstance(callerGlobals, dict) else {}
    name = g.get('__name__')
    package = g.get('__package__')
    if (isinstance(package, str) and package and isinstance(name, str)
            and name.startswith(package + '.')
            and getattr(sys.modules.get(package), '__path__', None) is not None
            and getattr(g.get('__spec__'), 'name', None) == name):
        return False
    anchors = _collectDirectRunAnchorsF(g, anchors)
    root = _resolveToolsRootFromF(anchors, helperFile)
    if root:
        _checkCheckoutF(root)
        _ensureToolsPathF(root)
    return True


def _bootstrapDirectRunUiF(tool_id, current, focused, tabs, file_hint):
    """選定直跑來源，回傳綁定該 checkout 的 runner。分頁查詢只由檔頭做一次。"""
    filename = _validateToolIdF(tool_id) + 'UI.py'

    def rootForF(path):
        if not isinstance(path, str) or os.path.basename(path) != filename:
            return None
        path = os.path.realpath(path)
        folder = os.path.dirname(path)
        root = os.path.dirname(folder)
        if (os.path.basename(folder) == 'thRigToolsFiles' and os.path.isfile(path)
                and os.path.isfile(os.path.join(root, 'dev', 'thDevInstall.py'))):
            return root
        return None

    root = rootForF(current) or rootForF(focused)
    if root is None:
        tabRoots = {os.path.normcase(candidate): candidate
                    for candidate in map(rootForF, tabs) if candidate}
        if len(tabRoots) > 1:
            raise ImportError('Multiple ThRigTools checkouts have this UI open. '
                              'Activate its tab or run thDevRunUiFileF with the absolute UI path.')
        root = next(iter(tabRoots.values()), None) or rootForF(file_hint)
    if root is None:
        raise ImportError('Cannot locate the ThRigTools UI source. Use File > Open Script '
                          'or run thDevRunUiFileF with the absolute UI path.')
    _checkCheckoutF(root)
    _ensureToolsPathF(root)
    return partial(thDevRunUiF, tools_root=root)


def _checkCheckoutF(root):
    """拒絕來自其他 checkout 的已載入實作，避免混用 Qt 類別與共用狀態。"""
    expected = os.path.normcase(os.path.realpath(os.path.join(root, 'thRigToolsFiles')))
    for name, module in list(sys.modules.items()):
        if name != 'thRigToolsFiles' and not name.startswith('thRigToolsFiles.'):
            continue
        source = getattr(module, '__file__', None)
        if source and not os.path.normcase(os.path.realpath(source)).startswith(expected + os.sep):
            raise ImportError(
                f'{name} is already loaded from {source}. '
                f'Open a fresh Maya session for the ThRigTools checkout at {root}.')


def _ensureToolsPathF(root):
    """確保 tools root 在 sys.path 最前面（讓 dev.thDevInstall／thRigToolsFiles 可匯入）。"""
    root = root.replace('\\', '/')
    norm = os.path.normcase(os.path.normpath(root))
    for index in range(len(sys.path) - 1, -1, -1):
        entry = sys.path[index]
        if entry and os.path.normcase(os.path.normpath(entry)) == norm:
            sys.path.pop(index)
    sys.path.insert(0, root)
    return root


def _moduleNamesF(tool_id):
    core_name = 'thRigToolsFiles.%s' % tool_id
    return core_name, core_name + 'UI'


def _mayaF():
    try:
        import maya.cmds as cmds
        import maya.mel as mel
    except ImportError as exc:  # pragma: no cover - 只在 Maya 外直接安裝時發生
        raise RuntimeError(
            'maya.cmds／maya.mel 無法載入；請在 Maya 內執行 dev installer') from exc
    return cmds, mel


def _qtWidgetsF():
    """取得 QtWidgets：Maya 2025+ 用 PySide6，舊版退回 PySide2；沒有 Qt 回 None。"""
    for name in ('PySide6', 'PySide2'):
        try:
            return importlib.import_module(name + '.QtWidgets')
        except ImportError:
            continue
    return None


# ————————————————————————————————————————————————————————————————————————————————
# 模組重載與 metadata

def _evictToolModulesF(tool_id):
    """只清這支工具的核心／UI 模組與父套件屬性，不動 rig 或其他工具。"""
    core_name, ui_name = _moduleNamesF(tool_id)
    for mod_name in list(sys.modules):
        if (mod_name == core_name or mod_name.startswith(core_name + '.')
                or mod_name == ui_name or mod_name.startswith(ui_name + '.')):
            sys.modules.pop(mod_name, None)
    parent = sys.modules.get('thRigToolsFiles')
    if parent is not None:
        for attr in (core_name.rsplit('.', 1)[-1], ui_name.rsplit('.', 1)[-1]):
            if getattr(parent, attr, None) is not None:
                try:
                    delattr(parent, attr)
                except AttributeError:
                    pass


class _FreshSourceLoaderF(importlib.machinery.SourceFileLoader):
    """直接讀磁碟原始碼 compile 的 loader，不依賴 __pycache__ 的 mtime 快取。

    開發時常在同一秒內改檔又改回相同 byte 數；正常 import 可能拿到舊 .pyc。
    這裡每次 exec 都重讀原始碼，確保按 shelf 按鈕一定是最新內容。
    """

    def get_code(self, fullname):
        source_path = self.get_filename(fullname)
        source_bytes = self.get_data(source_path)
        return compile(source_bytes, source_path, 'exec', dont_inherit=True)


def _loadFreshModuleF(full_name, file_path, parent):
    """以 _FreshSourceLoaderF 載入單一模組，登記到 sys.modules 與父套件屬性。"""
    if not os.path.isfile(file_path):
        raise ImportError('Cannot find tool module: %s' % file_path)
    loader = _FreshSourceLoaderF(full_name, file_path)
    spec = importlib.util.spec_from_file_location(
        full_name, file_path, loader=loader)
    module = importlib.util.module_from_spec(spec)
    sys.modules[full_name] = module
    attr = full_name.rsplit('.', 1)[-1]
    setattr(parent, attr, module)
    try:
        loader.exec_module(module)
    except Exception:
        sys.modules.pop(full_name, None)
        if getattr(parent, attr, None) is module:
            try:
                delattr(parent, attr)
            except AttributeError:
                pass
        raise
    return module


def _importFreshUiF(tool_id, root):
    """清掉本工具核心／UI 快取後從磁碟重載核心與 UI 模組，並驗證來源 repo。"""
    _checkCheckoutF(root)
    _ensureToolsPathF(root)
    importlib.invalidate_caches()
    expected_dir = os.path.normcase(os.path.abspath(
        os.path.join(root, 'thRigToolsFiles')))
    parent = sys.modules.get('thRigToolsFiles')
    if parent is None:
        parent = importlib.import_module('thRigToolsFiles')
    parent_paths = [
        os.path.normcase(os.path.abspath(path))
        for path in (getattr(parent, '__path__', None) or [])
    ]
    if expected_dir not in parent_paths:
        raise ImportError(
            'thRigToolsFiles package is loaded from %r, expected %s; '
            'check sys.path for another ThRigTools checkout'
            % (parent_paths, expected_dir))
    _evictToolModulesF(tool_id)
    core_name, ui_name = _moduleNamesF(tool_id)
    _loadFreshModuleF(
        core_name, os.path.join(expected_dir, tool_id + '.py'), parent)
    return _loadFreshModuleF(
        ui_name, os.path.join(expected_dir, tool_id + 'UI.py'), parent)


def _defaultShowFuncNameF(tool_id):
    return 'thShow%sWindowF' % tool_id[2:]


def _extractTitlePrefixF(ui_module):
    if ui_module is None:
        return None
    for attr in ('WINDOW_TITLE', 'TITLE_BASE'):
        value = getattr(ui_module, attr, None)
        if isinstance(value, str) and value.strip():
            return value
    return None


def _resolveMetaF(ui_module, tool_id, show_func_name=None,
                  cleanup_title_prefix=None):
    show_name = show_func_name or _defaultShowFuncNameF(tool_id)
    show_func = getattr(ui_module, show_name, None)
    if not callable(show_func):
        raise AttributeError(
            '%sUI 缺少可呼叫的獨立視窗函式 %s（請確認 thShow<Name>WindowF 慣例）'
            % (tool_id, show_name))
    title_prefix = cleanup_title_prefix or _extractTitlePrefixF(ui_module)
    if not isinstance(title_prefix, str) or not title_prefix.strip():
        raise ValueError(
            '%sUI 缺少 WINDOW_TITLE／TITLE_BASE 字串常數，無法關閉舊獨立視窗'
            % tool_id)
    return show_name, show_func, title_prefix


def _loadedTitlePrefixF(tool_id):
    ui_module = sys.modules.get(_moduleNamesF(tool_id)[1])
    return _extractTitlePrefixF(ui_module)


# ————————————————————————————————————————————————————————————————————————————————
# 視窗處理

def _closeDevWindowsF(title_prefix, keep=None):
    """關閉所有標題以 title_prefix 開頭的頂層視窗（ThUiOther 獨立視窗慣例）。

    不碰正式 ThUiMain（標題不是工具標題前綴）或其他工具視窗；沒有 Qt／沒有
    QApplication 時安全回空清單。任何單一視窗關閉錯誤都不中斷其他清理。
    """
    if not title_prefix:
        return []
    qt = _qtWidgetsF()
    if qt is None:
        return []
    app_cls = getattr(qt, 'QApplication', None)
    app = app_cls.instance() if app_cls is not None else None
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return []
    closed = []
    for widget in list(app.topLevelWidgets()):
        try:
            if widget is keep:
                continue
            title = widget.windowTitle() or ''
            if not title.startswith(title_prefix):
                continue
            widget.close()
            widget.deleteLater()
            closed.append(title)
        except Exception:
            continue
    return closed


def _normalizePrototypeWindowF(window):
    """確認原型入口回傳完整 ThUiOther 獨立視窗（top 標題列＋展開內容）。

    direct-run 與例外 shelf 按鈕都走 ``thShow<Name>WindowF()``；若 UI 入口只有
    內容 widget、不是頂層視窗，或把 top 標題列隱藏／把內容收合，這裡一律還原成
    與主工具「+」相同的完整 ThUiOther 版面並重算尺寸。純 Python 測試的假視窗
    （dict／非 Qt 物件）原樣回傳，避免強制依賴 Qt。
    """
    if window is None:
        raise RuntimeError(
            'thShow...WindowF 沒有回傳獨立視窗（direct-run 需要完整 ThUiOther）')
    qt = _qtWidgetsF()
    if qt is None:
        return window
    widget_cls = getattr(qt, 'QWidget', None)
    if widget_cls is None or not isinstance(window, widget_cls):
        return window
    is_window = getattr(window, 'isWindow', None)
    if callable(is_window) and not is_window():
        raise RuntimeError(
            'thShow...WindowF 必須回傳獨立的 ThUiOther 頂層視窗，不能只回內容 widget')
    tool_box = getattr(window, 'toolBox', None)
    if tool_box is None:
        raise RuntimeError(
            'thShow...WindowF 必須以 ThUiOther 包住完整工具箱（缺少 toolBox 外殼）')
    top = getattr(tool_box, 'topBotton', None)
    content = getattr(tool_box, 'widget', None)
    if content is not None and hasattr(content, 'isHidden') and content.isHidden():
        content.show()
        try:
            tool_box.check = True
        except Exception:
            pass
    if top is not None and hasattr(top, 'isHidden') and top.isHidden():
        top.show()
    set_size = getattr(window, 'setSizeF', None)
    if callable(set_size):
        try:
            set_size()
        except Exception:
            pass
    show = getattr(window, 'show', None)
    is_visible = getattr(window, 'isVisible', None)
    if callable(show) and callable(is_visible) and not is_visible():
        show()
    return window


def _openPrototypeF(ui_module, show_name, show_func, title_prefix):
    """先關掉同標題舊 dev 窗口，再開新的完整 ThUiOther 原型窗。"""
    closed = _closeDevWindowsF(title_prefix)
    window = _normalizePrototypeWindowF(show_func())
    return closed, window


# ————————————————————————————————————————————————————————————————————————————————
# shelf 按鈕

def thDevShelfMarkerF(tool_id):
    """回傳寫在 shelf 按鈕 command 內、用來辨識這支 dev 工具的專屬 marker。"""
    tool_id = _validateToolIdF(tool_id)
    return _DEV_MARKER_PREFIX + tool_id


def _findButtonsF(cmds, mel, tool_id=None):
    """掃所有 shelf 分頁的 shelfButton；有 tool_id 只認該工具 marker，否則全部 dev 按鈕。"""
    marker = thDevShelfMarkerF(tool_id) if tool_id else _DEV_MARKER_PREFIX
    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    found = []
    for tab in cmds.tabLayout(shelf, q=True, childArray=True) or []:
        for child in cmds.shelfLayout(tab, q=True, childArray=True) or []:
            try:
                if cmds.objectType(child) != 'shelfButton':
                    continue
                command = cmds.shelfButton(child, q=True, command=True) or ''
                if marker in command:
                    found.append((child, command))
            except Exception:
                continue
    return found


def thDevFindShelfButtonsF(tool_id):
    """回傳這支 dev 工具目前掛在 shelf 上的按鈕名稱清單。"""
    tool_id = _validateToolIdF(tool_id)
    cmds, mel = _mayaF()
    return [name for name, _command in _findButtonsF(cmds, mel, tool_id)]


def _deleteDevButtonsF(cmds, mel, tool_id=None):
    found = _findButtonsF(cmds, mel, tool_id)
    deleted = []
    for name, _command in found:
        try:
            cmds.deleteUI(name)
            deleted.append(name)
        except Exception:
            continue
    return deleted


def _buildShelfCommandF(tool_id, show_func_name, root):
    """產生按鈕 command：每次按鈕從磁碟 fresh exec 本檔再呼叫 thDevRunF。"""
    marker = thDevShelfMarkerF(tool_id)
    tools_path = root.rstrip('/')
    return (
        "import os\n"
        "import sys\n"
        "# %s\n"
        "TH_DEV_TOOLS_PATH = %r\n"
        "TH_DEV_INSTALL_FILE = TH_DEV_TOOLS_PATH + '/dev/thDevInstall.py'\n"
        "TH_DEV_TOOL_ID = %r\n"
        "TH_DEV_SHOW_FUNC = %r\n"
        "if not os.path.exists(TH_DEV_TOOLS_PATH):\n"
        "    raise IOError('Cannot find: ' + TH_DEV_TOOLS_PATH)\n"
        "if not os.path.isfile(TH_DEV_INSTALL_FILE):\n"
        "    raise IOError('Cannot find: ' + TH_DEV_INSTALL_FILE)\n"
        "if TH_DEV_TOOLS_PATH not in sys.path:\n"
        "    sys.path.insert(0, TH_DEV_TOOLS_PATH)\n"
        "with open(TH_DEV_INSTALL_FILE, encoding='utf-8') as _thDevFile:\n"
        "    _thDevSource = _thDevFile.read()\n"
        "_thDevNamespace = {'__name__': '_thDevInstallShelf',\n"
        "                   '__file__': TH_DEV_INSTALL_FILE}\n"
        "exec(compile(_thDevSource, TH_DEV_INSTALL_FILE, 'exec'), _thDevNamespace)\n"
        "_thDevNamespace['thDevRunF'](\n"
        "    TH_DEV_TOOL_ID, TH_DEV_SHOW_FUNC, tools_root=TH_DEV_TOOLS_PATH)\n"
        % (marker, tools_path, tool_id, show_func_name)
    )


def _ensureUiReadyF():
    """首次直接執行時補做 UI 初始化；已開著主工具或已初始化就沿用現況。

    空白 Maya session 直接執行 UI 檔時，``ThInitUi.preferences`` 還是空的、
    ``ThUiConfig.pxSize`` 仍是預設值、語系也還沒讀偏好；這時呼叫既有
    ``ThInitUi.initDataF()``（字型、偏好、pxSize、語系），避免一定要先開
    ``ThUiMain``。主工具已開著（``ThUiMain.instanceCls`` 非 None）或偏好已載入時
    不重跑初始化，也不建立第二個主視窗。catalog JSON 改動則在原 ``ThI18n`` 單例上
    reload（不 evict i18n 模組），內容有變才發 ``languageChanged``。
    """
    widgets = sys.modules.get('thRigToolsFiles.rig.ui.widgets')
    rig = sys.modules.get('thRigToolsFiles.rig')
    source = rig or widgets
    if source is None:
        return {'initialized': False, 'main_open': False, 'skipped': True}
    initCls = getattr(source, 'ThInitUi', None)
    if initCls is None and widgets is not None:
        initCls = getattr(widgets, 'ThInitUi', None)
    # 探測已存在的主窗時，只看已載入的模組。取用 rig.ThUiMain 會匯入主窗。
    mainModule = sys.modules.get('thRigToolsFiles.rig.ui.main')
    mainCls = getattr(mainModule, 'ThUiMain', None)
    if mainCls is None:
        mainCls = vars(source).get('ThUiMain')
    if mainCls is None and widgets is not None:
        mainCls = vars(widgets).get('ThUiMain')
    mainOpen = bool(getattr(mainCls, 'instanceCls', None) is not None) \
        if mainCls is not None else False
    prefs = getattr(initCls, 'preferences', None) if initCls is not None else None
    already = (isinstance(prefs, dict)
               and 'Lang' in prefs and 'UI Size' in prefs)
    initialized = False
    if not already and not mainOpen and initCls is not None:
        initCls.initDataF()
        initialized = True
    reloaded = False
    i18nModule = sys.modules.get('thRigToolsFiles.i18n')
    if i18nModule is not None and not initialized:
        try:
            service = i18nModule.ThI18n.instance()
            before = dict(service.catalog())
            service.reloadCatalogsF()
            reloaded = True
            if service.catalog() != before:
                service.languageChanged.emit(service.language())
        except Exception:
            reloaded = False
    return {
        'initialized': initialized,
        'main_open': mainOpen,
        'catalog_reloaded': reloaded,
    }


def _prepareToolF(tool_id, show_func_name, cleanup_title_prefix, tools_root):
    """共用流程：驗證 root → 重載本工具核心／UI → 解析入口 → 初始化 → 關舊窗。"""
    tool_id = _validateToolIdF(tool_id)
    root = _toolsRootF(tools_root)
    oldTitlePrefix = _loadedTitlePrefixF(tool_id)
    ui_module = _importFreshUiF(tool_id, root)
    show_name, show_func, title_prefix = _resolveMetaF(
        ui_module, tool_id, show_func_name, cleanup_title_prefix)
    initInfo = _ensureUiReadyF()
    closed = []
    if oldTitlePrefix and oldTitlePrefix != title_prefix:
        closed.extend(_closeDevWindowsF(oldTitlePrefix))
    return (tool_id, root, ui_module, show_name, show_func,
            title_prefix, closed, initInfo)


def _defaultIconPathF(root):
    return '/'.join((root.rstrip('/'),) + _SHELF_ICON_PARTS)


def _createShelfButtonF(cmds, mel, tool_id, show_func_name, shelf_label,
                         icon_path, root):
    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    parent = cmds.tabLayout(shelf, query=True, selectTab=True)
    command = _buildShelfCommandF(tool_id, show_func_name, root)
    return cmds.shelfButton(
        command=command,
        annotation=shelf_label,
        sourceType='Python',
        imageOverlayLabel='',
        image=icon_path,
        image1=icon_path,
        parent=parent)


# ————————————————————————————————————————————————————————————————————————————————
# 公開 API

def thDevRunF(tool_id, show_func_name=None, cleanup_title_prefix=None,
              tools_root=None):
    """共用 dev 入口（預設 direct-run 與例外 shelf 按鈕都走這裡）：重載本工具核心／UI →
    必要時初始化 UI → 關舊同標題視窗 → 開原型窗；不建立 shelf 按鈕。"""
    (tool_id, root, ui_module, show_name, show_func,
     title_prefix, closedOld, initInfo) = _prepareToolF(
        tool_id, show_func_name, cleanup_title_prefix, tools_root)
    closed, window = _openPrototypeF(
        ui_module, show_name, show_func, title_prefix)
    closed = closedOld + closed
    print('[thDevInstall] %s -> %s() from %s' % (
        tool_id, show_name, getattr(ui_module, '__file__', '<unknown>')))
    return {
        'status': 'ok',
        'tool_id': tool_id,
        'show_func': show_name,
        'title_prefix': title_prefix,
        'closed': closed,
        'window': window,
        'init': initInfo,
    }


def thDevRunUiF(tool_id, show_func_name=None, cleanup_title_prefix=None,
                tools_root=None):
    """預設 direct-run 入口：Script Editor 直接執行 UI 檔時呼叫（與例外 shelf 按鈕共用 thDevRunF）。

    tool_id: 核心模組檔名（例 ``thTimeFrameConvert``）；show_func_name 預設自動推成
        ``thShow<Name>WindowF``，也可明確傳入（例 ``thShowTimeFrameConvertWindowF``）。
    """
    return thDevRunF(
        tool_id, show_func_name=show_func_name,
        cleanup_title_prefix=cleanup_title_prefix, tools_root=tools_root)


def thDevRunUiFileF(ui_file, show_func_name=None, cleanup_title_prefix=None,
                    tools_root=None):
    """由 UI 檔路徑（``thRigToolsFiles/th<Name>UI.py``）推導 tool_id／root 後執行。"""
    if not isinstance(ui_file, str) or not ui_file.strip():
        raise ValueError('ui_file must be a non-empty path')
    path = _normalizePathF(ui_file)
    if not os.path.isfile(path):
        raise IOError('Cannot find UI file: %s' % path)
    base = os.path.basename(path)
    if (not base.startswith('th') or not base.endswith('UI.py')
            or len(base) <= 7):
        raise ValueError('UI file must be named th<Name>UI.py: %s' % base)
    tool_id = _validateToolIdF(base[:-5])
    parentDir = os.path.dirname(path)
    if os.path.basename(parentDir) != 'thRigToolsFiles':
        raise ValueError(
            'UI file must live under thRigToolsFiles: %s' % path)
    if tools_root:
        root = _toolsRootF(tools_root)
        expected = _normalizePathF(
            os.path.join(root, 'thRigToolsFiles', base))
        if path.lower() != expected.lower():
            raise ValueError(
                'UI file does not match tools_root: %s' % path)
    else:
        root = _toolsRootF(os.path.dirname(parentDir))
    return thDevRunF(
        tool_id, show_func_name=show_func_name,
        cleanup_title_prefix=cleanup_title_prefix, tools_root=root)


def thDevInstallF(tool_id, show_func_name=None, shelf_label=None,
                  cleanup_title_prefix=None, icon=None, tools_root=None):
    """例外路徑：建立／更新這支 dev 工具的 shelf 按鈕、關舊視窗並開 ThUiOther 原型窗。

    只有要把個別 UI 做成獨立安裝檔分享給別人，或需要 dev shelf 按鈕時才用薄 wrapper
    呼叫本函式；預設開發請直接用 UI 檔尾端的 thDevRunUiF direct-run。本函式在建立按鈕後
    與 thDevRunF 共用同一套重載／初始化／關舊窗流程。

    tool_id: 核心模組檔名（不含 .py，例 ``thNewTool``）；UI 模組自動推成
        ``thRigToolsFiles.<tool_id>UI``，預設 show 函式自動推成
        ``thShow<Name>WindowF``。
    shelf_label: shelf 按鈕 annotation；預設 ``DEV <WINDOW_TITLE／TITLE_BASE>``。
    cleanup_title_prefix: 舊獨立視窗標題前綴；預設讀 UI 模組
        ``WINDOW_TITLE``／``TITLE_BASE``。
    icon: 圖示路徑；預設共用 ``thRigToolsFiles/files/icons/icon.png``。
    tools_root: ThRigTools 路徑（測試可指定暫存 repo；預設由本檔位置推算）。
    """
    (tool_id, root, ui_module, show_name, show_func,
     title_prefix, closedOld, initInfo) = _prepareToolF(
        tool_id, show_func_name, cleanup_title_prefix, tools_root)
    cmds, mel = _mayaF()
    if shelf_label is None:
        shelf_label = 'DEV %s' % title_prefix
    if not isinstance(shelf_label, str) or not shelf_label.strip():
        raise ValueError('shelf_label must be a non-empty string')
    icon_path = (icon or _defaultIconPathF(root)).replace('\\', '/')
    # 只刪自己工具的舊 dev 按鈕（用命令內的專屬 marker 辨識），再建立新按鈕。
    deleted = _deleteDevButtonsF(cmds, mel, tool_id)
    button = _createShelfButtonF(
        cmds, mel, tool_id, show_name, shelf_label, icon_path, root)
    closed, window = _openPrototypeF(
        ui_module, show_name, show_func, title_prefix)
    closed = closedOld + closed
    print('[thDevInstall] installed shelf button %r -> %s()' % (
        shelf_label, show_name))
    return {
        'status': 'ok',
        'tool_id': tool_id,
        'shelf_label': shelf_label,
        'button': button,
        'deleted': deleted,
        'show_func': show_name,
        'title_prefix': title_prefix,
        'closed': closed,
        'window': window,
        'init': initInfo,
    }


def thDevUninstallF(tool_id, cleanup_title_prefix=None, close_window=True,
                     tools_root=None):
    """移除這支工具的 dev shelf 按鈕（只刪自己 marker 的按鈕）並關舊獨立視窗。"""
    tool_id = _validateToolIdF(tool_id)
    cmds, mel = _mayaF()
    deleted = _deleteDevButtonsF(cmds, mel, tool_id)
    closed = []
    if close_window:
        title_prefix = cleanup_title_prefix
        if not title_prefix:
            title_prefix = _loadedTitlePrefixF(tool_id)
        if title_prefix:
            closed = _closeDevWindowsF(title_prefix)
    print('[thDevInstall] removed %d dev shelf button(s) for %s' % (
        len(deleted), tool_id))
    return {
        'status': 'ok',
        'tool_id': tool_id,
        'deleted': deleted,
        'closed': closed,
    }


def thDevUninstallAllF(close_windows=True):
    """移除所有帶 dev marker 的 shelf 按鈕（不清正式 TH RIG TOOLS 按鈕）。"""
    cmds, mel = _mayaF()
    found = _findButtonsF(cmds, mel, None)
    tool_ids = []
    deleted = []
    for _name, command in found:
        match = _DEV_MARKER_RE.search(command)
        if match and match.group(1) not in tool_ids:
            tool_ids.append(match.group(1))
    for name, _command in found:
        try:
            cmds.deleteUI(name)
            deleted.append(name)
        except Exception:
            continue
    closed = []
    if close_windows:
        for tool_id in tool_ids:
            title_prefix = _loadedTitlePrefixF(tool_id)
            if title_prefix:
                closed.extend(_closeDevWindowsF(title_prefix))
    print('[thDevInstall] removed %d dev shelf button(s) total' % len(deleted))
    return {
        'status': 'ok',
        'tool_ids': tool_ids,
        'deleted': deleted,
        'closed': closed,
    }
