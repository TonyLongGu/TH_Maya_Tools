# -*- coding:utf-8 -*-
r"""TH 工具共用主題（QSS）：獨立成檔、可分享，**不依賴 Maya**。

外觀只有一份原稿：``files/style/th_theme.qss``（就是縮放倍率 1 的樣子）。
這支只做兩件事：

    build(scale)  → 讀 .qss，把每個 ``Npx`` 依 scale 等比換算後回傳字串
    apply(widget) → ``widget.setStyleSheet(build(scale))``

換算只認 ``-?數字px``：``rgb(...)``、``stop: 0``、``0px`` 這類不動，四捨五入到整數。
``build(1)`` 與舊版 ``ThUiConfig.getQss()``（f-string 逐值相乘）逐字元相同，
由 ``tests/test_theme_file.py`` 拿 ``tests/fixtures/qss_scale1.txt`` 釘住。

在別的工具裡重用（只需要 PySide，不需要 Maya）::

    import sys
    sys.path.insert(0, r"<...>\ThRigTools")
    import thRigToolsFiles.th_theme as th_theme

    th_theme.apply(self)              # 1 倍：跟主工具一模一樣
    th_theme.apply(self, 1.5)         # 1.5 倍：每個 px 都放大
    th_theme.apply(None, 2)           # 套到整支程式的 QApplication

只有字串需求時用 ``th_theme.build(1)``，自己塞進 ``setStyleSheet``。
"""
import io
import math
import os
import re

try:  # Maya 2025+（Qt6）
    from PySide6 import QtWidgets
except ImportError:  # Maya 2024（Qt5）
    from PySide2 import QtWidgets

# 路徑一律由本檔推算，不寫死；複製整個 thRigToolsFiles 到別台機器也找得到。
THEME_DIR = os.path.dirname(os.path.abspath(__file__))
QSS_PATH = os.path.join(THEME_DIR, 'files', 'style', 'th_theme.qss')

# 只認「-?數字px」：負號一起吃進來（例如 `margin: -6px`），
# `0.5px` 這種小數不在原稿裡，也就不特別處理。
_PX_PATTERN = re.compile(r'-?\d+px')


def _readQssF():
    """讀 .qss 原稿（UTF-8；通用換行，CRLF 也讀成 ``\\n``）。"""
    with io.open(QSS_PATH, 'r', encoding='utf-8') as qssFile:
        return qssFile.read()


def _scalePxF(token, scale):
    """``'-6px'`` + 1.5 → ``'-9px'``（四捨五入離零，不會出現 ``-0px``）。"""
    value = int(token[:-2]) * scale
    rounded = int(math.floor(abs(value) + 0.5))
    if value < 0:
        rounded = -rounded
    return '%dpx' % rounded


def build(scale=1.0):
    """回傳縮放後的主題 QSS 字串；``scale=1`` 就是 .qss 原稿（逐字元相同）。"""
    qss = _readQssF()
    scale = float(scale)
    if scale == 1.0:
        return qss
    return _PX_PATTERN.sub(lambda match: _scalePxF(match.group(0), scale), qss)


def apply(widget, scale=1.0):
    """把主題套到 widget；widget 給 None 表示套到目前的 QApplication。"""
    target = widget if widget is not None else QtWidgets.QApplication.instance()
    if target is None:
        raise RuntimeError('沒有 QApplication 可以套用主題，請先建立 QtWidgets.QApplication')
    target.setStyleSheet(build(scale))
