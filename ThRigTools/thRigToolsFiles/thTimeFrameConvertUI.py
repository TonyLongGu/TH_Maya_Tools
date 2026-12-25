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
  ``ThUiFormLayout``／``thTrLabelF``，「影格／FPS」同列用 ``ThUiFieldLabel``；
  表單與按鈕列之間有 ``ThUiSeparationLine('H')``，按鈕列用 ``thUiButtonRowF``。
* 數值框不固定寬度，讓列內欄位撐滿面板寬度（窄面板不會擠在左側）；
  只有時間四欄各設最小寬度，平均分配整列。
* 尺寸一律 ``ThUiConfig.pxF()``／``* ThUiConfig.pxSize``，不寫死 px。
* 操作回饋：一次性工具不設狀態列／結果框，訊息一律用 ``print`` 輸出到 Maya
  Script Editor（stdout），加 ``[thTimeFrameConvert]`` 前綴；框架的
  ``thGetSysMessageF`` 只適用舊 ``ThUiMain`` 工具箱方法，不適用本工具或
  ``ThUiOther``（詳見 docs/NEW_TOOL_GUIDE.md §5）。
* 所有文字走語意 key ``time_frame_convert.ui.*``，三語 JSON catalog 同步加 key。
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
        if not isinstance(path, str) or os.path.basename(path) != 'thTimeFrameConvertUI.py':
            continue
        folder = os.path.dirname(os.path.realpath(path))
        if os.path.basename(folder) != 'thRigToolsFiles':
            continue
        helper = os.path.join(os.path.dirname(folder), 'dev', 'thDevInstall.py')
        if os.path.isfile(path) and os.path.isfile(helper):
            return runpy.run_path(helper)['_bootstrapDirectRunUiF']('thTimeFrameConvert', current, focused, tabs, file_hint)
    raise ImportError('Cannot locate the tool source. Use File > Open Script to run its Python tab, '
                      'or run thDevRunUiFileF with the absolute UI path in a fresh Maya session.')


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
        thUiRowF,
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
        """「影格 → 時間」區塊：影格／FPS 同列＋分隔線＋按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout,
            title_key='time_frame_convert.ui.time_frame_convert.frame_to_time')
        self.frameToTimeSection = grpBox

        rowLayout = thUiRowF(layout1, spacing=2, margins=0)
        self.ffFrameLabel = ThUiFieldLabel(
            width=0, tr_key='time_frame_convert.ui.time_frame_convert.frames')
        rowLayout.addWidget(self.ffFrameLabel)
        self.ffFrame = ThUiSpinBox(value_=0)
        self.ffFrame.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.ffFrame.setMinimumWidth(ThUiConfig.pxF(SPIN_WIDTH))
        self.ffFrame.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        setKeyText(self.ffFrame,
                   'time_frame_convert.ui.time_frame_convert.frames_tip',
                   'toolTip')
        rowLayout.addWidget(self.ffFrame, 1)

        self.ffFpsLabel = ThUiFieldLabel(
            width=0, tr_key='time_frame_convert.ui.time_frame_convert.fps')
        rowLayout.addWidget(self.ffFpsLabel)
        self.ffFps = ThUiDoubleSpinBox(
            tfc.DEFAULT_FPS, FPS_UI_MIN, FPS_UI_MAX, FPS_UI_DECIMALS)
        self.ffFps.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.ffFps.setMinimumWidth(ThUiConfig.pxF(SPIN_WIDTH))
        self.ffFps.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        setKeyText(self.ffFps,
                   'time_frame_convert.ui.time_frame_convert.fps_tip',
                   'toolTip')
        rowLayout.addWidget(self.ffFps, 1)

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
        """「時間 → 影格」區塊：表單（時間四欄一列）＋分隔線＋按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout,
            title_key='time_frame_convert.ui.time_frame_convert.time_to_frame')
        self.timeToFrameSection = grpBox

        form = ThUiFormLayout(spacing=2, margins=0)
        layout1.addLayout(form)
        self.timeToFrameForm = form

        self.timePartsLabel = thTrLabelF(
            'time_frame_convert.ui.time_frame_convert.time_parts')
        setKeyText(self.timePartsLabel,
                   'time_frame_convert.ui.time_frame_convert.time_parts_tip',
                   'toolTip')
        form.setWidget(
            0, QtWidgets.QFormLayout.LabelRole, self.timePartsLabel)

        timeRow = QtWidgets.QWidget()
        timeRowLayout = thUiRowF(timeRow)
        self.tfHour = ThUiSpinBox(value_=0)
        self.tfMinute = ThUiSpinBox(value_=0)
        self.tfSecond = ThUiSpinBox(value_=0)
        self.tfFrame = ThUiSpinBox(value_=0)
        for spin in (self.tfHour, self.tfMinute, self.tfSecond, self.tfFrame):
            spin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
            spin.setMinimumWidth(ThUiConfig.pxF(TIME_SPIN_WIDTH))
            spin.setSizePolicy(
                QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
            setKeyText(spin,
                       'time_frame_convert.ui.time_frame_convert.time_parts_tip',
                       'toolTip')
            timeRowLayout.addWidget(spin, 1)
        form.setWidget(0, QtWidgets.QFormLayout.FieldRole, timeRow)

        form.setWidget(
            1, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.fps'))
        self.tfFps = ThUiDoubleSpinBox(
            tfc.DEFAULT_FPS, FPS_UI_MIN, FPS_UI_MAX, FPS_UI_DECIMALS)
        self.tfFps.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.tfFps.setMinimumWidth(ThUiConfig.pxF(SPIN_WIDTH))
        self.tfFps.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        setKeyText(self.tfFps,
                   'time_frame_convert.ui.time_frame_convert.fps_tip',
                   'toolTip')
        form.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.tfFps)

        form.setWidget(
            2, QtWidgets.QFormLayout.LabelRole,
            thTrLabelF('time_frame_convert.ui.time_frame_convert.add_frame'))
        self.addFrame = ThUiSpinBox(value_=0)
        self.addFrame.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.addFrame.setMinimumWidth(ThUiConfig.pxF(SPIN_WIDTH))
        self.addFrame.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        setKeyText(self.addFrame,
                   'time_frame_convert.ui.time_frame_convert.add_frame_tip',
                   'toolTip')
        form.setWidget(2, QtWidgets.QFormLayout.FieldRole, self.addFrame)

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

    def _onLanguageChangedF(self):
        self.helpLabel.fitHeightF()

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        # QSS 字型要第一次 show polish 才定案；說明換行高度在這裡重算。
        self.helpLabel.fitHeightF()

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self.helpLabel.fitHeightF()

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

    # ifSpacerItem=True：與主工具「+」一致，內容包在 ThUiScrollAreaWithAnimation（垂直滾動條 AlwaysOn）。
    window = ThUiOther(
        ThUiToolBoxTimeFrameConvert, True, 380, None, parent=parent)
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
        window.toolBox.helpLabel.fitHeightF()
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
    thDevRunUiF = _thDevDirectRun
    thDevRunUiF('thTimeFrameConvert', 'thShowTimeFrameConvertWindowF')
