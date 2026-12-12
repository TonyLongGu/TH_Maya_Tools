# -*- coding:utf-8 -*-
"""Slice 10：VtxLocator（三角模型定位器）的行為契約。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
群組名稱、locator／follicle 命名、吸附到 vertex 世界座標、follicle 與 mesh 的
連接方式、scale cluster、控制器約束、UV 重設，以及 undo 一步還原。
重構後這些都不可變；另有一個「ifVl=False 卻仍建 scale cluster」的當機修正。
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

DEFAULTS = dict(
    name='object', ifVl=True, vlAim='y', vlSize=1,
    controlVlMode=None, controlObj=None, rotateObj=None,
    ctrlStyle='circle', ctrlAxial='z', ctrlSize=1.0, ctrlMode='not',
    ctrlColor=13, ctrlGrpLayer=3, lockNormals=False, isScaleCluster=False)


def shortF(obj):
    return obj.rsplit('|', 1)[-1]


def shortListF(objs):
    return [shortF(n) for n in objs]


def shapeF(obj):
    return cmds.listRelatives(obj, shapes=True, fullPath=True)[0]

class _SceneCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def cubeWithVerticesF(self, indices=(0, 3, 5), translate=(1, 2, 3)):
        cube = h.polyCubeF('cube')
        cmds.setAttr(cube + '.t', *translate)
        cmds.select(['|cube.vtx[%d]' % i for i in indices], r=True)
        return cube, cmds.ls(sl=True, long=True)

    def createVlF(self, objs, **kwargs):
        params = dict(DEFAULTS)
        params.update(kwargs)
        locator = rig.ThVtxLocator(objs=list(objs), **params)
        locator.createVlAndFollicleF()
        return locator

class TestCreateVl(_SceneCase):
    def test_group_names_and_world_positions(self):
        cube, sel = self.cubeWithVerticesF()
        expected = [cmds.xform(v, q=True, worldSpace=True, translation=True)
                    for v in sel]
        locator = self.createVlF(sel)

        self.assertEqual(shortF(locator.vl), 'object_vl1')
        self.assertEqual(h.parentChainF(locator.vl), ['vl_grp', 'def'])
        self.assertTrue(cmds.objExists('follicle_grp'))
        self.assertEqual(h.parentChainF('follicle_grp'), ['def'])
        self.assertEqual(shortListF(locator.follicleList),
                         ['object_follicle1', 'object_follicle2',
                          'object_follicle3'])
        self.assertEqual(shortF(locator.follicleListGrp),
                         'object_follicle_grp1')
        self.assertEqual(h.parentChainF(locator.follicleList[0]),
                         ['object_follicle_grp1', 'follicle_grp', 'def'])
        self.assertEqual(locator.newCtrlList, [])
        self.assertEqual(cmds.ls(type='constraint'), [])

        # locator 吸附到所選 vertex 的世界座標
        h.assertPointsCloseF(
            [cmds.xform(f, q=True, worldSpace=True, translation=True)
             for f in locator.follicleList], expected)
        # 原 mesh 不被移動
        h.assertPointsCloseF(
            [cmds.xform(v, q=True, worldSpace=True, translation=True)
             for v in sel], expected)

    def test_one_triangle_per_vertex_and_follicle_binding(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel)

        # 每個 vertex 一個三角面；smooth 節點已刪除，所以頂點數＝3 × 選取數
        self.assertEqual(cmds.polyEvaluate(locator.vl, v=True), 3 * len(sel))
        self.assertEqual(len(locator.vlVtxList), len(sel))
        self.assertTrue(all(v.startswith(locator.vl + '.vtx[')
                            for v in locator.vlVtxList))

        vlShape = shapeF(locator.vl)
        for follicle in locator.follicleList:
            follicleShape = shapeF(follicle)
            self.assertEqual(
                cmds.listConnections(follicleShape + '.inputMesh',
                                     s=True, d=False, plugs=True),
                [shortF(vlShape) + '.outMesh'])
            matrixSrc = cmds.listConnections(
                follicleShape + '.inputWorldMatrix', s=True, d=False,
                plugs=True) or []
            self.assertTrue(matrixSrc and
                            matrixSrc[0].startswith(shortF(vlShape) + '.'))
            self.assertTrue(cmds.isConnected(
                follicleShape + '.outTranslate', follicle + '.translate'))

    def test_scale_cluster_group_attr_and_handles(self):
        cube, sel = self.cubeWithVerticesF()
        locator = self.createVlF(sel, isScaleCluster=True)

        self.assertEqual(len(cmds.ls(type='cluster')), len(sel))
        group = locator.vl + '_scaleCluster_grp'
        self.assertEqual(h.parentChainF(group), ['vl_grp', 'def'])
        self.assertEqual(cmds.getAttr(group + '.scaleCluster'), 100)
        handles = cmds.listRelatives(group, children=True, fullPath=True) or []
        self.assertEqual(len(handles), len(sel))
        for handle in handles:
            self.assertEqual(
                cmds.listConnections(handle + '.sx', s=True, d=False,
                                     plugs=True),
                [group + '.scaleCluster'])

    def test_ctrl_mode_constrains_ctrls_to_follicles(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel, ctrlMode='ctrl', ctrlGrpLayer=3)

        self.assertEqual(shortListF(locator.newCtrlList),
                         ['object_follow_ctrl1', 'object_follow_ctrl2'])
        self.assertEqual(shortF(cmds.listRelatives(
            locator.newCtrlList[0], parent=True, fullPath=True)[0]),
            'object_follow_ctrl1_grp3')
        constraints = cmds.ls(type='parentConstraint')
        self.assertEqual(len(constraints), len(sel))
        for follicle, ctrl in zip(locator.follicleList, locator.newCtrlList):
            self.assertTrue(cmds.listConnections(
                follicle, type='parentConstraint'))
            h.assertPointsCloseF(
                [cmds.xform(ctrl, q=True, worldSpace=True, translation=True)],
                [cmds.xform(follicle, q=True, worldSpace=True,
                            translation=True)])

    def test_duplicate_creation_reuses_hardcoded_groups(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        self.createVlF(sel)
        cmds.select(sel, r=True)
        second = self.createVlF(sel)

        for name in ('def', 'vl_grp', 'follicle_grp'):
            self.assertEqual(len(cmds.ls(name, long=True)), 1, name)
        self.assertEqual(
            sorted(shortListF(cmds.listRelatives(
                'vl_grp', children=True, fullPath=True))),
            ['object_vl1', 'object_vl2'])
        self.assertEqual(
            sorted(shortListF(cmds.listRelatives(
                'follicle_grp', children=True, fullPath=True))),
            ['object_follicle_grp1', 'object_follicle_grp2'])
        self.assertEqual(shortF(second.vl), 'object_vl2')
        self.assertEqual(
            shortListF(h.follicleTransformsF()),
            ['object_follicle1', 'object_follicle2',
             'object_follicle3', 'object_follicle4'])

    def test_empty_selection_is_noop(self):
        before = h.sceneSnapshotF()
        locator = rig.ThVtxLocator(objs=[])
        self.assertIsNone(locator.createVlAndFollicleF())
        self.assertEqual(locator.follicleList, [])
        self.assertIsNone(locator.vl)
        locatorNone = rig.ThVtxLocator()
        self.assertIsNone(locatorNone.createVlAndFollicleF())
        self.assertEqual(h.sceneSnapshotF(), before)

    def test_transform_selection_places_follicle_at_object(self):
        cube = h.polyCubeF('cube')
        cmds.setAttr(cube + '.t', 2, 3, 4)
        cmds.select(cube, r=True)
        locator = self.createVlF([cube])

        self.assertEqual(shortF(locator.vl), 'object_vl1')
        self.assertEqual(cmds.polyEvaluate(locator.vl, v=True), 3)
        self.assertEqual(len(locator.follicleList), 1)
        h.assertPointsCloseF(
            [cmds.xform(locator.follicleList[0], q=True, worldSpace=True,
                        translation=True)],
            [[2.0, 3.0, 4.0]])

class TestDirectFollicles(_SceneCase):
    def test_ifvl_false_binds_follicles_to_mesh(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel, ifVl=False)

        self.assertIsNone(locator.vl)
        self.assertEqual(locator.vlVtxList, sel)
        self.assertFalse(cmds.objExists('vl_grp'))
        self.assertEqual(shortListF(locator.follicleList),
                         ['object_follicle1', 'object_follicle2'])
        h.assertPointsCloseF(
            [cmds.xform(f, q=True, worldSpace=True, translation=True)
             for f in locator.follicleList],
            [cmds.xform(v, q=True, worldSpace=True, translation=True)
             for v in sel])

        meshShape = shapeF(cube)
        for follicle in locator.follicleList:
            self.assertEqual(
                cmds.listConnections(shapeF(follicle) + '.inputMesh',
                                     s=True, d=False, plugs=True),
                [shortF(meshShape) + '.outMesh'])

    def test_ifvl_false_default_scale_cluster_does_not_raise(self):
        """明確 bug：UI 取消「創建三角模型定位器」時仍預設建 scale cluster。"""
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel, ifVl=False, isScaleCluster=True)

        self.assertIsNone(locator.vl)
        self.assertEqual(len(locator.follicleList), len(sel))
        self.assertEqual(cmds.ls('*scaleCluster_grp', long=True), [])
        self.assertEqual(cmds.ls(type='cluster'), [])

    def test_mesh_rename_and_delete_keeps_follicle(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel, ifVl=False)
        positions = [cmds.xform(f, q=True, worldSpace=True, translation=True)
                     for f in locator.follicleList]
        follicleShape = shapeF(locator.follicleList[0])

        cmds.rename(cube, 'renamedCube')
        renamedShape = shapeF('renamedCube')
        self.assertEqual(
            cmds.listConnections(follicleShape + '.inputMesh',
                                 s=True, d=False, plugs=True),
            [shortF(renamedShape) + '.outMesh'])
        h.assertPointsCloseF(
            [cmds.xform(f, q=True, worldSpace=True, translation=True)
             for f in locator.follicleList], positions)

        cmds.delete('renamedCube')
        self.assertTrue(all(cmds.objExists(f) for f in locator.follicleList))
        self.assertFalse(cmds.listConnections(
            follicleShape + '.inputMesh', s=True, d=False) or [])

class TestUpdateAndUndo(_SceneCase):
    def test_reset_uv_positions_uses_third_vertex_of_each_triangle(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel)
        expected = rig.thGetPolyUvPosF(
            locator._returnVeryexListF(locator.vl))[1]
        for follicle in locator.follicleList:
            cmds.setAttr(shapeF(follicle) + '.parameterU', 0)
            cmds.setAttr(shapeF(follicle) + '.parameterV', 0)

        locator.resetUvPosF(locator.follicleList, locator.vl)
        for follicle, (u, v) in zip(locator.follicleList, expected):
            self.assertAlmostEqual(h.follicleParameterF(follicle, 'u'), u, 5)
            self.assertAlmostEqual(h.follicleParameterF(follicle, 'v'), v, 5)

    def test_reset_uv_positions_mismatch_warns_without_change(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        locator = self.createVlF(sel)
        for follicle in locator.follicleList:
            cmds.setAttr(shapeF(follicle) + '.parameterU', 0)
            cmds.setAttr(shapeF(follicle) + '.parameterV', 0)

        with h.captureMayaOutputF() as captured:
            locator.resetUvPosF(locator.follicleList[:1], locator.vl)
        for follicle in locator.follicleList:
            self.assertEqual(h.follicleParameterF(follicle, 'u'), 0)
            self.assertEqual(h.follicleParameterF(follicle, 'v'), 0)
        self.assertIn('follicle', captured['text'])

    def test_single_undo_restores_scene_graph(self):
        cube, sel = self.cubeWithVerticesF(indices=(0, 3))
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            locator = self.createVlF(sel, isScaleCluster=True)
            self.assertEqual(len(locator.follicleList), 2)
        self.assertNotEqual(h.sceneSnapshotF(), before)
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)

    def test_test_create_vl_toggles_and_returns_size(self):
        cmds.select(cl=True)
        locator = rig.ThVtxLocator()
        self.assertIsNone(locator.testCreateVlF())
        self.assertTrue(cmds.objExists('thTestVlScale'))
        self.assertEqual(cmds.polyEvaluate('thTestVlScale', v=True), 3)
        self.assertEqual(locator.testCreateVlF(), 1)
        self.assertFalse(cmds.objExists('thTestVlScale'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
