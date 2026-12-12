# -*- coding:utf-8 -*-
"""Slice 8：blendShape 後半（ThEditBlendShapeWrap 與 ThResetBlendShape）。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
wrap 群組／copy／wrap deformer 的名稱與順序、輸出 BS 的 target、undo 一步，
以及 reset 的匯出／匯入範圍與 originalGeometry warning。重構後不可變。
"""
import os
import shutil
import sys
import tempfile
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

GROUP = 'ThEditBlendShape_wrapF'


class _WrapCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def sceneF(self):
        return h.wrapSceneF()

    def wrapF(self, old, bs, news, mode='wrap', **kwargs):
        return rig.ThEditBlendShapeWrap(
            oldObj=old, newObjList=news, oldObjBs=bs,
            attrList=['targetA', 'targetB'], mode=mode, **kwargs)

    def dataF(self):
        return rig.ThGrpSaveData(GROUP).getF()

    @staticmethod
    def copyTargetsF(bs, copy='newA1', aliases=('targetA', 'targetB')):
        """烘焙前，量 copy 在各舊 target 權重下的造型（= 烘焙後應得的 target）。"""
        out = {}
        for alias in aliases:
            cmds.setAttr('{}.{}'.format(bs, alias), 1)
            out[alias] = h.meshPointsF(copy)
            cmds.setAttr('{}.{}'.format(bs, alias), 0)
        return out


