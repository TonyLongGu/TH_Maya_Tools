# -*- coding:utf-8 -*-
r"""時間／影格換算 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

這個檔案只負責介面與參數收集，換算、驗證與訊息全部在
``thTimeFrameConvert.py``，不重複實作算式。

用法
----
A) 獨立浮動視窗（原型與升格後都可用）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thTimeFrameConvertUI as ui
    ui.thShowTimeFrameConvertWindowF()      # 關閉用 ui.thCloseTimeFrameConvertWindowF()

B) 主工具列（升格後由 main.py 的 dynamicModeF 函式內 import 並 append）::

    from thRigToolsFiles.thTimeFrameConvertUI import ThUiToolBoxTimeFrameConvert
    widgetList.append(ThUiToolBoxTimeFrameConvert(layout, True))

版面規則
--------
* 全部用 ``thRigToolsFiles.rig.ui.widgets`` 的框架元件，不複製框架、不自訂樣式。
* 兩個區段：「影格 → 時間」與「時間 → 影格」各用 ``thUiSectionF``；參數用
  ``ThUiFormLayout``／``thTrLabelF``，時間四欄的手排列用 ``ThUiFieldLabel``；
  表單與按鈕列之間有 ``ThUiSeparationLine('H')``，按鈕列用 ``thUiButtonRowF``。
* 尺寸一律 ``ThUiConfig.pxF()``／``* ThUiConfig.pxSize``，不寫死 px。
* 操作回饋：一次性工具不設狀態列／結果框，訊息一律用 ``print`` 輸出到 Maya
  Script Editor（stdout），加 ``[thTimeFrameConvert]`` 前綴；框架的
  ``thGetSysMessageF`` 只適用舊 ``ThUiMain`` 工具箱方法，不適用本工具或
  ``ThUiOther``（詳見 docs/NEW_TOOL_GUIDE.md §5）。
* 所有文字走語意 key ``time_frame_convert.ui.*``，三語 JSON catalog 同步加 key。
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
    from . import thTimeFrameConvert as tfc
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thTimeFrameConvert as tfc
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thTimeFrameConvert。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thTimeFrameConvert", "thShowTimeFrameConvertWindowF")。\n'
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
        ThUiSpinBox,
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
        '請確認 ThRigTools 資料夾在 sys.path 裡，且 thRigToolsFiles\\rig\\ui\\ '
        '完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxTimeFrameConvert',
    'thShowTimeFrameConvertWindowF',
    'thCloseTimeFrameConvertWindowF',
]

#: 操作回饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thTimeFrameConvert]'

#: 獨立視窗標題前綴（install.py 的 _closeOldWindowsF 要同步加這個字串）
WINDOW_TITLE = 'Time Frame Convert'

#: UI 數值框範圍（核心會再驗證）；FPS 下限不設 0 讓 UI 至少可輸入極小值，
#: 真正「fps 必須 > 0／有限」的判定以核心回傳結果為準。
FPS_UI_MIN = 0.001
FPS_UI_MAX = 10000.0
FPS_UI_DECIMALS = 3
SPIN_WIDTH = 58
TIME_SPIN_WIDTH = 36


class ThUiToolBoxTimeFrameConvert(ThUiToolBox):
    """時間／影格換算工具箱：可獨立成一扇窗，也可放進 ThUiMain 的分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='time_frame_convert.ui.time_frame_convert.title',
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
        self._frameToTimeSectionF()
        self._timeToFrameSectionF()
        self._helpSectionF()

    def _frameToTimeSectionF(self):
        """「影格 → 時間」區塊：參數表＋分隔線＋按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout,
            title_key='time_frame_convert.ui.time_frame_convert.frame_to_time')
        self.frameToTimeSection = grpBox

        form = ThUiFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(form)
        self.frameToTimeForm = form

        form.setWidget(
            0, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.frames'))
        self.ffFrame = ThUiSpinBox(value_=0)
        self.ffFrame.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.ffFrame.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.ffFrame,
                   'time_frame_convert.ui.time_frame_convert.frames_tip',
                   'toolTip')
        form.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.ffFrame)

        form.setWidget(
            1, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.fps'))
        self.ffFps = ThUiDoubleSpinBox(
            tfc.DEFAULT_FPS, FPS_UI_MIN, FPS_UI_MAX, FPS_UI_DECIMALS)
        self.ffFps.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.ffFps.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.ffFps,
                   'time_frame_convert.ui.time_frame_convert.fps_tip',
                   'toolTip')
        form.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.ffFps)

        self.frameToTimeSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.frameToTimeSeparator)

        _, buttons = thUiButtonRowF(layout1, [
            ('time_frame_convert.ui.time_frame_convert.frame_to_time_run',
             self._runFrameToTimeF, 1),
            ('time_frame_convert.ui.time_frame_convert.reset',
             self._resetF),
        ])
        self.runFrameToTimeButton, self.resetButton = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(self.runFrameToTimeButton,
                   'time_frame_convert.ui.time_frame_convert.frame_to_time_run_tip',
                   'toolTip')
        setKeyText(self.resetButton,
                   'time_frame_convert.ui.time_frame_convert.reset_tip',
                   'toolTip')

    def _timeToFrameSectionF(self):
        """「時間 → 影格」區塊：手排時間列＋表單＋分隔線＋按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout,
            title_key='time_frame_convert.ui.time_frame_convert.time_to_frame')
        self.timeToFrameSection = grpBox

        # 手排列：四個時間數值框共用一個 ThUiFieldLabel，欄寬在 showEvent 量測統一
        timeRow = QtWidgets.QWidget()
        timeRowLayout = QtWidgets.QHBoxLayout()
        timeRowLayout.setContentsMargins(0, 0, 0, 0)
        timeRowLayout.setSpacing(2 * ThUiConfig.pxSize)
        timeRow.setLayout(timeRowLayout)
        layout1.addWidget(timeRow)
        self.timePartsLabel = ThUiFieldLabel(
            tr_key='time_frame_convert.ui.time_frame_convert.time_parts')
        setKeyText(self.timePartsLabel,
                   'time_frame_convert.ui.time_frame_convert.time_parts_tip',
                   'toolTip')
        timeRowLayout.addWidget(self.timePartsLabel)
        self.tfHour = ThUiSpinBox(value_=0)
        self.tfMinute = ThUiSpinBox(value_=0)
        self.tfSecond = ThUiSpinBox(value_=0)
        self.tfFrame = ThUiSpinBox(value_=0)
        for spin in (self.tfHour, self.tfMinute, self.tfSecond, self.tfFrame):
            spin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
            spin.setFixedWidth(ThUiConfig.pxF(TIME_SPIN_WIDTH))
            setKeyText(spin,
                       'time_frame_convert.ui.time_frame_convert.time_parts_tip',
                       'toolTip')
            timeRowLayout.addWidget(spin)

        form = ThUiFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(form)
        self.timeToFrameForm = form

        form.setWidget(
            0, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.fps'))
        self.tfFps = ThUiDoubleSpinBox(
            tfc.DEFAULT_FPS, FPS_UI_MIN, FPS_UI_MAX, FPS_UI_DECIMALS)
        self.tfFps.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.tfFps.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.tfFps,
                   'time_frame_convert.ui.time_frame_convert.fps_tip',
                   'toolTip')
        form.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.tfFps)

        form.setWidget(
            1, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.add_frame'))
        self.addFrame = ThUiSpinBox(value_=0)
        self.addFrame.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.addFrame.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.addFrame,
                   'time_frame_convert.ui.time_frame_convert.add_frame_tip',
                   'toolTip')
        form.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.addFrame)

        self.timeToFrameSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.timeToFrameSeparator)

        _, buttons = thUiButtonRowF(layout1, [
            ('time_frame_convert.ui.time_frame_convert.time_to_frame_run',
             self._runTimeToFrameF, 1),
        ])
        self.runTimeToFrameButton = buttons[0]
        setKeyText(self.runTimeToFrameButton,
                   'time_frame_convert.ui.time_frame_convert.time_to_frame_run_tip',
                   'toolTip')

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(
            tr_key='time_frame_convert.ui.time_frame_convert.help')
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
        """只把面板欄位清回預設（不動場景）。"""
        self.ffFrame.setValue(0)
        self.ffFps.setValue(float(tfc.DEFAULT_FPS))
        self.tfHour.setValue(0)
        self.tfMinute.setValue(0)
        self.tfSecond.setValue(0)
        self.tfFrame.setValue(0)
        self.tfFps.setValue(float(tfc.DEFAULT_FPS))
        self.addFrame.setValue(0)
        self._printF(tr(
            'time_frame_convert.ui.time_frame_convert.options_reset_scene_unchanged'))

    def _runF(self):
        """依序執行兩個方向的換算（各自印一行結果到 Script Editor）。"""
        self._runFrameToTimeF()
        self._runTimeToFrameF()

    @staticmethod
    def _fpsValueF(spin):
        """整數 FPS（例如 30.0）轉回 int，讓影格結果維持整數表示。"""
        value = float(spin.value())
        return int(value) if value.is_integer() else value

    def _runFrameToTimeF(self):
        frame = self.ffFrame.value()
        fps = self._fpsValueF(self.ffFps)
        try:
            result = tfc.thFrameToTimeF(frame, fps)
        except Exception as exc:  # pragma: no cover - 核心回傳 dict，僅保底
            self._printF(tr(
                'time_frame_convert.ui.time_frame_convert.failed_fmt', p0=exc))
            return
        self._printF(result.get('message') or result.get('text') or '')

    def _runTimeToFrameF(self):
        fps = self._fpsValueF(self.tfFps)
        try:
            result = tfc.thTimeToFrameResultF(
                hour=self.tfHour.value(),
                minute=self.tfMinute.value(),
                second=self.tfSecond.value(),
                frame=self.tfFrame.value(),
                fps=fps,
                addFrame=self.addFrame.value(),
            )
        except Exception as exc:  # pragma: no cover - 核心回傳 dict，僅保底
            self._printF(tr(
                'time_frame_convert.ui.time_frame_convert.failed_fmt', p0=exc))
            return
        self._printF(result.get('message') or result.get('text') or '')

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


def thShowTimeFrameConvertWindowF(parent=None):
    """開一扇獨立的 ThUiOther 小視窗；已開著且版本相同就提到前面。"""
    global _WINDOW
    version = getattr(tfc, '__version__', '0.0.0')
    try:
        if _WINDOW is not None:
            if (_WINDOW.isVisible()
                    and _WINDOW.property('tfcVersion') == version):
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
                        and widget.property('tfcVersion') == version):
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
        ThUiToolBoxTimeFrameConvert, False, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, version))
    window.setProperty('tfcVersion', version)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 保留 top title bar（工具標題列），只隱藏 +／...／? 按鈕；與主工具「+」一致
    top.show()
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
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


def thCloseTimeFrameConvertWindowF():
    """關掉所有獨立 Time Frame Convert 視窗（沒開就什麼都不做；不動主工具內嵌實例）。"""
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


if _thDevDirectRun:
    from dev.thDevInstall import thDevRunUiF
    thDevRunUiF('thTimeFrameConvert', 'thShowTimeFrameConvertWindowF')
