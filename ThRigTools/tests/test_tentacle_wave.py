# -*- coding:utf-8 -*-
"""觸手波動（thTentacleWave）的行為測試。

測試資料自行建一條 10 節 FK 鏈（結構同專案裡的觸手範例：控制器 → 群組三層
→ FP joint → 下一顆），預期值一律用純 Python 的 math 從公式重算，不重用被測
模組的內部函式。
"""

import math
import unittest

import maya.cmds as cmds

import thRigToolsFiles.thTentacleWave as tw

FPS = 24.0
COUNT = 10
SPACING = 2.0


def _buildChainF(prefix="twc", count=COUNT, spacing=SPACING):
    """建一條根在 +Z、往 -Z 延伸的 FK 控制器鏈，回傳 (根控制器, 群組清單)。

    結構與專案裡的觸手相同：ctrl（有曲線）→ 子關節 FP → grp1 → grp2 → grp3
    → 下一顆 ctrl。
    """
    root = None
    groups = []
    controls = []
    prevJoint = None
    for index in range(count):
        name = "%s_ctrl%d" % (prefix, index)
        ctrl = cmds.circle(n=name, ch=False)[0]

        grp1 = cmds.createNode("transform", n=name + "_grp1")
        grp2 = cmds.createNode("transform", n=name + "_grp2", p=grp1)
        grp3 = cmds.createNode("transform", n=name + "_grp3", p=grp2)
        cmds.parent(ctrl, grp3, relative=True)
        cmds.setAttr(grp1 + ".translateZ", 8.0 if index == 0 else -spacing)

        if prevJoint is None:
            root = ctrl
        else:
            cmds.parent(grp1, prevJoint, relative=True)
        prevJoint = cmds.createNode("joint", n="%s_fp%d" % (prefix, index), p=ctrl)
        groups.append(grp3)
        controls.append(ctrl)
    return root, groups, controls


def _expectedF(index, count, spacing, amp, length, gain, phaseDeg,
               phaseOffset=0.0):
    distance = index * spacing
    total = (count - 1) * spacing
    u = distance / total if total else 0.0
    angle = 2.0 * math.pi * (distance / length) + math.radians(phaseDeg) + phaseOffset
    return amp * (u ** gain) * math.sin(angle)


