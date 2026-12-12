# -*- coding:utf-8 -*-
"""Slice 6：鏡像工具（ThMirrorScaleData／ThCtrlMirrorData）的行為契約。

期望值為 2026-12-12 以 mayapy 2024＋本切片前的程式實測：左右 transform 的鏡像
（位置取負軸、旋轉取負另外兩軸、scale 不變，限初始 pose 左右對稱的用法）、
locator 系統的 15 個節點、以及 .notes 的 repr 字串（fixture 是實測抓到的字串）。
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

M = rig.ThMirrorScaleData
CTRL = rig.ThCtrlMirrorData
ALL_ATTRS = ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz')
TRS = ([4.0, 5.0, 6.0], [10.0, 20.0, 30.0], [2.0, 3.0, 4.0])
# 2026-12-12 以 Maya 2024 建立一對 ctrl_L／ctrl_R（axial='x'、九個屬性）後
# 直接讀 ThMirrorData__data.notes 得到的字串；順序與 repr 格式都要維持。
MIRROR_NOTES = (
    "{'list1': ['ctrl_L'], 'list2': ['ctrl_R'], 'axial': 'x', "
    "'setAttrList': ('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'), "
    "'transferData': False, 'getLocList': {False: ['thMirror_refLoc1'], "
    "True: ['thMirror_refLoc2']}, 'setLocList': {False: ['thMirror_obj1'], "
    "True: ['thMirror_obj2']}, 'commonList': []}")
CTRL_NOTES = "{'object_01': {'L': ['ctrl_L'], 'R': ['ctrl_R']}}"
CTRL_NOTES_TWO = ("{'object_01': {'L': ['ctrl_L'], 'R': ['ctrl_R']}, "
                  "'object_02': {'L': ['ctrl_L'], 'R': []}}")


def pairF(**kwargs):
    return h.mirrorPairF(**kwargs)


def systemF(left, right, axial='x', attrList=ALL_ATTRS):
    return M(list1=[left], list2=[right], axial=axial,
             setAttrList=attrList, transferData=False)


class TestMirrorFormula(unittest.TestCase):
    """純函式：不碰場景，只鎖公式。"""

    def test_axis_index_and_transform_formula(self):
        self.assertEqual([M.axisIndexF(a) for a in 'xyz'], [0, 1, 2])
        for bad in ('X', '', 'w', None):
            with self.assertRaises(ValueError):
                M.axisIndexF(bad)
        cases = {'x': ([-4.0, 5.0, 6.0], [10.0, -20.0, -30.0]),
                 'y': ([4.0, -5.0, 6.0], [-10.0, 20.0, -30.0]),
                 'z': ([4.0, 5.0, -6.0], [-10.0, -20.0, 30.0])}
        for axial, expected in cases.items():
            with self.subTest(axial=axial):
                self.assertEqual(M.mirrorTransformF(*TRS, axial),
                                 expected + ([2.0, 3.0, 4.0],),
                                 '位置取負軸、旋轉取負另兩軸、scale 不變')
        self.assertEqual(TRS, ([4.0, 5.0, 6.0], [10.0, 20.0, 30.0],
                               [2.0, 3.0, 4.0]), '不可改到傳入的 list')
        with self.assertRaises(ValueError):
            M.mirrorTransformF([0, 0, 0], [0, 0, 0], [1, 1, 1], 'w')


class _SceneTestCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)


class TestMirrorValues(_SceneTestCase):
    def test_mirror_pair_each_axis(self):
        cases = {'x': ((-4.0, 5.0, 6.0), (10.0, -20.0, -30.0)),
                 'y': ((4.0, -5.0, 6.0), (-10.0, 20.0, -30.0)),
                 'z': ((4.0, 5.0, -6.0), (-10.0, -20.0, 30.0))}
        for axial, (outT, outR) in cases.items():
            h.newSceneF()
            left, right = pairF()
            msd = systemF(left, right, axial)
            for attr, values in (('t', TRS[0]), ('r', TRS[1]), ('s', TRS[2])):
                cmds.setAttr('{}.{}'.format(left, attr), *values)
            msd.mirrorF(False)
            h.assertAttrsF([right], list(ALL_ATTRS),
                           list(outT) + list(outR) + TRS[2], delta=1e-4,
                           message='%s 軸鏡像（' % axial)

    def test_symmetric_initial_pose_keeps_formula(self):
        """初始 pose 左右對稱（工具的用法）時，改 L 後 R 仍是公式的鏡像。"""
        left, right = pairF(translate=tuple(TRS[0]), rotate=tuple(TRS[1]),
                            scale=tuple(TRS[2]))
        msd = systemF(left, right)
        cmds.setAttr(left + '.t', 9.0, -7.0, 8.0)
        cmds.setAttr(left + '.r', 40.0, 50.0, 60.0)
        cmds.setAttr(left + '.s', 2.5, 3.5, 4.5)
        msd.mirrorF(False)
        h.assertAttrsF([right], list(ALL_ATTRS),
                       [-9.0, -7.0, 8.0, 40.0, -50.0, -60.0, 2.5, 3.5, 4.5],
                       delta=1e-4, message='對稱初始 pose（')

    def test_offset_parent_matrix_is_kept(self):
        left, right = pairF()
        cmds.setAttr(left + '.t', 3.0, 1.0, 2.0)
        cmds.setAttr(right + '.t', -3.0, 1.0, 2.0)
        cmds.setAttr(right + '.offsetParentMatrix',
                     1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0,
                     0.0, 0.0, 1.0, 0.0, 0.5, 0.0, 0.0, 1.0, type='matrix')
        systemF(left, right).mirrorF(False)
        h.assertAttrsF([right], ['tx', 'ty', 'tz'], [-3.0, 1.0, 2.0],
                       message='offsetParentMatrix 情境的位置（')
        matrix = cmds.getAttr(right + '.offsetParentMatrix')
        self.assertEqual((matrix[0], matrix[12]), (1.0, 0.5),
                         'offsetParentMatrix 不可被鏡像改寫')


class TestLocatorSystem(_SceneTestCase):
    def test_created_nodes_and_connections(self):
        left, right = pairF()
        base = h.sceneSnapshotF()
        msd = systemF(left, right)
        self.assertEqual(len(h.sceneSnapshotF()), len(base) + 15,
                         '資料節點＋14 個附屬節點')
        self.assertEqual(cmds.attributeQuery(
            'notes', node='ThMirrorData__data', shortName=True), 'nts')
        children = cmds.listRelatives('ThMirrorData__data', c=True) or []
        self.assertEqual(len(children), 4, '參考側＋目標側各 2 個群組')
        for tag in ('thMirror_refLoc_grp', 'thMirror_obj_grp'):
            self.assertEqual(len([n for n in children if n.startswith(tag)]), 2)
        getLoc, setLoc = msd.getLocList[False][0], msd.setLocList[False][0]
        self.assertEqual(h.namesF([getLoc, setLoc]),
                         ['thMirror_refLoc1', 'thMirror_obj1'])
        for loc in (getLoc, setLoc):
            self.assertIsNone(cmds.listRelatives(loc, s=True),
                              '定位器只是空 transform，不帶 shape')
        self.assertEqual(h.parentChainF(getLoc)[:2],
                         ['thMirror_refLoc_grp1', 'thMirror_refLoc_grp2'])
        self.assertEqual(cmds.getAttr(
            '|ThMirrorData__data|thMirror_refLoc_grp2.sx'), -1.0,
            '參考側群組要用負軸 scale 做鏡像')
        self.assertEqual(h.parentChainF(setLoc)[0], 'thMirror_obj_grp1')
        constraints = cmds.listRelatives(setLoc, c=True, type='constraint') or []
        self.assertEqual(sorted(cmds.nodeType(n) for n in constraints),
                         ['parentConstraint', 'pointConstraint'])
        self.assertEqual(cmds.listConnections(getLoc + '.t', s=True, d=False),
                         [left])
        self.assertEqual(cmds.listConnections(setLoc + '.s', s=True, d=False),
                         [left])
        M.deleteSystemF()                     # step 3：刪除定位器
        self.assertEqual(h.sceneSnapshotF(), base, '不可留下 locator／constraint')
        self.assertTrue(cmds.objExists(left) and cmds.objExists(right))

    def test_notes_fixture_and_round_trip(self):
        left, right = pairF()
        msd = systemF(left, right)
        self.assertEqual(cmds.getAttr('ThMirrorData__data.notes'), MIRROR_NOTES,
                         '資料節點字串格式不可變')
        self.assertEqual(M.loadNotesF('ThMirrorData__data'), msd.data)
        M.saveNotesF('ThMirrorData__data', msd.data)
        self.assertEqual(cmds.getAttr('ThMirrorData__data.notes'), MIRROR_NOTES,
                         'load→save 要逐字相同')

    def test_old_notes_string_reads_back(self):
        """目前版本寫出的字串（fixture）能被新程式讀回同一份 data。"""
        cmds.group(em=True, n='ThMirrorData__data')
        cmds.addAttr('ThMirrorData__data', sn='nts', ln='notes', dt='string')
        cmds.setAttr('ThMirrorData__data.notes', MIRROR_NOTES, type='string')
        msd = M()
        self.assertEqual((msd.list1, msd.list2, msd.axial, msd.transferData),
                         (['ctrl_L'], ['ctrl_R'], 'x', False))
        self.assertEqual(msd.setAttrList, ALL_ATTRS)
        self.assertEqual(msd.getLocList, {False: ['thMirror_refLoc1'],
                                          True: ['thMirror_refLoc2']})
        self.assertEqual(msd.setLocList, {False: ['thMirror_obj1'],
                                          True: ['thMirror_obj2']})


class TestKeyframesAndUndo(_SceneTestCase):
    def test_time_range_mirror_keeps_key_times_and_values(self):
        left, right = pairF()
        msd = systemF(left, right, attrList=('tx', 'ty', 'tz'))
        for frame, value in ((1, 1.0), (10, 5.0)):
            cmds.currentTime(frame)
            cmds.setAttr(left + '.tx', value)
            cmds.setKeyframe(left + '.tx')
        for frame in (1, 5, 10):
            cmds.currentTime(frame)
            msd.mirrorF(False)
            cmds.setKeyframe(msd.list1 + msd.list2)
        for obj in (left, right):
            self.assertEqual(cmds.keyframe(obj + '.tx', q=True,
                                           timeChange=True), [1.0, 5.0, 10.0],
                             'key 時間要跟播放範圍迴圈一致')
        for frame in (1, 5, 10):
            cmds.currentTime(frame)
            self.assertAlmostEqual(cmds.getAttr(right + '.tx'),
                                   -cmds.getAttr(left + '.tx'), places=5,
                                   msg='第 %d 格的值應為鏡像' % frame)

    def test_apply_and_create_are_each_one_undo_step(self):
        left, right = pairF()
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            msd = systemF(left, right)
        cmds.setAttr(left + '.t', 7.0, 0.0, 0.0)
        with h.undoChunkF():
            msd.mirrorF(False)
        h.assertAttrsF([right], ['tx'], [-7.0], message='套用後 ')
        cmds.undo()
        h.assertAttrsF([right], ['tx'], [0.0], message='套用一步 undo 後 ')
        cmds.undo()                       # 還原 setAttr
        self.assertTrue(cmds.objExists('ThMirrorData__data'))
        cmds.undo()                       # 還原建立 locator 系統
        self.assertFalse(cmds.objExists('ThMirrorData__data'),
                         '建立 locator 也要一步 undo')
        self.assertEqual(h.sceneSnapshotF(), before, 'undo 後場景要回到執行前')


class TestErrorPaths(_SceneTestCase):
    def test_missing_or_empty_data_is_noop(self):
        self.assertFalse(cmds.objExists('ThMirrorData__data'))
        before = h.sceneSnapshotF()
        msd = M()
        self.assertEqual(msd.data, {})
        self.assertIsNone(msd.mirrorF(False))
        self.assertEqual(h.sceneSnapshotF(), before, '沒有資料節點時不可動場景')
        for value in ('""', ''):
            with self.subTest(notes=value):
                h.newSceneF()
                cmds.group(em=True, n='ThMirrorData__data')
                cmds.addAttr('ThMirrorData__data', sn='nts', ln='notes',
                             dt='string')
                cmds.setAttr('ThMirrorData__data.notes', value, type='string')
                self.assertEqual(M().data, {}, '空 notes 不可拋錯')
                self.assertIsNone(M().mirrorF(False))

    def test_single_sided_or_missing_object_raises(self):
        left, right = pairF()
        for list1, list2 in (([left, left], [right]), ([left], []),
                             (['no_such_ctrl'], [right])):
            with self.assertRaises(ValueError):
                M(list1=list1, list2=list2, axial='x')
            self.assertFalse(cmds.objExists('ThMirrorData__data'),
                             '驗證失敗時不可建立資料節點')

    def test_missing_locator_falls_back_to_formula(self):
        left, right = pairF()
        msd = systemF(left, right, attrList=('tx', 'ty', 'tz'))
        cmds.delete(msd.setLocList[False][0])
        cmds.setAttr(left + '.t', 5.0, 1.0, 2.0)
        msd.mirrorF(False)
        h.assertAttrsF([right], ['tx', 'ty', 'tz'], [-5.0, 1.0, 2.0],
                       message='locator 被刪時改用公式 ')


class TestCtrlMirrorData(_SceneTestCase):
    def test_notes_format_old_fixture_and_clear(self):
        ctrl = CTRL('object_01')
        ctrl.addListF(['ctrl_L'], 'L')
        ctrl.addListF(['ctrl_R'], 'R')
        self.assertEqual(cmds.getAttr('customCtrlMirror_data.notes'), CTRL_NOTES)
        ctrl.addListF(['ctrl_L'], 'L')
        self.assertEqual(cmds.getAttr('customCtrlMirror_data.notes'), CTRL_NOTES,
                         '重複加入不可產生重複字串')
        CTRL('object_02').addListF(['ctrl_L'], 'L')
        self.assertEqual(cmds.getAttr('customCtrlMirror_data.notes'),
                         CTRL_NOTES_TWO)
        self.assertEqual(CTRL.loadDataF(),
                         {'object_01': {'L': ['ctrl_L'], 'R': ['ctrl_R']},
                          'object_02': {'L': ['ctrl_L'], 'R': []}})
        # 舊字串要讀得回來
        cmds.setAttr('customCtrlMirror_data.notes', CTRL_NOTES, type='string')
        CTRL('object_01').addListF(['extra_L'], 'L')
        self.assertEqual(CTRL.loadDataF()['object_01'],
                         {'L': ['ctrl_L', 'extra_L'], 'R': ['ctrl_R']})
        ctrl = CTRL('object_01')
        ctrl.clearListF()
        self.assertEqual(CTRL.loadDataF()['object_01'], {'L': [], 'R': []})
        ctrl.clearLabelF()
        ctrl.clearLabelF()  # 不存在的 label 不可拋錯
        self.assertFalse(cmds.objExists('customCtrlMirror_data'),
                         '最後一個 label 清掉後資料節點要刪除')


if __name__ == '__main__':
    unittest.main(verbosity=2)
