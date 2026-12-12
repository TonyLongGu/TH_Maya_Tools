# -*- coding:utf-8 -*-
"""Slice 9：IK spline／彈性伸縮（ThIKElasticity）行為契約。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
節點名稱與父層、curve 的 CV／skin、自訂屬性預設值、連接拓樸、移動控制器後 tip、
undo，以及錯誤路徑。重構後這些都不可變。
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

DEFAULT_ATTRS = [
    ('IK_spline_attr', 0, 'enum'),
    ('twist', 0.0, 'double'),
    ('if_ctrl_twist', True, 'bool'),
    ('IK_vector', 1, 'enum'),
    ('elasticity', 1.0, 'double'),
]


def _parentF(obj):
    return (cmds.listRelatives(obj, p=True) or [None])[0]


def _srcF(plug):
    return cmds.listConnections(plug, s=True, d=False, plugs=True) or []


def _dstF(plug):
    return cmds.listConnections(plug, s=False, d=True, plugs=True) or []


def _attrsF(obj):
    return [(a, cmds.getAttr(obj + '.' + a), cmds.getAttr(obj + '.' + a, type=True))
            for a in cmds.listAttr(obj, ud=True) or []]


def _worldF(obj):
    return [round(v, 4) for v in cmds.xform(obj, q=True, ws=True, t=True)]


class _IkCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        self.joints = h.jointChainF(6, 1.0, 'j')

    def createF(self, **kwargs):
        return h.ikSplineRigF(self.joints, name='arm', parentCtrl=True, **kwargs)


class TestNodeGraph(_IkCase):
    def test_handle_curve_and_groups(self):
        ike = self.createF()
        handle = ike.ikHandle[0]
        self.assertEqual(cmds.nodeType(handle), 'ikHandle')
        self.assertEqual(h.ikHandleSolverF(handle), 'ikSplineSolver')
        self.assertRegex(handle, r'^arm_ikHandle\d+$')
        self.assertEqual(_parentF(handle), ike.mainDefGrp)
        self.assertFalse(cmds.getAttr(handle + '.visibility'))
        self.assertEqual(_parentF(ike.mainDefGrp), 'IK_def_grp')
        self.assertEqual(_parentF('IK_def_grp'), 'def')
        self.assertEqual(_parentF(ike.mainCtrlGrp), 'IK_ctrl_grp')
        self.assertEqual(_parentF(ike.mainElasticityControl), ike.mainDefGrp)
        # curve
        self.assertEqual(h.namesF([ike.curve]), ['arm_IK_curve1'])
        self.assertEqual(_parentF(ike.curve), ike.mainDefGrp)
        self.assertFalse(cmds.getAttr(ike.curve + '.visibility'))
        shape = cmds.listRelatives(ike.curve, s=True)[0]
        self.assertEqual(cmds.nodeType(shape), 'nurbsCurve')
        self.assertEqual(cmds.getAttr(shape + '.degree'), 3)
        self.assertEqual(cmds.getAttr(shape + '.spans'), 5)
        self.assertEqual(h.ikCurvePointsF(ike.curve), [
            (0.0, 0.0, 0.0), (0.3333, 0.0, 0.0), (1.0, 0.0, 0.0), (2.0, 0.0, 0.0),
            (3.0, 0.0, 0.0), (4.0, 0.0, 0.0), (4.6667, 0.0, 0.0), (5.0, 0.0, 0.0)])
        # curve 只被 skinCvJoint 控制
        skins = [n for n in cmds.listHistory(ike.curve) if cmds.nodeType(n) == 'skinCluster']
        self.assertEqual(len(skins), 1)
        self.assertEqual(cmds.skinCluster(skins[0], q=True, inf=True), ike.skinCvJoint)
        self.assertEqual(ike.skinCvJoint, ['arm_skin_joint1', 'arm_skin_joint2', 'arm_skin_joint3'])

    def test_joint_and_ctrl_hierarchy(self):
        ike = self.createF()
        self.assertEqual(ike.ikJoint, ['arm_IK_joint%d' % i for i in range(1, 7)])
        for i in range(1, 6):
            self.assertEqual(_parentF(ike.ikJoint[i]), ike.ikJoint[i - 1])
        mainJointGrp = _parentF(ike.ikJoint[0])
        self.assertEqual(mainJointGrp, 'arm_IK_joint_main_grp1')
        self.assertEqual(_parentF(mainJointGrp), ike.mainCtrlGrp)
        self.assertEqual(ike.ikCtrl, ['arm_IK_ctrl%d' % i for i in range(1, 4)])
        self.assertEqual([_parentF(s) for s in ike.skinCvJoint], ike.ikCtrl)
        self.assertEqual([_parentF(c) for c in ike.ikCtrl],
                         [c + '_grp2' for c in ike.ikCtrl])
        self.assertEqual([_parentF(g) for g in ike.ikCtrlGrp],
                         [ike.ikMainGrp, ike.ikCtrl[0], ike.ikCtrl[1]])
        self.assertEqual(_parentF(ike.ikMainGrp), ike.mainCtrlGrp)
        self.assertEqual(_parentF(ike.mainCtrlGrp), 'IK_ctrl_grp')
        self.assertEqual(_parentF(ike.curve), ike.mainDefGrp)

    def test_original_joints_survive(self):
        ike = self.createF()
        self.assertEqual(self.joints, ['j%d' % i for i in range(1, 7)])
        for i, joint in enumerate(self.joints):
            self.assertEqual(cmds.nodeType(joint), 'joint')
            self.assertEqual(_parentF(joint), self.joints[i - 1] if i else None)
            self.assertEqual(cmds.getAttr(joint + '.jointOrient')[0], (0.0, 0.0, 0.0))
            self.assertEqual(_srcF(joint + '.scale'), [ike.ikJoint[i] + '.scale'])
            con = joint + '_parentConstraint1'
            self.assertEqual(cmds.parentConstraint(con, q=True, targetList=True), [ike.ikJoint[i]])

    def test_ctrl_move_drives_tip(self):
        ike = self.createF()
        cmds.dgdirty(allPlugs=True)
        self.assertEqual(_worldF(ike.ikJoint[-1]), [5.0, 0.0, 0.0])
        cmds.move(0, 2, 0, ike.ikCtrl[0], relative=True, ws=True)
        cmds.dgdirty(allPlugs=True)
        self.assertEqual(_worldF(ike.ikJoint[-1]), [5.0, 2.0, 0.0])
        self.assertEqual(_worldF(self.joints[-1]), [5.0, 2.0, 0.0])
        cmds.move(2, 0, 0, ike.ikCtrl[-1], relative=True, ws=True)
        cmds.dgdirty(allPlugs=True)
        self.assertEqual(_worldF(ike.ikJoint[-1]), [7.0, 2.0, 0.0])
        self.assertEqual(_worldF(self.joints[-1]), [7.0, 2.0, 0.0])


class TestAttributesAndConnections(_IkCase):
    def test_custom_attrs_and_defaults(self):
        ike = self.createF()
        ctrl = ike.ikCtrl[0]
        self.assertEqual(_attrsF(ctrl), DEFAULT_ATTRS)
        self.assertEqual(cmds.attributeQuery('IK_spline_attr', n=ctrl, listEnum=True),
                         ['------:------'])
        self.assertEqual(cmds.attributeQuery('IK_vector', n=ctrl, listEnum=True), ['Y:Z'])
        self.assertEqual(cmds.listAttr(ctrl, ud=True, k=True),
                         ['twist', 'if_ctrl_twist', 'IK_vector', 'elasticity'])
        for end in ike.ikCtrl[1:]:
            self.assertEqual(cmds.listAttr(end, ud=True) or [], [])

    def test_use_twist_attr_false(self):
        ike = self.createF(useTwistAttr=False)
        self.assertFalse(cmds.getAttr(ike.ikCtrl[0] + '.if_ctrl_twist'))

    def test_ik_handle_and_twist_connections(self):
        ike = self.createF()
        ctrl, handle = ike.ikCtrl[0], ike.ikHandle[0]
        self.assertEqual(_dstF(ctrl + '.twist'), ['unitConversion1.input'])
        self.assertEqual(_srcF(handle + '.twist'), ['unitConversion1.output'])
        self.assertEqual(_srcF(handle + '.dTwistControlEnable'), [ctrl + '.if_ctrl_twist'])
        self.assertEqual(_srcF(handle + '.dWorldUpMatrix'), [ctrl + '.worldMatrix'])
        self.assertEqual(_srcF(handle + '.dWorldUpMatrixEnd'), [ike.ikCtrl[-1] + '.worldMatrix'])
        self.assertEqual(cmds.getAttr(handle + '.dWorldUpType'), 4)
        self.assertEqual(_srcF(handle + '_dWorldUpAxis.input'), [ctrl + '.IK_vector'])
        self.assertEqual(cmds.orientConstraint(
            ike.ikJoint[-1] + '_orientConstraint1', q=True, targetList=True), [ike.ikCtrl[-1]])

    def test_elasticity_chain(self):
        ike = self.createF()
        ctrl, handle = ike.ikCtrl[0], ike.ikHandle[0]
        exps = ['arm_IK_joint%d_ikeElasticity_EX1' % i for i in range(2, 7)]
        self.assertEqual(sorted(cmds.ls(type='expression')), exps)
        infos = ['arm_curve_info%d' % i for i in range(1, 6)]
        self.assertEqual(sorted(cmds.ls(type='curveInfo')), infos)
        for idx, (exp, info) in enumerate(zip(exps, infos), 1):
            self.assertEqual(_srcF(exp + '.input[0]'), [ctrl + '.elasticity'])
            self.assertEqual(_srcF(exp + '.input[2]'), [ike.mainElasticityControl + '.scaleX'])
            body = cmds.getAttr(exp + '.expression')
            self.assertIn('arm_IK_joint%d.tx' % (idx + 1), body)
            self.assertIn(info + '.arcLength', body)
            self.assertEqual(_srcF(info + '.inputCurve'),
                             ['arm_IK_elasticity_curveShape%d.worldSpace' % idx])
            self.assertEqual(_dstF(info + '.arcLength'), [exp + '.input[1]'])
        self.assertEqual(_srcF(ike.mainElasticityControl + '_scaleConstraint1'
                               '.target[0].targetScale'), [ike.mainCtrlGrp + '.scale'])
        wires = cmds.ls(type='wire')
        self.assertEqual(wires, ['arm_wire_node1'])
        self.assertEqual(cmds.getAttr(wires[0] + '.dropoffDistance[0]'), 5)
        wireInputs = cmds.listConnections(wires[0], s=True, d=False, plugs=True) or []
        # 2024／2026 的 Orig shape 同時接 local 與 worldSpace；2027 GUI 只列 local。
        # 只驗「5 條 Orig shape 都有接到 wire dropoff」，不綁插槽命名。
        origInputs = [plug for plug in wireInputs
                      if plug.startswith('arm_IK_elasticity_curveShape') and 'Orig.' in plug]
        for idx in range(1, 6):
            prefix = 'arm_IK_elasticity_curveShape%dOrig.' % idx
            hits = [plug for plug in origInputs if plug.startswith(prefix)]
            self.assertTrue(hits, 'Orig shape %d 沒有接到 wire：%s' % (idx, wireInputs))
            for plug in hits:
                self.assertIn(plug[len(prefix):], ('local', 'worldSpace'),
                              '非預期的 wire 插槽：%s' % plug)
        self.assertEqual(len({plug.split('Orig.')[0] for plug in origInputs}), 5)
        self.assertIn(cmds.listRelatives(ike.curve, s=True)[0] + '.worldSpace', wireInputs)


class TestOptionModes(_IkCase):
    def test_twist_ctrl_mode(self):
        ike = self.createF(createTwistCtrl=True)
        handle = ike.ikHandle[0]
        self.assertEqual(cmds.getAttr(handle + '.dWorldUpType'), 2)
        self.assertNotIn('IK_vector', cmds.listAttr(ike.ikCtrl[0], ud=True))
        self.assertEqual(_srcF(handle + '.dWorldUpMatrix'), ['arm_twist_joint2_start1.worldMatrix'])
        self.assertEqual(_srcF(handle + '.dWorldUpMatrixEnd'), ['arm_twist_joint2_end1.worldMatrix'])
        self.assertEqual(len(cmds.ls('arm_twist_joint1_*')), 2)
        self.assertEqual(len(cmds.ls('arm_twist_joint2_*')), 2)
        self.assertEqual(len(cmds.ls('arm_twist_test_cv_*', type='transform')), 2)
        self.assertEqual(h.namesF(cmds.ls('arm_twist_*_ctrl1')),
                         ['arm_twist_end_ctrl1', 'arm_twist_start_ctrl1'])

    def test_scale_system(self):
        ike = self.createF(createScale=True)
        ctrl = ike.ikCtrl[0]
        extra = ['soft_scale', 'follow', 'offset', 'weight', 'len_scale_w']
        self.assertEqual(cmds.listAttr(ctrl, ud=True)[5:], extra)
        self.assertEqual([cmds.getAttr(ctrl + '.' + a) for a in extra],
                         [0, 0.0, 0.0, 1.0, 0.1])
        self.assertEqual(_srcF('arm_DSL_soft1Handle.follow'), [ctrl + '.follow'])
        self.assertEqual(_srcF('arm_DSL_soft1Handle.offset1'), [ctrl + '.offset'])
        self.assertEqual(_srcF('arm_DSL_soft1Handle.offset2'), [ctrl + '.offset'])
        self.assertEqual(_srcF('arm_DSL_soft1Handle.translateY'), [ctrl + '.weight'])
        locators = cmds.ls('arm_DSL_locator*_1')
        self.assertEqual(len(locators), 6)
        for idx, loc in enumerate(locators):
            self.assertEqual(set(_dstF(loc + '.ty')),
                             {ike.ikJoint[idx] + '.scaleY', ike.ikJoint[idx] + '.scaleZ'})
        exprs = sorted(cmds.ls(type='expression'))
        self.assertEqual(
            [e for e in exprs if e.startswith('arm_DSL_')],
            ['arm_DSL_EX1', 'arm_DSL_EX2', 'arm_DSL_EX3', 'arm_DSL_EX4'])
        self.assertIn('arm_ikeScale_EX1', exprs)
        self.assertEqual(_srcF('arm_curveInfoScale1.inputCurve'),
                         [cmds.listRelatives(ike.curve, s=True)[0] + '.worldSpace'])

    def test_parent_ctrl_other(self):
        ike = self.createF(parentCtrlOther=True)
        self.assertEqual(ike.iKAloneCtrl, ['arm_IK_alone_ctrl%d' % i for i in range(1, 4)])
        self.assertEqual([_parentF(g) for g in ike.iKAloneCtrlGrp], ike.ikCtrl)
        handle = ike.ikHandle[0]
        self.assertEqual(_srcF(handle + '.dWorldUpMatrix'), ['arm_IK_alone_ctrl1.worldMatrix'])
        self.assertEqual(_srcF(handle + '.dWorldUpMatrixEnd'), ['arm_IK_alone_ctrl3.worldMatrix'])
        self.assertEqual(cmds.orientConstraint(
            ike.ikJoint[-1] + '_orientConstraint1', q=True, targetList=True),
            ['arm_IK_alone_ctrl3'])

    def test_joint_len_is_ctrl(self):
        ike = self.createF(jointLenIsCtrl=True)
        self.assertEqual(ike.ikCtrl, ['arm_IK_ctrl%d' % i for i in range(1, 7)])
        self.assertEqual(ike.skinCvJoint, ['arm_skin_joint%d' % i for i in range(1, 7)])

    def test_fk_ik_switch(self):
        ike = self.createF(createFkIk=True)
        self.assertEqual(ike.ikFk, 'arm_IKFK')
        self.assertEqual(ike.fkCtrl, ['arm_FK_ctrl%d' % i for i in range(1, 7)])
        self.assertEqual(_srcF(ike.ikMainGrp + '.visibility'), [ike.ikFk + '.IKFK'])
        self.assertEqual(_srcF(ike.constrainNode[0] + '.' + ike.ikJoint[0] + 'W0'),
                         [ike.ikFk + '.IKFK'])

    def test_user_curve_is_reused(self):
        curve = rig.thObjectCurveF(self.joints)
        points = h.ikCurvePointsF(curve)
        ike = self.createF(curve=curve)
        self.assertEqual(ike.curve, 'arm_IK_curve1')
        self.assertEqual(h.ikCurvePointsF(ike.curve), points)
        self.assertEqual(_srcF(ike.ikHandle[0] + '.inCurve'),
                         [cmds.listRelatives(ike.curve, s=True)[0] + '.worldSpace'])


class TestUndoAndErrors(_IkCase):
    def test_single_undo_restores_scene(self):
        before = h.snapshotNamesF()
        with h.undoChunkF():
            ike = self.createF()
        self.assertTrue(cmds.objExists(ike.ikCtrl[0]))
        cmds.undo()
        self.assertEqual(h.snapshotNamesF(), before)
        self.assertFalse(cmds.objExists('arm_IK_ctrl1'))
        self.assertEqual(cmds.ls(type='curveInfo'), [])

    def test_too_few_joints_rejected_without_nodes(self):
        before = h.snapshotNamesF()
        for label, joints in (('one', self.joints[:1]), ('empty', [])):
            with self.subTest(label):
                with self.assertRaises(ValueError):
                    h.ikSplineRigF(joints, name='bad')
                self.assertEqual(h.snapshotNamesF(), before)
                self.assertFalse(cmds.objExists('IK_ctrl_grp'))

    def test_non_joint_rejected_without_nodes(self):
        locator = cmds.spaceLocator(n='notJoint')[0]
        before = h.snapshotNamesF()
        with self.assertRaises(ValueError):
            h.ikSplineRigF([self.joints[0], locator, self.joints[2]], name='bad')
        self.assertEqual(h.snapshotNamesF(), before)
        self.assertFalse(cmds.objExists('IK_ctrl_grp'))

    def test_missing_object_or_curve_rejected_without_nodes(self):
        before = h.snapshotNamesF()
        with self.assertRaises(ValueError):
            h.ikSplineRigF([self.joints[0], 'no_such_joint'], name='bad')
        self.assertEqual(h.snapshotNamesF(), before)
        with self.assertRaises(ValueError):
            h.ikSplineRigF(self.joints, name='bad', curve='no_such_curve')
        self.assertEqual(h.snapshotNamesF(), before)
        self.assertFalse(cmds.objExists('IK_ctrl_grp'))


class TestUiWiring(unittest.TestCase):
    def test_parent_ctrl_button_uses_current_rig(self):
        path = os.path.join(TESTS_DIR, '..', 'thRigToolsFiles', 'rig', 'ui', 'toolboxes_4.py')
        with open(path, 'rb') as f:
            source = f.read().decode('utf-8')
        self.assertIn('self.ike.ctrlParentF()', source)
        self.assertNotIn('ike_cls', source)


if __name__ == '__main__':
    unittest.main(verbosity=2)
