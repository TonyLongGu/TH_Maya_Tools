# -*- coding:utf-8 -*-
r"""新工具 UI 骨架（thNewToolUI）：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox。

用途
----
示範新工具 UI 的最小完整形狀：``ThUiToolBox<Name>``（可嵌入主工具或單獨包進
``ThUiOther``）、表單區段、手排列的 ``ThUiFieldLabel``、分區分隔線與按鈕列、
``print`` 回饋、重置／執行，以及獨立視窗的 ``thShow<Name>WindowF()``／
``thClose<Name>WindowF()``。複製後把 NewTool／newtool／new_tool 整體改名。

開發期預設主流程（direct-run，不需要安裝檔）：把核心複製到
``ThRigTools/thRigToolsFiles/thNewTool.py``、本檔複製到
``ThRigTools/thRigToolsFiles/thNewToolUI.py``，在 Maya Script Editor 以
``File > Open Script`` 開啟本檔後，於新開且帶檔名關聯的 Python 分頁按
``Ctrl+Enter``／Execute 執行整份檔案（不要把內容貼到未關聯檔名的舊分頁）。
檔頭 bootstrap（``_thDevPrepareDirectRunF``）會在頂部核心／widgets import **之前**
以 ``__file__``、目前／最後 focused 與所有已開啟 Script Editor 分頁檔名、已載入模組、
``sys.path``／cwd 與鄰近 ``ThRigTools`` 目錄特徵定位 repo 並把 ``ThRigTools`` 加進
``sys.path``；它用 ``globals().get('__name__')``／``__package__`` 與 ``sys.modules``
安全分辨直接執行（``_thDevDirectRun``）與正常 package import，不依賴單一
``__name__``／``__package__`` 或單一 focused executer；正常被 main.py import 時只回
False、不碰 sys.path，也不執行尾端 dev run。尾端 ``if _thDevDirectRun:`` 段呼叫
共用 ``ThRigTools/dev/thDevInstall.py`` 的 ``thDevRunUiF``（內部走 ``thDevRunF``），
重載本工具核心／UI、必要時初始化 UI、關舊同標題視窗再開 ``ThUiOther`` 原型窗。

用法
----
A) 開發期原型（不改 main.py／共用 install.py，直接把同一個 toolbox 包進 ThUiOther）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thNewToolUI as ui
    ui.thShowNewToolWindowF()
    # 關閉：ui.thCloseNewToolWindowF()

    例外：只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要自己的 dev
    shelf 按鈕時，才複製 docs/templates/new_tool/install_dev.py 到
    ThRigTools/dev/install_NewTool.py 並在 Maya 執行；它只是薄 wrapper，只呼叫共用
    ThRigTools/dev/thDevInstall.py，建立自己的 DEV <WINDOW_TITLE> 按鈕、按鈕每次走
    同一個 thDevRunF 重載最新核心／UI 並開這個 ThUiOther 原型窗，不影響正式
    TH RIG TOOLS shelf。移除用 thDevUninstallF("thNewTool")；升格後若有建 wrapper
    才刪掉，預設 direct-run 不需要本檔。

B) 確認後升格主工具列（若例外建過 dev wrapper 先刪掉並用 thDevUninstallF 移 dev
   按鈕；再在 rig/ui/main.py 對應的 ModeF 函式內加兩行）::

    from thRigToolsFiles.thNewToolUI import ThUiToolBoxNewTool
    widgetList.append(ThUiToolBoxNewTool(layout, False))

    升格後主工具列右上角「+」由 connShowOtherWinF(self.__class__) 自動開 ThUiOther。

版面規則
--------
* 全部用 ``thRigToolsFiles.rig.ui.widgets`` 的框架元件，不複製框架、不自訂樣式。
* 區段用 ``thUiSectionF``；表單用 ``ThUiFormLayout``＋``thTrLabelF``；手排列標籤用
  ``ThUiFieldLabel``，多個手排標籤在 showEvent 量測欄寬（``_alignFieldLabelsF``）。
* 分隔線 ``ThUiSeparationLine('H')`` 在表單與按鈕列之間；按鈕列用 ``thUiButtonRowF``。
* 尺寸一律 ``ThUiConfig.pxF()``／``* ThUiConfig.pxSize``，不寫死 px。
* 一次性工具的回饋走 ``print`` 加 ``[th<Name>]`` 前綴（場景安裝型才做狀態列）；
  不自行新增狀態列／結果框／日誌控件。``rig/_boot.py`` 的 ``thGetSysMessageF``
  只適用舊 ``rig/ui/toolboxes_*`` 的方法且需要 ``ThUiMain`` 日誌視窗存在，
  不要套在本 UI 或 ``ThUiOther``（邊界見 docs/NEW_TOOL_GUIDE.md §5）。
  ``_printF`` 的輸出在 Maya Script Editor 顯示，不會自動進主視窗日誌框。
* 所有文字走語意 key ``newtool.ui.*``，三語 JSON catalog 同步加 key；不硬寫中文。
"""

