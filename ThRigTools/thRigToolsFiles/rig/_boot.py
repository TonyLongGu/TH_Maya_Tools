# -*- coding:utf-8 -*-
"""rig 核心的 Maya 匯入、資源路徑、翻譯及 undo 裝飾器。"""
import math
import copy
import csv
import datetime
import subprocess
import io
import json
import os
import pprint  # 格式化輸出數據結構
import random  # 生成隨機數和隨機選擇操作
import re
import shutil  # 於文件操作
import socket  # 互聯網協議
import struct  # 處理二進制數據
import sys
import threading  # 線程管理
import time
import webbrowser  # 瀏覽器中打開指定的URL
import traceback  # 加這個來抓 traceback
from ctypes import windll, Structure, c_long, byref  # 調用動態鏈接庫（DLL）和共享庫中的C函數的標準庫
from decimal import Decimal  # 創建精確的十進制數
from functools import partial, wraps  # 將一個已有的函數與一部分參數預先設置起來，從而創建一個新的函數
from contextlib import redirect_stdout, redirect_stderr  # 舊 rig 公開相容名

import maya.OpenMaya as om1
import maya.api.OpenMaya as om2
import maya.api.OpenMayaAnim as omAnim2
import maya.cmds as cmds
import maya.internal.nodes.proximitywrap.node_interface as node_interface  # 應用於 proximityWrap 變形器
import maya.mel as mel

MAYA_VERSION_STR = cmds.about(version=True)

# 核心翻譯與 catalog。Widget 綁定由 UI 一側匯入。
from ..i18n import (
    ThI18n,
    tr,
    validateCatalogsF,
    loadCatalogF,
    extractPlaceholdersF,
    SUPPORTED_LANGUAGES,
    DEFAULT_LANGUAGE,
    catalogDirF,
    normalizeLanguageF,
)

# ————————————————————————————————————————————————————————————————————————————————
# __init__

# 獲取腳本路徑
try:
    TH_TOOLS_FILE_PATH = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
except NameError:  # 貼進 Script Editor 時沒有 __file__，退回目前工作目錄
    TH_TOOLS_FILE_PATH = os.path.abspath(os.getcwd())
finally:
    TH_TOOLS_FILE_PATH = TH_TOOLS_FILE_PATH.replace('\\', '/')


def thGetResourcePathF(*parts):
    return os.path.normpath(os.path.join(TH_TOOLS_FILE_PATH, *parts))


# ————————————————————————————————————————————————————————————————————————————————
# 裝飾器

def thDoUndoF(func):
    """裝飾器: 設置函數執行的開始與結束"""
    def wrapperF(*args, **kwargs):
        cmds.undoInfo(openChunk=True)
        try:
            return func(*args, **kwargs)
        finally:
            cmds.undoInfo(closeChunk=True)
    return wrapperF


def thNoUndoF(func):
    """裝飾器: 關閉 undo"""
    def wrapperF(*args, **kwargs):
        cmds.flushUndo()
        cmds.undoInfo(stateWithoutFlush=False)
        try:
            ret = func(*args, **kwargs)
        finally:
            cmds.undoInfo(stateWithoutFlush=True)  # 無論如何都會恢復
        return ret
    return wrapperF



