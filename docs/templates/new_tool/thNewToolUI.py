# -*- coding:utf-8 -*-
r"""純表單 UI 骨架，使用同一個 toolbox 嵌入主工具或開獨立 ThUiOther。

依 docs/NEW_TOOL_GUIDE.md 複製並改名，在 Maya Script Editor 用 File > Open Script
開啟本檔後執行整份，驗證完成再正式整合。保留檔頭 bootstrap 與尾端 dev run。

本例有參數表、執行與重置，使用 ThUiFormLayout 和 thTrLabelF。標籤的三語譯文保留
半形冒號。需要手排列、說明或場景安裝狀態時，再依 docs/UI_STYLE.md 選共用元件。
工具輸出以固定前綴印到 Script Editor。
"""


# 直接執行 bootstrap：從 Script Editor 分頁或 __file__ 找 repo，載入 dev/thDevInstall.py 共用 helper。
def _thDevPrepareDirectRunF():
    import sys

    package, name = globals().get('__package__'), globals().get('__name__')
    if (isinstance(package, str) and package and isinstance(name, str)
            and name.startswith(package + '.')
            and getattr(sys.modules.get(package), '__path__', None) is not None
            and getattr(globals().get('__spec__'), 'name', None) == name):
        return False

    import os
    import runpy

    def query(func):
        try:
            return func()
        except Exception:
            return None

    current = focused = None
    tabs = ()
    try:
        from maya import cmds, mel
    except ImportError:
        pass
    else:
        current = query(lambda: mel.eval('getCurrentExecuterFilename()'))
        control = query(lambda: mel.eval('$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter'))
        focused = query(lambda: cmds.cmdScrollFieldExecuter(control, q=True, filename=True)) if control else None
        controls = query(lambda: cmds.lsUI(type='cmdScrollFieldExecuter')) or ()
        tabs = [query(lambda tab=c: cmds.cmdScrollFieldExecuter(tab, q=True, filename=True)) for c in controls]
    file_hint = globals().get('__file__')
    for path in (current, focused, *tabs, file_hint):
        if not isinstance(path, str) or os.path.basename(path) != 'thNewToolUI.py':
            continue
        folder = os.path.dirname(os.path.realpath(path))
        if os.path.basename(folder) != 'thRigToolsFiles':
            continue
        helper = os.path.join(os.path.dirname(folder), 'dev', 'thDevInstall.py')
        if os.path.isfile(path) and os.path.isfile(helper):
            return runpy.run_path(helper)['_bootstrapDirectRunUiF']('thNewTool', current, focused, tabs, file_hint)
    raise ImportError('Cannot locate the tool source. Use File > Open Script to run its Python tab, '
                      'or run thDevRunUiFileF with the absolute UI path in a fresh Maya session.')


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
        ThUiFormLayout,
        ThUiOther,
        ThUiSeparationLine,
        ThUiToolBox,
        addTrItem,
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

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()

    def _optionsSectionF(self):
        """在同一區段放參數表與動作。"""
        grpBox, layout1 = thUiSectionF(
            self.layout, title_key='newtool.ui.new_tool.options')
        self.optionsSection = grpBox

        # 表單式版面：ThUiFormLayout（右對齊標籤＋AllNonFixedFieldsGrow）
        form = ThUiFormLayout(spacing=2, margins=0)
        layout1.addLayout(form)
        self.formLayout = form

        self.offsetSpin = ThUiDoubleSpinBox(1.0, -100.0, 100.0, 2)
        self.offsetSpin.setSingleStep(0.5)
        self.offsetSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.offsetSpin.setFixedWidth(ThUiConfig.pxF(58))
        setKeyText(self.offsetSpin, 'newtool.ui.new_tool.offset_tip', 'toolTip')
        form.setFieldF(0, thTrLabelF('newtool.ui.new_tool.offset'), self.offsetSpin)

        self.modeCombo = ThUiComboBox()
        for key, value in MODE_ITEMS:
            addTrItem(self.modeCombo, key, value)
        setKeyText(self.modeCombo, 'newtool.ui.new_tool.mode_tip', 'toolTip')
        form.setFieldF(1, thTrLabelF('newtool.ui.new_tool.mode'), self.modeCombo)

        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        # 動作按鈕列放在同一區段內、分隔線下方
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

    # ifSpacerItem=True：與主工具「+」一致，內容包在 ThUiScrollAreaWithAnimation（垂直滾動條 AlwaysOn）。
    window = ThUiOther(ThUiToolBoxNewTool, True, 380, None, parent=parent)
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
    thDevRunUiF = _thDevDirectRun
    thDevRunUiF('thNewTool', 'thShowNewToolWindowF')
