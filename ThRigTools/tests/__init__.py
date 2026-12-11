# -*- coding:utf-8 -*-
"""tests 套件初始化：把 ThRigTools 放進 sys.path，並在 import 前完成 maya standalone。

mayapy 必須先 maya.standalone.initialize() 才能 import thRigToolsFiles.rig
（否則會炸在 rig/_boot.py 的 maya.utils 未初始化）。
"""
import os
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)          # <repo>\ThRigTools
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)           # repo 根目錄

if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import maya.standalone  # noqa: E402

try:
    maya.standalone.initialize(name='python')
except Exception:  # noqa: BLE001  重複初始化時 Maya 會拋錯，忽略即可
    pass
