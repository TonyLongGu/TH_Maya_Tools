# -*- coding:utf-8 -*-
"""ThUiMain 面板快照：逐面板比對 widget 類別數量與按鈕文字。

基準檔 tests/fixtures/ui_snapshot.json 是 2026-12-12 用 main 在 Maya 2027 GUI
建 ThUiMain() 後存下來的：每個面板類別名對應 counts（各 widget 類別數量）與
texts（所有按鈕／勾選框文字，排序）。重構 UI 後只要任何一個面板的 counts 或
texts 不同，就代表有一個 widget 不見、多出來，或 UI 文字被改掉。

只在 Maya GUI 跑：mayapy／batch 沒有 QApplication，建 QWidget 會讓
stand-alone process 直接結束，所以 batch 下 skipTest（不是通過，是這條路徑
測不到）。GUI 內跑法：
  p = r"<repo>\\ThRigTools\\tests\\run_in_maya.py"
  exec(open(p, encoding="utf-8").read(), {"__file__": p,
       "THRIG_RUN_OPTIONS": {"pattern": "test_ui_snapshot_gui.py"}})
"""

import json
import os
import sys
import unittest
from collections import Counter

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
SNAPSHOT_PATH = os.path.join(TESTS_DIR, 'fixtures', 'ui_snapshot.json')


def _loadSnapshotF():
    with open(SNAPSHOT_PATH, 'rb') as f:
        return json.loads(f.read().decode('utf-8'))


def _rigF():
    """匯入本 repo 的 rig：一律先清掉已載入的 thRigToolsFiles，避免測到舊程式碼。"""
    if TH_TOOLS_DIR not in sys.path:
        sys.path.insert(0, TH_TOOLS_DIR)
    for name in [n for n in sys.modules
                 if n == 'thRigToolsFiles' or n.startswith('thRigToolsFiles.')]:
        del sys.modules[name]
    import thRigToolsFiles.rig as rig
    return rig


def _panelSnapshotF(panel, QtWidgets):
    children = panel.findChildren(QtWidgets.QWidget)
    counts = Counter(type(n).__name__ for n in children)
    texts = sorted(n.text() for n in panel.findChildren(QtWidgets.QAbstractButton)
                   if n.text())
    return {'counts': dict(counts), 'texts': texts}


def _diffF(expected, actual):
    """回傳人類可讀的差異清單（面板／widget 類別／差多少）。"""
    lines = []
    counts1, counts2 = expected['counts'], actual['counts']
    for name in sorted(set(counts1) | set(counts2)):
        want, got = counts1.get(name, 0), counts2.get(name, 0)
        if want != got:
            lines.append('  %s: %d -> %d (%+d)' % (name, want, got, got - want))
    if expected['texts'] != actual['texts']:
        missing = sorted(set(expected['texts']) - set(actual['texts']))
        extra = sorted(set(actual['texts']) - set(expected['texts']))
        if missing:
            lines.append('  文字不見: %s' % missing)
        if extra:
            lines.append('  文字多出: %s' % extra)
    return lines


class TestUiSnapshot(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import maya.cmds as cmds
        cls.skipReason = None
        cls.main = None
        if cmds.about(batch=True):
            cls.skipReason = (
                'mayapy／batch 沒有 QApplication 事件迴圈，建 Qt widget 會讓 '
                'stand-alone process 直接結束；快照比對只能在 Maya GUI 跑')
            return
        cls.rig = _rigF()
        cls.QtWidgets = cls.rig.QtWidgets
        cls.snapshot = _loadSnapshotF()
        cls.previousInstance = cls.rig.ThUiMain.instanceCls
        cls.main = cls.rig.ThUiMain()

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

    def _panelsF(self):
        panels = {}
        for widget in self.main.findChildren(self.QtWidgets.QWidget):
            name = type(widget).__name__
            if name in self.snapshot and name not in panels:
                panels[name] = widget
        return panels

    def test_all_snapshot_panels_present(self):
        panels = self._panelsF()
        missing = sorted(set(self.snapshot) - set(panels))
        self.assertEqual(missing, [], '快照有、ThUiMain 卻沒建出的面板: %s' % missing)

    def test_panel_counts_and_texts_match_snapshot(self):
        panels = self._panelsF()
        for name in sorted(self.snapshot):
            if name not in panels:
                continue
            with self.subTest(panel=name):
                actual = _panelSnapshotF(panels[name], self.QtWidgets)
                lines = _diffF(self.snapshot[name], actual)
                if lines:
                    self.fail('面板 %s 與快照不同:\n%s' % (name, '\n'.join(lines)))


if __name__ == '__main__':
    unittest.main(verbosity=2)