# 直接執行（Maya Script Editor File > Open Script／拖曳／貼上／runpy）時沒有 package，
# 必須在任何 thRigToolsFiles 匯入之前先把 repo 的 ThRigTools 加進 sys.path；正常被
# main.py import 時 _thDevPrepareDirectRunF() 回 False、完全不碰 sys.path。定位不依賴
# 單一 __name__／__package__ 或單一 focused executer：依序嘗試 __file__、目前／最後
# focused／所有已開啟 Script Editor 分頁檔名、已載入模組、sys.path／cwd 與鄰近目錄的
# ThRigTools 特徵；所有驗證／重載／開窗仍在 dev/thDevInstall.py。
def _thDevPrepareDirectRunF():
    """判斷是否直接執行 UI 檔；是的話穩健定位 ThRigTools repo root 並插入 sys.path。"""
    import os as _thDevOs
    import sys as _thDevSys

    _name = globals().get('__name__')
    _package = globals().get('__package__')
    if (isinstance(_package, str) and _package
            and isinstance(_name, str)
            and _name.startswith(_package + '.')):
        _parent = _thDevSys.modules.get(_package)
        _spec = globals().get('__spec__')
        if (_parent is not None
                and getattr(_parent, '__path__', None) is not None
                and _spec is not None
                and getattr(_spec, 'name', None) == _name):
            return False

    def _isRootF(folder):
        return (bool(folder)
                and _thDevOs.path.isdir(
                    _thDevOs.path.join(folder, 'thRigToolsFiles'))
                and _thDevOs.path.isdir(
                    _thDevOs.path.join(folder, 'dev')))

    def _rootFromDirF(startDir):
        if not startDir or not isinstance(startDir, str):
            return ''
        try:
            current = _thDevOs.path.abspath(startDir)
        except Exception:
            return ''
        while current:
            if _isRootF(current):
                return current
            nested = _thDevOs.path.join(current, 'ThRigTools')
            if _isRootF(nested):
                return nested
            parent = _thDevOs.path.dirname(current)
            if parent == current:
                break
            current = parent
        return ''

    def _rootFromFileF(path):
        if not path or not isinstance(path, str):
            return ''
        try:
            if not _thDevOs.path.isfile(path):
                return ''
            return _rootFromDirF(_thDevOs.path.dirname(
                _thDevOs.path.abspath(path)))
        except Exception:
            return ''

    def _rootFromPathF(path):
        if not path or not isinstance(path, str):
            return ''
        try:
            if _thDevOs.path.isfile(path):
                return _rootFromFileF(path)
            if _thDevOs.path.isdir(path):
                return _rootFromDirF(path)
        except Exception:
            pass
        return ''

    def _insertF(root):
        if not root:
            return
        norm = _thDevOs.path.normcase(_thDevOs.path.normpath(root))
        for entry in _thDevSys.path:
            if (entry and _thDevOs.path.normcase(
                    _thDevOs.path.normpath(entry)) == norm):
                return
        _thDevSys.path.insert(0, root)

    anchors = []

    def _rememberF(path):
        if path and isinstance(path, str) and path not in anchors:
            anchors.append(path)

    # 1) __file__（只採信真的位於合法 ThRigTools repo 的值，忽略 stale globals）
    filePath = globals().get('__file__')
    if filePath:
        _rememberF(filePath)
        root = _rootFromFileF(filePath)
        if root:
            _insertF(root)
            return True

    # 2) 目前分頁 -> 最後 focused 分頁 -> 所有已開啟 Script Editor 分頁
    cmdsMod = None
    melMod = None
    try:
        import maya.cmds as cmdsMod
        import maya.mel as melMod
    except Exception:
        cmdsMod = None
        melMod = None
    names = []

    def _addNameF(path):
        if path and isinstance(path, str):
            names.append(path)
            _rememberF(path)

    if cmdsMod is not None and melMod is not None:
        try:
            _addNameF(melMod.eval('getCurrentExecuterFilename()'))
        except Exception:
            pass
        try:
            ctrl = melMod.eval(
                '$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter')
            if ctrl:
                _addNameF(cmdsMod.cmdScrollFieldExecuter(
                    ctrl, q=True, filename=True))
        except Exception:
            pass
        try:
            ctrls = cmdsMod.lsUI(type='cmdScrollFieldExecuter') or []
        except Exception:
            ctrls = []
        for ctrl in ctrls:
            try:
                _addNameF(cmdsMod.cmdScrollFieldExecuter(
                    ctrl, q=True, filename=True))
            except Exception:
                continue
    for namePath in names:
        root = _rootFromFileF(namePath)
        if root:
            _insertF(root)
            return True

    # 3) 已載入的 thRigToolsFiles／dev 套件（主工具已開或先前執行過）
    for modName in ('thRigToolsFiles', 'dev'):
        mod = _thDevSys.modules.get(modName)
        if mod is None:
            continue
        modFile = getattr(mod, '__file__', None)
        if modFile:
            _rememberF(modFile)
            root = _rootFromFileF(modFile)
            if root:
                _insertF(root)
                return True
        for modPath in (getattr(mod, '__path__', None) or []):
            _rememberF(modPath)
            root = _rootFromPathF(modPath)
            if root:
                _insertF(root)
                return True

    # 4) sys.path 與 cwd fallback
    for entry in list(_thDevSys.path):
        if not entry:
            continue
        _rememberF(entry)
        root = _rootFromPathF(entry)
        if root:
            _insertF(root)
            return True
    try:
        cwd = _thDevOs.getcwd()
    except Exception:
        cwd = ''
    if cwd:
        _rememberF(cwd)
        root = _rootFromPathF(cwd)
        if root:
            _insertF(root)
            return True

    # 5) 最後手段：從已開啟檔案／sys.path／cwd 的鄰近資料夾找 ThRigTools 特徵
    seenBases = set()
    for anchor in anchors:
        try:
            if _thDevOs.path.isfile(anchor):
                start = _thDevOs.path.dirname(_thDevOs.path.abspath(anchor))
            elif _thDevOs.path.isdir(anchor):
                start = _thDevOs.path.abspath(anchor)
            else:
                continue
        except Exception:
            continue
        base = start
        for _depth in range(4):
            if not base or base in seenBases:
                break
            seenBases.add(base)
            candidates = [base, _thDevOs.path.join(base, 'ThRigTools')]
            try:
                children = sorted(_thDevOs.listdir(base))[:400]
            except Exception:
                children = []
            for child in children:
                childPath = _thDevOs.path.join(base, child)
                if not _thDevOs.path.isdir(childPath):
                    continue
                candidates.append(childPath)
                candidates.append(
                    _thDevOs.path.join(childPath, 'ThRigTools'))
            for candidate in candidates:
                if _isRootF(candidate):
                    _insertF(candidate)
                    return True
            parent = _thDevOs.path.dirname(base)
            if parent == base:
                break
            base = parent

    return True


