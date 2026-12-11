# -*- coding: utf-8 -*-
r"""檢查一個「已烘焙」的觸手場景：每節控制器是否真的有動畫。

用法（mayapy）：

    mayapy docs\tools\thTentacleSpring_verify_scene.py --scene <場景.ma> [--json out.json]

預設檢查 joint1_ctrl → new_ctrl9 … → joint2_ctrl 這條 10 節鏈，逐節輸出
key 數、最大旋轉量（度）、最大世界位移、以及全場最大彎角；有任何一節
key 數 0 或最大旋轉量 < 0.5 度就算失敗（exit 1）。
"""
import argparse
import json
import math
import sys

import maya.standalone

maya.standalone.initialize(name="python")
from maya import cmds  # noqa: E402

DEFAULT_CONTROLS = ["joint1_ctrl", "new_ctrl9", "new_ctrl8", "new_ctrl7",
                    "new_ctrl6", "new_ctrl5", "new_ctrl4", "new_ctrl3",
                    "new_ctrl2", "joint2_ctrl"]


def _segmentBendDegF(points):
    worst = 0.0
    for index in range(1, len(points) - 1):
        first = [points[index][k] - points[index - 1][k] for k in range(3)]
        second = [points[index + 1][k] - points[index][k] for k in range(3)]
        lenFirst = math.sqrt(sum(v * v for v in first))
        lenSecond = math.sqrt(sum(v * v for v in second))
        if lenFirst < 1e-9 or lenSecond < 1e-9:
            continue
        dot = sum(first[k] * second[k] for k in range(3)) / (lenFirst * lenSecond)
        worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, dot)))))
    return worst


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", required=True)
    parser.add_argument("--controls", default=None,
                        help="逗號分隔；預設 joint1_ctrl → joint2_ctrl 的 10 節")
    parser.add_argument("--start", type=int, default=None)
    parser.add_argument("--end", type=int, default=None)
    parser.add_argument("--tolerance", type=float, default=0.5,
                        help="每節最小旋轉量（度），預設 0.5")
    parser.add_argument("--json", default=None)
    args = parser.parse_args()

    cmds.file(args.scene, open=True, force=True)
    controls = ([c.strip() for c in args.controls.split(",") if c.strip()]
                if args.controls else list(DEFAULT_CONTROLS))
    start = args.start if args.start is not None else int(cmds.playbackOptions(q=True, min=True))
    end = args.end if args.end is not None else int(cmds.playbackOptions(q=True, max=True))

    missing = [c for c in controls if not cmds.objExists(c)]
    report = {"scene": cmds.file(q=True, sn=True),
              "maya": cmds.about(version=True),
              "range": [start, end],
              "missing": missing,
              "controls": {},
              "maxBendDeg": 0.0}
    if missing:
        report["status"] = "FAIL"
        _dump(report, args.json)
        return 1

    startPos = {c: cmds.xform(c, q=True, ws=True, t=True) for c in controls}
    for ctrl in controls:
        report["controls"][ctrl] = {"keys": int(cmds.keyframe(ctrl, q=True, keyframeCount=True) or 0),
                                    "maxRotDeg": 0.0, "maxMove": 0.0}

    for frame in range(start, end + 1):
        cmds.currentTime(frame)
        for ctrl in controls:
            rot = cmds.getAttr(ctrl + ".rotate")[0]
            entry = report["controls"][ctrl]
            entry["maxRotDeg"] = max(entry["maxRotDeg"], max(abs(v) for v in rot))
            point = cmds.xform(ctrl, q=True, ws=True, t=True)
            entry["maxMove"] = max(entry["maxMove"],
                                   math.dist(point, startPos[ctrl]))
        points = [cmds.xform(c, q=True, ws=True, t=True) for c in controls]
        report["maxBendDeg"] = max(report["maxBendDeg"],
                                   _segmentBendDegF(points))

    for ctrl, entry in report["controls"].items():
        entry["maxRotDeg"] = round(entry["maxRotDeg"], 3)
        entry["maxMove"] = round(entry["maxMove"], 3)
    report["maxBendDeg"] = round(report["maxBendDeg"], 3)

    followers = [c for c in controls[1:]]
    dead = [c for c in followers
            if report["controls"][c]["keys"] == 0
            or report["controls"][c]["maxRotDeg"] < args.tolerance]
    report["deadControls"] = dead
    report["status"] = "PASS" if not dead else "FAIL"
    _dump(report, args.json)
    return 0 if report["status"] == "PASS" else 1


def _dump(report, path):
    text = json.dumps(report, ensure_ascii=False, indent=1)
    print(text)
    if path:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)


if __name__ == "__main__":
    sys.exit(main())
