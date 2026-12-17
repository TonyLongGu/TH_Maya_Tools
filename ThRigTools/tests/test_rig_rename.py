# -*- coding:utf-8 -*-
"""rig 重命名行為回歸（Slice 0）＋ harness 自我檢查。

鎖住兩件目前的使用者行為：
1. ThRemoveDuplicateNames 會把同名物件改成唯一短名，`#` 由 Maya 展開成數字。
2. thBatchRenameF 會把選取物件改成 `name` 開頭的唯一短名，並回傳新名。

名稱斷言只驗「前置字串＋唯一性＋# 已被消耗」，不寫死 `a1`／`bar1`；
Maya 版本不同時編號可能變，但唯一性與規則不該變。
"""
import os
import re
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


def _dupPairF(name='dup'):
    """兩個不同 group 底下的同名 transform（含 shape），回傳 long name。"""
    grpA = cmds.group(empty=True, name='dupGrpA')
    grpB = cmds.group(empty=True, name='dupGrpB')
    a = h.polyCubeF(name)
    cmds.parent(a, grpA)
    b = h.polyCubeF(name + 'Tmp')
    cmds.parent(b, grpB)
    cmds.rename(b, name)
    return (cmds.listRelatives(grpA, children=True, fullPath=True)[0],
            cmds.listRelatives(grpB, children=True, fullPath=True)[0])


def _pairInGroupsF(aName, bName):
    """不同 group 的兩個唯一名稱物件，回傳 long name。"""
    grpA = cmds.group(empty=True, name='pairGrpA')
    grpB = cmds.group(empty=True, name='pairGrpB')
    a = h.polyCubeF(aName)
    cmds.parent(a, grpA)
    b = h.polyCubeF(bName)
    cmds.parent(b, grpB)
    return (cmds.listRelatives(grpA, children=True, fullPath=True)[0],
            cmds.listRelatives(grpB, children=True, fullPath=True)[0])


def _dupPairChildNamesF():
    names = []
    for grp in ('dupGrpA', 'dupGrpB'):
        child = cmds.listRelatives(grp, children=True)[0]
        names.append(child.rsplit('|', 1)[-1])
    return names


def _renamePanelSourceF(methodName=None):
    """回傳重命名面板原始碼；給 methodName 時一併回傳該 handler 片段。"""
    import ast
    path = os.path.join(TESTS_DIR, '..', 'thRigToolsFiles',
                        'rig', 'ui', 'toolboxes_2.py')
    src = ''
    with open(os.path.abspath(path), 'rb') as handle:
        src = handle.read().decode('utf-8')
    for node in ast.parse(src).body:
        if isinstance(node, ast.ClassDef) and node.name == 'ThUiToolBoxRename':
            for child in node.body:
                if (methodName and isinstance(child, ast.FunctionDef)
                        and child.name == methodName):
                    return src, ast.get_source_segment(src, child)
    return src, ''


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


class TestRenameExchange(_RigSceneTestCase):
    def test_exchange_long_paths_swaps_names_and_undo(self):
        la, lb = _pairInGroupsF('AAA', 'BBB')
        cmds.setAttr(la + '.translateX', 1)
        cmds.setAttr(lb + '.translateX', 2)
        before = h.snapshotNamesF([la, lb])
        with h.undoChunkF():
            rig.ThRenameExchange([la], [lb])

        self.assertEqual(cmds.getAttr('AAA.translateX'), 2.0)
        self.assertEqual(cmds.getAttr('BBB.translateX'), 1.0)
        self.assertTrue(cmds.listRelatives('AAA', s=True)[0].startswith('AAA'))

        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)
        self.assertEqual(cmds.getAttr(la + '.translateX'), 1.0)
        self.assertEqual(cmds.getAttr(lb + '.translateX'), 2.0)

    def test_exchange_skips_none_entries_and_undo(self):
        a = cmds.group(empty=True, name='AAA')
        b = cmds.group(empty=True, name='BBB')
        cmds.setAttr(a + '.translateX', 1)
        cmds.setAttr(b + '.translateX', 2)
        before = h.snapshotNamesF([a, b])

        with h.undoChunkF():
            rig.ThRenameExchange([a, b], [None, a])

        self.assertEqual(cmds.getAttr('AAA.translateX'), 2.0)
        self.assertEqual(cmds.getAttr('BBB.translateX'), 1.0)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([a, b]), before)
        self.assertEqual((cmds.getAttr(a + '.translateX'),
                          cmds.getAttr(b + '.translateX')), (1.0, 2.0))


