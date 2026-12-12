# -*- coding:utf-8 -*-
"""Slice 11：表情控制器（ThCreateFaceCtrl／ThFaceRigEyeildFollow）行為契約。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
ctrl 名稱與父層、資料 key、eyelid follow 的 driven key 拓樸、錯誤路徑與 undo。
重構後這些都不可變。
"""
import copy
import json
import os
import sys
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

EXPECTED_TOP_KEYS = [
    'cEyeA', 'cEyeB', 'cEyebrows', 'dnEyeA', 'dnEyeB', 'dnMain', 'dnMainCheek',
    'dnMainEyeA', 'dnMainEyeB', 'dnOralCavity', 'dnTeeth', 'eyebrows', 'jawCtrl',
    'main', 'mainCheek', 'mainEye', 'mainEyebrow', 'mainNose', 'mirror', 'noses',
    'replaceStr', 'select', 'tongues', 'upEyeA', 'upEyeB', 'upMain', 'upMainEyeA',
    'upMainEyeB', 'upNoses', 'upOralCavity', 'upTeeth', 'zipper']
EXPECTED_SELECT_KEYS = [
    'dn cheek', 'dn mouth', 'dn oralCavity', 'eye', 'eyebrow', 'eyeild',
    'in eyeild', 'nose', 'teeth', 'tongue', 'up cheek', 'up mouth', 'up nose',
    'up oralCavity']

EYEILD_FOLLOW = {
    'L_up_eyeild_ctrl1': 'L_up_eyeild_main_joint',
    'L_up_eyeild_ctrl3': 'L_up_eyeild_main_joint',
    'R_up_eyeild_ctrl1': 'R_up_eyeild_main_joint',
    'R_up_eyeild_ctrl3': 'R_up_eyeild_main_joint',
    'L_dn_eyeild_ctrl1': 'L_dn_eyeild_main_joint',
    'L_dn_eyeild_ctrl3': 'L_dn_eyeild_main_joint',
    'R_dn_eyeild_ctrl1': 'R_dn_eyeild_main_joint',
    'R_dn_eyeild_ctrl3': 'R_dn_eyeild_main_joint',
    'in_L_up_eyeild_ctrl1': 'in_L_up_eyeild_main_joint',
    'in_L_up_eyeild_ctrl3': 'in_L_up_eyeild_main_joint',
    'in_R_up_eyeild_ctrl1': 'in_R_up_eyeild_main_joint',
    'in_R_up_eyeild_ctrl3': 'in_R_up_eyeild_main_joint',
    'in_L_dn_eyeild_ctrl1': 'in_L_dn_eyeild_main_joint',
    'in_L_dn_eyeild_ctrl3': 'in_L_dn_eyeild_main_joint',
    'in_R_dn_eyeild_ctrl1': 'in_R_dn_eyeild_main_joint',
    'in_R_dn_eyeild_ctrl3': 'in_R_dn_eyeild_main_joint'}


def _parentChainF(ctrl):
    return h.parentChainF(ctrl)


class _FaceCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        self.data = h.faceJointDataF()
        h.faceJointRigF(self.data)

    def createF(self, data=None):
        return h.faceCreateF(data if data is not None else self.data)


class TestData(_FaceCase):
    def test_loaded_fixture_matches_json(self):
        self.assertEqual(rig.ThCreateFaceCtrlData.data, self.data)
        self.assertEqual(sorted(self.data), EXPECTED_TOP_KEYS)
        self.assertEqual(sorted(self.data['select']), EXPECTED_SELECT_KEYS)
        self.assertEqual(self.data['replaceStr'], ['L_', 'R_'])
        self.assertEqual(self.data['main'], 'face_main_joint')
        self.assertEqual(self.data['upMain'], 'up_face_main_joint')
        self.assertEqual(self.data['dnMain'], 'dn_face_main_joint')
        self.assertEqual(self.data['jawCtrl'], 'jaw_ctrl')
        self.assertEqual(len(self.data['select']['eyeild']), 10)
        self.assertEqual(len(self.data['select']['in eyeild']), 10)
        self.assertEqual(sorted(self.data['zipper']), [
            'dnCheek', 'grpDn2', 'grpUp2', 'jaw', 'jawFather', 'lDn', 'lUp',
            'mouthCenter', 'rDn', 'rUp', 'upCheek'])

    def test_json_round_trip(self):
        dumped = json.dumps(self.data, ensure_ascii=False, sort_keys=True)
        self.assertEqual(json.loads(dumped), self.data)
        self.assertEqual(sorted(json.loads(dumped)), EXPECTED_TOP_KEYS)

    def test_create_does_not_change_face_data(self):
        snapshot = copy.deepcopy(rig.ThCreateFaceCtrl.data)
        self.createF()
        self.assertEqual(rig.ThCreateFaceCtrl.data, snapshot)