class TestTentacleWave(unittest.TestCase):

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF()
        cmds.dgdirty(a=True)

    def tearDown(self):
        tw.thRemoveTentacleWaveF(self.root)
        for node in (cmds.ls("twc_*", long=False) or []):
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    # -- 抓鏈 ----------------------------------------------------------

    def _peakByNode(self, attr="rotateX", frames=range(0, 61, 3)):
        """掃一段時間，回傳每個節點在該通道的最大絕對值。"""
        peak = [0.0] * len(self.groups)
        for frame in frames:
            cmds.currentTime(frame)
            for index, group in enumerate(self.groups):
                peak[index] = max(peak[index],
                                  abs(cmds.getAttr("%s.%s" % (group, attr))))
        return peak

    def test_chain_detection(self):
        chain = tw.thGetWaveChainF(self.root)
        self.assertEqual(chain["groups"], self.groups)
        self.assertEqual(len(chain["controls"]), COUNT)
        self.assertAlmostEqual(chain["total"], (COUNT - 1) * SPACING, places=4)
        self.assertAlmostEqual(chain["distances"][1] - chain["distances"][0],
                               SPACING, places=4)

    # -- 掛上以後的屬性與連線 ------------------------------------------

    def test_add_creates_attrs_and_expression(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups)
        for name in tw.WAVE_ATTR_NAMES:
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        self.assertTrue(cmds.objExists(info["expression"]))
        self.assertEqual(info["mode"], "direct")
        self.assertEqual(len(info["driven"]), COUNT * 2)
        for plug in info["driven"]:
            sources = cmds.listConnections(plug, s=True, d=False) or []
            self.assertTrue(sources, plug)

    # -- 數值是否照公式 ------------------------------------------------

    def test_values_follow_formula(self):
        amp, length, gain, phase = 4.0, 8.0, 1.0, 30.0
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x",
                              waveAmp=amp, waveLength=length,
                              waveTipGain=gain, wavePhase=phase,
                              waveDirection=0)   # 公式用正向驗；預設反向另有測試
        # 沒有時間項：任何一格都應該等於同一個公式值
        for frame in (0, 7, 12, 37):
            cmds.currentTime(frame)
            for index, group in enumerate(self.groups):
                expected = _expectedF(index, COUNT, SPACING, amp, length,
                                      gain, phase)
                actual = cmds.getAttr("%s.rotateX" % group)
                self.assertAlmostEqual(actual, expected, places=4,
                                       msg="frame=%s node=%s" % (frame, group))

    def test_time_does_not_move_the_wave(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x",
                              waveAmp=8.0, wavePhase=45.0)
        cmds.currentTime(0)
        base = [cmds.getAttr(g + ".rotateX") for g in self.groups]
        for frame in (1, 12, 37, 90):
            cmds.currentTime(frame)
            now = [cmds.getAttr(g + ".rotateX") for g in self.groups]
            for index in range(len(base)):
                self.assertAlmostEqual(now[index], base[index], places=6,
                                       msg="frame=%s" % frame)

    def test_base_never_moves_and_tip_moves_most(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=10.0,
                              waveLength=6.0, waveTipGain=1.0, wavePhase=90.0)
        values = [abs(cmds.getAttr(g + ".rotateX")) for g in self.groups]
        self.assertAlmostEqual(values[0], 0.0, places=6)
        self.assertLess(values[1], values[5])
        self.assertLess(values[5], values[9])
        self.assertAlmostEqual(values[9], 10.0, delta=0.6)

    def test_amp_scales_linearly(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=4.0,
                              waveLength=8.0)
        cmds.currentTime(9)
        base = [cmds.getAttr("%s.rotateX" % g) for g in self.groups]

        cmds.setAttr(self.root + ".waveAmp", 8.0)
        cmds.dgdirty(a=True)
        doubled = [cmds.getAttr("%s.rotateX" % g) for g in self.groups]

        for a, b in zip(base, doubled):
            self.assertAlmostEqual(b, a * 2.0, places=4)

    def test_enable_zero_freezes_chain(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=6.0)
        cmds.currentTime(10)
        cmds.setAttr(self.root + ".waveEnable", 0.0)
        cmds.dgdirty(a=True)
        for group in self.groups:
            self.assertAlmostEqual(cmds.getAttr("%s.rotateX" % group), 0.0,
                                   places=6)

    # -- 兩軸 / 兩層疊加（螺旋） ----------------------------------------

    def test_two_axis_channels_are_driven(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x",
                                     waveAmp=5.0)
        self.assertEqual(len(info["driven"]), COUNT * 2)
        self.assertEqual(cmds.getAttr(self.root + ".waveAxis"), 0.0)
        self.assertEqual(cmds.getAttr(self.root + ".wave2Enable"), 0.0)

    def test_layer2_off_keeps_single_axis(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=5.0,
                              waveLength=24.0)
        cmds.currentTime(6)
        for group in self.groups:
            self.assertAlmostEqual(cmds.getAttr(group + ".rotateY"), 0.0, places=6)

    def test_helix_traces_circle(self):
        # 第 2 層開在側向軸、相位差 90°、波長相同 → 每節在兩軸上畫圓
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x",
                              waveAmp=5.0, waveLength=24.0,
                              wave2Enable=1.0, wave2Amp=5.0, wave2Length=24.0,
                              wave2Phase=90.0, wave2Axis=1)
        cmds.currentTime(7)
        for index, group in enumerate(self.groups):
            rx = cmds.getAttr(group + ".rotateX")
            ry = cmds.getAttr(group + ".rotateY")
            u = index / (COUNT - 1.0)
            self.assertAlmostEqual(math.hypot(rx, ry), 5.0 * u, places=4,
                                   msg="node=%s" % group)

    def test_axis_both_puts_same_phase_on_two_channels(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=5.0,
                              waveLength=24.0, waveAxis=2)
        cmds.currentTime(6)
        for group in self.groups:
            self.assertAlmostEqual(cmds.getAttr(group + ".rotateX"),
                                   cmds.getAttr(group + ".rotateY"), places=4)

    def test_master_enable_covers_layer2(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=5.0,
                              wave2Enable=1.0, wave2Amp=5.0)
        cmds.currentTime(6)
        cmds.setAttr(self.root + ".waveEnable", 0.0)
        cmds.dgdirty(a=True)
        for group in self.groups:
            self.assertAlmostEqual(cmds.getAttr(group + ".rotateX"), 0.0, places=6)
            self.assertAlmostEqual(cmds.getAttr(group + ".rotateY"), 0.0, places=6)

    def test_axis_attr_is_enum(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x")
        self.assertEqual(cmds.getAttr(self.root + ".waveAxis", type=True), "enum")
        self.assertEqual(cmds.getAttr(self.root + ".wave2Axis", type=True), "enum")
        # enum 可用名稱設定
        cmds.setAttr(self.root + ".wave2Axis", 2)
        self.assertEqual(cmds.getAttr(self.root + ".wave2Axis"), 2)

    # -- 尾部／區段權重 ------------------------------------------------

    def test_tail_can_be_locked(self):
        # waveEnd=0.6 → 60% 之後不再動（再往後 12% 內淡出）
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=8.0,
                              waveLength=24.0, waveEnd=0.6)
        peak = self._peakByNode()
        self.assertAlmostEqual(peak[0], 0.0, places=6)          # 根部本來就不動
        self.assertGreater(max(peak[1:6]), 0.5)                # 中段有動
        for index in range(7, COUNT):                          # 0.78 以後鎖住
            self.assertAlmostEqual(peak[index], 0.0, places=6, msg="u=%.2f"
                                   % (index / (COUNT - 1.0)))

    def test_start_window(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=8.0,
                              waveLength=24.0, waveStart=0.6)
        peak = self._peakByNode()
        for index in range(0, 5):                              # u <= 0.45 不動
            self.assertAlmostEqual(peak[index], 0.0, places=6, msg="u=%.2f"
                                   % (index / (COUNT - 1.0)))
        self.assertGreater(max(peak[7:]), 0.5)

    def test_default_window_is_full_chain(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x", waveAmp=8.0,
                              waveLength=24.0)
        self.assertEqual(cmds.getAttr(self.root + ".waveStart"), 0.0)
        self.assertEqual(cmds.getAttr(self.root + ".waveEnd"), 1.0)
        cmds.currentTime(6)
        self.assertGreater(abs(cmds.getAttr(self.groups[-1] + ".rotateX")), 0.1)

    def test_enum_labels_are_ascii(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x")
        for attr in ("waveAxis", "wave2Axis"):
            labels = cmds.attributeQuery(attr, n=self.root, listEnum=True)[0]
            self.assertEqual(labels, "vertical:side:both")
            labels.encode("ascii")      # 不能含中文

    # -- 軟性範圍 ------------------------------------------------------

    def test_soft_limits_without_hard_limits(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="x")
        # 振幅／波長有軟範圍（拖拉手感），phase 完全沒有
        for attr in ("waveAmp", "waveLength"):
            self.assertTrue(cmds.attributeQuery(attr, n=self.root, softMinExists=True))
            self.assertTrue(cmds.attributeQuery(attr, n=self.root, softMaxExists=True))
        for attr in ("wavePhase", "wave2Phase"):
            self.assertFalse(cmds.attributeQuery(attr, n=self.root, minExists=True))
            self.assertFalse(cmds.attributeQuery(attr, n=self.root, maxExists=True))
            self.assertFalse(cmds.attributeQuery(attr, n=self.root, softMinExists=True))
            self.assertFalse(cmds.attributeQuery(attr, n=self.root, softMaxExists=True))
        cmds.setAttr(self.root + ".wavePhase", 1440.0)
        self.assertAlmostEqual(cmds.getAttr(self.root + ".wavePhase"), 1440.0)

    def test_translate_channel(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups,
                                     channel="translate", axis="y", waveAmp=2.0,
                                     waveLength=8.0, waveDirection=0)
        self.assertTrue(all(p.endswith("translateY") for p in info["driven"]))
        cmds.currentTime(3)
        expected = _expectedF(4, COUNT, SPACING, 2.0, 8.0, 1.0, 0.0)
        self.assertAlmostEqual(cmds.getAttr(self.groups[4] + ".translateY"),
                               expected, places=4)

    # -- 控制器清單 + 自動建群組 ---------------------------------------

    def test_controls_with_auto_group(self):
        info = tw.thAddTentacleWaveF(controls=self.controls, createGroup=True,
                                     waveAmp=6.0, waveLength=24.0)
        self.assertEqual(info["mode"], "layer")
        self.assertEqual(len(info["created"]), COUNT)
        for ctrl, waveGroup in zip(self.controls, info["created"]):
            self.assertTrue(waveGroup.endswith("_wave"))
            self.assertEqual(cmds.listRelatives(ctrl, p=True)[0], waveGroup)
            # 控制器本身完全沒有被表達式驅動
            self.assertFalse(cmds.listConnections(ctrl + ".rotate", s=True, d=False))
        for plug in info["driven"]:
            self.assertTrue(cmds.listConnections(plug, s=True, d=False), plug)
        self.assertEqual(info["root"], self.controls[0])

        # 效果：第 6 格至少有一個被驅動的通道在擺動
        cmds.currentTime(6)
        values = [abs(cmds.getAttr(plug)) for plug in info["driven"]]
        self.assertGreater(max(values), 0.1)

        self.assertTrue(tw.thRemoveTentacleWaveF(self.controls[0]))
        for waveGroup in info["created"]:
            self.assertFalse(cmds.objExists(waveGroup))
        for index, ctrl in enumerate(self.controls):
            self.assertEqual(cmds.listRelatives(ctrl, p=True)[0], self.groups[index])

    def test_controls_without_group_drives_controller(self):
        info = tw.thAddTentacleWaveF(controls=self.controls, createGroup=False,
                                     waveAmp=6.0)
        self.assertEqual(info["mode"], "direct")
        self.assertEqual(info["created"], [])
        self.assertEqual(info["groups"], self.controls)
        self.assertTrue(cmds.listConnections(info["driven"][3], s=True, d=False))

    def test_auto_group_name_collision(self):
        cmds.createNode("transform", n="twc_ctrl3_wave")
        info = tw.thAddTentacleWaveF(controls=self.controls, createGroup=True,
                                     waveAmp=6.0)
        self.assertIn("twc_ctrl3_wave1", info["created"])
        self.assertNotIn("twc_ctrl3_wave", info["created"])

    def test_selected_chain_helper(self):
        cmds.select(self.controls[:3], r=True)
        self.assertEqual(tw.thGetSelectedChainF(), self.controls[:3])

    # -- wavePhase 可無限延伸 ------------------------------------------

    def test_phase_has_no_limits(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups)
        self.assertFalse(cmds.attributeQuery("wavePhase", n=self.root,
                                             minExists=True))
        self.assertFalse(cmds.attributeQuery("wavePhase", n=self.root,
                                             maxExists=True))
        # 其他屬性仍有上下限
        self.assertTrue(cmds.attributeQuery("waveAmp", n=self.root, minExists=True))
        self.assertTrue(cmds.attributeQuery("waveAmp", n=self.root, maxExists=True))
        cmds.setAttr(self.root + ".wavePhase", 725.5)
        self.assertAlmostEqual(cmds.getAttr(self.root + ".wavePhase"), 725.5)

    def test_phase_full_turn_matches_zero(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=6.0,
                              waveLength=24.0)
        cmds.currentTime(7)
        base = [cmds.getAttr(g + ".rotateZ") for g in self.groups]
        for phase in (360.0, 720.0):
            cmds.setAttr(self.root + ".wavePhase", phase)
            cmds.dgdirty(a=True)
            for index, value in enumerate(base):
                self.assertAlmostEqual(
                    cmds.getAttr(self.groups[index] + ".rotateZ"), value, places=4)

    def test_legacy_attr_with_limits_is_rebuilt(self):
        # 舊版 wavePhase 有 ±360 的限制；再跑一次要換成無限制
        cmds.addAttr(self.root, ln="wavePhase", at="double", dv=0.0,
                     min=-360.0, max=360.0, k=True)
        tw.thAddTentacleWaveF(self.root, groups=self.groups)
        self.assertFalse(cmds.attributeQuery("wavePhase", n=self.root,
                                             minExists=True))
        self.assertFalse(cmds.attributeQuery("wavePhase", n=self.root,
                                             maxExists=True))

    def test_auto_length_uses_chain_length(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups)
        self.assertAlmostEqual(cmds.getAttr(self.root + ".waveLength"),
                               (COUNT - 1) * SPACING, places=4)
        self.assertTrue(info["expression"])

    # -- layer 模式 ---------------------------------------------------

    def test_layer_mode_keeps_controls_free(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, mode="layer",
                                     axis="x", waveAmp=5.0)
        waveGroups = info["groups"]
        self.assertEqual(len(waveGroups), COUNT)
        for waveGroup in waveGroups:
            self.assertTrue(waveGroup.endswith("_wave"))
            kids = cmds.listRelatives(waveGroup, c=True, type="transform")
            self.assertEqual(len(kids), 1)
            self.assertEqual(cmds.listRelatives(waveGroup, p=True)[0][-4:], "grp3")
        # 控制器自己的 rotate 不受表達式驅動
        ctrl = cmds.listRelatives(waveGroups[3], c=True)[0]
        self.assertFalse(cmds.listConnections(ctrl + ".rotate", s=True, d=False))
        self.assertTrue(cmds.listConnections(waveGroups[3] + ".rotateX",
                                             s=True, d=False))

        self.assertTrue(tw.thRemoveTentacleWaveF(self.root))
        for waveGroup in waveGroups:
            self.assertFalse(cmds.objExists(waveGroup))
        for group in self.groups:
            self.assertEqual(len(cmds.listRelatives(group, c=True, type="transform")),
                             1)

    # -- 拆除 ---------------------------------------------------------

    def test_remove_restores_clean_state(self):
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=7.0)
        cmds.currentTime(11)
        self.assertTrue(tw.thRemoveTentacleWaveF(self.root))
        self.assertFalse(cmds.objExists(info["expression"]))
        for plug in info["driven"]:
            self.assertFalse(cmds.listConnections(plug, s=True, d=False), plug)
            self.assertAlmostEqual(cmds.getAttr(plug), 0.0, places=6)
        for name in tw.WAVE_ATTR_NAMES:
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True), name)
        self.assertIsNone(tw.thGetTentacleWaveInfoF(self.root))

    def test_replace_keeps_single_expression(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups)
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=3.0)
        exprs = [e for e in (cmds.ls(type="expression") or [])
                 if e.startswith(tw.EXPR_PREFIX)]
        self.assertEqual(len(exprs), 1)
        self.assertAlmostEqual(cmds.getAttr(self.root + ".waveAmp"), 3.0, places=6)

    def test_info_roundtrip(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="y")
        info = tw.thGetTentacleWaveInfoF(self.root)
        self.assertEqual(info["axis"], "y")
        self.assertEqual(info["groups"], self.groups)
        self.assertEqual(info["channel"], "rotate")

    # -- 錯誤處理 -----------------------------------------------------

    def test_missing_group_raises(self):
        with self.assertRaises(ValueError):
            tw.thAddTentacleWaveF(self.root, groups=["沒有這顆_grp3"])

    def test_bad_axis_raises(self):
        with self.assertRaises(ValueError):
            tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="q")

    def test_auto_axis_picks_vertical(self):
        # 不給 axis → 自動挑「尾端往世界 Y 擺」的那一個；這條鏈沿局部 Z，
        # 等效於繞 X 轉，所以要挑 rotateX。
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=6.0,
                                     waveLength=24.0)
        self.assertEqual(info["axis"], "x")
        self.assertEqual(info["chainAxis"], "z")
        cmds.currentTime(6)
        y = cmds.xform(self.groups[9], q=True, ws=True, t=True)[1]
        self.assertGreater(abs(y), 0.2)

    def test_unknown_param_raises(self):
        with self.assertRaises(ValueError) as ctx:
            tw.thAddTentacleWaveF(self.root, groups=self.groups, amp=5.0)
        self.assertIn("waveAmp", str(ctx.exception))

    def test_axis_parallel_to_chain_raises(self):
        # 這條測試鏈沿局部 Z 延伸，繞 Z 轉只會扭轉
        with self.assertRaises(ValueError) as ctx:
            tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="z")
        self.assertIn("鏈", str(ctx.exception))
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="z",
                                     checkAxis=False)
        self.assertEqual(info["chainAxis"], "z")

    def test_explicit_bend_axis(self):
        # 鏈沿 Z；指定 y 當主彎曲軸（垂直），第二軸自動補成 x
        info = tw.thAddTentacleWaveF(self.root, groups=self.groups, axis="y",
                                     waveAmp=8.0, waveLength=24.0)
        self.assertEqual(info["axis"], "y")
        cmds.currentTime(6)
        driven = [plug for plug in info["driven"]]
        self.assertTrue(any("rotateY" in plug for plug in driven), driven)
        value = cmds.getAttr(self.groups[1] + ".rotateY")
        self.assertNotAlmostEqual(value, 0.0, places=6)

    def test_direction_default_is_reverse(self):
        """播放方向預設「反向」（2026-11-13 使用者定案，正向仍可切）。"""
        tw.thAddTentacleWaveF(self.root, groups=self.groups)
        self.assertEqual(cmds.getAttr(self.root + ".waveDirection"), 1)

    def test_direction_reverse_flips_sign(self):
        tw.thAddTentacleWaveF(self.root, groups=self.groups, waveAmp=8.0,
                              waveLength=24.0, wavePhase=90.0)
        plug = self.groups[2] + ".rotateX"
        cmds.setAttr(self.root + ".waveDirection", 0)
        forward = cmds.getAttr(plug)
        cmds.setAttr(self.root + ".waveDirection", 1)
        reverse = cmds.getAttr(plug)
        self.assertGreater(abs(forward), 0.1)
        self.assertAlmostEqual(forward, -reverse, places=5)

    def test_two_chains_are_independent(self):
        root2, groups2, controls2 = _buildChainF(prefix="twe", count=4)
        try:
            first = tw.thAddTentacleWaveF(controls=self.controls,
                                          createGroup=True, waveAmp=8.0)
            second = tw.thAddTentacleWaveF(controls=controls2,
                                           createGroup=True, waveAmp=3.0)
            self.assertNotEqual(first["expression"], second["expression"])
            self.assertEqual(cmds.getAttr(self.root + ".waveAmp"), 8.0)
            self.assertEqual(cmds.getAttr(root2 + ".waveAmp"), 3.0)
            # 拆掉第一條，第二條要完好
            tw.thRemoveTentacleWaveF(self.root)
            self.assertFalse(cmds.objExists(first["expression"]))
            self.assertTrue(cmds.objExists(second["expression"]))
            self.assertTrue(cmds.attributeQuery("waveAmp", n=root2, ex=True))
        finally:
            tw.thRemoveTentacleWaveF(root2)
            leftover = cmds.ls("twe_*", type="transform") or []
            if leftover:
                cmds.delete(leftover)

    def test_namespace_chain_keeps_its_namespace(self):
        # 同一個角色 import 兩次（不同命名空間）時，表達式與 _wave 群組要各歸各的
        cmds.namespace(add="twtest_ns")
        chain = []
        parent = None
        for i in range(4):
            node = cmds.createNode("transform", n="twtest_ns:tw_ns_%02d" % i)
            if i:
                cmds.setAttr(node + ".translateX", 2.0)
            if parent:
                cmds.parent(node, parent, relative=True)
            parent = node
            chain.append(cmds.ls(node)[0])
        try:
            info = tw.thAddTentacleWaveF(controls=chain, createGroup=True)
            self.assertEqual(info["expression"],
                             "twtest_ns:thTentacleWave_tw_ns_00")
            self.assertTrue(all("twtest_ns:" in group for group in info["groups"]))
            self.assertTrue(cmds.attributeQuery("waveAmp", n=chain[0], ex=True))
            self.assertIsNotNone(tw.thGetTentacleWaveInfoF(chain[0]))
            tw.thRemoveTentacleWaveF(chain[0])
            self.assertFalse(cmds.objExists(info["expression"]))
        finally:
            leftover = cmds.ls("twtest_ns:*") or []
            if leftover:
                cmds.delete(leftover)
            cmds.namespace(rm=":twtest_ns", mergeNamespaceWithRoot=True)

    def test_referenced_nodes_are_rejected(self):
        from unittest import mock
        with mock.patch.object(tw.cmds, "referenceQuery", return_value=True):
            with self.assertRaises(ValueError) as ctx:
                tw.thAddTentacleWaveF(self.root, groups=self.groups)
        self.assertIn("reference", str(ctx.exception))
        self.assertFalse(cmds.objExists("thTentacleWave_" + self.root))


    def test_layer_remove_world_root_chain(self):
        """根控制器在世界層時也能拆乾淨（cmds.parent(..., None) 的回歸測試）。"""
        chain = []
        parent = None
        for i in range(4):
            node = cmds.createNode("transform", n="twroot_%02d" % i)
            if i:
                cmds.setAttr(node + ".translateX", 2.0)
            if parent:
                cmds.parent(node, parent, relative=True)
            parent = node
            chain.append(node)
        try:
            tw.thAddTentacleWaveF(controls=chain, createGroup=True)
            self.assertTrue(tw.thRemoveTentacleWaveF(chain[0]))
            self.assertFalse(cmds.objExists("thTentacleWave_twroot_00"))
            self.assertEqual(cmds.ls("twroot*_wave*", type="transform") or [], [])
            for i, node in enumerate(chain):
                expected = [chain[i - 1]] if i else None
                self.assertEqual(cmds.listRelatives(node, p=True), expected)
            self.assertFalse(
                cmds.attributeQuery("waveAmp", n=chain[0], ex=True))
        finally:
            leftover = cmds.ls("twroot*", type="transform") or []
            if leftover:
                cmds.delete(leftover)


def _lastJointF(prefix="twc", index=None):
    """回傳某一節的 FP joint（_buildChainF 的命名規則）。"""
    return "%s_fp%d" % (prefix, index)


def _appendChainSegmentF(prefix="twc", index=0, spacing=SPACING, prevJoint=None):
    """在既有鏈尾端再加一節，結構與 _buildChainF 完全一樣。"""
    name = "%s_ctrl%d" % (prefix, index)
    ctrl = cmds.circle(n=name, ch=False)[0]
    grp1 = cmds.createNode("transform", n=name + "_grp1")
    grp2 = cmds.createNode("transform", n=name + "_grp2", p=grp1)
    grp3 = cmds.createNode("transform", n=name + "_grp3", p=grp2)
    cmds.parent(ctrl, grp3, relative=True)
    cmds.setAttr(grp1 + ".translateZ", -spacing)
    if prevJoint:
        cmds.parent(grp1, prevJoint, relative=True)
    joint = cmds.createNode("joint", n="%s_fp%d" % (prefix, index), p=ctrl)
    return ctrl, grp3, joint


