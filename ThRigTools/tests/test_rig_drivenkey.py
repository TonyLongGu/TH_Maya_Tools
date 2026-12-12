# -*- coding:utf-8 -*-
"""Slice 12：driven key 系統的行為契約（重構後仍須成立）。

期望值（notes 字串、grp／animCurve 命名、key 時間與值）是 2026-12-12
以 mayapy 2024＋本切片前的程式實測後釘住；OLD_NOTES 是同一版寫出的字串，
當成舊格式 fixture。UI 只收集參數，資料存取與 key 設定由 ThDrivenKeySystem
負責，這裡直接測 core 那層。
"""
import ast
import contextlib
import io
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

SYS = rig.ThDrivenKeySystem
DATA_NODE = 'drivenKeySystem_data'
OLD_NOTES = (
    "{'test_ctrl.test': {'obj': ['obj1', 'obj2'], "
    "'grp': ['test_ctrl_test__obj1_grp1', 'test_ctrl_test__obj2_grp1'], "
    "'value': [0.0, 1.0]}}")


def captureF(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = func(*args, **kwargs)
    return ret, buf.getvalue()


class DrivenKeyCase(unittest.TestCase):
    """共用 fixture：ctrl＋自訂屬性、兩個要被驅動的 locator。"""

    def setUp(self):
        h.newSceneF()
        self.ctrl = h.drivenKeyCtrlF()
        self.ctrlAttr = self.ctrl + '.test'
        self.obj1 = cmds.spaceLocator(name='obj1')[0]
        self.obj2 = cmds.spaceLocator(name='obj2')[0]

    def buildF(self, **kwargs):
        return h.drivenKeySystemF(
            self.ctrlAttr, [self.obj1, self.obj2], **kwargs)

    def notesF(self):
        return h.drivenKeyNotesF()


class TestCreateBehavior(DrivenKeyCase):
    def test_data_node_and_notes_format(self):
        self.buildF()
        self.assertTrue(cmds.objExists(DATA_NODE))
        self.assertTrue(cmds.attributeQuery('notes', node=DATA_NODE, exists=True))
        self.assertIsInstance(self.notesF(), str)
        self.assertEqual(
            self.notesF(),
            "{'test_ctrl.test': {'obj': ['obj1', 'obj2'], "
            "'grp': ['test_ctrl_test__obj1_grp1', 'test_ctrl_test__obj2_grp1'], "
            "'value': [0.0]}}")

    def test_grp_naming_and_parenting(self):
        self.buildF()
        self.assertEqual(
            h.namesF(['test_ctrl_test__obj1_grp1', 'test_ctrl_test__obj2_grp1']),
            ['test_ctrl_test__obj1_grp1', 'test_ctrl_test__obj2_grp1'])
        self.assertIsNone(cmds.listRelatives(
            'test_ctrl_test__obj1_grp1', parent=True),
            'grp 留在世界層，物件才是 grp 的子節點')
        self.assertEqual(h.parentChainF(self.obj1), ['test_ctrl_test__obj1_grp1'])
        self.assertEqual(h.parentChainF(self.obj2), ['test_ctrl_test__obj2_grp1'])

    def test_keyframe_wiring_and_naming(self):
        self.buildF()
        for grp in ('test_ctrl_test__obj1_grp1', 'test_ctrl_test__obj2_grp1'):
            curve = h.drivenKeyCurveF(grp)
            self.assertEqual(curve, grp + '_translateY')
            self.assertEqual(cmds.nodeType(curve), 'animCurveUL')
            self.assertEqual(
                cmds.listConnections(curve + '.input', s=True, d=False, plugs=True),
                [self.ctrlAttr], 'input 接驅動屬性')
            self.assertEqual(
                cmds.listConnections(curve + '.output', s=False, d=True, plugs=True),
                [grp + '.translateY'], 'output 接被驅動屬性')
            self.assertEqual(h.drivenKeyTimesValuesF(curve), ([0.0], [0.0]))
            self.assertEqual(cmds.keyframe(curve, q=True, keyframeCount=True), 1)

    def test_second_value_adds_key_and_notes_value(self):
        self.buildF()
        grp = 'test_ctrl_test__obj1_grp1'
        cmds.setAttr(self.ctrlAttr, 1.0)
        cmds.setAttr(grp + '.ty', 2.0)
        self.buildF()
        curve = h.drivenKeyCurveF(grp)
        self.assertEqual(h.drivenKeyTimesValuesF(curve), ([0.0, 1.0], [0.0, 2.0]))
        self.assertIn("'value': [0.0, 1.0]", self.notesF())

    def test_driver_value_interpolates_linearly(self):
        self.buildF()
        grp = 'test_ctrl_test__obj1_grp1'
        cmds.setAttr(self.ctrlAttr, 1.0)
        cmds.setAttr(grp + '.ty', 2.0)
        self.buildF()
        cmds.setAttr(self.ctrlAttr, 0.5)
        self.assertAlmostEqual(cmds.getAttr(grp + '.ty'), 1.0, places=5)

    def test_isGrp_false_keys_object_directly(self):
        self.buildF(isGrp=False, isPrefix=False)
        self.assertEqual(self.notesF(),
                         "{'test_ctrl.test': {'obj': ['obj1', 'obj2'], "
                         "'grp': ['obj1', 'obj2'], 'value': [0.0]}}")
        curve = h.drivenKeyCurveF(self.obj1)
        self.assertEqual(curve, 'obj1_translateY')
        self.assertEqual(
            cmds.listConnections(curve + '.output', s=False, d=True, plugs=True),
            ['obj1.translateY'])

    def test_empty_ctrlAttr_raises_value_error(self):
        with self.assertRaises(ValueError):
            h.drivenKeySystemF('', [self.obj1])


class TestDataAccess(DrivenKeyCase):
    def test_get_round_trip_via_set(self):
        self.buildF()
        grp = 'test_ctrl_test__obj1_grp1'
        cmds.setAttr(self.ctrlAttr, 1.0)
        cmds.setAttr(grp + '.ty', 2.0)
        self.buildF()
        data = SYS.getDrivenKeyDataF()
        expected = {'test_ctrl.test': {
            'obj1': {'translateY': {0.0: 0.0, 1.0: 2.0}},
            'obj2': {'translateY': {0.0: 0.0, 1.0: 0.0}}}}
        self.assertEqual(data, expected)
        # 重建場景後用同一份資料還原
        h.newSceneF()
        ctrl = h.drivenKeyCtrlF()
        obj1 = cmds.spaceLocator(name='obj1')[0]
        obj2 = cmds.spaceLocator(name='obj2')[0]
        cmds.setAttr(ctrl + '.test', 0.5)
        SYS.setDrivenKeyDataF(data)
        self.assertEqual(SYS.getDrivenKeyDataF(), expected)
        self.assertEqual(
            cmds.getAttr(ctrl + '.test'), 0.5, '載入後把 ctrl 值還原')
        self.assertEqual(h.parentChainF(obj1), ['test_ctrl_test__obj1_grp1'])
        curve = h.drivenKeyCurveF('test_ctrl_test__obj1_grp1')
        self.assertEqual(h.drivenKeyTimesValuesF(curve), ([0.0, 1.0], [0.0, 2.0]))
        cmds.setAttr(ctrl + '.test', 1.0)
        self.assertAlmostEqual(
            cmds.getAttr('test_ctrl_test__obj2_grp1.ty'), 0.0, places=5)

    def test_json_string_keys_load(self):
        self.buildF()
        cmds.setAttr(self.ctrlAttr, 1.0)
        cmds.setAttr('test_ctrl_test__obj1_grp1.ty', 2.0)
        self.buildF()
        jsonData = json.loads(json.dumps(SYS.getDrivenKeyDataF()))
        h.newSceneF()
        h.drivenKeyCtrlF()
        cmds.spaceLocator(name='obj1')
        cmds.spaceLocator(name='obj2')
        SYS.setDrivenKeyDataF(jsonData)
        curve = h.drivenKeyCurveF('test_ctrl_test__obj1_grp1')
        self.assertEqual(h.drivenKeyTimesValuesF(curve), ([0.0, 1.0], [0.0, 2.0]))

    def test_old_notes_literal_reads_back(self):
        cmds.group(em=True, n=DATA_NODE)
        cmds.addAttr(DATA_NODE, sn='nts', ln='notes', dt='string')
        cmds.setAttr(DATA_NODE + '.notes', OLD_NOTES, type='string')
        self.assertEqual(SYS.loadSysDataF(), ast.literal_eval(OLD_NOTES))
        self.assertEqual(self.notesF(), OLD_NOTES)

    def test_load_missing_node_returns_empty(self):
        self.assertEqual(SYS.loadSysDataF(), {})
        self.assertIsNone(SYS.getDrivenKeyDataF())

    def test_bad_notes_treated_as_empty(self):
        cmds.group(em=True, n=DATA_NODE)
        cmds.addAttr(DATA_NODE, sn='nts', ln='notes', dt='string')
        cmds.setAttr(DATA_NODE + '.notes', 'not a dict', type='string')
        self.assertEqual(SYS.loadSysDataF(), {})
        self.assertEqual(SYS.getDrivenKeyDataF(), {})
        ret, _out = captureF(SYS().reDataF)
        self.assertIsNone(ret)
        self.assertEqual(self.notesF(), '{}')

    def test_save_writes_exact_string(self):
        cmds.group(em=True, n=DATA_NODE)
        cmds.addAttr(DATA_NODE, sn='nts', ln='notes', dt='string')
        SYS.saveSysDataF({'ctrl.tx': {'obj': ['a'], 'grp': ['g']}})
        self.assertEqual(self.notesF(),
                         "{'ctrl.tx': {'obj': ['a'], 'grp': ['g']}}")

    def test_set_error_paths_do_not_raise(self):
        cmds.group(em=True, n=DATA_NODE)
        cmds.addAttr(DATA_NODE, sn='nts', ln='notes', dt='string')
        cases = [
            ('missing ctrl', {'ghost.tx': {'obj1': {'translateY': {0.0: 1.0}}}}),
            ('missing obj', {self.ctrlAttr: {'ghost': {'translateY': {0.0: 1.0}}}}),
            ('missing attr', {self.ctrlAttr: {'obj1': {'noSuchAttr': {0.0: 1.0}}}}),
            ('missing ctrl attr', {self.ctrl + '.ghost':
                                   {'obj1': {'translateY': {0.0: 1.0}}}}),
        ]
        for label, data in cases:
            with self.subTest(label=label):
                ret, out = captureF(SYS.setDrivenKeyDataF, data)
                self.assertIsNone(ret)
                self.assertTrue(out, '錯誤路徑要留下訊息，不能靜默')
        self.assertIsNone(h.drivenKeyCurveF(self.obj1, 'translateY'))


class TestDelete(DrivenKeyCase):
    def test_delete_one_object_keeps_other_and_own_data(self):
        self.buildF()
        SYS().deleteF([self.ctrlAttr], [self.obj1])
        self.assertTrue(cmds.objExists(DATA_NODE))
        self.assertTrue(cmds.objExists(self.obj1), '只刪 group，不刪被驅動物件')
        self.assertFalse(cmds.objExists('test_ctrl_test__obj1_grp1'))
        self.assertTrue(cmds.objExists('test_ctrl_test__obj2_grp1'))
        self.assertIsNone(h.drivenKeyCurveF(self.obj1))
        self.assertIsNotNone(h.drivenKeyCurveF('test_ctrl_test__obj2_grp1'))
        self.assertEqual(
            self.notesF(),
            "{'test_ctrl.test': {'obj': ['obj2'], "
            "'grp': ['test_ctrl_test__obj2_grp1'], 'value': [0.0]}}")

    def test_delete_foreign_driven_key_untouched(self):
        self.buildF()
        fCtrl = h.drivenKeyCtrlF('f_ctrl', 'f')
        foreign = cmds.spaceLocator(name='foreign')[0]
        cmds.setAttr(fCtrl + '.f', 1.0)
        cmds.setDrivenKeyframe(foreign + '.ty', cd=fCtrl + '.f')
        foreignCurve = h.drivenKeyCurveF(foreign)
        SYS().deleteF([self.ctrlAttr])
        self.assertFalse(cmds.objExists(DATA_NODE))
        self.assertTrue(cmds.objExists(foreignCurve), '不碰別人的 driven key')
        self.assertIsNotNone(h.drivenKeyCurveF(foreign))

    def test_delete_last_ctrl_attr_removes_data_node(self):
        self.buildF()
        SYS().deleteF([self.ctrlAttr])
        self.assertFalse(cmds.objExists(DATA_NODE))
        self.assertFalse(cmds.objExists('test_ctrl_test__obj1_grp1'))
        self.assertTrue(cmds.objExists(self.obj1))
        self.assertTrue(cmds.objExists(self.obj2))

    def test_delete_missing_data_node_is_noop(self):
        ret, _out = captureF(SYS().deleteF, [self.ctrlAttr])
        self.assertIsNone(ret)
        self.assertFalse(cmds.objExists(DATA_NODE), '不要為了刪除而建資料節點')

    def test_delete_unknown_ctrl_attr_is_noop(self):
        self.buildF()
        before = self.notesF()
        SYS().deleteF(['other_ctrl.tx'])
        self.assertEqual(self.notesF(), before)


class TestUndo(DrivenKeyCase):
    def test_app_is_single_undo(self):
        h.assertUndoRestoresF(self.buildF)
        self.assertFalse(cmds.objExists(DATA_NODE))
        self.assertFalse(cmds.objExists('test_ctrl_test__obj1_grp1'))
        self.assertEqual(h.parentChainF(self.obj1), [])

    def test_delete_is_single_undo(self):
        self.buildF()
        before = self.notesF()
        h.assertUndoRestoresF(
            lambda: SYS().deleteF([self.ctrlAttr], [self.obj1]))
        self.assertEqual(self.notesF(), before)
        self.assertTrue(cmds.objExists('test_ctrl_test__obj1_grp1'))
        self.assertIsNotNone(h.drivenKeyCurveF('test_ctrl_test__obj1_grp1'))


if __name__ == '__main__':
    unittest.main()