class TestCtrlGraph(_FaceCase):
    def test_ctrl_count_and_main_hierarchy(self):
        self.createF()
        ctrls = [n for n in cmds.ls(type='transform') or []
                 if '_ctrl' in n and cmds.listRelatives(n, s=True, type='nurbsCurve')]
        self.assertEqual(len(ctrls), 118)
        self.assertEqual(_parentChainF('up_face_main_ctrl')[:4], [
            'up_face_main_ctrl_grp2', 'up_face_main_ctrl_grp1',
            'face_main_ctrl', 'face_main_ctrl_grp2'])
        self.assertEqual(_parentChainF('dn_face_main_ctrl')[:4], [
            'dn_face_main_ctrl_grp2', 'dn_face_main_ctrl_grp1',
            'face_main_ctrl', 'face_main_ctrl_grp2'])

    def test_eye_and_eyelid_hierarchy(self):
        self.createF()
        self.assertEqual(_parentChainF('L_eyeild_main_ctrl')[:3], [
            'L_eyeild_main_ctrl_grp2', 'L_eyeild_main_ctrl_grp1',
            'up_face_main_ctrl'])
        self.assertEqual(_parentChainF('L_up_eyeild_main_ctrl')[:3], [
            'L_up_eyeild_main_ctrl_grp2', 'L_up_eyeild_main_ctrl_grp1',
            'L_eyeild_main_ctrl'])
        self.assertEqual(_parentChainF('in_L_up_eyeild_main_ctrl')[:3], [
            'in_L_up_eyeild_main_ctrl_grp2', 'in_L_up_eyeild_main_ctrl_grp1',
            'L_eyeild_main_ctrl'])
        for ctrl in ('L_up_eyeild_ctrl1', 'L_up_eyeild_ctrl3',
                     'L_eyeild_ctrl1', 'L_eyeild_ctrl4',
                     'in_L_eyeild_ctrl1', 'in_L_up_eyeild_ctrl1'):
            self.assertEqual(_parentChainF(ctrl)[2], 'L_eyeild_main_ctrl', ctrl)
        self.assertEqual(_parentChainF('L_up_eyeild_ctrl2')[2],
                         'L_up_eyeild_main_ctrl')
        self.assertEqual(_parentChainF('L_dn_eyeild_ctrl2')[2],
                         'L_dn_eyeild_main_ctrl')
        self.assertEqual(_parentChainF('in_L_dn_eyeild_ctrl2')[2],
                         'in_L_dn_eyeild_main_ctrl')

    def test_face_part_hierarchy(self):
        self.createF()
        cases = {
            'L_cheek_ctrl11': 'face_main_ctrl',
            'L_cheek_ctrl8': 'jaw_ctrl',
            'L_eyebrow_ctrl1': 'L_eyebrow_main_ctrl',
            'L_eyebrow_ctrl6': 'up_face_main_ctrl',
            'L_nose_ctrl4': 'nose_main_ctrl',
            'C_none_ctrl3': 'up_face_main_ctrl',
            'up_teeth_ctrl': 'dn_face_main_ctrl',
            'dn_teeth_ctrl': 'jaw_ctrl',
            'C_up_oralCavity_ctrl4': 'dn_face_main_ctrl',
            'C_dn_oralCavity_ctrl2': 'jaw_ctrl',
            'tongue_ctrl1': 'jaw_ctrl'}
        for ctrl, father in cases.items():
            self.assertEqual(_parentChainF(ctrl)[2], father, ctrl)

    def test_ctrl_names_and_world_alignment(self):
        self.createF()
        for ctrl, joint in (('L_cheek_ctrl11', 'L_cheek_joint11'),
                            ('in_L_up_eyeild_ctrl2', 'in_L_up_eyeild_joint2'),
                            ('tongue_ctrl5', 'tongue_joint5')):
            self.assertEqual(h.worldTransformF(ctrl), h.worldTransformF(joint))
        self.assertFalse(cmds.objExists('L_cheek_joint11_ctrl'))
        target = cmds.parentConstraint('L_eyeild_joint1_parentConstraint1',
                                       q=True, targetList=True)
        self.assertEqual(target, ['L_eyeild_ctrl1'])