class TestTentacleWaveRebuild(unittest.TestCase):
    """C2：增減控制器免重跑（thRebuildTentacleWaveF）。

    核心保證：只換表達式，不碰屬性 —— 已打在 wavePhase／wave2Phase 的 key 必須原封不動。
    """

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF()
        self.info = tw.thAddTentacleWaveF(self.root)
        cmds.dgdirty(a=True)

    def tearDown(self):
        for root in (self.root, getattr(self, "layerRoot", None)):
            if root and cmds.objExists(root):
                tw.thRemoveTentacleWaveF(root)
        leftovers = (cmds.ls("twc_*", long=False) or []) + (cmds.ls("twl_*", long=False) or [])
        for node in leftovers:
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    # -- 小工具 -------------------------------------------------------

    def _attrSnapshot(self):
        out = {}
        for name in tw.WAVE_ATTR_NAMES:
            out[name] = (
                cmds.getAttr("%s.%s" % (self.root, name), type=True),
                cmds.attributeQuery(name, n=self.root, minExists=True),
                cmds.attributeQuery(name, n=self.root, maxExists=True),
                cmds.attributeQuery(name, n=self.root, softMinExists=True),
                cmds.attributeQuery(name, n=self.root, softMaxExists=True),
            )
        return out

    def _keySnapshot(self, plug):
        times = cmds.keyframe(plug, q=True, timeChange=True) or []
        values = cmds.keyframe(plug, q=True, valueChange=True) or []
        return list(zip(times, values))

    def _keyPhasesF(self):
        phase = "%s.wavePhase" % self.root
        phase2 = "%s.wave2Phase" % self.root
        cmds.setKeyframe(phase, time=1, value=0.0)
        cmds.setKeyframe(phase, time=24, value=45.0)
        cmds.setKeyframe(phase, time=48, value=90.0)
        cmds.setKeyframe(phase2, time=1, value=90.0)
        cmds.setKeyframe(phase2, time=24, value=135.0)
        cmds.setKeyframe(phase2, time=48, value=180.0)
        return phase, phase2

    # -- ① 只換 expression，屬性不動且沒有 deleteAttr --------------------

    def test_rebuild_never_deletes_attributes(self):
        before = self._attrSnapshot()
        original = cmds.deleteAttr
        calls = []

        def spy(plug, *args, **kwargs):
            calls.append(plug)
            return original(plug, *args, **kwargs)

        cmds.deleteAttr = spy
        try:
            tw.thRebuildTentacleWaveF(self.root)
        finally:
            cmds.deleteAttr = original

        self.assertEqual(calls, [], "rebuild 不該呼叫 deleteAttr（會連動畫曲線一起刪）")
        self.assertEqual(before, self._attrSnapshot(),
                         "15 個 wave* 屬性的型別／上下限／軟範圍都必須一模一樣")
        for name in tw.WAVE_ATTR_NAMES:
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True))

    def test_rebuild_keeps_values_and_driven(self):
        before = self.info["driven"]
        for frame in (0, 12, 24):
            cmds.currentTime(frame)
            values = [cmds.getAttr("%s.rotateX" % g) for g in self.groups]
            if frame == 0:
                first = values
            else:
                self.assertEqual(values, first, "重建前同一格的姿勢應該一致")
        info = tw.thRebuildTentacleWaveF(self.root)
        self.assertEqual(info["driven"], before)
        self.assertEqual(info["addedAttrs"], [])
        self.assertEqual(info["addedGroups"], [])

    # -- ② 已打的 key 原封不動 ------------------------------------------

    def test_rebuild_keeps_phase_keys(self):
        phase, phase2 = self._keyPhasesF()
        before, before2 = self._keySnapshot(phase), self._keySnapshot(phase2)
        self.assertEqual(len(before), 3)

        tw.thRebuildTentacleWaveF(self.root)

        self.assertEqual(self._keySnapshot(phase), before, "wavePhase 的 key 被動到了")
        self.assertEqual(self._keySnapshot(phase2), before2, "wave2Phase 的 key 被動到了")
        self.assertEqual(len(self._keySnapshot(phase)), 3)

    def test_rebuild_keeps_keys_through_add_api(self):
        phase, _phase2 = self._keyPhasesF()
        before = self._keySnapshot(phase)
        tw.thAddTentacleWaveF(self.root, rebuild=True)   # 走同一段
        self.assertEqual(self._keySnapshot(phase), before)

    def test_rebuild_rejects_overrides(self):
        with self.assertRaises(ValueError):
            tw.thAddTentacleWaveF(self.root, rebuild=True, waveAmp=12.0)

    # -- ③ 鏈 +1／−1 節 -------------------------------------------------

    def test_rebuild_after_appending_segment(self):
        n = len(self.controls)
        ctrl, grp3, _joint = _appendChainSegmentF(index=n,
                                                  prevJoint=_lastJointF(index=n - 1))
        cmds.dgdirty(a=True)
        info = tw.thRebuildTentacleWaveF(self.root)

        self.assertEqual(len(info["groups"]), n + 1)
        self.assertEqual(len(info["driven"]), (n + 1) * 2)
        self.assertIn("%s.rotateX" % grp3, info["driven"])
        self.assertEqual(info["addedGroups"], [])   # direct 模式不建群組

        # 新節真的有波：phase 轉 90° 後新節的角度不可為 0
        cmds.setAttr("%s.wavePhase" % self.root, 90.0)
        cmds.setAttr("%s.waveAmp" % self.root, 10.0)
        cmds.currentTime(1)
        cmds.dgdirty(a=True)
        self.assertNotAlmostEqual(cmds.getAttr("%s.rotateX" % grp3), 0.0, places=6)

    def test_rebuild_after_breaking_chain_drops_and_zeroes(self):
        n = len(self.controls)
        dropped = self.groups[-1]
        # 讓 hierarchy 走不到最後一節（節點本身留著、名字不變）
        cmds.parent("twc_ctrl%d_grp1" % (n - 1), world=True)
        cmds.dgdirty(a=True)
        cmds.setAttr("%s.wavePhase" % self.root, 45.0)
        cmds.currentTime(1)
        cmds.dgdirty(a=True)
        self.assertNotAlmostEqual(cmds.getAttr("%s.rotateX" % dropped), 0.0, places=6)

        info = tw.thRebuildTentacleWaveF(self.root)

        self.assertEqual(len(info["groups"]), n - 1)
        self.assertEqual(len(info["driven"]), (n - 1) * 2)
        self.assertNotIn("%s.rotateX" % dropped, info["driven"])
        self.assertEqual(cmds.getAttr("%s.rotateX" % dropped), 0.0,
                         "被移出鏈的節點要歸零，不能停在最後一次的值")
        # 其他節仍然被驅動
        self.assertIn("%s.rotateX" % self.groups[0], info["driven"])
        self.assertNotAlmostEqual(cmds.getAttr("%s.rotateX" % self.groups[3]), 0.0,
                                  places=6)

    def test_rebuild_layer_mode_keeps_keys_and_adds_group(self):
        self.layerRoot, _groups, self.layerControls = _buildChainF(prefix="twl")
        info = tw.thAddTentacleWaveF(self.layerRoot, createGroup=True)
        self.assertEqual(info["mode"], "layer")

        phase = "%s.wavePhase" % self.layerRoot
        cmds.setKeyframe(phase, time=1, value=0.0)
        cmds.setKeyframe(phase, time=24, value=45.0)
        cmds.setKeyframe(phase, time=48, value=90.0)
        before = self._keySnapshot(phase)

        n = len(self.layerControls)
        _ctrl, _grp3, _joint = _appendChainSegmentF(prefix="twl", index=n,
                                                    prevJoint=_lastJointF("twl", n - 1))
        cmds.dgdirty(a=True)
        info2 = tw.thRebuildTentacleWaveF(self.layerRoot)

        self.assertEqual(len(info2["groups"]), n + 1)
        self.assertEqual(len(info2["addedGroups"]), 1)
        self.assertEqual(self._keySnapshot(phase), before, "layer 模式也要保住 key")
        # 新群組確實包住新控制器
        self.assertEqual(cmds.listRelatives(info2["addedGroups"][0], c=True),
                         ["twl_ctrl%d" % n])

    # -- ④ 舊行為回歸 ---------------------------------------------------

    def test_rebuild_same_chain_matches_expression_text(self):
        """同一條鏈重建後，表達式文字要與原本一致。"""
        exprName = self.info["expression"]
        beforeText = cmds.expression(exprName, q=True, s=True)
        tw.thRebuildTentacleWaveF(self.root)
        afterText = cmds.expression(exprName, q=True, s=True)
        self.assertEqual(afterText, beforeText)

    # -- ⑤ 邊界 ---------------------------------------------------------

    def test_rebuild_without_meta_raises(self):
        exprName = self.info["expression"]
        self.assertTrue(cmds.attributeQuery("thWaveMeta", n=exprName, ex=True))
        cmds.deleteAttr("%s.thWaveMeta" % exprName)
        with self.assertRaises(ValueError) as ctx:
            tw.thRebuildTentacleWaveF(self.root)
        self.assertIn("thWaveMeta", str(ctx.exception))
        # 表達式還在（沒有被亂拆）
        self.assertTrue(cmds.objExists(exprName))

    def test_rebuild_without_expression_raises(self):
        cmds.delete(self.info["expression"])
        with self.assertRaises(ValueError):
            tw.thRebuildTentacleWaveF(self.root)

    def test_rebuild_blocks_reference(self):
        original = tw._referencedNodesF
        tw._referencedNodesF = lambda nodes: ["refNode"]
        try:
            with self.assertRaises(ValueError) as ctx:
                tw.thRebuildTentacleWaveF(self.root)
            self.assertIn("reference", str(ctx.exception))
        finally:
            tw._referencedNodesF = original
        # 表達式沒被動到
        self.assertTrue(cmds.objExists(self.info["expression"]))

    def test_rebuild_api_is_importable(self):
        self.assertIn("thRebuildTentacleWaveF", tw.__all__)
        self.assertTrue(callable(tw.thRebuildTentacleWaveF))


LEGACY_ATTRS_15 = (
    ("waveEnable", 1.0, 0.0, 1.0, "double", None),
    ("waveAmp", 8.0, 0.0, 90.0, "double", None),
    ("waveLength", None, 0.01, 1000.0, "double", None),
    ("wavePhase", 0.0, None, None, "double", None),
    # 2026-11-13 起預設反向（1）；名稱／上下限／型別與舊版相同
    ("waveDirection", 1, None, None, "enum", "forward:reverse"),
    ("waveTipGain", 1.0, 0.0, 4.0, "double", None),
    ("waveStart", 0.0, 0.0, 1.0, "double", None),
    ("waveEnd", 1.0, 0.0, 1.0, "double", None),
    ("waveAxis", 0, None, None, "enum", "vertical:side:both"),
    ("wave2Enable", 0.0, 0.0, 1.0, "double", None),
    ("wave2Amp", 6.0, 0.0, 90.0, "double", None),
    ("wave2Length", None, 0.01, 1000.0, "double", None),
    ("wave2Phase", 90.0, None, None, "double", None),
    ("wave2TipGain", 1.0, 0.0, 4.0, "double", None),
    ("wave2Axis", 1, None, None, "enum", "vertical:side:both"),
)

# 2 層、固定輸入下的表達式 sha256（與 C1 之前的版本逐位元相同；用 git 12a086a 的
# 模組對同一組輸入算出來）。這條是「舊場景不可能變」的硬證據。
GOLDEN_2LAYER_SHA256 = "c8eb283cdb4b41fb8614831131c9dd12971ed325e4a8e00f14084962e1574922"
# 4 層 legacy（同樣的輸入）與 7908be2 版逐位元相同（5,790 bytes）
GOLDEN_4LAYER_SHA256 = "233bc58eb3c8228b40a64e38bfafbd6edde8a936f990ff9fe78fa62f8c13fc6a"
GOLDEN_ARGS = dict(groups=["g0", "g1", "g2", "g3"], axis="x", channel="rotate",
                   distances=[0.0, 2.0, 4.0, 6.0], chainAxis="z")