_thDevDirectRun = _thDevPrepareDirectRunF()

if not _thDevDirectRun:
    from . import thNewTool as nt
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thNewTool as nt
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thNewTool。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thNewTool", "thShowNewToolWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr


try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThUiConfig,
        ThUiComboBox,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiSeparationLine,
        ThUiToolBox,
        addTrItem,
        bindCallback,
        setKeyText,
        thTrLabelF,
        thUiButtonRowF,
        thUiSectionF,
        tr,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認以 File > Open Script 開啟 UI 檔，或先把 ThRigTools 資料夾加入 sys.path'
        '（import sys; sys.path.insert(0, r"<repo>\\ThRigTools")），'
        '且 thRigToolsFiles\\rig\\ui\\ 完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxNewTool',
    'thShowNewToolWindowF',
    'thCloseNewToolWindowF',
]

#: 操作回饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thNewTool]'

#: 獨立視窗標題前綴（install.py 的 _closeOldWindowsF 要同步加這個字串）
WINDOW_TITLE = 'New Tool'

#: combo 項目的穩定 id（不要用顯示文字判斷）
MODE_ITEMS = (
    ('newtool.ui.new_tool.mode_normal', nt.MODE_NORMAL),
    ('newtool.ui.new_tool.mode_strong', nt.MODE_STRONG),
)


