# -*- coding:utf-8 -*-
"""主工具安裝檔（install.py）的行為契約。

使用者要的是「重複執行＝換成最新程式，而且不會多出第二顆按鈕」，所以這裡釘住：
1. 主工具安裝檔有「先刪同工具舊按鈕再加」的去重邏輯。
2. 按鈕被按下時會清掉主工具與三支內建工具的模組快取（含父套件屬性），
   並關閉舊的獨立視窗，才會載到磁碟上的最新程式。
"""

import os
import unittest

INSTALLER = "install.py"

INTEGRATED_MODULES = (
    "thHairCard2Curve",
    "thHairCard2CurveUI",
    "thCurveCVSmooth",
    "thCurveCVSmoothUI",
    "thXGenGuideFix",
    "thXGenGuideFixUI",
    "thTimeFrameConvert",
    "thTimeFrameConvertUI",
    "thTentacleSpring",
    "thTentacleSpringUI",
    "thTentacleWave",
    "thTentacleWaveUI",
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _readF(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


class TestInstallers(unittest.TestCase):

    def test_main_installer_present(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, INSTALLER)), INSTALLER)

    def test_installer_removes_previous_button_first(self):
        """重複執行不會疊按鈕：要有「找同工具舊按鈕 → deleteUI」的邏輯。"""
        source = _readF(INSTALLER)
        self.assertIn("_findShelfButtonsF", source)
        self.assertIn("deleteUI", source)
        # 刪除必須發生在 thAddMenusF 內、新增按鈕之前
        addIndex = source.index("def thAddMenusF")
        deleteIndex = source.index("deleteUI", addIndex)
        shelfIndex = source.index("shelfButton(", addIndex)
        self.assertLess(deleteIndex, shelfIndex)

    def test_installer_dedupe_key_is_main_tool(self):
        """去重只認主工具自己的命令標記，不能誤刪別支工具的按鈕。"""
        source = _readF(INSTALLER)
        self.assertIn("_findShelfButtonsF('thRigToolsFiles.rig')", source)

    def test_installer_command_clears_its_module(self):
        """按鈕命令要清掉主工具模組，才會載到最新程式。"""
        source = _readF(INSTALLER)
        self.assertIn("sys.modules.pop", source)
        self.assertIn("thRigToolsFiles.rig", source)

    def test_main_installer_reloads_shared_rig(self):
        """主工具按鈕要清掉 rig 模組快取，按一下才會載到最新程式。"""
        source = _readF(INSTALLER)
        self.assertIn("startswith('thRigToolsFiles.rig')", source)
        self.assertIn("已載入", source)

    def test_main_installer_clears_integrated_tools_and_package_attrs(self):
        """主工具內建三支工具：按鈕要一併清 UI／核心快取與父套件屬性。"""
        source = _readF(INSTALLER)
        for name in INTEGRATED_MODULES:
            self.assertIn(name, source)
        self.assertIn("delattr(_pkg", source)
        self.assertIn("__import__('thRigToolsFiles')", source)
        self.assertIn("topLevelWidgets", source)

    def test_main_installer_closes_legacy_windows(self):
        """主工具按鈕要先關掉三支工具可能還開著的舊獨立視窗。"""
        source = _readF(INSTALLER)
        for title in ("Tentacle Wave", "Tentacle Spring", "Hair Card 2 Curve",
                      "Curve CV Smooth", "XGen Guide Fix", "Time Frame Convert"):
            self.assertIn(title, source)
        self.assertIn("windowTitle()", source)
        self.assertIn("topLevelWidgets()", source)
        self.assertIn("_stopPreviewF", source)
        self.assertIn("deleteLater()", source)


if __name__ == "__main__":
    unittest.main()
