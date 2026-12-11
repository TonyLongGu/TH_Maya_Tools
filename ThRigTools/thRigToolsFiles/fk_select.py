# -*- coding:utf-8 -*-
r"""
FK 控制器鏈選取──可獨立 import 的工具模組（目前無 UI）。

用途
----
在場景選兩顆 FK 控制器（有先後順序），執行後沿 FK 層級把同方向的控制器
全部選起來：

  * 先選「起點」，再加選它下層的控制器 → 往尾端全選
  * 先選「尾端」，再加選它上層的控制器 → 往根端全選

方向只由「第二顆在起點的上層或下層」決定，不看位移、不看命名。關係判定
同時吃 DAG 父子、parentConstraint、offsetParentMatrix 連線，所以 parent
型、約束型、OPM 連線型綁法都走得通；純中繼 group 自動跳過，骨架關節、
FP 關節、空 group 都不會被選進來。

用法（Maya Script Editor）
--------------------------
    import os
    import sys
    # 本檔在 <repo>\ThRigTools\thRigToolsFiles\，由 __file__ 推回 ThRigTools
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import thRigToolsFiles.fk_select as fk

    fk.thSelectFkChainF()                  # 用目前選取（剛好兩顆）
    fk.thSelectFkChainF(stopAtBranch=False)

    info = fk.thGetFkChainF("ctrl_A", "ctrl_B")   # 只查，不改選取
    # info = {"direction": "down"/"up", "start", "aim", "scope", "controls"}

檔案改過要重新載入：

    import importlib
    import thRigToolsFiles.fk_select as fk
    importlib.reload(fk)

公開介面（`__all__`）
--------------------
  thSelectFkChainF(stopAtBranch=True) -> dict    依目前選取全選同方向控制器
  thGetFkChainF(nodeA, nodeB, stopAtBranch=True) -> dict   只回傳結果，不動選取
  thIsFkControlF(node) -> bool                   判斷是不是 FK 控制器
  ThFkGraph(scopeRoot)                           關係圖，可自行走訪

不做的事
--------
  * 沒有 UI、沒有 shelf 按鈕、沒掛進 ThUiMain（等測試定案再整合）
  * 除了變更選取，不改場景
  * IK handle／pole vector／IK-FK 切換控制器不在 FK 鏈上，不會被選進來（有曲線形狀時仍算控制器）

測試案例產生器在 ``fk_select_cases.py``（開發驗證用，不屬本模組）。
完整說明：docs\tools\fk_select.md
"""

import maya.cmds as cmds

__all__ = [
    "thSelectFkChainF",
    "thGetFkChainF",
    "thIsFkControlF",
    "ThFkGraph",
]

# ------------------------------------------------------------------ 選取邏輯


def _topAncestorF(node):
    """往上找到最頂層的 transform（案例根節點或角色群組）。"""
    cur = node
    while True:
        parent = cmds.listRelatives(cur, p=True)
        if not parent:
            return cur
        cur = parent[0]


def _hasShapeF(node):
    """是否有非 joint 的形狀節點（曲線、locator、mesh…）。"""
    for shape in cmds.listRelatives(node, s=True) or []:
        if cmds.nodeType(shape) != "joint":
            return True
    return False


def _isDrivenF(node):
    """是否被約束或 offsetParentMatrix 驅動（變形關節的特徵）。"""
    if cmds.listConnections(node, type="constraint", s=True, d=False):
        return True
    if cmds.listConnections(node + ".offsetParentMatrix", s=True, d=False):
        return True
    return False


def thIsFkControlF(node):
    """判斷節點是不是 FK 控制器。

    規則：
      * 有形狀（曲線／locator／mesh）的 transform → 控制器
      * joint 型控制器：沒被約束驅動、且父節點不是控制器 → 控制器
        （FP 關節的父節點是控制器；變形關節會被約束驅動，兩者都會被排除）
      * 純中繼 group（沒有形狀、不是 joint、沒有關係）→ 不是控制器
    """
    if not cmds.objExists(node):
        return False
    nodeType = cmds.nodeType(node)
    if nodeType not in ("transform", "joint"):
        return False

    if _hasShapeF(node):
        return True

    if nodeType != "joint":
        return False

    if _isDrivenF(node):
        return False

    parent = cmds.listRelatives(node, p=True)
    if parent and thIsFkControlF(parent[0]):
        return False
    return True


def _upstreamTransformsF(plug, allowed, depth=0, seen=None):
    """從一個 plug 往上游走，找出驅動它的 transform（穿過 multMatrix 等工具節點）。"""
    out = set()
    if depth > 6:
        return out
    seen = seen or set()
    node = plug.split(".")[0]
    if node in seen:
        return out
    seen.add(node)

    if cmds.nodeType(node) in ("transform", "joint"):
        out.add(node)
        return out

    for src in cmds.listConnections(node, s=True, d=False, p=True) or []:
        out |= _upstreamTransformsF(src, allowed, depth + 1, seen)
    return out


