# -*- coding:utf-8 -*-
"""Slice 7：blendShape 建立與編輯（ThEditBlendShape，不含 Wrap）。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測：
節點名稱與掛點、target alias 順序、weight 預設值、add／difference／reset 對場景的影響、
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

THRIG_DIR = os.path.dirname(TESTS_DIR)


class _SceneCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

    def sceneF(self, names=('targetA', 'targetB')):
        return h.blendShapeSceneF(names)

    def createF(self, base, targets, **kwargs):
        """依工具慣例：target 在前、base 在最後。"""
        return rig.ThEditBlendShape.createBlendShapeF(
            objects=list(targets) + [base], **kwargs)

    def pristineF(self, base):
        """複製一份未受 deformer 影響的 base，當幾何期望值。"""
        return h.meshPointsF(
            cmds.duplicate(base, rr=True, rc=True, name='pristine')[0])

    def spySculptF(self):
        records = []
        orig = cmds.sculptTarget

        def spy(*args, **kwargs):
            records.append((args, dict(kwargs)))
            return orig(*args, **kwargs)

        cmds.sculptTarget = spy
        self.addCleanup(setattr, cmds, 'sculptTarget', orig)
        return records


class TestCreateBlendShape(_SceneCase):
    def test_node_structure_and_target_order(self):
        base, (t1, t2) = self.sceneF()
        node = self.createF(base, (t1, t2))
        self.assertEqual(node, 'blendShape1')
        self.assertEqual(cmds.nodeType(node), 'blendShape')
        self.assertEqual(
            cmds.listConnections(node + '.outputGeometry[0]', s=False, d=True), [base])
        self.assertIn(node, cmds.listHistory(base))
        self.assertTrue(cmds.objExists('baseShapeOrig'))
        self.assertEqual(h.blendShapeAliasF(node), [('targetA', 0), ('targetB', 1)])
        self.assertEqual(cmds.listAttr(node + '.w', m=True), ['targetA', 'targetB'])

    def test_weights_default_and_data_argument(self):
        for kwargs, expected in (({}, 1.0), ({'data': 0.25}, 0.25)):
            with self.subTest(kwargs=kwargs):
                h.newSceneF()
                base, (t1, t2) = self.sceneF()
                h.assertBlendShapeWeightsF(
                    self.createF(base, (t1, t2), **kwargs),
                    {'targetA': expected, 'targetB': expected})

    def test_target_geometry_untouched(self):
        base, (t1, t2) = self.sceneF()
        before = [h.meshPointsF(t1), h.meshPointsF(t2)]
        self.createF(base, (t1, t2))
        h.assertMeshPointsCloseF(t1, before[0])
        h.assertMeshPointsCloseF(t2, before[1])

    def test_empty_selection_and_non_mesh(self):
        self.assertIsNone(rig.ThEditBlendShape.createBlendShapeF())
        self.assertEqual(cmds.ls(type='blendShape'), [])
        base, (t1,) = self.sceneF(('targetA',))
        loc = cmds.spaceLocator(n='loc')[0]
        with self.assertRaises(RuntimeError):
            rig.ThEditBlendShape.createBlendShapeF(objects=[t1, loc])

    def test_undo_restores_scene(self):
        base, (t1, t2) = self.sceneF()
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            self.createF(base, (t1, t2), editShape=True)
        self.assertEqual(len(cmds.ls(type='blendShape')), 1)
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)

    def test_delhis_replaces_only_that_base_node(self):
        base, (t1,) = self.sceneF(('targetA',))
        other = h.polyCubeF('other')
        otherNode = self.createF(other, (h.duplicateTargetF(other, 'targetC'),))
        node = self.createF(base, (t1,), delHis=True)
        self.assertNotEqual(node, otherNode)
        self.assertEqual(h.blendShapeNodeF(other), otherNode)
        self.assertEqual(
            [n for n in cmds.listHistory(base) if cmds.nodeType(n) == 'blendShape'],
            [node])
        self.assertEqual(h.blendShapeAliasF(node), [('targetA', 0)])
        # 不帶 delHis 時疊第二個節點
        h.newSceneF()
        base, (t1, t2) = self.sceneF()
        n1, n2 = self.createF(base, (t1,)), self.createF(base, (t2,))
        self.assertEqual(
            [n for n in cmds.listHistory(base) if cmds.nodeType(n) == 'blendShape'],
            [n1, n2])

    def test_edit_shape_opens_first_target(self):
        base, (t1,) = self.sceneF(('targetA',))
        records = self.spySculptF()
        self.createF(base, (t1,), editShape=True)
        self.assertEqual(records[-1][1].get('target'), 0)
        self.assertTrue(records[-1][1].get('e'))


class TestTargetIds(_SceneCase):
    def test_find_id_and_delete(self):
        base, (t1, t2) = self.sceneF()
        node = self.createF(base, (t1, t2))
        self.assertEqual(rig.ThEditBlendShape.findIdF(node), 2)
        self.assertEqual(rig.ThEditBlendShape.findIdAttrF(node, 'targetB'), 'weight[1]')
        self.assertIsNone(rig.ThEditBlendShape.findIdAttrF(node, 'nope'))
        self.assertIsNone(rig.ThEditBlendShape.findIdAttrF(base, 'targetB'))
        rig.ThEditBlendShape.delAttrF(node, 'targetA')
        self.assertEqual(h.blendShapeAliasF(node), [('targetB', 1)])
        rig.ThEditBlendShape.delAttrF(node, 'missing')
        self.assertEqual(h.blendShapeAliasF(node), [('targetB', 1)])
        self.assertEqual(rig.ThEditBlendShape.findIdF(node), 0)


class TestAddTarget(_SceneCase):
    def test_add_default_and_existing_state(self):
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,))
        basePoints, targetPoints = h.meshPointsF(base), h.meshPointsF(t1)
        idx = rig.ThEditBlendShape.addF(
            node, base, [h.duplicateTargetF(base, 'targetC')])
        self.assertEqual(idx, [1])
        self.assertEqual(h.blendShapeAliasF(node), [('targetA', 0), ('targetC', 1)])
        h.assertBlendShapeWeightsF(node, {'targetA': 1.0, 'targetC': 0.0})
        self.assertEqual(h.blendShapeTargetF(node, 1), 'targetCShape.worldMesh')
        self.assertEqual(h.blendShapeTargetF(node, 0), 'targetAShape.worldMesh')
        h.assertMeshPointsCloseF(base, basePoints)
        h.assertMeshPointsCloseF(t1, targetPoints)
        after = [n for n in cmds.listHistory(base)
                 if cmds.nodeType(n) in ('skinCluster', 'blendShape')]
        self.assertEqual(after, [node])

    def test_add_options_and_undo(self):
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,))
        t3 = h.duplicateTargetF(base, 'targetC')
        records = self.spySculptF()
        with h.undoChunkF():
            self.assertEqual(
                rig.ThEditBlendShape.addF(node, base, [t3], data=0.25,
                                          nameList=['myName'], edit=True), [1])
            self.assertEqual(
                rig.ThEditBlendShape.addF(
                    node, base, [h.duplicateTargetF(base, 'targetD')],
                    nameList=['twoD']), [2])
        self.assertEqual(records[-1][1].get('target'), 1)
        h.assertBlendShapeWeightsF(
            node, {'targetA': 1.0, 'myName': 0.25, 'twoD': 0.0})
        cmds.undo()
        self.assertEqual(h.blendShapeAliasF(node), [('targetA', 0)])


class TestDifference(_SceneCase):
    def expectedF(self, base, start, end):
        """blendShape w=1(0)／w=-1(1) 的結果：base + (end - start)。"""
        return [tuple(b + (e - s) for b, e, s in zip(bp, ep, sp))
                for bp, ep, sp in zip(h.meshPointsF(base), h.meshPointsF(end),
                                      h.meshPointsF(start))]

    def test_difference_copy_and_undo(self):
        base, (start, end) = self.sceneF()
        expected, basePoints = self.expectedF(base, start, end), h.meshPointsF(base)
        with h.undoChunkF():
            new = rig.ThEditBlendShape.differenceF(base, start, end, ifCopy=True)
        self.assertNotEqual(new, base)
        h.assertMeshPointsCloseF(new, expected)
        h.assertMeshPointsCloseF(base, basePoints)
        self.assertEqual(cmds.ls(type='blendShape'), [])
        cmds.undo()
        self.assertFalse(cmds.objExists(new))

    def test_difference_without_copy(self):
        base, (start, end) = self.sceneF()
        expected = self.expectedF(base, start, end)
        self.assertEqual(
            rig.ThEditBlendShape.differenceF(base, start, end, ifCopy=False), base)
        h.assertMeshPointsCloseF(base, expected)
        self.assertEqual(cmds.ls(type='blendShape'), [])


class TestReset(_SceneCase):
    def test_reset_structure_weights_and_undo(self):
        base, (t1, t2) = self.sceneF()
        pristine = self.pristineF(base)
        node = self.createF(base, (t1, t2))
        cmds.setAttr(node + '.targetA', 0.5)
        self.assertNotEqual(h.meshPointsF(base), pristine)
        before = h.sceneSnapshotF()
        with h.undoChunkF():
            self.assertIsNone(rig.ThEditBlendShape.resetBlendShapeF(base))
        self.assertEqual(cmds.ls(type='blendShape'), [node])
        self.assertEqual(h.blendShapeAliasF(node), [('targetA', 0), ('targetB', 1)])
        h.assertBlendShapeWeightsF(node, {'targetA': 0.0, 'targetB': 0.0})
        h.assertMeshPointsCloseF(base, pristine)
        cmds.undo()
        self.assertEqual(h.sceneSnapshotF(), before)
        h.assertBlendShapeWeightsF(node, {'targetA': 0.5, 'targetB': 1.0})

    def test_reset_preserves_target_geometry(self):
        base, (t1, t2) = self.sceneF()
        expected = [h.meshPointsF(t1), h.meshPointsF(t2)]
        node = self.createF(base, (t1, t2))
        rig.ThEditBlendShape.resetBlendShapeF(base)
        for i, alias in enumerate(('targetA', 'targetB')):
            cmds.setAttr('{}.{}'.format(node, alias), 1)
            h.assertMeshPointsCloseF(base, expected[i])
            cmds.setAttr('{}.{}'.format(node, alias), 0)
        h.assertMeshPointsCloseF(base, self.pristineF(base))

    def test_reset_keeps_locked_and_connected_values(self):
        base, (t1, t2) = self.sceneF()
        node = self.createF(base, (t1, t2))
        cmds.setAttr(node + '.targetA', lock=True)
        loc = cmds.spaceLocator(n='drv')[0]
        cmds.addAttr(loc, ln='val', keyable=True)
        cmds.connectAttr(loc + '.val', node + '.targetB')
        cmds.setAttr(loc + '.val', 1)
        rig.ThEditBlendShape.resetBlendShapeF(base)
        self.assertTrue(cmds.getAttr(node + '.targetA', lock=True))
        self.assertEqual(cmds.getAttr(node + '.targetA'), 1.0)
        self.assertEqual(
            cmds.listConnections(node + '.targetB', s=True, d=False), ['drv'])
        self.assertEqual(cmds.getAttr(node + '.targetB'), 1.0)

    def test_reset_without_blendshape_and_new_obj(self):
        mesh = h.polyCubeF('plain')
        self.assertIsNone(rig.ThEditBlendShape.resetBlendShapeF(mesh))
        self.assertEqual(cmds.ls(type='blendShape'), [])
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,), data=0)
        other = h.polyCubeF('other')
        tmp = cmds.duplicate(base, rr=True, rc=True, name='tmpShape')[0]
        self.assertIsNone(rig.ThEditBlendShape.resetBlendShapeF(
            tmp, bsNode=node, deleteNode=False, newObj=other))
        new = h.blendShapeNodeF(other)
        self.assertNotEqual(new, node)
        self.assertEqual(h.blendShapeAliasF(new), [('targetA', 0)])
        self.assertEqual(h.blendShapeNodeF(base), node)
        self.assertEqual(h.blendShapeWeightsF(node), {'targetA': 0.0})


class TestGetSelectAttr(_SceneCase):
    def test_copies_each_attr_and_clears_weights(self):
        base, (t1, t2) = self.sceneF()
        node = self.createF(base, (t1, t2), data=0)
        cmds.setAttr(node + '.targetA', 0.4)
        self.assertIsNone(rig.ThEditBlendShape.getSelectAttrF(
            mesh=base, bsNode=node, attrs=['targetA', 'targetB']))
        self.assertEqual(cmds.ls(sl=True), ['targetA1', 'targetB1'])
        h.assertBlendShapeWeightsF(node, {'targetA': 0.0, 'targetB': 0.0})
        h.assertMeshPointsCloseF('targetA1', h.meshPointsF(t1))
        h.assertMeshPointsCloseF('targetB1', h.meshPointsF(t2))

    def test_selection_without_and_beyond_blendshape(self):
        base, (t1,) = self.sceneF(('targetA',))
        self.createF(base, (t1,), data=0)
        other = h.polyCubeF('other')
        cmds.select([other, base], r=True)
        self.assertIsNone(rig.ThEditBlendShape.getSelectAttrF(attrs=['targetA']))
        self.assertEqual(cmds.ls(sl=True), ['targetA1'])
        h.assertMeshPointsCloseF('targetA1', h.meshPointsF(t1))
        plain = h.polyCubeF('plain')
        cmds.select([plain, other], r=True)
        self.assertIsNone(rig.ThEditBlendShape.getSelectAttrF())


class TestReplaceAndErrors(_SceneCase):
    def test_replace_missing_attr_is_noop(self):
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,), data=0)
        before = h.blendShapeTargetF(node, 0)
        self.assertIsNone(rig.ThEditBlendShape.replaceF(base, node, t1, 'missing'))
        self.assertEqual(h.blendShapeTargetF(node, 0), before)

    def test_replace_already_connected_target(self):
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,), data=1)
        newTarget = h.duplicateTargetF(base, 'targetB')
        self.assertIsNone(
            rig.ThEditBlendShape.replaceF(base, node, newTarget, 'targetA'))
        self.assertEqual(h.blendShapeTargetF(node, 0), 'targetBShape.worldMesh')
        h.assertMeshPointsCloseF(base, h.meshPointsF(newTarget))

    def test_editor_selection_without_option_var(self):
        for value in (None, ''):
            with self.subTest(value=value):
                cmds.optionVar(rm='blendShapeEditorTreeViewSelection')
                if value is not None:
                    cmds.optionVar(sv=('blendShapeEditorTreeViewSelection', value))
                self.assertEqual(rig.ThEditBlendShape.findSelectListIdF(), [])
                self.assertIsNone(rig.ThEditBlendShape.findSelectListIdAttrOneF())

    def test_skin_joint_name_clash_leaves_nothing(self):
        base, (t1,) = self.sceneF(('targetA',))
        node = self.createF(base, (t1,), data=0)
        cmds.spaceLocator(n='SW_targetA')
        self.assertIsNone(rig.ThEditBlendShape.isSkinWeightCreateJointF(node, base))
        self.assertEqual(cmds.ls(type='joint') or [], [])
        self.assertIsNone(h.skinNodeF(base))


class TestBlendShapePanelSource(unittest.TestCase):
    def test_difference_panel_requires_three_objects(self):
        path = os.path.join(THRIG_DIR, 'thRigToolsFiles', 'rig', 'ui', 'toolboxes_5.py')
        with open(path, 'rb') as f:
            src = f.read().decode('utf-8')
        self.assertLess(src.index('if len(selectList) < 3:'),
                        src.index('selectList[0], selectList[1], selectList[2]'))

if __name__ == '__main__':
    unittest.main()