class TestTentacleWaveLayers(unittest.TestCase):
    """C1：多層（上限 4、waveLayerCount、屬性表資料驅動）。"""

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF()
        self.info = tw.thAddTentacleWaveF(self.root)      # 預設 2 層
        cmds.dgdirty(a=True)

    def tearDown(self):
        if self.root and cmds.objExists(self.root):
            tw.thRemoveTentacleWaveF(self.root)
        for node in (cmds.ls("twc_*", long=False) or []):
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    def _keys(self, plug):
        times = cmds.keyframe(plug, q=True, timeChange=True) or []
        values = cmds.keyframe(plug, q=True, valueChange=True) or []
        return list(zip(times, values))

    def _exprText(self):
        return cmds.expression(self.info["expression"], q=True, s=True)

    # -- ① 表達式逐字（含屬性表本身） -------------------------------------

    def test_attr_table_is_data_driven_and_matches_legacy(self):
        self.assertEqual(tw.MAX_LAYERS, 4)
        self.assertEqual(tw.MIN_LAYERS, 2)
        # 前 2 層與舊版的 15 個屬性逐項相同（名稱、上下限、型別、enum）；
        # 唯一差異是 waveDirection 預設值（2026-11-13 起反向＝1）
        self.assertEqual(tuple(tw._attrDefsF(2)), LEGACY_ATTRS_15)
        self.assertEqual(tw.WAVE_ATTRS, LEGACY_ATTRS_15)
        # 層數是資料驅動的：第 1 層 9 個、其餘每層 6 個
        self.assertEqual(len(tw._attrDefsF(2)), 15)
        self.assertEqual(len(tw._attrDefsF(3)), 21)
        self.assertEqual(len(tw._attrDefsF(4)), 27)
        self.assertIn("wave3Amp", [a[0] for a in tw._attrDefsF(4)])
        self.assertNotIn("wave4Phase", [a[0] for a in tw._attrDefsF(3)])
        self.assertIn("wave3Amp", tw.ALL_ATTR_NAMES)
        self.assertNotIn("wave3Amp", tw.WAVE_ATTR_NAMES)

    def test_two_layer_expression_is_byte_identical(self):
        import hashlib
        text = tw.thBuildWaveExpressionF("ctr", **GOLDEN_ARGS)
        got = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.assertEqual(got, GOLDEN_2LAYER_SHA256,
                         "2 層表達式與舊版不同了（舊場景會變）")
        self.assertIn("layer 2 (wave2*)", text)
        self.assertNotIn("$amp3", text)

    def test_four_layer_expression_is_byte_identical(self):
        """4 層 legacy 也要與 7908be2 版逐位元相同（三軸加進來不能動到它）。"""
        import hashlib
        text = tw.thBuildWaveExpressionF("ctr", layerCount=4, **GOLDEN_ARGS)
        got = hashlib.sha256(text.encode("utf-8")).hexdigest()
        self.assertEqual(got, GOLDEN_4LAYER_SHA256,
                         "4 層 legacy 表達式與 7908be2 版不同了")
        self.assertIn("layer 4 (wave4*)", text)
        self.assertNotIn("$ampX", text)

    def test_default_add_creates_only_two_layers(self):
        for name in ("wave3Enable", "wave3Amp", "wave4Phase"):
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True))
        # 舊場景沒有 waveLayerCount，這裡也不主動補
        self.assertFalse(cmds.attributeQuery("waveLayerCount", n=self.root, ex=True))
        present = [n for n in tw.ALL_ATTR_NAMES
                   if cmds.attributeQuery(n, n=self.root, ex=True)]
        self.assertEqual(len(present), 15)

    # -- ③ 4 層 ---------------------------------------------------------

    def test_four_layers_create_attrs_and_drive(self):
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=4)
        self.assertEqual(self.info["layers"], 4)
        for name in ("wave3Enable", "wave3Amp", "wave3Phase", "wave3Axis",
                     "wave4Phase", "wave4TipGain"):
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        text = self._exprText()
        for probe in ("$amp3", "$ph3", "$mv3", "$amp4", "$ms4", "layer 4 (wave4*)"):
            self.assertIn(probe, text)

        # 只留第 3 層：其他層的振幅歸零 → 仍有波；再把第 3 層歸零 → 全平
        for name in ("waveAmp", "wave2Amp", "wave4Amp"):
            cmds.setAttr("%s.%s" % (self.root, name), 0.0)
        cmds.setAttr(self.root + ".waveEnable", 1.0)
        cmds.setAttr(self.root + ".wave3Enable", 1.0)
        cmds.setAttr(self.root + ".wave3Amp", 10.0)
        cmds.setAttr(self.root + ".wave3Axis", 0)      # 0＝垂直 → 落在 rotateX
        cmds.setAttr(self.root + ".wave3Phase", 90.0)
        cmds.setAttr(self.root + ".wavePhase", 0.0)
        cmds.currentTime(1)
        cmds.dgdirty(a=True)
        peak3 = max(abs(cmds.getAttr("%s.rotateX" % g)) for g in self.groups)
        self.assertGreater(peak3, 0.1, "第 3 層自己沒有作用")

        cmds.setAttr(self.root + ".wave3Amp", 0.0)
        cmds.dgdirty(a=True)
        peak0 = max(abs(cmds.getAttr("%s.rotateX" % g)) for g in self.groups)
        self.assertAlmostEqual(peak0, 0.0, places=6, msg="關掉第 3 層後還有波")

    def test_layer_count_is_clamped(self):
        tw.thAddTentacleWaveF(self.root, layers=9)
        self.assertEqual(cmds.getAttr(self.root + ".waveLayerCount"), 4)

    def test_override_for_upper_layer_needs_count(self):
        with self.assertRaises(ValueError):
            tw.thAddTentacleWaveF(self.root, wave3Amp=5.0)     # 現在 2 層
        # 失敗時不能把既有波動拆掉
        self.assertTrue(cmds.objExists(self.info["expression"]))
        info = tw.thAddTentacleWaveF(self.root, layers=3, wave3Amp=5.0)
        self.assertEqual(info["layers"], 3)
        self.assertEqual(cmds.getAttr(self.root + ".wave3Amp"), 5.0)

    # -- ④ 降層 ---------------------------------------------------------

    def test_lower_layers_prunes_unkeyed_layers_keeps_keyed(self):
        """降層：沒有 key 的層屬性整層刪掉；有 key 的層整層保留（key 不動）。"""
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=4)
        plug = self.root + ".wave3Phase"
        cmds.setKeyframe(plug, time=1, value=0.0)
        cmds.setKeyframe(plug, time=24, value=90.0)
        before = self._keys(plug)

        out = tw.thSetWaveLayersF(self.root, 2)

        self.assertEqual(out["layers"], 2)
        self.assertEqual(cmds.getAttr(self.root + ".waveLayerCount"), 2)
        self.assertEqual(out["keptLayers"], [3], out["warnings"])
        self.assertEqual(out["prunedLayers"], [4], out["warnings"])
        for name in ("wave3Enable", "wave3Amp", "wave3Phase", "wave3Axis"):
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        for name in ("wave4Enable", "wave4Amp", "wave4Phase", "wave4Axis"):
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True), name)
        self.assertEqual(cmds.getAttr(self.root + ".wave3Enable"), 0.0,
                         "降層後多出來的層要關掉")
        self.assertEqual(cmds.getAttr(self.root + ".wave3Amp"), 0.0,
                         "降層後多出來的層振幅要歸 0")
        self.assertEqual(self._keys(plug), before, "降層不能動到已打的 key")
        text = cmds.expression(out["expression"], q=True, s=True)
        self.assertNotIn("$amp3", text)

    def test_lower_layers_removes_attrs_without_keys(self):
        """4 → 2 沒有 key：wave3*／wave4* 全部刪掉，Channel Box 回到 2 層的長相。"""
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=4)
        self.assertTrue(cmds.attributeQuery("wave4Phase", n=self.root, ex=True))

        out = tw.thSetWaveLayersF(self.root, 2)

        self.assertEqual(out["prunedLayers"], [3, 4])
        self.assertEqual(out["keptLayers"], [])
        for name in ("wave3Enable", "wave3Amp", "wave3Length", "wave3Phase",
                     "wave3TipGain", "wave3Axis",
                     "wave4Enable", "wave4Amp", "wave4Phase", "wave4Axis"):
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True), name)
        # 第 1、2 層與共用屬性不受影響
        for name in ("waveAmp", "wave2Phase", "waveStart", "waveDirection"):
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        text = cmds.expression(out["expression"], q=True, s=True)
        self.assertNotIn("$amp3", text)
        self.assertNotIn("$amp4", text)

    def test_lower_layers_without_rebuild_keeps_attrs(self):
        """rebuild=False 時表達式還指著舊層，不能先刪屬性。"""
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=4)

        out = tw.thSetWaveLayersF(self.root, 2, rebuild=False)

        self.assertEqual(out["prunedLayers"], [])
        self.assertTrue(cmds.attributeQuery("wave4Phase", n=self.root, ex=True))

    # -- ⑤ 改層數後 rebuild ----------------------------------------------

    def test_rebuild_after_layer_change(self):
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=2)
        phase = self.root + ".wavePhase"
        cmds.setKeyframe(phase, time=1, value=0.0)
        cmds.setKeyframe(phase, time=24, value=45.0)
        before = self._keys(phase)

        cmds.setAttr(self.root + ".waveLayerCount", 4)
        info = tw.thRebuildTentacleWaveF(self.root)

        self.assertEqual(info["layers"], 4)
        self.assertIn("wave3Amp", info["addedAttrs"])
        for name in ("wave3Amp", "wave4Axis"):
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        text = cmds.expression(info["expression"], q=True, s=True)
        self.assertIn("$amp4", text)
        self.assertEqual(self._keys(phase), before, "rebuild 不能動到 wavePhase 的 key")

    def test_set_layers_can_skip_rebuild(self):
        out = tw.thSetWaveLayersF(self.root, 3, rebuild=False)
        self.assertEqual(out["layers"], 3)
        self.assertIsNone(out["expression"])
        self.assertEqual(cmds.getAttr(self.root + ".waveLayerCount"), 3)
        self.assertFalse(cmds.attributeQuery("wave3Amp", n=self.root, ex=True),
                         "rebuild=False 時不該補新層屬性")

    def test_remove_clears_all_layers(self):
        tw.thRemoveTentacleWaveF(self.root)
        self.info = tw.thAddTentacleWaveF(self.root, layers=4)
        tw.thRemoveTentacleWaveF(self.root)
        for name in list(tw.ALL_ATTR_NAMES) + ["waveLayerCount"]:
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True), name)

    def test_rebuild_without_grp3_falls_back_to_meta_controls(self):
        """沒有 _grp3 的鏈（直接選一排 transform）也能改層數：沿用 meta 的控制器清單。"""
        plain = []
        parent = None
        for index in range(5):
            node = cmds.createNode("transform", name="twp_plain%d" % index)
            if index:
                cmds.setAttr(node + ".translateZ", -2.0)
            if parent:
                cmds.parent(node, parent, relative=True)
            parent = node
            plain.append(node)
        self.addCleanup(lambda: cmds.delete(plain)
                        if cmds.objExists(plain[0]) else None)
        tw.thAddTentacleWaveF(controls=plain, createGroup=True)
        self.addCleanup(lambda: tw.thRemoveTentacleWaveF(plain[0]))
        self.assertFalse(cmds.attributeQuery("wave3Amp", n=plain[0], ex=True))

        out = tw.thSetWaveLayersF(plain[0], 4)

        self.assertEqual(out["layers"], 4)
        self.assertTrue(cmds.attributeQuery("wave4Phase", n=plain[0], ex=True))
        self.assertIn("$amp4", cmds.expression(out["expression"], q=True, s=True))
        self.assertTrue(any("_grp3" in text for text in out["warnings"]),
                        out["warnings"])
        # 鏈還是原來那 5 節，沒有被走歪
        self.assertEqual(len(tw.thGetTentacleWaveInfoF(plain[0])["controls"]), 5)


class TestTentacleWaveTargets(unittest.TestCase):
    """rebuild／改層數不得改變「驅動目標」：direct＝控制器本身、layer＝_wave 群組。

    這是 C2 漏掉的網：從 hierarchy 走出來的 ``_grp3`` 只是鏈的幾何節點，
    不是使用者當初選的驅動對象。
    """

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF(prefix="mt", count=3)
        self.info = tw.thAddTentacleWaveF(self.root, controls=self.controls)
        cmds.dgdirty(a=True)

    def tearDown(self):
        for root in (self.root, getattr(self, "layerRoot", None)):
            if root and cmds.objExists(root):
                tw.thRemoveTentacleWaveF(root)
        for node in (cmds.ls("mt_*", long=False) or []) + \
                (cmds.ls("ml_*", long=False) or []):
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    def _textF(self, expr):
        return cmds.expression(expr, q=True, s=True)

    def test_rebuild_direct_keeps_expression_bytes(self):
        """a. add（direct）→ rebuild：2 層表達式逐位元相同。"""
        before = self._textF(self.info["expression"])
        tw.thRebuildTentacleWaveF(self.root)
        after = self._textF(self.info["expression"])
        self.assertEqual(after, before, "rebuild 後表達式變了（驅動目標被換掉）")

    def test_rebuild_direct_keeps_controls_as_targets(self):
        """b. add → rebuild：driven 不得出現任何 *_grp3，meta.groups 與 controls 一致。"""
        info = tw.thRebuildTentacleWaveF(self.root)
        self.assertFalse([p for p in info["driven"] if "_grp3" in p],
                         "driven 裡冒出 _grp3：%s" % info["driven"])
        controls = [n.split("|")[-1] for n in info["controls"]]
        targets = [n.split("|")[-1] for n in info["groups"]]
        self.assertEqual(targets, controls, "direct 模式的目標應該就是控制器本身")
        for plug in info["driven"]:
            node = plug.split(".")[0].split("|")[-1]
            self.assertIn(node, controls, plug)

    def test_layer_count_round_trip_restores_expression(self):
        """c. 2 → 4 → 2：表達式回到 add 當時的原文（逐位元）。"""
        before = self._textF(self.info["expression"])
        tw.thSetWaveLayersF(self.root, 4)
        self.assertIn("$amp4", self._textF(self.info["expression"]))
        tw.thSetWaveLayersF(self.root, 2)
        self.assertEqual(self._textF(self.info["expression"]), before,
                         "2→4→2 之後表達式沒有回到 add 當時的原文")
        self.assertFalse([p for p in tw.thGetTentacleWaveInfoF(self.root)["driven"]
                          if "_grp3" in p])

    def test_layer_mode_rebuild_keeps_wave_groups(self):
        """d. layer 模式：rebuild 與改層數都還是驅動原本的 _wave 群組。"""
        self.layerRoot, _groups, layerControls = _buildChainF(prefix="ml", count=3)
        layerInfo = tw.thAddTentacleWaveF(self.layerRoot, controls=layerControls,
                                          createGroup=True)
        beforeTargets = [n.split("|")[-1] for n in layerInfo["groups"]]
        beforeText = self._textF(layerInfo["expression"])
        self.assertTrue(all(name.endswith("_wave") for name in beforeTargets),
                        beforeTargets)

        rebuilt = tw.thRebuildTentacleWaveF(self.layerRoot)
        afterTargets = [n.split("|")[-1] for n in rebuilt["groups"]]
        self.assertEqual(afterTargets, beforeTargets,
                         "layer 模式 rebuild 後目標被換掉了")
        self.assertEqual(self._textF(layerInfo["expression"]), beforeText)
        self.assertFalse([p for p in rebuilt["driven"] if "_grp3" in p])

        tw.thSetWaveLayersF(self.layerRoot, 4)
        after4 = [n.split("|")[-1]
                  for n in tw.thGetTentacleWaveInfoF(self.layerRoot)["groups"]]
        self.assertEqual(after4, beforeTargets, "改層數後目標被換掉了")
        tw.thSetWaveLayersF(self.layerRoot, 2)
        self.assertEqual(self._textF(layerInfo["expression"]), beforeText)


