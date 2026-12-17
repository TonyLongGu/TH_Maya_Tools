# -*- coding:utf-8 -*-
"""非 UI 共用套件（舊工具拆解 Phase 0）。

放在 ``thRigToolsFiles/shared/`` 而不是 ``rig/shared/``：新工具核心只允許 import
shared，不可 import ``rig``（會把整個 UI／Qt 一起拉起來）。本套件只收純共用、
不碰 Qt／UI 的 helper，舊 ``rig/core_*.py`` 以同名 facade 轉呼叫這裡，維持既有
簽名與行為不變。

目前內容：
  notes.py    ``readNotesF``／``writeNotesF``（``.notes``／.nts 共用資料層）
"""
from .notes import readNotesF, writeNotesF

__all__ = [
    'readNotesF',
    'writeNotesF',
]
