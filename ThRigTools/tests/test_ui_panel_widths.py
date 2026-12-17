# -*- coding:utf-8 -*-
r"""主工具內嵌面板寬度回歸測試（Spring／Wave／HairCard）。

主工具 ``ThUiMain`` 寬 300px，扣掉垂直捲軸與版面 margin 後可用內容寬約 281px。
三支外部工具面板嵌入後，``minimumSizeHint().width()`` 不得超過內容寬，否則
QScrollArea 會出現水平捲軸／右側按鈕被裁切。

2026-12-15 修正前（pxSize=1、offscreen）：
* 觸手跟隨 Spring Follow：310px（烘焙 group 306px，起始格＋結束格擠在同一列）
* 觸手波動 Tentacle Wave：223px
* 髮片轉曲線 Hair Card 2 Curve：283px（長標題本身 283px，超出 281px 兩像素）

這組測試要能建 Qt widget 才跑得起來：Maya GUI 直接跑，或 mayapy 用 offscreen Qt
（**QApplication 要在 maya.standalone.initialize 之前建立**）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_ui_panel_widths.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，建不了 widget，這組會 skip；
其餘測試照跑。
"""

import os
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

#: 主工具 300px 扣垂直捲軸（15px）與 margin 後的可用內容寬
MAIN_CONTENT_WIDTH = 281
#: Spring 面板修正後必須明顯低於內容寬（留給不同字型／語言的餘裕）
SPRING_MAX_WIDTH = 270


def _qtWidgetsF():
    """回傳 QtWidgets 模組；沒有 PySide 就回 None。"""
    try:
        from PySide6 import QtWidgets
    except ImportError:
        try:
            from PySide2 import QtWidgets
        except ImportError:
            return None
    return QtWidgets


def _widgetAppF():
    """回傳「可以建 QWidget」的 QApplication；沒有就回 None。"""
    QtWidgets = _qtWidgetsF()
    if QtWidgets is None:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return None
    return app


