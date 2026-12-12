# -*- coding:utf-8 -*-
"""Slice 5：權重複製（ThCopySkinAndWeight）與權重規範（ThCopyWeightApi）。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
skinCluster 建立參數、四種複製模式的 sa/ia、三種列表形狀、
權重數值、maxInfluences 與 undo。重構後這些都不可變。
"""
import os
import sys
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

IA_BY_MODE = {'closestJoint': 'closestJoint', 'oneToOne': 'oneToOne',
              'name': 'name', 'uv': 'closestJoint'}


class _SceneCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def spyCopyWeightsF(self):
        """記錄 copySkinWeights 的呼叫參數，仍呼叫真正的 Maya 指令。"""
        records = []
        orig = cmds.copySkinWeights

        def spy(*args, **kwargs):
            records.append((args, dict(kwargs)))
            return orig(*args, **kwargs)

        cmds.copySkinWeights = spy
        self.addCleanup(setattr, cmds, 'copySkinWeights', orig)
        return records

    def spySkinClusterF(self):
        """記錄 skinCluster 的呼叫參數，仍呼叫真正的 Maya 指令。"""
        records = []
        orig = cmds.skinCluster

        def spy(*args, **kwargs):
            records.append((args, dict(kwargs)))
            return orig(*args, **kwargs)

        cmds.skinCluster = spy
        self.addCleanup(setattr, cmds, 'skinCluster', orig)
        return records

    def pairF(self, skinDst=True):
        joints = h.jointChainF(3)
        src = h.polyCubeF('src')
        dst = h.polyCubeF('dst')
        h.skinClusterF(src, joints)
        h.gradientSkinF(src, joints)
        if skinDst:
            h.skinClusterF(dst, joints)
        return joints, src, dst

    def assertCopyCallF(self, record, ref, obj, mode, uv=None):
        args, kwargs = record
        self.assertEqual(list(args), [ref, obj])
        expected = {'nm': True, 'sa': 'closestPoint', 'ia': IA_BY_MODE[mode]}
        if uv is not None:
            expected['uv'] = uv
        self.assertEqual(kwargs, expected)


class TestSkinCreationContract(_SceneCase):
    def test_copy_skin_uses_documented_skincluster_params(self):
        joints, src, dst = self.pairF(skinDst=False)
        records = self.spySkinClusterF()
        node = rig.ThCopySkinAndWeight([src], [dst]).copySkinF()

        creates = [(args, kwargs) for args, kwargs in records if 'mi' in kwargs]
        self.assertEqual(len(creates), 1)
        args, kwargs = creates[0]
        self.assertEqual(list(args), [joints, dst])
        self.assertEqual(kwargs, {'mi': 5, 'dr': 4.0, 'tsb': True})
        self.assertEqual(node, h.skinNodeF(dst))
        self.assertEqual(cmds.getAttr(node + '.maxInfluences'), 5)
        self.assertAlmostEqual(cmds.getAttr(node + '.dropoffRate'), 4.0)

    def test_copy_skin_keeps_existing_target_skincluster(self):
        joints, src, dst = self.pairF(skinDst=True)
        before = h.skinNodeF(dst)
        h.setVertexWeightF(dst, 0, {joints[1]: 1.0})
        records = self.spySkinClusterF()

        node = rig.ThCopySkinAndWeight([src], [dst]).copySkinF()

        creates = [(args, kwargs) for args, kwargs in records if 'mi' in kwargs]
        self.assertEqual(creates, [])
        self.assertEqual(node, before)
        self.assertEqual(h.skinNodeF(dst), before)
        self.assertEqual(h.skinWeightsF(dst)[0][joints[1]], 1.0)


class TestCopyWeightModes(_SceneCase):
    def test_closest_joint_calls(self):
        self.checkModeCallsF('closestJoint')

    def test_one_to_one_calls(self):
        self.checkModeCallsF('oneToOne')

    def test_name_calls(self):
        self.checkModeCallsF('name')

    def test_uv_calls(self):
        self.checkModeCallsF('uv')

    def checkModeCallsF(self, mode):
        joints, src, dst = self.pairF()
        dst2 = h.polyCubeF('dst2')
        h.skinClusterF(dst2, joints)

        # 1 ref -> 1 obj
        records = self.spyCopyWeightsF()
        rig.ThCopySkinAndWeight([src], [dst]).copyWeightF(mode)
        self.assertEqual(len(records), 1)
        self.assertCopyCallF(records[0], src, dst, mode,
                             ['map1', 'map1'] if mode == 'uv' else None)

        # N refs -> 1 obj
        records[:] = []
        rig.ThCopySkinAndWeight([src, src], [dst]).copyWeightF(mode)
        if mode == 'uv':
            self.assertEqual(records, [])
        else:
            self.assertEqual(len(records), 1)
            self.assertCopyCallF(records[0], [src, src], dst, mode)

        # 1 ref -> N objs
        records[:] = []
        rig.ThCopySkinAndWeight([src], [dst, dst2]).copyWeightF(mode)
        self.assertEqual(len(records), 2)
        self.assertCopyCallF(records[0], src, dst, mode,
                             ['map1', 'map1'] if mode == 'uv' else None)
        self.assertCopyCallF(records[1], src, dst2, mode,
                             ['map1', 'map1'] if mode == 'uv' else None)


