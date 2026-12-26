# -*- coding:utf-8 -*-
"""主題檔（`files/style/th_theme.qss` ＋ `th_theme.py`）的契約測試。

2026-12-13：原本 15 KB 的 QSS 是 `core.py` 裡 `ThUiConfig.getQss()` 的 f-string，
抽成獨立 .qss ＋ `th_theme.py` 之後**外觀不能變**，這裡釘住四件事：

1. `th_theme.build(1)` 與 `tests/fixtures/qss_scale1.txt`（舊實作 pxSize=1 的輸出）
   逐字元相同。fixture 是改動前從 f-string 產生的，進版控。
2. `build(2)` 裡的每個 px 正好是 `build(1)` 對應值的兩倍，數量相同。
3. `th_theme.py` 原始碼沒有 `import maya`（別的 PySide 程式可以直接用）。
4. `ThUiConfig.setPxSizeF(2)` 後 `getQss() == th_theme.build(2)`，測完還原全域倍率。
5. `th_theme.palette()` 的 Window／Base／Text／Highlight 沿用現有調色盤；
   `apply()` 同時換掉 widget 的 styleSheet 與 palette。
6. 原始碼不得出現 `QApplication.setStyleSheet`／`QApplication.setPalette`
   （Maya 的 QApplication 共用的，會改到主人整套介面）。

`ThUiConfig.getQss()` 現在只剩一行轉呼叫，所以第 1、2 條同時也保護了主工具。
"""
import ast
import inspect
import io
import os
import re
import unittest

try:
    from PySide6 import QtGui
except ImportError:
    from PySide2 import QtGui

import thRigToolsFiles.th_theme as th_theme
from thRigToolsFiles.rig.core import ThUiConfig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
QSS_FIXTURE = os.path.join(TESTS_DIR, 'fixtures', 'qss_scale1.txt')

# 跟 th_theme 內部同一個規則：只認「-?數字px」（負號一起吃）。
PX_PATTERN = re.compile(r'-?\d+px')

# 原始碼掃描：不能有 QApplication 層級的樣式／調色盤設定（只看實際呼叫）。
_APP_STYLE_RE = re.compile(
    r'QApplication\s*\.\s*(?:setStyleSheet|setPalette)\s*\(')


class _DummyWidget(object):
    """只實作 `setStyleSheet`／`setPalette`，用來驗 `apply()` 真的兩者都套。"""

    styleSheet = None
    palette = None

    def setStyleSheet(self, qss):
        self.styleSheet = qss

    def setPalette(self, palette):
        self.palette = palette


