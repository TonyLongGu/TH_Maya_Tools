# -*- coding:utf-8 -*-
"""Slice 15：`.notes` 共用資料層（readNotesF／writeNotesF）與各功能讀回契約。

fixture 是 2026-12-12 以 mayapy 2024 實測各功能真正寫進節點的 notes 字串
（鏡像、driven key、擠壓 joint、牽動系統、局部蒙皮）。所有內容都是純
Python literal；舊版用 eval，本切片改用 ast.literal_eval，格式不變。
"""
import ast
import os
import sys
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

NODE = 'thNotes_test_data'
ATTR = 'notes'

# 實測字串（與舊版 str(dict) 逐字相同）
NOTE_MIRROR = (
    "{'list1': ['ctrl_L'], 'list2': ['ctrl_R'], 'axial': 'x', "
    "'setAttrList': ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'), "
    "'transferData': False, 'getLocList': {False: ['thMirror_refLoc1'], "
    "True: ['thMirror_refLoc2']}, 'setLocList': {False: ['thMirror_obj1'], "
    "True: ['thMirror_obj2']}, 'commonList': []}")
NOTE_DRIVEN = "{'ctrl.tx': {'obj': ['a'], 'grp': ['g']}}"
NOTE_EXTRUDE = "{'j1_muscle_joint1': 'j1', 'j1_muscle_joint2': 'root'}"
NOTE_SIMPLIFY = "{'mesh': 'simpMeshCopy', 'select': ['simpMesh.vtx[0]'], 'base': 'simpMesh'}"
NOTE_AFFECT = (
    "{'label': {'testAffect': {'objs': ['affectCube'], 'ctrl': ['affectCube'], "
    "'del': ['testAffect_affectCube_affectSystem_SR', 'testAffect_affectSystem_EX']}}, "
    "'locator': {'affectCube_object1_affectSystem_LO': ['testAffect']}}")


class _SceneTestCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def makeDataNodeF(self, name=NODE, text=None):
        if cmds.objExists(name):
            cmds.delete(name)
        cmds.group(em=True, n=name)
        cmds.addAttr(name, sn='nts', ln=ATTR, dt='string')
        if text is not None:
            cmds.setAttr('{}.{}'.format(name, ATTR), text, type='string')
        return name


class TestReadNotesF(_SceneTestCase):
    def test_old_literal_fixtures_read_back(self):
        for name, text in (
                ('mirror', NOTE_MIRROR),
                ('drivenKey', NOTE_DRIVEN),
                ('extrude', NOTE_EXTRUDE),
                ('simplify', NOTE_SIMPLIFY),
                ('affectSystem', NOTE_AFFECT)):
            with self.subTest(data=name):
                node = self.makeDataNodeF(text=text)
                self.assertEqual(rig.readNotesF(node), ast.literal_eval(text))
                self.assertEqual(cmds.getAttr(node + '.notes'), text,
                                 '讀取不可改寫原始字串')
                cmds.delete(node)

    def test_empty_string_returns_none(self):
        for text in ('', '   ', '\n\t'):
            with self.subTest(text=repr(text)):
                node = self.makeDataNodeF(text=text)
                self.assertIsNone(rig.readNotesF(node))

    def test_missing_node_returns_none(self):
        self.assertFalse(cmds.objExists('no_such_node'))
        self.assertIsNone(rig.readNotesF('no_such_node'))

    def test_missing_attribute_returns_none(self):
        cmds.group(em=True, n=NODE)
        self.assertFalse(cmds.attributeQuery(ATTR, node=NODE, exists=True))
        self.assertIsNone(rig.readNotesF(NODE))

    def test_bad_literal_warns_and_returns_none(self):
        node = self.makeDataNodeF(text='not a dict')
        with h.captureMayaOutputF() as cap:
            self.assertIsNone(rig.readNotesF(node))
        self.assertIn('readNotesF', cap['text'])

    def test_nts_short_name_is_accepted(self):
        cmds.group(em=True, n=NODE)
        cmds.addAttr(NODE, sn='nts', ln='notes', dt='string')
        cmds.setAttr(NODE + '.nts', "{'a': 1}", type='string')
        self.assertEqual(rig.readNotesF(NODE), {'a': 1})


