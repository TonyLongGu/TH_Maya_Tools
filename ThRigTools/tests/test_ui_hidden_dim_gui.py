# -*- coding:utf-8 -*-
"""列表工具／選擇集：隱藏物件列表文字轉暗的 GUI 測試。

只在 Maya GUI 跑（mayapy／batch 沒有 QApplication，建 QWidget 會讓 process 結束）；
batch 時 skipTest。GUI 內跑法：
  p = r"<repo>\\ThRigTools\\tests\\run_in_maya.py"
  exec(open(p, encoding="utf-8").read(), {"__file__": p,
       "THRIG_RUN_OPTIONS": {"pattern": "test_ui_hidden_dim_gui.py"}})
"""
import os
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)


def _rigF():
    if TH_TOOLS_DIR not in sys.path:
        sys.path.insert(0, TH_TOOLS_DIR)
    for name in [n for n in sys.modules
                 if n == 'thRigToolsFiles' or n.startswith('thRigToolsFiles.')]:
        del sys.modules[name]
    import thRigToolsFiles.rig as rig
    return rig


class TestHiddenItemDimGui(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        import maya.cmds as cmds
        cls.skipReason = None
        if cmds.about(batch=True):
            cls.skipReason = (
                'mayapy／batch 沒有 QApplication，Qt widget 測試只能在 Maya GUI 跑')
            return
        cls.cmds = cmds
        cls.rig = _rigF()
        cls.QtWidgets = cls.rig.QtWidgets
        cls.QtGui = cls.rig.QtGui
        cls.host = cls.QtWidgets.QWidget()
        cls.layout = cls.QtWidgets.QVBoxLayout(cls.host)
        cls.panel = cls.rig.ThUiToolBoxSelectSet(cls.layout, check=True)
        cls.host.resize(320, 520)
        cls.host.show()
        cls.rig.ThUiConfig.applyThemeF(cls.host)
        cls.QtWidgets.QApplication.processEvents()

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, 'panel', None) is None:
            return
        cls.panel.close()
        cls.panel.deleteLater()
        cls.host.close()
        cls.host.deleteLater()
        cls.QtWidgets.QApplication.processEvents()

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)
        import rig_harness as h
        self.h = h
        self.cmds.file(new=True, force=True)
        self.panel.listWidget.clear()
        self.panel.list_ = []
        self.QtWidgets.QApplication.processEvents()

    def tearDown(self):
        if self.skipReason:
            return
        self.panel.listWidget.clear()
        self.panel.list_ = []

    def _hiddenFlagsF(self):
        role = self.panel.HIDDEN_ROLE
        return [self.panel.listWidget.item(i).data(role)
                for i in range(self.panel.listWidget.count())]

    def test_repopulate_flags_delegate_and_theme_colors(self):
        cmds = self.cmds
        visible = self.h.polyCubeF('cubeVisible')
        hidden = self.h.polyCubeF('cubeHidden')
        child = self.h.polyCubeF('childCube')
        group = cmds.group(child, name='grpHidden')
        layerCube = self.h.polyCubeF('layerCube')
        layer = cmds.createDisplayLayer(name='hideLayer', empty=True)
        cmds.editDisplayLayerMembers(layer, layerCube)
        cmds.hide(hidden)
        cmds.hide(group)
        cmds.setAttr(layer + '.visibility', 0)
        self.panel.addToListWidgetF(
            [visible, hidden, child, layerCube, 'ghost'])
        self.assertEqual(
            self._hiddenFlagsF(), [False, True, True, True, False])
        delegate = self.panel.listWidget.itemDelegate()
        self.assertIsInstance(
            delegate, self.panel._HiddenDimItemDelegate)
        palette = self.rig.ThUiConfig.getPalette()
        dim = delegate.textColorF(palette, False)
        selected = delegate.textColorF(palette, True)
        normal = palette.color(self.QtGui.QPalette.Text)
        self.assertEqual((dim.red(), dim.green(), dim.blue()), (120, 120, 120))
        self.assertEqual(
            (selected.red(), selected.green(), selected.blue()),
            (normal.red(), normal.green(), normal.blue()))
        self.assertLess(dim.red(), normal.red())
        # UI Size／主題重新套用後，顏色仍取自當前主題 palette
        ThUiConfig = self.rig.ThUiConfig
        oldPx = ThUiConfig.pxSize
        try:
            ThUiConfig.setPxSizeF(2)
            ThUiConfig.applyThemeF(self.host)
            self.QtWidgets.QApplication.processEvents()
            dim2 = delegate.textColorF(None, False)
            selected2 = delegate.textColorF(None, True)
            self.assertEqual((dim2.red(), dim2.green(), dim2.blue()),
                             (120, 120, 120))
            self.assertEqual((selected2.red(), selected2.green(),
                              selected2.blue()), (222, 222, 222))
        finally:
            ThUiConfig.setPxSizeF(oldPx)
            ThUiConfig.applyThemeF(self.host)
            self.QtWidgets.QApplication.processEvents()

    def test_refresh_on_selection_reset_and_hide_show_buttons(self):
        cmds = self.cmds
        cube = self.h.polyCubeF('cubeA')
        other = self.h.polyCubeF('cubeB')
        self.panel.addToListWidgetF([cube, other])
        self.assertEqual(self._hiddenFlagsF(), [False, False])
        cmds.hide(cube)
        # 沒有常駐輪詢：在使用者事件前先維持原狀
        self.assertEqual(self._hiddenFlagsF(), [False, False])
        self.panel.listWidget.setCurrentRow(0)
        self.panel.selectListObjF()
        self.assertEqual(self._hiddenFlagsF(), [True, False])
        self.assertEqual(cmds.ls(sl=True), [cube])
        cmds.showHidden(cube)
        self.panel.selectListObjF()
        self.assertEqual(self._hiddenFlagsF(), [False, False])
        self.panel.hideListObjsF()
        self.assertEqual(self._hiddenFlagsF(), [True, True])
        self.panel.showListObjsF()
        self.assertEqual(self._hiddenFlagsF(), [False, False])
        cmds.delete(other)
        self.panel.resetListF()
        self.assertEqual(self.panel.listWidget.count(), 1)
        self.assertEqual(self._hiddenFlagsF(), [False])

    def _rowMaxF(self, row):
        widget = self.panel.listWidget
        rect = widget.visualItemRect(widget.item(row))
        image = widget.viewport().grab(rect).toImage()
        best = 0
        for y in range(image.height()):
            for x in range(image.width()):
                color = image.pixelColor(x, y)
                best = max(best, color.red(), color.green(), color.blue())
        return best

    def test_rendered_pixels_dim_and_selected_readable(self):
        cmds = self.cmds
        visible = self.h.polyCubeF('visCube')
        hidden = self.h.polyCubeF('hidCube')
        cmds.hide(hidden)
        self.panel.addToListWidgetF([visible, hidden])
        self.panel.listWidget.setCurrentRow(-1)
        self.panel.listWidget.clearSelection()
        self.QtWidgets.QApplication.processEvents()
        visibleMax = self._rowMaxF(0)
        hiddenMax = self._rowMaxF(1)
        self.assertGreaterEqual(visibleMax, 180)
        self.assertLessEqual(hiddenMax, 160)
        self.assertGreaterEqual(hiddenMax, 80)
        self.assertLessEqual(hiddenMax, visibleMax - 40)
        self.panel.listWidget.setCurrentRow(1)
        self.panel.listWidget.setFocus()
        self.QtWidgets.QApplication.processEvents()
        selectedMax = self._rowMaxF(1)
        self.assertGreaterEqual(selectedMax, 180)
        self.assertEqual(self.panel.listWidget.selectedItems()[0].text(),
                         hidden)
        self.assertIn(hidden, cmds.ls(sl=True))


if __name__ == '__main__':
    unittest.main(verbosity=2)
