# -*- coding:utf-8 -*-
"""UI 版面通則的契約測試：清單高度滑桿一律排在清單**下方**。

2026-11-13 使用者定案：全專案的「清單＋高度滑桿」都排成清單在上、滑桿在下
（`ThRigTools` 主工具「列表工具/ 選擇集」、觸手波動「鏈」、標籤列表、DD 版
匯出面板、`removed_tool` 的動畫檔案列表）。

mayapy 沒有可靠的 GUI 事件迴圈，這裡只比對原始碼的**插入順序**：
`QVBoxLayout` 看 `addWidget` 的先後，`ThUiFormLayout` 看 `fIndex` 遞增的先後。
畫面本身仍由 L3 截圖人眼核。
"""

import inspect
import os
import unittest

import thRigToolsFiles.thTentacleWaveUI as twUi

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
THRIG_DIR = os.path.dirname(TESTS_DIR)                      # <repo>\ThRigTools
TH_TOOLS_DIR = os.path.dirname(THRIG_DIR)                   # repo 根目錄


def _sourceF(relPath, base=None):
    with open(os.path.join(base or THRIG_DIR, relPath), 'rb') as f:
        return f.read().decode('utf-8')


class TestListSliderPlacement(unittest.TestCase):
    """滑桿要排在清單後面（＝畫面下方），不能又在上面。"""

    def test_tentacle_wave(self):
        src = inspect.getsource(twUi.ThUiToolBoxTentacleWave._chainSectionF)
        self.assertLess(src.index('addWidget(self.chainList)'),
                        src.index('addWidget(self.listSlider)'))

    def test_select_set_toolbox(self):
        src = _sourceF('thRigToolsFiles/rig/ui/toolboxes_1.py')
        self.assertLess(src.index('layout1.addWidget(self.listWidget)'),
                        src.index('layout1.addWidget(self.listSlider)'))

    def test_label_list_toolbox(self):
        src = _sourceF('thRigToolsFiles/rig/ui/toolboxes_4.py')
        self.assertLess(
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelList)'),
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelListSlider)'))

    def test_dd_export_toolbox(self):
        src = _sourceF('thRigToolsFiles/dd/ui/tb_export.py')
        self.assertLess(
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelList)'),
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelListSlider)'))

    def test_igs_maya_tools(self):
        src = _sourceF('removed_tool/removed_tool.py', TH_TOOLS_DIR)
        self.assertLess(src.index('layout1.addWidget(self.fileListWidget)'),
                        src.index('layout1.addWidget(self.listSlider)'))


if __name__ == "__main__":
    unittest.main(verbosity=2)
