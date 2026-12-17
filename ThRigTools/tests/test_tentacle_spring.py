# -*- coding:utf-8 -*-
"""觸手跟隨模擬（thTentacleSpring）行為測試。

測試資料自行建一條 10 節 FK 鏈，結構與測試場景相同：
控制器 → 子關節 FP → grp1 → grp2 → grp3 → 下一個控制器。
"""
import math
import os
import unittest

import maya.cmds as cmds

import thRigToolsFiles.thTentacleSpring as ts

FPS = 24.0
COUNT = 10
SPACING = 2.0


def _guiOnlySkipF(test, reason):
    """GUI（非 batch）下跳過這個測試；mayapy／batch 的行為完全不變。

    2027.1 mayapy 壞掉時，改在主人開著的 GUI 裡用 run_in_maya.py 跑；
    下面 2 項的斷言依賴 batch 的乾淨 scriptJob 數與即時評估狀態，GUI 下不成立。
    `THRIG_RUN_GUI_UNFRIENDLY=1`（run_in_maya.py 的 --include-gui-unfriendly）
    會強制不跳過，方便除錯。
    """
    if cmds.about(batch=True):
        return
    if os.environ.get('THRIG_RUN_GUI_UNFRIENDLY') == '1':
        return
    test.skipTest('GUI 模式不適用（mayapy／batch 才會跑）：' + reason)


def _buildChainF(prefix="tsc"):
    root = None
    controls = []
    previousJoint = None
    for index in range(COUNT):
        name = "%s_ctrl%d" % (prefix, index)
        ctrl = cmds.circle(n=name, ch=False)[0]
        grp1 = cmds.createNode("transform", n=name + "_grp1")
        grp2 = cmds.createNode("transform", n=name + "_grp2", p=grp1)
        grp3 = cmds.createNode("transform", n=name + "_grp3", p=grp2)
        cmds.parent(ctrl, grp3, relative=True)
        cmds.setAttr(grp1 + ".translateZ", 8.0 if index == 0 else -SPACING)
        if previousJoint is not None:
            cmds.parent(grp1, previousJoint, relative=True)
        previousJoint = cmds.createNode("joint", n=name + "_FP_joint1", p=ctrl)
        if index == 0:
            root = ctrl
        controls.append(ctrl)
    return root, controls


def _sceneF(test):
    cmds.file(new=True, force=True)
    cmds.playbackOptions(min=1, max=40)
    root, controls = _buildChainF()
    test.addCleanup(cmds.file, new=True, force=True)
    return root, controls


def _animateF(root):
    """兩次快擺再回正；用 local rotateY 折鏈（鏈沿 -Z）。"""
    for frame, value in ((1, 0.0), (4, 22.0), (8, -22.0), (12, 15.0),
                         (16, 0.0), (40, 0.0)):
        cmds.setKeyframe(root, at="rotateY", t=frame, v=value)


def _sectionBendF(controls):
    points = [cmds.xform(c, q=True, ws=True, t=True) for c in controls]
    worst = 0.0
    for index in range(1, len(points) - 1):
        first = [points[index][k] - points[index - 1][k] for k in range(3)]
        second = [points[index + 1][k] - points[index][k] for k in range(3)]
        lenA = math.sqrt(sum(v * v for v in first))
        lenB = math.sqrt(sum(v * v for v in second))
        dot = sum(first[k] * second[k] for k in range(3)) / (lenA * lenB)
        worst = max(worst, math.degrees(math.acos(max(-1.0, min(1.0, dot)))))
    return worst


def _tipLagF(root, state):
    from maya.api import OpenMaya as om2
    matrix = om2.MMatrix(cmds.xform(root, q=True, ws=True, m=True))
    quat = om2.MTransformationMatrix(matrix).rotation(asQuaternion=True)
    index = len(state["followers"]) - 1
    point = state["restPos"][index].rotateBy(quat)
    rigid = [point.x + matrix[12], point.y + matrix[13], point.z + matrix[14]]
    tip = cmds.xform(state["followers"][-1], q=True, ws=True, t=True)
    return math.dist(tip, rigid)


def _runLiveF(root, start=1, end=40):
    """手動推進即時路徑（batch 沒有事件迴圈），順便記下每格 rotate。"""
    state = ts.S[root]
    cmds.currentTime(start)
    ts._resetSimF(root)
    state["lastFrame"] = float(start)
    data = {}
    for frame in range(start, end + 1):
        if frame != start:
            cmds.currentTime(frame)
        ts._tickF(root)
        data[frame] = {c: [float(v) for v in cmds.getAttr(c + ".rotate")[0]]
                       for c in state["followers"]}
    return data


def _localDeltaDegF(node):
    """相對安裝時靜止姿態的局部旋轉角（度）。"""
    from maya.api import OpenMaya as om2
    meta = ts._readMetaF(ts._dataNodeF(ts.S and next(iter(ts.S))))
    rest = meta["rest"]["localRot"][node]
    current = cmds.getAttr(node + ".rotate")[0]
    restQuat = om2.MEulerRotation(*[math.radians(v) for v in rest]).asQuaternion()
    curQuat = om2.MEulerRotation(*[math.radians(v) for v in current]).asQuaternion()
    delta = restQuat.inverse() * curQuat
    return math.degrees(2.0 * math.acos(max(-1.0, min(1.0, abs(delta.w)))))


