# -*- coding:utf-8 -*-
"""蒙皮權重匯出／匯入整合測試（mayapy + Maya standalone）。

純資料格式測試在 test_rig_weight_file_codec.py（不需要 Maya）。
本檔驗證 Maya 端：略過無 skin mesh、重用既有 skinCluster、joint 名稱映射、
驗證失敗不刪原 skinCluster、舊格式相容、metadata、條件正規化與 undo 裝飾器。
"""
import json
import os
import sys
import tempfile
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig
import thRigToolsFiles.rig.core_naming as namingMod
import thRigToolsFiles.thSkinWeightFile as swf

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402


class _SceneCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)

    def pathF(self, name='weights.json'):
        return os.path.join(self._tmp.name, name)

    def spyF(self, name):
        calls = []
        original = getattr(cmds, name)

        def spy(*args, **kwargs):
            calls.append((args, dict(kwargs)))
            return original(*args, **kwargs)

        setattr(cmds, name, spy)
        self.addCleanup(setattr, cmds, name, original)
        return calls

    def makeSkinnedF(self, name, joints, weights=None):
        mesh = h.polyCubeF(name)
        h.skinClusterF(mesh, joints)
        if weights is None:
            if len(joints) >= 3:
                h.gradientSkinF(mesh, joints)
            else:
                weights = {joints[0]: 0.6, joints[1]: 0.4}
        if weights is not None:
            h.setAllSkinWeightsF(mesh, weights)
        return mesh


class TestExportBehaviour(_SceneCase):
    def test_export_skips_unskinned_mesh_and_clears_stale_data(self):
        joints = h.jointChainF(3)
        src = self.makeSkinnedF('src', joints)
        bare = h.polyCubeF('bare')
        api = rig.ThCopyWeightApi()
        # 先讀一顆有 skin 的，讓 api.data 有值，再讀無 skin 的必須清空
        self.assertIsNotNone(api.getWeightDataF(src, False))
        self.assertIsNone(api.getWeightDataF(bare, False))
        self.assertIsNone(api.data)
        self.assertIsNone(api.dataDict)

        path = self.pathF()
        result = api.exportWeightFileF([src, bare], path=path)
        self.assertEqual(result['exported'], [src])
        self.assertIn(bare, result['skipped'])
        self.assertIn('no skinCluster', result['skipped'][bare])
        loaded = swf.loadWeightFileF(path)
        self.assertEqual(list(loaded), [src])
        self.assertNotIn(bare, loaded)
        expected = h.skinWeightsF(src)
        record = loaded[src]
        for vtxIndex, expectedRow in enumerate(expected):
            for jointIndex, joint in enumerate(record.joints):
                self.assertAlmostEqual(
                    record.weights[vtxIndex * len(record.joints) + jointIndex],
                    expectedRow[joint], places=4)

    def test_export_only_unskinned_does_not_write_file(self):
        h.jointChainF(2)
        bare = h.polyCubeF('bare')
        api = rig.ThCopyWeightApi()
        path = self.pathF('none.json')
        result = api.exportWeightFileF([bare], path=path)
        self.assertEqual(result['exported'], [])
        self.assertIn(bare, result['skipped'])
        self.assertFalse(os.path.exists(path))

    def test_export_does_not_call_clear_ch_shape(self):
        joints = h.jointChainF(2)
        src = self.makeSkinnedF('src', joints)
        original = getattr(namingMod, 'ThClearChShapeNode', None)

        def failIfCalled(*args, **kwargs):
            raise AssertionError('export must not call ThClearChShapeNode')

        namingMod.ThClearChShapeNode = failIfCalled
        if original is not None:
            self.addCleanup(setattr, namingMod, 'ThClearChShapeNode', original)
        else:
            self.addCleanup(delattr, namingMod, 'ThClearChShapeNode')
        result = rig.ThCopyWeightApi().exportWeightFileF(
            [src], path=self.pathF())
        self.assertEqual(result['exported'], [src])

    def test_export_writes_new_format_with_metadata(self):
        joints = h.jointChainF(3)
        src = self.makeSkinnedF('src', joints)
        skinNode = h.skinNodeF(src)
        cmds.setAttr(skinNode + '.dropoffRate', 2.5)
        path = self.pathF()
        rig.ThCopyWeightApi().exportWeightFileF([src], path=path)
        with open(path, 'r', encoding='utf-8') as handle:
            raw = json.load(handle)
        self.assertEqual(raw['format'], swf.FORMAT_NAME)
        self.assertEqual(raw['version'], swf.FORMAT_VERSION)
        recordRaw = raw['meshes'][src]
        self.assertEqual(recordRaw['vertexCount'], 8)
        self.assertEqual(recordRaw['influenceCount'], 3)
        self.assertEqual(recordRaw['skinSettings']['maxInfluences'], 5)
        self.assertAlmostEqual(recordRaw['skinSettings']['dropoffRate'], 2.5)

    def test_export_dialog_uses_valid_flags(self):
        joints = h.jointChainF(2)
        src = self.makeSkinnedF('src', joints)
        path = self.pathF('dialog.json')
        calls = []
        original = cmds.fileDialog2

        def fakeDialog(**kwargs):
            calls.append(dict(kwargs))
            return [path]

        cmds.fileDialog2 = fakeDialog
        self.addCleanup(setattr, cmds, 'fileDialog2', original)
        result = rig.ThCopyWeightApi().exportWeightFileF([src])
        self.assertEqual(result['exported'], [src])
        self.assertEqual(len(calls), 1)
        self.assertFalse(calls[0]['startingDirectory'].endswith('.json'))
        # fileDialog2 實際支援的 flag（Maya 2027 help 實查），避免傳入不存在的參數
        self.assertLessEqual(
            set(calls[0]),
            {'startingDirectory', 'fileFilter', 'dialogStyle'})
        self.assertNotIn('fileName', calls[0])


