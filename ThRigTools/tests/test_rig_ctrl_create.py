# -*- coding:utf-8 -*-
"""Slice 4：控制器建立（ThCtrlToObject）的行為契約。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
命名、group 巢狀、pivot／位置、三種 ctrlMethod 的節點型別、形狀 CV／顏色，
以及 undo 一步還原。重構後這些都不可變。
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
    name='object', ctrlStyle='circle', ctrlAxial='y', ctrlMethod='constrain',
    rigTRS=(1, 1, 1), ifUseConstrainScale=False, lockHideAttr=(0, 0, 0, 1),
    ctrlSize=1.0, ctrlColor=18, grpLayout=2, ifCreateMainGrp=True,
    adsorptionMode='tr', ifParent=False, ifUseObjName=False,
    replaceStr=None, suffix='_ctrl', ifWeight=False)

CONSTRAINT_TYPES = ('parentConstraint', 'pointConstraint',
                    'orientConstraint', 'scaleConstraint')


def shortF(obj):
    return obj.rsplit('|', 1)[-1]


def shortListF(objs):
    return [shortF(n) for n in objs]


class _SceneCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def createCtrlF(self, objs, **kwargs):
        params = dict(DEFAULTS)
        params.update(kwargs)
        ctrlToObj = rig.ThCtrlToObject(objList=list(objs), **params)
        ctrlToObj.createF()
        return ctrlToObj

    def assertVectorsF(self, got, expected, delta=1e-4, message=''):
        self.assertEqual(len(got), len(expected), message)
        for g, e in zip(got, expected):
            self.assertAlmostEqual(g, e, delta=delta, msg=message)


class TestNamingAndGroups(_SceneCase):
    def test_custom_name_numbering_and_group_chain(self):
        joints = h.jointChainF(3)
        before = {j: h.worldTransformF(j) for j in joints}
        cto = self.createCtrlF(joints, name='object', grpLayout=2)

        self.assertEqual(cto.newName,
                         ['object_ctrl1', 'object_ctrl2', 'object_ctrl3'])
        self.assertEqual(shortListF(cto.newCtrlList),
                         ['object_ctrl1', 'object_ctrl2', 'object_ctrl3'])
        self.assertEqual(shortListF(cto.newCtrlGrpList),
                         ['object_ctrl1_grp1', 'object_ctrl2_grp1',
                          'object_ctrl3_grp1'])
        self.assertEqual(shortF(cto.mainGrp), 'object_ctrl_main_grp1')
        self.assertEqual([shortListF(row) for row in cto.grpLayoutList],
                         [['object_ctrl1_grp1', 'object_ctrl1_grp2'],
                          ['object_ctrl2_grp1', 'object_ctrl2_grp2'],
                          ['object_ctrl3_grp1', 'object_ctrl3_grp2']])

        for i, (joint, ctrl) in enumerate(zip(joints, cto.newCtrlList), 1):
            self.assertEqual(h.parentChainF(ctrl),
                             ['object_ctrl%d_grp2' % i,
                              'object_ctrl%d_grp1' % i,
                              'object_ctrl_main_grp1'])
            # 位置由外層 grp 承擔，ctrl 本地保持 0
            self.assertVectorsF(cmds.getAttr(ctrl + '.t')[0], [0, 0, 0])
            self.assertVectorsF(h.worldTransformF(ctrl)[0],
                                h.worldTransformF(joint)[0])
            self.assertEqual(cmds.getAttr(ctrl + '.rotateOrder'),
                             cmds.getAttr(joint + '.rotateOrder'))
            # 既有物件 transform 不被改動
            self.assertVectorsF(h.worldTransformF(joint)[0], before[joint][0])

        shape = cmds.listRelatives(cto.newCtrlList[0], shapes=True)[0]
        self.assertEqual(len(cmds.ls(shape + '.cv[*]', flatten=True)), 8)
        self.assertEqual(cmds.getAttr(shape + '.overrideColor'), 18)

    def test_use_object_name_replace_and_suffix(self):
        joints = h.jointChainF(3)
        renamed = [cmds.rename(j, 'bone%d_joint' % (i + 1))
                   for i, j in enumerate(joints)]
        cto = self.createCtrlF(renamed, ifUseObjName=True,
                               replaceStr='_joint', suffix='_ctrl', grpLayout=1)
        self.assertEqual(shortListF(cto.newCtrlList),
                         ['bone1_ctrl', 'bone2_ctrl', 'bone3_ctrl'])
        self.assertEqual(shortListF(cto.newCtrlGrpList),
                         ['bone1_ctrl_grp1', 'bone2_ctrl_grp1',
                          'bone3_ctrl_grp1'])
        self.assertEqual(shortF(cto.mainGrp), 'bone1_ctrl_main_grp1')

        # 找不到替換字串時，直接接 suffix
        other = self.createCtrlF([renamed[0]], name='unused',
                                 ifUseObjName=True, replaceStr='_arm',
                                 suffix='_ctl', grpLayout=0,
                                 ifCreateMainGrp=False)
        self.assertEqual(shortListF(other.newCtrlList), ['bone1_joint_ctl'])

    def test_main_grp_can_be_disabled(self):
        joints = h.jointChainF(2)
        cto = self.createCtrlF(joints, grpLayout=1, ifCreateMainGrp=False)
        self.assertIsNone(cto.mainGrp)
        self.assertEqual(h.parentChainF(cto.newCtrlList[0]),
                         ['object_ctrl1_grp1'])

    def test_name_conflict_keeps_names_unique(self):
        joints = h.jointChainF(2)
        h.polyCubeF('object_ctrl1')
        cto = self.createCtrlF(joints, grpLayout=1)
        names = shortListF(cto.newCtrlList)
        self.assertEqual(len(names), len(set(names)))
        self.assertNotEqual(names[0], 'object_ctrl1')
        for ctrl in cto.newCtrlList:
            self.assertTrue(ctrl.startswith('object_ctrl'))


class TestCtrlMethods(_SceneCase):
    def test_constrain_node_types_follow_rigtrs(self):
        cases = [
            ((1, 1, 1), ['parentConstraint', 'scaleConstraint']),
            ((1, 0, 0), ['pointConstraint']),
            ((0, 1, 0), ['orientConstraint']),
            ((1, 1, 0), ['parentConstraint']),
        ]
        for rigTRS, expected in cases:
            with self.subTest(rigTRS=rigTRS):
                h.newSceneF()
                joints = h.jointChainF(2)
                cto = self.createCtrlF(joints, ctrlMethod='constrain',
                                       rigTRS=rigTRS, grpLayout=1)
                found = []
                for j, ctrl in zip(joints, cto.newCtrlList):
                    for nodeType in expected:
                        nodes = sorted(set(
                            cmds.listConnections(j, type=nodeType) or []))
                        self.assertEqual(len(nodes), 1,
                                         '%s 缺少 %s' % (j, nodeType))
                        found.append(cmds.nodeType(nodes[0]))
                    self.assertFalse(cmds.isConnected(ctrl + '.t', j + '.t'))
                self.assertEqual(sorted(found), sorted(expected * len(joints)))

    def test_constrain_scale_can_be_connected(self):
        joints = h.jointChainF(2)
        cto = self.createCtrlF(joints, ctrlMethod='constrain',
                               ifUseConstrainScale=True, grpLayout=1)
        for j, ctrl in zip(joints, cto.newCtrlList):
            self.assertTrue(cmds.isConnected(ctrl + '.s', j + '.s'))
        self.assertEqual(cmds.ls(type='scaleConstraint'), [])

    def test_connect_connects_translate_rotate_scale(self):
        joints = h.jointChainF(2)
        cto = self.createCtrlF(joints, ctrlMethod='connect', grpLayout=1)
        for j, ctrl in zip(joints, cto.newCtrlList):
            for attr in ('t', 'r', 's'):
                self.assertTrue(cmds.isConnected(ctrl + '.' + attr, j + '.' + attr),
                                '{}.{} 未連接'.format(ctrl, attr))
        self.assertEqual(cmds.ls(type=CONSTRAINT_TYPES), [])

    def test_parent_reparents_without_moving_world(self):
        joints = h.jointChainF(2)
        before = {j: h.worldTransformF(j)[0] for j in joints}
        cto = self.createCtrlF(joints, ctrlMethod='parent', grpLayout=1)
        for j, ctrl in zip(joints, cto.newCtrlList):
            self.assertEqual(shortF(cmds.listRelatives(j, parent=True)[0]), ctrl)
            self.assertVectorsF(h.worldTransformF(j)[0], before[j])
        self.assertEqual(cmds.ls(type=CONSTRAINT_TYPES), [])

    def test_not_mode_only_creates_ctrls(self):
        joints = h.jointChainF(2)
        parents = {j: h.parentChainF(j) for j in joints}
        cto = self.createCtrlF(joints, ctrlMethod='not', grpLayout=1)
        self.assertEqual(len(cto.newCtrlList), 2)
        for j in joints:
            self.assertEqual(h.parentChainF(j), parents[j])
        self.assertEqual(cmds.ls(type=CONSTRAINT_TYPES), [])
        for j, ctrl in zip(joints, cto.newCtrlList):
            for attr in ('t', 'r', 's'):
                self.assertFalse(cmds.isConnected(ctrl + '.' + attr,
                                                  j + '.' + attr))


class TestShapeAndAlignment(_SceneCase):
    def test_ctrl_world_transform_matches_rotated_object(self):
        cube = h.polyCubeF('cube')
        cmds.setAttr(cube + '.t', 1, 2, 3)
        cmds.setAttr(cube + '.r', 15, 30, 45)
        cmds.setAttr(cube + '.rotateOrder', 2)
        before = h.worldTransformF(cube)
        cto = self.createCtrlF([cube], grpLayout=2)
        ctrl = cto.newCtrlList[0]

        gotT, gotR = h.worldTransformF(ctrl)
        self.assertVectorsF(gotT, before[0])
        self.assertVectorsF(gotR, before[1])
        self.assertEqual(cmds.getAttr(ctrl + '.rotateOrder'), 2)
        for grp in cto.grpLayoutList[0]:
            self.assertVectorsF(h.worldTransformF(grp)[0], before[0])
        self.assertVectorsF(h.worldTransformF(cube)[0], before[0],
                            message='既有物件不可被移動')

    def test_shape_cv_color_axial_and_size_formula(self):
        cases = [
            # style, axial, size, color, cv, bbox
            ('circle', 'y', 1.0, 18, 8, [-1, 0, -1, 1, 0, 1]),
            ('square', 'y', 1.0, 18, 5, [-1, 0, -1, 1, 0, 1]),
            ('circle', 'z', 2.0, 5, 8, [-2, -2, 0, 2, 2, 0]),
            ('square', 'x', 2.0, 5, 5, [0, -2, -2, 0, 2, 2]),
            ('x', 'y', 1.0, 3, 11, [-1, -1, -1, 1, 1, 1]),
        ]
        for style, axial, size, color, cv, bbox in cases:
            with self.subTest(style=style, axial=axial, size=size):
                h.newSceneF()
                cube = h.polyCubeF('cube')
                cto = self.createCtrlF(
                    [cube], name='shape', ctrlStyle=style, ctrlAxial=axial,
                    ctrlSize=size, ctrlColor=color, grpLayout=0,
                    ifCreateMainGrp=False)
                ctrl = cto.newCtrlList[0]
                shape = cmds.listRelatives(ctrl, shapes=True)[0]
                self.assertEqual(len(cmds.ls(shape + '.cv[*]', flatten=True)), cv)
                self.assertVectorsF(cmds.getAttr(ctrl + '.s')[0], [1, 1, 1],
                                    message='大小應烘進形狀，不是留在 scale')
                self.assertVectorsF(cmds.getAttr(ctrl + '.r')[0], [0, 0, 0])
                self.assertVectorsF(cmds.exactWorldBoundingBox(ctrl), bbox)
                self.assertEqual(cmds.getAttr(shape + '.overrideEnabled'), 1)
                self.assertEqual(cmds.getAttr(shape + '.overrideColor'), color)


class TestUndoAndErrors(_SceneCase):
    def test_single_undo_restores_scene_graph(self):
        joints = h.jointChainF(3)
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            cto = self.createCtrlF(joints, name='object', grpLayout=2,
                                   ctrlMethod='constrain')
            self.assertEqual(len(cto.newCtrlList), 3)
        self.assertNotEqual(h.sceneSnapshotF(), before)
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)
        self.assertEqual(cmds.ls(type=CONSTRAINT_TYPES), [])

    def test_empty_selection_is_noop(self):
        cto = rig.ThCtrlToObject(objList=[], name='object')
        self.assertEqual(cto.createF(), [[], []])
        self.assertEqual(cto.newCtrlList, [])
        self.assertEqual(cto.newCtrlGrpList, [])
        self.assertIsNone(cto.mainGrp)
        self.assertEqual(cmds.ls(type='nurbsCurve'), [])

    def test_shape_selection_rejected_without_partial_nodes(self):
        joints = h.jointChainF(2)
        cube = h.polyCubeF('cube')
        shape = cmds.listRelatives(cube, shapes=True)[0]
        cmds.select(clear=True)
        before = h.sceneSnapshotF()
        with self.assertRaises(ValueError) as caught:
            rig.ThCtrlToObject(objList=[joints[0], shape], name='object').createF()
        self.assertIn(shape, str(caught.exception))
        self.assertEqual(h.sceneSnapshotF(), before,
                         '錯誤路徑不可留下半套 ctrl／group')


if __name__ == '__main__':
    unittest.main(verbosity=2)
