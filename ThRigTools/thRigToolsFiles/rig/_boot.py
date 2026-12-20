# -*- coding:utf-8 -*-
"""rig 套件的共用前置：匯入、Maya 版本、路徑、裝飾器。

原 rig.py 第 1-164 行原封搬入，只改兩處：
  1. TH_TOOLS_FILE_PATH 改為上跳一層（本檔位於 rig/ 內，資源仍在 thRigToolsFiles/）
  2. fallback 改為由 __file__ 推算，任何機器、任何 repo 位置都能跑
"""

# -*- coding:utf-8 -*-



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
from contextlib import redirect_stdout, redirect_stderr

import maya.OpenMaya as om1
import maya.OpenMayaUI as omui
import maya.api.OpenMaya as om2
import maya.api.OpenMayaAnim as omAnim2
import maya.cmds as cmds
import maya.internal.nodes.proximitywrap.node_interface as node_interface  # 應用於 proximityWrap 變形器
import maya.mel as mel

from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

# 判斷 MAYA 版本
MAYA_VERSION_STR = cmds.about(version=True)
#
# Qt 綁定不寫死版本白名單（Maya 2025 以前是 PySide2，2025 起是 PySide6，
# 每年新增版號都會掉出白名單 → QtWidgets 未定義）。改成看環境實際有哪一套：
# 先試 PySide6，沒有才退回 PySide2，這樣 2027 以後的版本也不用再改這裡。
try:
    from PySide6 import QtGui, QtCore, QtWidgets
    from shiboken6 import wrapInstance  # 將Qt的C++對象包裝成Python對象
except ImportError:  # pragma: no cover - Maya 2024 及以前
    from PySide2 import QtGui, QtCore, QtWidgets
    from shiboken2 import wrapInstance

# 集中式 i18n（方案 B）：所有 rig 模組透過 _boot 星號匯入取得同一組 API
from ..i18n import (
    ThI18n,
    tr,
    bindText,
    setKeyText,
    bindCallback,
    unbindWidget,
    addTrItem,
    addLabelItem,
    isTrKeyF,
    setItemKeyText,
    registerTrWidget,
    thTrWidgetF,
    thTrLabelF,
    thTrGroupBoxF,
    thTrCheckBoxF,
    thTrRadioButtonF,
    thTrListItemF,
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

def thGetSysMessageF(func=None, *, uiName='ThUiMain'):
    if func is None:
        return partial(thGetSysMessageF, uiName=uiName)

    @wraps(func)
    def wrapperF(*args, **kwargs):
        outStdout = io.StringIO()
        htmlText = None
        ret = None
        try:
            with redirect_stdout(outStdout), redirect_stderr(outStdout):
                ret = func(*args, **kwargs)
        except Exception:
            errTrace = traceback.format_exc()
            htmlText = f'<span style="color: rgb(255,70,70); white-space: pre-wrap;">{errTrace}</span>'
            # raise  # 若需要對外拋出錯誤可以取消註解這行
        else:
            stdoutMessage = outStdout.getvalue().rstrip('\n')
            if stdoutMessage:
                htmlText = f'<span style="color: rgb(140,200,110); white-space: pre-wrap;">{stdoutMessage}</span>'
        #
        if not htmlText:
            successText = tr('rig.boot.message.execution_complete', p0=func.__name__)
            htmlText = f'<span style="color: rgb(140,200,110);">{successText}</span>'
        #
        currentTime = datetime.datetime.now().strftime("%H:%M:%S")
        htmlText = f'<span style="color: rgb(200,200,200);">[{currentTime}]: </span>{htmlText}'
        #
        try:
            # 優先從函數所在的 globals 中尋找 UI 類別 (這對於在不同環境中執行動態腳本最可靠)
            targetUi = func.__globals__.get(uiName)
            # 如果 globals 找不到，再嘗試從 sys.modules 中尋找 (處理跨模組調用)
            if not targetUi:
                targetModule = sys.modules.get(func.__module__)
                if targetModule and hasattr(targetModule, uiName):
                    targetUi = getattr(targetModule, uiName)
            #
            if targetUi and hasattr(targetUi, 'instanceCls') and targetUi.instanceCls:
                targetUi.instanceCls.log.appendHtml(htmlText)
                scrollBar = targetUi.instanceCls.log.verticalScrollBar()
                scrollBar.setValue(scrollBar.maximum())
            else:
                if not targetUi:
                    print(f"{tr('rig.boot.message.log_error_specified_ui_name_not_found_in')}{uiName}")
                # else: UI 未開啟，不輸出錯誤
        except Exception as exceptionErr:
            print(f"{tr('rig.boot.message.log_error')}{exceptionErr}")
        #
        return ret

    return wrapperF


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



