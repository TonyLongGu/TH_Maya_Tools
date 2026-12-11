# -*- coding:utf-8 -*-
r"""
FK 控制器選取的「測試案例產生器」──開發／驗證用，不屬公開工具。

建立 14 組不同結構的 FK 綁定（parent／parentConstraint／offsetParentMatrix／
混合／扁平／分叉／亂數名／namespace／深層嵌套…），每組根節點帶 ``fkts_*``
屬性當預期答案，給 ``fk_select.thSelectFkChainF`` 驗證用。

用法：

    import thRigToolsFiles.fk_select_cases as cases
    cases.thBuildFkSelectTestCasesF()      # 重建 14 組（只刪自己建的）
    cases.thRemoveFkSelectTestCasesF()     # 只刪 fkts_generated=1 的根節點

案例規格與預期結果：docs\FK_SELECT_TESTCASES.md
工具本體：thRigToolsFiles\fk_select.py
"""

import json
import os

import maya.cmds as cmds

from .fk_select import thIsFkControlF

__all__ = [
    "FKTS_PREFIX",
    "thBuildFkSelectTestCasesF",
    "thRemoveFkSelectTestCasesF",
    "ThFkTestCaseBuilder",
]

FKTS_PREFIX = "FKTS_"

# 骨骼間距（場景單位；group1 用 1.0，這裡放大到 2.0 方便 14 組並排檢視）
_BONE_STEP = 2.0

# 案例排版：每列 4 組，欄距 30、列距 30（鏈沿 -Z 延伸，長度 12）
_COLS = 4
_COL_GAP = 30.0
_ROW_GAP = 30.0
# 整區起點：避開使用者的 group1（它在原點附近、z 約 +3 ~ -3）
_GRID_ORIGIN = (15.0, 0.0, -10.0)

# 控制器曲線外型（XY 平面、法線 +Z，跟 group1 的方框一致）
_CURVE_SHAPES = {
    "square": [
        (-1.0, -1.0, 0.0), (1.0, -1.0, 0.0), (1.0, 1.0, 0.0),
        (-1.0, 1.0, 0.0), (-1.0, -1.0, 0.0),
    ],
    "diamond": [
        (0.0, -1.2, 0.0), (1.2, 0.0, 0.0), (0.0, 1.2, 0.0),
        (-1.2, 0.0, 0.0), (0.0, -1.2, 0.0),
    ],
}

_CASE_NOTES = {
    "01": "基準：group1 風格，7 段骨骼 + 每段 3 個中繼 group + 純 parent",
    "02": "純 parent，控制器直接掛在上一根骨骼下，沒有中繼 group",
    "03": "純 parent，中繼 group 數逐層不同（0/1/2/3/5/1/0）",
    "04": "控制器互為兄弟，層級關係改用 parentConstraint（maintainOffset）",
    "05": "控制器互為兄弟，層級關係改用 offsetParentMatrix 連線（worldMatrix）",
    "06": "同一條鏈混用 parent / parentConstraint / offsetParentMatrix",
    "07": "7 個控制器同群組、彼此完全無關係（扁平清單）",
    "08": "分叉樹：1 主幹 + 3 指節 + 1 指尖，每層 2 個中繼 group",
    "09": "亂數與反慣例命名，並放入 *_ctrl 命名的假群組",
    "10": "左右兩條 7 控制器鏈共用一個角色群組；左 parent、右約束",
    "11": "隱藏 / 鎖定 / displayType 覆寫 / locator 與 joint 型控制器 + 誘餌 locator",
    "12": "控制器位於 charA: 命名空間內，純 parent",
    "13": "手臂：FK 7 控制器 + IK handle / pole vector / 切換控制器",
    "14": "每層 8 個中繼 group 的深層嵌套（單層深度 10）",
}

# case 09 的亂數／反慣例控制器名稱
_RANDOM_NAMES = [
    "kx8f2", "Q7", "temp_ctrl_02", "L_handCTRL", "x9", "_ctrl", "grp_ctrl_5",
]

# case 09 的中繼 group 也用 _ctrl 結尾，污染名稱判斷
_RANDOM_GRP_STYLE = "{tag}_ctrl_{i}"


def index_num(caseId):
    return int(caseId)


def _hasUpstreamF(node, nodeType):
    """沿父層往上找，是否有指定型別的節點連著（約束通常掛在中繼 group 上）。"""
    cur = node
    while cur:
        if cmds.listConnections(cur, type=nodeType):
            return True
        parent = cmds.listRelatives(cur, p=True)
        cur = parent[0] if parent else None
    return False


