# -*- coding:utf-8 -*-
"""套件直接執行的入口（原 rig.py 的 test 段）。"""
from . import ThInitUi, ThUiMain, cmds

# ————————————————————————————————————————————————————————————————————————————————
# test

if __name__ == '__main__':
    if hasattr(cmds, "thMainUiInstance"):
        try:
            cmds.thMainUiInstance.close()
            cmds.thMainUiInstance.deleteLater()
        except:
            pass
    # 顯示 UI
    ThInitUi.initDataF()
    # 將視窗實例動態註冊到 cmds 模組屬性上，避免被 GC 回收
    cmds.thMainUiInstance = ThUiMain()
    cmds.thMainUiInstance.show()

