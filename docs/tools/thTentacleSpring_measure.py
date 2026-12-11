# -*- coding: utf-8 -*-
"""觸手跟隨模擬的驗收量測（headless，mayapy 可跑）。

用法：
    set PYTHONNOUSERSITE=1
    mayapy docs\\tools\\thTentacleSpring_measure.py --scene <複製的 .ma> [--json out.json]

    # 不給 --scene 就用程式建一條同結構的 10 節鏈（joint1_ctrl → ... → joint2_ctrl）
    mayapy docs\\tools\\thTentacleSpring_measure.py

量測項目（與工單驗收標準一一對應）：
    1. 播放 1–40 時，末端相對根部的最大落後（> 0.5 單位）
    2. 單節最大彎角（> 5°）
    3. 停止後 2 秒（48 格）殘餘角度（< 0.1°）
    4. 靜止 10 秒的模擬 tick 數（= 0；以 60 Hz 呼叫 600 次模擬「事件一直來」的最壞情況）
    5. 烘焙曲線與即時模擬逐幀最大誤差（< 0.1°）
    6. 移除後殘留（屬性／資料節點／scriptJob）與動畫資料完整性

結束碼：全部通過 0，任一項未達標 1。
"""
import argparse
import json
import math
import os
import sys

import maya.standalone

maya.standalone.initialize(name="python")

import maya.cmds as cmds  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TOOLS, "ThRigTools"))

import thRigToolsFiles.thTentacleSpring as ts  # noqa: E402

FOLLOWERS = ["new_ctrl%d" % n for n in range(9, 1, -1)] + ["joint2_ctrl"]
FRAMES = (1, 40)
SETTLE_FRAMES = 48          # 2 秒 @24fps


# ------------------------------------------------------------------ 建鏈


def build_chain(count=10, spacing=2.0, prefix=""):
    """建一條與測試場景同結構的 FK 鏈，回傳 (root, controls)。"""
    controls = []
    previousJoint = None
    for index in range(count):
        name = "%sctrl%d_ctrl" % (prefix, index) if prefix else (
            "joint1_ctrl" if index == 0 else
            ("joint2_ctrl" if index == count - 1 else "new_ctrl%d" % (count - index)))
        ctrl = cmds.circle(n=name, ch=False)[0]
        grp1 = cmds.createNode("transform", n=name + "_grp1")
        grp2 = cmds.createNode("transform", n=name + "_grp2", p=grp1)
        grp3 = cmds.createNode("transform", n=name + "_grp3", p=grp2)
        cmds.parent(ctrl, grp3, relative=True)
        cmds.setAttr(grp1 + ".translateZ", 8.0 if index == 0 else -spacing)
        if previousJoint is not None:
            cmds.parent(grp1, previousJoint, relative=True)
        previousJoint = cmds.createNode("joint", n=name + "_FP_joint1",
                                        p=ctrl)
        controls.append(ctrl)
    return controls[0], controls


# ------------------------------------------------------------------ 工具


def vec(node, space="ws"):
    return cmds.xform(node, q=True, **{"ws" if space == "ws" else "os": True,
                                       "t": True})