class TestEyelidDrivenKeys(_FaceCase):
    def test_follow_attr_connects_to_blend_parent(self):
        self.createF()
        for ctrl, joint in EYEILD_FOLLOW.items():
            self.assertTrue(cmds.attributeQuery('follow', node=ctrl, exists=True), ctrl)
            self.assertTrue(cmds.attributeQuery('follow', node=ctrl, keyable=True), ctrl)
            self.assertEqual(cmds.attributeQuery('follow', node=ctrl, minimum=True), [0.0])
            self.assertEqual(cmds.attributeQuery('follow', node=ctrl, maximum=True), [1.0])
            self.assertEqual(cmds.getAttr(ctrl + '.follow'), 1.0)
            self.assertEqual(
                cmds.listConnections(ctrl + '.follow', s=False, d=True, plugs=True),
                [ctrl + '_grp1.blendParent1'])
            con = ctrl + '_grp1_parentConstraint1'
            self.assertEqual(cmds.parentConstraint(con, q=True, targetList=True), [joint])

    def test_visibility_driven_curves_and_targets(self):
        self.createF()
        allCurves = []
        for ctrl in EYEILD_FOLLOW:
            curves = h.drivenKeyCurvesF(ctrl + '_grp1.visibility')
            self.assertEqual(len(curves), 6, ctrl)
            kinds = sorted(cmds.nodeType(n) for n in curves)
            self.assertEqual(kinds, ['animCurveUA'] * 3 + ['animCurveUL'] * 3)
            destinations = []
            for node in curves:
                destinations.extend(cmds.listConnections(
                    node + '.output', s=False, d=True, plugs=True) or [])
            self.assertEqual(len(destinations), 6, ctrl)
            self.assertTrue(all(cmds.nodeType(d.split('.')[0]) == 'pairBlend'
                                for d in destinations), destinations)
            allCurves.extend(curves)
        self.assertEqual(len(allCurves), 96)
        self.assertFalse(cmds.attributeQuery(
            'follow', node='L_up_eyeild_ctrl2', exists=True))


class TestErrorPaths(_FaceCase):
    def test_missing_main_joint_rejected(self):
        cmds.delete('face_main_joint')
        before = h.snapshotNamesF()
        with self.assertRaises(ValueError) as ctx:
            self.createF()
        self.assertIn('face_main_joint', str(ctx.exception))
        self.assertEqual(h.snapshotNamesF(), before)

    def test_missing_eyelid_main_joint_rejected(self):
        cmds.delete('R_eyeild_main_joint')
        with self.assertRaises(ValueError) as ctx:
            self.createF()
        self.assertIn('R_eyeild_main_joint', str(ctx.exception))

    def test_missing_main_eyebrow_rejected(self):
        cmds.delete('L_eyebrow_main_joint')
        before = h.snapshotNamesF()
        with self.assertRaises(ValueError) as ctx:
            self.createF()
        self.assertIn('L_eyebrow_main_joint', str(ctx.exception))
        self.assertEqual(h.snapshotNamesF(), before)

    def test_missing_up_main_eye_rejected(self):
        cmds.delete('L_up_eyeild_main_joint')
        with self.assertRaises(ValueError) as ctx:
            self.createF()
        self.assertIn('L_up_eyeild_main_joint', str(ctx.exception))

    def test_missing_jaw_ctrl_uses_fallback_group(self):
        h.newSceneF()
        self.data = h.faceJointDataF()
        h.faceJointRigF(self.data, withJawCtrl=False)
        snapshot = copy.deepcopy(self.data)
        self.createF()
        self.assertTrue(cmds.objExists('jawOtherCtrlGrp'))
        self.assertEqual(_parentChainF('L_cheek_ctrl8')[2], 'jawOtherCtrlGrp')
        self.assertEqual(self.data, snapshot)
        self.assertEqual(rig.ThCreateFaceCtrl.data['jawCtrl'], 'jaw_ctrl')

    def test_import_face_ui_missing_file(self):
        with self.assertRaises(RuntimeError):
            rig.ThImportFaceUiCtrl('no_such_face_ctrl')
        self.assertFalse(cmds.objExists('face_ctrl'))

    def test_import_face_ui_skips_when_face_ctrl_exists(self):
        cmds.spaceLocator(name='face_ctrl')
        before = h.snapshotNamesF()
        rig.ThImportFaceUiCtrl('faceCtrl_1')
        self.assertEqual(h.snapshotNamesF(), before)


