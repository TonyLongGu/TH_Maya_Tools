# -*- coding:utf-8 -*-
"""rig 場景回歸 harness（Slice 0）。

每個 test 自己呼叫 newSceneF()，不要依賴前一個 test 留下的場景。
只依賴 maya.cmds，不 import rig；讓 harness 可用在任何 XxxF 函數上。
undo 相關 helper 會在單一 undo chunk 內執行動作，等同 UI 的 thDoUndoF 包裝；
這樣 cmds.undo() 一次就能還原整個動作。
"""
import contextlib

import maya.cmds as cmds

DEFAULT_START_FRAME = 1
DEFAULT_END_FRAME = 40


def newSceneF(startFrame=DEFAULT_START_FRAME, endFrame=DEFAULT_END_FRAME):
    """開新場景，並固定 playback 範圍（min/max/ast/aet）。"""
    cmds.file(new=True, force=True)
    cmds.playbackOptions(min=startFrame, max=endFrame,
                         ast=startFrame, aet=endFrame)


def polyCubeF(name='pCube', **kwargs):
    """建立 polyCube，回傳 transform 短名。"""
    return cmds.polyCube(name=name, **kwargs)[0]


def jointChainF(count=3, spacing=1.0, prefix='j'):
    """建立沿 +X 等距的 joint 鏈，回傳 [joint1, joint2, ...]。"""
    if count < 1:
        return []
    cmds.select(clear=True)
    joints = []
    for i in range(count):
        joints.append(cmds.joint(name='{}{}'.format(prefix, i + 1),
                                 position=(i * spacing, 0.0, 0.0)))
    return joints


def namesF(objs):
    """回傳每個物件的短名（long name 的最後一段）；物件不存在時該項為 None。"""
    out = []
    for obj in objs:
        if obj and cmds.objExists(obj):
            hits = cmds.ls(obj, long=True)
            out.append(hits[0].rsplit('|', 1)[-1] if hits else None)
        else:
            out.append(None)
    return out


def assertAttrsF(objs, attrs, expected, delta=1e-6, message=''):
    """斷言 obj.attr 的值等於 expected；數字用 delta，其餘用 ==。"""
    pairs = [(o, a) for o in objs for a in attrs]
    got = []
    for obj, attr in pairs:
        try:
            got.append(cmds.getAttr('{}.{}'.format(obj, attr)))
        except (RuntimeError, ValueError):
            got.append(None)
    if len(got) != len(expected):
        raise AssertionError('{}筆數不符：got={} expected={}'
                             .format(message, got, expected))
    for (obj, attr), g, e in zip(pairs, got, expected):
        if isinstance(g, (int, float)) and isinstance(e, (int, float)):
            if abs(g - e) > delta:
                raise AssertionError('{}{}.{} 值不符：got={} expected={}'
                                     .format(message, obj, attr, g, e))
        elif g != e:
            raise AssertionError('{}{}.{} 值不符：got={!r} expected={!r}'
                                 .format(message, obj, attr, g, e))
    return got


def snapshotNamesF(objs=None):
    """回傳排序後的 long name 清單；objs 為 None 時取全場景 transform。

    long name 含完整 DAG 路徑，適合在動作前後比對「名稱是否回到原狀」。
    """
    if objs is None:
        found = cmds.ls(type='transform', long=True)
    else:
        found = cmds.ls(list(objs), long=True)
    return sorted(found or [])


def sceneSnapshotF():
    """回傳排序後的 (long name, nodeType)，含 shape／constraint 等所有節點。"""
    out = []
    for n in cmds.ls(long=True) or []:
        out.append((n, cmds.nodeType(n)))
    return sorted(out)


def parentChainF(obj):
    """回傳 obj 往上的父層短名清單（不含 obj 自己，最靠近 obj 的在前）。"""
    out = []
    hits = cmds.ls(obj, long=True) or []
    node = hits[0] if hits else None
    while node:
        parents = cmds.listRelatives(node, parent=True, fullPath=True) or []
        if not parents:
            break
        node = parents[0]
        out.append(node.rsplit('|', 1)[-1])
    return out


def worldTransformF(obj):
    """回傳 (world translate, world rotate) 兩個 list；用於對位斷言。"""
    return (cmds.xform(obj, q=True, worldSpace=True, translation=True),
            cmds.xform(obj, q=True, worldSpace=True, rotation=True))



def assertUniqueNamesF(objs, message=''):
    """斷言短名存在且彼此唯一，回傳短名清單。"""
    names = namesF(objs)
    missing = [obj for obj, name in zip(objs, names) if name is None]
    if missing:
        raise AssertionError('{}物件不存在：{}'.format(message, missing))
    if len(set(names)) != len(names):
        raise AssertionError('{}短名不唯一：{}'.format(message, names))
    return names


@contextlib.contextmanager
def undoChunkF():
    """把區塊內所有 cmds 操作收進同一個 undo chunk（等同 thDoUndoF）。"""
    cmds.undoInfo(openChunk=True)
    try:
        yield
    finally:
        cmds.undoInfo(closeChunk=True)


def assertUndoRestoresF(actionF, objs=None, message=''):
    """快照 → 在單一 undo chunk 內執行動作 → cmds.undo() → 比對名稱。

    objs 傳 None 時比對全場景 transform；否則比對指定物件（建議先轉 long name）。
    回傳動作前的快照，方便 test 進一步斷言。
    """
    before = snapshotNamesF(objs)
    with undoChunkF():
        actionF()
    cmds.undo()
    after = snapshotNamesF(objs)
    if before != after:
        raise AssertionError('{}undo 後名稱快照不一致\nbefore={}\nafter={}'
                             .format(message, before, after))
    return before
