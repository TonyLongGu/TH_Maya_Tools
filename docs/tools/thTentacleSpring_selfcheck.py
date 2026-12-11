# -*- coding: utf-8 -*-
r"""觸手跟隨模擬：使用者自己驗狀態的工具（不需要我連進 Maya）。

用法（Maya 的 Script Editor，Python）：

    import runpy
    runpy.run_path(
        r'<repo>/docs/tools/thTentacleSpring_selfcheck.py',
        run_name='__main__')

它會印出：安裝狀態、驅動來源判定、每個控制器的 key 數與最大旋轉值、
以及一句結論（有動作來源／沒有動作來源）。

只想看目前的狀態，不要動場景。若要看「真的有動作會長怎樣」，另外在
Script Editor 跑一次（會加一段示範旋轉到鏈的最上層，可事後清除）：

    import runpy
    runpy.run_path(..., run_name='__main__') 之後
    # 或者直接看下面的 DEMO 片段

也可在 mayapy 跑（不會有 GUI，但仍然可以讀／寫場景）：
    mayapy docs\tools\thTentacleSpring_selfcheck.py --scene <檔案>
"""

import argparse
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CONTROLS = ["joint1_ctrl", "new_ctrl9", "new_ctrl8", "new_ctrl7", "new_ctrl6",
            "new_ctrl5", "new_ctrl4", "new_ctrl3", "new_ctrl2", "joint2_ctrl"]


def _keysF(cmds, node):
    count = int(cmds.keyframe(node, q=True, keyframeCount=True) or 0)
    worst = 0.0
    for axis in ("rotateX", "rotateY", "rotateZ"):
        for value in (cmds.keyframe(node, at=axis, q=True, valueChange=True) or []):
            worst = max(worst, abs(float(value)))
    curves = cmds.listConnections(node, type="animCurve") or []
    return count, round(worst, 2), len(curves)


def thSelfCheckF(ts=None, cmds=None):
    """回傳並印出診斷結果（dict）。"""
    if ts is None:
        import thRigToolsFiles.thTentacleSpring as ts
    if cmds is None:
        import maya.cmds as cmds

    out = {"scene": cmds.file(q=True, sn=True),
           "maya": cmds.about(version=True),
           "range": [cmds.playbackOptions(q=True, min=True),
                     cmds.playbackOptions(q=True, max=True)],
           "installed": ts.thGetInstalledTentacleSpringRootsF(),
           "controls": {}, "verdict": None}

    for node in CONTROLS:
        if cmds.objExists(node):
            count, worst, curves = _keysF(cmds, node)
            out["controls"][node] = {"keys": count, "maxRot": worst,
                                     "curves": curves}

    if out["installed"]:
        info = ts.thGetTentacleSpringInfoF(out["installed"][0]) or {}
        out["install"] = {k: info.get(k) for k in
                          ("root", "driver", "driverMode", "driverDetail",
                           "chain", "followers", "bake")}
        chain = info.get("chain") or []
    else:
        chain = [c for c in CONTROLS if cmds.objExists(c)]
        out["install"] = None

    if chain:
        try:
            resolved = ts.thResolveTentacleSpringDriverF(chain)
            out["resolve"] = resolved
        except Exception as exc:
            out["resolve"] = {"error": str(exc)}

    mode = (out.get("resolve") or {}).get("mode")
    if mode == "ancestor":
        out["verdict"] = "有動作來源：上層（%s）→ %d 節全部會被寫入" % (
            (out["resolve"].get("detail") or out["resolve"].get("driver")), len(chain))
    elif mode == "self":
        out["verdict"] = "有動作來源：第 1 節自己的 key → 寫後 %d 節" % (len(chain) - 1)
    else:
        out["verdict"] = ("沒有動作來源：這條鏈與其上層在播放範圍內都沒有旋轉，"
                          "工具不會寫任何 key（面板也會顯示同樣的結論）")

    print("=" * 66)
    print("場景：%s　Maya %s　範圍 %s" % (out["scene"], out["maya"], out["range"]))
    print("安裝：%s" % ("無" if not out["install"] else
                       "根 %s／mode %s／driver %s／followers %d" % (
                           out["install"]["root"], out["install"]["driverMode"],
                           out["install"]["driver"], len(out["install"]["followers"] or []))))
    print("-" * 66)
    print("%-14s %6s %10s %8s" % ("controller", "keys", "maxRot", "curves"))
    for node, data in out["controls"].items():
        print("%-14s %6d %10.2f %8d" % (node, data["keys"], data["maxRot"], data["curves"]))
    print("-" * 66)
    print("驅動判定：%s" % out["verdict"])
    print("=" * 66)
    return out


def thDemoF(ts=None, cmds=None, bake=True):
    """在鏈的最上層加一段示範旋轉（0／8／16／24／30 格），再安裝＋烘焙到動畫層。"""
    if ts is None:
        import thRigToolsFiles.thTentacleSpring as ts
    if cmds is None:
        import maya.cmds as cmds

    installed = ts.thGetInstalledTentacleSpringRootsF()
    chain = None
    if installed:
        chain = (ts.thGetTentacleSpringInfoF(installed[0]) or {}).get("chain")
    if not chain:
        chain = [c for c in CONTROLS if cmds.objExists(c)]
    if not chain:
        print("找不到控制器鏈")
        return None

    driver = chain[0]
    for _ in range(8):
        parents = cmds.listRelatives(driver, parent=True, fullPath=False) or []
        if not parents:
            break
        driver = parents[0]

    for frame, value in ((0, 0.0), (8, 30.0), (16, -25.0), (24, 15.0), (30, 0.0)):
        cmds.setKeyframe(driver, at="rotateY", t=frame, v=value)
    print("已在 %s 加上示範旋轉（0／8／16／24／30 格）" % driver)

    info = ts.thAddTentacleSpringF(chain[0], controls=chain)
    print("重新安裝：mode=%s driver=%s followers=%d"
          % (info["driverMode"], info["driver"], len(info["followers"])))
    if bake:
        result = ts.thBakeTentacleSpringF(chain[0], 0, 30, layer=True)
        print("烘焙：%s" % ({k: result.get(k) for k in ("ok", "frames", "reason")}))
    print("清除示範：ts.thClearTentacleSpringBakeF('%s')；"
          "示範 key 在 %s 的 rotateY" % (chain[0], driver))
    return info


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", default=None)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    if args.scene:
        import maya.standalone
        maya.standalone.initialize(name="python")
        import maya.cmds as cmds
        cmds.file(args.scene, open=True, force=True)
        sys.path.insert(0, os.path.join(REPO_ROOT, "ThRigTools"))
    thSelfCheckF()
    if args.demo:
        thDemoF()


if __name__ == "__main__":
    main()