class TestCopyWeightValues(_SceneCase):
    def test_closest_joint_weights_match(self):
        self.checkWeightsF('closestJoint')

    def test_one_to_one_weights_match(self):
        self.checkWeightsF('oneToOne')

    def test_name_weights_match(self):
        self.checkWeightsF('name')

    def test_uv_weights_match(self):
        self.checkWeightsF('uv')

    def checkWeightsF(self, mode):
        joints, src, dst = self.pairF()
        expected = h.skinWeightsF(src)
        srcNode, dstNode = h.skinNodeF(src), h.skinNodeF(dst)
        rig.ThCopySkinAndWeight([src], [dst]).copyWeightF(mode)
        h.assertSkinWeightsCloseF(dst, expected)
        self.assertEqual(h.skinNodeF(src), srcNode)
        self.assertEqual(h.skinNodeF(dst), dstNode)


class TestCopySkinErrorPaths(_SceneCase):
    def test_empty_lists_return_none(self):
        self.assertIsNone(rig.ThCopySkinAndWeight([], []).copySkinF())

    def test_mismatched_list_sizes_raise_valueerror(self):
        joints = h.jointChainF(3)
        src, dst = h.polyCubeF('src'), h.polyCubeF('dst')
        h.skinClusterF(src, joints)
        with self.assertRaises(ValueError):
            rig.ThCopySkinAndWeight([src, src], [dst, dst, dst]).copySkinF()

    def test_source_without_skincluster_raises_valueerror(self):
        h.jointChainF(3)
        src, dst = h.polyCubeF('src'), h.polyCubeF('dst')
        with self.assertRaises(ValueError):
            rig.ThCopySkinAndWeight([src], [dst]).copySkinF()


class TestCopySkinUndoAndMaxInfluences(_SceneCase):
    def test_undo_restores_created_skin_and_weights(self):
        joints, src, dst = self.pairF(skinDst=False)
        srcWeights = h.skinWeightsF(src)
        before = h.sceneSnapshotF()

        with h.undoChunkF():
            csaw = rig.ThCopySkinAndWeight([src], [dst])
            csaw.copySkinF()
            csaw.copyWeightF('closestJoint')
        self.assertIsNotNone(h.skinNodeF(dst))
        h.assertSkinWeightsCloseF(dst, srcWeights)

        cmds.undo()
        self.assertIsNone(h.skinNodeF(dst))
        self.assertEqual(before, h.sceneSnapshotF())

    def test_set_max_influences_copies_reference_value(self):
        joints, src, dst = self.pairF()
        cmds.setAttr(h.skinNodeF(src) + '.maxInfluences', 2)
        rig.ThCopySkinAndWeight([src], [dst]).setMaxInfluencesF()
        self.assertEqual(cmds.getAttr(h.skinNodeF(dst) + '.maxInfluences'), 2)


class TestWeightSpecification(_SceneCase):
    def meshPairF(self, joints, weights):
        meshes = []
        for name in ('a', 'b'):
            mesh = h.polyCubeF(name)
            h.skinClusterF(mesh, joints)
            h.setAllSkinWeightsF(mesh, weights)
            meshes.append(mesh)
        return meshes

    def test_clear_min_prunes_every_mesh(self):
        joints = h.jointChainF(3)
        meshes = self.meshPairF(
            joints, {joints[0]: 0.99999, joints[1]: 0.00001})
        rig.ThCopyWeightApi().clearMinF(meshes, 0.0001)
        for mesh in meshes:
            weights = h.skinWeightsF(mesh)
            for row in weights:
                self.assertAlmostEqual(row[joints[1]], 0.0, places=6)
                self.assertAlmostEqual(row[joints[0]], 1.0, places=6)

    def test_round_weight_keeps_normalized(self):
        joints = h.jointChainF(3)
        meshes = self.meshPairF(
            joints, {joints[0]: 0.6666, joints[1]: 0.3334})
        rig.ThCopyWeightApi().roundWeightF(meshes[:1], 2)
        for row in h.skinWeightsF(meshes[0]):
            self.assertAlmostEqual(sum(row.values()), 1.0, places=6)
            self.assertEqual(sorted(row.values()), [0.0, 0.33, 0.67])

    def test_set_max_influences_limits_active_count(self):
        joints = h.jointChainF(3)
        mesh = h.polyCubeF('a')
        h.skinClusterF(mesh, joints)
        h.setAllSkinWeightsF(
            mesh, {joints[0]: 0.5, joints[1]: 0.3, joints[2]: 0.2})
        rig.ThCopyWeightApi().setMaxInfluencesF([mesh], 2)
        for row in h.skinWeightsF(mesh):
            self.assertLessEqual(sum(1 for v in row.values() if v > 0), 2)

    def test_get_max_influences_reports_vertices(self):
        joints = h.jointChainF(3)
        mesh = h.polyCubeF('a')
        h.skinClusterF(mesh, joints)
        h.setAllSkinWeightsF(
            mesh, {joints[0]: 0.5, joints[1]: 0.3, joints[2]: 0.2})
        data = rig.ThCopyWeightApi().getMaxInfluencesF([mesh], 2)
        self.assertEqual(data[mesh], [(3, list(range(8)))])


if __name__ == '__main__':
    unittest.main()