class ThFkGraph(object):
    """把 parent、parentConstraint、offsetParentMatrix 三種關係整理成一張有向圖。

    邊的方向是「上層 → 下層」，所以：
      * ``descendantsF`` 往尾端走（頭 → 尾）
      * ``ancestorsF``   往根端走（尾 → 頭）
    """

    def __init__(self, scopeRoot):
        self.scope = scopeRoot
        self.children = {}
        self.parents = {}
        self.nodes = []
        self._nodeSet = set()
        self._buildF()

    # -- 建圖 ------------------------------------------------------------

    def _linkF(self, parent, child):
        if parent == child:
            return
        self.children.setdefault(parent, set()).add(child)
        self.parents.setdefault(child, set()).add(parent)
        for node in (parent, child):
            if node not in self._nodeSet:
                self._nodeSet.add(node)
                self.nodes.append(node)

    def _buildF(self):
        nodes = [self.scope]
        nodes += [n for n in (cmds.listRelatives(self.scope, ad=True) or [])
                  if cmds.nodeType(n) in ("transform", "joint")]
        nodeSet = set(nodes)

        # 1) DAG 父子
        for node in nodes:
            parent = cmds.listRelatives(node, p=True)
            if parent:
                self._linkF(parent[0], node)

        # 2) 約束：驅動端 → 被約束端
        constraints = set()
        for node in nodes:
            constraints.update(cmds.listConnections(node, type="constraint") or [])
        for const in constraints:
            targets = set(t for t in (cmds.listConnections(const, d=True, s=False) or [])
                          if cmds.nodeType(t) in ("transform", "joint"))
            # 驅動端＝連進約束的 transform，扣掉被約束的對象本身
            drivers = set()
            for drv in cmds.listConnections(const, s=True, d=False) or []:
                if drv in targets or drv == const:
                    continue
                if cmds.nodeType(drv) in ("transform", "joint"):
                    drivers.add(drv)
            for drv in drivers:
                for tgt in targets:
                    self._linkF(drv, tgt)

        # 3) offsetParentMatrix：驅動端 → 被驅動端
        for node in nodes:
            if not cmds.attributeQuery("offsetParentMatrix", n=node, ex=True):
                continue
            for src in cmds.listConnections(node + ".offsetParentMatrix",
                                            s=True, d=False, p=True) or []:
                for drv in _upstreamTransformsF(src, nodeSet):
                    self._linkF(drv, node)

    # -- 走訪 ------------------------------------------------------------

    @staticmethod
    def _walkF(start, adjacency):
        order = [start]
        seen = {start}
        index = 0
        while index < len(order):
            cur = order[index]
            index += 1
            for nxt in sorted(adjacency.get(cur, ())):
                if nxt not in seen:
                    seen.add(nxt)
                    order.append(nxt)
        return order

    def descendantsF(self, start):
        return self._walkF(start, self.children)

    def ancestorsF(self, start):
        return self._walkF(start, self.parents)


def _depthF(node):
    depth = 0
    cur = node
    while True:
        parent = cmds.listRelatives(cur, p=True)
        if not parent:
            return depth
        cur = parent[0]
        depth += 1


def _ctrlChildrenF(graph, node):
    """往下看，跳過中繼 group，收集第一層控制器（用來判斷分叉）。"""
    found = []
    stack = list(graph.children.get(node, ()))
    seen = set()
    while stack:
        cur = stack.pop()
        if cur in seen:
            continue
        seen.add(cur)
        if thIsFkControlF(cur):
            found.append(cur)
        else:
            stack.extend(graph.children.get(cur, ()))
    return found


def thGetFkChainF(nodeA, nodeB, stopAtBranch=True):
    """給兩顆控制器，回傳方向與該方向上所有控制器。

    ``nodeA`` 是先選的那顆（起點）。若 ``nodeB`` 在 ``nodeA`` 的下層 →
    往尾端選；反之 → 往根端選。只有真正有 FK 關係時才成立。
    """
    for node in (nodeA, nodeB):
        if not cmds.objExists(node):
            raise ValueError("找不到節點：%s" % node)
        if not thIsFkControlF(node):
            raise ValueError("不是 FK 控制器：%s" % node)
    if nodeA == nodeB:
        raise ValueError("兩顆控制器相同，無法判斷方向")

    scope = _topAncestorF(nodeA)
    if _topAncestorF(nodeB) != scope:
        raise ValueError("兩顆控制器不在同一個頂層群組下")

    graph = ThFkGraph(scope)
    down = graph.descendantsF(nodeA)
    up = graph.ancestorsF(nodeA)

    if nodeB in down and nodeB != nodeA:
        direction, pool = "down", down
    elif nodeB in up and nodeB != nodeA:
        direction, pool = "up", up
    else:
        raise ValueError("兩顆控制器之間沒有 FK 層級關係（不同鏈或扁平群組）")

    controls = [n for n in pool if thIsFkControlF(n)]

    if stopAtBranch and direction == "up":
        # 往上遇到「有兩個以上控制器子節點」的父層就停住，避免跨到身體
        kept = []
        for node in controls:
            kids = _ctrlChildrenF(graph, node)
            if len(kids) > 1 and node != nodeA:
                break
            kept.append(node)
        controls = kept

    controls.sort(key=lambda n: (_depthF(n), n))
    if direction == "up":
        controls.reverse()

    return {
        "direction": direction,
        "start": nodeA,
        "aim": nodeB,
        "scope": scope,
        "controls": controls,
    }


def thSelectFkChainF(stopAtBranch=True):
    """對目前選取的兩顆控制器，沿 FK 層級把同方向的控制器全部選起來。

    Maya 的選取順序就是方向：先選起點，再加選方向上的第二顆。
    回傳 dict（direction／controls），選取失敗會 raise。
    """
    selection = cmds.ls(orderedSelection=True) or cmds.ls(selection=True) or []
    if len(selection) != 2:
        raise RuntimeError("請剛好選兩顆控制器（先選起點，再加選方向上的第二顆）")

    info = thGetFkChainF(selection[0], selection[1],
                         stopAtBranch=stopAtBranch)
    cmds.select(info["controls"], r=True)
    return info

