# -*- coding:utf-8 -*-
"""蒙皮權重檔純資料層測試（不需要 Maya／Qt，可用一般 Python 直接跑）。

執行：
    python ThRigTools/tests/test_rig_weight_file_codec.py
"""
import json
import os
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import thRigToolsFiles.thSkinWeightFile as swf  # noqa: E402


class TestPureModuleIsolation(unittest.TestCase):
    def test_module_does_not_import_maya(self):
        import ast
        import inspect
        source = inspect.getsource(swf)
        tree = ast.parse(source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertFalse(
                        alias.name == 'maya' or alias.name.startswith('maya.'),
                        'thSkinWeightFile.py 不可 import %s' % alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                self.assertFalse(
                    module == 'maya' or module.startswith('maya.'),
                    'thSkinWeightFile.py 不可 import %s' % module)


class TestValidation(unittest.TestCase):
    def test_valid_record(self):
        record = swf.validateSkinWeightDataF(
            'meshA', ['j1', 'j2'], [0.5, 0.5, 0.25, 0.75],
            skinSettings={'maxInfluences': 4, 'dropoffRate': 2.5})
        self.assertEqual(record.mesh, 'meshA')
        self.assertEqual(record.joints, ['j1', 'j2'])
        self.assertEqual(record.weights, [0.5, 0.5, 0.25, 0.75])
        self.assertEqual(record.vertexCount, 2)
        self.assertEqual(record.influenceCount, 2)
        self.assertEqual(record.skinSettings['maxInfluences'], 4)

    def test_tiny_rounding_tolerance_is_clamped(self):
        record = swf.validateSkinWeightDataF(
            'meshA', ['j1'], [-1e-9, 1.0 + 1e-9])
        self.assertEqual(record.weights, [0.0, 1.0])

    def test_bad_data_rejected(self):
        badCases = [
            ('empty mesh', '', ['j1'], [1.0]),
            ('empty joints', 'm', [], []),
            ('empty joint name', 'm', [''], [1.0]),
            ('duplicate joints', 'm', ['j1', 'j1'], [0.5, 0.5]),
            ('weights not list', 'm', ['j1'], 'x'),
            ('weights empty', 'm', ['j1'], []),
            ('length not divisible', 'm', ['j1', 'j2'], [0.5, 0.5, 0.5]),
            ('non-number', 'm', ['j1'], ['0.5']),
            ('bool value', 'm', ['j1'], [True]),
            ('nan value', 'm', ['j1'], [float('nan')]),
            ('inf value', 'm', ['j1'], [float('inf')]),
            ('negative value', 'm', ['j1'], [-0.1]),
            ('above one', 'm', ['j1'], [1.1]),
            ('vertex count mismatch', 'm', ['j1'], [1.0, 1.0], 3),
            ('bad vertex count type', 'm', ['j1'], [1.0], True),
            ('bad settings type', 'm', ['j1'], [1.0], None, []),
            ('bad maxInfluences', 'm', ['j1'], [1.0], None,
             {'maxInfluences': 0}),
            ('bad dropoffRate', 'm', ['j1'], [1.0], None,
             {'dropoffRate': float('nan')}),
        ]
        for case in badCases:
            label = case[0]
            args = case[1:]
            with self.subTest(label=label):
                with self.assertRaises(swf.SkinWeightValidationError):
                    swf.validateSkinWeightDataF(*args)

    def test_needs_normalization(self):
        self.assertFalse(swf.weightsNeedNormalizationF(2, [0.5, 0.5, 1.0, 0.0]))
        self.assertTrue(swf.weightsNeedNormalizationF(2, [0.2, 0.2]))
        self.assertTrue(swf.weightsNeedNormalizationF(2, [0.5, 0.5, 0.0, 0.0]))
        with self.assertRaises(swf.SkinWeightValidationError):
            swf.weightsNeedNormalizationF(2, [1.0])


class TestFileCodec(unittest.TestCase):
    def test_new_format_roundtrip(self):
        records = {
            '模型_A': swf.validateSkinWeightDataF(
                '模型_A', ['j1', 'j2'], [0.25, 0.75, 1.0, 0.0],
                skinSettings={
                    'maxInfluences': 6, 'dropoffRate': 3.5,
                    'maintainMaxInfluences': True,
                    'normalizeWeights': 1, 'skinningMethod': 0,
                    'sourceNote': 'roundtrip'}),
            'meshB': swf.validateSkinWeightDataF(
                'meshB', ['jointA'], [1.0, 1.0]),
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'weights.json')
            swf.saveWeightFileF(path, records)
            with open(path, 'r', encoding='utf-8') as handle:
                raw = json.load(handle)
            self.assertEqual(raw['format'], swf.FORMAT_NAME)
            self.assertEqual(raw['version'], swf.FORMAT_VERSION)
            self.assertIn('meshes', raw)
            # 緊湊 separators 且保留非 ASCII 名稱
            with open(path, 'r', encoding='utf-8') as handle:
                text = handle.read()
            self.assertIn('模型_A', text)
            self.assertNotIn(': ', text)
            loaded = swf.loadWeightFileF(path)
        self.assertEqual(set(loaded), set(records))
        for mesh, expected in records.items():
            got = loaded[mesh]
            self.assertEqual(got.mesh, expected.mesh)
            self.assertEqual(got.joints, expected.joints)
            self.assertEqual(got.weights, expected.weights)
            self.assertEqual(got.vertexCount, expected.vertexCount)
            self.assertEqual(got.skinSettings, expected.skinSettings)

    def test_legacy_format_is_readable(self):
        legacy = {
            'oldMesh': [['j1', 'j2'], [0.5, 0.5, 0.2, 0.8]],
            'oldMesh2': [['root'], [1.0, 1.0]],
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'legacy.json')
            with open(path, 'w', encoding='utf-8') as handle:
                json.dump(legacy, handle, ensure_ascii=False)
            records = swf.loadWeightFileF(path)
        self.assertEqual(set(records), {'oldMesh', 'oldMesh2'})
        self.assertEqual(records['oldMesh'].joints, ['j1', 'j2'])
        self.assertEqual(records['oldMesh'].weights, [0.5, 0.5, 0.2, 0.8])
        self.assertEqual(records['oldMesh'].vertexCount, 2)
        self.assertEqual(records['oldMesh'].skinSettings, {})
        # 舊檔轉存新檔仍可讀回同一內容
        encoded = swf.encodeWeightFileDataF(records)
        decoded = swf.decodeWeightFileDataF(encoded)
        self.assertEqual(decoded['oldMesh'].weights, records['oldMesh'].weights)

    def test_malformed_file_data_rejected(self):
        badCases = [
            ('non-object', []),
            ('empty object', {}),
            ('unknown format', {'format': 'other', 'version': 2, 'meshes': {}}),
            ('unsupported version',
             {'format': swf.FORMAT_NAME, 'version': 99, 'meshes': {}}),
            ('missing meshes',
             {'format': swf.FORMAT_NAME, 'version': 2}),
            ('empty meshes',
             {'format': swf.FORMAT_NAME, 'version': 2, 'meshes': {}}),
            ('legacy bad shape', {'m': [['j1'], [1.0], 'extra']}),
            ('legacy bad weights', {'m': [['j1', 'j2'], [0.5, 0.5, 0.5]]}),
            ('legacy bad value', {'m': [['j1'], [2.0]]}),
            ('v2 missing vertexCount',
             {'format': swf.FORMAT_NAME, 'version': 2,
              'meshes': {'m': {'joints': ['j1'], 'weights': [1.0]}}}),
            ('v2 mismatched vertexCount',
             {'format': swf.FORMAT_NAME, 'version': 2,
              'meshes': {'m': {'joints': ['j1'], 'weights': [1.0],
                               'vertexCount': 2}}}),
            ('v2 mismatched influenceCount',
             {'format': swf.FORMAT_NAME, 'version': 2,
              'meshes': {'m': {'joints': ['j1'], 'weights': [1.0],
                               'vertexCount': 1, 'influenceCount': 2}}}),
            ('v2 bad record type',
             {'format': swf.FORMAT_NAME, 'version': 2,
              'meshes': {'m': [['j1'], [1.0]]}}),
        ]
        for label, raw in badCases:
            with self.subTest(label=label):
                with self.assertRaises(swf.SkinWeightFormatError):
                    swf.decodeWeightFileDataF(raw)

    def test_bad_json_file_raises_format_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'bad.json')
            with open(path, 'w', encoding='utf-8') as handle:
                handle.write('{not json')
            with self.assertRaises(swf.SkinWeightFormatError):
                swf.loadWeightFileF(path)


class TestNameRewrite(unittest.TestCase):
    def test_rewrite_mesh_and_joint_names(self):
        records = {
            'old_mesh': swf.validateSkinWeightDataF(
                'old_mesh', ['old_j1', 'old_j2'], [0.5, 0.5],
                skinSettings={'maxInfluences': 5}),
        }
        rewritten = swf.rewriteWeightNamesF(
            records,
            mdlStartAdd='L_', mdlEndAdd='_v2',
            mdlInpReplace='old', mdlOutReplace='new',
            jointStartAdd='pre_', jointEndAdd='_suf',
            jointInpReplace='old_', jointOutReplace='new_')
        self.assertEqual(list(rewritten), ['L_new_mesh_v2'])
        record = rewritten['L_new_mesh_v2']
        self.assertEqual(record.mesh, 'L_new_mesh_v2')
        self.assertEqual(record.joints, ['pre_new_j1_suf', 'pre_new_j2_suf'])
        self.assertEqual(record.weights, [0.5, 0.5])
        self.assertEqual(record.skinSettings, {'maxInfluences': 5})
        # 原資料不被修改
        self.assertIn('old_mesh', records)
        self.assertEqual(records['old_mesh'].joints, ['old_j1', 'old_j2'])

    def test_rewrite_defaults_keep_names(self):
        records = {
            'mesh': swf.validateSkinWeightDataF('mesh', ['j1'], [1.0]),
        }
        rewritten = swf.rewriteWeightNamesF(records)
        self.assertEqual(list(rewritten), ['mesh'])
        self.assertEqual(rewritten['mesh'].joints, ['j1'])

    def test_rewrite_collision_after_joint_rename_is_rejected(self):
        records = {
            'mesh': swf.validateSkinWeightDataF(
                'mesh', ['a', 'b'], [0.5, 0.5]),
        }
        with self.assertRaises(swf.SkinWeightValidationError):
            swf.rewriteWeightNamesF(
                records, jointStartAdd='', jointEndAdd='',
                jointInpReplace='a', jointOutReplace='b')


class TestInfluenceMapping(unittest.TestCase):
    def test_reorders_and_pads_extra_target_influences(self):
        sourceJoints = ['j1', 'j2', 'j3']
        weights = [0.6, 0.3, 0.1, 0.2, 0.5, 0.3]
        targetJoints = ['j3', 'jX', 'j1', 'j2']
        expanded = swf.expandWeightsToInfluencesF(
            sourceJoints, weights, targetJoints)
        self.assertEqual(expanded, [
            0.1, 0.0, 0.6, 0.3,
            0.3, 0.0, 0.2, 0.5,
        ])

    def test_missing_target_joint_raises(self):
        with self.assertRaises(swf.SkinWeightValidationError):
            swf.expandWeightsToInfluencesF(
                ['j1', 'j2'], [0.5, 0.5], ['j1', 'j3'])

    def test_same_order_returns_copy(self):
        weights = [0.5, 0.5]
        expanded = swf.expandWeightsToInfluencesF(
            ['j1', 'j2'], weights, ['j1', 'j2'])
        self.assertEqual(expanded, weights)
        self.assertIsNot(expanded, weights)

    def test_duplicate_target_joint_rejected(self):
        with self.assertRaises(swf.SkinWeightValidationError):
            swf.expandWeightsToInfluencesF(
                ['j1'], [1.0], ['j1', 'j1'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