def distance(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def quatAngleDeg(a, b):
    """兩個世界四元數的夾角（度）。"""
    from maya.api import OpenMaya as om2
    qa = om2.MQuaternion(*a)
    qb = om2.MQuaternion(*b)
    dot = abs(qa.x * qb.x + qa.y * qb.y + qa.z * qb.z + qa.w * qb.w)
    dot = max(-1.0, min(1.0, dot))
    return math.degrees(2.0 * math.acos(dot))


def worldQuat(node):
    from maya.api import OpenMaya as om2
    matrix = om2.MMatrix(cmds.xform(node, q=True, ws=True, m=True))
    q = om2.MTransformationMatrix(matrix).rotation(asQuaternion=True)
    return [q.x, q.y, q.z, q.w]


def rigidTipPosition(root, state):
    """根部剛體帶動時，末端控制器「應該」在的位置。"""
    from maya.api import OpenMaya as om2
    matrix = om2.MMatrix(cmds.xform(root, q=True, ws=True, m=True))
    rq = om2.MTransformationMatrix(matrix).rotation(asQuaternion=True)
    index = max(0, len(state["followers"]) - 1)
    point = state["restPos"][index].rotateBy(rq)
    return [point.x + matrix[12], point.y + matrix[13], point.z + matrix[14]]


def animate_root(root, start=1, end=40):
    """示範動畫：兩次快擺（轉＋平移）再回正，刻意讓末端有明顯落後。"""
    keys = [(start, 0.0, 0.0), (start + 4, 20.0, 1.5),
            (start + 8, -20.0, -1.5), (start + 12, 12.0, 1.0),
            (start + 16, 0.0, 0.0), (end, 0.0, 0.0)]
    for frame, rotate, translate in keys:
        cmds.setKeyframe(root, at="rotateZ", t=frame, v=rotate)
        cmds.setKeyframe(root, at="translateX", t=frame, v=translate)
    return keys


def sectionBendDeg(followers):
    """每一節的實際彎角（相鄰兩段方向的夾角；直鏈靜止時為 0）。"""
    points = [cmds.xform(node, q=True, ws=True, t=True) for node in followers]
    worst = 0.0
    for index in range(1, len(points) - 1):
        a = [points[index][k] - points[index - 1][k] for k in range(3)]
        b = [points[index + 1][k] - points[index][k] for k in range(3)]
        la = math.sqrt(sum(v * v for v in a))
        lb = math.sqrt(sum(v * v for v in b))
        if la < 1e-6 or lb < 1e-6:
            continue
        dot = sum(a[k] * b[k] for k in range(3)) / (la * lb)
        worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, dot)))))
    return worst


def tick_live(root, state, start, end):
    """模擬「每一格事件來一次」的即時路徑（batch 無事件迴圈，手動呼叫）。

    同時量測該格的末端落後與單節彎角（必須在該格姿態下量，不能事後重播）。
    """
    data = {}
    maxLag = 0.0
    maxBend = 0.0
    from maya.api import OpenMaya as om2
    cmds.currentTime(start)
    ts._resetSimF(root)
    state["lastFrame"] = float(start)
    for frame in range(start, end + 1):
        if frame != start:
            cmds.currentTime(frame)
        ts._tickF(root)
        data[frame] = {c: [float(v) for v in cmds.getAttr(c + ".rotate")[0]]
                       for c in state["followers"]}
        maxLag = max(maxLag, distance(vec("joint2_ctrl"),
                                      rigidTipPosition(root, state)))
        maxBend = max(maxBend, sectionBendDeg(state["followers"]))
    return data, maxLag, maxBend