class TestTentacleSpring(unittest.TestCase):

    def test_chain_detection(self):
        root, controls = _sceneF(self)
        chain = ts.thGetTentacleSpringChainF(root)
        self.assertEqual(chain, controls)
        self.assertEqual(len(chain), COUNT)

    def test_install_attrs_and_defaults(self):
        root, _ = _sceneF(self)
        info = ts.thAddTentacleSpringF(root)
        self.assertTrue(info["ok"])
        self.assertEqual(len(info["followers"]), COUNT - 1)
        for name in ("springEnabled", "springStiffness", "springDamping",
                     "springGain", "springTipWeight", "springMaxAngle",
                     "springAxisMode"):
            self.assertTrue(cmds.attributeQuery(name, n=root, ex=True), name)
        self.assertAlmostEqual(cmds.getAttr(root + ".springStiffness"), 0.5)
        self.assertAlmostEqual(cmds.getAttr(root + ".springGain"), 0.15)
        self.assertAlmostEqual(cmds.getAttr(root + ".springTipWeight"), 0.85)
        self.assertAlmostEqual(cmds.getAttr(root + ".springMaxAngle"), 45.0)
        self.assertEqual(cmds.getAttr(root + ".springEnabled"), 1)
        self.assertIsNotNone(ts.thGetTentacleSpringInfoF(root))

    def test_install_is_idempotent(self):
        root, _ = _sceneF(self)
        before = set(cmds.ls(type="transform"))
        ts.thAddTentacleSpringF(root)
        first = ts.thGetTentacleSpringInfoF(root)
        ts.thAddTentacleSpringF(root)
        second = ts.thGetTentacleSpringInfoF(root)
        self.assertEqual(first["dataNode"], second["dataNode"])
        self.assertEqual(set(cmds.ls(type="transform")), before)
        attrs = [a for a in cmds.listAttr(root, userDefined=True) or []
                 if a.startswith("spring")]
        self.assertEqual(len(attrs), len(set(attrs)))

    def test_simulation_bends_and_lags(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        state = ts.S[root]
        cmds.currentTime(1)
        ts._resetSimF(root)
        state["lastFrame"] = 1.0
        maxBend = 0.0
        maxLag = 0.0
        for frame in range(2, 41):
            cmds.currentTime(frame)
            ts._tickF(root)
            maxBend = max(maxBend, _sectionBendF(controls))
            maxLag = max(maxLag, _tipLagF(root, state))
        self.assertGreater(maxBend, 5.0)
        self.assertGreater(maxLag, 0.5)

    def test_settles_within_two_seconds(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        state = ts.S[root]
        cmds.currentTime(1)
        ts._resetSimF(root)
        state["lastFrame"] = 1.0
        for frame in range(2, 17):
            cmds.currentTime(frame)
            ts._tickF(root)
        cmds.currentTime(16)
        for _ in range(int(FPS * 2)):
            ts._stepF(root, 1.0 / FPS)
        self.assertLess(_sectionBendF(ts.S[root]["followers"]), 0.1)
        self.assertLess(_tipLagF(root, ts.S[root]), 0.01)

    def test_no_ticks_when_idle(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        state = ts.S[root]
        cmds.currentTime(10)
        ts._resetSimF(root)
        state["lastFrame"] = 10.0
        for _ in range(50):
            ts._tickF(root)
        ticks = state["ticks"]
        for _ in range(600):
            ts._tickF(root)
        self.assertEqual(state["ticks"], ticks)

    def test_bake_matches_live(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        live = _runLiveF(root, 1, 40)
        result = ts.thBakeTentacleSpringF(root, 1, 40)
        self.assertTrue(result["ok"], result)
        worst = 0.0
        for frame in range(1, 41):
            for follower in live[frame]:
                for axis, index in (("rotateX", 0), ("rotateY", 1),
                                    ("rotateZ", 2)):
                    value = cmds.keyframe(follower, at=axis, q=True, eval=True,
                                          time=(frame, frame))[0]
                    worst = max(worst, abs(value - live[frame][follower][index]))
        self.assertLess(worst, 0.1)

    def test_bake_refuses_existing_keys(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        follower = ts.S[root]["followers"][2]
        cmds.setKeyframe(follower, at="rotateY", t=10, v=3.0)
        result = ts.thBakeTentacleSpringF(root, 1, 40)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "existing_keys")
        self.assertIsNotNone(cmds.keyframe(follower, at="rotateY", q=True,
                                           timeChange=True))

    def test_bake_to_anim_layer_keeps_base(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        follower = ts.S[root]["followers"][2]
        cmds.setKeyframe(follower, at="rotateY", t=40, v=7.0)
        result = ts.thBakeTentacleSpringF(root, 1, 40, layer=True)
        self.assertTrue(result["ok"], result)
        self.assertIn(result["layer"], cmds.ls(type="animLayer"))
        # 動畫層存在時，keyframe 查詢會含層內 key；用 mute 驗 Base 還在
        cmds.animLayer(result["layer"], edit=True, mute=True)
        cmds.currentTime(40)
        self.assertAlmostEqual(cmds.getAttr(follower + ".rotateY"), 7.0)
        cmds.animLayer(result["layer"], edit=True, mute=False)
        cleared = ts.thClearTentacleSpringBakeF(root)
        self.assertTrue(cleared["cleared"])
        self.assertNotIn(result["layer"], cmds.ls(type="animLayer"))
        self.assertEqual(cmds.keyframe(follower, at="rotateY", q=True,
                                       timeChange=True), [40.0])
        self.assertEqual(ts.thGetTentacleSpringInfoF(root)["bake"], {})

    def test_clear_restores_previous_values(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        follower = ts.S[root]["followers"][4]
        cmds.setAttr(follower + ".rotateY", 4.0)
        ts.thBakeTentacleSpringF(root, 1, 20)
        self.assertIsNotNone(cmds.keyframe(follower, at="rotateY", q=True,
                                           timeChange=True))
        ts.thClearTentacleSpringBakeF(root)
        self.assertIsNone(cmds.keyframe(follower, at="rotateY", q=True,
                                        timeChange=True))
        self.assertAlmostEqual(cmds.getAttr(follower + ".rotateY"), 4.0,
                               places=5)

    def test_axis_mode_limits_rotation(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root, springAxisMode=1)  # 只留 x
        self.assertEqual(cmds.getAttr(root + ".springAxisMode"), 1)
        _animateF(root)
        _runLiveF(root, 1, 16)
        # 鏈沿 -Z、折鏈繞 Y；只留 x 時不該折
        self.assertLess(_sectionBendF(ts.S[root]["followers"]), 0.5)

    def test_max_angle_clamps_section(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root, springMaxAngle=6.0)
        _animateF(root)
        _runLiveF(root, 1, 16)
        self.assertLessEqual(_sectionBendF(controls), 6.5)

    def test_gain_increases_lag(self):
        lags = []
        for gain in (0.03, 0.12):
            root, _ = _sceneF(self)
            ts.thAddTentacleSpringF(root, springGain=gain)
            for frame, value in ((1, 0.0), (9, 10.0), (17, -10.0),
                                 (25, 0.0), (40, 0.0)):
                cmds.setKeyframe(root, at="rotateY", t=frame, v=value)
            _runLiveF(root, 1, 26)
            lags.append(_tipLagF(root, ts.S[root]))
            cmds.file(new=True, force=True)
        self.assertGreater(lags[1], lags[0])

    def test_disable_returns_to_rest(self):
        _guiOnlySkipF(
            self,
            'GUI 的即時評估／播放狀態會讓 disable 後的彎曲量殘留'
            '（實測約 10.4°，batch 下 < 0.1°）')
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        _runLiveF(root, 1, 8)
        self.assertGreater(_sectionBendF(ts.S[root]["followers"]), 1.0)
        ts.thSetTentacleSpringEnabledF(root, False)
        self.assertLess(_sectionBendF(ts.S[root]["followers"]), 0.1)
        self.assertEqual(cmds.getAttr(root + ".springEnabled"), 0)

    def test_remove_is_clean(self):
        _guiOnlySkipF(
            self,
            'GUI 內建 scriptJob 會讓 cmds.scriptJob(listJobs=True) 的總數'
            '對不上（實測 271 vs 276）')
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        rootKeys = cmds.keyframe(root, at="rotateY", q=True, timeChange=True)
        ts.thBakeTentacleSpringF(root, 1, 40)
        transforms = set(cmds.ls(type="transform"))
        jobs = len(cmds.scriptJob(listJobs=True) or [])
        result = ts.thRemoveTentacleSpringF(root)
        self.assertTrue(result["removed"])
        self.assertEqual(set(cmds.ls(type="transform")), transforms)
        self.assertEqual(len(cmds.scriptJob(listJobs=True) or []), jobs)
        self.assertFalse(cmds.attributeQuery("springGain", n=root, ex=True))
        self.assertIsNone(ts.thGetTentacleSpringInfoF(root))
        self.assertEqual(cmds.keyframe(root, at="rotateY", q=True,
                                       timeChange=True), rootKeys)
        for follower in controls[1:]:
            self.assertIsNone(cmds.keyframe(follower, at="rotateX", q=True,
                                            timeChange=True))
            self.assertAlmostEqual(cmds.getAttr(follower + ".rotateY"), 0.0)
        self.assertNotIn(root, ts.S)

    def test_reset_recaptures_rest(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        cmds.setAttr(controls[3] + ".rotateY", 15.0)
        ts.thResetTentacleSpringF(root)
        _animateF(root)
        state = ts.S[root]
        cmds.currentTime(1)
        ts._resetSimF(root)
        state["lastFrame"] = 1.0
        cmds.currentTime(2)
        ts._tickF(root)
        # 新靜止姿態含 15 度，資訊要反映在 rest localRot
        info = ts.thGetTentacleSpringInfoF(root)
        self.assertTrue(info["attrs"]["springEnabled"])
        meta = ts._readMetaF(info["dataNode"])
        self.assertAlmostEqual(meta["rest"]["localRot"][controls[3]][1], 15.0)

    def test_distal_controls_animate(self):
        """末端幾節也要動：偏移量上限若固定成段長，末端會全部頂到上限而不轉。"""
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        data = _runLiveF(root, 1, 16)
        start = data[1]
        worst = {}
        for ctrl in controls[1:]:
            worst[ctrl] = max(max(abs(frame[ctrl][k] - start[ctrl][k])
                                  for k in range(3))
                              for frame in data.values())
        for ctrl in controls[-3:]:
            self.assertGreater(worst[ctrl], 1.0,
                               "%s 幾乎沒動：%.3f 度" % (ctrl, worst[ctrl]))
        self.assertGreater(min(worst.values()), 0.2)

    def test_tip_lag_survives_without_clamp(self):
        """參考腳本沒有偏移夾制；有夾制時末端落後會被壓成 1.6 左右。"""
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        _runLiveF(root, 1, 16)
        self.assertGreater(_tipLagF(root, ts.S[root]), 3.0)

    def test_bake_accepts_any_chain_member(self):
        """指定鏈上任何一節都可以，會自動對到真正的根。"""
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        info = ts.thBakeTentacleSpringF(controls[-1], 1, 12)
        self.assertTrue(info["ok"], info)
        self.assertEqual(info["root"], root)

    def test_remove_accepts_any_chain_member(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        info = ts.thRemoveTentacleSpringF(controls[3])
        self.assertTrue(info["removed"])
        self.assertEqual(info["root"], root)
        self.assertFalse(cmds.attributeQuery("springEnabled", n=root, ex=True))

    def test_error_message_names_installed_root(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        other = cmds.circle(n="tsc_other_ctrl", ch=False)[0]
        with self.assertRaises(RuntimeError) as ctx:
            ts.thBakeTentacleSpringF(other, 1, 12)
        self.assertIn(root, str(ctx.exception))
        self.assertIn("目前安裝的根", str(ctx.exception))

    def test_validate_chain_helper(self):
        root, controls = _sceneF(self)
        self.assertEqual(ts.thValidateTentacleSpringChainF(controls), [])
        bad = ts.thValidateTentacleSpringChainF([controls[2], controls[0]])
        self.assertTrue(bad)
        self.assertTrue(ts.thValidateTentacleSpringChainF(["no_such_ctrl"]))

    def test_auto_driver_falls_back_to_animated_parent(self):
        """第一個控制器沒動作、上層有動作時，自動改用上層驅動，整份選取都入列。"""
        root, controls = _sceneF(self)
        top = root
        for _ in range(8):
            parents = cmds.listRelatives(top, parent=True, fullPath=False) or []
            if not parents:
                break
            top = parents[0]
        cmds.setKeyframe(top, at="rotateY", t=1, v=0.0)
        cmds.setKeyframe(top, at="rotateY", t=8, v=20.0)
        info = ts.thAddTentacleSpringF(controls=controls)
        # 工單規格：驅動源＝第 1 節的 parent（世界矩陣有變化），N 節全部寫入
        parent = (cmds.listRelatives(controls[0], parent=True, fullPath=False) or [None])[0]
        self.assertEqual(info["driver"], parent)
        self.assertEqual(info["driverMode"], "ancestor")
        self.assertEqual(info["followers"], controls)
        result = ts.thBakeTentacleSpringF(root, 1, 8)
        self.assertTrue(result["ok"], result)
        for ctrl in controls:
            self.assertGreater(int(cmds.keyframe(ctrl, q=True, keyframeCount=True) or 0),
                               0, ctrl)

    def test_attributes_stay_on_first_control(self):
        root, controls = _sceneF(self)
        top = root
        for _ in range(8):
            parents = cmds.listRelatives(top, parent=True, fullPath=False) or []
            if not parents:
                break
            top = parents[0]
        cmds.setKeyframe(top, at="rotateY", t=1, v=0.0)
        cmds.setKeyframe(top, at="rotateY", t=8, v=20.0)
        ts.thAddTentacleSpringF(controls=controls)
        self.assertTrue(cmds.attributeQuery("springEnabled", n=root, ex=True))
        self.assertFalse(cmds.attributeQuery("springEnabled", n=top, ex=True))

    def test_ancestor_drive_writes_all_sections(self):
        """上層有動作 → 選取的 N 節全部寫入。"""
        root, controls = _sceneF(self)
        top = root
        for _ in range(8):
            parents = cmds.listRelatives(top, parent=True, fullPath=False) or []
            if not parents:
                break
            top = parents[0]
        cmds.setKeyframe(top, at="rotateY", t=1, v=0.0)
        cmds.setKeyframe(top, at="rotateY", t=8, v=20.0)
        cmds.setKeyframe(top, at="rotateY", t=16, v=0.0)
        info = ts.thAddTentacleSpringF(controls=controls)
        self.assertEqual(info["driverMode"], "ancestor")
        self.assertEqual(info["followers"], controls)
        result = ts.thBakeTentacleSpringF(root, 1, 16)
        self.assertTrue(result["ok"], result)
        for ctrl in controls:
            self.assertGreater(int(cmds.keyframe(ctrl, q=True, keyframeCount=True) or 0),
                               0, ctrl)

    def test_self_drive_keeps_first_section_keys(self):
        """只有第 1 節自己有動作 → 只寫後 N-1 節，第 1 節的 key 逐格不變。"""
        root, controls = _sceneF(self)
        for frame, value in ((1, 0.0), (8, 25.0), (16, 0.0)):
            cmds.setKeyframe(controls[0], at="rotateY", t=frame, v=value)
        keysBefore = list(zip(cmds.keyframe(controls[0], at="rotateY", q=True,
                                            timeChange=True) or [],
                              cmds.keyframe(controls[0], at="rotateY", q=True,
                                            valueChange=True) or []))
        info = ts.thAddTentacleSpringF(controls=controls)
        self.assertEqual(info["driverMode"], "self")
        self.assertEqual(info["followers"], controls[1:])
        result = ts.thBakeTentacleSpringF(info["root"], 1, 16)
        self.assertTrue(result["ok"], result)
        keysAfter = list(zip(cmds.keyframe(controls[0], at="rotateY", q=True,
                                           timeChange=True) or [],
                             cmds.keyframe(controls[0], at="rotateY", q=True,
                                           valueChange=True) or []))
        self.assertEqual(len(keysAfter), len(keysBefore))
        for (t1, v1), (t2, v2) in zip(keysBefore, keysAfter):
            self.assertAlmostEqual(t1, t2, places=5)
            self.assertAlmostEqual(v1, v2, places=5)
        for ctrl in controls[1:]:
            self.assertGreater(int(cmds.keyframe(ctrl, q=True, keyframeCount=True) or 0),
                               0, ctrl)

    def test_static_chain_writes_nothing(self):
        """全靜止 → 拒絕烘焙、不寫任何 key。"""
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(controls=controls)
        result = ts.thBakeTentacleSpringF(root, 1, 12)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["reason"], "driver_static")
        for ctrl in controls:
            self.assertEqual(int(cmds.keyframe(ctrl, q=True, keyframeCount=True) or 0),
                             0, ctrl)

    def test_parent_without_keys_still_counts_as_ancestor_drive(self):
        """上層 grp 沒有 key、沒有連線，只被更上層帶動 → 仍判定為上層驅動。"""
        root, controls = _sceneF(self)
        parent = (cmds.listRelatives(root, parent=True, fullPath=False) or [None])[0]
        self.assertTrue(parent)
        # 確認 parent 真的沒有 key / 沒有動畫曲線
        self.assertEqual(int(cmds.keyframe(parent, q=True, keyframeCount=True) or 0), 0)
        self.assertFalse(ts._hasOwnAnimationF(parent))
        top = parent
        for _ in range(8):
            parents = cmds.listRelatives(top, parent=True, fullPath=False) or []
            if not parents:
                break
            top = parents[0]
        for frame, value in ((1, 0.0), (8, 20.0)):
            cmds.setKeyframe(top, at="rotateY", t=frame, v=value)
        info = ts.thAddTentacleSpringF(controls=controls)
        self.assertEqual(info["driverMode"], "ancestor")
        self.assertEqual(info["driver"], parent)

    def test_static_chain_stays_inert(self):
        """沒有動作來源時：引擎 inert、tick 不寫任何旋轉（避免暫態假動作）。"""
        root, controls = _sceneF(self)
        info = ts.thAddTentacleSpringF(controls=controls)
        self.assertEqual(info["driverMode"], "none")
        state = ts.S[root]
        self.assertTrue(state.get("inert"))
        ts._resetSimF(root)
        for frame in range(1, 20):
            cmds.currentTime(frame)
            ts._stepF(root, 1.0 / FPS)
        self.assertEqual(state["ticks"], 0)
        for ctrl in controls:
            rot = cmds.getAttr(ctrl + ".rotate")[0]
            self.assertEqual([round(v, 6) for v in rot], [0.0, 0.0, 0.0], ctrl)

    def test_driver_resolution_does_not_move_timeline(self):
        """判定驅動源不得撥時間軸（以前 UI 一開就看到模型被快轉）。"""
        root, controls = _sceneF(self)
        _animateF(root)
        cmds.currentTime(7)
        ts.thResolveTentacleSpringDriverF(controls)
        self.assertEqual(cmds.currentTime(q=True), 7)
        ts.thCheckTentacleSpringDriverF(root, 1, 20)
        self.assertEqual(cmds.currentTime(q=True), 7)
        ts.thAddTentacleSpringF(root)
        cmds.currentTime(5)
        ts.thGetTentacleSpringInfoF(root)
        self.assertEqual(cmds.currentTime(q=True), 5)

    def test_duplicate_rig_names_are_disambiguated(self):
        """場景有兩份同名 rig 時：短名要明確報錯，完整路徑要能只裝在指定的那一份。"""
        root, controls = _sceneF(self)
        top = root
        for _ in range(8):
            parents = cmds.listRelatives(top, parent=True, fullPath=True) or []
            if not parents:
                break
            top = parents[0]
        for frame, value in ((1, 0.0), (8, 20.0)):
            cmds.setKeyframe(top, at="rotateY", t=frame, v=value)
        copyTop = cmds.duplicate(top, renameChildren=False)[0]
        for frame, value in ((1, 0.0), (8, 20.0)):
            cmds.setKeyframe(copyTop, at="rotateY", t=frame, v=value)

        # 短名有兩個候選 → 必須丟出可讀的錯誤，不能亂挑一個
        with self.assertRaises(ValueError) as ctx:
            ts.thResolveTentacleSpringDriverF([controls[0].rsplit("|", 1)[-1]])
        self.assertIn("名稱重複", str(ctx.exception))

        # 用完整路徑安裝 → 只有複本那一份有屬性
        copyRoots = [p for p in cmds.ls("*|%s" % controls[0], long=True)
                     if p.lstrip("|").startswith(copyTop.lstrip("|").split("|")[0] + "|")]
        self.assertTrue(copyRoots)
        chain = ts.thGetTentacleSpringChainF(copyRoots[0])
        info = ts.thAddTentacleSpringF(controls=chain)
        self.assertEqual(len(info["chain"]), len(chain))
        self.assertTrue(cmds.attributeQuery("springEnabled", n=chain[0], ex=True))
        original = [p for p in cmds.ls("*|%s" % controls[0], long=True)
                    if p not in chain]
        for node in original:
            self.assertFalse(cmds.attributeQuery("springEnabled", n=node, ex=True))

    def test_remove_all_installs(self):
        """「移除全部」：一次拆光場景裡所有安裝，空場景再跑一次也不報錯。"""
        root, _controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        self.assertEqual(ts.thGetInstalledTentacleSpringRootsF(), [root])
        result = ts.thRemoveAllTentacleSpringsF()
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["count"], 1, result)
        self.assertEqual(result["removed"][0]["attrs"], 8, result)
        self.assertEqual(result["remaining"], [])
        self.assertEqual(ts.thGetInstalledTentacleSpringRootsF(), [])
        self.assertFalse(cmds.attributeQuery("springEnabled", n=root, ex=True))
        self.assertEqual(cmds.ls("*_thSpring*", type="network") or [], [])
        again = ts.thRemoveAllTentacleSpringsF()
        self.assertTrue(again["ok"])
        self.assertEqual(again["count"], 0)
        self.assertEqual(again["failed"], [])

    def test_bake_refuses_static_driver(self):
        """根沒有旋轉就不該烘出空白曲線（第一節的起步暫態不算動作）。"""
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        result = ts.thBakeTentacleSpringF(root, 1, 12)
        self.assertFalse(result["ok"], result)
        self.assertEqual(result["reason"], "driver_static")
        self.assertIn("沒有動作", result["message"])

    def test_driver_check_reports_rotation(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        info = ts.thCheckTentacleSpringDriverF(root, 1, 16)
        self.assertTrue(info["drives"], info)
        self.assertGreater(info["rotationDeg"], 5.0)

    def test_driver_check_names_animated_ancestor(self):
        """動畫打在根的上層時，要指出那個上層節點。"""
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        groups = cmds.listRelatives(root, parent=True, fullPath=False) or []
        self.assertTrue(groups)
        top = groups[0]
        for _ in range(3):
            parents = cmds.listRelatives(top, parent=True, fullPath=False) or []
            if not parents:
                break
            top = parents[0]
        cmds.setKeyframe(top, at="rotateY", t=1, v=0.0)
        cmds.setKeyframe(top, at="rotateY", t=8, v=20.0)
        info = ts.thCheckTentacleSpringDriverF(root, 1, 8)
        self.assertIn(top, info["animatedAncestors"])

    def test_selected_root_when_omitted(self):
        root, _ = _sceneF(self)
        cmds.select(root, replace=True)
        info = ts.thAddTentacleSpringF()
        self.assertEqual(info["root"], root)

    def test_explicit_control_list(self):
        root, controls = _sceneF(self)
        info = ts.thAddTentacleSpringF(controls=list(controls))
        self.assertEqual(info["chain"], controls)
        self.assertEqual(info["followers"], controls[1:])
        self.assertEqual(info["warnings"],
                         [w for w in info["warnings"]
                          if "Qt" in w or "沒有動作" in w])

    def test_explicit_list_supplies_root(self):
        root, controls = _sceneF(self)
        cmds.select(clear=True)
        info = ts.thAddTentacleSpringF(controls=list(controls))
        self.assertEqual(info["root"], root)
        self.assertEqual(info["chain"], controls)

    def test_explicit_list_warns_on_wrong_order(self):
        root, controls = _sceneF(self)
        info = ts.thAddTentacleSpringF(root, controls=[controls[3], controls[1]])
        joined = " ".join(info["warnings"])
        self.assertIn("不是第", joined)
        self.assertIn("上層", joined)

    def test_explicit_list_warns_on_duplicates(self):
        root, controls = _sceneF(self)
        info = ts.thAddTentacleSpringF(
            root, controls=[controls[0], controls[1], controls[1], controls[2]])
        self.assertEqual(info["chain"], controls[:3])
        self.assertTrue([w for w in info["warnings"] if "重複" in w])

    # ---------------------------------------------------- v1.2.2 防暴衝

    def test_max_speed_limits_single_frame_twist(self):
        """急速折鏈時，任何一節的單格旋轉不得超過 springMaxSpeed / fps。"""
        from maya.api import OpenMaya as om2
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root, springMaxSpeed=480.0)
        for frame, value in ((1, 0.0), (2, 180.0), (3, 0.0), (10, 0.0)):
            cmds.setKeyframe(root, at="rotateY", t=frame, v=value)
        state = ts.S[root]
        cmds.currentTime(1)
        ts._resetSimF(root)
        state["lastFrame"] = 1.0
        previous = {}
        worst = 0.0
        for frame in range(1, 11):
            if frame != 1:
                cmds.currentTime(frame)
            ts._tickF(root)
            for follower in state["followers"]:
                euler = cmds.getAttr(follower + ".rotate")[0]
                quat = om2.MEulerRotation(*[math.radians(v) for v in euler]).asQuaternion()
                if follower in previous:
                    dot = abs(previous[follower].x * quat.x
                              + previous[follower].y * quat.y
                              + previous[follower].z * quat.z
                              + previous[follower].w * quat.w)
                    worst = max(worst, math.degrees(
                        2.0 * math.acos(min(1.0, dot))))
                previous[follower] = quat
        limit = 480.0 / FPS
        self.assertLessEqual(worst, limit + 1.0,
                             "單格 %.1f 度超過上限 %.1f 度" % (worst, limit))

    def test_unwrap_series_keeps_pose_continuous(self):
        series = [(1, [179.0, 0.0, 0.0]), (2, [-179.0, 0.0, 0.0]),
                  (3, [170.0, 0.0, 0.0])]
        unwrapped = ts._unwrapSeriesF(series)
        self.assertAlmostEqual(unwrapped[1][1][0], 181.0)
        self.assertAlmostEqual(unwrapped[2][1][0], 170.0)

    def test_baked_keys_are_continuous(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root, springMaxSpeed=720.0)
        _animateF(root)
        ts.thBakeTentacleSpringF(root, 1, 40)
        follower = ts.S[root]["followers"][-1]
        times = cmds.keyframe(follower, at="rotateY", q=True, timeChange=True)
        values = cmds.keyframe(follower, at="rotateY", q=True, valueChange=True)
        worst = 0.0
        for index in range(1, len(values)):
            worst = max(worst, abs(values[index] - values[index - 1]))
        self.assertLessEqual(worst, 180.0,
                             "第 %s 格到第 %s 格跳了 %.1f 度"
                             % (times[0], times[-1], worst))

    def test_disable_mutes_bake_layer(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        result = ts.thBakeTentacleSpringF(root, 1, 20, layer=True)
        self.assertTrue(result["ok"], result)
        layer = result["layer"]
        off = ts.thSetTentacleSpringEnabledF(root, False)
        self.assertEqual(off["mode"], "bake_layer")
        self.assertTrue(cmds.animLayer(layer, query=True, mute=True))
        on = ts.thSetTentacleSpringEnabledF(root, True)
        self.assertEqual(on["mode"], "bake_layer")
        self.assertFalse(cmds.animLayer(layer, query=True, mute=True))

    def test_disable_after_base_bake_reports_mode(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        follower = ts.S[root]["followers"][-1]
        ts.thBakeTentacleSpringF(root, 1, 20)
        before = cmds.keyframe(follower, at="rotateY", q=True, timeChange=True)
        result = ts.thSetTentacleSpringEnabledF(root, False)
        self.assertEqual(result["mode"], "bake_base")
        # Base 烘焙時 key 不會被開關動到
        self.assertEqual(
            cmds.keyframe(follower, at="rotateY", q=True, timeChange=True),
            before)

    # ---------------------------------------------------- v1.2.3 情境預設

    def test_presets_cover_all_tunables_and_stay_in_range(self):
        presets = ts.thGetTentacleSpringPresetsF()
        self.assertGreaterEqual(len(presets), 4)
        defs = dict((name, (default, low, high))
                    for name, _kind, default, low, high, _nice in ts.ROOT_ATTRS)
        for preset in presets:
            self.assertIn(preset["id"], [p[0] for p in ts.SPRING_PRESETS])
            self.assertTrue(preset["label"])
            for name, value in preset["attrs"].items():
                self.assertIn(name, defs)
                default, low, high = defs[name]
                self.assertTrue(low <= value <= high,
                                (preset["id"], name, value))
            self.assertNotIn("springEnabled", preset["attrs"])

    def test_apply_preset_writes_values(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        preset = [p for p in ts.thGetTentacleSpringPresetsF()
                  if p["id"] == "water"][0]
        result = ts.thApplyTentacleSpringPresetF(root, "water")
        self.assertTrue(result["ok"])
        self.assertEqual(result["label"], preset["label"])
        for name, value in preset["attrs"].items():
            self.assertAlmostEqual(cmds.getAttr(root + "." + name), value)

    def test_apply_preset_leaves_switch_and_bake_alone(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        ts.thSetTentacleSpringEnabledF(root, False)
        ts.thBakeTentacleSpringF(root, 1, 20, layer=True)
        ts.thApplyTentacleSpringPresetF(root, "air")
        self.assertEqual(cmds.getAttr(root + ".springEnabled"), 0)
        self.assertTrue(ts.thGetTentacleSpringInfoF(root)["bake"])

    def test_apply_unknown_preset_raises(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        with self.assertRaises(ValueError):
            ts.thApplyTentacleSpringPresetF(root, "nope")

    def test_presets_are_distinct(self):
        attrs = [tuple(sorted(p["attrs"].items()))
                 for p in ts.thGetTentacleSpringPresetsF()]
        self.assertEqual(len(attrs), len(set(attrs)))





class TestTentacleSpringFixes(unittest.TestCase):
    """2026-12 整合前修正：重開場景重建引擎、reset、rotateOrder、bake 清理、路徑解析。"""

    def test_info_rebuilds_engine_after_state_cleared(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        ts.S.clear()
        info = ts.thGetTentacleSpringInfoF(root)
        self.assertIsNotNone(info)
        self.assertTrue(info["engine"]["ready"])
        # batch/mayapy 不建 Qt timer；Maya GUI 內有事件迴圈會建 watch timer
        if cmds.about(batch=True):
            self.assertFalse(info["engine"]["fastTimer"])
            self.assertFalse(info["engine"]["watchTimer"])
        result = ts.thSetTentacleSpringEnabledF(root, False)
        self.assertTrue(result["ok"])
        self.assertFalse(result["enabled"])
        ts.S.clear()
        result = ts.thSetTentacleSpringEnabledF(root, True)
        self.assertTrue(result["ok"])
        self.assertTrue(ts.thGetTentacleSpringInfoF(root)["engine"]["ready"])

    def test_reset_uses_driver_and_rebuilds_state_in_ancestor_mode(self):
        cmds.file(new=True, force=True)
        self.addCleanup(cmds.file, new=True, force=True)
        cmds.playbackOptions(min=1, max=40)
        parent = cmds.createNode("transform", name="anc_parent")
        root, controls = _buildChainF("anc")
        cmds.parent(root, parent, relative=True)
        cmds.setAttr(parent + ".rotateY", 45.0)
        for frame, value in ((1, 0.0), (4, 20.0), (8, 0.0)):
            cmds.setKeyframe(parent, at="rotateY", t=frame, v=value)
        info = ts.thAddTentacleSpringF(controls=controls)
        self.assertEqual(info["driverMode"], "ancestor")
        self.assertEqual(info["driver"], parent)
        cmds.setAttr(controls[2] + ".rotateY", 12.0)
        ts.S.clear()
        result = ts.thResetTentacleSpringF(root)
        self.assertTrue(result["ok"])
        meta = ts._readMetaF(ts._dataNodeF(root))
        self.assertAlmostEqual(meta["rest"]["localRot"][controls[2]][1], 12.0, places=4)
        expected = ts._captureRestF(parent, meta["followers"])
        for got, want in zip(meta["rest"]["pos"], expected["pos"]):
            for axis in range(3):
                self.assertAlmostEqual(got[axis], want[axis], places=4)
        state = ts.S.get(root)
        self.assertIsNotNone(state)
        self.assertTrue(state["ready"])
        fresh = ts._stateFromMetaF(root, meta)
        for a, b in zip(state["relMat"], fresh["relMat"]):
            for i in range(16):
                self.assertAlmostEqual(a[i], b[i], places=5)

    def test_rotate_order_non_xyz_matches_xyz_motion(self):
        cmds.file(new=True, force=True)
        self.addCleanup(cmds.file, new=True, force=True)
        cmds.playbackOptions(min=1, max=40)
        rootA, controlsA = _buildChainF("roa")
        rootB, controlsB = _buildChainF("rob")
        for node in controlsB[1:]:
            cmds.setAttr(node + ".rotateOrder", 3)  # XZY
        ts.thAddTentacleSpringF(rootA, controls=controlsA)
        ts.thAddTentacleSpringF(rootB, controls=controlsB)
        for root in (rootA, rootB):
            for frame, value in ((1, 0.0), (4, 22.0), (8, -22.0),
                                 (12, 15.0), (16, 0.0)):
                cmds.setKeyframe(root, at="rotateY", t=frame, v=value)
        liveA = _runLiveF(rootA, 1, 10)
        liveB = _runLiveF(rootB, 1, 10)
        # 物理姿態（世界矩陣）應一致；舊版忽略 rotateOrder 會讓 XZY 控制器歪掉
        worst = 0.0
        for frame in (2, 4, 8, 10):
            for ca, cb in zip(controlsA[1:], controlsB[1:]):
                # 同時播到同一格再比較世界矩陣
                pass
        for root in (rootA, rootB):
            ts._resetSimF(root)
        # 逐格同步比較
        stateA = ts.S[rootA]
        stateB = ts.S[rootB]
        cmds.currentTime(1)
        # 用各自 live 讀回的歐拉角換算世界矩陣再比（避免兩個狀態互搶時間）
        from maya.api import OpenMaya as om2
        for frame in (4, 8):
            rotA = liveA[frame]
            rotB = liveB[frame]
            # live 的姿態本身：直接比較彼此角度差的四元數（各自 rotateOrder 不同）
            for ca, cb in zip(controlsA[1:], controlsB[1:]):
                qa = ts._eulerDegToQuatF(rotA[ca], ts._rotateOrderF(ca))
                qb = ts._eulerDegToQuatF(rotB[cb], ts._rotateOrderF(cb))
                dot = abs(qa.x * qb.x + qa.y * qb.y + qa.z * qb.z + qa.w * qb.w)
                worst = max(worst, math.degrees(2.0 * math.acos(min(1.0, dot))))
        self.assertLess(worst, 0.5, "非 XYZ 控制器的物理旋轉姿態不一致：%.3f°" % worst)

    def test_clear_bake_missing_layer_keeps_base_keys(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        follower = controls[3]
        cmds.setKeyframe(follower, at="rotateX", t=10, v=5.0)
        before = cmds.keyframe(follower, at="rotateX", q=True, timeChange=True)
        result = ts.thBakeTentacleSpringF(root, 1, 12, layer=True)
        self.assertTrue(result["ok"], result)
        layer = result["layer"]
        cmds.delete(layer)
        cleared = ts.thClearTentacleSpringBakeF(root)
        self.assertTrue(cleared["ok"])
        self.assertTrue(cleared.get("layerMissing"))
        after = cmds.keyframe(follower, at="rotateX", q=True, timeChange=True)
        self.assertEqual(after, before, "layer 不見時不可誤砍 Base key")
        self.assertFalse(ts.thGetTentacleSpringInfoF(root).get("bake"))

    def test_bake_failure_cleans_layer_and_meta(self):
        from unittest import mock
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        with mock.patch.object(ts, "_simulateRangeF",
                               side_effect=RuntimeError("sim fail")):
            with self.assertRaises(RuntimeError):
                ts.thBakeTentacleSpringF(root, 1, 12, layer=True)
        info = ts.thGetTentacleSpringInfoF(root)
        self.assertFalse(info.get("bake"))
        self.assertNotIn(ts._shortNameF(root) + "_springBake",
                         cmds.ls(type="animLayer") or [])

    def test_full_path_and_follower_resolution(self):
        root, controls = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        fullRoot = cmds.ls(root, long=True)[0]
        fullFollower = cmds.ls(controls[2], long=True)[0]
        info = ts.thGetTentacleSpringInfoF(fullRoot)
        self.assertIsNotNone(info)
        self.assertAlmostEqual(info["root"], root)
        info2 = ts.thGetTentacleSpringInfoF(fullFollower)
        self.assertIsNotNone(info2)
        self.assertAlmostEqual(info2["root"], root)
        result = ts.thBakeTentacleSpringF(fullRoot, 1, 12)
        self.assertTrue(result["ok"], result)
        cleared = ts.thClearTentacleSpringBakeF(fullFollower)
        self.assertTrue(cleared["cleared"])
        removed = ts.thRemoveTentacleSpringF(fullRoot)
        self.assertTrue(removed["removed"])

    def test_motion_span_and_driver_check_bad_range(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        span = ts._motionSpanF(root, 10, 1)
        self.assertEqual(span, {"rotationDeg": 0.0, "translate": 0.0})
        with self.assertRaises(ValueError):
            ts.thCheckTentacleSpringDriverF(root, 10, 1)

    def test_single_follower_rest_direction_uses_chain_vector(self):
        cmds.file(new=True, force=True)
        self.addCleanup(cmds.file, new=True, force=True)
        root = cmds.createNode("transform", name="single_root")
        child = cmds.createNode("transform", name="single_child", p=root)
        cmds.setAttr(child + ".translateZ", -2.0)
        ts.thAddTentacleSpringF(controls=[root, child])
        meta = ts._readMetaF(ts._dataNodeF(root))
        direction = meta["rest"]["dir"][0]
        self.assertAlmostEqual(abs(direction[2]), 1.0, places=4)
        self.assertAlmostEqual(direction[0], 0.0, places=4)

    def test_watch_tick_tears_down_missing_root(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        self.assertIn(root, ts.S)
        cmds.delete(root)
        ts._watchTickF(root)
        self.assertNotIn(root, ts.S)

    def test_layer_name_conflict_reports_clear_error(self):
        root, _ = _sceneF(self)
        ts.thAddTentacleSpringF(root)
        _animateF(root)
        clash = cmds.createNode("transform", name=ts._shortNameF(root) + "_springBake")
        with self.assertRaises(RuntimeError) as ctx:
            ts.thBakeTentacleSpringF(root, 1, 12, layer=True)
        self.assertTrue(cmds.objExists(clash))
        self.assertIn("佔用", str(ctx.exception))
        self.assertFalse(ts.thGetTentacleSpringInfoF(root).get("bake"))

    def test_invalid_override_creates_no_attrs_or_data_node(self):
        root, _ = _sceneF(self)
        with self.assertRaises(ValueError):
            ts.thAddTentacleSpringF(root, springGain=99.0)
        self.assertFalse(cmds.attributeQuery("springEnabled", n=root, ex=True))
        self.assertFalse(cmds.ls("*_thSpring*", type="network") or [])
        with self.assertRaises(ValueError):
            ts.thAddTentacleSpringF(root, unknownParam=1.0)
        self.assertFalse(cmds.attributeQuery("springEnabled", n=root, ex=True))


if __name__ == "__main__":
    unittest.main()