class TestRenameClearLen(_RigSceneTestCase):
    def test_clear_len_head_tail_and_undo(self):
        a = cmds.group(empty=True, name='abcdef')
        b = cmds.group(empty=True, name='ghijkl')
        before = h.snapshotNamesF([a, b])

        with h.undoChunkF():
            rig.ThRenameClearLen([a], 2)
            rig.ThRenameClearLen([b], -2)

        self.assertEqual(h.namesF(['cdef', 'ghij']), ['cdef', 'ghij'])
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([a, b]), before)

    def test_clear_len_keeps_namespace_and_undo(self):
        cmds.namespace(add='ns')
        a = cmds.group(empty=True, name='ns:abcd')
        before = h.snapshotNamesF([a])
        with h.undoChunkF():
            rig.ThRenameClearLen([a], -2)
        self.assertEqual(h.namesF(['ns:ab']), ['ns:ab'])
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([a]), before)

    def test_clear_len_relative_path_uses_leaf_and_undo(self):
        la, lb = _dupPairF()
        cmds.select(la, lb)
        sel = cmds.ls(sl=True)
        self.assertTrue(all('|' in name for name in sel))
        before = h.snapshotNamesF([la, lb])

        with h.undoChunkF():
            rig.ThRenameClearLen(sel, -1)

        names = _dupPairChildNamesF()
        self.assertEqual(sorted(names), ['du', 'du'])
        self.assertTrue(all('|' not in name and 'Grp' not in name for name in names))
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)


class TestNamespaceAndMixedSelection(_RigSceneTestCase):
    def test_dedupe_namespace_keeps_namespace_and_undo(self):
        cmds.namespace(add='ns')
        la, lb = _dupPairF('ns:dup')
        before = h.snapshotNamesF([la, lb])

        renamer = rig.ThRemoveDuplicateNames([la, lb])
        with h.undoChunkF():
            renamer.doRenameF()

        names = h.assertUniqueNamesF(renamer.newObjs, 'namespace ')
        self.assertTrue(all(name.startswith('ns:') for name in names), names)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)

    def test_dedupe_mixed_transform_and_shape_undo(self):
        la, lb = _dupPairF()
        sa = cmds.listRelatives(la, s=True, f=True)[0]
        sb = cmds.listRelatives(lb, s=True, f=True)[0]
        before = h.snapshotNamesF([la, lb, sa, sb])

        renamer = rig.ThRemoveDuplicateNames([la, lb, sa, sb])
        with h.undoChunkF():
            renamer.doRenameF()

        transforms = [cmds.listRelatives(grp, children=True, fullPath=True)[0]
                      for grp in ('dupGrpA', 'dupGrpB')]
        self.assertEqual(len(set(h.namesF(transforms))), 2)
        for transform in transforms:
            shapes = cmds.listRelatives(transform, s=True) or []
            self.assertTrue(shapes, 'transform 應保留 shape：%s' % transform)
            for shape in shapes:
                self.assertTrue(shape.startswith(h.namesF([transform])[0]),
                                'shape 應跟著 transform 改名：%s / %s'
                                % (shape, transform))
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb, sa, sb]), before)


class TestNameEdgeCases(_RigSceneTestCase):
    def test_dedupe_numeric_tail_and_undo(self):
        la, lb = _dupPairF('arm1')
        before = h.snapshotNamesF([la, lb])
        renamer = rig.ThRemoveDuplicateNames([la, lb])
        with h.undoChunkF():
            renamer.doRenameF()
        names = h.assertUniqueNamesF(renamer.newObjs, 'numeric ')
        self.assertTrue(all(re.match(r'^arm\d+$', name) for name in names), names)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)

    def test_dot_is_sanitized_and_dedupe_stable(self):
        la, lb = _dupPairF('a.b')
        before = h.snapshotNamesF([la, lb])
        with h.undoChunkF():
            renamer = rig.ThRemoveDuplicateNames([la, lb])
            renamer.doRenameF()
        names = h.assertUniqueNamesF(renamer.newObjs, 'dot ')
        self.assertFalse(any('.' in name for name in names), names)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)

    def test_long_name_dedupe_keeps_full_base_and_undo(self):
        base = 'a' * 60
        la, lb = _dupPairF(base)
        before = h.snapshotNamesF([la, lb])
        renamer = rig.ThRemoveDuplicateNames([la, lb])
        with h.undoChunkF():
            renamer.doRenameF()
        names = h.assertUniqueNamesF(renamer.newObjs, 'long ')
        self.assertTrue(all(name.startswith(base) and len(name) >= 60
                            for name in names), names)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)


