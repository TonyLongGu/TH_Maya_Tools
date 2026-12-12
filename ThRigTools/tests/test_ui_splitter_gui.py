# -*- coding:utf-8 -*-
"""啟動版面回歸：工具面板要佔大部分、log 在下方約 10%。

`_initF()` 以前寫死 `setSizes([0, h*.9, h*.1])`，那是給舊的三格（面板①＋
面板②＋log，面板①被設成 0 收起）。重複面板修掉後只剩工具面板＋log 兩格，
第一格拿到 0、log 拿到 0.9h，啟動時 log 佔滿版面。現在比例依
`self.splitter.count()` 算：最後一格（log）約 10%，其餘格平分剩下的 90%。
本測試在真的 GUI 建 `ThUiMain()`、跑 `_initF()`，讀 `splitter.sizes()`，
驗證工具面板至少是 log 的 3 倍（避免比例寫反），且 log 高度不為 0。

只在 Maya GUI 跑：mayapy／batch 沒有 QApplication（`cmds.about(batch=True)`
為 True），建 QWidget 會讓 stand-alone process 直接結束，所以 batch 下
skipTest（這條路徑測不到，不是通過）。GUI 內跑法（同 test_ui_snapshot_gui.py）：
  p = r"<repo>\\ThRigTools\\tests\\run_in_maya.py"
  exec(open(p, encoding="utf-8").read(), {"__file__": p,
       "THRIG_RUN_OPTIONS": {"pattern": "test_ui_splitter_gui.py"}})
"""

import os
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)


def _rigF():
    """匯入本 repo 的 rig：一律先清掉已載入的 thRigToolsFiles，避免測到舊程式碼。"""
    if TH_TOOLS_DIR not in sys.path:
        sys.path.insert(0, TH_TOOLS_DIR)
    for name in [n for n in sys.modules
                 if n == 'thRigToolsFiles' or n.startswith('thRigToolsFiles.')]:
        del sys.modules[name]
    import thRigToolsFiles.rig as rig
    return rig


class TestUiSplitterRatio(unittest.TestCase):
    """工具面板 vs log 的高度比例。"""

    @classmethod
    def setUpClass(cls):
        import maya.cmds as cmds
        cls.skipReason = None
        cls.main = None
        if cmds.about(batch=True):
            cls.skipReason = (
                'mayapy／batch 沒有 QApplication 事件迴圈，建 Qt widget 會讓 '
                'stand-alone process 直接結束；splitter 比例只能在 Maya GUI 量')
            return
        cls.rig = _rigF()
        cls.previousInstance = cls.rig.ThUiMain.instanceCls
        cls.main = cls.rig.ThUiMain()
        # 建構子只排了 singleShot(0, _initF)；直接跑，不依賴事件迴圈何時轉。
        cls.main._initF()
        cls.sizes = list(cls.main.splitter.sizes())

    @classmethod
    def tearDownClass(cls):
        if cls.main is None:
            return
        cls.rig.ThUiMain.instanceCls = cls.previousInstance
        cls.main.close()
        cls.main.deleteLater()

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)

    def test_tool_panel_is_at_least_3x_log(self):
        toolHeight = self.sizes[0] if self.sizes else 0
        logHeight = self.sizes[-1] if self.sizes else 0
        self.assertGreater(
            logHeight, 0,
            'log 高度不可為 0（被收起會看不到日誌）: sizes=%s' % (self.sizes,))
        self.assertGreaterEqual(
            toolHeight, 3 * logHeight,
            '工具面板高度至少要是 log 的 3 倍（比例寫反？）: sizes=%s'
            % (self.sizes,))


if __name__ == '__main__':
    unittest.main(verbosity=2)
