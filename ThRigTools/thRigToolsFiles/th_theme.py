# -*- coding:utf-8 -*-
r"""TH 工具共用主題（QSS）：獨立成檔、可分享，**不依賴 Maya**。

外觀只有一份原稿：``files/style/th_theme.qss``（就是縮放倍率 1 的樣子）。
這支只做三件事：

    build(scale)     → 讀 .qss，把每個 ``Npx`` 依 scale 等比換算後回傳字串
    palette()        → 回傳符合這份深色主題的 QPalette（給 QSS 蓋不到的原生控件）
    apply(widget)    → ``widget.setStyleSheet(build(scale))`` ＋ ``widget.setPalette(palette())``

換算只認 ``-?數字px``：``rgb(...)``、``stop: 0``、``0px`` 這類不動，四捨五入到整數。
``build(1)`` 與舊版 ``ThUiConfig.getQss()``（f-string 逐值相乘）逐字元相同，
由 ``tests/test_theme_file.py`` 拿 ``tests/fixtures/qss_scale1.txt`` 釘住。

**只套在自己建立的頂層視窗**：Maya 的 QApplication 是共用的，
``QApplication.setStyleSheet``／``setPalette`` 會改到主人整套 Maya 介面，這裡永遠不做。

在別的工具裡重用（只需要 PySide，不需要 Maya）::

    import sys
    sys.path.insert(0, r"<...>\ThRigTools")
    import thRigToolsFiles.th_theme as th_theme

    th_theme.apply(self)              # 1 倍：跟主工具一模一樣
    th_theme.apply(self, 1.5)         # 1.5 倍：每個 px 都放大

只有字串需求時用 ``th_theme.build(1)``，自己塞進 ``setStyleSheet``。
"""
import io
import math
import os
import re

try:  # Maya 2025+（Qt6）
    from PySide6 import QtGui
except ImportError:  # Maya 2024（Qt5）
    from PySide2 import QtGui

# 路徑一律由本檔推算，不寫死；複製整個 thRigToolsFiles 到別台機器也找得到。
THEME_DIR = os.path.dirname(os.path.abspath(__file__))
QSS_PATH = os.path.join(THEME_DIR, 'files', 'style', 'th_theme.qss')

# 只認「-?數字px」：負號一起吃進來（例如 `margin: -6px`），
# `0.5px` 這種小數不在原稿裡，也就不特別處理。
_PX_PATTERN = re.compile(r'-?\d+px')
_FONT_PATTERN = re.compile(r'(\bfont-size:\s*)\d+(?=px)')
_TEXT_HEIGHT_PATTERN = re.compile(r'(?<![\w-])(height: )20(?=px)')
_GROUP_TITLE_PATTERN = re.compile(r'((?:margin-top|top): -?)17(?=px)')
_COMPACT_WIDTH_PATTERN = re.compile(
    r'(Q(?:PushButton#sizeBtn_\d+|SpinBox#sizeSpinBox_30) \{[^}]*?)\n    max-width: \d+px;')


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


def build(scale=1.0, fontSize=12):
    """字級以倍率 1 為基準，只有有文字的固定尺寸隨大字級調整。"""
    qss = _readQssF()
    if fontSize != 12:
        qss = _FONT_PATTERN.sub(lambda match: f'{match[1]}{fontSize}', qss)
        qss += ("\nQPushButton#copyButton, QPushButton#helpButton, "
                "QPushButton#demoButton, QPushButton#foldButton { font-size: 12px; }\n")
    if fontSize > 12:
        extra = fontSize - 12
        qss = _TEXT_HEIGHT_PATTERN.sub(lambda match: f'{match[1]}{20 + extra}', qss)
        qss = _GROUP_TITLE_PATTERN.sub(lambda match: f'{match[1]}{17 + extra}', qss)
        # 保留原本的最小寬度，讓 Qt 用目前字型決定文字需要的空間。
        qss = _COMPACT_WIDTH_PATTERN.sub(r'\1', qss)
    scale = float(scale)
    if scale == 1.0:
        return qss
    return _PX_PATTERN.sub(lambda match: _scalePxF(match.group(0), scale), qss)


def apply(widget, scale=1.0, fontSize=12):
    """把主題套到**我們自己建立的視窗**：QSS ＋ QPalette。

    ``widget=None`` 以前會套到 QApplication，但 Maya 的 QApplication 是共用的，
    那會改到主人整套 Maya 介面；現在直接拒絕，呼叫端一律傳自己的頂層視窗。
    """
    if widget is None:
        raise RuntimeError(
            '主題只套在自己建立的視窗；不要對 QApplication 設定 QSS／QPalette')
    widget.setStyleSheet(build(scale, fontSize))
    widget.setPalette(palette())


def palette():
    """回傳符合深色主題的 QPalette（顏色全部沿用 .qss 的調色盤）。

    QSS 蓋不到的 Qt 原生控件（檔案對話框、原生選單、內建的 QMessageBox 圖示區
    等）看的是 palette；只設在我們自己的視窗上，不動 QApplication。
    """
    pal = QtGui.QPalette()
    # 底色／文字
    pal.setColor(QtGui.QPalette.Window, QtGui.QColor(50, 50, 50))
    pal.setColor(QtGui.QPalette.WindowText, QtGui.QColor(230, 190, 140))
    pal.setColor(QtGui.QPalette.Base, QtGui.QColor(40, 40, 40))
    pal.setColor(QtGui.QPalette.AlternateBase, QtGui.QColor(45, 45, 45))
    pal.setColor(QtGui.QPalette.Text, QtGui.QColor(222, 222, 222))
    pal.setColor(QtGui.QPalette.Button, QtGui.QColor(95, 95, 95))
    pal.setColor(QtGui.QPalette.ButtonText, QtGui.QColor(222, 222, 222))
    # 選取／提示
    pal.setColor(QtGui.QPalette.Highlight, QtGui.QColor(80, 125, 135))
    pal.setColor(QtGui.QPalette.HighlightedText, QtGui.QColor(222, 222, 222))
    pal.setColor(QtGui.QPalette.ToolTipBase, QtGui.QColor(50, 50, 50))
    pal.setColor(QtGui.QPalette.ToolTipText, QtGui.QColor(230, 190, 140))
    pal.setColor(QtGui.QPalette.PlaceholderText, QtGui.QColor(120, 120, 120))
    # 連結／強調／立體陰影（沿用既有色階）
    pal.setColor(QtGui.QPalette.BrightText, QtGui.QColor(220, 150, 140))
    pal.setColor(QtGui.QPalette.Link, QtGui.QColor(150, 200, 210))
    pal.setColor(QtGui.QPalette.LinkVisited, QtGui.QColor(180, 222, 200))
    pal.setColor(QtGui.QPalette.Light, QtGui.QColor(120, 120, 120))
    pal.setColor(QtGui.QPalette.Midlight, QtGui.QColor(95, 95, 95))
    pal.setColor(QtGui.QPalette.Mid, QtGui.QColor(80, 80, 80))
    pal.setColor(QtGui.QPalette.Dark, QtGui.QColor(40, 40, 40))
    pal.setColor(QtGui.QPalette.Shadow, QtGui.QColor(30, 30, 30))
    # 停用狀態（與 QSS 的 :disabled 灰字一致）
    for role in (QtGui.QPalette.WindowText, QtGui.QPalette.Text,
                 QtGui.QPalette.ButtonText):
        pal.setColor(QtGui.QPalette.Disabled, role, QtGui.QColor(120, 120, 120))
    return pal