class TestTentacleWaveTri(unittest.TestCase):
    """C3：三軸（每層 X／Y／Z 各自振幅與相位）。"""

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF(prefix="tt", count=5)
        self.info = tw.thAddTentacleWaveF(self.root, controls=self.controls)
        cmds.dgdirty(a=True)

    def tearDown(self):
        if self.root and cmds.objExists(self.root):
            tw.thRemoveTentacleWaveF(self.root)
        for node in (cmds.ls("tt_*", long=False) or []):
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    def _textF(self):
        return cmds.expression(self.info["expression"], q=True, s=True)

    def _peakF(self, plug):
        cmds.dgdirty(a=True)
        return max(abs(cmds.getAttr("%s.%s" % (ctrl, plug)))
                   for ctrl in self.controls)

    def test_tri_attrs_created_on_demand(self):
        self.assertFalse(cmds.attributeQuery("waveAmpX", n=self.root, ex=True))
        out = tw.thSetWaveTriModeF(self.root, 1)
        self.assertEqual(out["tri"], [1])
        self.assertEqual(cmds.getAttr(self.root + ".waveAxisMode"), 1)
        for name in ("waveAmpX", "waveAmpY", "waveAmpZ",
                     "wavePhaseX", "wavePhaseY", "wavePhaseZ"):
            self.assertTrue(cmds.attributeQuery(name, n=self.root, ex=True), name)
        # 沒切三軸的層不建立
        self.assertFalse(cmds.attributeQuery("wave2AmpX", n=self.root, ex=True))

    def test_tri_expression_drives_three_axes(self):
        tw.thSetWaveTriModeF(self.root, 1)
        text = self._textF()
        for probe in ("$ampX", "$phY", "$ampZ"):
            self.assertIn(probe, text)
        info = tw.thGetTentacleWaveInfoF(self.root)
        self.assertEqual(info["tri"], [1])
        for plug in ("rotateX", "rotateY", "rotateZ"):
            self.assertIn("%s.%s" % (self.controls[0], plug), info["driven"])

    def test_tri_axes_are_independent(self):
        tw.thSetWaveTriModeF(self.root, 1)
        cmds.setAttr(self.root + ".waveEnable", 1.0)
        cmds.setAttr(self.root + ".wave2Enable", 0.0)
        for axis in "XYZ":
            cmds.setAttr("%s.waveAmp%s" % (self.root, axis), 0.0)
            cmds.setAttr("%s.wavePhase%s" % (self.root, axis), 0.0)
        cmds.setAttr(self.root + ".waveAmpX", 12.0)
        cmds.currentTime(1)
        self.assertGreater(self._peakF("rotateX"), 0.1)
        self.assertAlmostEqual(self._peakF("rotateY"), 0.0, places=6)
        self.assertAlmostEqual(self._peakF("rotateZ"), 0.0, places=6)

        cmds.setAttr(self.root + ".waveAmpX", 0.0)
        cmds.setAttr(self.root + ".waveAmpZ", 9.0)
        self.assertGreater(self._peakF("rotateZ"), 0.1)
        self.assertAlmostEqual(self._peakF("rotateX"), 0.0, places=6)

    def test_tri_off_restores_legacy_bytes(self):
        before = self._textF()
        tw.thSetWaveTriModeF(self.root, 1)
        self.assertNotEqual(self._textF(), before)
        tw.thSetWaveTriModeF(self.root, 1, enabled=False)
        self.assertEqual(self._textF(), before, "切回 legacy 後表達式要逐位元回到原樣")

    def test_tri_survives_rebuild(self):
        tw.thSetWaveTriModeF(self.root, 1)
        info = tw.thRebuildTentacleWaveF(self.root)
        self.assertEqual(info["tri"], [1])
        self.assertIn("$ampX", cmds.expression(info["expression"], q=True, s=True))
        self.assertFalse([p for p in info["driven"] if "_grp3" in p])

    def test_tri_on_upper_layer(self):
        tw.thSetWaveLayersF(self.root, 4)
        tw.thSetWaveTriModeF(self.root, 4)
        text = self._textF()
        self.assertIn("$amp4X", text)
        self.assertIn("$ph4Z", text)
        self.assertEqual(tw.thGetTentacleWaveInfoF(self.root)["tri"], [4])
        # 只有第 4 層是三軸，第 1 層照舊
        self.assertNotIn("$ampX", text)

    def test_tri_translate_raises(self):
        root2, _groups, controls2 = _buildChainF(prefix="tt2", count=3)
        self.addCleanup(lambda: cmds.delete(cmds.ls("tt2_*", long=False) or [])
                        if cmds.objExists(root2) else None)
        with self.assertRaises(ValueError):
            tw.thAddTentacleWaveF(root2, controls=controls2, channel="translate",
                                  axis="x", tri=1, checkAxis=False)

    def test_remove_clears_tri_attrs(self):
        tw.thSetWaveTriModeF(self.root, 1)
        tw.thRemoveTentacleWaveF(self.root)
        for name in ("waveAxisMode", "waveAmpX", "wavePhaseZ"):
            self.assertFalse(cmds.attributeQuery(name, n=self.root, ex=True), name)

    def test_axis_mode_is_enum(self):
        tw.thSetWaveTriModeF(self.root, 1)
        self.assertEqual(cmds.getAttr(self.root + ".waveAxisMode", type=True), "enum")
        enumText = (cmds.attributeQuery("waveAxisMode", n=self.root, listEnum=True)
                    or [""])[0]
        self.assertEqual(enumText, "legacy:tri")

    def test_tri_and_layer_count_round_trip(self):
        """④ legacy→tri→legacy 與 2→4→2，各自都要回到原文字。"""
        before = self._textF()
        tw.thSetWaveTriModeF(self.root, 1)
        self.assertNotEqual(self._textF(), before)
        tw.thSetWaveTriModeF(self.root, 1, enabled=False)
        self.assertEqual(self._textF(), before, "tri 往返後沒有回到 legacy 原文")
        tw.thSetWaveLayersF(self.root, 4)
        self.assertIn("$amp4", self._textF())
        tw.thSetWaveLayersF(self.root, 2)
        self.assertEqual(self._textF(), before, "2→4→2 後沒有回到原文")
        self.assertEqual(tw.thGetTentacleWaveInfoF(self.root)["tri"], [])

    def test_tri_switch_seeds_amps_from_legacy(self):
        """切到三軸時三軸振幅都是 0 就照 legacy 補一組（2026-11-14 使用者回報預覽沒反應）。"""
        legacyAmp = cmds.getAttr(self.root + ".waveAmp")
        self.assertGreater(legacyAmp, 0.0)
        out = tw.thSetWaveTriModeF(self.root, 1)
        self.assertTrue(out["seededAmps"], "三軸振幅全 0 時要補值，否則相位轉了也不會動")
        for name in out["seededAmps"]:
            self.assertAlmostEqual(cmds.getAttr("%s.%s" % (self.root, name)),
                                   legacyAmp, places=6)
        # 補完之後：只轉相位就要看得到動作
        for axis in "XYZ":
            cmds.setAttr("%s.wavePhase%s" % (self.root, axis), 45.0)
        cmds.currentTime(1)
        cmds.dgdirty(a=True)
        self.assertGreater(
            max(abs(cmds.getAttr("%s.rotate%s" % (c, a)))
                for c in self.controls for a in "XYZ"), 0.1)

    def test_tri_switch_keeps_user_amps(self):
        """三軸已有非 0 值時不覆蓋（第二次切過去要保留使用者調過的值）。"""
        tw.thSetWaveTriModeF(self.root, 1)
        cmds.setAttr(self.root + ".waveAmpX", 3.5)
        cmds.setAttr(self.root + ".waveAmpY", 0.0)
        cmds.setAttr(self.root + ".waveAmpZ", 0.0)
        tw.thSetWaveTriModeF(self.root, 1, enabled=False)
        out = tw.thSetWaveTriModeF(self.root, 1)
        self.assertEqual(out["seededAmps"], [])
        self.assertAlmostEqual(cmds.getAttr(self.root + ".waveAmpX"), 3.5, places=6)
        self.assertAlmostEqual(cmds.getAttr(self.root + ".waveAmpY"), 0.0, places=6)


        """⑤ 三軸開關不影響 driven 目標（direct 仍是控制器本身）。"""
        tw.thSetWaveTriModeF(self.root, 1)
        info = tw.thRebuildTentacleWaveF(self.root)
        self.assertFalse([p for p in info["driven"] if "_grp3" in p])
        self.assertEqual([n.split("|")[-1] for n in info["groups"]],
                         [c.split("|")[-1] for c in self.controls])