class ThUiToolBoxNewTool(ThUiToolBox):
    """新工具工具箱：可放進 ThUiMain 分頁，也可單獨包進 ThUiOther 視窗。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(label_key='newtool.ui.new_tool.title', check=check)
        # 主工具列右上角「+」：在 ThUiMain 裡可另開 ThUiOther 小視窗（既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)

        self._buildUiF()
        # 狀態相依／版面重算：即時切換語系時重新量標籤欄寬與說明換行高度
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()
        self._helpSectionF()

    def _optionsSectionF(self):
        """「選項」區塊：ThUiFormLayout 參數表＋手排列＋分隔線＋按鈕列。

        按鈕與參數在同一個 thUiSectionF 區段內；同級功能再新增一個
        thUiSectionF，不另開巢狀小標題或第二個按鈕框。
        """
        grpBox, layout1 = thUiSectionF(
            self.layout, title_key='newtool.ui.new_tool.options')
        self.optionsSection = grpBox

        # 1) 表單式版面：ThUiFormLayout（右對齊標籤＋AllNonFixedFieldsGrow）
        form = ThUiFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(form)
        self.formLayout = form

        form.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('newtool.ui.new_tool.offset'))
        self.offsetSpin = ThUiDoubleSpinBox(1.0, -100.0, 100.0, 2)
        self.offsetSpin.setSingleStep(0.5)
        self.offsetSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.offsetSpin.setFixedWidth(ThUiConfig.pxF(58))
        setKeyText(self.offsetSpin, 'newtool.ui.new_tool.offset_tip', 'toolTip')
        form.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.offsetSpin)

        # 2) 手排列：不是表單的列（例如 preset／下拉）用 ThUiFieldLabel，
        #    不要 QLabel + setMinimumWidth；欄寬在 showEvent 量測後統一。
        modeRow = QtWidgets.QWidget()
        modeLayout = QtWidgets.QHBoxLayout()
        modeLayout.setContentsMargins(0, 0, 0, 0)
        modeLayout.setSpacing(2 * ThUiConfig.pxSize)
        modeRow.setLayout(modeLayout)
        layout1.addWidget(modeRow)
        self.modeFieldLabel = ThUiFieldLabel(
            tr_key='newtool.ui.new_tool.mode')
        modeLayout.addWidget(self.modeFieldLabel)
        self.modeCombo = ThUiComboBox()
        for text, value in MODE_ITEMS:
            addTrItem(self.modeCombo, text, value)  # 文字綁 key，邏輯看 userData
        setKeyText(self.modeCombo, 'newtool.ui.new_tool.mode_tip', 'toolTip')
        modeLayout.addWidget(self.modeCombo, 1)

        # 3) 表單／手排列與動作按鈕列之間的水平分隔線（沿用共用 QFrame#spLine）
        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        # 4) 動作按鈕列放在同一區段內、分隔線下方
        _, buttons = thUiButtonRowF(layout1, [
            ('newtool.ui.new_tool.run', self._runF, 1),
            ('newtool.ui.new_tool.reset', self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(
            self.runButton, 'newtool.ui.new_tool.run_tip', 'toolTip')
        setKeyText(
            self.resetButton, 'newtool.ui.new_tool.reset_tip', 'toolTip')

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(
            tr_key='newtool.ui.new_tool.help')
        self.helpLabel.setMinimumWidth(0)
        self.helpLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.helpLabel, 0)

    def _alignFieldLabelsF(self):
        """把所有手排 ThUiFieldLabel 設成同一欄寬（用標籤自己的字型量）。"""
        labels = self.findChildren(ThUiFieldLabel)
        if not labels:
            return
        width = 0
        for label in labels:
            metrics = label.fontMetrics()
            advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
            width = max(width, advance(label.text()))
        width = max(width, ThUiConfig.fieldLabelWidth * ThUiConfig.pxSize)
        width += 3 * ThUiConfig.pxSize  # QSS 的 padding-right
        for label in labels:
            label.setFixedWidth(width)

    def _fitWrappedLabelF(self, label):
        width = label.width()
        if width <= 0:
            return
        need = label.heightForWidth(width)
        if need > 0 and label.minimumHeight() != need:
            label.setMinimumHeight(need)

    def _onLanguageChangedF(self):
        self._alignFieldLabelsF()
        self._fitWrappedLabelF(self.helpLabel)

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        # QSS 字型要第一次 show polish 才定案；欄寬與說明換行高度在這裡重算。
        self._alignFieldLabelsF()
        self._fitWrappedLabelF(self.helpLabel)

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self._fitWrappedLabelF(self.helpLabel)

    # ---------------------------------------------------------- 操作

    def _resetF(self):
        """只把面板清回預設（清單、參數、狀態），不動場景。"""
        self.offsetSpin.setValue(1.0)
        self.modeCombo.setCurrentIndex(0)
        self._printF(tr('newtool.ui.new_tool.options_reset_scene_unchanged'))

    def _runF(self):
        offset = float(self.offsetSpin.value())
        # 邏輯一律用 userData（穩定 id），不要 currentText()
        mode = self.modeCombo.currentData() or nt.MODE_NORMAL
        self._printF(tr('newtool.ui.new_tool.running_fmt', p0=offset, p1=mode))
        try:
            result = nt.thNewToolApplyF(offset=offset, mode=mode, verbose=False)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('newtool.ui.new_tool.failed_fmt', p0=exc))
            return
        status = result.get('status')
        if status == 'no_selection':
            self._printF(tr('newtool.ui.new_tool.nothing_selected'))
            return
        if status == 'no_transform':
            self._printF(tr('newtool.ui.new_tool.no_transformable_object'))
            return
        self._printF(tr(
            'newtool.ui.new_tool.done_fmt',
            p0=result.get('moved', 0),
            p1=offset,
        ))

    def _printF(self, text):
        """一次性工具的回饋一律 print 到 Script Editor，加工具前綴。

        不要改成 ``@thGetSysMessageF``：那個 decorator 只接到舊 ``ThUiMain``
        工具箱方法的日誌框，在 ``ThUiOther``／新工具 UI 沒有作用。
        """
        lines = str(text or '').splitlines() or ['']
        for line in lines:
            if line:
                print('%s %s' % (TOOL_LOG_PREFIX, line))
            else:
                print(TOOL_LOG_PREFIX)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowNewToolWindowF(parent=None):
    """開一扇獨立的 ThUiOther 小視窗；已開著且版本相同就提到前面。"""
    global _WINDOW
    version = getattr(nt, '__version__', '0.0.0')
    try:
        if _WINDOW is not None:
            if (_WINDOW.isVisible()
                    and _WINDOW.property('ntVersion') == version):
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                return _WINDOW
            # 已按 X 關閉（隱藏）或舊版：清掉重建，不留下隱藏視窗
            _WINDOW.close()
            _WINDOW.deleteLater()
            _WINDOW = None
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    # 模組被 reload 過時，舊視窗還活著但 _WINDOW 已指不到它 → 用標題找回同一扇
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if not (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    continue
                if (widget.isVisible()
                        and widget.property('ntVersion') == version):
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    return widget
                widget.close()
                widget.deleteLater()
            except RuntimeError:
                continue

    # ifSpacerItem=False：短表單不需要捲軸，內容高度由各區段 sizeHint 決定。
    window = ThUiOther(ThUiToolBoxNewTool, False, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, version))
    window.setProperty('ntVersion', version)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 保留 top title bar（工具標題列），只隱藏 +／...／? 按鈕；獨立視窗
    # （含 direct-run）維持與主工具「+」相同的完整 ThUiOther 版面。
    top.show()
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    if app is not None:
        app.processEvents()
    try:
        window.toolBox._alignFieldLabelsF()
        window.toolBox._fitWrappedLabelF(window.toolBox.helpLabel)
        window.setSizeF()
    except RuntimeError:
        pass
    _WINDOW = window
    return window


def thCloseNewToolWindowF():
    """關掉所有獨立 New Tool 視窗（沒開就什麼都不做；不動主工具內嵌實例）。"""
    global _WINDOW
    try:
        if _WINDOW is not None:
            _WINDOW.close()
            _WINDOW.deleteLater()
    except RuntimeError:
        pass
    _WINDOW = None
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                # 只收獨立視窗（ThUiOther）；主工具內嵌的實例不是頂層視窗
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                continue
    _WINDOW = None


# ------------------------------------------------------------------ dev 直接執行
# 在 Maya Script Editor 以 File > Open Script 開啟本檔後執行整份檔案（或 runpy／
# exec 直接執行）時，_thDevDirectRun 為 True，交給共用 dev runner 重載本工具核心／
# UI、必要時初始化 UI、關舊同標題視窗再開 ThUiOther；正常被 main.py 匯入時
# _thDevDirectRun 為 False，不會執行也不會開窗。
if _thDevDirectRun:
    from dev.thDevInstall import thDevRunUiF
    thDevRunUiF('thNewTool', 'thShowNewToolWindowF')