class TestBatchRenameChildren(_RigSceneTestCase):
    def test_batch_rename_children_with_mesh_shape_and_undo(self):
        mesh = h.polyCubeF('meshA')
        shape = cmds.listRelatives(mesh, s=True)[0]
        before = h.snapshotNamesF([mesh, shape])
        with h.undoChunkF():
            result = rig.thBatchRenameF([mesh], 'renamed', True)
        self.assertEqual(len(result), 2)
        newMesh = [name for name in result
                   if cmds.objectType(name) == 'transform'][0]
        newShape = [name for name in result
                    if cmds.objectType(name) != 'transform'][0]
        self.assertTrue(newMesh.startswith('renamed'), newMesh)
        self.assertTrue(newShape.startswith('renamed'), newShape)
        self.assertEqual(cmds.listRelatives(newMesh, s=True), [newShape])
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([mesh, shape]), before)

        joints = h.jointChainF(count=3, prefix='boneSrc')
        beforeJoints = h.snapshotNamesF(joints)
        with h.undoChunkF():
            jointNames = rig.thBatchRenameF([joints[0]], 'bone', True)
        self.assertEqual(len(jointNames), 3)
        self.assertEqual(len(set(jointNames)), 3)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF(joints), beforeJoints)


class TestAffixAndReplace(_RigSceneTestCase):
    def test_apply_affix_relative_path_and_undo(self):
        la, lb = _dupPairF()
        cmds.select(la, lb)
        sel = cmds.ls(sl=True)
        before = h.snapshotNamesF([la, lb])
        with h.undoChunkF():
            result = rig.ThRemoveDuplicateNames.applyAffixF(sel, 'pre_', 'front')
        self.assertEqual(len(set(result)), 2, result)
        self.assertTrue(all(name.startswith('pre_') for name in result), result)
        self.assertFalse(any('dupGrp' in name for name in result), result)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)

    def test_replace_relative_path_uses_leaf_and_undo(self):
        la, lb = _dupPairF()
        cmds.select(la, lb)
        sel = cmds.ls(sl=True)
        before = h.snapshotNamesF([la, lb])
        with h.undoChunkF():
            rig.thClearStrF(sel, 'u')
        names = _dupPairChildNamesF()
        self.assertEqual(len(set(names)), 2, names)
        self.assertTrue(all(name.startswith('dp') for name in names), names)
        cmds.undo()
        self.assertEqual(h.snapshotNamesF([la, lb]), before)


class TestRenamePanelSource(unittest.TestCase):
    def test_ui_text_and_handlers_stay_in_core_layer(self):
        src, renameSrc = _renamePanelSourceF('renameF')
        prefixSrc = _renamePanelSourceF('addPrefixF')[1]
        self.assertIn('rdn.newObjs', renameSrc)
        self.assertIn('thBatchRenameF', renameSrc)
        self.assertIn('applyAffixF', prefixSrc)
        self.assertNotIn('cmds.rename', prefixSrc)
        for key in ('ui.toolboxes_2.rename.remove_duplicate_names',
                    'ui.toolboxes_2.rename.batch_rename',
                    'ui.toolboxes_2.rename.add_pre_post_suffix',
                    'ui.toolboxes_2.rename.remove_specified_characters',
                    'ui.toolboxes_2.rename.clear_the_specified_length',
                    'ui.toolboxes_2.rename.exchange_name'):
            self.assertIn("'%s'" % key, src)
        for handler in ('findRepeatRenameF', 'clearRepeatRenameF', 'renameF',
                        'addPrefixF', 'replaceNameF', 'relApplyF',
                        'exchangeApplyF'):
            self.assertIn('clicked.connect(self.%s)' % handler, src)


if __name__ == '__main__':
    unittest.main(verbosity=2)