class TestImportBehaviour(_SceneCase):
    def test_import_reuses_skincluster_and_maps_influence_order(self):
        joints = h.jointChainF(4)
        srcJoints = joints[:3]
        src = self.makeSkinnedF('src', srcJoints)
        exportPath = self.pathF('src.json')
        rig.ThCopyWeightApi().exportWeightFileF([src], path=exportPath)
        expected = h.skinWeightsF(src)

        # 目標 influence 順序不同，且多一顆 j4
        dst = h.polyCubeF('dst')
        dstSkin = h.skinClusterF(dst, [joints[3], joints[2], joints[0], joints[1]])
        cmds.setAttr(dstSkin + '.maxInfluences', 7)
        cmds.setAttr(dstSkin + '.dropoffRate', 2.5)
        targetInfluences = cmds.skinCluster(dstSkin, q=True, inf=True)
        self.assertEqual(targetInfluences, [joints[3], joints[2], joints[0], joints[1]])

        deleteCalls = self.spyF('delete')
        skinCalls = self.spyF('skinCluster')
        result = rig.ThCopyWeightApi().importWeightFileF(
            isModifyImportData=True,
            mdlInpReplace='src', mdlOutReplace='dst',
            path=exportPath)
        self.assertEqual(result['imported'], [dst])
        self.assertEqual(result['failed'], {})
        self.assertEqual(deleteCalls, [])
        self.assertEqual(skinCalls, [],
                         '重用既有 skinCluster 且資料已正規化時不應再呼叫 skinCluster')
        self.assertEqual(h.skinNodeF(dst), dstSkin)
        self.assertEqual(cmds.getAttr(dstSkin + '.maxInfluences'), 7)
        self.assertAlmostEqual(cmds.getAttr(dstSkin + '.dropoffRate'), 2.5)
        got = h.skinWeightsF(dst)
        self.assertEqual(len(got), len(expected))
        for gotRow, expRow in zip(got, expected):
            for joint in srcJoints:
                self.assertAlmostEqual(gotRow[joint], expRow[joint], places=4)
            self.assertAlmostEqual(gotRow[joints[3]], 0.0, places=6)

    def test_import_missing_mesh_and_missing_joint_leave_existing_skin(self):
        joints = h.jointChainF(4)
        dst = self.makeSkinnedF('dst', joints[:2])
        h.setAllSkinWeightsF(dst, {joints[0]: 0.25, joints[1]: 0.75})
        beforeSkin = h.skinNodeF(dst)
        beforeWeights = h.skinWeightsF(dst)
        path = self.pathF()
        records = {
            'ghostMesh': swf.validateSkinWeightDataF(
                'ghostMesh', [joints[0], joints[1]], [0.5, 0.5] * 8),
            # joints[2] 存在於場景但不在目標 skinCluster 的 influence 中
            'dst': swf.validateSkinWeightDataF(
                'dst', [joints[0], joints[1], joints[2]],
                [0.5, 0.25, 0.25] * 8),
        }
        swf.saveWeightFileF(path, records)
        deleteCalls = self.spyF('delete')
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertEqual(result['imported'], [])
        self.assertIn('ghostMesh', result['failed'])
        self.assertIn('does not exist', result['failed']['ghostMesh'])
        self.assertIn('dst', result['failed'])
        self.assertIn('missing joints', result['failed']['dst'])
        self.assertEqual(deleteCalls, [])
        self.assertEqual(h.skinNodeF(dst), beforeSkin)
        h.assertSkinWeightsCloseF(dst, beforeWeights)

    def test_import_vertex_count_mismatch_keeps_skin(self):
        joints = h.jointChainF(2)
        dst = self.makeSkinnedF('dst', joints, {joints[0]: 0.25, joints[1]: 0.75})
        beforeSkin = h.skinNodeF(dst)
        beforeWeights = h.skinWeightsF(dst)
        path = self.pathF()
        # 檔案只有 2 個頂點，目標 polyCube 有 8 個
        records = {'dst': swf.validateSkinWeightDataF(
            'dst', joints, [0.5, 0.5, 0.25, 0.75])}
        swf.saveWeightFileF(path, records)
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertEqual(result['imported'], [])
        self.assertIn('vertex count mismatch', result['failed']['dst'])
        self.assertEqual(h.skinNodeF(dst), beforeSkin)
        h.assertSkinWeightsCloseF(dst, beforeWeights)

    def test_import_missing_joint_object_fails_cleanly(self):
        joints = h.jointChainF(2)
        dst = self.makeSkinnedF('dst', joints)
        beforeSkin = h.skinNodeF(dst)
        path = self.pathF()
        records = {'dst': swf.validateSkinWeightDataF(
            'dst', [joints[0], 'no_such_joint'], [0.5, 0.5] * 8)}
        swf.saveWeightFileF(path, records)
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertIn('missing joints', result['failed']['dst'])
        self.assertEqual(h.skinNodeF(dst), beforeSkin)

    def test_import_bad_file_reports_reason_without_touching_scene(self):
        joints = h.jointChainF(2)
        dst = self.makeSkinnedF('dst', joints, {joints[0]: 1.0, joints[1]: 0.0})
        beforeSkin = h.skinNodeF(dst)
        beforeWeights = h.skinWeightsF(dst)
        path = self.pathF('bad.json')
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write('{not json')
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertEqual(result['imported'], [])
        self.assertIn('<file>', result['failed'])
        self.assertIn('invalid JSON', result['failed']['<file>'])
        self.assertEqual(h.skinNodeF(dst), beforeSkin)
        h.assertSkinWeightsCloseF(dst, beforeWeights)

    def test_import_legacy_format_maps_to_existing_influence_order(self):
        joints = h.jointChainF(2)
        dst = h.polyCubeF('dst')
        dstSkin = h.skinClusterF(dst, [joints[1], joints[0]])
        weights = [0.25, 0.75] * 8
        path = self.pathF('legacy.json')
        with open(path, 'w', encoding='utf-8') as handle:
            json.dump({dst: [joints, weights]}, handle)
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertEqual(result['imported'], [dst])
        self.assertEqual(h.skinNodeF(dst), dstSkin)
        got = h.skinWeightsF(dst)
        for row in got:
            self.assertAlmostEqual(row[joints[0]], 0.25, places=4)
            self.assertAlmostEqual(row[joints[1]], 0.75, places=4)

    def test_import_creates_skincluster_with_metadata_and_renames(self):
        joints = h.jointChainF(3)
        src = self.makeSkinnedF('src', joints)
        srcSkin = h.skinNodeF(src)
        cmds.setAttr(srcSkin + '.maxInfluences', 3)
        cmds.setAttr(srcSkin + '.dropoffRate', 2.5)
        cmds.setAttr(srcSkin + '.maintainMaxInfluences', 0)
        exportPath = self.pathF('src.json')
        rig.ThCopyWeightApi().exportWeightFileF([src], path=exportPath)
        expected = h.skinWeightsF(src)

        dst = h.polyCubeF('dst')
        skinCalls = self.spyF('skinCluster')
        result = rig.ThCopyWeightApi().importWeightFileF(
            isModifyImportData=True,
            mdlInpReplace='src', mdlOutReplace='dst',
            path=exportPath)
        self.assertEqual(result['imported'], ['dst'])
        self.assertEqual(result['failed'], {})
        newSkin = h.skinNodeF(dst)
        self.assertIsNotNone(newSkin)
        self.assertEqual(cmds.getAttr(newSkin + '.maxInfluences'), 3)
        self.assertAlmostEqual(cmds.getAttr(newSkin + '.dropoffRate'), 2.5)
        self.assertEqual(cmds.getAttr(newSkin + '.maintainMaxInfluences'), 0)
        creates = [kw for _, kw in skinCalls if 'mi' in kw]
        self.assertEqual(len(creates), 1)
        self.assertEqual(creates[0]['mi'], 3)
        self.assertAlmostEqual(creates[0]['dr'], 2.5)
        self.assertFalse(any(kw.get('fnw') for _, kw in skinCalls))
        got = h.skinWeightsF(dst)
        for gotRow, expRow in zip(got, expected):
            for joint in joints:
                self.assertAlmostEqual(gotRow[joint], expRow[joint], places=4)

    def test_import_unnormalized_weights_triggers_normalize_once(self):
        joints = h.jointChainF(2)
        dst = h.polyCubeF('dst')
        h.skinClusterF(dst, joints)
        path = self.pathF('unnormalized.json')
        records = {'dst': swf.validateSkinWeightDataF(
            'dst', joints, [0.2, 0.2] * 8)}
        swf.saveWeightFileF(path, records)
        skinCalls = self.spyF('skinCluster')
        result = rig.ThCopyWeightApi().importWeightFileF(path=path)
        self.assertEqual(result['imported'], [dst])
        fnwCalls = [kw for _, kw in skinCalls if kw.get('fnw')]
        self.assertEqual(len(fnwCalls), 1)
        for row in h.skinWeightsF(dst):
            self.assertAlmostEqual(sum(row.values()), 1.0, places=4)

    def test_import_does_not_swallow_keyboard_interrupt(self):
        joints = h.jointChainF(2)
        dst = h.polyCubeF('dst')
        path = self.pathF()
        swf.saveWeightFileF(path, {'dst': swf.validateSkinWeightDataF(
            'dst', joints, [0.5, 0.5] * 8)})
        api = rig.ThCopyWeightApi()

        def raiseInterrupt(*args, **kwargs):
            raise KeyboardInterrupt()

        api._applyImportRecordF = raiseInterrupt
        with self.assertRaises(KeyboardInterrupt):
            api.importWeightFileF(path=path)
        self.assertIsNone(h.skinNodeF(dst))

    def test_import_dialog_gets_directory(self):
        joints = h.jointChainF(2)
        dst = h.polyCubeF('dst')
        path = self.pathF('dialog_import.json')
        swf.saveWeightFileF(path, {'dst': swf.validateSkinWeightDataF(
            'dst', joints, [0.5, 0.5] * 8)})
        scenePath = self.pathF('scene.ma')
        cmds.file(rename=scenePath)
        calls = []

        def fakeDialog(**kwargs):
            calls.append(dict(kwargs))
            return [path]

        original = cmds.fileDialog2
        cmds.fileDialog2 = fakeDialog
        self.addCleanup(setattr, cmds, 'fileDialog2', original)
        result = rig.ThCopyWeightApi().importWeightFileF()
        self.assertEqual(result['imported'], [dst])
        self.assertEqual(len(calls), 1)
        self.assertEqual(
            calls[0]['startingDirectory'],
            os.path.dirname(scenePath).replace('\\', '/'))