class UiPanelWidthTest(unittest.TestCase):
    """pxSize=1／2 下實際建構三支面板，量 minimumSizeHint 寬度。"""

    @classmethod
    def setUpClass(cls):
        cls.skipReason = None
        cls.app = _widgetAppF()
        cls._hosts = []
        if cls.app is None:
            cls.skipReason = (
                '這個環境沒有可建 QWidget 的 QApplication（mayapy 只有 '
                'QGuiApplication）；寬度回歸測試要 Maya GUI 或 offscreen Qt '
                '（QT_QPA_PLATFORM=offscreen 且 QApplication 先於 standalone 建立）')
            return
        cls.QtWidgets = _qtWidgetsF()
        from thRigToolsFiles.rig.ui.widgets import ThUiConfig
        from thRigToolsFiles.thTentacleSpringUI import ThUiToolBoxTentacleSpring
        from thRigToolsFiles.thTentacleWaveUI import ThUiToolBoxTentacleWave
        from thRigToolsFiles.thHairCard2CurveUI import ThUiToolBoxHairCard2Curve
        from thRigToolsFiles.thCurveCVSmoothUI import ThUiToolBoxCurveCVSmooth
        from thRigToolsFiles.thXGenGuideFixUI import ThUiToolBoxXGenGuideFix
        from thRigToolsFiles.thTimeFrameConvertUI import ThUiToolBoxTimeFrameConvert
        cls.ThUiConfig = ThUiConfig
        cls.panelClasses = (
            ('spring', ThUiToolBoxTentacleSpring),
            ('wave', ThUiToolBoxTentacleWave),
            ('haircard', ThUiToolBoxHairCard2Curve),
            ('cvsmooth', ThUiToolBoxCurveCVSmooth),
            ('xgenfix', ThUiToolBoxXGenGuideFix),
            ('timeframe', ThUiToolBoxTimeFrameConvert),
        )
        cls._originalPxSize = ThUiConfig.pxSize

    @classmethod
    def tearDownClass(cls):
        for host in getattr(cls, '_hosts', []):
            try:
                host.close()
                host.deleteLater()
            except RuntimeError:
                pass
        if getattr(cls, 'app', None) is not None:
            cls.app.processEvents()
        if cls.skipReason is None:
            cls.ThUiConfig.setPxSizeF(cls._originalPxSize)

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)

    def _measureF(self, panelClass, pxSize):
        """建構面板並回傳量測值；套用與主工具相同的 QSS／字型後才量。"""
        QtWidgets = self.QtWidgets
        self.ThUiConfig.setPxSizeF(pxSize)
        host = QtWidgets.QWidget()
        self.ThUiConfig.applyThemeF(host)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        host.setLayout(layout)
        box = panelClass(layout, True)
        self._hosts.append(host)
        host.show()
        for _ in range(3):
            self.app.processEvents()
        metrics = {
            'minimumWidth': box.minimumSizeHint().width(),
            'widgetMinimumWidth': box.widget.minimumSizeHint().width(),
            'topMinimumWidth': box.topBotton.minimumSizeHint().width(),
            'box': box,
        }
        return metrics

    # ------------------------------------------------------------ 寬度上限

    def test_spring_panel_fits_270_at_px1(self):
        spring = dict(self.panelClasses)['spring']
        metrics = self._measureF(spring, 1)
        self.assertLessEqual(
            metrics['minimumWidth'], SPRING_MAX_WIDTH,
            'Spring 面板最小寬 %dpx > %dpx（烘焙範圍列又擠回同一列？）'
            % (metrics['minimumWidth'], SPRING_MAX_WIDTH))
        self.assertLessEqual(
            metrics['widgetMinimumWidth'], SPRING_MAX_WIDTH,
            'Spring 內容 widget 最小寬 %dpx > %dpx'
            % (metrics['widgetMinimumWidth'], SPRING_MAX_WIDTH))

    def test_all_panels_fit_main_content_width_at_px1(self):
        for key, panelClass in self.panelClasses:
            metrics = self._measureF(panelClass, 1)
            limit = SPRING_MAX_WIDTH if key == 'spring' else MAIN_CONTENT_WIDTH
            self.assertLessEqual(
                metrics['minimumWidth'], limit,
                '%s 面板最小寬 %dpx > %dpx，嵌入 300px 主工具會横向溢出'
                % (key, metrics['minimumWidth'], limit))
            self.assertLessEqual(
                metrics['widgetMinimumWidth'], limit,
                '%s 內容 widget 最小寬 %dpx > %dpx'
                % (key, metrics['widgetMinimumWidth'], limit))

    def test_wave_haircard_and_cvsmooth_leave_margin_at_px1(self):
        for key in ('wave', 'haircard', 'cvsmooth', 'xgenfix', 'timeframe'):
            panelClass = dict(self.panelClasses)[key]
            metrics = self._measureF(panelClass, 1)
            self.assertLess(
                metrics['minimumWidth'], MAIN_CONTENT_WIDTH,
                '%s 面板最小寬 %dpx 沒有小於內容寬 %dpx'
                % (key, metrics['minimumWidth'], MAIN_CONTENT_WIDTH))

    # ------------------------------------------------------------ 保留契約

    def test_spring_bake_rows_keep_fixed_spin_width_and_label_column(self):
        spring = dict(self.panelClasses)['spring']
        metrics = self._measureF(spring, 1)
        box = metrics['box']
        expectedSpin = self.ThUiConfig.pxF(58)
        for spin in (box.startSpin, box.endSpin):
            self.assertEqual(spin.minimumWidth(), expectedSpin)
            self.assertEqual(spin.maximumWidth(), expectedSpin)
        labels = [label for label in box.findChildren(self.QtWidgets.QLabel)
                  if label.objectName() == 'fieldLabel']
        labelWidths = {label.width() for label in labels}
        self.assertEqual(len(labelWidths), 1,
                         '標籤欄寬不一致：%s' % sorted(labelWidths))
        startLabel = [label for label in labels
                      if label.text() == '起始格:'][0]
        endLabel = [label for label in labels
                    if label.text() == '結束格:'][0]
        # 起始格與結束格分屬不同列（不同 parent row），各自與數值框同列
        self.assertIsNot(startLabel.parentWidget(), endLabel.parentWidget())
        self.assertIs(startLabel.parentWidget(), box.startSpin.parentWidget())
        self.assertIs(endLabel.parentWidget(), box.endSpin.parentWidget())

    def test_spring_action_buttons_sit_inside_param_group_without_overflow(self):
        spring = dict(self.panelClasses)['spring']
        metrics = self._measureF(spring, 1)
        box = metrics['box']
        group = box._paramGroup
        self.assertEqual(group.title(), '參數（存在根控制器上）')
        margin = 4 * self.ThUiConfig.pxSize
        self.assertTrue(group.isAncestorOf(box.optionsSeparator))
        for button in (box.installButton, box.removeButton, box.resetButton):
            self.assertTrue(group.isAncestorOf(button))
            topLeft = button.mapTo(group, button.rect().topLeft())
            bottomRight = button.mapTo(group, button.rect().bottomRight())
            self.assertGreaterEqual(topLeft.x(), margin)
            self.assertLessEqual(bottomRight.x(), group.width() - margin,
                                 '%s 超出參數框右緣' % button.text())
            self.assertGreaterEqual(topLeft.y(), margin)
            self.assertLessEqual(bottomRight.y(), group.height() - margin,
                                 '%s 超出參數框下緣' % button.text())
        separator = box.optionsSeparator
        sepTopLeft = separator.mapTo(group, separator.rect().topLeft())
        sepBottomRight = separator.mapTo(group, separator.rect().bottomRight())
        self.assertGreaterEqual(sepTopLeft.x(), margin)
        self.assertLessEqual(sepBottomRight.x(), group.width() - margin)
        self.assertGreaterEqual(sepTopLeft.y(), margin)
        self.assertLessEqual(sepBottomRight.y(), group.height() - margin)
        self.assertLess(
            sepTopLeft.y(),
            box.installButton.mapTo(group, box.installButton.rect().topLeft()).y(),
            '分隔線應在按鈕列上方')

    def test_spring_bake_rows_disable_together(self):
        spring = dict(self.panelClasses)['spring']
        box = self._measureF(spring, 1)['box']
        box._setEnabledStateF(False)
        labels = [label for label in box.findChildren(self.QtWidgets.QLabel)
                  if label.text() in ('起始格:', '結束格:')]
        self.assertEqual(len(labels), 2)
        for label in labels:
            self.assertFalse(label.isEnabled(),
                             '停用時烘焙範圍標籤 %r 仍是啟用色' % label.text())
        self.assertFalse(box.startSpin.isEnabled())
        self.assertFalse(box.endSpin.isEnabled())

    def test_px_size_two_scales_panel_widths(self):
        for key, panelClass in self.panelClasses:
            at1 = self._measureF(panelClass, 1)
            at2 = self._measureF(panelClass, 2)
            self.assertGreaterEqual(
                at2['minimumWidth'], int(at1['minimumWidth'] * 1.8),
                '%s 在 pxSize=2 沒有跟著放大（px1=%d, px2=%d）'
                % (key, at1['minimumWidth'], at2['minimumWidth']))
        spring = dict(self.panelClasses)['spring']
        spring2 = self._measureF(spring, 2)['box']
        self.assertEqual(spring2.startSpin.minimumWidth(),
                         self.ThUiConfig.pxF(58))
        self.assertEqual(spring2.startSpin.minimumWidth(), 116)


if __name__ == '__main__':
    # QApplication 要在 maya.standalone 之前建立，否則 mayapy 只剩
    # QGuiApplication，寬度測試會 skip。預設用 offscreen，不閃視窗。
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        _QtWidgets = _qtWidgetsF()
        if _QtWidgets is not None and _QtWidgets.QApplication.instance() is None:
            _app = _QtWidgets.QApplication([])
    except Exception:  # pragma: no cover - 沒有 GUI 的平台就讓測試自己 skip
        pass
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
