# -*- coding:utf-8 -*-
r"""CV 點平滑 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

這個檔案只負責「介面與參數收集」，Laplacian 計算與場景操作全部在
``thCurveCVSmooth.py``，不重複實作。

兩種用法
--------
A) 獨立浮動視窗::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thCurveCVSmoothUI as ui
    ui.thShowCurveCVSmoothWindowF()

    # shelf 按鈕由主工具 install.py 安裝（主工具「通用」分頁內建本工具）。

B) 併進主工具列（模組化）::

    在 ``rig/ui/main.py`` 的 ``commonModeF`` 加一行::

        from thRigToolsFiles.thCurveCVSmoothUI import ThUiToolBoxCurveCVSmooth
        widgetList.append(ThUiToolBoxCurveCVSmooth(layout, False))

版面走 ``rig/ui/`` 的既有框架
---------------------------
* 區段：``thUiSectionF``（``ThUiFrameGrp``／``QGroupBox``），不覆寫共用樣式。
  「平滑選項」是同一個框：上方參數表、中間 ``ThUiSeparationLine('H')``
  水平分隔線、下方動作按鈕列；之後同級功能（例如「平滑進階選項」）再新增
  一個同層區段即可。
* 參數表：``ThUiFormLayout`` 兩欄表單；強度列是滑桿＋數值框（數值框固定寬，
  隨時看得到目前 λ），端點保護列是勾選框。
* 按鈕：``thUiButtonRowF``，放在「平滑選項」區塊內表單下方。
* 操作反饋：面板不設狀態列或結果框，訊息一律用 ``print`` 輸出到 Maya
  Script Editor（stdout），加 ``[thCurveCVSmooth]`` 前綴。
* 間距與尺寸：一律走 ``ThUiConfig.pxSize``／``ThUiConfig.pxF()``。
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
        if not isinstance(path, str) or os.path.basename(path) != 'thCurveCVSmoothUI.py':
            continue
        folder = os.path.dirname(os.path.realpath(path))
        if os.path.basename(folder) != 'thRigToolsFiles':
            continue
        helper = os.path.join(os.path.dirname(folder), 'dev', 'thDevInstall.py')
        if os.path.isfile(path) and os.path.isfile(helper):
            return runpy.run_path(helper)['_bootstrapDirectRunUiF']('thCurveCVSmooth', current, focused, tabs, file_hint)
    raise ImportError('Cannot locate the tool source. Use File > Open Script to run its Python tab, '
                      'or run thDevRunUiFileF with the absolute UI path in a fresh Maya session.')


_thDevDirectRun = _thDevPrepareDirectRunF()

if not _thDevDirectRun:
    from . import thCurveCVSmooth as cvs
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thCurveCVSmooth as cvs
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thCurveCVSmooth。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thCurveCVSmooth", "thShowCurveCVSmoothWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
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
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiSeparationLine,
        ThUiSlider,
        ThUiToolBox,
        thUiButtonRowF,
        thUiRowF,
        thUiSectionF,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認 ThRigTools 資料夾在 sys.path 裡，且 thRigToolsFiles\\rig\\ui\\ '
        '完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxCurveCVSmooth',
    'thShowCurveCVSmoothWindowF',
    'thCloseCurveCVSmoothWindowF',
]

#: 操作反饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thCurveCVSmooth]'

WINDOW_TITLE = 'Curve CV Smooth'


class ThUiToolBoxCurveCVSmooth(ThUiToolBox):
    """CV 點平滑工具箱：可獨立成一扇窗，也可直接放進 ThUiMain 的分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(label_key='cvs.ui.curve_cv_smooth.curve_cv_smooth', check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        self._syncing = False
        self._buildUiF()
        # 即時切換語系時重新量說明文字換行高度
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()
        self._helpSectionF()

    def _optionsSectionF(self):
        """「平滑選項」區塊：ThUiFormLayout 參數表＋下方動作按鈕列。

        按鈕與參數在同一個 thUiSectionF 框內，之後若要加同級的
        「平滑進階選項」直接再呼叫一次 thUiSectionF 即可，不必外層小標題。
        """
        grpBox, layout1 = thUiSectionF(self.layout, title_key='cvs.ui.curve_cv_smooth.smoothing_options')
        self.smoothOptionsSection = grpBox

        layout2 = ThUiFormLayout(spacing=2, margins=0)
        layout1.addLayout(layout2)
        self.formLayout = layout2

        # 1) 強度 λ：滑桿＋數值框（同一個欄位格；數值框固定寬）
        layout3 = thUiRowF()
        layout2.setFieldF(0, thTrLabelF('cvs.ui.curve_cv_smooth.strength'), layout3)

        self.lambdaSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.lambdaSlider.setRange(0, 1000)
        setKeyText(self.lambdaSlider, 'cvs.ui.curve_cv_smooth.smoothing_strength_per_click_suggested_0_05_0_8', 'toolTip')
        layout3.addWidget(self.lambdaSlider, 1)

        self.lambdaSpin = ThUiDoubleSpinBox(
            cvs.DEFAULT_LAMBDA, min_=cvs.LAMBDA_HARD_MIN,
            max_=cvs.LAMBDA_HARD_MAX, ecimals=2)
        self.lambdaSpin.setSingleStep(0.05)
        self.lambdaSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.lambdaSpin.setFixedWidth(ThUiConfig.pxF(58))
        setKeyText(self.lambdaSpin, 'cvs.ui.curve_cv_smooth.current_strength_default_0_5_type_0_01_1_00_dire', 'toolTip')
        layout3.addWidget(self.lambdaSpin, 0)

        # 2) 端點保護
        self.protectCheck = thTrCheckBoxF('cvs.ui.curve_cv_smooth.hold_root_and_tail_cvs')
        self.protectCheck.setChecked(cvs.DEFAULT_PROTECT_ENDPOINTS)
        setKeyText(self.protectCheck, 'cvs.ui.curve_cv_smooth.when_on_the_first_root_and_last_cv_of_each_curve', 'toolTip')
        layout2.setFieldF(1, thTrLabelF('cvs.ui.curve_cv_smooth.protect_endpoints'), self.protectCheck)

        self._syncSliderFromSpinF()
        self.lambdaSlider.valueChanged.connect(self._fromSliderF)
        self.lambdaSpin.valueChanged.connect(self._fromSpinF)

        # 表單與動作按鈕列之間的水平分隔線（沿用鏡像工具的框架控件與共用 QSS）
        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        # 動作按鈕列放在同一個「平滑選項」區塊的表單下方
        _, buttons = thUiButtonRowF(layout1, [
            ('cvs.ui.curve_cv_smooth.smooth_selection', self._runF, 1),
            ('cvs.ui.curve_cv_smooth.reset', self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(self.runButton, 'cvs.ui.curve_cv_smooth.apply_one_laplacian_smoothing_step_to_the_select', 'toolTip')
        setKeyText(self.resetButton, 'cvs.ui.curve_cv_smooth.restore_default_options_0_5_endpoint_protection', 'toolTip')

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(tr_key='cvs.ui.curve_cv_smooth.each_click_applies_one_smoothing_step_and_can_be')
        self.helpLabel.setMinimumWidth(0)
        self.helpLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.helpLabel, 0)

    # ---------------------------------------------------------- 數值同步

    def _fromSliderF(self, _value):
        if self._syncing:
            return
        ratio = self.lambdaSlider.value() / 1000.0
        value = cvs.LAMBDA_MIN + (cvs.LAMBDA_MAX - cvs.LAMBDA_MIN) * ratio
        self._syncing = True
        self.lambdaSpin.setValue(round(value, 2))
        self._syncing = False

    def _fromSpinF(self, value):
        if self._syncing:
            return
        self._syncSliderFromSpinF(value)

    def _syncSliderFromSpinF(self, value=None):
        if value is None:
            value = self.lambdaSpin.value()
        span = cvs.LAMBDA_MAX - cvs.LAMBDA_MIN
        if span <= 0:
            return
        ratio = (float(value) - cvs.LAMBDA_MIN) / span
        ratio = max(0.0, min(1.0, ratio))
        self._syncing = True
        self.lambdaSlider.setValue(int(round(ratio * 1000)))
        self._syncing = False

    def _onLanguageChangedF(self):
        self.helpLabel.fitHeightF()

    def refreshTextGeometryF(self):
        self.lambdaSpin.setFixedWidth(ThUiConfig.textWidthF(self.lambdaSpin, 58))

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        self.helpLabel.fitHeightF()

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self.helpLabel.fitHeightF()

    # ---------------------------------------------------------- 操作

    def _resetF(self):
        self._syncing = True
        self.lambdaSpin.setValue(cvs.DEFAULT_LAMBDA)
        self.protectCheck.setChecked(cvs.DEFAULT_PROTECT_ENDPOINTS)
        self._syncing = False
        self._syncSliderFromSpinF()
        self._printF(tr('cvs.ui.curve_cv_smooth.options_reset_scene_unchanged'))

    def _runF(self):
        lam = float(self.lambdaSpin.value())
        protect = bool(self.protectCheck.isChecked())
        try:
            stats = cvs.thSmoothSelectedCurveCVsF(
                lam=lam, protect_endpoints=protect, verbose=False)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('cvs.ui.curve_cv_smooth.smoothing_failed_s_fmt', p0=exc))
            return
        status = stats.get('status')
        if status == 'no_selection':
            self._printF(tr('cvs.ui.curve_cv_smooth.nothing_selected_select_the_cvs_of_one_or_more_n'))
            return
        if status == 'no_curve_cv':
            self._printF(tr('cvs.ui.curve_cv_smooth.no_nurbs_curve_cvs_in_selection_select_curve_cv'))
            return
        if status == 'no_movable':
            self._printF(tr('cvs.ui.curve_cv_smooth.no_movable_cvs_only_protected_endpoints_were_sel'))
            return
        if status == 'no_change':
            self._printF(tr('cvs.ui.curve_cv_smooth.no_cvs_need_to_move_already_smooth'))
            return
        protectText = (tr('cvs.ui.curve_cv_smooth.on') if protect
                       else tr('cvs.ui.curve_cv_smooth.off'))
        self._printF(tr('cvs.ui.curve_cv_smooth.smoothing_done_d_curve_s_affected_d_cv_s_moved_m_fmt', p0=stats.get('curves', 0), p1=stats.get('moved_cvs', 0), p2=stats.get('max_displacement', 0.0), p3=lam, p4=protectText))

    def _printF(self, text):
        """操作反饋一律 print 到 Maya Script Editor（stdout），加工具前綴。"""
        lines = str(text or '').splitlines() or ['']
        for line in lines:
            if line:
                print('%s %s' % (TOOL_LOG_PREFIX, line))
            else:
                print(TOOL_LOG_PREFIX)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowCurveCVSmoothWindowF(parent=None):
    """開一扇獨立的 CV 點平滑視窗；已經開著就提到前面。"""
    global _WINDOW
    try:
        if _WINDOW is not None:
            if (_WINDOW.isVisible()
                    and _WINDOW.property('cvSmoothVersion') == cvs.__version__):
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                return _WINDOW
            _WINDOW.close()
            _WINDOW.deleteLater()
            _WINDOW = None
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if not (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    continue
                if (widget.isVisible()
                        and widget.property('cvSmoothVersion') == cvs.__version__):
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    return widget
                widget.close()
                widget.deleteLater()
            except RuntimeError:
                continue

    # ifSpacerItem=True：與主工具「+」一致，內容包在 ThUiScrollAreaWithAnimation（垂直滾動條 AlwaysOn）。
    window = ThUiOther(ThUiToolBoxCurveCVSmooth, True, 380, None,
                       parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, cvs.__version__))
    window.setProperty('cvSmoothVersion', cvs.__version__)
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
        box = window.toolBox
        window.setSizeF()
        window.resize(window.width(),
                      window.height() + ThUiConfig.pxF(10))
        box.helpLabel.fitHeightF()
    except RuntimeError:
        pass
    return window


def thCloseCurveCVSmoothWindowF():
    """關掉所有 CV 點平滑視窗（沒開就什麼都不做）。"""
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
    thDevRunUiF('thCurveCVSmooth', 'thShowCurveCVSmoothWindowF')