class TestSharedMethods(_SceneCase):
    def test_copy_weight_maps_by_joint_name_and_reuses_skin(self):
        joints = h.jointChainF(3)
        src = self.makeSkinnedF('src', joints)
        expected = h.skinWeightsF(src)
        dst = h.polyCubeF('dst')
        dstSkin = h.skinClusterF(dst, [joints[2], joints[0], joints[1]])
        deleteCalls = self.spyF('delete')
        rig.ThCopyWeightApi().copyWeightF(src, dst)
        self.assertEqual(deleteCalls, [])
        self.assertEqual(h.skinNodeF(dst), dstSkin)
        got = h.skinWeightsF(dst)
        for gotRow, expRow in zip(got, expected):
            for joint in joints:
                self.assertAlmostEqual(gotRow[joint], expRow[joint], places=4)

    def test_th_do_undo_closes_chunk_on_exception(self):
        calls = []
        original = cmds.undoInfo

        def spy(*args, **kwargs):
            calls.append((args, dict(kwargs)))
            return original(*args, **kwargs)

        cmds.undoInfo = spy
        self.addCleanup(setattr, cmds, 'undoInfo', original)

        @rig.thDoUndoF
        def brokenF():
            raise RuntimeError('boom')

        with self.assertRaises(RuntimeError):
            brokenF()
        opened = [kw for _, kw in calls if kw.get('openChunk')]
        closed = [kw for _, kw in calls if kw.get('closeChunk')]
        self.assertEqual(len(opened), 1)
        self.assertEqual(len(closed), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