class TestTentacleWaveBake(unittest.TestCase):
    """烘焙：把波動結果寫成 rotate key，暫停表達式；清除要完整還原。

    2026-11-14 使用者要求「增加與觸手跟隨相同的烘焙功能」。
    """

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.root, self.groups, self.controls = _buildChainF(prefix="tb", count=5)
        self.info = tw.thAddTentacleWaveF(self.root, controls=self.controls)
        self.expr = self.info["expression"]
        self.legacyText = cmds.expression(self.expr, q=True, s=True)
        # 相位在 1–24 之間動起來（不然烘焙會被「靜止」擋下）
        for frame, value in ((1, 0.0), (24, 180.0)):
            cmds.currentTime(frame)
            cmds.setKeyframe(self.root, at="wavePhase", t=frame, v=value)
        cmds.currentTime(1)

    def tearDown(self):
        if self.root and cmds.objExists(self.root):
            try:
                tw.thClearTentacleWaveBakeF(self.root)
            except Exception:
                pass
            tw.thRemoveTentacleWaveF(self.root)
        for node in (cmds.ls("tb_*", long=False) or []):
            if cmds.objExists(node):
                try:
                    cmds.delete(node)
                except RuntimeError:
                    pass
        cmds.currentUnit(time=self.oldFps)

    def _targetsF(self):
        return [g for g in (self.info.get("groups") or []) if cmds.objExists(g)]

    def test_bake_writes_keys_and_pauses_expression(self):
        out = tw.thBakeTentacleWaveF(self.root, 1, 24)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["start"], 1)
        self.assertEqual(out["end"], 24)
        self.assertEqual(out["frames"], 24)
        info = tw.thGetTentacleWaveInfoF(self.root)
        self.assertTrue(info.get("bake"), "meta 要記一份烘焙狀態")
        self.assertEqual(info["bake"]["start"], 1)
        # 表達式暫停：內容變註解、節點還在（meta 才不會一起消失）
        text = cmds.expression(self.expr, q=True, s=True)
        self.assertIn("paused by thBakeTentacleWaveF", text)
        for target in self._targetsF():
            for axis in ("rotateX", "rotateY", "rotateZ"):
                times = cmds.keyframe(target, at=axis, q=True, timeChange=True) or []
                self.assertEqual(len(times), 24, "%s.%s" % (target, axis))
        # 暫停後播放真的照 key 走（不再被表達式覆寫）
        cmds.currentTime(1)
        first = [cmds.getAttr("%s.rotateX" % t) for t in self._targetsF()]
        cmds.currentTime(24)
        last = [cmds.getAttr("%s.rotateX" % t) for t in self._targetsF()]
        self.assertNotEqual([round(v, 4) for v in first],
                            [round(v, 4) for v in last])

    def test_bake_refuses_static(self):
        """相位沒動＝烘出來是靜止的，要明確拒絕而不是寫一堆同樣的 key。"""
        cmds.cutKey(self.root, at="wavePhase", t=(1, 24), clear=True)
        cmds.setAttr(self.root + ".wavePhase", 0.0)
        out = tw.thBakeTentacleWaveF(self.root, 1, 24)
        self.assertFalse(out["ok"])
        self.assertEqual(out["reason"], "static")
        self.assertFalse(tw.thGetTentacleWaveInfoF(self.root).get("bake"))

    def test_bake_refuses_twice(self):
        self.assertTrue(tw.thBakeTentacleWaveF(self.root, 1, 12)["ok"])
        again = tw.thBakeTentacleWaveF(self.root, 1, 12)
        self.assertFalse(again["ok"])
        self.assertEqual(again["reason"], "bake_exists")

    def test_clear_restores_expression_and_keys(self):
        tw.thBakeTentacleWaveF(self.root, 1, 24)
        out = tw.thClearTentacleWaveBakeF(self.root)
        self.assertTrue(out["cleared"])
        self.assertFalse(tw.thGetTentacleWaveInfoF(self.root).get("bake"))
        self.assertEqual(cmds.expression(self.expr, q=True, s=True),
                         self.legacyText, "清除後表達式要逐位元還原")
        for target in self._targetsF():
            for axis in ("rotateX", "rotateY", "rotateZ"):
                times = cmds.keyframe(target, at=axis, q=True, timeChange=True) or []
                self.assertEqual(len(times), 0, "%s.%s 殘留 key" % (target, axis))

    def test_key_phase_writes_two_keys_per_layer(self):
        """「建立相位動畫」：每層從自己的值走 360°，相位差不會被抹掉。"""
        cmds.setAttr(self.root + ".wavePhase", 30.0)
        out = tw.thKeyTentacleWavePhaseF(self.root, 1, 24)
        self.assertTrue(out["ok"])
        self.assertIn("wavePhase", out["attrs"])
        times = cmds.keyframe(self.root, at="wavePhase", q=True, timeChange=True) or []
        self.assertEqual(times, [1.0, 24.0])
        values = cmds.keyframe(self.root, at="wavePhase", q=True, valueChange=True) or []
        self.assertAlmostEqual(values[0], 30.0, places=6)
        self.assertAlmostEqual(values[1], 390.0, places=6)

    def test_key_phase_enables_bake(self):
        """打了相位動畫之後，同一段烘焙就不該再被判成靜止。"""
        cmds.cutKey(self.root, at="wavePhase", t=(1, 24), clear=True)
        cmds.setAttr(self.root + ".wavePhase", 0.0)
        self.assertEqual(tw.thBakeTentacleWaveF(self.root, 1, 12)["reason"], "static")
        tw.thKeyTentacleWavePhaseF(self.root, 1, 12)
        out = tw.thBakeTentacleWaveF(self.root, 1, 12)
        self.assertTrue(out["ok"], out)

    def test_key_phase_uses_preview_speed(self):
        """照「預覽速度」（度／格）算：總角度＝速度 × 格數（2026-11-14 使用者要求）。"""
        out = tw.thKeyTentacleWavePhaseF(self.root, 1, 25, degreesPerFrame=15)
        self.assertAlmostEqual(out["swing"], 360.0, places=6)
        startValue = (cmds.keyframe(self.root, at="wavePhase", q=True, t=(1, 1),
                                    valueChange=True) or [0])[0]
        endValue = (cmds.keyframe(self.root, at="wavePhase", q=True, t=(25, 25),
                                  valueChange=True) or [0])[0]
        self.assertAlmostEqual(endValue - startValue, 360.0, places=6)

        out2 = tw.thKeyTentacleWavePhaseF(self.root, 1, 13, degreesPerFrame=15)
        self.assertAlmostEqual(out2["swing"], 180.0, places=6)

        out3 = tw.thKeyTentacleWavePhaseF(self.root, 1, 25, degreesPerFrame=6)
        self.assertAlmostEqual(out3["swing"], 144.0, places=6)

    def test_key_phase_rejects_zero_speed(self):
        with self.assertRaises(ValueError) as ctx:
            tw.thKeyTentacleWavePhaseF(self.root, 1, 25, degreesPerFrame=0)
        self.assertIn("速度是 0", str(ctx.exception))

    def test_key_phase_covers_tri_axes(self):
        tw.thSetWaveTriModeF(self.root, 1)
        tw.thKeyTentacleWavePhaseF(self.root, 1, 12)
        for axis in "XYZ":
            name = "wavePhase" + axis
            times = cmds.keyframe(self.root, at=name, q=True, timeChange=True) or []
            self.assertEqual(times, [1.0, 12.0], name)

    def test_key_phase_range_must_span_two_frames(self):
        with self.assertRaises(ValueError):
            tw.thKeyTentacleWavePhaseF(self.root, 5, 5)

    def test_remove_refuses_while_baked(self):
        """有烘焙時「移除」要擋：key 在 _wave 群組上，拆群組會讓 key 默默消失。"""
        tw.thBakeTentacleWaveF(self.root, 1, 12)
        with self.assertRaises(RuntimeError) as ctx:
            tw.thRemoveTentacleWaveF(self.root)
        self.assertIn("清除烘焙", str(ctx.exception))
        # clearBake=True（＝「移除全部」）可以整批拆
        self.assertTrue(tw.thRemoveTentacleWaveF(self.root, clearBake=True))

    def test_bake_to_anim_layer_and_clear(self):
        out = tw.thBakeTentacleWaveF(self.root, 1, 12, layer=True)
        self.assertTrue(out["ok"], out)
        layer = out["layer"]
        self.assertTrue(layer and cmds.objExists(layer))
        self.assertEqual(cmds.nodeType(layer), "animLayer")
        # key 只寫進烘焙那一層：anim layer 的屬性清單要有 target.rotate
        target = self._targetsF()[0]
        layerAttrs = cmds.animLayer(layer, q=True, attribute=True) or []
        self.assertTrue(
            any(a.startswith("%s.rotate" % target) or a == "%s.rotate" % target
                for a in layerAttrs),
            "烘焙層要接管 %s.rotate（拿到 %s）" % (target, layerAttrs[:4]))
        cleared = tw.thClearTentacleWaveBakeF(self.root)
        self.assertTrue(cleared["cleared"])
        self.assertFalse(cmds.objExists(layer), "清除時整層刪掉")
        self.assertEqual(cmds.expression(self.expr, q=True, s=True), self.legacyText)


class TestTentacleWaveLayerContracts(unittest.TestCase):
    """layer 模式的「交回 UI 的東西」契約（2026-11-13 秘書退件）。

    退件兩點，缺一不算過：
      1. layer 安裝後回傳的 controls／root 必須是**現在有效**的路徑——插過
         _wave 群組後舊路徑已失效，UI 拿它去查會誤判「未掛載」、按移除也拆不掉。
      2. 兩種模式移除結果一致：表達式、群組、wave* 屬性都不留。
    """

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.chains = []
        self.groupNames = ["dupgroup1", "dupgroup2"]

    def tearDown(self):
        for controls in self.chains:
            for ctrl in controls:
                if cmds.objExists(ctrl):
                    try:
                        tw.thRemoveTentacleWaveF(ctrl)
                    except Exception:
                        pass
        for name in self.groupNames:
            if cmds.objExists(name):
                cmds.delete(name)
        cmds.currentUnit(time=self.oldFps)

    def _buildDuplicateF(self, groupName, count=4, spacing=2.0):
        """在 groupName 底下建一條鏈；葉名固定 ctrl0…，兩份可以完全同名。"""
        holder = cmds.createNode("transform", n=groupName)
        prevJoint = None
        controls = []
        for index in range(count):
            name = "ctrl%d" % index
            if prevJoint is None:
                grp1 = cmds.createNode("transform", n=name + "_grp1", p=holder)
            else:
                grp1 = cmds.createNode("transform", n=name + "_grp1", p=prevJoint)
            grp2 = cmds.createNode("transform", n=name + "_grp2", p=grp1)
            grp3 = cmds.createNode("transform", n=name + "_grp3", p=grp2)
            ctrl = cmds.circle(n="tmp_%s_%02d" % (groupName, index), ch=False)[0]
            cmds.parent(ctrl, grp3, relative=True)
            ctrl = cmds.rename(ctrl, name)
            cmds.setAttr(grp1 + ".translateZ", 8.0 if index == 0 else -spacing)
            prevJoint = cmds.createNode("joint", n="fp%d" % index, p=ctrl)
            # 回完整路徑：兩份 rig 同名時，短名一定歧義
            controls.append(cmds.ls(ctrl, long=True)[0])
        self.chains.append(controls)
        return controls

    def _waveGroupsF(self, prefix):
        return [n for n in (cmds.ls("*_wave*", type="transform", long=True) or [])
                if prefix in n]

    def test_layer_returns_live_paths_and_removes_clean(self):
        root, _groups, controls = _buildChainF(prefix="lc", count=4)
        self.chains.append(controls)
        info = tw.thAddTentacleWaveF(controls=controls, createGroup=True)
        try:
            self.assertEqual(info["mode"], "layer")
            self.assertTrue(cmds.objExists(info["root"]), info["root"])
            for ctrl in info["controls"]:
                self.assertTrue(cmds.objExists(ctrl), ctrl)
            # UI 就是拿 controls[0] 當根：它必須找得到同一條波動
            self.assertIsNotNone(tw.thGetTentacleWaveInfoF(info["controls"][0]))
            self.assertEqual(
                tw.thGetTentacleWaveInfoF(info["controls"][0])["expression"],
                info["expression"])
            # 移除：用 UI 會傳的那個路徑（controls[0]）
            self.assertTrue(tw.thRemoveTentacleWaveF(info["controls"][0]))
            self.assertEqual(cmds.ls(type="expression") or [], [])
            self.assertEqual(self._waveGroupsF("lc"), [])
            for name in tw.ALL_ATTR_NAMES + (tw.LAYER_COUNT_ATTR,):
                self.assertFalse(
                    cmds.attributeQuery(name, n=info["controls"][0], ex=True), name)
        finally:
            for ctrl in controls:
                if cmds.objExists(ctrl) and \
                        cmds.attributeQuery("waveAmp", n=ctrl, ex=True):
                    tw.thRemoveTentacleWaveF(ctrl)
            leftover = cmds.ls("lc_*", type="transform") or []
            if leftover:
                cmds.delete(leftover)

    def test_layer_and_direct_remove_the_same(self):
        """兩種模式移除後都：0 表達式、0 _wave 群組、0 wave* 屬性。"""
        for mode in ("direct", "layer"):
            root, _groups, controls = _buildChainF(prefix="cmp", count=3)
            info = tw.thAddTentacleWaveF(controls=controls,
                                         createGroup=(mode == "layer"))
            self.assertEqual(info["mode"], mode)
            rootNow = info["controls"][0]
            self.assertTrue(tw.thRemoveTentacleWaveF(rootNow))
            self.assertEqual(cmds.ls(type="expression") or [], [], mode)
            self.assertEqual(self._waveGroupsF("cmp"), [], mode)
            for name in tw.ALL_ATTR_NAMES + (tw.LAYER_COUNT_ATTR,):
                self.assertFalse(cmds.attributeQuery(name, n=rootNow, ex=True),
                                 "%s：%s 沒刪" % (mode, name))
            leftover = cmds.ls("cmp_*", type="transform") or []
            if leftover:
                cmds.delete(leftover)

    def test_layer_group_names_are_short(self):
        controls = self._buildDuplicateF("dupgroup2", count=3)
        info = tw.thAddTentacleWaveF(controls=controls, createGroup=True)
        for name in info["created"]:
            leaf = name.split("|")[-1]
            self.assertLess(len(leaf), 24, "%s 太長（整條路徑塞進名字）" % leaf)
            self.assertNotIn("_grp1_", leaf, leaf)
        self.assertEqual(len(info["created"]), 3)

    def test_same_named_rigs_are_isolated(self):
        """兩份葉名相同的 rig：各裝一條，驅動與移除互不影響。"""
        chainA = self._buildDuplicateF("dupgroup1", count=4)
        chainB = self._buildDuplicateF("dupgroup2", count=4)
        infoA = tw.thAddTentacleWaveF(controls=chainA, waveAmp=0.0, waveLength=20.0,
                                      wavePhase=90.0)
        infoB = tw.thAddTentacleWaveF(controls=chainB, createGroup=True,
                                      waveAmp=6.0, waveLength=20.0, wavePhase=90.0)
        self.assertNotEqual(infoA["expression"], infoB["expression"])
        self.assertEqual(len(self._waveGroupsF("dupgroup1")), 0)
        self.assertEqual(len(self._waveGroupsF("dupgroup2")), 4)
        drivenB = [p for p in infoB["driven"] if cmds.objExists(p)]
        self.assertEqual(len(drivenB), len(infoB["driven"]))
        self.assertGreater(max(abs(cmds.getAttr(p)) for p in drivenB), 0.1)
        # 另一份（direct）的對應群組仍是 0
        for plug in infoA["driven"]:
            if "rotate" in plug:
                self.assertAlmostEqual(cmds.getAttr(plug), 0.0, places=6)
        # 移除 B，A 完好
        self.assertTrue(tw.thRemoveTentacleWaveF(infoB["controls"][0]))
        self.assertEqual(self._waveGroupsF("dupgroup2"), [])
        self.assertIsNotNone(tw.thGetTentacleWaveInfoF(infoA["controls"][0]))
        self.assertTrue(cmds.attributeQuery("waveAmp", n=chainA[0], ex=True))
        self.assertTrue(tw.thRemoveTentacleWaveF(chainA[0]))
        for ctrl in chainA:
            self.assertFalse(cmds.attributeQuery("waveAmp", n=ctrl, ex=True))

    def test_layer_survives_rename(self):
        """節點改名後仍找得到波動（meta 存 UUID），也拆得掉。"""
        controls = self._buildDuplicateF("dupgroup2", count=3)
        info = tw.thAddTentacleWaveF(controls=controls, createGroup=True)
        rootPath = info["controls"][0]
        renamed = cmds.rename(rootPath, "ctrl0_renamed")
        found = tw.thGetTentacleWaveInfoF(renamed)
        self.assertIsNotNone(found)
        self.assertEqual(found["expression"], info["expression"])
        self.assertTrue(tw.thRemoveTentacleWaveF(renamed))
        self.assertFalse(cmds.attributeQuery("waveAmp", n=renamed, ex=True))

    def test_ambiguous_short_name_raises(self):
        """同名場景傳短名 → 明確報錯並列候選，不亂挑（命名硬規則）。"""
        self._buildDuplicateF("dupgroup1", count=3)
        self._buildDuplicateF("dupgroup2", count=3)
        with self.assertRaises(ValueError) as ctx:
            tw.thAddTentacleWaveF(controls=["ctrl0", "ctrl1"], waveAmp=5.0)
        self.assertIn("重複", str(ctx.exception))
        self.assertIn("dupgroup", str(ctx.exception))

    def test_remove_missing_node_raises(self):
        with self.assertRaises(ValueError):
            tw.thRemoveTentacleWaveF("|nope|still_nope|ctrl_that_is_gone")


