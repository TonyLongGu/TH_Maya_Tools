# -*- coding:utf-8 -*-
r"""新工具核心骨架（thNewTool）：複製後把 NewTool／newtool／new_tool 整體改名。

用途
----
對目前選取的 transform 物件做示範性的 Y 位移（骨架只示範流程，複製後換成真正邏輯）。
這個檔案只負責場景操作與統計，不碰任何 UI；介面全部在 ``thNewToolUI.py``。

用法
----
Script Editor（Python）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thNewTool as nt
    nt.thNewToolApplyF(offset=1.0, mode="normal")

不做的事
--------
* 不建立 UI、不讀寫 Qt 元件、不 import ``rig`` 或 PySide（UI 才能碰 Qt）。
* 不自己接 UI 日誌或套舊工具箱的 ``@thGetSysMessageF``：核心與新工具 UI 的
  ``print`` 只到 Maya Script Editor，操作回饋規則與 decorator 邊界見
  ``docs/NEW_TOOL_GUIDE.md`` §5。
* 不改歷史、不改節點名稱、不刪除任何節點；只做入口函式宣告的操作。
* 不在模組 import 時操作場景；所有場景動作都在公開 ``th...F`` 函式內發生。
* 不硬寫使用者可見文字：訊息 key ``newtool.core.*`` 要同步加進三語 catalog。
"""

from __future__ import annotations

import maya.cmds as cmds

try:  # 以套件成員載入（建議）
    from .i18n import tr
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    from thRigToolsFiles.i18n import tr

__version__ = "0.1.0"

#: undo chunk 名稱（Maya Edit → Undo 清單會顯示這個名稱）
CHUNK_NAME = "newTool"

#: mode 的穩定 id；UI combo 的 userData 要與這裡一致，不要用顯示文字判斷。
MODE_NORMAL = "normal"
MODE_STRONG = "strong"
VALID_MODES = (MODE_NORMAL, MODE_STRONG)

__all__ = [
    "thNewToolApplyF",
]


def thNewToolApplyF(offset=1.0, mode="normal", verbose=True):
    """對目前選取的 transform 物件做一次示範操作（骨架範例：Y 位移）。

    參數
    ----
    offset: 位移量（場景單位；``mode="strong"`` 時乘 2）。
    mode:   穩定 id，``"normal"`` 或 ``"strong"``（見 ``VALID_MODES``）。
    verbose: True 時把結果 print 到 Script Editor；UI 通常傳 False 自己印。

    回傳
    ----
    dict：``status``（``"ok"``／``"no_selection"``／``"no_transform"``）、
    ``ok``（bool）、``moved``（實際處理數量）、``nodes``（完整長路徑清單）。
    """
    try:
        offset = float(offset)
    except (TypeError, ValueError):
        raise ValueError("offset must be a number")

    if mode not in VALID_MODES:
        raise ValueError("unknown mode: %r" % (mode,))

    selected = cmds.ls(selection=True, long=True) or []
    if not selected:
        if verbose:
            print(tr("newtool.core.message.nothing_selected"))
        return {"status": "no_selection", "ok": False, "moved": 0, "nodes": []}

    if mode == MODE_STRONG:
        offset = offset * 2.0

    moved = []
    cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME)
    try:
        for node in selected:
            try:
                # 換成真正的演算法；這裡只示範「對已解析長路徑寫入 → 收進統計」。
                cmds.xform(
                    node,
                    objectSpace=True,
                    translation=(0.0, offset, 0.0),
                    relative=True,
                )
                moved.append(node)
            except (RuntimeError, ValueError):
                # 選到 curve CV、shape 或不可位移節點時略過，最後統一回報。
                continue
    finally:
        cmds.undoInfo(closeChunk=True)

    if not moved:
        if verbose:
            print(tr("newtool.core.message.no_transformable_object"))
        return {"status": "no_transform", "ok": False, "moved": 0, "nodes": []}

    if verbose:
        # named placeholder：三語 catalog 用 {p0}／{p1}，不要 %s 或 .format 拼接。
        print(tr(
            "newtool.core.message.moved_d_objects_fmt",
            p0=len(moved),
            p1=offset,
        ))
    return {
        "status": "ok",
        "ok": True,
        "moved": len(moved),
        "nodes": moved,
    }
