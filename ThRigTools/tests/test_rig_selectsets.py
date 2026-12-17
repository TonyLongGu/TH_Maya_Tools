# -*- coding:utf-8 -*-
"""Slice 2：列表工具／選擇集的行為契約（重構後仍須成立）。

`.notes` 格式與舊版 str(dict) 逐字相同；讀取改用 ast.literal_eval，仍能讀回
舊格式。mayapy 沒有可靠的 Qt 事件迴圈，面板只測抽出來的 static 方法。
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
SOAD = rig.ThSaveObjsAttrData
PANEL = rig.ThUiToolBoxSelectSet
# 2026-12-12 以 mayapy 2024＋本切片前的程式實測寫出的真實 notes 內容。
NOTES_FIXTURE = (
    "{1: [[['pCube', [['visibility', True], ['translateX', 2.5], "
    "['translateY', 0.0], ['translateZ', 0.0], ['rotateX', 0.0], "
    "['rotateY', 0.0], ['rotateZ', 0.0], ['scaleX', 2.0], ['scaleY', 1.0], "
    "['scaleZ', 1.0]]], ['j1', [['visibility', True], ['translateX', 1.0], "
    "['translateY', 2.0], ['translateZ', 3.0], ['rotateX', 0.0], "
    "['rotateY', 29.999999999999996], ['rotateZ', 0.0], ['scaleX', 1.0], "
    "['scaleY', 1.0], ['scaleZ', 1.0]]]], 'pCube...']}"
)
SYS = 'mySetsSystem_data'
DATA1 = {1: [[['pCube', [['tx', 1.0]]]], 'pCube']}
DATA2 = {2: [[['pCube', [['tx', 2.0]]]], 'pCube']}


class _SceneTestCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)


class TestNotesConversion(unittest.TestCase):
    def test_format_roundtrip_legacy_fixture_and_empty(self):
        self.assertEqual(SOAD.toNotesF(DATA1), str(DATA1))
        self.assertEqual(SOAD.toNotesF({}), '{}')
        self.assertEqual(SOAD.fromNotesF(SOAD.toNotesF(DATA1)), DATA1)
        saveData, text = SOAD.fromNotesF(NOTES_FIXTURE)[1]
        self.assertEqual((text, [n[0] for n in saveData]), ('pCube...', ['pCube', 'j1']))
        self.assertEqual(saveData[0][1][1], ['translateX', 2.5])
        self.assertEqual(saveData[1][1][2], ['translateY', 2.0])
        notes = "{1: [{'pCube': {'tx': 1.5, 'tag': 'a'}}, 'pCube']}"
        self.assertEqual(SOAD.fromNotesF(notes), {
            1: [[['pCube', [['tx', 1.5], ['tag', 'a']]]], 'pCube']})
        for empty in (None, '', '   \n'):
            self.assertEqual(SOAD.fromNotesF(empty), {})
    def test_rejects_non_literal_and_wrong_structure(self):
        for notes in ('1 + 1', '__import__("os").getcwd()', '[1, 2]',
                      '{1: 2}', '{1: [[["a"]], "a"]}',
                      "{True: [[['pCube', None]], 'pCube']}"):
            with self.assertRaises(ValueError):
                SOAD.fromNotesF(notes)
        for bad in ('abc', [['pCube']], [['pCube', None, 1]]):
            with self.assertRaises(ValueError):
                SOAD.toDataListF(bad)


class TestAttrSnapshot(_SceneTestCase):
    def test_float_roundtrip_cube_and_joint(self):
        cube = h.polyCubeF('pCube')
        joint = h.jointChainF(count=1, prefix='j')[0]
        cmds.setAttr(cube + '.tx', 2.5)
        cmds.setAttr(cube + '.sx', 2.0)
        cmds.setAttr(joint + '.ry', 30.0)
        soad = SOAD([cube, joint])
        soad.saveF()
        cmds.setAttr(cube + '.tx', 9.0)
        cmds.setAttr(cube + '.sx', 3.0)
        cmds.setAttr(joint + '.ry', -5.0)
        self.assertEqual(SOAD(data=soad.data).redoSaveF(), [])
        h.assertAttrsF([cube], ['tx', 'sx'], [2.5, 2.0], message='還原後 ')
        h.assertAttrsF([joint], ['ry'], [30.0], message='還原後 ')
    def test_string_int_and_compound_roundtrip(self):
        cube = h.polyCubeF('pCube')
        cmds.addAttr(cube, ln='tag', dt='string', k=True)
        cmds.addAttr(cube, ln='count', at='long', k=True)
        cmds.setAttr(cube + '.tag', '中 text', type='string')
        cmds.setAttr(cube + '.count', 7)
        cmds.setAttr(cube + '.translate', 1.0, 2.0, 3.0)
        soad = SOAD([cube], ['tag', 'count', 'translate'])
        soad.saveF()
        cmds.setAttr(cube + '.tag', 'changed', type='string')
        cmds.setAttr(cube + '.count', 99)
        cmds.setAttr(cube + '.ty', 9.0)
        self.assertEqual(SOAD(data=soad.data).redoSaveF(), [])
        h.assertAttrsF([cube], ['tag', 'count', 'ty'],
                       ['中 text', 7, 2.0], message='還原後 ')
    def test_message_skipped_errors_reported_and_undo(self):
        cube = h.polyCubeF('pCube')
        cmds.addAttr(cube, ln='pointer', at='message')
        soad = SOAD([cube], ['pointer', 'tx'])
        soad.saveF()
        self.assertEqual([a for a, v in soad.data[0][1]], ['tx'])
        errors = SOAD(data=[['ghost', [['tx', 1.0]]]]).redoSaveF()
        self.assertEqual([e[:2] for e in errors], [['ghost', 'tx']])
        empty = SOAD([])
        empty.saveF()
        self.assertEqual((empty.data, empty.redoSaveF()), ([], []))
        cmds.setAttr(cube + '.tx', 5.0)
        with h.undoChunkF():
            SOAD(data=soad.data).redoSaveF()
        cmds.undo()
        h.assertAttrsF([cube], ['tx'], [5.0], message='undo 後 ')


class TestSetsNode(_SceneTestCase):
    def test_save_load_single_node_and_missing(self):
        SOAD.saveToNodeF(SYS, DATA1)
        self.assertEqual(SOAD.loadFromNodeF(SYS), DATA1)
        self.assertEqual(cmds.getAttr(SYS + '.notes'), str(DATA1))
        SOAD.saveToNodeF(SYS, DATA2)
        self.assertEqual(len(cmds.ls(SYS + '*')), 1)
        self.assertEqual(SOAD.loadFromNodeF(SYS), DATA2)
        self.assertEqual(SOAD.loadFromNodeF('noSuchSetsData'), {})
        cmds.group(em=True, n='blankSys')
        self.assertEqual(SOAD.loadFromNodeF('blankSys'), {})
    def test_existing_node_without_notes_gets_attr(self):
        cmds.group(em=True, n=SYS)
        SOAD.saveToNodeF(SYS, DATA1)
        self.assertTrue(cmds.attributeQuery('notes', node=SYS, exists=True))
        self.assertEqual(SOAD.loadFromNodeF(SYS), DATA1)
    def test_undo_removes_created_node_and_restores_notes(self):
        rig.thDoUndoF(lambda: SOAD.saveToNodeF(SYS, DATA1))()
        self.assertTrue(cmds.objExists(SYS))
        cmds.undo()
        self.assertFalse(cmds.objExists(SYS))
        SOAD.saveToNodeF(SYS, DATA1)
        with h.undoChunkF():
            SOAD.saveToNodeF(SYS, DATA2)
        self.assertEqual(SOAD.loadFromNodeF(SYS), DATA2)
        cmds.undo()
        self.assertEqual(SOAD.loadFromNodeF(SYS), DATA1)


class TestPanelLogic(_SceneTestCase):
    def test_list_order_and_scale(self):
        self.assertEqual(PANEL.addObjsToListF(['a', 'b', 'c'], ['b', 'd']),
                         list(set(['a', 'b', 'c']) | set(['b', 'd'])))
        self.assertEqual(PANEL.removeObjsFromListF(['a', 'b', 'c'], ['b']),
                         list(set(['a', 'b', 'c']) - set(['b'])))
        cube = h.polyCubeF('pCube')
        cmds.setAttr(cube + '.tx', 2.0)
        cmds.setAttr(cube + '.sx', 2.0)
        errors = PANEL.scaleObjsAttrsF([cube], ['tx', 'sx', 'sy', 'sz'], 1.1)
        self.assertEqual(errors, [])
        h.assertAttrsF([cube], ['tx', 'sx'], [2.2, 2.1], message='縮放後 ')
        self.assertIn(['ghost', 'tx'], PANEL.scaleObjsAttrsF(['ghost'], ['tx'], 1.1))
    def test_select_reports_missing_and_keeps_found(self):
        h.polyCubeF('pCube')
        other = h.polyCubeF('otherCube')
        cmds.select(clear=True)
        self.assertEqual(PANEL.selectObjsF(['pCube', 'ghost'], 'r'), ['ghost'])
        self.assertEqual(cmds.ls(sl=True), ['pCube'])
        PANEL.selectObjsF([other], 'add')
        self.assertEqual(sorted(cmds.ls(sl=True)), ['otherCube', 'pCube'])
        cmds.select(clear=True)
        self.assertEqual(PANEL.selectObjsF([], 'r'), [])
        self.assertEqual(cmds.ls(sl=True), [])


class TestHiddenState(_SceneTestCase):
    def test_transform_shape_component_and_missing_safe(self):
        cube = h.polyCubeF('pCube')
        shape = cmds.listRelatives(cube, s=True, f=True)[0]
        self.assertFalse(PANEL.isObjHiddenF(cube))
        self.assertFalse(PANEL.isObjHiddenF(shape))
        cmds.hide(cube)
        self.assertTrue(PANEL.isObjHiddenF(cube))
        self.assertTrue(PANEL.isObjHiddenF(shape))
        self.assertTrue(PANEL.isObjHiddenF(cube + '.vtx[0]'))
        cmds.showHidden(cube)
        self.assertFalse(PANEL.isObjHiddenF(cube))
        cmds.setAttr(shape + '.visibility', 0)
        self.assertTrue(PANEL.isObjHiddenF(shape))
        self.assertFalse(PANEL.isObjHiddenF(cube))
        for bad in ('ghost', '', None, cube + '.vtx[9999]', 'ghost.vtx[0]'):
            self.assertFalse(PANEL.isObjHiddenF(bad))

    def test_parent_hidden_and_restored(self):
        cube = h.polyCubeF('pCube')
        group = cmds.group(cube, name='grp')
        cmds.hide(group)
        shape = cmds.listRelatives(cube, s=True, f=True)[0]
        self.assertTrue(PANEL.isObjHiddenF(cube))
        self.assertTrue(PANEL.isObjHiddenF(shape))
        cmds.showHidden(group)
        self.assertFalse(PANEL.isObjHiddenF(cube))
        self.assertFalse(PANEL.isObjHiddenF(shape))

    def test_display_layer_hidden_and_non_dag_safe(self):
        cube = h.polyCubeF('pCube')
        shape = cmds.listRelatives(cube, s=True, f=True)[0]
        layer = cmds.createDisplayLayer(name='hiddenLayer', empty=True)
        cmds.editDisplayLayerMembers(layer, cube)
        cmds.setAttr(layer + '.visibility', 0)
        self.assertTrue(PANEL.isObjHiddenF(cube))
        self.assertTrue(PANEL.isObjHiddenF(shape))
        cmds.setAttr(layer + '.visibility', 1)
        self.assertFalse(PANEL.isObjHiddenF(cube))
        self.assertFalse(PANEL.isObjHiddenF(shape))
        nodeSet = cmds.sets(empty=True, name='someSet')
        self.assertFalse(PANEL.isObjHiddenF(nodeSet))


if __name__ == '__main__':
    unittest.main(verbosity=2)
