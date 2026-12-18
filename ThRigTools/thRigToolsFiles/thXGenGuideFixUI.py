# -*- coding:utf-8 -*-
r"""XGen 曲線一鍵校正 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

這個檔案只負責「介面與參數收集」，幾何校正、dynamic guide 連線、Density Mask
更新與 baseline 全部在 ``thXGenGuideFix.py``，不重複實作。

兩種用法
--------
A) 獨立浮動視窗（開發期原型，也是升格後的獨立入口）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thXGenGuideFixUI as ui
    ui.thShowXGenGuideFixWindowF()      # 關閉用 ui.thCloseXGenGuideFixWindowF()

    開發時也可以在 Maya Script Editor「File > Open Script」開啟本檔（會開新分頁並保留
    檔名關聯，請在該分頁執行；不要把內容貼到未關聯檔名的舊分頁）後直接按
    Ctrl+Enter／Execute 執行整份檔案：檔頭短 bootstrap 會委派共用
    ``ThRigTools/dev/thDevInstall.py`` 的 ``thDevPrepareDirectRunF`` 定位 repo，
    尾端 dev 段再呼叫 ``thDevRunUiF`` 重載本工具核心／UI、必要時初始化 UI、
    關舊同標題 ThUiOther 再開最新原型窗（詳見 docs/NEW_TOOL_GUIDE.md §2）。

B) 併進主工具列::

    在 ``rig/ui/main.py`` 的 ``commonModeF`` 內加::

        from thRigToolsFiles.thXGenGuideFixUI import ThUiToolBoxXGenGuideFix
        widgetList.append(ThUiToolBoxXGenGuideFix(layout, False))

    升格後主工具列右上角 ``+`` 由 connShowOtherWinF(self.__class__) 自動開 ThUiOther。

版面規則
--------
* 全部用 ``thRigToolsFiles.rig.ui.widgets`` 的框架元件，不複製框架、不自訂樣式。
* 「校正選項」區塊是 ``thUiSectionF`` 建的框：``ThUiFormLayout`` 參數表
  （頭皮形狀、Root 淨空、曲線淨空、Mask 半徑）＋手排列的 ``ThUiFieldLabel``
  （XGen 目錄）＋``ThUiSeparationLine('H')``＋``thUiButtonRowF`` 動作按鈕列；
  說明文字 ``ThUiLabelAnnotation`` 在框外。
* 尺寸一律 ``ThUiConfig.pxF()``／``* ThUiConfig.pxSize``，不寫死 px。
* 操作回饋：一次性工具不設狀態列／結果框，訊息用 ``print`` 輸出到 Maya Script
  Editor（stdout），加 ``[thXGenGuideFix]`` 前綴。選取多條曲線時呼叫核心
  ``thFixSelectedCurvesF``（依序、同一次 undo、失敗不中斷其他）；單條維持原
  ``thFixSelectedCurveF`` 流程與報告。框架的 ``thGetSysMessageF``
  只適用舊 ``rig/ui/toolboxes_*`` 且需 ``ThUiMain`` 日誌視窗存在，不適用本工具
  或 ``ThUiOther``（詳見 docs/NEW_TOOL_GUIDE.md §5）。
* 所有文字走語意 key ``xgen_guide_fix.ui.*``，三語 JSON catalog 同步加 key。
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

if not _thDevDirectRun:
    from . import thXGenGuideFix as xg
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thXGenGuideFix as xg
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thXGenGuideFix。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thXGenGuideFix", "thShowXGenGuideFixWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr


try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiSeparationLine,
        ThUiToolBox,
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
    'ThUiToolBoxXGenGuideFix',
    'thShowXGenGuideFixWindowF',
    'thCloseXGenGuideFixWindowF',
]

#: 操作回饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thXGenGuideFix]'

#: 獨立視窗標題前綴（install.py 的 _closeOldWindowsF 要同步加這個字串）
WINDOW_TITLE = 'XGen Guide Fix'


class ThUiToolBoxXGenGuideFix(ThUiToolBox):
    """XGen 曲線一鍵校正工具箱：可獨立成一扇窗，也可放進 ThUiMain 分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='xgen_guide_fix.ui.xgen_guide_fix.xgen_guide_fix',
            check=check)
        # 右上角「+」：在 ThUiMain 裡可另開 ThUiOther 小視窗（既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        self._buildUiF()
        # 即時切換語系時重新量標籤欄寬與說明換行高度
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()
        self._helpSectionF()
        self._alignRowHeightsF()

    def _alignRowHeightsF(self):
        """表單欄位同高（spin box 與 line edit 高度不同會讓列距跳動）。"""
        fields = (self.scalpEdit, self.rootClearanceSpin,
                  self.curveClearanceSpin, self.maskRadiusSpin,
                  self.xgenDirEdit)
        height = max(field.sizeHint().height() for field in fields)
        for field in fields:
            field.setFixedHeight(height)
        self._fitWrappedLabelF(self.helpLabel)

    def _optionsSectionF(self):
        """「校正選項」區塊：ThUiFormLayout 表單＋手排 XGen 目錄列＋分隔線＋按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout, title_key='xgen_guide_fix.ui.xgen_guide_fix.options')
        self.optionsSection = grpBox

        form = ThUiFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(form)
        self.formLayout = form

        # 0) 頭皮形狀（預設 SCALP_growShape）
        form.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_guide_fix.ui.xgen_guide_fix.scalp_shape'))
        self.scalpEdit = QtWidgets.QLineEdit(xg.DEFAULT_SCALP_SHAPE)
        setKeyText(self.scalpEdit,
                   'xgen_guide_fix.ui.xgen_guide_fix.scalp_shape_tip', 'toolTip')
        form.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.scalpEdit)

        # 1) Root 淨空
        form.setWidget(1, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_guide_fix.ui.xgen_guide_fix.root_clearance'))
        self.rootClearanceSpin = ThUiDoubleSpinBox(
            xg.ROOT_CLEARANCE, 0.0, 10.0, 3)
        self.rootClearanceSpin.setSingleStep(0.01)
        self.rootClearanceSpin.setAlignment(
            QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        setKeyText(self.rootClearanceSpin,
                   'xgen_guide_fix.ui.xgen_guide_fix.root_clearance_tip',
                   'toolTip')
        form.setWidget(1, QtWidgets.QFormLayout.FieldRole,
                       self.rootClearanceSpin)

        # 2) 曲線淨空
        form.setWidget(2, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_guide_fix.ui.xgen_guide_fix.curve_clearance'))
        self.curveClearanceSpin = ThUiDoubleSpinBox(
            xg.CURVE_CLEARANCE, 0.0, 10.0, 3)
        self.curveClearanceSpin.setSingleStep(0.01)
        self.curveClearanceSpin.setAlignment(
            QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        setKeyText(self.curveClearanceSpin,
                   'xgen_guide_fix.ui.xgen_guide_fix.curve_clearance_tip',
                   'toolTip')
        form.setWidget(2, QtWidgets.QFormLayout.FieldRole,
                       self.curveClearanceSpin)

        # 3) Mask 半徑
        form.setWidget(3, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_guide_fix.ui.xgen_guide_fix.mask_radius'))
        self.maskRadiusSpin = ThUiDoubleSpinBox(
            xg.MASK_ROOT_RADIUS, 0.0, 50.0, 2)
        self.maskRadiusSpin.setSingleStep(0.1)
        self.maskRadiusSpin.setAlignment(
            QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        setKeyText(self.maskRadiusSpin,
                   'xgen_guide_fix.ui.xgen_guide_fix.mask_radius_tip', 'toolTip')
        form.setWidget(3, QtWidgets.QFormLayout.FieldRole,
                       self.maskRadiusSpin)

        # 手排列：XGen 目錄（ThUiFieldLabel；欄寬在 showEvent 量測統一）
        dirRow = QtWidgets.QWidget()
        dirLayout = QtWidgets.QHBoxLayout()
        dirLayout.setContentsMargins(0, 0, 0, 0)
        dirLayout.setSpacing(2 * ThUiConfig.pxSize)
        dirRow.setLayout(dirLayout)
        layout1.addWidget(dirRow)
        self.xgenDirLabel = ThUiFieldLabel(
            tr_key='xgen_guide_fix.ui.xgen_guide_fix.xgen_dir')
        dirLayout.addWidget(self.xgenDirLabel)
        self.xgenDirEdit = QtWidgets.QLineEdit('')
        setKeyText(self.xgenDirEdit,
                   'xgen_guide_fix.ui.xgen_guide_fix.xgen_dir_placeholder',
                   'placeholderText')
        setKeyText(self.xgenDirEdit,
                   'xgen_guide_fix.ui.xgen_guide_fix.xgen_dir_tip',
                   'toolTip')
        dirLayout.addWidget(self.xgenDirEdit, 1)

        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        _, buttons = thUiButtonRowF(layout1, [
            ('xgen_guide_fix.ui.xgen_guide_fix.fix_and_sync', self._runF, 1),
            ('xgen_guide_fix.ui.xgen_guide_fix.reset', self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(self.runButton,
                   'xgen_guide_fix.ui.xgen_guide_fix.fix_and_sync_tip',
                   'toolTip')
        setKeyText(self.resetButton,
                   'xgen_guide_fix.ui.xgen_guide_fix.reset_tip', 'toolTip')

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(
            tr_key='xgen_guide_fix.ui.xgen_guide_fix.help')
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
        self._alignRowHeightsF()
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
        """只把面板清回預設（選項），不動場景。"""
        self.scalpEdit.setText(xg.DEFAULT_SCALP_SHAPE)
        self.rootClearanceSpin.setValue(xg.ROOT_CLEARANCE)
        self.curveClearanceSpin.setValue(xg.CURVE_CLEARANCE)
        self.maskRadiusSpin.setValue(xg.MASK_ROOT_RADIUS)
        self.xgenDirEdit.setText('')
        self._printF(tr('xgen_guide_fix.ui.xgen_guide_fix.options_reset_scene_unchanged'))

    def _runF(self):
        xgen_dir = (self.xgenDirEdit.text() or '').strip() or None
        kwargs = dict(
            scalp_shape=(self.scalpEdit.text() or '').strip() or xg.DEFAULT_SCALP_SHAPE,
            root_clearance=float(self.rootClearanceSpin.value()),
            curve_clearance=float(self.curveClearanceSpin.value()),
            mask_root_radius=float(self.maskRadiusSpin.value()),
            xgen_dir=xgen_dir,
            verbose=False,
        )
        app = QtWidgets.QApplication.instance()
        cursor = None
        if app is not None:
            try:
                cursor = getattr(QtCore.Qt, 'WaitCursor', None)
                if cursor is None:
                    cursor = QtCore.Qt.CursorShape.WaitCursor
                app.setOverrideCursor(cursor)
            except Exception:
                cursor = None
        try:
            resolved = xg.thResolveSelectedCurvesF()
            if len(resolved.get('curves') or []) > 1:
                result = xg.thFixSelectedCurvesF(**kwargs)
            else:
                result = xg.thFixSelectedCurveF(**kwargs)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr(
                'xgen_guide_fix.ui.xgen_guide_fix.failed_fmt', p0=exc))
            return
        finally:
            if cursor is not None:
                try:
                    app.restoreOverrideCursor()
                except Exception:
                    pass
        if not isinstance(result, dict):
            self._printF(tr(
                'xgen_guide_fix.ui.xgen_guide_fix.failed_fmt', p0=result))
            return
        report = result.get('report') or result.get('message') or ''
        self._printF(report)

    def _printF(self, text):
        """一次性工具的回饋一律 print 到 Maya Script Editor，加工具前綴。"""
        lines = str(text or '').splitlines() or ['']
        for line in lines:
            if line:
                print('%s %s' % (TOOL_LOG_PREFIX, line))
            else:
                print(TOOL_LOG_PREFIX)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowXGenGuideFixWindowF(parent=None):
    """開一扇獨立的 ThUiOther 小視窗；已開著且版本相同就提到前面。"""
    global _WINDOW
    version = getattr(xg, '__version__', '0.0.0')
    try:
        if _WINDOW is not None:
            if (_WINDOW.isVisible()
                    and _WINDOW.property('xgFixVersion') == version):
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
                        and widget.property('xgFixVersion') == version):
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    return widget
                widget.close()
                widget.deleteLater()
            except RuntimeError:
                continue

    # ifSpacerItem=False：短表單不需要捲軸，內容高度由各區段 sizeHint 決定。
    window = ThUiOther(
        ThUiToolBoxXGenGuideFix, False, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, version))
    window.setProperty('xgFixVersion', version)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 保留 top title bar（黑色「XGen Guide 校正」標題列），只隱藏 +／...／?
    # 按鈕；這樣獨立視窗（含 direct-run）與主工具「+」的完整 ThUiOther 版面一致。
    top.show()
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    # show() 之後立刻登記，後續版面調整若丟例外才不會留下沒被追蹤的視窗
    _WINDOW = window
    if app is not None:
        app.processEvents()
    try:
        window.toolBox._alignFieldLabelsF()
        window.toolBox._fitWrappedLabelF(window.toolBox.helpLabel)
        window.setSizeF()
    except RuntimeError:
        pass
    return window


def thCloseXGenGuideFixWindowF():
    """關掉所有獨立 XGen Guide Fix 視窗（沒開就什麼都不做；不動主工具內嵌實例）。"""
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
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    windows.append(widget)
            except RuntimeError:
                continue
    closed = []
    for window in windows:
        if any(window is seen for seen in closed):
            continue
        closed.append(window)
        try:
            window.close()
            window.deleteLater()
        except RuntimeError:
            continue


# ------------------------------------------------------------------ dev 直接執行
# 在 Maya Script Editor 以 File > Open Script 開啟本檔後執行整份檔案（或 runpy／
# exec 直接執行）時，_thDevDirectRun 為 True，交給共用 dev runner 重載本工具核心／
# UI、必要時初始化 UI、關舊同標題視窗再開 ThUiOther；正常被 main.py 匯入時
# _thDevDirectRun 為 False，不會執行也不會開窗。
if _thDevDirectRun:
    from dev.thDevInstall import thDevRunUiF
    thDevRunUiF('thXGenGuideFix', 'thShowXGenGuideFixWindowF')