class TestUndo(_FaceCase):
    def test_single_undo_restores_scene(self):
        rig.ThCreateFaceCtrl.data = copy.deepcopy(self.data)
        before = h.snapshotNamesF()
        with h.undoChunkF():
            rig.ThCreateFaceCtrl()
        self.assertTrue(cmds.objExists('face_main_ctrl'))
        cmds.undo()
        self.assertFalse(cmds.objExists('face_main_ctrl'))
        self.assertEqual(h.snapshotNamesF(), before)


class TestEyeildFollowExpressions(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        cmds.spaceLocator(name='face_ctrl')
        cmds.spaceLocator(name='AimEye_M')
        for name in ('Eye_L', 'Eye_R', 'L_up_eyeild_main_ctrl',
                     'L_dn_eyeild_main_ctrl', 'R_up_eyeild_main_ctrl',
                     'R_dn_eyeild_main_ctrl', 'ui_L_up_eyeild_ctrl',
                     'ui_L_eyeMain_ctrl1', 'ui_R_up_eyeild_ctrl',
                     'ui_R_eyeMain_ctrl1'):
            cmds.spaceLocator(name=name)

    def followF(self):
        rig.ThFaceRigEyeildFollow()

    def test_follow_attrs(self):
        self.followF()
        for attr, default in (('L_up_eyeild_follow', .5),
                              ('R_up_eyeild_follow', .5),
                              ('L_dn_eyeild_follow', .2),
                              ('R_dn_eyeild_follow', .2)):
            self.assertEqual(cmds.getAttr('AimEye_M.' + attr), default)
            self.assertTrue(cmds.attributeQuery(attr, node='AimEye_M', keyable=True))

    def test_expressions_and_groups(self):
        self.followF()
        exps = sorted(cmds.ls(type='expression') or [])
        self.assertEqual(exps, ['eyeildFollow_EX1', 'eyeildFollow_EX2'])
        ex1 = cmds.getAttr('eyeildFollow_EX1.expression')
        ex2 = cmds.getAttr('eyeildFollow_EX2.expression')
        self.assertIn('Eye_L.rz', ex1)
        self.assertIn('AimEye_M.L_up_eyeild_follow', ex1)
        self.assertIn('L_up_eyeild_main_ctrl_grp1.rx', ex1)
        self.assertIn('Eye_R.ry', ex2)
        self.assertIn('R_dn_eyeild_main_ctrl_grp2.rz', ex2)
        for name in ('L_up_eyeild_main_ctrl', 'L_dn_eyeild_main_ctrl',
                     'R_up_eyeild_main_ctrl', 'R_dn_eyeild_main_ctrl'):
            self.assertEqual(_parentChainF(name)[:2],
                             [name + '_grp2', name + '_grp1'])

    def test_single_undo_restores_scene(self):
        before = h.snapshotNamesF()
        with h.undoChunkF():
            self.followF()
        cmds.undo()
        self.assertEqual(h.snapshotNamesF(), before)


if __name__ == '__main__':
    unittest.main()
