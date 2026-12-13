# -*- coding:utf-8 -*-
"""UI 縮放（`ThUiConfig.pxSize`）與 QSS 小瑕疵的契約測試。

2026-12-13 修正：`ThUiAppPushButton.__init__` 以前會把全域 `ThUiConfig.pxSize`
設回預設參數（import 時固定成 1），所以 `preferences.json` 的 `UI Size` 幾乎無效。
這裡釘住三件事：

1. `setPxSizeF(2)` 後建一顆 `ThUiAppPushButton`，全域倍率仍是 2。
2. `getQss()` 的 `font-size` 跟著 `pxSize` 走（2 → 24px、1 → 12px）。
3. `QHeaderView::section` 只剩一段，且全域字型不指定字重（交給 Qt 預設）。

mayapy／batch 只有 QGuiApplication、沒有 QApplication，真的建 QWidget 會讓
stand-alone process 直接結束（見 `test_ui_snapshot_gui.py` 的說明）。所以建按鈕時
把 `QPushButton` 的 Qt 進入點換成 no-op stub，只執行 `ThUiAppPushButton.__init__`
自己的邏輯，測完立刻還原；GUI 內跑也適用（不影響真的 widget）。
"""

import inspect
import unittest

import thRigToolsFiles.rig.ui.widgets as widgets
from thRigToolsFiles.rig.core import ThUiConfig
from thRigToolsFiles.rig.ui.widgets import ThUiAppPushButton


class _SignalStub(object):
    def connect(self, *_args, **_kwargs):
        pass


class TestUiPxSize(unittest.TestCase):

    def setUp(self):
        self._pxSize = ThUiConfig.pxSize
        self.addCleanup(ThUiConfig.setPxSizeF, self._pxSize)

    def _buildButtonF(self):
        """建一顆按鈕，但不碰真 Qt 物件（batch 沒有 QApplication）。"""
        pushButton = widgets.QtWidgets.QPushButton
        stubs = {
            '__init__': lambda self, *_a, **_k: None,
            'setObjectName': lambda *_a, **_k: None,
            'setSizePolicy': lambda *_a, **_k: None,
            'setStyleSheet': lambda *_a, **_k: None,
            'clicked': _SignalStub(),
        }
        for name, stub in stubs.items():
            self.addCleanup(setattr, pushButton, name,
                            getattr(pushButton, name))
            setattr(pushButton, name, stub)
        ThUiAppPushButton('probe')

    def test_button_keeps_global_px_size(self):
        """建按鈕不得把 `ThUiConfig.pxSize` 拉回預設值。"""
        ThUiConfig.setPxSizeF(2)
        self._buildButtonF()
        self.assertEqual(ThUiConfig.pxSize, 2)
        self.assertNotIn(
            'ThUiConfig.pxSize =',
            inspect.getsource(ThUiAppPushButton.__init__))

    def test_qss_font_size_follows_px_size(self):
        ThUiConfig.setPxSizeF(2)
        self.assertIn('font-size: 24px', ThUiConfig.getQss())
        ThUiConfig.setPxSizeF(1)
        self.assertIn('font-size: 12px', ThUiConfig.getQss())

    def test_header_rule_merged(self):
        ThUiConfig.setPxSizeF(1)
        qss = ThUiConfig.getQss()
        self.assertEqual(qss.count('QHeaderView::section'), 1)
        block = qss.split('QHeaderView::section', 1)[1].split('}', 1)[0]
        for line in ('background-color: rgb(70,70,70)',
                     'color: rgb(230,190,140)',
                     'border: 1px solid rgb(50,50,50)',
                     'font-weight: normal',
                     'padding: 2px',
                     'height: 20px'):
            self.assertIn(line, block)

    def test_font_weight_left_to_qt_default(self):
        """不指定字重，交給 Qt 預設（Light 無效、數字字重會讓 Qt5／Qt6 不一致）。"""
        ThUiConfig.setPxSizeF(1)
        qss = ThUiConfig.getQss()
        self.assertNotIn('Light', qss)
        self.assertNotIn('font-weight: 300', qss)
        fontBlock = qss.split('ALL font', 1)[1].split('}', 1)[0]
        self.assertNotIn('font-weight', fontBlock)


class TestUiSizeScaling(unittest.TestCase):
    """`ThUiConfig.pxF` 與清單高度滑桿：1 倍不變、2 倍正好兩倍。"""

    def setUp(self):
        self._pxSize = ThUiConfig.pxSize
        self.addCleanup(ThUiConfig.setPxSizeF, self._pxSize)

    def _buildListWidgetF(self):
        """建 ThUiListWidget，但不碰真 Qt 物件（batch 沒有 QApplication）。"""
        listWidget = widgets.QtWidgets.QListWidget
        self.heights = []
        stubs = {
            '__init__': lambda self, *_a, **_k: None,
            'setSizePolicy': lambda *_a, **_k: None,
            'setFixedHeight': lambda self, value: self._testHeights.append(('fixed', value)),
            'setMinimumHeight': lambda self, value: self._testHeights.append(('min', value)),
        }
        for name, stub in stubs.items():
            self.addCleanup(setattr, listWidget, name,
                            getattr(listWidget, name))
            setattr(listWidget, name, stub)
        widget = widgets.ThUiListWidget()
        widget._testHeights = self.heights
        return widget

    def test_px_helper_is_identity_at_scale_one(self):
        ThUiConfig.setPxSizeF(1)
        self.assertEqual(ThUiConfig.pxF(60), 60)
        self.assertEqual(ThUiConfig.pxF(150), 150)
        ThUiConfig.setPxSizeF(2)
        self.assertEqual(ThUiConfig.pxF(60), 120)
        self.assertEqual(ThUiConfig.pxF(150), 300)

    def test_list_height_slider_doubles_at_scale_two(self):
        """滑桿值 150：pxSize=1 設 150px，pxSize=2 設 300px（不是固定 150）。"""
        ThUiConfig.setPxSizeF(1)
        widgetOne = self._buildListWidgetF()
        widgetOne.setHeightFromSliderF(150)
        widgetOne.setMinimumHeightFromSliderF(60)
        heightsOne = list(self.heights)

        ThUiConfig.setPxSizeF(2)
        widgetTwo = self._buildListWidgetF()
        widgetTwo.setHeightFromSliderF(150)
        widgetTwo.setMinimumHeightFromSliderF(60)
        heightsTwo = list(self.heights)

        self.assertEqual(heightsOne, [('fixed', 150), ('min', 60)])
        self.assertEqual(heightsTwo, [('fixed', 300), ('min', 120)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