class TestWriteNotesF(_SceneTestCase):
    def test_write_is_repr_and_round_trips(self):
        node = self.makeDataNodeF()
        data = {'mesh': 'm', 'select': ['m.vtx[0]'], 'base': 'm',
                'values': [1, 2.5, True, None]}
        self.assertTrue(rig.writeNotesF(node, data))
        self.assertEqual(cmds.getAttr(node + '.notes'), repr(data))
        self.assertEqual(rig.readNotesF(node), data)

    def test_write_empty_containers(self):
        node = self.makeDataNodeF()
        for data in ({}, [], (), '', 0, False, None):
            with self.subTest(data=repr(data)):
                self.assertTrue(rig.writeNotesF(node, data))
                self.assertEqual(cmds.getAttr(node + '.notes'), repr(data))
                self.assertEqual(rig.readNotesF(node), data)

    def test_write_missing_node_warns_and_returns_false(self):
        with h.captureMayaOutputF() as cap:
            self.assertFalse(rig.writeNotesF('no_such_node', {'a': 1}))
        self.assertIn('writeNotesF', cap['text'])

    def test_write_missing_attribute_warns_and_returns_false(self):
        cmds.group(em=True, n=NODE)
        with h.captureMayaOutputF() as cap:
            self.assertFalse(rig.writeNotesF(NODE, {'a': 1}))
        self.assertIn('writeNotesF', cap['text'])


class TestFeatureReadPaths(_SceneTestCase):
    def test_simplify_poly_reads_old_literal(self):
        self.makeDataNodeF('ThSimplifyPolyDoSkin_data', NOTE_SIMPLIFY)
        self.assertEqual(rig.ThSimplifyPolyDoSkin().data,
                         {'mesh': 'simpMeshCopy',
                          'select': ['simpMesh.vtx[0]'], 'base': 'simpMesh'})

    def test_grp_save_data_get_and_bad_data(self):
        gsd = rig.ThGrpSaveData('thNotes_grp_data')
        gsd.setF({'mesh': ['a'], 'path': 'x'})
        self.assertEqual(cmds.getAttr('thNotes_grp_data.notes'),
                         "{'mesh': ['a'], 'path': 'x'}")
        self.assertEqual(gsd.getF(), {'mesh': ['a'], 'path': 'x'})
        cmds.setAttr('thNotes_grp_data.notes', 'broken', type='string')
        with h.captureMayaOutputF() as cap:
            self.assertIsNone(gsd.getF())
        self.assertIn('readNotesF', cap['text'])

    def test_drivenkey_old_literal_reads_back(self):
        self.makeDataNodeF('drivenKeySystem_data', NOTE_DRIVEN)
        self.assertEqual(rig.ThDrivenKeySystem.loadSysDataF(),
                         {'ctrl.tx': {'obj': ['a'], 'grp': ['g']}})

    def test_extrude_create_and_reset_round_trip(self):
        cmds.joint(n='root')
        cmds.joint(n='j1')
        cmds.group(em=True, n='old')
        self.makeDataNodeF('extrude_data', "{'old': 'root'}")
        ej = rig.ThExtrudeJoint('j1', quantity=2)
        ej.createJointF()
        self.assertEqual(rig.readNotesF('extrude_data'), {
            'old': 'root',
            ej.newJoint[0]: 'j1',
            ej.newJoint[1]: 'root'})
        cmds.delete(ej.newJoint[0])
        ej.resetSysDataF()
        self.assertEqual(rig.readNotesF('extrude_data'), {
            'old': 'root', ej.newJoint[1]: 'root'})

    def test_affect_system_create_pose_and_delete(self):
        cube = cmds.polyCube(n='affectCube')[0]
        cls = rig.ThAffectSystem(objs=[cube], name='testAffect', aim='x')
        cls.createF()
        data = rig.readNotesF('affectSystem_data')
        self.assertEqual(data['label']['testAffect']['objs'], [cube])
        self.assertEqual(data['label']['testAffect']['ctrl'], [cube])
        self.assertTrue(data['label']['testAffect']['del'])

        cls.savePoseF('start')
        cls.savePoseF('end')
        cls.setDataF()
        data = rig.readNotesF('affectSystem_data')
        self.assertEqual(data['label']['testAffect']['pose'],
                         {'start': [[0.0, 0.0, 0.0]], 'end': [[0.0, 0.0, 0.0]]})
        self.assertEqual(data['label']['testAffect']['ctrl pose'],
                         {'start': [[0.0, 0.0, 0.0]], 'end': [[0.0, 0.0, 0.0]]})

        # 第二次 createF 走編輯模式，讀回同一份資料且不重複寫入
        rig.ThAffectSystem(objs=[cube], name='testAffect', aim='x').createF()
        self.assertEqual(rig.readNotesF('affectSystem_data'), data)
        cls.setCtrlF('start', ['testAffect'])
        cls.checkLocRrotateF()

        cls.deleteAttrF(['testAffect'])
        self.assertFalse(cmds.objExists('affectSystem_data'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