class TestTentacleWaveInstalled(unittest.TestCase):
    """「場景中已安裝的效果」：掃描與全部移除（2026-11-14 使用者要求）。

    面板要能列出場景裡每一套波動、也要能一次全拆；這兩個公開函式就是它的
    資料來源，UI 只負責畫。驗收重點：同名／改名／layer 搬過路徑都認得，
    而且拆完不留表達式、群組、wave* 屬性。
    """

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.roots = []
        self.prefixes = ["ia", "ib"]

    def tearDown(self):
        for root in self.roots:
            if cmds.objExists(root):
                try:
                    tw.thRemoveTentacleWaveF(root)
                except Exception:
                    pass
        tw.thRemoveAllTentacleWavesF()
        for prefix in self.prefixes:
            for node in (cmds.ls(prefix + "_*", long=False) or []) + \
                    (cmds.ls(prefix + "_*", long=True) or []):
                if cmds.objExists(node):
                    try:
                        cmds.delete(node)
                    except RuntimeError:
                        pass
        cmds.currentUnit(time=self.oldFps)

    def _installF(self, prefix, count=5, **kwargs):
        root, _groups, controls = _buildChainF(prefix=prefix, count=count)
        info = tw.thAddTentacleWaveF(root, controls=controls, **kwargs)
        self.roots.append(info["root"])
        return info

    def test_scan_lists_every_installed_chain_once(self):
        infoA = self._installF("ia")
        infoB = self._installF("ib", waveAmp=6.0)
        installed = tw.thGetInstalledTentacleWaveRootsF()
        self.assertEqual(len(installed), 2, installed)
        self.assertEqual(installed, sorted(installed))
        for info in (infoA, infoB):
            root = info["controls"][0]
            full = (cmds.ls(root, long=True) or [root])[0]
            self.assertEqual(installed.count(full), 1, full)
        # 兩套各自的設定互不干擾
        self.assertAlmostEqual(cmds.getAttr(infoB["controls"][0] + ".waveAmp"), 6.0)

    def test_scan_ignores_expressions_without_meta(self):
        self.assertEqual(tw.thGetInstalledTentacleWaveRootsF(), [])
        cmds.expression(n="not_a_wave", s="float $x = 1;")
        try:
            self.assertEqual(tw.thGetInstalledTentacleWaveRootsF(), [])
            self._installF("ia")
            installed = tw.thGetInstalledTentacleWaveRootsF()
            self.assertEqual(len(installed), 1, installed)
            self.assertNotIn("not_a_wave", installed)
        finally:
            if cmds.objExists("not_a_wave"):
                cmds.delete("not_a_wave")

    def test_scan_follows_layer_root(self):
        """layer 模式會把控制器搬進 _wave 群組：掃描回的必須是現在路徑。"""
        self._installF("ia", count=4, createGroup=True)
        installed = tw.thGetInstalledTentacleWaveRootsF()
        self.assertEqual(len(installed), 1, installed)
        # 根已經被搬進自動建立的 _wave 群組，舊路徑（沒有 _wave）已失效
        self.assertIn("_wave", installed[0])
        self.assertIsNotNone(tw.thGetTentacleWaveInfoF(installed[0]))

    def test_remove_all_clears_scene(self):
        infoA = self._installF("ia")
        infoB = self._installF("ib")
        expressions = [infoA["expression"], infoB["expression"]]
        result = tw.thRemoveAllTentacleWavesF()
        self.assertEqual(result["count"], 2, result)
        self.assertEqual(result["failed"], [])
        self.assertEqual(result["remaining"], [])
        self.assertEqual(tw.thGetInstalledTentacleWaveRootsF(), [])
        for expr in expressions:
            self.assertFalse(cmds.objExists(expr), expr)
        for info in (infoA, infoB):
            for ctrl in info["controls"]:
                self.assertTrue(cmds.objExists(ctrl), ctrl)
                self.assertFalse(
                    cmds.attributeQuery("waveAmp", n=ctrl, ex=True), ctrl)
        self.assertEqual(
            cmds.ls("ia_*_wave*", "ib_*_wave*", type="transform") or [], [])

    def test_remove_all_on_empty_scene(self):
        result = tw.thRemoveAllTentacleWavesF()
        if tw.thGetInstalledTentacleWaveRootsF():
            self.skipTest("場景本來就有別人的波動安裝，不動它")
        self.assertEqual(result["count"], 0, result)
        self.assertTrue(result["ok"])
        self.assertEqual(result["remaining"], [])




class TestTentacleWaveReplaceAndFixes(unittest.TestCase):
    """2026-12 整合前修正：replace 保留現況、tri/seed、bake 防護、回滾、orphan。"""

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")

    def tearDown(self):
        try:
            tw.thRemoveAllTentacleWavesF()
        except Exception:
            pass
        for prefix in ("rp", "rp2", "tr", "trans", "ts", "trb", "trb2", "tcl", "tor"):
            for node in (cmds.ls(prefix + "_*", long=False) or []):
                if cmds.objExists(node):
                    try:
                        cmds.delete(node)
                    except RuntimeError:
                        pass
        cmds.currentUnit(time=self.oldFps)

    def test_replace_preserves_layers_tri_values_and_phase_keys(self):
        root, _groups, controls = _buildChainF(prefix="rp", count=4)
        first = tw.thAddTentacleWaveF(root, controls=controls, layers=4, tri=[1])
        self.assertEqual(first["layers"], 4)
        self.assertEqual(first["tri"], [1])
        cmds.setAttr(root + ".waveAmp", 12.5)
        cmds.setAttr(root + ".wave3Amp", 4.2)
        cmds.setAttr(root + ".waveAmpX", 7.5)
        cmds.setAttr(root + ".wave2Phase", 33.0)
        cmds.setKeyframe(root + ".wavePhase", time=1, value=10.0)
        cmds.setKeyframe(root + ".wavePhase", time=12, value=20.0)
        cmds.setKeyframe(root + ".wave2Phase", time=1, value=33.0)
        phaseKeys = list(zip(cmds.keyframe(root, at="wavePhase", q=True, timeChange=True),
                             cmds.keyframe(root, at="wavePhase", q=True, valueChange=True)))
        root2 = cmds.ls(root, long=True)[0]
        phaseKeys2 = list(zip(cmds.keyframe(root2, at="wavePhase", q=True, timeChange=True),
                              cmds.keyframe(root2, at="wavePhase", q=True, valueChange=True)))

        second = tw.thAddTentacleWaveF(root, controls=controls, replace=True)
        self.assertEqual(second["layers"], 4)
        self.assertEqual(second["tri"], [1])
        self.assertEqual(second["axis"], first["axis"])
        self.assertEqual(second["channel"], "rotate")
        # 值與所有 wave* 相位 key 都保留（沒被 deleteAttr 洗掉）
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmp"), 12.5, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wave3Amp"), 4.2, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmpX"), 7.5, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wave2Phase", time=1), 33.0, places=5)
        self.assertEqual(phaseKeys2, list(zip(
            cmds.keyframe(root2, at="wavePhase", q=True, timeChange=True),
            cmds.keyframe(root2, at="wavePhase", q=True, valueChange=True))))
        self.assertTrue(phaseKeys)

        # 不給 controls 的 replace 也保留 4 層/tri
        third = tw.thAddTentacleWaveF(root, replace=True)
        self.assertEqual(third["layers"], 4)
        self.assertEqual(third["tri"], [1])

    def test_mid_failure_new_install_cleans_attrs_groups_expression(self):
        from unittest import mock
        root, _groups, controls = _buildChainF(prefix="rp2", count=3)
        with mock.patch.object(tw, "_writeExpressionTextF",
                               side_effect=RuntimeError("boom")):
            with self.assertRaises(RuntimeError):
                tw.thAddTentacleWaveF(root, controls=controls,
                                      createGroup=True)
        self.assertFalse(cmds.attributeQuery("waveAmp", n=root, ex=True))
        self.assertEqual(cmds.ls("rp2_*_wave*", type="transform") or [], [])
        for ctrl in controls:
            parent = cmds.listRelatives(ctrl, p=True) or []
            self.assertFalse(parent and parent[0].endswith("_wave"), parent)

    def test_tri_legacy_without_axis_attr_and_translate_preblocked(self):
        root, _groups, controls = _buildChainF(prefix="tr", count=3)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        before = cmds.expression(info["expression"], q=True, s=True)
        self.assertFalse(cmds.attributeQuery("waveAxisMode", n=root, ex=True))
        out = tw.thSetWaveTriModeF(root, 1, enabled=False)
        self.assertFalse(out["enabled"])
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), before)

        root2, _groups2, controls2 = _buildChainF(prefix="trans", count=3)
        try:
            info2 = tw.thAddTentacleWaveF(
                root2, controls=controls2, channel="translate",
                axis="x", checkAxis=False)
            with self.assertRaises(ValueError):
                tw.thSetWaveTriModeF(root2, 1, enabled=True)
            self.assertFalse(cmds.attributeQuery("waveAmpX", n=root2, ex=True))
            self.assertFalse(cmds.attributeQuery("waveAxisMode", n=root2, ex=True))
            self.assertTrue(cmds.objExists(info2["expression"]))
        finally:
            tw.thRemoveTentacleWaveF(root2)

    def test_seed_tri_uses_actual_axis_and_migrates_phase(self):
        root, _groups, controls = _buildChainF(prefix="ts", count=4)
        info = tw.thAddTentacleWaveF(root, controls=controls, axis="x")
        vert = info["axis"][0].upper()
        remaining = [a for a in "XYZ" if a != vert]
        if info.get("chainAxis") and info["chainAxis"].upper() in remaining:
            remaining.remove(info["chainAxis"].upper())
        side = remaining[0]
        cmds.setAttr(root + ".waveAmp", 9.0)
        cmds.setAttr(root + ".waveAxis", 2)  # both = vert + side
        cmds.setAttr(root + ".wavePhase", 37.0)
        out = tw.thSetWaveTriModeF(root, 1, enabled=True)
        self.assertEqual(set(out["seededAmps"]),
                         {"waveAmp" + vert, "waveAmp" + side})
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmp" + vert), 9.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmp" + side), 9.0, places=5)
        other = [a for a in "XYZ" if a not in (vert, side)][0]
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmp" + other), 0.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wavePhase" + vert), 37.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wavePhase" + side), 37.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wavePhase" + other), 0.0, places=5)

    def test_bake_blocks_rebuild_layer_and_tri_changes(self):
        root, _groups, controls = _buildChainF(prefix="trb", count=4)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        for frame, value in ((1, 0.0), (12, 180.0)):
            cmds.currentTime(frame)
            cmds.setKeyframe(root, at="wavePhase", t=frame, v=value)
        cmds.currentTime(1)
        self.assertTrue(tw.thBakeTentacleWaveF(root, 1, 12)["ok"])
        paused = cmds.expression(info["expression"], q=True, s=True)
        with self.assertRaises(RuntimeError):
            tw.thRebuildTentacleWaveF(root)
        with self.assertRaises(RuntimeError):
            tw.thSetWaveLayersF(root, 3)
        with self.assertRaises(RuntimeError):
            tw.thSetWaveTriModeF(root, 1, enabled=True)
        self.assertTrue(tw.thGetTentacleWaveInfoF(root).get("bake"))
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), paused)
        self.assertEqual(cmds.getAttr(root + ".waveLayerCount")
                         if cmds.attributeQuery("waveLayerCount", n=root, ex=True) else 2, 2)
        self.assertFalse(cmds.attributeQuery("waveAxisMode", n=root, ex=True))

    def test_rebuild_rolls_back_expression_and_meta_on_failure(self):
        from unittest import mock
        root, _groups, controls = _buildChainF(prefix="trb2", count=3)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        beforeText = cmds.expression(info["expression"], q=True, s=True)
        beforeMeta = tw._readMetaF(info["expression"])
        original = tw._writeMetaF
        calls = {"n": 0}

        def flaky(node, meta):
            calls["n"] += 1
            if calls["n"] == 1:
                raise RuntimeError("meta write fail")
            return original(node, meta)

        with mock.patch.object(tw, "_writeMetaF", side_effect=flaky):
            with self.assertRaises(RuntimeError):
                tw.thRebuildTentacleWaveF(root)
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), beforeText)
        self.assertEqual(tw._readMetaF(info["expression"]), beforeMeta)

    def test_public_api_none_root_raises_value_error(self):
        for fn, args in (
                (tw.thGetTentacleWaveInfoF, (None,)),
                (tw.thRemoveTentacleWaveF, (None,)),
                (tw.thClearTentacleWaveBakeF, (None,)),
                (tw.thKeyTentacleWavePhaseF, (None,)),
                (tw.thBakeTentacleWaveF, (None,))):
            with self.assertRaises(ValueError, msg=getattr(fn, "__name__", fn)):
                fn(*args)

    def test_remove_all_cleans_orphan_expression(self):
        expr = cmds.expression(n="thTentacleWave_orphan_probe", s="// orphan\n")
        cmds.addAttr(expr, ln=tw.META_ATTR, dt="string")
        cmds.setAttr(expr + "." + tw.META_ATTR, tw.json.dumps({
            "root": "gone_root_ctrl", "rootUuid": "00000000-0000-0000-0000-000000000000",
            "created": {}, "driven": []}), type="string")
        self.assertNotIn(expr, tw.thGetInstalledTentacleWaveRootsF())
        result = tw.thRemoveAllTentacleWavesF()
        self.assertEqual(result["failed"], [])
        self.assertFalse(cmds.objExists(expr))
        self.assertEqual(tw.thGetInstalledTentacleWaveRootsF(), [])




