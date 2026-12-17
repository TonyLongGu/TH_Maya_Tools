# -*- coding:utf-8 -*-
"""rig 資料層：節點自訂字串屬性（慣例 ``.notes``／短名 ``nts``）的共用讀寫。

實作已於舊工具拆解 Phase 0 遷移到非 UI 共用套件 ``thRigToolsFiles/shared/notes.py``；
本模組保留同名、同簽名的 facade，讓舊 UI／測試的 import 路徑與行為完全不變。

舊版把 Python repr 字串存進 ``.notes``，再用 ``eval()`` 讀回。本模組改用
``ast.literal_eval``，只接受純 Python literal（dict／list／tuple／str／
int／float／bool／None）；寫入仍是 ``repr(data)``，與舊版 ``str(dict)``
逐字相同，不動任何既有存檔格式。

讀取失敗一律回 ``None``，不丟例外；壞掉（非空、但不是 literal）的內容會
另外發 Maya warning，呼叫端不會在不知情的情況下拿到錯誤資料。
"""
from ..shared.notes import readNotesF as _sharedReadNotesF
from ..shared.notes import writeNotesF as _sharedWriteNotesF

__all__ = ['readNotesF', 'writeNotesF']


def readNotesF(node, attr='notes'):
    """讀取 ``node.attr`` 的 notes 資料。

    :return: 解析後的 Python 物件；節點不存在、屬性不存在、空字串或格式
        壞掉時回 ``None``。壞資料會發 warning，但不丟例外。
    """
    return _sharedReadNotesF(node, attr)


def writeNotesF(node, data, attr='notes'):
    """把 ``data`` 以 ``repr`` 寫入 ``node.attr``。

    節點或屬性不存在時只發 warning 並回 ``False``，不建立節點、不丟例外。
    """
    return _sharedWriteNotesF(node, data, attr)
