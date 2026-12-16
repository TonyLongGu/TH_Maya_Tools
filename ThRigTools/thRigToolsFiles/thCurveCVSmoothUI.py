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

import maya.cmds as cmds

try:  # 以套件成員載入（建議）
    from . import thCurveCVSmooth as cvs
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    import thCurveCVSmooth as cvs

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThLanguage,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiSeparationLine,
        ThUiSlider,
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
        super().__init__(label=ThLanguage.tr('CV 點平滑'), check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        self._syncing = False
        self._buildUiF()

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()
        self._helpSectionF()

    def _optionsSectionF(self):
        """「平滑選項」區塊：ThUiFormLayout 參數表＋下方動作按鈕列。

        按鈕與參數在同一個 thUiSectionF 框內，之後若要加同級的
        「平滑進階選項」直接再呼叫一次 thUiSectionF 即可，不必外層小標題。
        """
        grpBox, layout1 = thUiSectionF(self.layout, ThLanguage.tr('平滑選項'))
        self.smoothOptionsSection = grpBox

        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        self.formLayout = layout2

        # 1) 強度 λ：滑桿＋數值框（同一個欄位格；數值框固定寬）
        layout2.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('強度 λ:')))
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(0, QtWidgets.QFormLayout.FieldRole, layout3)

        self.lambdaSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.lambdaSlider.setRange(0, 1000)
        self.lambdaSlider.setToolTip(ThLanguage.tr(
            '每次平滑的強度 λ（建議 0.05–0.8）；越大一次移動越多'))
        layout3.addWidget(self.lambdaSlider, 1)

        self.lambdaSpin = ThUiDoubleSpinBox(
            cvs.DEFAULT_LAMBDA, min_=cvs.LAMBDA_HARD_MIN,
            max_=cvs.LAMBDA_HARD_MAX, ecimals=2)
        self.lambdaSpin.setSingleStep(0.05)
        self.lambdaSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.lambdaSpin.setFixedWidth(ThUiConfig.pxF(58))
        self.lambdaSpin.setToolTip(ThLanguage.tr(
            '目前強度 λ；預設 0.5，可直接輸入 0.01–1.00'))
        layout3.addWidget(self.lambdaSpin, 0)

        # 2) 端點保護
        layout2.setWidget(1, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('端點保護:')))
        self.protectCheck = QtWidgets.QCheckBox(
            ThLanguage.tr('固定根端與尾端 CV'))
        self.protectCheck.setChecked(cvs.DEFAULT_PROTECT_ENDPOINTS)
        self.protectCheck.setToolTip(ThLanguage.tr(
            '開啟時，曲線第一個（根端）與最後一個 CV 即使被選到也不移動，'
            '避免 XGen guide 根端移位'))
        layout2.setWidget(1, QtWidgets.QFormLayout.FieldRole,
                          self.protectCheck)

        self._syncSliderFromSpinF()
        self.lambdaSlider.valueChanged.connect(self._fromSliderF)
        self.lambdaSpin.valueChanged.connect(self._fromSpinF)

        # 表單與動作按鈕列之間的水平分隔線（沿用鏡像工具的框架控件與共用 QSS）
        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        # 動作按鈕列放在同一個「平滑選項」區塊的表單下方
        _, buttons = thUiButtonRowF(layout1, [
            (ThLanguage.tr('平滑選取'), self._runF, 1),
            (ThLanguage.tr('重置'), self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        self.runButton.setToolTip(ThLanguage.tr(
            '對目前選取的 NURBS 曲線 CV 套用一次 Laplacian 平滑；'
            '可重複點擊累積，一次 undo 還原一次'))
        self.resetButton.setToolTip(ThLanguage.tr(
            '選項回到預設值（λ=0.5、端點保護開啟）；只重置這個面板，場景不會被改'))

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(ThLanguage.tr(
            '每次按一下套用一次平滑，可重複點擊累積；一次 undo 還原一次。'
            '只移動選取的 CV，不改 degree／knots／CV 數／連線。'))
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

    def _fitWrappedLabelF(self, label):
        width = label.width()
        if width <= 0:
            return
        need = label.heightForWidth(width)
        if need > 0 and label.minimumHeight() != need:
            label.setMinimumHeight(need)

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        self._fitWrappedLabelF(self.helpLabel)

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self._fitWrappedLabelF(self.helpLabel)

    # ---------------------------------------------------------- 操作

    def _resetF(self):
        self._syncing = True
        self.lambdaSpin.setValue(cvs.DEFAULT_LAMBDA)
        self.protectCheck.setChecked(cvs.DEFAULT_PROTECT_ENDPOINTS)
        self._syncing = False
        self._syncSliderFromSpinF()
        self._printF(ThLanguage.tr('已重置選項（場景內容沒有動）'))

    def _runF(self):
        lam = float(self.lambdaSpin.value())
        protect = bool(self.protectCheck.isChecked())
        try:
            stats = cvs.thSmoothSelectedCurveCVsF(
                lam=lam, protect_endpoints=protect, verbose=False)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(ThLanguage.tr('平滑失敗：%s') % exc)
            return
        status = stats.get('status')
        if status == 'no_selection':
            self._printF(ThLanguage.tr(
                '沒有選取。請先選 NURBS 曲線的 CV（可多選）。'))
            return
        if status == 'no_curve_cv':
            self._printF(ThLanguage.tr(
                '選取裡沒有 NURBS 曲線的 CV。請選取曲線的 CV 元件。'))
            return
        if status == 'no_movable':
            self._printF(ThLanguage.tr(
                '沒有可移動的 CV（可能只選到受保護的端點，或曲線 CV 太少）。'))
            return
        if status == 'no_change':
            self._printF(ThLanguage.tr('沒有 CV 需要移動（可能已經平滑）。'))
            return
        protectText = (ThLanguage.tr('開') if protect
                       else ThLanguage.tr('關'))
        self._printF(ThLanguage.tr(
            '平滑完成：影響 %d 條曲線、移動 %d 個 CV、最大位移 %.4f、'
            'λ=%.2f、端點保護 %s')
            % (stats.get('curves', 0), stats.get('moved_cvs', 0),
               stats.get('max_displacement', 0.0), lam, protectText))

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

    # ifSpacerItem=False：短表單不需要捲軸，內容高度由各區段 sizeHint 決定。
    window = ThUiOther(ThUiToolBoxCurveCVSmooth, False, 380, None,
                       parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, cvs.__version__))
    window.setProperty('cvSmoothVersion', cvs.__version__)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 視窗標題已經寫著工具名：獨立視窗不再重複一條同名的標題列
    top.hide()
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    if app is not None:
        app.processEvents()
    try:
        box = window.toolBox
        window.setSizeF()
        window.resize(window.width(),
                      window.height() + ThUiConfig.pxF(10))
        box._fitWrappedLabelF(box.helpLabel)
    except RuntimeError:
        pass
    _WINDOW = window
    return window


def thCloseCurveCVSmoothWindowF():
    """關掉所有 CV 點平滑視窗（沒開就什麼都不做）。"""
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
                # 只收獨立視窗（ThUiOther）；主工具內嵌的實例不是頂層視窗，不會被關掉
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                continue
    _WINDOW = None