# ------------------------------------------------------------------ 主流程


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", default=None)
    parser.add_argument("--root", default="joint1_ctrl")
    parser.add_argument("--controls", default=None,
                        help="逗號分隔的完整控制器清單（根 → 尾）；"
                             "省略時沿階層自動抓")
    parser.add_argument("--json", default=None)
    parser.add_argument("--start", type=int, default=FRAMES[0])
    parser.add_argument("--end", type=int, default=FRAMES[1])
    args = parser.parse_args()
    controls = None
    if args.controls:
        controls = [c.strip() for c in args.controls.split(",") if c.strip()]

    report = {"maya": cmds.about(version=True), "fps": None,
              "scene": args.scene or "synthetic", "checks": {}}

    if args.scene:
        cmds.file(args.scene, open=True, force=True)
    else:
        build_chain()
    cmds.playbackOptions(min=args.start, max=args.end, animationStartTime=args.start,
                         animationEndTime=args.end)
    report["fps"] = cmds.currentUnit(q=True, time=True)
    report["unit"] = ts._fpsF()

    root = args.root
    before = {
        "transforms": set(cmds.ls(type="transform")),
        "jobs": len(cmds.scriptJob(listJobs=True) or []),
        "attrs": sorted(cmds.listAttr(root, keyable=False, userDefined=True) or []),
    }

    info = ts.thAddTentacleSpringF(root, controls=controls)
    report["chain"] = info["chain"]
    report["followers"] = info["followers"]
    report["warnings"] = info.get("warnings") or []
    state = ts.S[root]
    animate_root(root, args.start, args.end)

    # --- 1/2 播放期間的落後與彎角 ---
    live, maxLag, maxBend = tick_live(root, state, args.start, args.end)
    from maya.api import OpenMaya as om2
    report["checks"]["tip_lag"] = {"value": round(maxLag, 3), "limit": 0.5,
                                   "pass": maxLag > 0.5}
    report["checks"]["section_bend"] = {"value": round(maxBend, 3),
                                        "limit": 5.0, "pass": maxBend > 5.0}

    # --- 3 停止後 2 秒回到靜止 ---
    cmds.currentTime(args.end)
    frameTime = 1.0 / ts._fpsF()
    for _ in range(SETTLE_FRAMES):
        ts._stepF(root, frameTime)
    residual = 0.0
    for index, follower in enumerate(state["followers"]):
        rigidMatrix = om2.MMatrix(cmds.xform(root, q=True, ws=True, m=True)) * \
            state["restMat"][index]
        rigidQuat = om2.MTransformationMatrix(rigidMatrix).rotation(
            asQuaternion=True)
        residual = max(residual, quatAngleDeg(
            worldQuat(follower), [rigidQuat.x, rigidQuat.y, rigidQuat.z,
                                  rigidQuat.w]))
    report["checks"]["settle"] = {"value": round(residual, 4), "limit": 0.1,
                                  "pass": residual < 0.1,
                                  "seconds": SETTLE_FRAMES / ts._fpsF()}

    # --- 4 靜止 10 秒的 tick ---
    ticksBefore = state["ticks"]
    for _ in range(600):          # 60 Hz × 10 s，模擬事件持續進來
        ts._tickF(root)
    idleTicks = state["ticks"] - ticksBefore
    report["checks"]["idle_ticks"] = {"value": idleTicks, "limit": 0,
                                      "pass": idleTicks == 0,
                                      "note": "600 次呼叫（10 秒 60Hz）"}

    # --- 5 烘焙 vs 即時 ---
    bake = ts.thBakeTentacleSpringF(root, args.start, args.end)
    worst = 0.0
    worstAt = None
    for frame in range(args.start, args.end + 1):
        for follower in state["followers"]:
            for axis, index in (("rotateX", 0), ("rotateY", 1), ("rotateZ", 2)):
                value = cmds.keyframe(follower, at=axis, q=True, eval=True,
                                      time=(frame, frame))[0]
                diff = abs(value - live[frame][follower][index])
                if diff > worst:
                    worst, worstAt = diff, (frame, follower, axis)
    report["checks"]["bake_vs_live"] = {"value": round(worst, 6), "limit": 0.1,
                                        "pass": worst < 0.1, "at": worstAt,
                                        "bake": {k: bake[k] for k in
                                                 ("ok", "start", "end",
                                                  "frames")}}

    # --- 6 移除乾淨度 ---
    cmds.currentTime(args.start)
    rootKeys = cmds.keyframe(root, at="rotateZ", q=True, timeChange=True)
    removed = ts.thRemoveTentacleSpringF(root)
    after = {
        "transforms": set(cmds.ls(type="transform")),
        "jobs": len(cmds.scriptJob(listJobs=True) or []),
        "attrs": sorted(cmds.listAttr(root, keyable=False, userDefined=True) or []),
    }
    leftovers = {
        "attrs": [a for a in after["attrs"] if a.startswith("spring")],
        "newTransforms": sorted(after["transforms"] - before["transforms"]),
        "dataNodes": cmds.ls("*_thSpring*") or [],
        "jobsDelta": after["jobs"] - before["jobs"],
        "rootKeys": rootKeys or [],
        "removed": removed,
    }
    leftoverRot = max(abs(v) for follower in ts.S.get(root, {}).get("followers", [])
                      or info["followers"]
                      for v in cmds.getAttr(follower + ".rotate")[0])
    leftovers["maxResidualRot"] = round(leftoverRot, 6)
    clean = (not leftovers["attrs"] and not leftovers["newTransforms"]
             and not leftovers["dataNodes"] and leftovers["jobsDelta"] == 0
             and leftovers["rootKeys"] and leftoverRot < 1e-4)
    report["checks"]["removal"] = {"value": leftovers, "pass": clean}

    report["ok"] = all(check["pass"] for check in report["checks"].values())
    print("MEASURE " + json.dumps(report, ensure_ascii=False, indent=1))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as handle:
            json.dump(report, handle, ensure_ascii=False, indent=1)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
