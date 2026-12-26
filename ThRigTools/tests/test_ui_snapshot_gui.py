# -*- coding:utf-8 -*-
"""ThUiMain 面板快照：逐面板比對 widget 類別數量與按鈕文字。

基準檔 tests/fixtures/ui_snapshot.json 是 2026-12-12 用 main 在 Maya 2027 GUI
建 ThUiMain() 後存下來的：每個面板類別名對應 counts（各 widget 類別數量）與
texts（所有按鈕／勾選框文字，排序）。重構 UI 後只要任何一個面板的 counts 或
texts 不同，就代表有一個 widget 不見、多出來，或 UI 文字被改掉。目前先逐一
點開所有模式，再對照同一份快照。

只在 Maya GUI 跑：mayapy／batch 沒有 QApplication，建 QWidget 會讓
stand-alone process 直接結束，所以 batch 下 skipTest（不是通過，是這條路徑
測不到）。GUI 內跑法：
  p = r"<repo>\\ThRigTools\\tests\\run_in_maya.py"
  exec(open(p, encoding="utf-8").read(), {"__file__": p,
       "THRIG_RUN_OPTIONS": {"pattern": "test_ui_snapshot_gui.py"}})
"""

import gc
import json
import os
import re
import sys
import tempfile
import unittest
import weakref
from collections import Counter
from pathlib import Path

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
        try:
            cls.rig.ThI18n.instance().setLanguage('zh_TW', persist=False)
        except Exception:
            pass
        cls.main = cls.rig.ThUiMain()
        for button in cls.main.findChildren(cls.QtWidgets.QPushButton, 'modeButton'):
            button.click()
        cls.main.findChildren(cls.QtWidgets.QPushButton, 'modeButton')[0].click()

    @classmethod
    def tearDownClass(cls):
        if cls.main is None:
            return
        try:
            cls.rig.ThI18n.instance().setLanguage('zh_TW', persist=False)
        except Exception:
            pass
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

    def _newMainF(self):
        previous = self.rig.ThUiMain.instanceCls
        main = self.rig.ThUiMain()
        self.addCleanup(self._flushDeferredF)
        self.addCleanup(main.deleteLater)
        self.addCleanup(main.close)
        self.addCleanup(setattr, self.rig.ThUiMain, 'instanceCls', previous)
        return main

    def test_legacy_ui_size_row_tracks_saved_and_active_scale(self):
        rig = self.rig
        config = rig.ThUiConfig
        svc = rig.ThI18n.instance()
        old = (config.pxSize, config.fontSize, svc.language(),
               svc.preferencesPath(), dict(rig.ThInitUi.preferences))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        prefs = Path(temp.name, 'preferences.json')

        def restore():
            scale, font, lang, path, data = old
            svc.setPreferencesPathF(path)
            rig.ThInitUi.preferences = data
            config.setPxSizeF(scale)
            config.setFontSizeF(font, persist=False)
            svc.setLanguage(lang, persist=False)
            rig.ThInitUi.preferenceSignals.uiSizeSaved.emit()

        self.addCleanup(restore)
        self.addCleanup(self._flushDeferredF)
        svc.setPreferencesPathF(str(prefs))
        app = self.QtWidgets.QApplication.instance()

        def openPreferences():
            window = rig.ThUiOther(rig.ThUiAuthorInformation, False, parent=self.main)
            self.addCleanup(window.close)
            window.show()
            app.processEvents()
            return window.toolBox

        def assertNoScaleRow(box):
            self.assertEqual(box._preferencesForm.rowCount(), 3)
            self.assertIsNone(box.findChild(rig.ThUiSpinBox))
            first = box._preferencesForm.itemAt(0, self.QtWidgets.QFormLayout.SpanningRole)
            self.assertIs(first.layout().itemAt(0).widget(), box.fontLabel)

        # 缺檔、缺 UI Size 和舊 1 倍都不建立舊倍率欄位，也不寫偏好檔。
        for data in (None, {'Lang': 'zh_TW'}, {'UI Size': 1, 'Lang': 'zh_TW'}):
            if data is not None:
                prefs.write_text(json.dumps(data), encoding='utf-8')
            before = prefs.read_bytes() if prefs.exists() else None
            rig.ThInitUi.initDataF()
            self.assertEqual(config.pxSize, 1)
            assertNoScaleRow(openPreferences())
            self.assertEqual(prefs.read_bytes() if prefs.exists() else None, before)

        initial = {'UI Size': 2, 'Font Size': 14, 'Lang': 'zh_TW', 'other': ['保留']}
        prefs.write_text(json.dumps(initial), encoding='utf-8')
        rig.ThInitUi.initDataF()
        first, second = openPreferences(), openPreferences()
        self.assertEqual(config.pxSize, 2)
        self.assertEqual(first.uiSize.value(), 2)
        self.assertTrue(first.uiSizeLabel.isVisible())
        self.assertEqual(first._preferencesForm.rowCount(), 4)
        first.uiSize.setValue(1)
        self.assertEqual(config.pxSize, 2)
        self.assertEqual(second.uiSize.value(), 1)
        self.assertTrue(second.uiSize.isVisible())

        pending = prefs.read_bytes()
        svc.setPreferencesPathF(str(prefs / 'invalid-path.json'))
        second.uiSize.setValue(2)
        self.assertEqual(second.uiSize.value(), 1)
        self.assertEqual(prefs.read_bytes(), pending)
        svc.setPreferencesPathF(str(prefs))

        # 新副本、字級與語言都沿用待重開的倍率 1。
        third = openPreferences()
        self.assertEqual(third.uiSize.value(), 1)
        self.assertEqual(prefs.read_bytes(), pending)
        third.fontLarger.click()
        self.assertTrue(svc.setLanguage('en'))
        self.assertEqual(json.loads(prefs.read_text(encoding='utf-8')),
                         {**initial, 'UI Size': 1, 'Font Size': 15, 'Lang': 'en'})
        self.assertEqual(config.pxSize, 2)
        self.assertTrue(first.uiSize.isVisible())
        rig.ThInitUi.initDataF()
        self.assertEqual(config.pxSize, 1)
        self.assertEqual(config.fontSize, 15)
        self.assertEqual(svc.language(), 'en')
        reopened = openPreferences()
        assertNoScaleRow(reopened)

        # 反向待套用時仍顯示入口，取消後沒有空列及焦點。
        rig.ThInitUi.saveUiSizeF(2)
        reopened.uiSize.setFocus()
        self.assertTrue(reopened.uiSize.isVisible())
        reopened.uiSize.setValue(1)
        self.assertTrue(reopened.uiSize.isHidden())
        self.assertTrue(reopened.uiSizeLabel.isHidden())
        self.assertFalse(reopened.uiSize.hasFocus())
        assertNoScaleRow(reopened)

    def test_live_font_size_keeps_windows_and_panel_state(self):
        rig = self.rig
        config = rig.ThUiConfig
        svc = rig.ThI18n.instance()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        prefs = Path(temp.name, 'preferences.json')
        initial = {'UI Size': 1, 'Lang': 'zh_TW', 'other': ['保留']}
        prefs.write_text(json.dumps(initial), encoding='utf-8')
        self.addCleanup(svc.setPreferencesPathF, svc.preferencesPath())
        self.addCleanup(svc.setLanguage, svc.language(), persist=False)
        self.addCleanup(config.setPxSizeF, config.pxSize)
        self.addCleanup(setattr, rig.ThInitUi, 'preferences', dict(rig.ThInitUi.preferences))
        self.addCleanup(config.setFontSizeF, config.fontSize, persist=False)
        svc.setPreferencesPathF(str(prefs))
        rig.ThInitUi.initDataF()
        self.assertEqual(config.fontSize, 12)

        main = self._newMainF()
        main.show(dockable=False)
        author = main.findChild(rig.ThUiAuthorInformation)
        author.switchWidgetF(True)
        author.topBotton.copyWidgetButton.click()
        copy = author.topBotton.otherWin
        self.addCleanup(copy.close)
        from thRigToolsFiles import thCurveCVSmoothUI as cvUi
        stand = cvUi.thShowCurveCVSmoothWindowF(parent=main)
        self.addCleanup(stand.close)
        self.QtWidgets.QApplication.processEvents()

        # −／+ 在偏好副本及主窗反映同一份值。
        copy.toolBox.fontSmaller.click()
        self.assertEqual(author.fontSizeLabel.text(), '11 px')
        author.fontLarger.click()
        self.assertEqual(copy.toolBox.fontSizeLabel.text(), '12 px')
        self.assertEqual(stand.toolBox.lambdaSpin.font().pixelSize(), 12)

        tabs = main.findChildren(self.QtWidgets.QPushButton, 'modeButton')
        tabs[1].click()
        skin = main.findChild(rig.ThUiToolBoxSkinJoint)
        skin.mjqQuantity.setValue(9)
        skin.switchWidgetF(False)
        tabs[0].click()
        self.assertIsNone(main.findChild(rig.ThUiToolBoxEditCtrl))
        edit = main.findChild(rig.ThUiToolBoxRename).findChild(self.QtWidgets.QLineEdit)
        edit.setText('zoom-state')
        edit.setSelection(1, 4)
        combo = stand.toolBox
        spin = combo.lambdaSpin
        spin.setValue(0.75)
        narrow = spin.width()
        area = main.findChild(self.QtWidgets.QScrollArea, 'mainScrollArea')
        bar = area.verticalScrollBar()
        bar.setValue(min(10, bar.maximum()))
        oldScroll = bar.value()
        originalQss = self.QtWidgets.QApplication.instance().styleSheet()
        for _ in range(9):
            author.fontLarger.click()
        self.QtWidgets.QApplication.processEvents()
        self.assertEqual(config.fontSize, 20)
        self.assertFalse(author.fontLarger.isEnabled())
        self.assertEqual(edit.selectedText(), 'oom-')
        self.assertEqual(spin.value(), 0.75)
        self.assertEqual(spin.font().pixelSize(), 20)
        self.assertGreaterEqual(spin.lineEdit().contentsRect().width(),
                                spin.fontMetrics().horizontalAdvance(spin.cleanText()))
        self.assertEqual(bar.value(), oldScroll)
        self.assertIn('font-size: 20px;', copy.styleSheet())
        languageRow = copy.toolBox.langMode
        self.assertTrue(copy.rect().contains(languageRow.mapTo(copy, languageRow.rect().bottomRight())))
        self.assertEqual(self.QtWidgets.QApplication.instance().styleSheet(), originalQss)
        self.assertEqual(json.loads(prefs.read_text(encoding='utf-8')),
                         dict(initial, **{'Font Size': 20}))

        tabs[2].click()
        self.assertEqual(main.findChild(rig.ThUiToolBoxEditCtrl).topBotton.font().pixelSize(), 20)
        tabs[1].click()
        self.assertIs(main.findChild(rig.ThUiToolBoxSkinJoint), skin)
        self.assertEqual(skin.mjqQuantity.value(), 9)
        self.assertFalse(skin.check)
        self.assertTrue(svc.setLanguage('en'))
        self.assertEqual(copy.toolBox.fontReset.text(), 'Reset')

        rig.ThInitUi.initDataF()
        reopened = self._newMainF()
        reopenedAuthor = reopened.findChild(rig.ThUiAuthorInformation)
        self.assertEqual(reopenedAuthor.fontSizeLabel.text(), '20 px')
        self.assertTrue(config.setFontSizeF(10))
        self.assertFalse(copy.toolBox.fontSmaller.isEnabled())
        copy.toolBox.fontReset.click()
        self.QtWidgets.QApplication.processEvents()
        self.assertEqual(spin.width(), narrow,
                         f'spin constraints after reset: {spin.minimumWidth()}–{spin.maximumWidth()}')
        self.assertEqual(reopenedAuthor.fontSizeLabel.text(), '12 px')
        self.assertEqual(json.loads(prefs.read_text(encoding='utf-8'))['Lang'], 'en')

        # 寫入失敗時 UI、記憶體與既有檔案維持上次成功值。
        unchanged = prefs.read_bytes()
        svc.setPreferencesPathF(str(prefs / 'cannot-write.json'))
        self.assertFalse(config.setFontSizeF(13))
        self.assertEqual(config.fontSize, 12)
        self.assertEqual(copy.toolBox.fontSizeLabel.text(), '12 px')
        self.assertEqual(prefs.read_bytes(), unchanged)

    def test_font_controls_fit_one_row_at_narrow_width(self):
        rig = self.rig
        config = rig.ThUiConfig
        svc = rig.ThI18n.instance()
        self.addCleanup(svc.setLanguage, svc.language(), persist=False)
        self.addCleanup(config.setFontSizeF, config.fontSize, persist=False)
        copy = rig.ThUiOther(rig.ThUiAuthorInformation, False, parent=self.main)
        self.addCleanup(self._flushDeferredF)
        self.addCleanup(copy.close)
        # 副本框架預設 300 px，這裡額外測嵌入時的窄內容寬度。
        copy.setMinimumWidth(0)
        copy.show()
        box = copy.toolBox
        row = (box.fontLabel, box.fontSmaller, box.fontSizeLabel, box.fontLarger, box.fontReset)
        app = self.QtWidgets.QApplication.instance()

        for language, reset in (('zh_TW', '重設'), ('zh_CN', '重设'), ('en', 'Reset')):
            self.assertTrue(svc.setLanguage(language, persist=False))
            for size in (10, 12, 20):
                with self.subTest(language=language, size=size):
                    self.assertTrue(config.setFontSizeF(size, persist=False))
                    copy.resize(281, copy.height())
                    app.processEvents()
                    self.assertEqual(copy.width(), 281)
                    self.assertEqual(box.fontSmaller.text(), '−')
                    self.assertEqual(box.fontLarger.text(), '+')
                    self.assertEqual(box.fontReset.text(), reset)
                    self.assertEqual(box.fontSizeLabel.text(), f'{size} px')
                    self.assertEqual(box.fontSmaller.size(), box.fontLarger.size())
                    self.assertEqual(box.fontReset.height(), box.fontLarger.height())
                    bounds = [widget.geometry() for widget in row]
                    self.assertLessEqual(max(rect.center().y() for rect in bounds)
                                         - min(rect.center().y() for rect in bounds), 1)
                    for first, second in zip(bounds, bounds[1:]):
                        self.assertLess(first.right(), second.left())
                    for widget in row:
                        end = widget.mapTo(copy, widget.rect().bottomRight())
                        self.assertTrue(copy.rect().contains(end))
                        self.assertGreaterEqual(
                            widget.width(), widget.fontMetrics().horizontalAdvance(widget.text()))
                    for widget in row[1:]:
                        self.assertTrue(widget.accessibleName())
                        self.assertTrue(widget.toolTip())
                    for radio in box.langMode.radioButtonList:
                        self.assertGreaterEqual(radio.width(), radio.sizeHint().width())
                    self.assertEqual(box.fontSmaller.isEnabled(), size > 10)
                    self.assertEqual(box.fontLarger.isEnabled(), size < 20)
                    self.assertEqual(box.fontReset.isEnabled(), size != 12)

    def test_font_shortcuts_only_when_tool_has_focus(self):
        rig = self.rig
        QtCore = rig.QtCore
        app = self.QtWidgets.QApplication.instance()
        config = rig.ThUiConfig
        svc = rig.ThI18n.instance()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(svc.setPreferencesPathF, svc.preferencesPath())
        self.addCleanup(setattr, rig.ThInitUi, 'preferences', dict(rig.ThInitUi.preferences))
        self.addCleanup(config.setFontSizeF, config.fontSize, persist=False)
        svc.setPreferencesPathF(str(Path(temp.name, 'preferences.json')))
        config.setFontSizeF(12, persist=False)
        main = self._newMainF()
        main.show(dockable=False)
        author = main.findChild(rig.ThUiAuthorInformation)
        author.switchWidgetF(True)
        edit = author.fontLarger
        other = self.QtWidgets.QLineEdit()
        self.addCleanup(other.close)
        other.show()
        other.activateWindow()
        other.setFocus()
        app.processEvents()
        self.assertIs(app.focusWidget(), other)

        def press(widget, key):
            for eventType in (QtCore.QEvent.KeyPress, QtCore.QEvent.KeyRelease):
                app.sendEvent(widget, rig.QtGui.QKeyEvent(eventType, key, QtCore.Qt.ControlModifier))

        press(other, QtCore.Qt.Key_Equal)
        self.assertEqual(config.fontSize, 12)

        main.raise_()
        main.activateWindow()
        edit.setFocus()
        app.processEvents()
        self.assertIs(app.focusWidget(), edit)
        press(edit, QtCore.Qt.Key_Equal)
        self.assertEqual(config.fontSize, 13)
        press(edit, QtCore.Qt.Key_Plus)
        self.assertEqual(config.fontSize, 14)
        press(edit, QtCore.Qt.Key_Minus)
        self.assertEqual(config.fontSize, 13)
        press(edit, QtCore.Qt.Key_0)
        self.assertEqual(config.fontSize, 12)

    def test_modes_build_once_on_demand_and_keep_state(self):
        rig = self.rig
        main = self._newMainF()
        buttons = main.findChildren(self.QtWidgets.QPushButton, 'modeButton')
        classes = (rig.ThUiToolBoxRename, rig.ThUiToolBoxSkinJoint,
                   rig.ThUiToolBoxEditCtrl, rig.ThUiToolBoxDynCommon)
        self.assertEqual(len(buttons), len(classes))
        svc = rig.ThI18n.instance()
        self.addCleanup(svc.setLanguage, svc.language(), persist=False)
        self.assertTrue(svc.setLanguage('en', persist=False))
        main.cbUi.toggleFuncListF()
        self.assertTrue(main.cbUi.funcListWidgetBool)
        fold = main.findChild(self.QtWidgets.QPushButton, 'foldButton')
        fold.click()
        self.assertFalse(main.cbUi.funcListWidgetBool)
        self.assertEqual([bool(main.findChild(panelType)) for panelType in classes],
                         [True, False, False, False])
        panels = []
        for index, (button, panelType) in enumerate(zip(buttons, classes)):
            button.click()
            self.assertTrue(button.property('check'))
            panel = main.findChild(panelType)
            self.assertIsNotNone(panel)
            self.assertEqual(panel.topBotton.text(), rig.tr(panel._labelKey))
            panels.append(panel)
            for unvisited in classes[index+1:]:
                self.assertIsNone(main.findChild(unvisited))
        skin = panels[1]
        self.assertTrue(skin.check, '遲建的頁面仍預設展開；全域收合回復初始值')
        skin.mjqQuantity.setValue(9)
        skin.switchWidgetF(False)
        buttons[1].click()
        buttons[0].click()
        buttons[1].click()
        self.assertIs(main.findChild(classes[1]), skin)
        self.assertEqual(skin.mjqQuantity.value(), 9)
        self.assertFalse(skin.check)
        fold.click()
        self.assertTrue(skin.check)
        for panelType, panel in zip(classes, panels):
            self.assertEqual(main.findChildren(panelType), [panel])
        self.assertEqual([widget.isHidden() for widget in panels], [True, False, True, True])

    def test_failed_mode_discards_partial_panels_and_can_retry(self):
        rig = self.rig
        main = self._newMainF()
        buttons = main.findChildren(self.QtWidgets.QPushButton, 'modeButton')
        original = main._modeBuilders['skin']
        destroyed = []

        def fail_midway(layout):
            partialBox = rig.ThUiToolBoxSkinJoint(layout, True)
            partialBox.destroyed.connect(lambda *_: destroyed.append(True))
            raise RuntimeError('mode construction probe')

        main._modeBuilders['skin'] = fail_midway
        # 保留正式 click 路徑，同時捕捉 Qt signal 內傳出的 Python 例外。
        failures = []
        oldHook = sys.excepthook
        sys.excepthook = lambda _type, error, _tb: failures.append(str(error))
        try:
            buttons[1].click()
        finally:
            sys.excepthook = oldHook
            main._modeBuilders['skin'] = original
        self.assertEqual(failures, ['mode construction probe'])
        self._flushDeferredF()
        self.assertEqual(destroyed, [True])
        self.assertTrue(buttons[0].property('check'))
        self.assertFalse(buttons[1].property('check'))
        self.assertIsNone(main.findChild(rig.ThUiToolBoxSkinJoint))
        buttons[1].click()
        self.assertTrue(buttons[1].property('check'))
        self.assertEqual(len(main.findChildren(rig.ThUiToolBoxSkinJoint)), 1)

    def test_embedded_preview_stops_on_mode_switch_and_main_close(self):
        import maya.cmds as cmds
        from thRigToolsFiles.thTentacleWaveUI import ThUiToolBoxTentacleWave

        main = self._newMainF()
        main.show(dockable=False)
        buttons = main.findChildren(self.QtWidgets.QPushButton, 'modeButton')
        buttons[3].click()
        self.QtWidgets.QApplication.processEvents()
        wave = main.findChild(ThUiToolBoxTentacleWave)
        self.assertTrue(wave.isVisible())
        root = cmds.createNode('transform', name='thLazyModePreviewProbe#')
        self.addCleanup(cmds.delete, root)

        def arm_preview():
            wave._root = root
            wave._previewBase = {'rotateX': 11.0}
            cmds.setAttr(root + '.rotateX', 29.0)
            wave._previewTimer.start(60000)

        arm_preview()
        buttons[3].click()
        self.assertTrue(wave._previewTimer.isActive())
        buttons[0].click()
        self.assertFalse(wave._previewTimer.isActive())
        self.assertAlmostEqual(cmds.getAttr(root + '.rotateX'), 11.0)
        buttons[3].click()
        self.assertIs(main.findChild(ThUiToolBoxTentacleWave), wave)
        arm_preview()
        main.close()
        self.assertFalse(wave._previewTimer.isActive())
        self.assertAlmostEqual(cmds.getAttr(root + '.rotateX'), 11.0)

    def test_embedded_progress_resets_on_error_and_cancels_stale_timer(self):
        import maya.cmds as cmds
        from thRigToolsFiles.rig._progress_api import _progressOperationF
        from thRigToolsFiles.rig.ui.progress import _presentProgressF

        main = self._newMainF()
        bar = main.progressBar
        with _presentProgressF(2) as progress:
            progress.start(0, 'Face', 2)
            progress.step(0)
            self.assertEqual(bar.value(), 25)
            progress.start(1, 'Mesh', 2)
            progress.step(1)
            self.assertEqual(bar.value(), 75)
        self.assertEqual(bar.value(), 100)
        previousTimer = bar._thResetTimer
        self.assertTrue(previousTimer.isActive())
        with self.assertRaisesRegex(RuntimeError, 'operation failed'):
            with _presentProgressF(1) as progress:
                self.assertFalse(previousTimer.isActive())
                progress.start(0, 'Mesh', 2)
                progress.step(0)
                self.assertEqual(bar.value(), 50)
                raise RuntimeError('operation failed')
        self.assertEqual(bar.value(), 0)
        self.assertFalse(previousTimer.isActive())

        root = cmds.createNode('transform', name='thProgressUndoProbe#')
        self.addCleanup(cmds.delete, root)

        @self.rig.thDoUndoF
        @self.rig.thGetSysMessageF
        def run_with_undo():
            with _progressOperationF(1) as progress:
                progress.start(0, 'Mesh', 2)
                cmds.setAttr(root + '.translateX', 7)
                progress.step(0)
                raise RuntimeError('progress undo probe')

        self.assertIsNone(run_with_undo())
        self.assertIn('progress undo probe', main.log.toPlainText())
        self.assertEqual(bar.value(), 0)
        self.assertEqual(cmds.getAttr(root + '.translateX'), 7)
        cmds.undo()
        self.assertEqual(cmds.getAttr(root + '.translateX'), 0)

    def test_standalone_arkit_progress_and_file_dialog_cancel(self):
        from pathlib import Path
        import tempfile
        from unittest import mock
        import maya.cmds as cmds
        from thRigToolsFiles.rig import core_anim
        from thRigToolsFiles.rig._host_ui import _withUiProgressF
        from thRigToolsFiles.rig.ui.progress import ThUiProgressBar

        rig = self.rig
        previous = rig.ThUiMain.instanceCls
        rig.ThUiMain.instanceCls = None
        self.addCleanup(setattr, rig.ThUiMain, 'instanceCls', previous)
        rigRoot = cmds.createNode('transform', name='thArkitProgressProbe#')
        channel = rigRoot + '_ARKIT_ctrl'
        channel = cmds.createNode('transform', name=channel)
        self.addCleanup(cmds.delete, [rigRoot, channel])
        importer = core_anim.ThArkitCustomFace.__new__(core_anim.ThArkitCustomFace)
        importer.namespace = ''
        importer.iphoneSys = rigRoot
        importer.attrTongueList = [rigRoot]
        openCsv = _withUiProgressF(importer.openArkitFileF)
        title = rigRoot[0].upper() + rigRoot[1:]
        with tempfile.TemporaryDirectory() as folder:
            csvFile = Path(folder) / 'capture.csv'
            csvFile.write_text(f'Timecode,{title}\n0123456780.0abcd,0.25\n'
                               '0123456782.0abcd,0.50\n0123456784.0abcd,0.75\n')
            with mock.patch.object(core_anim.cmds, 'fileDialog2', return_value=[]):
                with mock.patch.object(ThUiProgressBar, 'show') as show:
                    self.assertIsNone(openCsv())
                show.assert_not_called()
                self.assertFalse(cmds.keyframe(channel, query=True, keyframeCount=True))

            seen = []
            original = ThUiProgressBar.setFrameF

            def record(widget, index, label=None):
                seen.append(widget.isVisible())
                original(widget, index, label)

            with mock.patch.object(core_anim.cmds, 'fileDialog2', return_value=[str(csvFile)]):
                with mock.patch.object(ThUiProgressBar, 'setFrameF', record):
                    self.assertIsNone(openCsv())
            self.assertEqual(seen, [True, True])
            self.assertEqual(cmds.keyframe(channel, attribute='translateX', query=True, valueChange=True),
                             [0.25, 0.75])
        self._flushDeferredF()
        self.assertFalse(any(isinstance(w, ThUiProgressBar) and w.isVisible()
                             for w in self.QtWidgets.QApplication.topLevelWidgets()))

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

    @staticmethod
    def _formatCatalogTextF(catalog, key, params=None):
        """獨立預期值：直接讀 catalog 字串以 regex 套 named placeholder，不呼叫 service.tr。"""
        template = catalog.get(key)
        if template is None:
            raise AssertionError('catalog 缺少 key：%s' % key)
        resolved = {}
        for name, value in (params or {}).items():
            resolved[name] = value() if callable(value) else value

        def repl(match):
            name, conv, spec = match.group(1), match.group(2), match.group(3)
            if name not in resolved:
                raise AssertionError('key %s 缺參數 %s' % (key, name))
            value = resolved[name]
            if conv == 'r':
                value = repr(value)
            elif conv == 's':
                value = str(value)
            elif conv == 'a':
                value = ascii(value)
            return format(value, spec or '')

        return re.sub(
            r'\{([A-Za-z_][A-Za-z0-9_]*)(?:!([rsa]))?(?::([^{}]*))?\}',
            repl, template)

    def _assertBindingsMatchF(self, lang):
        rig = self.rig
        from thRigToolsFiles.i18n import binding as bindingMod
        from thRigToolsFiles.i18n.catalog import loadCatalogF
        from thRigToolsFiles.rig.ui.widgets import ThUiFieldLabel
        catalog = loadCatalogF(lang)
        checked = 0
        for (wid, prop), record in list(bindingMod._TEXT_BINDINGS.items()):
            widget = record['ref']()
            if widget is None:
                continue
            key = record['key']
            params = record.get('params') or {}
            expected = self._formatCatalogTextF(catalog, key, params)
            if prop == 'text':
                actual = widget.text()
            elif prop == 'title':
                actual = widget.title()
            elif prop == 'toolTip':
                actual = widget.toolTip()
            elif prop == 'placeholderText':
                actual = widget.placeholderText()
            elif prop == 'plainText':
                actual = widget.toPlainText()
            else:
                continue
            # 有些狀態標題（例如觸手跟隨「控制器 · 已安裝」）在綁定 base key 後
            # 再由 callback 補上狀態後綴；允許 actual 以翻譯後 base 開頭。
            ok = (actual == expected)
            if not ok and prop == 'title':
                ok = actual.startswith(expected)
            if not ok and prop == 'text' and isinstance(widget, ThUiFieldLabel):
                ok = actual in (expected + ':', expected + '：')
            self.assertTrue(
                ok, '%s [%s] 沒有跟隨語言切換（%s）：%r != %r'
                % (type(widget).__name__, prop, key, actual, expected))
            checked += 1
        self.assertGreater(checked, 200)
        # 所有語意化的工具箱標題都要切換
        labelled = [b for b in self.main.findChildren(rig.ThUiToolBox)
                    if getattr(b, '_labelKey', None)]
        self.assertGreater(len(labelled), 40)
        for box in labelled:
            self.assertEqual(
                box.topBotton.text(),
                self._formatCatalogTextF(catalog, box._labelKey))
        # combo item 文字依 index/userData 更新
        for info in list(bindingMod._ITEM_WIDGETS.values()):
            widget = info['ref']()
            if widget is None:
                continue
            for row in range(widget.count()):
                if hasattr(widget, 'itemData') and not hasattr(widget, 'item'):
                    key = widget.itemData(row, bindingMod.ITEM_KEY_ROLE)
                    if key:
                        raw = widget.itemData(row, bindingMod.ITEM_PARAMS_ROLE) or ''
                        params = json.loads(raw) if raw else {}
                        self.assertEqual(
                            widget.itemText(row),
                            self._formatCatalogTextF(catalog, str(key), params))

    def test_live_switch_updates_ui_without_losing_state(self):
        rig = self.rig
        svc = rig.ThI18n.instance()
        self.QtWidgets.QApplication.processEvents()
        # 先放一個使用者輸入狀態，確認切語言不會重建 widget／清掉狀態
        lineEdit = self.main.findChild(self.QtWidgets.QLineEdit)
        if lineEdit is not None:
            lineEdit.setText('live-switch-state-probe')
        beforeBoxes = len(self.main.findChildren(rig.ThUiToolBox))
        self.assertGreaterEqual(beforeBoxes, 74)
        copyWin = None
        legacyWin = None
        try:
            # ThUiOther 複製視窗與 legacy 獨立視窗入口也要一起吃即時切換
            copyWin = rig.ThUiOther(rig.ThUiToolBoxRename, True, parent=self.main)
            from thRigToolsFiles import thCurveCVSmoothUI as _cvsUi
            legacyWin = _cvsUi.thShowCurveCVSmoothWindowF(parent=self.main)
            self.QtWidgets.QApplication.processEvents()
            beforeBoxes = len(self.main.findChildren(rig.ThUiToolBox))
            self.assertTrue(svc.setLanguage('en', persist=False))
            self.QtWidgets.QApplication.processEvents()
            self._assertBindingsMatchF('en')
            self.assertEqual(copyWin.toolBox.topBotton.text(),
                             rig.tr(copyWin.toolBox._labelKey))
            # 抽查主視窗 mode 按鈕（英文）
            modeButtons = [b for b in self.main.findChildren(self.QtWidgets.QPushButton)
                           if b.objectName() == 'modeButton']
            texts = [b.text() for b in modeButtons]
            self.assertIn('general', texts)
            if lineEdit is not None:
                self.assertEqual(lineEdit.text(), 'live-switch-state-probe')
            self.assertEqual(len(self.main.findChildren(rig.ThUiToolBox)),
                             beforeBoxes)

            self.assertTrue(svc.setLanguage('zh_CN', persist=False))
            self.QtWidgets.QApplication.processEvents()
            self._assertBindingsMatchF('zh_CN')

            # 偏好設定 radio 走真正 setLanguage 路徑（寫到暫存 prefs，不碰 repo）
            import json
            import tempfile
            author = self.main.findChild(rig.ThUiAuthorInformation)
            self.assertIsNotNone(author)
            oldPath = svc.preferencesPath()
            tmpDir = tempfile.mkdtemp(prefix='thi18n_gui_')
            self.addCleanup(lambda: __import__('shutil').rmtree(tmpDir, ignore_errors=True))
            tmpPrefs = os.path.join(tmpDir, 'preferences.json')
            with open(tmpPrefs, 'w', encoding='utf-8') as f:
                json.dump({'UI Size': 1, 'Lang': 'zh_CN'}, f)
            svc.setPreferencesPathF(tmpPrefs)
            try:
                author.langMode.setCheckedF(2)  # en
                author.setLangModeF()
                self.QtWidgets.QApplication.processEvents()
                self.assertEqual(svc.language(), 'en')
                with open(tmpPrefs, 'r', encoding='utf-8') as f:
                    self.assertEqual(json.load(f)['Lang'], 'en')
                self._assertBindingsMatchF('en')
            finally:
                svc.setPreferencesPathF(oldPath)
        finally:
            svc.setLanguage('zh_TW', persist=False)
            self.QtWidgets.QApplication.processEvents()
            self._assertBindingsMatchF('zh_TW')
            if lineEdit is not None:
                self.assertEqual(lineEdit.text(), 'live-switch-state-probe')
            if copyWin is not None:
                try:
                    copyWin.close()
                except RuntimeError:
                    pass
            if legacyWin is not None:
                try:
                    _cvsUi.thCloseCurveCVSmoothWindowF()
                except Exception:
                    pass
            self.QtWidgets.QApplication.processEvents()

    def _flushDeferredF(self):
        app = self.QtWidgets.QApplication.instance()
        QtCore = self.rig.QtCore
        event = getattr(QtCore.QEvent, 'Type', QtCore.QEvent)
        for _ in range(3):
            app.processEvents()
            app.sendPostedEvents(None, event.DeferredDelete)
            app.processEvents()

    def test_qt_destroyed_and_gc_cleans_bindings(self):
        rig = self.rig
        QtWidgets = self.QtWidgets
        from thRigToolsFiles.i18n import binding as bindingMod
        from thRigToolsFiles.i18n import bindCallback, bindText

        class _OwnerWidget(QtWidgets.QWidget):
            def __init__(self, parent):
                super().__init__(parent)
                self.calls = []

            def onLanguage(self):
                self.calls.append(rig.tr('ui.main.main.general'))

        owner = _OwnerWidget(self.main)
        label = QtWidgets.QWidget(self.main)
        bindText(label, 'ui.main.main.general', 'toolTip')
        bindCallback(owner, owner.onLanguage, run_now=True)
        ownerRef = weakref.ref(owner)
        labelRef = weakref.ref(label)
        owner.deleteLater()
        label.deleteLater()
        self._flushDeferredF()
        del owner, label
        gc.collect()
        self._flushDeferredF()
        self.assertIsNone(ownerRef())
        self.assertIsNone(labelRef())
        for rec in bindingMod._CALLBACK_BINDINGS:
            self.assertNotIn('onLanguage', repr(rec))
        # 不應有已死 widget 的殘留 record
        for rec in bindingMod._TEXT_BINDINGS.values():
            self.assertIsNotNone(rec['ref']())

    def test_copy_window_close_destroys_and_releases_bindings(self):
        rig = self.rig
        QtWidgets = self.QtWidgets
        from thRigToolsFiles.i18n import binding as bindingMod

        beforeText = len(bindingMod._TEXT_BINDINGS)
        beforeCallbacks = len(bindingMod._CALLBACK_BINDINGS)
        beforeItems = len(bindingMod._ITEM_WIDGETS)
        copyWin = rig.ThUiOther(rig.ThUiToolBoxRename, True, parent=self.main)
        QtWidgets.QApplication.processEvents()
        self.assertGreater(len(bindingMod._TEXT_BINDINGS), beforeText)
        self.assertGreater(len(bindingMod._CALLBACK_BINDINGS), beforeCallbacks)
        copyRef = weakref.ref(copyWin)
        copyWin.close()
        copyWin = None
        gc.collect()
        self._flushDeferredF()
        gc.collect()
        self._flushDeferredF()
        self.assertIsNone(copyRef())
        self.assertEqual(len(bindingMod._TEXT_BINDINGS), beforeText)
        self.assertEqual(len(bindingMod._CALLBACK_BINDINGS), beforeCallbacks)
        self.assertEqual(len(bindingMod._ITEM_WIDGETS), beforeItems)

    def test_language_switch_persist_failure_restores_radio(self):
        rig = self.rig
        svc = rig.ThI18n.instance()
        self.assertTrue(svc.setLanguage('zh_TW', persist=False))
        self.QtWidgets.QApplication.processEvents()
        author = self.main.findChild(rig.ThUiAuthorInformation)
        self.assertIsNotNone(author)
        oldPath = svc.preferencesPath()
        import tempfile
        tmpDir = tempfile.mkdtemp(prefix='thi18n_gui_bad_')
        self.addCleanup(lambda: __import__('shutil').rmtree(tmpDir, ignore_errors=True))
        blocker = os.path.join(tmpDir, 'blocker')
        with open(blocker, 'w', encoding='utf-8') as f:
            f.write('not a directory')
        svc.setPreferencesPathF(os.path.join(blocker, 'preferences.json'))
        try:
            author.langMode.setCheckedF(2)  # 使用者先切到 en
            result = author.setLangModeF()
            self.QtWidgets.QApplication.processEvents()
            self.assertFalse(result)
            self.assertEqual(svc.language(), 'zh_TW')
            self.assertEqual(author.langMode.isCheckedIdF(), 0)
            self._assertBindingsMatchF('zh_TW')
        finally:
            svc.setPreferencesPathF(oldPath)


if __name__ == '__main__':
    unittest.main(verbosity=2)
