# -*- coding:utf-8 -*-
"""rig 重命名行為回歸（Slice 0）＋ harness 自我檢查。

鎖住兩件目前的使用者行為：
1. ThRemoveDuplicateNames 會把同名物件改成唯一短名，`#` 由 Maya 展開成數字。
2. thBatchRenameF 會把選取物件改成 `name` 開頭的唯一短名，並回傳新名。

名稱斷言只驗「前置字串＋唯一性＋# 已被消耗」，不寫死 `a1`／`bar1`；
Maya 版本不同時編號可能變，但唯一性與規則不該變。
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


class _RigSceneTestCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)


class TestHarness(_RigSceneTestCase):
    def test_scene_fixture_and_undo_snapshot(self):
        joints = h.jointChainF(count=3, spacing=1.0, prefix='probeJ')
        self.assertEqual(h.namesF(joints), ['probeJ1', 'probeJ2', 'probeJ3'])
        self.assertEqual(cmds.playbackOptions(q=True, min=True), 1.0)
        self.assertEqual(cmds.playbackOptions(q=True, max=True), 40.0)

        cube = h.polyCubeF('probeCube')
        before = h.snapshotNamesF()
        with h.undoChunkF():
            cmds.rename(cube, 'probeCubeRenamed')
        self.assertIn('|probeCubeRenamed', h.snapshotNamesF())

        cmds.undo()
        self.assertEqual(h.snapshotNamesF(), before)


class TestRemoveDuplicateNames(_RigSceneTestCase):
    @staticmethod
    def _duplicatePairF():
        """兩個不同 group 底下各一個同名 transform（短名衝突）。"""
        grpA = cmds.group(empty=True, name='dupGrpA')
        grpB = cmds.group(empty=True, name='dupGrpB')
        a = h.polyCubeF('dup')
        cmds.parent(a, grpA)
        aLong = cmds.listRelatives(grpA, children=True, fullPath=True)[0]
        b = h.polyCubeF('dupTmp')
        b = cmds.rename(b, 'dup')
        cmds.parent(b, grpB)
        bLong = cmds.listRelatives(grpB, children=True, fullPath=True)[0]
        return [aLong, bLong]

    def test_rename_duplicates_makes_short_names_unique(self):
        objs = self._duplicatePairF()
        self.assertEqual(len(objs), 2)
        self.assertEqual(len(set(h.namesF(objs))), 1,
                         '前置條件：兩個 transform 應有相同短名')
        before = h.snapshotNamesF(objs)

        renamer = rig.ThRemoveDuplicateNames(objs)
        with h.undoChunkF():
            renamer.doRenameF()

        newNames = h.namesF(renamer.newObjs)
        self.assertEqual(len(newNames), 2, '應回傳兩個改名後的物件')
        self.assertEqual(len(set(newNames)), 2, '改名後短名必須唯一：%s' % newNames)
        self.assertTrue(all(name.startswith('dup') for name in newNames),
                        '改名後應保留原名稱字首：%s' % newNames)
        self.assertFalse(any('#' in name for name in newNames),
                         '`#` 應由 Maya 展開，不該留在名稱裡：%s' % newNames)

        shapeNames = h.assertUniqueNamesF(renamer.newObjsShape, 'shape ')
        self.assertTrue(all(name.startswith('dup') for name in shapeNames),
                        'shape 也應沿用物件名稱：%s' % shapeNames)

        cmds.undo()
        self.assertEqual(h.snapshotNamesF(objs), before, 'undo 後應回到原始名稱')


class TestBatchRename(_RigSceneTestCase):
    def test_batch_rename_unique_prefix_and_undo(self):
        objs = [h.polyCubeF('foo'), h.polyCubeF('foo')]
        before = h.snapshotNamesF(objs)
        self.assertEqual(h.namesF(objs), ['foo', 'foo1'])

        result = None
        with h.undoChunkF():
            result = rig.thBatchRenameF(objs, 'bar')

        self.assertEqual(len(result), 2)
        names = h.assertUniqueNamesF(result, 'batch ')
        self.assertEqual(sorted(names), sorted(result),
                         '回傳值應為改名後的短名')
        self.assertTrue(all(name.startswith('bar') for name in names),
                        '批量改名後應以 name 開頭：%s' % names)
        self.assertFalse(any('#' in name for name in names),
                         '`#` 應由 Maya 展開：%s' % names)

        cmds.undo()
        self.assertEqual(h.snapshotNamesF(objs), before, 'undo 後應回到原始名稱')
        self.assertEqual(h.namesF(objs), ['foo', 'foo1'])

    def test_batch_rename_assert_undo_helper(self):
        objs = [h.polyCubeF('helperA'), h.polyCubeF('helperB')]
        h.assertUndoRestoresF(lambda: rig.thBatchRenameF(objs, 'helperR'),
                              objs, 'thBatchRenameF ')

    def test_batch_rename_empty_list_returns_empty(self):
        self.assertEqual(rig.thBatchRenameF([], 'bar'), [])

    def test_batch_rename_missing_object_raises(self):
        with self.assertRaises(RuntimeError):
            rig.thBatchRenameF(['rigSlice00DoesNotExist'], 'bar')


if __name__ == '__main__':
    unittest.main(verbosity=2)