class TestWrapProximity(_WrapCase):
    def test_proximity_creates_copy_group_and_hides_inputs(self):
        body, bs, targets, news = self.sceneF()
        original = [h.meshPointsF(m) for m in [body] + targets + news]
        e = self.wrapF(body, bs, news)
        with h.undoChunkF():
            e.proximityWrapF()
        self.assertEqual(h.childNamesF(GROUP), ['body1', 'newA1', 'newB1'])
        data = self.dataF()
        self.assertEqual(data['oldObj'], body)
        self.assertEqual(data['oldObjBs'], bs)
        self.assertEqual(data['newObjList'], news)
        self.assertEqual(data['attrList'], ['targetA', 'targetB'])
        self.assertEqual(data['copyOldObj'], 'body1')
        self.assertEqual(data['copyNewObjList'], ['newA1', 'newB1'])
        self.assertTrue(data['isAppProximityWrap'])
        for copy in ('body1', 'newA1', 'newB1'):
            self.assertEqual(h.parentChainF(copy), [GROUP])
        self.assertFalse(h.meshVisibilityF(body))
        for mesh in news:
            self.assertFalse(h.meshVisibilityF(mesh))
        for target in targets:
            self.assertTrue(h.meshVisibilityF(target))
        for copy in ('body1', 'newA1', 'newB1'):
            self.assertTrue(h.meshVisibilityF(copy))
        self.assertEqual(cmds.ls(type='wrap') or [], [])
        self.assertEqual(h.blendShapeAliasF(bs), [('targetA', 0), ('targetB', 1)])
        self.assertEqual(h.deformerNodesF(body), [bs])
        self.assertEqual(
            [h.meshPointsF(m) for m in [body] + targets + news], original)

    def test_create_control_adds_one_wrap_per_output(self):
        body, bs, targets, news = self.sceneF()
        e = self.wrapF(body, bs, news)
        with h.undoChunkF():
            e.proximityWrapF()
            e.createControlF()
        self.assertEqual(cmds.ls(type='wrap'), ['wrap1', 'wrap2'])
        for copy, wrap in zip(('newA1', 'newB1'), ('wrap1', 'wrap2')):
            self.assertEqual(
                cmds.listConnections(wrap + '.outputGeometry[0]', s=False, d=True),
                [copy])
            self.assertEqual(
                cmds.listConnections(wrap + '.driverPoints[0]', s=True, d=False),
                [body])
            self.assertIn(wrap, h.deformerNodesF(copy))
            self.assertNotIn(wrap, h.deformerNodesF(body))
        self.assertEqual(h.deformerNodesF('newA1'), ['wrap1'])
        self.assertEqual(h.deformerNodesF(body), [bs])
        self.assertEqual(
            cmds.listConnections(bs + '.outputGeometry[0]', s=False, d=True), [body])
        self.assertFalse(h.meshVisibilityF(body))
        self.assertFalse(h.meshVisibilityF('newA'))
        self.assertTrue(h.meshVisibilityF('newA1'))
        self.assertTrue(self.dataF()['isAppCreateControl'])
        # wrap 已存在時再按一次不可重建
        before = h.sceneSnapshotF()
        self.wrapF(body, bs, news).proximityWrapF()
        self.wrapF(body, bs, news).createControlF()
        self.assertEqual(h.sceneSnapshotF(), before)

    def test_cancel_removes_group_and_restores_scene(self):
        body, bs, targets, news = self.sceneF()
        before = h.sceneSnapshotF()
        e = self.wrapF(body, bs, news)
        with h.undoChunkF():
            e.proximityWrapF()
            e.createControlF()
        with h.undoChunkF():
            e.cancelF()
        self.assertFalse(cmds.objExists(GROUP))
        self.assertEqual(cmds.ls(type='wrap') or [], [])
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertTrue(h.meshVisibilityF(body))
        self.assertTrue(h.meshVisibilityF('newA'))
        self.assertFalse(cmds.objExists('body1'))

    def test_bake_rebuilds_output_targets_only(self):
        body, bs, targets, news = self.sceneF()
        bodyRest = h.meshPointsF(body)
        targetRest = [h.meshPointsF(t) for t in targets]
        newRest = [h.meshPointsF(n) for n in news]
        e = self.wrapF(body, bs, news)
        with h.undoChunkF():
            e.proximityWrapF()
            e.createControlF()
        expected = self.copyTargetsF(bs)
        with h.undoChunkF():
            e.bakeBsF()
        self.assertFalse(cmds.objExists(GROUP))
        self.assertEqual(cmds.ls(type='wrap') or [], [])
        self.assertFalse(cmds.objExists('newA1'))
        outBs = h.blendShapeNodeF('newA')
        self.assertIsNotNone(outBs)
        self.assertNotEqual(outBs, bs)
        self.assertEqual(h.blendShapeAliasF(outBs),
                         [('targetA', 0), ('targetB', 1)])
        h.assertBlendShapeWeightsF(outBs, {'targetA': 0.0, 'targetB': 0.0})
        for alias in ('targetA', 'targetB'):
            cmds.setAttr('{}.{}'.format(outBs, alias), 1)
            h.assertMeshPointsCloseF('newA', expected[alias], delta=1e-3)
            cmds.setAttr('{}.{}'.format(outBs, alias), 0)
        self.assertEqual(h.blendShapeAliasF(bs), [('targetA', 0), ('targetB', 1)])
        h.assertBlendShapeWeightsF(bs, {'targetA': 0.0, 'targetB': 0.0})
        self.assertEqual(h.deformerNodesF(body), [bs])
        h.assertMeshPointsCloseF(body, bodyRest)
        h.assertMeshPointsCloseF('newA', newRest[0])
        for target, points in zip(targets, targetRest):
            h.assertMeshPointsCloseF(target, points)
        self.assertTrue(all(h.meshVisibilityF(m)
                            for m in (body, 'newA', 'newB')))

    def test_bake_is_one_undo_step(self):
        body, bs, targets, news = self.sceneF()
        e = self.wrapF(body, bs, news)
        with h.undoChunkF():
            e.proximityWrapF()
            e.createControlF()
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            e.bakeBsF()
        self.assertFalse(cmds.objExists(GROUP))
        self.assertIsNotNone(h.blendShapeNodeF('newA'))
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertTrue(cmds.objExists(GROUP))
        self.assertEqual(cmds.ls(type='wrap'), ['wrap1', 'wrap2'])

    def test_blendshape_mode_create_and_bake(self):
        body, bs, targets, news = self.sceneF()
        bodyRest = h.meshPointsF(body)
        e = self.wrapF(body, bs, news, mode='blendShape')
        with h.undoChunkF():
            e.createControlF()
        self.assertFalse(self.dataF().get('isAppProximityWrap'))
        self.assertEqual(h.childNamesF(GROUP), ['newA1', 'newB1'])
        self.assertEqual(h.deformerNodesF('newA1'), ['blendShape2'])
        self.assertEqual(h.blendShapeAliasF('blendShape2'),
                         [('body', 0), ('newA1', 1)])
        self.assertEqual(h.deformerNodesF(body), [bs])
        expected = self.copyTargetsF(bs)
        with h.undoChunkF():
            e.bakeBsF()
        self.assertFalse(cmds.objExists(GROUP))
        outBs = h.blendShapeNodeF('newA')
        self.assertEqual(h.blendShapeAliasF(outBs),
                         [('targetA', 0), ('targetB', 1)])
        for alias in ('targetA', 'targetB'):
            cmds.setAttr('{}.{}'.format(outBs, alias), 1)
            h.assertMeshPointsCloseF('newA', expected[alias], delta=1e-3)
            cmds.setAttr('{}.{}'.format(outBs, alias), 0)
        h.assertMeshPointsCloseF(body, bodyRest)
        self.assertEqual(h.deformerNodesF(body), [bs])

    def test_error_paths_do_not_build_wrap(self):
        self.wrapF(None, None, None).proximityWrapF()
        self.assertFalse(cmds.objExists(GROUP))
        body, bs, targets, news = self.sceneF()
        before = h.sceneSnapshotF()
        self.wrapF(body, None, news).proximityWrapF()
        self.assertFalse(cmds.objExists(GROUP))
        self.wrapF(body, None, news).createControlF()
        self.assertEqual(cmds.ls(type='wrap') or [], [])
        self.assertEqual(h.deformerNodesF(body), [bs])
        self.wrapF(None, None, None).bakeBsF()
        self.wrapF(None, None, None).cancelF()
        self.assertFalse(cmds.objExists(GROUP))
        self.assertTrue(h.meshVisibilityF(body))
        self.assertEqual(h.sceneSnapshotF(), before)


