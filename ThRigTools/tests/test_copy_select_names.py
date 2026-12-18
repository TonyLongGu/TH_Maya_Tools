# -*- coding:utf-8 -*-
"""「複製當前選擇物件名稱」按鈕的行為與版面契約測試。

涵蓋：
  1. 按鈕排在「打印當前選擇物件」正上方（原始碼 funcList 順序）。
  2. 有選取時印出 Python list 字面值（str(cmds.ls(selection=True))），
     並把同一段文字交給剪貼簿。
  3. 無選取時印出繁中／簡中／英文 catalog 的清楚提示，不呼叫剪貼簿、不拋錯。
  4. Qt 剪貼簿在無 QApplication 或 PySide 例外時 fallback 回傳 False、不當機。
"""
import contextlib
import io
import json
import os
import re
import sys
import unittest
from unittest import mock

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

PANEL = rig.ThUiToolBoxCommonBox
BUTTON_KEY = (
    'ui.toolboxes_1.common_box.'
    'copy_currently_selected_object_names_select_obj_apply')
PRINT_BUTTON_KEY = (
    'ui.toolboxes_1.common_box.print_the_currently_select_object_select_obj_app')
NO_SELECTION_KEY = (
    'ui.toolboxes_1.common_box.no_selection_to_copy_object_names')


def captureF(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = func(*args, **kwargs)
    return ret, buf.getvalue()


class TestCopySelectObjectNamesLayout(unittest.TestCase):

    def test_button_is_directly_above_print_current_selection(self):
        import inspect
        src = inspect.getsource(PANEL.setFuncListF)
        entries = re.findall(
            r"\['(ui\.toolboxes_1\.common_box\.[^']+)',", src)
        self.assertIn(BUTTON_KEY, entries)
        self.assertIn(PRINT_BUTTON_KEY, entries)
        index = entries.index(BUTTON_KEY)
        self.assertEqual(
            entries[index + 1], PRINT_BUTTON_KEY,
            '新按鈕必須緊接在「打印當前選擇物件」正上方')
        self.assertIn(
            'ThUiToolBoxCommonBox.thCopySelectObjectNamesF()', src)

    def test_button_uses_existing_button_control_and_i18n_key(self):
        import inspect
        src = inspect.getsource(PANEL._setFuncListOpenF)
        self.assertIn('ThUiAppPushButton(tr_key=button[0])', src)
        self.assertIn('layout1.addWidget(foncButton)', src)
        for key in (BUTTON_KEY, NO_SELECTION_KEY):
            for lang in ('zh_TW', 'zh_CN', 'en'):
                path = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'thRigToolsFiles', 'files', 'languages', lang + '.json')
                with io.open(path, 'r', encoding='utf-8') as f:
                    self.assertTrue(json.load(f).get(key))


class TestCopySelectObjectNamesBehavior(unittest.TestCase):

    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def test_no_selection_prints_translated_hint(self):
        cmds.select(clear=True)
        expected = rig.tr(NO_SELECTION_KEY)
        with mock.patch.object(
                PANEL, '_copyTextToClipboardF') as copyMock:
            ret, out = captureF(PANEL.thCopySelectObjectNamesF)
        self.assertIsNone(ret)
        self.assertEqual(out, expected + '\n')
        copyMock.assert_not_called()

    def test_prints_python_list_literal_and_copies_same_text(self):
        first = cmds.spaceLocator(name='FACIAL_R_CheekInner4')[0]
        grpA = cmds.group(em=True, name='grpA')
        grpB = cmds.group(em=True, name='grpB')
        cmds.createNode('transform', name='DupName', parent=grpA)
        dupB = cmds.createNode('transform', name='DupName', parent=grpB)
        cmds.select([first, dupB])
        # 與範例一致：短名保留、DAG 重名時沿 Maya cmds.ls(selection=True) 回傳路徑
        expected = str(cmds.ls(selection=True))
        self.assertTrue(expected.startswith("['FACIAL_R_CheekInner4', '"))
        copied = []
        with mock.patch.object(
                PANEL, '_copyTextToClipboardF',
                side_effect=lambda text: copied.append(text) or True):
            ret, out = captureF(PANEL.thCopySelectObjectNamesF)
        self.assertEqual(ret, expected)
        self.assertEqual(out, expected + '\n')
        self.assertEqual(copied, [expected])

    def test_real_qt_clipboard_receives_text_when_available(self):
        QtWidgets = rig.QtWidgets
        app = QtWidgets.QApplication.instance()
        clipboard = None
        if app is not None and hasattr(app, 'clipboard'):
            clipboard = app.clipboard()
        if clipboard is None:
            self.skipTest('此環境沒有 Qt clipboard')
        previous = clipboard.text()
        text = "['A', 'B']"
        try:
            ok = PANEL._copyTextToClipboardF(text)
            if not ok:
                self.skipTest('此環境 Qt clipboard 不可寫入')
            self.assertEqual(clipboard.text(), text)
        finally:
            if previous:
                clipboard.setText(previous)
            else:
                clipboard.clear()

    def test_clipboard_fallback_without_qapplication(self):
        fakeQt = mock.Mock()
        fakeQt.QApplication.instance.return_value = None
        with mock.patch.object(
                sys.modules[PANEL.__module__], 'QtWidgets', fakeQt):
            self.assertFalse(PANEL._copyTextToClipboardF("['A']"))

    def test_clipboard_fallback_on_qt_error(self):
        fakeQt = mock.Mock()
        fakeQt.QApplication.instance.side_effect = RuntimeError('no gui')
        with mock.patch.object(
                sys.modules[PANEL.__module__], 'QtWidgets', fakeQt):
            self.assertFalse(PANEL._copyTextToClipboardF("['A']"))


if __name__ == '__main__':
    unittest.main(verbosity=2)