class TestThemeFile(unittest.TestCase):

    def setUp(self):
        self._pxSize = ThUiConfig.pxSize
        self.addCleanup(ThUiConfig.setPxSizeF, self._pxSize)

    def _readFixtureF(self):
        with io.open(QSS_FIXTURE, 'r', encoding='utf-8') as fixtureFile:
            return fixtureFile.read()

    def test_build_scale1_equals_old_output(self):
        """scale=1 必須與搬檔前逐字元相同（含開頭換行、結尾換行、註解、顏色、順序）。"""
        self.assertEqual(th_theme.build(1), self._readFixtureF())

    def test_font_size_combines_with_legacy_scale(self):
        for scale in (1, 2):
            with self.subTest(scale=scale):
                baseline = th_theme.build(scale)
                small = th_theme.build(scale, 10)
                large = th_theme.build(scale, 20)
                self.assertTrue(small.startswith(baseline.replace(f'font-size: {12 * scale}px',
                                                                 f'font-size: {10 * scale}px')))
                self.assertIn(f'QPushButton#foldButton {{ font-size: {12 * scale}px; }}', small)
                self.assertIn(f'font-size: {20 * scale}px', large)
                self.assertIn(f'height: {28 * scale}px;', large)
                self.assertIn(f'border-radius: {4 * scale}px;', large)
                self.assertNotIn(f'max-width: {20 * scale}px;', large)
                self.assertEqual(th_theme.build(scale, 12), baseline)

    def test_build_scale2_doubles_every_px(self):
        """每個 px 都 ×2，而且數量不變（沒有漏抓或多抓）。"""
        one = PX_PATTERN.findall(th_theme.build(1))
        two = PX_PATTERN.findall(th_theme.build(2))
        self.assertGreater(len(one), 100, 'px 值數量不對，可能讀錯檔案')
        self.assertEqual(len(one), len(two), 'build(2) 的 px 數量與 build(1) 不同')
        for valueOne, valueTwo in zip(one, two):
            self.assertEqual(int(valueTwo[:-2]), 2 * int(valueOne[:-2]),
                             'build(2) 的 %s 不是 build(1) %s 的兩倍'
                             % (valueTwo, valueOne))

    def test_theme_module_has_no_maya_import(self):
        """`th_theme.py` 只 import PySide 與標準庫，不能把 Maya 帶進來。

        直接看原始碼的 import 行（`import maya`／`from maya ...`）；用 AST 再確認一次，
        以後有人把 import 包進 try 或寫成 `import maya.cmds as cmds` 也抓得到。
        """
        source = inspect.getsource(th_theme)
        self.assertIsNone(
            re.search(r'^\s*(?:import|from)\s+maya\b', source, re.M),
            'th_theme.py 不該 import maya（別的程序只有 PySide 也要能用）')
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module or '']
            else:
                continue
            for module in modules:
                self.assertFalse(module == 'maya' or module.startswith('maya.'),
                                 'th_theme.py 不該 import %s' % module)

    def test_apply_sets_stylesheet(self):
        widget = _DummyWidget()
        th_theme.apply(widget, 2)
        self.assertEqual(widget.styleSheet, th_theme.build(2))

    def test_apply_sets_palette(self):
        """`apply()` 除了 QSS 也要換 palette，原生控件才不會亮回來。"""
        widget = _DummyWidget()
        th_theme.apply(widget, 2)
        self.assertIsNotNone(widget.palette)
        self.assertEqual(
            widget.palette.color(QtGui.QPalette.Base),
            QtGui.QColor(40, 40, 40))

    def test_apply_refuses_qapplication(self):
        """`apply(None)` 以前會套到共用 QApplication；現在必須直接拒絕。"""
        with self.assertRaises(RuntimeError):
            th_theme.apply(None, 1)

    def test_palette_colors(self):
        """palette 的關鍵角色要沿用現有調色盤，不要發明新色。"""
        pal = th_theme.palette()
        expected = {
            QtGui.QPalette.Window: (50, 50, 50),
            QtGui.QPalette.Base: (40, 40, 40),
            QtGui.QPalette.Text: (222, 222, 222),
            QtGui.QPalette.Highlight: (80, 125, 135),
        }
        for role, rgb in expected.items():
            color = pal.color(role)
            self.assertEqual(
                (color.red(), color.green(), color.blue()), rgb,
                'QPalette role %s 不是預期顏色' % role)

    def test_source_never_sets_qapplication_palette_or_stylesheet(self):
        """掃全部程式：不得有 QApplication 層級的 setStyleSheet／setPalette。"""
        offenders = []
        for dirpath, dirnames, filenames in os.walk(TH_TOOLS_DIR):
            dirnames[:] = [d for d in dirnames if d != '__pycache__']
            for filename in filenames:
                if not filename.endswith('.py'):
                    continue
                path = os.path.join(dirpath, filename)
                with io.open(path, 'r', encoding='utf-8') as stream:
                    for lineNo, line in enumerate(stream, 1):
                        if _APP_STYLE_RE.search(line):
                            offenders.append('%s:%d' % (path, lineNo))
        self.assertEqual(
            offenders, [],
            '不得呼叫 QApplication.setStyleSheet／setPalette：%s' % offenders)

    def test_get_qss_follows_global_px_size(self):
        """`ThUiConfig.getQss()` 就是 `th_theme.build(pxSize)`，對外行為不變。"""
        ThUiConfig.setPxSizeF(2)
        self.assertEqual(ThUiConfig.getQss(), th_theme.build(2))
        ThUiConfig.setPxSizeF(1)
        self.assertEqual(ThUiConfig.getQss(), th_theme.build(1))


if __name__ == '__main__':
    unittest.main(verbosity=2)