class TestResetBlendShape(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        self.folderPath = tempfile.mkdtemp(prefix='thrig_slice08_')
        self.addCleanup(shutil.rmtree, self.folderPath, True)
        self.scenePath = os.path.join(self.folderPath, 'scene.ma')

    def sceneF(self):
        base = h.polyCubeF('base')
        target = h.duplicateTargetF(base, 'targetA')
        bs = cmds.blendShape([target, base], automatic=True)[0]
        loc = cmds.spaceLocator(name='drv')[0]
        cmds.addAttr(loc, ln='val', keyable=True)
        cmds.connectAttr(loc + '.val', bs + '.targetA')
        cmds.setAttr(loc + '.val', 0.4)
        cmds.file(rename=self.scenePath)
        cmds.file(save=True, force=True)
        return base, target, bs

    def folderF(self):
        return os.path.splitext(self.scenePath)[0] + 'BsFolder'

    def test_reset_round_trip_preserves_scope_and_warning(self):
        base, target, bs = self.sceneF()
        before = h.sceneSnapshotF()
        basePoints, targetPoints = h.meshPointsF(base), h.meshPointsF(target)
        with h.captureMayaOutputF() as cap:
            with h.undoChunkF():
                rig.ThResetBlendShape().resetF([base])
        self.assertIn('originalGeometry', cap['text'])
        self.assertEqual(cmds.ls(type='blendShape'), [bs])
        self.assertEqual(h.blendShapeAliasF(bs), [('targetA', 0)])
        self.assertAlmostEqual(cmds.getAttr(bs + '.targetA'), 0.4, places=5)
        self.assertEqual(
            cmds.listConnections(bs + '.targetA', s=True, d=False), ['drv'])
        h.assertMeshPointsCloseF(base, basePoints)
        h.assertMeshPointsCloseF(target, targetPoints)
        self.assertFalse(cmds.objExists('ThResetBlendShape'))
        self.assertFalse(os.path.isdir(self.folderF()))
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertAlmostEqual(cmds.getAttr(bs + '.targetA'), 0.4, places=5)
        self.assertEqual(
            cmds.listConnections(bs + '.targetA', s=True, d=False), ['drv'])

    def test_export_then_import_restores_node(self):
        base, target, bs = self.sceneF()
        targetPoints = h.meshPointsF(target)
        self.assertTrue(rig.ThResetBlendShape().exportF([base]))
        self.assertTrue(os.path.isdir(self.folderF()))
        self.assertEqual(os.listdir(self.folderF()), [bs + '.shp'])
        self.assertEqual(
            cmds.listConnections(bs + '.targetA', s=True, d=False) or [], [])
        cmds.delete(bs)
        self.assertEqual(cmds.ls(type='blendShape') or [], [])
        rig.ThResetBlendShape().importF()
        self.assertEqual(cmds.ls(type='blendShape'), [bs])
        self.assertEqual(h.blendShapeAliasF(bs), [('targetA', 0)])
        self.assertAlmostEqual(cmds.getAttr(bs + '.targetA'), 0.4, places=5)
        self.assertEqual(
            cmds.listConnections(bs + '.targetA', s=True, d=False), ['drv'])
        h.assertMeshPointsCloseF(target, targetPoints)
        self.assertFalse(cmds.objExists('ThResetBlendShape'))
        self.assertFalse(os.path.isdir(self.folderF()))

    def test_empty_selection_does_not_import_stale_export(self):
        base, target, bs = self.sceneF()
        rig.ThResetBlendShape().exportF([base])
        cmds.delete(bs)
        self.assertEqual(cmds.ls(type='blendShape') or [], [])
        rig.ThResetBlendShape().resetF([])
        self.assertEqual(cmds.ls(type='blendShape') or [], [])
        self.assertTrue(cmds.objExists('ThResetBlendShape'))
        rig.ThResetBlendShape().resetF(None)
        self.assertEqual(cmds.ls(type='blendShape') or [], [])

    def test_reset_without_blendshape_and_without_saved_data(self):
        plain = h.polyCubeF('plain')
        rig.ThResetBlendShape().exportF([plain])  # 未存檔：只 warning
        self.assertFalse(cmds.objExists('ThResetBlendShape'))
        cmds.file(rename=self.scenePath)
        cmds.file(save=True, force=True)
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            rig.ThResetBlendShape().resetF([plain])
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertEqual(cmds.ls(type='blendShape') or [], [])
        self.assertFalse(cmds.objExists('ThResetBlendShape'))
        self.assertFalse(os.path.isdir(self.folderF()))
        rig.ThResetBlendShape().importF()
        self.assertEqual(h.sceneSnapshotF(), before)


if __name__ == '__main__':
    unittest.main()