class TestTentacleWaveModeSwitch(unittest.TestCase):
    """replace 時 direct↔layer 四種組合都要真呼叫成功並保留值／key／層數／tri。"""

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.prefixes = []

    def tearDown(self):
        try:
            tw.thRemoveAllTentacleWavesF()
        except Exception:
            pass
        for prefix in self.prefixes:
            for node in (cmds.ls(prefix + "_*", long=False) or []):
                if cmds.objExists(node):
                    try:
                        cmds.delete(node)
                    except RuntimeError:
                        pass
        cmds.currentUnit(time=self.oldFps)

    def _caseF(self, initialGroup, targetGroup, prefix):
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=4)
        info0 = tw.thAddTentacleWaveF(root, controls=controls,
                                      createGroup=initialGroup, layers=3, tri=[1])
        self.assertEqual(info0["mode"], "layer" if initialGroup else "direct")
        cmds.setAttr(root + ".waveAmp", 11.0)
        cmds.setAttr(root + ".wave3Amp", 4.0)
        cmds.setAttr(root + ".waveAmpX", 6.0)
        for frame, value in ((1, 10.0), (12, 40.0)):
            cmds.setKeyframe(root, at="wavePhase", t=frame, v=value)
        rootFull = cmds.ls(root, long=True)[0]
        keysBefore = list(zip(
            cmds.keyframe(rootFull, at="wavePhase", q=True, timeChange=True),
            cmds.keyframe(rootFull, at="wavePhase", q=True, valueChange=True)))

        controlsNow = []
        for ctrl in info0["controls"]:
            found = cmds.ls(ctrl, long=True) or []
            controlsNow.append(found[0] if found else ctrl)
        groupsArg = None
        if not targetGroup:
            groupsArg = tw.thResolveWaveGroupsF(controlsNow)
        kwargs = dict(rootCtrl=controlsNow[0], controls=controlsNow,
                      createGroup=targetGroup, replace=True)
        if groupsArg is not None:
            kwargs["groups"] = groupsArg
        info1 = tw.thAddTentacleWaveF(**kwargs)

        self.assertEqual(info1["mode"], "layer" if targetGroup else "direct")
        if targetGroup:
            self.assertEqual(info1["targetKind"], "wave")
            self.assertEqual(len(info1["created"]), 4)
            for waveGroup in info1["created"]:
                self.assertTrue(waveGroup.endswith("_wave"))
                self.assertEqual(len(cmds.listRelatives(waveGroup, c=True) or []), 1)
        else:
            self.assertEqual(info1["targetKind"], "group" if groupsArg else "control")
            self.assertEqual(info1["created"], [])
            self.assertEqual(cmds.ls(prefix + "_*_wave*", type="transform") or [], [])
            for ctrl in info1["controls"]:
                parent = (cmds.listRelatives(ctrl, parent=True) or [None])[0]
                self.assertFalse(parent and parent.endswith("_wave"), (ctrl, parent))
            if groupsArg:
                self.assertEqual([tw._fullNameF(g) for g in info1["groups"]],
                                 [tw._fullNameF(g) for g in groupsArg])
            else:
                self.assertEqual([tw._fullNameF(g) for g in info1["groups"]],
                                 [tw._fullNameF(c) for c in info1["controls"]])

        infoCheck = tw.thGetTentacleWaveInfoF(info1["root"])
        self.assertIsNotNone(infoCheck)
        self.assertEqual(infoCheck["layers"], 3)
        self.assertEqual(infoCheck["tri"], [1])
        rootLive = info1["root"]
        self.assertAlmostEqual(cmds.getAttr(rootLive + ".waveAmp"), 11.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(rootLive + ".wave3Amp"), 4.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(rootLive + ".waveAmpX"), 6.0, places=5)
        rootFullNow = cmds.ls(rootLive, long=True)[0]
        keysAfter = list(zip(
            cmds.keyframe(rootFullNow, at="wavePhase", q=True, timeChange=True),
            cmds.keyframe(rootFullNow, at="wavePhase", q=True, valueChange=True)))
        self.assertEqual(keysAfter, keysBefore)
        self.assertTrue(cmds.objExists(info1["expression"]))

    def test_four_mode_create_group_combinations(self):
        for initial, target in ((True, True), (True, False),
                                (False, True), (False, False)):
            prefix = "mx%d%d" % (int(initial), int(target))
            with self.subTest(initial=initial, target=target):
                self._caseF(initial, target, prefix)


class TestTentacleWaveEdgeFixes(unittest.TestCase):
    """replace/bake/clear 失敗回滾與邊界測試。"""

    def setUp(self):
        self.oldFps = cmds.currentUnit(q=True, time=True)
        cmds.currentUnit(time="film")
        self.prefixes = []

    def tearDown(self):
        try:
            tw.thRemoveAllTentacleWavesF()
        except Exception:
            pass
        for prefix in self.prefixes:
            for node in (cmds.ls(prefix + "_*", long=False) or []):
                if cmds.objExists(node):
                    try:
                        cmds.delete(node)
                    except RuntimeError:
                        pass
        cmds.currentUnit(time=self.oldFps)

    def test_replace_failure_restores_values_and_pruned_attrs(self):
        from unittest import mock
        prefix = "rb"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=4)
        info = tw.thAddTentacleWaveF(root, controls=controls, layers=4, tri=[1])
        cmds.setAttr(root + ".waveAmp", 9.0)
        cmds.setAttr(root + ".wave3Amp", 5.0)
        cmds.setAttr(root + ".wave4Phase", 44.0)
        cmds.setKeyframe(root, at="wavePhase", t=1, v=5.0)
        cmds.setKeyframe(root, at="wavePhase", t=12, v=15.0)
        oldText = cmds.expression(info["expression"], q=True, s=True)
        oldMeta = tw._readMetaF(info["expression"])
        oldCount = cmds.getAttr(root + ".waveLayerCount")
        with mock.patch.object(tw, "_writeMetaF", side_effect=RuntimeError("meta fail")):
            with self.assertRaises(RuntimeError):
                tw.thAddTentacleWaveF(root, controls=controls, layers=2,
                                      waveAmp=99.0, replace=True)
        self.assertAlmostEqual(cmds.getAttr(root + ".waveAmp"), 9.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wave3Amp"), 5.0, places=5)
        self.assertAlmostEqual(cmds.getAttr(root + ".wave4Phase"), 44.0, places=5)
        for name in ("wave3Amp", "wave4Phase"):
            self.assertTrue(cmds.attributeQuery(name, n=root, ex=True), name)
        self.assertEqual(cmds.getAttr(root + ".waveLayerCount"), oldCount)
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), oldText)
        self.assertEqual(tw._readMetaF(info["expression"]), oldMeta)
        times = cmds.keyframe(root, at="wavePhase", q=True, timeChange=True) or []
        self.assertEqual(times, [1.0, 12.0])

    def test_replace_failure_direct_to_layer_and_layer_to_direct_rollback(self):
        from unittest import mock
        prefix = "rbg"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=3)
        info = tw.thAddTentacleWaveF(root, controls=controls, createGroup=False)
        oldText = cmds.expression(info["expression"], q=True, s=True)
        oldMeta = tw._readMetaF(info["expression"])
        with mock.patch.object(tw, "_writeMetaF", side_effect=RuntimeError("meta fail")):
            with self.assertRaises(RuntimeError):
                tw.thAddTentacleWaveF(root, controls=controls, createGroup=True,
                                      replace=True)
        self.assertEqual(cmds.ls(prefix + "_*_wave*", type="transform") or [], [])
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), oldText)
        self.assertEqual(tw._readMetaF(info["expression"]), oldMeta)

        # layer → direct 失敗：舊 _wave 群組與控制器包覆要接回去
        infoLayer = tw.thAddTentacleWaveF(root, controls=controls,
                                          createGroup=True, replace=True)
        layerRoot = infoLayer["root"]
        oldText2 = cmds.expression(infoLayer["expression"], q=True, s=True)
        oldCreated2 = set((tw._readMetaF(infoLayer["expression"]).get("created") or {}).keys())
        controlsNow = [cmds.ls(c, long=True)[0] for c in infoLayer["controls"]]
        with mock.patch.object(tw, "_writeMetaF", side_effect=RuntimeError("meta fail")):
            with self.assertRaises(RuntimeError):
                tw.thAddTentacleWaveF(rootCtrl=controlsNow[0], controls=controlsNow,
                                      createGroup=False, replace=True)
        self.assertEqual(cmds.expression(infoLayer["expression"], q=True, s=True), oldText2)
        metaNow = tw._readMetaF(infoLayer["expression"])
        self.assertEqual(metaNow.get("mode"), "layer")
        for waveGroup in oldCreated2:
            self.assertTrue(cmds.objExists(waveGroup), waveGroup)
        for ctrl in infoLayer["controls"]:
            parent = (cmds.listRelatives(ctrl, parent=True) or [None])[0]
            self.assertTrue(parent and parent.endswith("_wave"), (ctrl, parent))
        self.assertIsNotNone(tw.thGetTentacleWaveInfoF(layerRoot))

    def test_rebuild_meta_failure_removes_new_wave_groups(self):
        from unittest import mock
        prefix = "rbn"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=3)
        info = tw.thAddTentacleWaveF(root, controls=controls, createGroup=True)
        ctrl4, _grp3, _joint = _appendChainSegmentF(
            prefix=prefix, index=3, prevJoint=_lastJointF(prefix, 2))
        oldText = cmds.expression(info["expression"], q=True, s=True)
        oldMeta = tw._readMetaF(info["expression"])
        with mock.patch.object(tw, "_writeMetaF", side_effect=RuntimeError("meta fail")):
            with self.assertRaises(RuntimeError):
                tw.thRebuildTentacleWaveF(info["root"])
        parent = (cmds.listRelatives(ctrl4, parent=True) or [None])[0]
        self.assertFalse(parent and parent.endswith("_wave"), parent)
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), oldText)
        self.assertEqual(tw._readMetaF(info["expression"]), oldMeta)
        for waveGroup in (oldMeta.get("created") or {}):
            self.assertTrue(cmds.objExists(waveGroup), waveGroup)

    def test_clear_layer_bake_missing_layer_keeps_base_keys(self):
        prefix = "cbm"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=4)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        for frame, value in ((1, 0.0), (12, 180.0)):
            cmds.setKeyframe(root, at="wavePhase", t=frame, v=value)
        target = info["groups"][2]
        cmds.setKeyframe(target, at="rotateX", t=5, v=3.0)
        result = tw.thBakeTentacleWaveF(root, 1, 12, layer=True)
        self.assertTrue(result["ok"], result)
        layer = result["layer"]
        cmds.delete(layer)
        cleared = tw.thClearTentacleWaveBakeF(root)
        self.assertTrue(cleared["ok"])
        self.assertTrue(cleared.get("layerMissing"))
        times = cmds.keyframe(target, at="rotateX", q=True, timeChange=True) or []
        self.assertIn(5.0, times, "layer 不見時不可誤砍 Base key")
        self.assertFalse(tw.thGetTentacleWaveInfoF(root).get("bake"))

    def test_base_bake_failure_cleans_partial_keys_and_restores_expression(self):
        from unittest import mock
        prefix = "bbf"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=4)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        for frame, value in ((1, 0.0), (12, 180.0)):
            cmds.setKeyframe(root, at="wavePhase", t=frame, v=value)
        oldText = cmds.expression(info["expression"], q=True, s=True)
        with mock.patch.object(tw.cmds, "setKeyframe",
                               side_effect=RuntimeError("key fail")):
            with self.assertRaises(RuntimeError):
                tw.thBakeTentacleWaveF(root, 1, 12)
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), oldText)
        self.assertFalse(tw.thGetTentacleWaveInfoF(root).get("bake"))
        for target in info["groups"]:
            for axis in ("rotateX", "rotateY", "rotateZ"):
                times = cmds.keyframe(target, at=axis, q=True, timeChange=True) or []
                self.assertEqual(times, [], "%s.%s 殘留 key" % (target, axis))

    def test_layer_bake_name_conflict_with_non_anim_layer_node(self):
        prefix = "bcl"
        self.prefixes.append(prefix)
        root, _groups, controls = _buildChainF(prefix=prefix, count=3)
        info = tw.thAddTentacleWaveF(root, controls=controls)
        for frame, value in ((1, 0.0), (12, 180.0)):
            cmds.setKeyframe(root, at="wavePhase", t=frame, v=value)
        name = tw._shortNameF(root) + "_waveBake"
        clash = cmds.createNode("transform", name=name)
        oldText = cmds.expression(info["expression"], q=True, s=True)
        with self.assertRaises(RuntimeError) as ctx:
            tw.thBakeTentacleWaveF(root, 1, 12, layer=True)
        self.assertIn("佔用", str(ctx.exception))
        self.assertTrue(cmds.objExists(clash))
        self.assertEqual(cmds.expression(info["expression"], q=True, s=True), oldText)
        self.assertFalse(tw.thGetTentacleWaveInfoF(root).get("bake"))


if __name__ == "__main__":
    unittest.main()