class ThFkTestCaseBuilder(object):
    """建立 FK 控制器選取測試案例。"""

    def __init__(self, verbose=True):
        self.verbose = verbose
        self._origins = {}
        self.report = {"cases": [], "errors": []}

    # ---------------------------------------------------------------- 基本元件

    def _logF(self, text):
        if self.verbose:
            print("[FKTS] " + text)

    def _createCtrlF(self, name, pos, kind="square", color=17, size=1.0):
        """建立控制器 transform（曲線／locator／joint），回傳 transform。"""
        if kind == "locator":
            node = cmds.spaceLocator(n=name)[0]
            shape = cmds.listRelatives(node, s=True)[0]
            for axis in ("X", "Y", "Z"):
                cmds.setAttr(shape + ".localScale" + axis, size * 0.8)
        elif kind == "joint":
            node = cmds.createNode("joint", n=name)
            cmds.setAttr(node + ".radius", size * 0.35)
            cmds.setAttr(node + ".displayLocalAxis", 0)
        elif kind == "circle":
            node = cmds.circle(n=name, ch=False, r=size, nr=(0, 0, 1))[0]
        else:
            pts = [(p[0] * size, p[1] * size, p[2]) for p in _CURVE_SHAPES[kind]]
            node = cmds.curve(d=1, p=pts, n=name)

        cmds.xform(node, ws=True, t=pos)

        if kind != "joint":
            try:
                cmds.setAttr(node + ".overrideEnabled", 1)
                cmds.setAttr(node + ".overrideColor", color)
            except Exception:
                pass
            try:
                shape = cmds.listRelatives(node, s=True)[0]
                cmds.setAttr(shape + ".lineWidth", 2)
                if cmds.attributeQuery("alwaysDrawOnTop", n=shape, ex=True):
                    cmds.setAttr(shape + ".alwaysDrawOnTop", 1)
            except Exception:
                pass
        return node

    def _addOffsetGrpsF(self, ctrl, count, tag, style="{tag}_grp{i}"):
        """在控制器外面包 count 層中繼 group，回傳最外層（無則 None）。"""
        if count <= 0:
            return None
        pos = cmds.xform(ctrl, q=True, ws=True, t=True)
        grps = []
        for i in range(1, count + 1):
            g = cmds.group(em=True, n=style.format(tag=tag, i=i))
            cmds.xform(g, ws=True, t=pos)
            grps.append(g)
        for outer, inner in zip(grps, grps[1:]):
            cmds.parent(inner, outer)
        cmds.parent(ctrl, grps[-1])
        return grps[0]

    def _createSkeletonF(self, prefix, layout, root, fpJoints):
        """依 layout 建真骨架，並用 parent/scaleConstraint 綁到 FP 關節。

        layout: [(pos, parentIndexOrNone), ...]
        fpJoints: 與 layout 等長、一對一的 FP 關節清單（可為 None 表示不綁）
        """
        joints = []
        for i, (pos, parentIdx) in enumerate(layout):
            j = cmds.createNode("joint", n="%s_skel_%02d" % (prefix, i + 1))
            cmds.xform(j, ws=True, t=pos)
            if parentIdx is not None:
                cmds.parent(j, joints[parentIdx])
            joints.append(j)
        cmds.parent(joints[0], root, r=True)
        for fp, j in zip(fpJoints or [], joints):
            if fp:
                cmds.parentConstraint(fp, j, maintainOffset=False)
                cmds.scaleConstraint(fp, j, maintainOffset=False)
        return joints

    def _setOpmFollowF(self, node, driver):
        """讓 node 的 offsetParentMatrix 跟隨 driver 的 worldMatrix（保持綁定時的世界位置）。

        World = L x OPM x parentWorld；要讓 driver 移動時 node 跟著動，
        OPM 必須是 ``local^-1 x bindWorld x parentWorld^-1 x driverBindWorld^-1
        x driverWorld``，最後一項用 multMatrix 動態接進來。
        """
        import maya.api.OpenMaya as om

        w = om.MMatrix(cmds.xform(node, q=True, ws=True, m=True))
        local = om.MMatrix(cmds.xform(node, q=True, m=True))
        parent = cmds.listRelatives(node, p=True)
        pw = (om.MMatrix(cmds.xform(parent[0], q=True, ws=True, m=True))
              if parent else om.MMatrix())
        dw = om.MMatrix(cmds.xform(driver, q=True, ws=True, m=True))
        # OPM 在 local 之後作用，所以要先把 local 這一段扣掉，
        # 否則 local 的位移會被再疊一次；保留 local 也讓旋轉軸心留在控制器身上。
        k = local.inverse() * w * pw.inverse() * dw.inverse()

        mm = cmds.createNode("multMatrix", n=node + "_opmFollow")
        cmds.setAttr(mm + ".matrixIn[0]", list(k), type="matrix")
        cmds.connectAttr(driver + ".worldMatrix[0]", mm + ".matrixIn[1]")
        cmds.connectAttr(mm + ".matrixSum", node + ".offsetParentMatrix")

    def _tagRootF(self, root, caseId, relation, expected, ctrlNames,
                  skelCount=0, extra=None):
        """把答案寫進根節點屬性，方便測試比對。"""
        props = [
            ("fkts_generated", "at", "long", 1),
            ("fkts_case", "dt", "string", caseId),
            ("fkts_relation", "dt", "string", relation),
            ("fkts_expected", "at", "long", int(expected)),
            ("fkts_expected_skel", "at", "long", int(skelCount)),
            ("fkts_ctrl_names", "dt", "string", ",".join(ctrlNames)),
            ("fkts_note", "dt", "string", _CASE_NOTES.get(caseId, "")),
        ]
        for attr, mode, dtype, value in props:
            if cmds.attributeQuery(attr, n=root, ex=True):
                continue
            if mode == "at":
                cmds.addAttr(root, ln=attr, at=dtype)
                cmds.setAttr(root + "." + attr, value)
            else:
                cmds.addAttr(root, ln=attr, dt=dtype)
                cmds.setAttr(root + "." + attr, value, type="string")
        for attr, value in (extra or {}).items():
            if not cmds.attributeQuery(attr, n=root, ex=True):
                cmds.addAttr(root, ln=attr, at="long")
            cmds.setAttr(root + "." + attr, int(value))

    # ---------------------------------------------------------------- 排版

    def _makeRootF(self, caseId, suffix):
        root = cmds.group(em=True, n="%s%s_%s" % (FKTS_PREFIX, caseId, suffix))
        col = (index_num(caseId) - 1) % _COLS
        row = (index_num(caseId) - 1) // _COLS
        # 根節點留在原點：offsetParentMatrix 的父矩陣必須是單位矩陣，
        # 否則旋轉會繞世界原點，而不是繞上一顆控制器。
        self._origins[root] = (_GRID_ORIGIN[0] + col * _COL_GAP,
                               _GRID_ORIGIN[1],
                               _GRID_ORIGIN[2] - row * _ROW_GAP)
        return root

    def _originF(self, root):
        return self._origins.get(root, (0.0, 0.0, 0.0))

    def _chainLayoutF(self, origin, count, zStep=_BONE_STEP):
        """沿 -Z 的線性骨骼位置，回傳 [(pos, parentIdx), ...]。"""
        out = []
        for i in range(count):
            out.append(((origin[0], origin[1], origin[2] - i * zStep),
                        None if i == 0 else i - 1))
        return out

    # ---------------------------------------------------------------- 案例

    def _buildLinearF(self, caseId, suffix, relation, grpCounts,
                      nameStyle="normal", namespace=None, ctrlKinds=None):
        """7 段線性骨骼鏈 + 7 個控制器 + 7 根真骨架。"""
        root = self._makeRootF(caseId, suffix)
        origin = self._originF(root)
        layout = self._chainLayoutF(origin, 7)

        ctrlNames = []
        fpJoints = []
        anchor = root
        prevCtrl = None

        for i in range(1, 8):
            pos = layout[i - 1][0]
            if nameStyle == "random":
                short = _RANDOM_NAMES[i - 1]
                ctrlName = (namespace + ":" + short) if namespace else short
            else:
                ctrlName = "%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i)
                if namespace:
                    ctrlName = namespace + ":" + ctrlName

            kind = (ctrlKinds[i - 1] if ctrlKinds else "square")
            ctrl = self._createCtrlF(ctrlName, pos, kind=kind, color=17)
            tag = ctrlName.split(":")[-1]
            grpStyle = _RANDOM_GRP_STYLE if nameStyle == "random" else "{tag}_grp{i}"
            topGrp = self._addOffsetGrpsF(ctrl, grpCounts[i - 1], tag, grpStyle)

            fp = cmds.createNode(
                "joint", n="%s%s_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)

            target = topGrp if topGrp else ctrl
            if relation == "parent":
                cmds.parent(target, anchor, r=False)
                anchor = fp
            else:
                cmds.parent(target, root, r=False)
                if prevCtrl is not None:
                    if relation == "constraint":
                        cmds.parentConstraint(prevCtrl, target, maintainOffset=True)
                    elif relation == "connect":
                        self._setOpmFollowF(target, prevCtrl)

            prevCtrl = ctrl
            ctrlNames.append(ctrl)
            fpJoints.append(fp)

        skel = self._createSkeletonF("%s%s" % (FKTS_PREFIX, caseId),
                                     layout, root, fpJoints)
        self._tagRootF(root, caseId, relation, len(ctrlNames), ctrlNames,
                       len(skel))
        return {"root": root, "ctrls": ctrlNames, "fpJoints": fpJoints,
                "skel": skel, "relation": relation,
                "positions": [p for p, _ in layout]}

    def _buildMixedF(self):
        """同一條鏈混用 parent / parentConstraint / offsetParentMatrix。"""
        caseId, suffix = "06", "Mixed"
        root = self._makeRootF(caseId, suffix)
        origin = self._originF(root)
        layout = self._chainLayoutF(origin, 7)
        ctrlNames, fpJoints = [], []

        for i in range(1, 8):
            pos = layout[i - 1][0]
            ctrl = self._createCtrlF("%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i),
                                     pos, kind="square", color=17)
            topGrp = self._addOffsetGrpsF(
                ctrl, [2, 0, 1, 0, 2, 1, 0][i - 1],
                "%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i))
            fp = cmds.createNode(
                "joint", n="%s%s_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)
            target = topGrp if topGrp else ctrl

            if i == 1:
                cmds.parent(target, root, r=False)
            elif i in (2, 3):
                cmds.parent(target, fpJoints[-1], r=False)   # parent 到上一層 FP 關節
            elif i in (4, 5):
                cmds.parent(target, root, r=False)
                cmds.parentConstraint(ctrlNames[-1], target, maintainOffset=True)
            else:
                cmds.parent(target, root, r=False)
                self._setOpmFollowF(target, ctrlNames[-1])

            ctrlNames.append(ctrl)
            fpJoints.append(fp)

        skel = self._createSkeletonF("%s%s" % (FKTS_PREFIX, caseId),
                                     layout, root, fpJoints)
        self._tagRootF(root, caseId, "mixed", len(ctrlNames), ctrlNames,
                       len(skel))
        return {"root": root, "ctrls": ctrlNames, "fpJoints": fpJoints,
                "skel": skel, "relation": "mixed",
                "positions": [p for p, _ in layout]}

    def _buildFlatF(self):
        """7 個控制器同群組、彼此完全無關係。"""
        caseId, suffix = "07", "Flat"
        root = self._makeRootF(caseId, suffix)
        origin = self._originF(root)
        layout = self._chainLayoutF(origin, 7)
        flatGrp = cmds.group(em=True, n="%s%s_all_ctrls" % (FKTS_PREFIX, caseId))
        cmds.xform(flatGrp, ws=True, t=origin)
        cmds.parent(flatGrp, root, r=True)

        ctrlNames, fpJoints = [], []
        for i in range(1, 8):
            pos = layout[i - 1][0]
            ctrl = self._createCtrlF("%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i),
                                     pos, kind="square", color=17)
            cmds.parent(ctrl, flatGrp, r=False)
            fp = cmds.createNode(
                "joint", n="%s%s_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)
            ctrlNames.append(ctrl)
            fpJoints.append(fp)

        skel = self._createSkeletonF("%s%s" % (FKTS_PREFIX, caseId),
                                     layout, root, fpJoints)
        self._tagRootF(root, caseId, "flat", len(ctrlNames), ctrlNames,
                       len(skel))
        return {"root": root, "ctrls": ctrlNames, "fpJoints": fpJoints,
                "skel": skel, "relation": "flat",
                "positions": [p for p, _ in layout]}

    def _buildBranchF(self):
        """1 主幹 + 3 指節 + 1 指尖的分叉樹。"""
        caseId, suffix = "08", "Branch"
        root = self._makeRootF(caseId, suffix)
        o = self._originF(root)
        layout = [
            ((o[0], o[1], o[2]), None),
            ((o[0], o[1], o[2] - 2.0), 0),
            ((o[0], o[1], o[2] - 4.0), 1),
            ((o[0], o[1], o[2] - 6.0), 2),
            ((o[0] + 2.5, o[1], o[2] - 6.0), 2),
            ((o[0] - 2.5, o[1], o[2] - 6.0), 2),
            ((o[0], o[1], o[2] - 8.0), 3),
        ]
        ctrls, fpJoints = [], []
        for i, (pos, _parent) in enumerate(layout):
            ctrl = self._createCtrlF(
                "%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i + 1), pos,
                kind="square", color=17)
            grp = self._addOffsetGrpsF(
                ctrl, 2, "%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i + 1))
            fp = cmds.createNode(
                "joint", n="%s%s_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i + 1))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)
            ctrls.append((ctrl, grp))
            fpJoints.append(fp)

        for i, (_pos, parentIdx) in enumerate(layout):
            ctrl, grp = ctrls[i]
            anchor = root if parentIdx is None else fpJoints[parentIdx]
            cmds.parent(grp if grp else ctrl, anchor, r=False)

        skel = self._createSkeletonF("%s%s" % (FKTS_PREFIX, caseId),
                                     layout, root, fpJoints)
        names = [c[0] for c in ctrls]
        self._tagRootF(root, caseId, "parent", len(names), names, len(skel))
        return {"root": root, "ctrls": names, "fpJoints": fpJoints,
                "skel": skel, "relation": "parent",
                "positions": [p for p, _ in layout]}

    def _buildDualChainF(self):
        """左右兩條 7 控制器鏈，共用一個角色群組。"""
        caseId, suffix = "10", "DualChain"
        root = self._makeRootF(caseId, suffix)
        o = self._originF(root)
        ctrlNames, skelAll = [], []
        allPositions = []

        for side, xOff, relation in [("L", -4.0, "parent"), ("R", 4.0, "constraint")]:
            sideRoot = cmds.group(em=True, n="%s%s_%s_side" % (FKTS_PREFIX, caseId, side))
            cmds.xform(sideRoot, ws=True, t=(o[0] + xOff, o[1], o[2]))
            cmds.parent(sideRoot, root, r=True)
            layout = [((o[0] + xOff, o[1], o[2] - i * _BONE_STEP),
                       None if i == 0 else i - 1) for i in range(7)]

            anchor = sideRoot
            prev = None
            fps = []
            for i in range(1, 8):
                pos = layout[i - 1][0]
                name = "%s%s_%s_ctrl_%02d" % (FKTS_PREFIX, caseId, side, i)
                ctrl = self._createCtrlF(name, pos, kind="square",
                                        color=18 if side == "L" else 20)
                grp = self._addOffsetGrpsF(ctrl, 2, name)
                fp = cmds.createNode("joint", n=name + "_FP_joint1")
                cmds.xform(fp, ws=True, t=pos)
                cmds.parent(fp, ctrl)
                target = grp if grp else ctrl
                if relation == "parent":
                    cmds.parent(target, anchor, r=False)
                    anchor = fp
                else:
                    cmds.parent(target, sideRoot, r=False)
                    if prev is not None:
                        cmds.parentConstraint(prev, target, maintainOffset=True)
                prev = ctrl
                ctrlNames.append(ctrl)
                allPositions.append(pos)
                fps.append(fp)

            skel = self._createSkeletonF("%s%s_%s" % (FKTS_PREFIX, caseId, side),
                                         layout, sideRoot, fps)
            skelAll.extend(skel)

        self._tagRootF(root, caseId, "dual", len(ctrlNames), ctrlNames,
                       len(skelAll))
        return {"root": root, "ctrls": ctrlNames, "fpJoints": [],
                "skel": skelAll, "relation": "dual",
                "positions": allPositions}

    def _buildHiddenLockedF(self):
        """隱藏 / 鎖定 / displayType / locator / joint 控制器 + 誘餌。"""
        caseId, suffix = "11", "HiddenLocked"
        root = self._makeRootF(caseId, suffix)
        o = self._originF(root)
        layout = self._chainLayoutF(o, 7)
        kinds = ["square", "locator", "square", "joint", "square", "circle", "diamond"]

        ctrlNames, fpJoints = [], []
        anchor = root
        for i in range(1, 8):
            pos = layout[i - 1][0]
            ctrl = self._createCtrlF("%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i),
                                     pos, kind=kinds[i - 1], color=17)
            grp = self._addOffsetGrpsF(
                ctrl, 1, "%s%s_ctrl_%02d" % (FKTS_PREFIX, caseId, i))
            fp = cmds.createNode(
                "joint", n="%s%s_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)
            cmds.parent(grp if grp else ctrl, anchor, r=False)
            anchor = fp
            ctrlNames.append(ctrl)
            fpJoints.append(fp)

        cmds.setAttr(ctrlNames[2] + ".visibility", 0)          # 3 號隱藏
        for attr in ("tx", "ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz"):
            cmds.setAttr(ctrlNames[4] + "." + attr, lock=True)  # 5 號鎖定
        cmds.setAttr(ctrlNames[5] + ".overrideDisplayType", 2)  # 6 號 reference

        decoy = cmds.spaceLocator(n="%s%s_decoy_NOT_A_CTRL" % (FKTS_PREFIX, caseId))[0]
        cmds.xform(decoy, ws=True, t=(o[0] + 3.0, o[1], o[2]))
        cmds.parent(decoy, root, r=True)

        skel = self._createSkeletonF("%s%s" % (FKTS_PREFIX, caseId),
                                     layout, root, fpJoints)
        self._tagRootF(root, caseId, "parent", len(ctrlNames), ctrlNames,
                       len(skel))
        return {"root": root, "ctrls": ctrlNames, "fpJoints": fpJoints,
                "skel": skel, "relation": "parent", "decoys": [decoy],
                "positions": [p for p, _ in layout]}

    def _buildIkFkF(self):
        """手臂：FK 7 控制器 + IK handle / pole vector / 切換控制器。"""
        caseId, suffix = "13", "IkFk"
        root = self._makeRootF(caseId, suffix)
        o = self._originF(root)

        fkGrp = cmds.group(em=True, n="%s%s_arm_fk" % (FKTS_PREFIX, caseId))
        cmds.xform(fkGrp, ws=True, t=o)
        cmds.parent(fkGrp, root, r=True)

        layout = self._chainLayoutF(o, 7)
        ctrlNames, fpJoints = [], []
        anchor = fkGrp
        for i in range(1, 8):
            pos = layout[i - 1][0]
            ctrl = self._createCtrlF("%s%s_fk_ctrl_%02d" % (FKTS_PREFIX, caseId, i),
                                     pos, kind="square", color=17)
            grp = self._addOffsetGrpsF(
                ctrl, 1, "%s%s_fk_ctrl_%02d" % (FKTS_PREFIX, caseId, i))
            fp = cmds.createNode(
                "joint", n="%s%s_fk_ctrl_%02d_FP_joint1" % (FKTS_PREFIX, caseId, i))
            cmds.xform(fp, ws=True, t=pos)
            cmds.parent(fp, ctrl)
            cmds.parent(grp if grp else ctrl, anchor, r=False)
            anchor = fp
            ctrlNames.append(ctrl)
            fpJoints.append(fp)

        fkSkel = self._createSkeletonF("%s%s_fk" % (FKTS_PREFIX, caseId),
                                       layout, fkGrp, fpJoints)

        # 另一條 3 節點鏈示範 IK，不與 FK 鏈衝突
        ikGrp = cmds.group(em=True, n="%s%s_arm_ik" % (FKTS_PREFIX, caseId))
        cmds.xform(ikGrp, ws=True, t=(o[0] + 8.0, o[1], o[2]))
        cmds.parent(ikGrp, root, r=True)
        ikPos = [(o[0] + 8.0, o[1], o[2] - i * 2.0) for i in range(3)]
        ikJnts = []
        prev = None
        for i, p in enumerate(ikPos):
            j = cmds.createNode("joint", n="%s%s_ik_jnt_%02d" % (FKTS_PREFIX, caseId, i + 1))
            cmds.xform(j, ws=True, t=p)
            if prev:
                cmds.parent(j, prev)
            prev = j
            ikJnts.append(j)
        cmds.parent(ikJnts[0], ikGrp)

        handle = cmds.ikHandle(n="%s%s_ikHandle" % (FKTS_PREFIX, caseId),
                               sj=ikJnts[0], ee=ikJnts[2], sol="ikRPsolver")[0]
        ikCtrl = self._createCtrlF("%s%s_ik_ctrl" % (FKTS_PREFIX, caseId),
                                   ikPos[2], kind="diamond", color=13)
        cmds.parent(handle, ikCtrl)
        pvCtrl = self._createCtrlF("%s%s_poleVector_ctrl" % (FKTS_PREFIX, caseId),
                                   (o[0] + 10.0, o[1], o[2] - 2.0),
                                   kind="circle", color=6)
        cmds.poleVectorConstraint(pvCtrl, handle)
        switchCtrl = self._createCtrlF("%s%s_ikfk_switch_ctrl" % (FKTS_PREFIX, caseId),
                                       (o[0] + 6.0, o[1], o[2] + 2.0),
                                       kind="circle", color=22)
        for node in (ikCtrl, pvCtrl, switchCtrl):
            cmds.parent(node, ikGrp, r=False)

        extraCtrls = [ikCtrl, pvCtrl, switchCtrl]
        allCtrls = ctrlNames + extraCtrls
        self._tagRootF(root, caseId, "ikfk", len(allCtrls), allCtrls,
                       len(fkSkel), extra={"fkts_expected_fk": len(ctrlNames)})
        return {"root": root, "ctrls": allCtrls, "fkCtrls": ctrlNames,
                "fpJoints": fpJoints, "skel": fkSkel, "relation": "ikfk",
                "positions": ([p for p, _ in layout]
                              + [ikPos[2],
                                 (o[0] + 10.0, o[1], o[2] - 2.0),
                                 (o[0] + 6.0, o[1], o[2] + 2.0)])}

    # ---------------------------------------------------------------- 驗證

    def _verifyF(self, case):
        checks = {}
        ctrls = case["ctrls"]
        fpJoints = case.get("fpJoints") or []
        skel = case.get("skel") or []

        checks["ctrl_exists"] = all(cmds.objExists(n) for n in ctrls)
        checks["skel_count"] = len(skel)
        checks["skel_driven"] = sum(
            1 for j in skel if _hasUpstreamF(j, "parentConstraint")) if skel else 0

        drift = 0.0
        for ctrl, fp in zip(ctrls, fpJoints):
            if not cmds.objExists(fp):
                continue
            ct = cmds.xform(ctrl, q=True, ws=True, t=True)
            ft = cmds.xform(fp, q=True, ws=True, t=True)
            drift = max(drift, max(abs(a - b) for a, b in zip(ct, ft)))
        for fp, j in zip(fpJoints, skel):
            ft = cmds.xform(fp, q=True, ws=True, t=True)
            jt = cmds.xform(j, q=True, ws=True, t=True)
            drift = max(drift, max(abs(a - b) for a, b in zip(ft, jt)))
        checks["max_drift"] = round(drift, 6)
        checks["drift_ok"] = drift < 1e-3

        # 控制器必須落在設計位置上（連線／約束不可把控制器推走）
        mismatch = 0
        for ctrl, pos in zip(ctrls, case.get("positions") or []):
            ct = cmds.xform(ctrl, q=True, ws=True, t=True)
            if max(abs(a - b) for a, b in zip(ct, pos)) > 1e-3:
                mismatch += 1
        checks["position_mismatch"] = mismatch
        checks["position_ok"] = mismatch == 0

        # 案例內容不可以散到別組的區域（例如 IK handle 被 parent 到錯位置）
        bb = cmds.exactWorldBoundingBox(case["root"])
        checks["bbox_size"] = [round(bb[3] - bb[0], 1), round(bb[4] - bb[1], 1),
                               round(bb[5] - bb[2], 1)]
        checks["bbox_ok"] = (bb[3] - bb[0] < 25.0 and bb[5] - bb[2] < 20.0
                             and bb[4] - bb[1] < 10.0)

        relation = case["relation"]
        if relation == "constraint":
            n = sum(1 for c in ctrls[1:] if _hasUpstreamF(c, "parentConstraint"))
            checks["ctrl_constraint_linked"] = n
            checks["relation_ok"] = n == len(ctrls) - 1
        elif relation == "connect":
            linked = sum(1 for c in ctrls[1:] if _opmLinkedF(c))
            checks["opm_linked"] = linked
            checks["relation_ok"] = linked == len(ctrls) - 1
        elif relation == "flat":
            parents = set(cmds.listRelatives(c, p=True)[0] for c in ctrls)
            checks["shared_parent"] = len(parents) == 1
            checks["relation_ok"] = len(parents) == 1
        else:
            checks["relation_ok"] = True

        checks["ok"] = bool(checks["ctrl_exists"] and checks["drift_ok"]
                            and checks["position_ok"] and checks["bbox_ok"]
                            and checks["relation_ok"]
                            and (not skel or checks["skel_driven"] == len(skel)))
        return checks

    # ---------------------------------------------------------------- 入口

    def buildAllF(self):
        builders = [
            ("01", self._buildLinearF, ("01", "Parent_3grp", "parent", [3] * 7)),
            ("02", self._buildLinearF, ("02", "Parent_0grp", "parent", [0] * 7)),
            ("03", self._buildLinearF, ("03", "Parent_VarGrp", "parent",
                                        [0, 1, 2, 3, 5, 1, 0])),
            ("04", self._buildLinearF, ("04", "Constraint", "constraint", [1] * 7)),
            ("05", self._buildLinearF, ("05", "Connect_OPM", "connect", [1] * 7)),
            ("06", self._buildMixedF, ()),
            ("07", self._buildFlatF, ()),
            ("08", self._buildBranchF, ()),
            ("09", self._buildLinearF, ("09", "RandomNames", "parent",
                                        [1, 2, 1, 0, 3, 1, 2], "random")),
            ("10", self._buildDualChainF, ()),
            ("11", self._buildHiddenLockedF, ()),
            ("12", self._buildLinearF, ("12", "Namespace", "parent",
                                        [2] * 7, "normal", "charA")),
            ("13", self._buildIkFkF, ()),
            ("14", self._buildLinearF, ("14", "Deep_8grp", "parent", [8] * 7)),
        ]

        for caseId, func, args in builders:
            try:
                case = func(*args)
            except Exception as exc:
                self.report["errors"].append("%s: %r" % (caseId, exc))
                self._logF("case %s FAILED: %r" % (caseId, exc))
                continue
            case["checks"] = self._verifyF(case)
            self.report["cases"].append({
                "case": caseId,
                "root": case["root"],
                "relation": case["relation"],
                "ctrlCount": len(case["ctrls"]),
                "skelCount": len(case.get("skel") or []),
                "ctrlNames": case["ctrls"],
                "checks": case["checks"],
            })
            self._logF("case %s: %s ctrls / %s skel, ok=%s" % (
                caseId, len(case["ctrls"]), len(case.get("skel") or []),
                case["checks"]["ok"]))

        self.report["summary"] = {
            "cases": len(self.report["cases"]),
            "errors": len(self.report["errors"]),
            "allOk": all(c["checks"]["ok"] for c in self.report["cases"])
            and not self.report["errors"],
        }
        outPath = os.path.join(
            os.environ.get("TEMP", os.path.expanduser("~")),
            "fkts_build_report.json")
        try:
            with open(outPath, "w", encoding="utf-8") as fh:
                json.dump(self.report, fh, ensure_ascii=False, indent=1)
            self.report["reportPath"] = outPath
        except Exception as exc:
            self.report["errors"].append("write report: %r" % (exc,))
        return self.report


def _opmLinkedF(ctrl):
    """控制器（或其中繼 group）是否由 offsetParentMatrix 連線驅動。"""
    cur = ctrl
    while cur:
        if cmds.listConnections(cur + ".offsetParentMatrix", s=True, d=False):
            return True
        parent = cmds.listRelatives(cur, p=True)
        cur = parent[0] if parent else None
    return False


# ------------------------------------------------------------------ 對外函式


def thRemoveFkSelectTestCasesF():
    """刪除本工具建立的測試案例（只刪帶 fkts_generated=1 的根節點）。"""
    removed = []
    for node in cmds.ls(FKTS_PREFIX + "*", assemblies=True) or []:
        if not cmds.objExists(node):
            continue
        if not cmds.attributeQuery("fkts_generated", n=node, ex=True):
            continue
        cmds.delete(node)
        removed.append(node)
    return removed


def thBuildFkSelectTestCasesF(rebuild=True):
    """建立全部測試案例，回傳報告 dict。"""
    if rebuild:
        thRemoveFkSelectTestCasesF()
    if not cmds.namespace(exists="charA"):
        cmds.namespace(add="charA")
    builder = ThFkTestCaseBuilder(verbose=True)
    report = builder.buildAllF()
    cmds.select(cl=True)
    return report
