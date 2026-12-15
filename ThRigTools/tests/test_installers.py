# -*- coding:utf-8 -*-
"""安裝檔（install_*.py）的行為契約。

使用者要的是「重複執行＝換成最新程式，而且不會多出第二顆按鈕」，所以這裡釘住：
1. 每支安裝檔都有「先刪同工具舊按鈕再加」的去重邏輯。
2. 按鈕被按下時會清掉對應的模組快取，才會載到磁碟上的最新程式。
"""

import inspect
import os
import unittest

INSTALLERS = [
    "install.py",
    "install_tentacleWave.py",
    "install_tentacleSpring.py",
    "install_hairCard2Curve.py",
]

#: 每支安裝檔「按鈕命令」要清掉的模組前綴（＝它會載入的程式）
MODULE_PREFIXES = {
    "install.py": "thRigToolsFiles.rig",
    "install_tentacleWave.py": "thRigToolsFiles.thTentacleWave",
    "install_tentacleSpring.py": "thRigToolsFiles.thTentacleSpring",
    "install_hairCard2Curve.py": "thRigToolsFiles.thHairCard2Curve",
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _readF(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return handle.read()


class TestInstallers(unittest.TestCase):

    def test_all_installers_present(self):
        for name in INSTALLERS:
            self.assertTrue(os.path.exists(os.path.join(ROOT, name)), name)

    def test_installers_remove_previous_button_first(self):
        """重複執行不會疊按鈕：要有「找同工具舊按鈕 → deleteUI」的邏輯。"""
        for name in INSTALLERS:
            source = _readF(name)
            self.assertIn("_findShelfButtonsF", source, name)
            self.assertIn("deleteUI", source, name)
            # 刪除必須發生在 thAddMenusF 內、新增按鈕之前
            addIndex = source.index("def thAddMenusF")
            deleteIndex = source.index("deleteUI", addIndex)
            shelfIndex = source.index("shelfButton(", addIndex)
            self.assertLess(deleteIndex, shelfIndex, name)

    def test_installer_dedupe_key_is_its_own_tool(self):
        """去重要用「自己的模組名」當鍵，不能誤刪別支工具（主工具與觸手共用 annotation）。"""
        for name, prefix in MODULE_PREFIXES.items():
            source = _readF(name)
            if name.startswith("install_tentacle"):
                # 觸手兩支用自己的 annotation，天生不會撞
                continue
            self.assertIn(prefix, source, name)

    def test_installer_command_clears_its_module(self):
        """按鈕命令要清掉自己的模組，才會載到最新程式。"""
        for name, prefix in MODULE_PREFIXES.items():
            source = _readF(name)
            self.assertIn("sys.modules.pop", source, name)
            self.assertIn(prefix, source, name)

    def test_main_installer_reloads_shared_rig(self):
        """主工具按鈕要清掉 rig 模組快取，按一下才會載到最新程式。"""
        source = _readF("install.py")
        self.assertIn("startswith('thRigToolsFiles.rig')", source)
        self.assertIn("已載入", source)

    def test_main_installer_clears_integrated_tools_and_package_attrs(self):
        """主工具內建三支工具：按鈕要一併清 UI／核心快取與父套件屬性。"""
        source = _readF("install.py")
        for name in ("thHairCard2Curve", "thHairCard2CurveUI",
                     "thTentacleSpring", "thTentacleSpringUI",
                     "thTentacleWave", "thTentacleWaveUI"):
            self.assertIn(name, source)
        self.assertIn("delattr(_pkg", source)
        self.assertIn("topLevelWidgets", source)

    def test_tentacle_installers_close_windows_and_print_version(self):
        """按鈕要先關掉所有舊視窗、載入後印出版本（避免又看到舊版）。"""
        for name in ("install_tentacleWave.py", "install_tentacleSpring.py"):
            source = _readF(name)
            self.assertIn("deleteLater", source, name)
            self.assertIn("已載入", source, name)
            self.assertIn("topLevelWidgets", source, name)

    def test_tentacle_installers_clear_core_too(self):
        """觸手兩支要連核心模組一起清（只清 UI 會用到快取舊版）。"""
        for name in ("install_tentacleWave.py", "install_tentacleSpring.py"):
            source = _readF(name)
            self.assertIn("CORE_MODULE", source, name)
            self.assertIn("{core}", source, name)

    def test_tentacle_installers_clear_package_attrs(self):
        """清 sys.modules 不夠：父套件屬性還指著舊模組時，UI 的
        ``from . import 核心`` 會拿到舊的那份（印出的版本是新的、UI 跑舊核心）。"""
        for name in ("install_tentacleWave.py", "install_tentacleSpring.py"):
            source = _readF(name)
            self.assertIn("delattr(_pkg", source, name)
            self.assertIn("__import__('thRigToolsFiles')", source, name)

    def test_haircard_installer_follows_tool_pattern(self):
        """髮片轉曲線安裝檔依照觸手的版型：去重、清模組快取（含核心）、
        關掉舊視窗、印版本。"""
        name = "install_hairCard2Curve.py"
        source = _readF(name)
        for needle in ("deleteUI", "deleteLater", "topLevelWidgets", "已載入",
                       "CORE_MODULE", "{core}", "delattr(_pkg",
                       "__import__('thRigToolsFiles')", "sys.modules.pop"):
            self.assertIn(needle, source, name)
        self.assertIn("thRigToolsFiles/thHairCard2CurveUI.py", source, name)
        self.assertIn("thRigToolsFiles/thHairCard2Curve.py", source, name)


if __name__ == "__main__":
    unittest.main()
