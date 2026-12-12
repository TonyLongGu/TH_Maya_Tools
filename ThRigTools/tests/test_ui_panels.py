# -*- coding:utf-8 -*-
"""主視窗面板「只建一次」的契約測試（掃原始碼，不建 Qt widget）。

2026-12-12 實測：`ThUiMain()` 內有 148 個 `ThUiToolBox`，但面板清單只有 74 個，
原因是 `__init__` 把 `toolBoxListF()` 呼叫了兩次，整組面板（含頁籤列）被建兩份。

mayapy 的 standalone 沒有 GUI 事件迴圈，widget 數不可靠，所以這裡比對原始碼：
  1. `__init__` 只能呼叫 `toolBoxListF()` 一次。
  2. `toolBoxListF()` 只能把四個 mode builder 各排進 `modeFuncList` 一次。
  3. 四個 mode builder 建出的面板類別不得重複（跨 builder 也算）。
"""

import os
import re
import unittest


TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
THRIG_DIR = os.path.dirname(TESTS_DIR)                      # <repo>\ThRigTools

MAIN_PY = 'thRigToolsFiles/rig/ui/main.py'
MODE_FUNCS = ('commonModeF', 'skinModeF', 'ctrlModeF', 'dynamicModeF')

_CLASS_RE = re.compile(r'\nclass ThUiMain\b.*?(?=\nclass |\Z)', re.S)
_METHOD_RE = r'\n    def %s\(self[^\n]*\):(.*?)(?=\n    def |\nclass |\Z)'
_PANEL_RE = re.compile(r'\b(ThUi[A-Za-z0-9_]+)\(layout,')


def _sourceF(relPath):
    with open(os.path.join(THRIG_DIR, relPath), 'rb') as f:
        return f.read().decode('utf-8')


def _classSource(src, className):
    m = re.search(r'\nclass %s\b.*?(?=\nclass |\Z)' % className, src, re.S)
    if not m:
        raise AssertionError('找不到 class %s' % className)
    return m.group(0)


def _methodSource(classSrc, methodName):
    m = re.search(_METHOD_RE % methodName, classSrc, re.S)
    if not m:
        raise AssertionError('找不到方法 %s' % methodName)
    return m.group(1)


def _panelNames(methodSrc):
    return _PANEL_RE.findall(methodSrc)


class TestPanelsBuiltOnce(unittest.TestCase):

    def setUp(self):
        self.src = _sourceF(MAIN_PY)
        self.mainCls = _classSource(self.src, 'ThUiMain')

    def test_toolbox_list_called_once_in_init(self):
        init = _methodSource(self.mainCls, '__init__')
        self.assertEqual(
            init.count('self.toolBoxListF()'), 1,
            'ThUiMain.__init__ 呼叫了 toolBoxListF() %d 次，整組面板會被建兩份'
            % init.count('self.toolBoxListF()'))

    def test_each_mode_builder_listed_once(self):
        body = _methodSource(self.mainCls, 'toolBoxListF')
        for fn in MODE_FUNCS:
            self.assertEqual(
                body.count('self.%s' % fn), 1,
                'toolBoxListF 沒有把 %s 恰好排進 modeFuncList 一次' % fn)

    def test_panel_classes_unique_across_modes(self):
        seen = {}
        for fn in MODE_FUNCS:
            names = _panelNames(_methodSource(self.mainCls, fn))
            self.assertTrue(names, '%s 沒有建出任何面板' % fn)
            for name in names:
                self.assertNotIn(
                    name, seen,
                    '面板 %s 同時出現在 %s 與 %s，會被建兩次'
                    % (name, seen.get(name), fn))
                seen[name] = fn


if __name__ == "__main__":
    unittest.main(verbosity=2)
