# -*- coding:utf-8 -*-
r"""XGen 曲線一鍵校正（thXGenGuideFix）核心與 UI 契約測試。

核心測試用 mayapy 建立合成場景（頭皮 polySphere ``SCALP_growShape``、XGen
description 節點鏈、曲線、Density Mask PNG 與暫存 baseline），不讀寫任何
專案外的真實檔案；UI 測試需要能建 QWidget 的 QApplication：Maya GUI 直接跑，
或 mayapy 用 offscreen Qt（QApplication 要在 maya.standalone.initialize 之前建立）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_xgen_guide_fix.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，UI 那組會 skip。
"""

import ast
import io
import json
import os
import struct
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stdout
from unittest import mock

import maya.cmds as cmds

TH_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import thRigToolsFiles.thXGenGuideFix as xgf  # noqa: E402
from thRigToolsFiles.i18n import tr  # noqa: E402


# ---------------------------------------------------------------- 測試場景工具

def ensureXGenPluginF():
    try:
        cmds.loadPlugin('xgenToolkit', quiet=True)
    except Exception:
        pass


def buildScalpF(name='SCALP_grow', radius=10.0, sx=24, sy=16):
    """建一顆頭皮球，shape 名稱會是 ``<name>Shape``（預設 SCALP_growShape）。"""
    cmds.polySphere(name=name, radius=radius, subdivisionsX=sx, subdivisionsY=sy)
    return name + 'Shape'


def buildCurveF(name, points, degree=3):
    curve = cmds.curve(name=name, degree=degree, point=points)
    shape = cmds.listRelatives(
        curve, shapes=True, type='nurbsCurve', fullPath=True)[0]
    return curve, shape


def readCurvePointsF(shape):
    count = len(cmds.ls(shape + '.cv[*]', flatten=True) or [])
    out = []
    for index in range(count):
        pos = cmds.pointPosition('%s.cv[%d]' % (shape, index), world=True)
        out.append([float(pos[0]), float(pos[1]), float(pos[2])])
    return out


def writeBlankPngF(path, size=64):
    """獨立寫一張全黑 8-bit 灰階 PNG（不重用被測模組的 writer）。"""
    width = height = int(size)
    raw = b''.join(b'\x00' + b'\x00' * width for _ in range(height))

    def chunkF(tag, payload):
        return (struct.pack('>I', len(payload)) + tag + payload
                + struct.pack('>I', zlib.crc32(tag + payload) & 0xFFFFFFFF))

    with open(path, 'wb') as handle:
        handle.write(b'\x89PNG\r\n\x1a\n')
        handle.write(chunkF(b'IHDR', struct.pack('>IIBBBBB', width, height,
                                                  8, 0, 0, 0, 0)))
        handle.write(chunkF(b'IDAT', zlib.compress(raw)))
        handle.write(chunkF(b'IEND', b''))
    return path


def buildDescChainF(desc, mask_path=None, curve_shape=None, connect_curve=False):
    """建立與 XGen description 對應的 DG 節點鏈；回傳節點名稱 dict。"""
    ensureXGenPluginF()
    if not cmds.objExists(desc):
        cmds.createNode('transform', name=desc)
    desc_shape = cmds.createNode('xgmCurveToSpline', name=desc + '_Shape')
    base = cmds.createNode('xgmSplineBase', name=desc + '_base')
    guide = cmds.createNode('xgmModifierGuide', name=desc + '_guide')
    in_shape = cmds.createNode('xgmModifierGuide', name=desc + '_dyn_guide')
    cs = cmds.createNode('xgmCurveToSpline', name=desc + '_cs')
    cmds.connectAttr(base + '.outSplineData', guide + '.inSplineData', f=True)
    cmds.connectAttr(guide + '.outSplineData', desc_shape + '.inSplineData',
                     f=True)
    cmds.connectAttr(in_shape + '.outSplineData', guide + '.inGuideData',
                     f=True)
    cmds.connectAttr(cs + '.outSplineData', in_shape + '.inSplineData', f=True)
    file_node = cmds.createNode('file', name=desc + '_densityMask_file')
    cmds.connectAttr(file_node + '.outAlpha', base + '.densityMask', f=True)
    if mask_path:
        cmds.setAttr(file_node + '.fileTextureName', mask_path, type='string')
    if curve_shape and connect_curve:
        cmds.connectAttr(curve_shape + '.worldSpace', cs + '.inputCurves[0]',
                         f=True)
    return {
        'desc': desc,
        'shape': desc_shape,
        'base': base,
        'guide': guide,
        'in_shape': in_shape,
        'curve_to_spline': cs,
        'mask_file': file_node,
    }


def makeGuideCurveF(name='XG_Bangs01_guide_01', parent_group=None, points=None):
    if points is None:
        points = [(0.0, 10.5, 0.0), (0.0, 9.0, 0.0), (1.0, 8.0, 0.0),
                  (2.0, 7.0, 0.0), (3.0, 6.0, 0.0), (4.0, 5.0, 0.0)]
    curve, shape = buildCurveF(name, points)
    if parent_group:
        cmds.parent(curve, parent_group)
        curve_long = next(iter(cmds.ls(curve, long=True) or []))
        shape = next(iter(cmds.listRelatives(
            curve_long, shapes=True, type='nurbsCurve', fullPath=True) or []))
    return next(iter(cmds.ls(curve, long=True) or [])), shape


# ---------------------------------------------------------------- 核心：幾何與解析

class XGenGuideFixGeometryTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.tmp = tempfile.mkdtemp(prefix='xgenfix_test_')

    def tearDown(self):
        cmds.file(new=True, force=True)
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_stats_and_correct_root_snap_curve_push(self):
        buildScalpF(sx=24, sy=16)
        curve, shape = buildCurveF('XG_Bangs01_guide_01', [
            (0.0, 10.5, 0.0), (0.0, 9.0, 0.0), (1.0, 7.0, 0.0),
            (2.0, 6.0, 0.0), (3.0, 5.0, 0.0), (4.0, 4.0, 0.0)])
        before = xgf.thCurveStatsF(shape)
        self.assertEqual(before['cv_count'], 6)
        self.assertAlmostEqual(before['root_sd'], 0.5, places=3)
        self.assertLess(before['min_sd'], 0.0)
        self.assertGreater(before['inside_lt_-0.02'], 0)
        self.assertGreater(before['length'], 0.0)

        cmds.select(curve, replace=True)
        selectionBefore = cmds.ls(selection=True, long=True)
        degreeBefore = cmds.getAttr(shape + '.degree')
        spansBefore = cmds.getAttr(shape + '.spans')

        result = xgf.thCorrectCurveF(shape)

        self.assertGreater(result['moved'], 0)
        self.assertGreater(result['max_move'], 0.0)
        self.assertGreater(result['root_moved'], 0.0)
        after = xgf.thCurveStatsF(shape)
        self.assertAlmostEqual(after['root_sd'], xgf.ROOT_CLEARANCE, delta=2e-3)
        self.assertGreaterEqual(after['min_sd'],
                                xgf.CURVE_CLEARANCE - 2e-3)
        self.assertEqual(after['inside_lt_-0.02'], 0)
        self.assertEqual(after['cv_count'], 6)
        self.assertEqual(cmds.getAttr(shape + '.degree'), degreeBefore)
        self.assertEqual(cmds.getAttr(shape + '.spans'), spansBefore)
        self.assertEqual(cmds.ls(selection=True, long=True), selectionBefore,
                         '幾何校正不應改動選取')

        # 再跑一次應該沒有大幅變動（已在校正後位置）
        second = xgf.thCorrectCurveF(shape)
        self.assertLess(second['max_move'], 0.01)

    def test_correct_undo_restores_cvs(self):
        buildScalpF(sx=24, sy=16)
        _curve, shape = buildCurveF('XG_Bangs01_guide_02', [
            (0.0, 10.5, 0.0), (0.0, 8.0, 0.0), (1.5, 6.0, 0.0),
            (3.0, 5.0, 0.0)])
        before = readCurvePointsF(shape)
        xgf.thCorrectCurveF(shape)
        self.assertNotEqual(readCurvePointsF(shape), before)
        cmds.undo()
        self.assertEqual(len(readCurvePointsF(shape)), len(before))
        for got, want in zip(readCurvePointsF(shape), before):
            for a in range(3):
                self.assertAlmostEqual(got[a], want[a], places=5)

    def test_correct_snap_root_false_keeps_root(self):
        buildScalpF(sx=24, sy=16)
        _curve, shape = buildCurveF('XG_Bangs01_guide_03', [
            (0.0, 10.5, 0.0), (0.0, 9.8, 0.0), (0.2, 9.5, 0.0),
            (0.4, 9.2, 0.0)])
        rootBefore = readCurvePointsF(shape)[0]
        result = xgf.thCorrectCurveF(shape, snap_root=False)
        rootAfter = readCurvePointsF(shape)[0]
        self.assertEqual(result['root_moved'], 0.0)
        for a in range(3):
            self.assertAlmostEqual(rootAfter[a], rootBefore[a], places=6)

    def test_missing_scalp_reports_missing_scalp_status(self):
        cmds.select(clear=True)
        result = xgf.thFixSelectedCurveF(preview=False, verbose=False)
        self.assertEqual(result['status'], 'no_selection')
        self.assertFalse(result['ok'])
        self.assertTrue(result['message'])

    def test_resolve_selected_curve_and_errors(self):
        c1, _s1 = buildCurveF('XG_Bangs01_guide_01', [
            (0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        c2, _s2 = buildCurveF('XG_Bangs01_guide_02', [
            (1, 0, 0), (1, 1, 0), (1, 2, 0), (1, 3, 0)])
        with self.assertRaises(RuntimeError):
            xgf.thResolveSelectedCurveF([])
        cmds.select(c1, replace=True)
        resolved = xgf.thResolveSelectedCurveF()
        self.assertTrue(resolved['tr'].endswith('XG_Bangs01_guide_01'))
        self.assertTrue(resolved['shape'].endswith('curveShape1'))
        cmds.select([c1, c2], replace=True)
        with self.assertRaises(RuntimeError):
            xgf.thResolveSelectedCurveF()
        cube = cmds.polyCube(name='cube_not_curve')[0]
        cmds.select(cube, replace=True)
        with self.assertRaises(RuntimeError):
            xgf.thResolveSelectedCurveF()

    def test_resolve_target_and_errors(self):
        group = cmds.group(em=True, name='XGEN_Bangs01_guides_grp')
        cmds.createNode('transform', name='Bangs01_test')
        curve, _shape = makeGuideCurveF('XG_Bangs01_guide_01',
                                        parent_group=group)
        target = xgf.thResolveTargetF(curve)
        self.assertEqual(target['short'], 'Bangs01')
        self.assertEqual(target['desc'], 'Bangs01_test')
        self.assertEqual(target['work_group'], 'XGEN_Bangs01_guides_grp')

        outside = cmds.curve(name='XG_Bangs01_guide_02', degree=3,
                             point=[(0, 0, 0), (0, 1, 0), (0, 2, 0),
                                    (0, 3, 0)])
        self.assertEqual(
            xgf.thResolveTargetF(outside)['work_group'],
            'XGEN_Bangs01_guides_grp')

        bad = cmds.curve(name='not_xgen_curve', degree=3,
                         point=[(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        with self.assertRaises(RuntimeError):
            xgf.thResolveTargetF(bad)

        missing_group = cmds.curve(name='XG_NoGrp_guide_01', degree=3,
                                   point=[(0, 0, 0), (0, 1, 0), (0, 2, 0),
                                          (0, 3, 0)])
        with self.assertRaises(RuntimeError):
            xgf.thResolveTargetF(missing_group)

        cmds.group(em=True, name='XGEN_NoDesc_guides_grp')
        no_desc = cmds.curve(name='XG_NoDesc_guide_01', degree=3,
                             point=[(0, 0, 0), (0, 1, 0), (0, 2, 0),
                                    (0, 3, 0)])
        with self.assertRaises(RuntimeError):
            xgf.thResolveTargetF(no_desc)

    def test_find_desc_nodes_with_real_xgen_node_chain(self):
        ensureXGenPluginF()
        _curve, shape = buildCurveF('XG_Bangs01_guide_01', [
            (0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        nodes = buildDescChainF('Bangs01_test', curve_shape=shape)
        found = xgf.thFindDescNodesF('Bangs01_test')
        self.assertEqual(found['base'], nodes['base'])
        self.assertEqual(found['guide'], nodes['guide'])
        self.assertEqual(found['in_shape'], nodes['in_shape'])
        self.assertEqual(found['curve_to_spline'], nodes['curve_to_spline'])
        self.assertEqual(found['mask_file'], nodes['mask_file'])
        with self.assertRaises(RuntimeError):
            xgf.thFindDescNodesF('NoSuchDesc')
        cmds.createNode('xgmCurveToSpline', name='Incomplete_test_Shape')
        with self.assertRaises(RuntimeError):
            xgf.thFindDescNodesF('Incomplete_test')

    def test_baseline_round_trip_and_invalid_json(self):
        key = xgf.thMakeBaselineKeyF(
            '|grp|XGEN_Bangs01_guides_grp',
            '|grp|XGEN_Bangs01_guides_grp|XG_Bangs01_guide_01')
        self.assertEqual(key, 'XGEN_Bangs01_guides_grp/XG_Bangs01_guide_01')
        default = xgf.thLoadBaselineF(xgen_dir=self.tmp)
        self.assertEqual(default['version'], 1)
        self.assertEqual(default['roots'], {})
        data = {'version': 1, 'roots': {key: [1.0, 2.0, 3.0]}}
        self.assertTrue(xgf.thSaveBaselineF(data, xgen_dir=self.tmp))
        path = os.path.join(self.tmp, 'tools',
                            'xgen_guide_roots_baseline.json')
        self.assertTrue(os.path.isfile(path))
        loaded = xgf.thLoadBaselineF(xgen_dir=self.tmp)
        self.assertEqual(loaded['roots'][key], [1.0, 2.0, 3.0])
        with open(path, 'w', encoding='utf-8') as handle:
            handle.write('{broken')
        recovered = xgf.thLoadBaselineF(xgen_dir=self.tmp)
        self.assertEqual(recovered['roots'], {})


# ---------------------------------------------------------------- 核心：mask 與一鍵流程

class XGenGuideFixMaskTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.tmp = tempfile.mkdtemp(prefix='xgenfix_mask_')
        ensureXGenPluginF()
        self.scalp = buildScalpF(sx=64, sy=48)
        self.group = cmds.group(em=True, name='XGEN_Bangs01_guides_grp')
        self.curve, self.shape = makeGuideCurveF(
            'XG_Bangs01_guide_01', parent_group=self.group,
            points=[(0.0, 10.02, 0.0), (0.1, 10.0, 0.0), (0.2, 9.98, 0.0),
                    (0.3, 9.95, 0.0), (0.4, 9.9, 0.0)])
        self.mask_path = writeBlankPngF(
            os.path.join(self.tmp, 'Bangs01_test_densityMask.png'))
        self.file_node = cmds.createNode(
            'file', name='Bangs01_test_densityMask_file')
        cmds.setAttr(self.file_node + '.fileTextureName', self.mask_path,
                     type='string')
        self.nodes = {'mask_file': self.file_node}

    def tearDown(self):
        cmds.file(new=True, force=True)
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_new_guide_adds_growth_area_and_backs_up(self):
        with open(self.mask_path, 'rb') as handle:
            original_bytes = handle.read()
        new_root = [0.0, 10.08, 0.0]
        result = xgf.thUpdateMaskForRootF(
            self.nodes, self.group, new_root, None, True,
            xgen_dir=self.tmp, mask_root_radius=1.0)
        self.assertTrue(result['changed'])
        self.assertGreater(result['added'], 0)
        self.assertEqual(result['removed'], 0)
        self.assertGreater(result['faces_after'], 0)
        self.assertTrue(os.path.isfile(result['backup']))
        with open(result['backup'], 'rb') as handle:
            backup_bytes = handle.read()
        self.assertEqual(backup_bytes, original_bytes,
                         '備份必須是修改前的 mask 原檔')
        # 寫出的 PNG 必須是 8-bit 灰階（PIL 不可用時 fallback 也一致）
        with open(self.mask_path, 'rb') as handle:
            header = handle.read(33)
        width, height, bit, color = struct.unpack('>IIBB', header[16:26])
        self.assertEqual((width, height, bit, color),
                         (xgf.MASK_SIZE, xgf.MASK_SIZE, 8, 0))
        # 再跑一次同 root：不變更、不再備份
        before_backups = sorted(os.listdir(os.path.join(self.tmp,
                                                        'mask_backups')))
        second = xgf.thUpdateMaskForRootF(
            self.nodes, self.group, new_root, None, True,
            xgen_dir=self.tmp, mask_root_radius=1.0)
        self.assertFalse(second['changed'])
        self.assertEqual(second['added'], 0)
        self.assertEqual(sorted(os.listdir(os.path.join(
            self.tmp, 'mask_backups'))), before_backups)

    def test_existing_guide_moved_root_adds_and_removes(self):
        old_root = [0.0, 10.08, 0.0]
        new_root = [2.5, 9.68, 0.0]
        radius = 1.0
        first = xgf.thUpdateMaskForRootF(
            self.nodes, self.group, old_root, None, True,
            xgen_dir=self.tmp, mask_root_radius=radius)
        self.assertTrue(first['changed'])
        # 模擬曲線 root 已經移到新位置（原工具在更新 mask 前已校正曲線）
        cmds.xform(self.shape + '.cv[0]', ws=True, t=new_root)
        second = xgf.thUpdateMaskForRootF(
            self.nodes, self.group, new_root, old_root, False,
            xgen_dir=self.tmp, mask_root_radius=radius)
        self.assertTrue(second['changed'])
        self.assertGreater(second['added'], 0)
        self.assertGreater(second['removed'], 0)
        self.assertTrue(os.path.isfile(second['backup']))

    def test_missing_mask_file_node_and_missing_file(self):
        result = xgf.thUpdateMaskForRootF(
            {'mask_file': None}, self.group, [0, 10, 0], None, True,
            xgen_dir=self.tmp)
        self.assertFalse(result['changed'])
        self.assertEqual(result['added'], 0)
        missing = cmds.createNode('file', name='missing_mask_file')
        cmds.setAttr(missing + '.fileTextureName',
                     os.path.join(self.tmp, 'does_not_exist.png'),
                     type='string')
        result2 = xgf.thUpdateMaskForRootF(
            {'mask_file': missing}, self.group, [0, 10, 0], None, True,
            xgen_dir=self.tmp)
        self.assertFalse(result2['changed'])
        self.assertTrue(result2['reason'])

    def test_one_click_new_guide_full_flow_and_undo(self):
        cmds.file(new=True, force=True)
        buildScalpF(sx=64, sy=48)
        group = cmds.group(em=True, name='XGEN_Bangs01_guides_grp')
        cmds.createNode('transform', name='Bangs01_test')
        curve, shape = makeGuideCurveF(
            'XG_Bangs01_guide_01',
            points=[(0.0, 10.3, 0.0), (0.0, 9.7, 0.0), (0.5, 9.2, 0.0),
                    (1.0, 8.8, 0.0), (1.5, 8.4, 0.0)])
        mask_path = writeBlankPngF(
            os.path.join(self.tmp, 'Bangs01_test_densityMask.png'))
        chain = buildDescChainF('Bangs01_test', mask_path=mask_path)
        before = readCurvePointsF(shape)
        cmds.select(curve, replace=True)
        result = xgf.thFixSelectedCurveF(
            xgen_dir=self.tmp, preview=False, verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertTrue(result['ok'])
        self.assertTrue(result['is_new_guide'])
        self.assertIn('XG_Bangs01_guide_01', result['report'])
        self.assertIn(result['desc'], result['report'])
        self.assertIn('inputCurves', result['report'])
        self.assertGreater(result['correction']['root_moved'], 0.0)
        self.assertTrue(result['mask']['changed'])
        self.assertGreater(result['mask']['added'], 0)
        self.assertTrue(os.path.isfile(result['mask']['backup']))
        # 曲線已進 work group、接上 inputCurves、選取停在曲線上
        parent = cmds.listRelatives(result['curve'], p=True, f=True) or []
        self.assertTrue(parent and parent[0].split('|')[-1]
                        == 'XGEN_Bangs01_guides_grp')
        conns = cmds.listConnections(
            chain['curve_to_spline'] + '.inputCurves[0]', p=True,
            s=True, d=False) or []
        self.assertTrue(any(c.startswith(shape.split('|')[-1] + '.worldSpace')
                            for c in conns), conns)
        self.assertTrue(cmds.ls(selection=True, long=True))
        # baseline 寫入暫存目錄，不碰 repo
        baseline_path = os.path.join(
            self.tmp, 'tools', 'xgen_guide_roots_baseline.json')
        self.assertTrue(os.path.isfile(baseline_path))
        with open(baseline_path, encoding='utf-8') as handle:
            saved = json.load(handle)
        key = result['baseline_key']
        self.assertIn(key, saved['roots'])
        # undo 還原曲線座標、parent 與 inputCurves 連線
        cmds.undo()
        parent_after = cmds.listRelatives(curve, p=True, f=True) or []
        self.assertFalse(parent_after and parent_after[0].split('|')[-1]
                         == 'XGEN_Bangs01_guides_grp')
        conns_after = cmds.listConnections(
            chain['curve_to_spline'] + '.inputCurves[0]', p=True,
            s=True, d=False) or []
        self.assertEqual(conns_after, [])
        restored = readCurvePointsF(
            cmds.listRelatives(
                curve, shapes=True, type='nurbsCurve', fullPath=True)[0])
        for got, want in zip(restored, before):
            for a in range(3):
                self.assertAlmostEqual(got[a], want[a], places=5)

    def test_one_click_existing_guide_updates_baseline_and_mask(self):
        cmds.file(new=True, force=True)
        buildScalpF(sx=64, sy=48)
        group = cmds.group(em=True, name='XGEN_Bangs01_guides_grp')
        cmds.createNode('transform', name='Bangs01_test')
        curve, shape = makeGuideCurveF(
            'XG_Bangs01_guide_01', parent_group=group,
            points=[(0.0, 10.3, 0.0), (0.0, 9.9, 0.0), (0.4, 9.7, 0.0),
                    (0.8, 9.5, 0.0), (1.2, 9.3, 0.0)])
        mask_path = writeBlankPngF(
            os.path.join(self.tmp, 'Bangs01_test_densityMask.png'))
        chain = buildDescChainF(
            'Bangs01_test', mask_path=mask_path, curve_shape=shape,
            connect_curve=True)
        key = xgf.thMakeBaselineKeyF('XGEN_Bangs01_guides_grp', curve)
        base_data = {'version': 1,
                     'roots': {key: [0.0, 10.3, 0.0]}}
        cmds.select(curve, replace=True)
        result = xgf.thFixSelectedCurveF(
            base_data=base_data, xgen_dir=self.tmp,
            mask_root_radius=1.0, preview=False, verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertFalse(result['is_new_guide'])
        self.assertEqual(result['baseline_key'], key)
        self.assertTrue(result['mask']['changed'])
        self.assertGreater(result['mask']['added'], 0)
        self.assertIn('既有 guide', result['report'])
        with open(os.path.join(self.tmp, 'tools',
                               'xgen_guide_roots_baseline.json'),
                  encoding='utf-8') as handle:
            saved = json.load(handle)
        self.assertEqual(len(saved['roots'][key]), 3)
        self.assertNotEqual(saved['roots'][key], [0.0, 10.3, 0.0])

    def test_one_click_expected_error_statuses(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        result = xgf.thFixSelectedCurveF(preview=False, verbose=False)
        self.assertEqual(result['status'], 'no_selection')
        self.assertFalse(result['ok'])
        bad = cmds.curve(name='not_xgen_curve', degree=3,
                         point=[(0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        cmds.select(bad, replace=True)
        result2 = xgf.thFixSelectedCurveF(preview=False, verbose=False)
        self.assertEqual(result2['status'], 'invalid_name')
        self.assertFalse(result2['ok'])
        other, _s2 = buildCurveF('other_curve', [
            (0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        cmds.select([bad, other], replace=True)
        result3 = xgf.thFixSelectedCurveF(preview=False, verbose=False)
        self.assertEqual(result3['status'], 'multiple_curves')


# ---------------------------------------------------------------- 核心：多曲線

class XGenGuideFixMultiCurveTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.tmp = tempfile.mkdtemp(prefix='xgenfix_multi_')
        ensureXGenPluginF()
        self.scalp = buildScalpF(sx=64, sy=48)

    def tearDown(self):
        cmds.file(new=True, force=True)
        import shutil
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _buildDescF(self, desc='Bangs01_test',
                    group='XGEN_Bangs01_guides_grp'):
        cmds.group(em=True, name=group)
        cmds.createNode('transform', name=desc)
        mask_path = writeBlankPngF(
            os.path.join(self.tmp, desc + '_densityMask.png'))
        chain = buildDescChainF(desc, mask_path=mask_path)
        return {'desc': desc, 'group': group,
                'mask_path': mask_path, 'chain': chain}

    def _newCurveF(self, name, dx=0.0):
        return makeGuideCurveF(name, points=[
            (dx, 10.3, 0.0), (dx, 9.7, 0.0), (dx + 0.5, 9.2, 0.0),
            (dx + 1.0, 8.8, 0.0), (dx + 1.5, 8.4, 0.0)])

    def _isInGroupF(self, curve, group):
        matches = cmds.ls(curve.split('|')[-1], long=True) or []
        if not matches:
            return False
        parent = cmds.listRelatives(matches[0], p=True, f=True) or []
        return bool(parent and parent[0].split('|')[-1] == group)

    def test_resolve_selected_curves_dedupes_and_ignores_non_curves(self):
        c1, s1 = buildCurveF('XG_Bangs01_guide_01', [
            (0, 0, 0), (0, 1, 0), (0, 2, 0), (0, 3, 0)])
        c2, _s2 = buildCurveF('XG_Bangs01_guide_02', [
            (1, 0, 0), (1, 1, 0), (1, 2, 0), (1, 3, 0)])
        cube = cmds.polyCube(name='cube_multi')[0]
        resolved = xgf.thResolveSelectedCurvesF([c1, c2])
        self.assertEqual([c['tr'].split('|')[-1] for c in resolved['curves']],
                         ['XG_Bangs01_guide_01', 'XG_Bangs01_guide_02'])
        self.assertEqual(resolved['skipped'], [])
        mixed = xgf.thResolveSelectedCurvesF([c1, cube, c1, s1, c2])
        self.assertEqual([c['tr'].split('|')[-1] for c in mixed['curves']],
                         ['XG_Bangs01_guide_01', 'XG_Bangs01_guide_02'])
        self.assertEqual(mixed['duplicate_count'], 2)
        self.assertEqual(mixed['ignored_count'], 1)
        reasons = [item['reason'] for item in mixed['skipped']]
        self.assertEqual(reasons, ['not_curve', 'duplicate', 'duplicate'])
        empty = xgf.thResolveSelectedCurvesF([])
        self.assertEqual(empty['curves'], [])
        self.assertEqual(empty['skipped'], [])
        # 單根解析器維持原契約：選取多條仍丟 multiple_curves
        with self.assertRaises(RuntimeError) as ctx:
            xgf.thResolveSelectedCurveF([c1, c2])
        self.assertEqual(ctx.exception.status, 'multiple_curves')

    def test_multi_new_guides_same_desc_one_undo_and_summary(self):
        scene = self._buildDescF()
        c1, s1 = self._newCurveF('XG_Bangs01_guide_01')
        c2, s2 = self._newCurveF('XG_Bangs01_guide_02', dx=0.8)
        before1 = readCurvePointsF(s1)
        before2 = readCurvePointsF(s2)
        cmds.select([c1, c2], replace=True)
        result = xgf.thFixSelectedCurvesF(
            xgen_dir=self.tmp, preview=False, verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertTrue(result['ok'])
        self.assertEqual((result['succeeded'], result['skipped'],
                          result['failed'], result['total']), (2, 0, 0, 2))
        self.assertEqual(len(result['results']), 2)
        self.assertTrue(all(item['ok'] and item['is_new_guide']
                            for item in result['results']))
        for curve in (c1, c2):
            self.assertTrue(self._isInGroupF(curve, scene['group']))
        cs = scene['chain']['curve_to_spline']
        conns0 = cmds.listConnections(
            cs + '.inputCurves[0]', p=True, s=True, d=False) or []
        conns1 = cmds.listConnections(
            cs + '.inputCurves[1]', p=True, s=True, d=False) or []
        self.assertTrue(any(x.startswith(s1.split('|')[-1] + '.worldSpace')
                            for x in conns0), conns0)
        self.assertTrue(any(x.startswith(s2.split('|')[-1] + '.worldSpace')
                            for x in conns1), conns1)
        self.assertIn('XG_Bangs01_guide_01', result['report'])
        self.assertIn('XG_Bangs01_guide_02', result['report'])
        self.assertIn(tr(
            'xgen_guide_fix.core.message.report_multi_summary_fmt',
            succeeded=2, skipped=0, failed=0, total=2), result['report'])
        baseline_path = os.path.join(
            self.tmp, 'tools', 'xgen_guide_roots_baseline.json')
        with open(baseline_path, encoding='utf-8') as handle:
            saved = json.load(handle)
        self.assertEqual(len(saved['roots']), 2)
        # 一次 undo 還原整批曲線座標、parent 與 inputCurves 連線
        cmds.undo()
        self.assertFalse(self._isInGroupF(c1, scene['group']))
        self.assertFalse(self._isInGroupF(c2, scene['group']))
        self.assertEqual(cmds.listConnections(
            cs + '.inputCurves[0]', p=True, s=True, d=False) or [], [])
        self.assertEqual(cmds.listConnections(
            cs + '.inputCurves[1]', p=True, s=True, d=False) or [], [])
        for shape, before in ((s1, before1), (s2, before2)):
            restored = readCurvePointsF(shape)
            self.assertEqual(len(restored), len(before))
            for got, want in zip(restored, before):
                for axis in range(3):
                    self.assertAlmostEqual(
                        got[axis], want[axis], places=5)

    def test_multi_partial_failure_continues_other_curves(self):
        scene = self._buildDescF()
        c1, s1 = self._newCurveF('XG_Bangs01_guide_01')
        bad, bad_shape = buildCurveF('XG_NoSuch_guide_01', [
            (4.0, 10.3, 0.0), (4.0, 9.7, 0.0), (4.5, 9.2, 0.0),
            (5.0, 8.8, 0.0), (5.5, 8.4, 0.0)])
        c2, s2 = self._newCurveF('XG_Bangs01_guide_02', dx=0.8)
        before1 = readCurvePointsF(s1)
        before2 = readCurvePointsF(s2)
        cmds.select([c1, bad, c2], replace=True)
        result = xgf.thFixSelectedCurvesF(
            xgen_dir=self.tmp, preview=False, verbose=False)
        self.assertEqual(result['status'], 'partial', result)
        self.assertFalse(result['ok'])
        self.assertEqual((result['succeeded'], result['skipped'],
                          result['failed'], result['total']), (2, 0, 1, 3))
        self.assertEqual(len(result['results']), 3)
        failed = result['results'][1]
        self.assertFalse(failed['ok'])
        self.assertEqual(failed['status'], 'missing_work_group')
        self.assertEqual(failed['curve_name'], 'XG_NoSuch_guide_01')
        self.assertTrue(failed['message'])
        self.assertIn(failed['message'], result['report'])
        self.assertIn(tr(
            'xgen_guide_fix.core.message.report_multi_summary_fmt',
            succeeded=2, skipped=0, failed=1, total=3), result['report'])
        # 失敗曲線未被改動；其他兩條仍完整處理
        self.assertEqual(readCurvePointsF(bad_shape)[0][0], 4.0)
        self.assertTrue(self._isInGroupF(c1, scene['group']))
        self.assertTrue(self._isInGroupF(c2, scene['group']))
        cs = scene['chain']['curve_to_spline']
        self.assertEqual(len(cmds.getAttr(
            cs + '.inputCurves', multiIndices=True) or []), 2)
        cmds.undo()
        for curve in (c1, c2):
            self.assertFalse(self._isInGroupF(curve, scene['group']))
        for shape, before in ((s1, before1), (s2, before2)):
            restored = readCurvePointsF(shape)
            for got, want in zip(restored, before):
                for axis in range(3):
                    self.assertAlmostEqual(
                        got[axis], want[axis], places=5)

    def test_multi_all_fail_reports_failed_status(self):
        bad, _shape = buildCurveF('XG_NoSuch_guide_01', [
            (0.0, 10.3, 0.0), (0.0, 9.7, 0.0), (0.5, 9.2, 0.0),
            (1.0, 8.8, 0.0), (1.5, 8.4, 0.0)])
        cmds.select(bad, replace=True)
        result = xgf.thFixSelectedCurvesF(
            xgen_dir=self.tmp, preview=False, verbose=False)
        self.assertEqual(result['status'], 'failed', result)
        self.assertFalse(result['ok'])
        self.assertEqual((result['succeeded'], result['failed']), (0, 1))
        self.assertIn('XG_NoSuch_guide_01', result['report'])
        self.assertTrue(result['results'][0]['message'])

    def test_multi_empty_non_curve_and_duplicate_selection(self):
        scene = self._buildDescF()
        c1, s1 = self._newCurveF('XG_Bangs01_guide_01')
        cube = cmds.polyCube(name='cube_multi')[0]
        empty = xgf.thFixSelectedCurvesF(
            selection=[], preview=False, verbose=False)
        self.assertEqual(empty['status'], 'no_selection')
        self.assertFalse(empty['ok'])
        self.assertEqual((empty['succeeded'], empty['skipped'],
                          empty['failed'], empty['total']), (0, 0, 0, 0))
        self.assertIn(tr('xgen_guide_fix.core.message.select_one_curve_first'),
                      empty['report'])
        only_non_curve = xgf.thFixSelectedCurvesF(
            selection=[cube], preview=False, verbose=False)
        self.assertEqual(only_non_curve['status'], 'no_selection')
        self.assertEqual((only_non_curve['skipped'],
                          only_non_curve['ignored_count']), (1, 1))
        self.assertIn('cube_multi', only_non_curve['report'])
        # 同一條曲線重複選取（transform＋shape）＋非曲線：只處理一次
        result = xgf.thFixSelectedCurvesF(
            selection=[c1, s1, cube, c1],
            xgen_dir=self.tmp, preview=False, verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertEqual((result['succeeded'], result['skipped'],
                          result['failed'], result['total']), (1, 3, 0, 4))
        self.assertEqual((result['duplicate_count'],
                          result['ignored_count']), (2, 1))
        self.assertEqual(len(result['results']), 1)
        self.assertTrue(self._isInGroupF(c1, scene['group']))
        cs = scene['chain']['curve_to_spline']
        idxs = cmds.getAttr(cs + '.inputCurves', multiIndices=True) or []
        self.assertEqual(len(idxs), 1)
        self.assertIn('cube_multi', result['report'])
        self.assertIn(tr(
            'xgen_guide_fix.core.message.report_skipped_duplicate_fmt',
            p0='XG_Bangs01_guide_01'), result['report'])
        self.assertIn(tr(
            'xgen_guide_fix.core.message.report_skipped_not_curve_fmt',
            p0='cube_multi'), result['report'])
        self.assertIn(tr(
            'xgen_guide_fix.core.message.report_multi_summary_fmt',
            succeeded=1, skipped=3, failed=0, total=4), result['report'])
        baseline_path = os.path.join(
            self.tmp, 'tools', 'xgen_guide_roots_baseline.json')
        with open(baseline_path, encoding='utf-8') as handle:
            self.assertEqual(len(json.load(handle)['roots']), 1)
        cmds.undo()
        self.assertFalse(self._isInGroupF(c1, scene['group']))

    def test_multi_across_descriptions_and_preview_dedupes(self):
        scene1 = self._buildDescF('Bangs01_test', 'XGEN_Bangs01_guides_grp')
        scene2 = self._buildDescF('Eyes02_test', 'XGEN_Eyes02_guides_grp')
        c1, s1 = self._newCurveF('XG_Bangs01_guide_01')
        c2, s2 = self._newCurveF('XG_Eyes02_guide_01', dx=0.5)
        cmds.select([c1, c2], replace=True)
        with mock.patch.object(xgf, '_previewDescF') as preview:
            result = xgf.thFixSelectedCurvesF(
                xgen_dir=self.tmp, preview=True, verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertEqual(result['previewed_descs'],
                         ['Bangs01_test', 'Eyes02_test'])
        self.assertEqual([call.args[0] for call in preview.call_args_list],
                         ['Bangs01_test', 'Eyes02_test'])
        self.assertTrue(all(item['preview'] for item in result['results']))
        self.assertEqual(result['results'][0]['desc'], 'Bangs01_test')
        self.assertEqual(result['results'][1]['desc'], 'Eyes02_test')
        self.assertTrue(self._isInGroupF(c1, scene1['group']))
        self.assertTrue(self._isInGroupF(c2, scene2['group']))
        for scene, shape in ((scene1, s1), (scene2, s2)):
            conns = cmds.listConnections(
                scene['chain']['curve_to_spline'] + '.inputCurves[0]',
                p=True, s=True, d=False) or []
            self.assertTrue(any(
                x.startswith(shape.split('|')[-1] + '.worldSpace')
                for x in conns), conns)
        cmds.undo()
        self.assertFalse(self._isInGroupF(c1, scene1['group']))
        self.assertFalse(self._isInGroupF(c2, scene2['group']))

    def test_multi_existing_guide_moves_mask_and_shares_one_undo(self):
        # 既有 guide：先建立曲線並接上 inputCurves[0]，再用 baseline 舊 root
        group = cmds.group(em=True, name='XGEN_Bangs01_guides_grp')
        cmds.createNode('transform', name='Bangs01_test')
        mask_path = writeBlankPngF(
            os.path.join(self.tmp, 'Bangs01_test_densityMask.png'))
        curve, shape = makeGuideCurveF(
            'XG_Bangs01_guide_existing', parent_group=group,
            points=[(0.0, 10.3, 0.0), (0.0, 9.9, 0.0), (0.4, 9.7, 0.0),
                    (0.8, 9.5, 0.0), (1.2, 9.3, 0.0)])
        buildDescChainF('Bangs01_test', mask_path=mask_path,
                        curve_shape=shape, connect_curve=True)
        key = xgf.thMakeBaselineKeyF('XGEN_Bangs01_guides_grp', curve)
        base_data = {'version': 1, 'roots': {key: [0.0, 10.3, 0.0]}}
        before = readCurvePointsF(shape)
        cmds.select(curve, replace=True)
        result = xgf.thFixSelectedCurvesF(
            base_data=base_data, xgen_dir=self.tmp, preview=False,
            verbose=False)
        self.assertEqual(result['status'], 'ok', result)
        self.assertFalse(result['results'][0]['is_new_guide'])
        self.assertTrue(result['results'][0]['mask']['changed'])
        self.assertIn(key, base_data['roots'])
        self.assertNotEqual(base_data['roots'][key], [0.0, 10.3, 0.0])
        cmds.undo()
        restored = readCurvePointsF(shape)
        for got, want in zip(restored, before):
            for axis in range(3):
                self.assertAlmostEqual(got[axis], want[axis], places=5)


# ---------------------------------------------------------------- UI 契約

def _qtWidgetsF():
    try:
        from PySide6 import QtWidgets
    except ImportError:
        try:
            from PySide2 import QtWidgets
        except ImportError:
            return None
    return QtWidgets


def _widgetAppF():
    QtWidgets = _qtWidgetsF()
    if QtWidgets is None:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return None
    return app


class XGenGuideFixUiTest(unittest.TestCase):

    ROW_COUNT = 4

    @classmethod
    def setUpClass(cls):
        cls.skipReason = None
        cls.app = _widgetAppF()
        cls.window = None
        cls.parent = None
        if cls.app is None:
            cls.skipReason = (
                '這個環境沒有可建 QWidget 的 QApplication（mayapy 只有 '
                'QGuiApplication）；UI 契約要 Maya GUI 或 offscreen Qt '
                '（QT_QPA_PLATFORM=offscreen 且 QApplication 先於 standalone 建立）')
            return
        cls.QtWidgets = _qtWidgetsF()
        cls.QtCore = __import__(
            'PySide6' if cls.QtWidgets.__name__.startswith('PySide6')
            else 'PySide2', fromlist=['QtCore']).QtCore
        import thRigToolsFiles.thXGenGuideFixUI as ui
        from thRigToolsFiles.rig.ui.widgets import (
            ThUiConfig, ThUiFieldLabel, ThUiFormLayout, ThUiOther,
            ThUiSeparationLine, ThUiToolBox)
        cls.ui = ui
        cls.ThUiConfig = ThUiConfig
        cls.ThUiFieldLabel = ThUiFieldLabel
        cls.ThUiFormLayout = ThUiFormLayout
        cls.ThUiOther = ThUiOther
        cls.ThUiSeparationLine = ThUiSeparationLine
        cls.ThUiToolBox = ThUiToolBox
        cls.parent = cls.QtWidgets.QMainWindow()
        cls.window = ui.thShowXGenGuideFixWindowF(cls.parent)
        cls.box = cls.window.toolBox
        cls._settleF()

    @classmethod
    def tearDownClass(cls):
        if cls.window is None:
            return
        cls.ui.thCloseXGenGuideFixWindowF()
        cls.app.processEvents()
        if cls.parent is not None:
            cls.parent.deleteLater()

    @classmethod
    def _settleF(cls):
        for _ in range(3):
            cls.app.processEvents()

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)
        self._langBackup = self._currentLanguage()

    def tearDown(self):
        if self.skipReason is None:
            try:
                self._setLanguageF(self._langBackup)
            except Exception:
                pass

    @classmethod
    def _currentLanguage(cls):
        try:
            from thRigToolsFiles.i18n import ThI18n
            return ThI18n.instance().language()
        except Exception:
            return None

    @classmethod
    def _setLanguageF(cls, lang):
        if not lang:
            return
        from thRigToolsFiles.i18n import ThI18n
        ThI18n.instance().setLanguage(lang, persist=False)
        cls._settleF()

    # ------------------------------------------------------------ 契約

    def test_public_names_and_framework_base(self):
        ui = self.ui
        self.assertEqual(set(ui.__all__), {
            'ThUiToolBoxXGenGuideFix',
            'thShowXGenGuideFixWindowF',
            'thCloseXGenGuideFixWindowF',
        })
        self.assertTrue(issubclass(ui.ThUiToolBoxXGenGuideFix, self.ThUiToolBox))
        self.assertIs(self.window.toolBox.__class__, ui.ThUiToolBoxXGenGuideFix)
        self.assertIsInstance(self.window, self.ThUiOther)
        self.assertEqual(self.window.windowTitle(),
                         'XGen Guide Fix v%s' % xgf.__version__)
        self.assertTrue(hasattr(self.box, '_runF'))
        self.assertTrue(hasattr(self.box, '_resetF'))

    def test_window_is_full_ui_other_with_visible_title_bar(self):
        window = self.window
        box = self.box
        self._setLanguageF('zh_TW')
        self._settleF()
        self.assertTrue(window.isWindow(), '獨立視窗必須是頂層視窗')
        self.assertTrue(window.isVisible())
        # top title bar（黑色「XGen Guide 校正」）必須可見，不是只有內容 widget
        self.assertTrue(box.topBotton.isVisible(), 'top title bar 不可被隱藏')
        self.assertEqual(box.topBotton.text(), 'XGen Guide 校正')
        self.assertGreater(box.topBotton.height(), 0)
        self.assertTrue(box.widget.isVisible(), '內容區必須展開')
        self.assertTrue(box.check)
        for button in (box.topBotton.copyWidgetButton,
                       box.topBotton.help, box.topBotton.demo):
            self.assertFalse(button.isVisible(), '+／...／? 在獨立視窗應隱藏')
        self.assertIs(box.helpLabel.parentWidget(), box.widget)
        self.assertTrue(box.helpLabel.isVisible())
        self.assertEqual(window.doWidth, 380)
        self.assertEqual(
            window.width(), int(self.ThUiConfig.pxF(380)),
            '獨立視窗寬度應是設定的 380 px 版面寬')
        self.assertIsInstance(window, self.ThUiOther)
        from thRigToolsFiles.rig.ui.widgets import ThUiScrollAreaWithAnimation
        scrollAreas = window.findChildren(ThUiScrollAreaWithAnimation)
        self.assertEqual(len(scrollAreas), 1,
                         '獨立視窗要跟主工具「+」一樣包在 ThUiScrollAreaWithAnimation')
        self.assertEqual(scrollAreas[0].verticalScrollBarPolicy(),
                         self.QtCore.Qt.ScrollBarAlwaysOn,
                         '垂直滾動條必須 AlwaysOn')

    def test_embedded_toolbox_keeps_collapsed_default(self):
        parent = self.QtWidgets.QWidget()
        layout = self.QtWidgets.QVBoxLayout()
        parent.setLayout(layout)
        embedded = self.ui.ThUiToolBoxXGenGuideFix(layout, False)
        parent.show()
        self._settleF()
        self.assertTrue(embedded.topBotton.isVisible())
        self.assertEqual(embedded.topBotton.text(), 'XGen Guide 校正')
        self.assertFalse(embedded.check)
        self.assertFalse(embedded.widget.isVisible(),
                         '主工具嵌入預設維持收合，不影響既有行為')
        parent.close()
        embedded.close()
        parent.deleteLater()
        self._settleF()

    def test_form_layout_labels_fields_and_defaults(self):
        box = self.box
        self.assertIsInstance(box.formLayout, self.ThUiFormLayout)
        self.assertEqual(box.formLayout.rowCount(), self.ROW_COUNT)
        group = box.formLayout.parentWidget()
        self.assertIsInstance(group, self.QtWidgets.QGroupBox)
        self.assertIs(group, box.optionsSection)
        self.assertEqual(group.title(), '校正選項')
        rows = []
        for index in range(box.formLayout.rowCount()):
            label = box.formLayout.itemAt(
                index, self.QtWidgets.QFormLayout.LabelRole).widget()
            cell = box.formLayout.itemAt(
                index, self.QtWidgets.QFormLayout.FieldRole).geometry()
            rows.append((label, cell))
        self.assertEqual(len(rows), self.ROW_COUNT)
        rights = {label.x() + label.width() for label, _cell in rows}
        self.assertEqual(len(rights), 1, '表單標籤冒號線應對齊')
        cells = [cell for _label, cell in rows]
        self.assertEqual(len({(c.x(), c.width(), c.height()) for c in cells}), 1)

        self.assertEqual(box.scalpEdit.text(), xgf.DEFAULT_SCALP_SHAPE)
        self.assertAlmostEqual(box.rootClearanceSpin.value(),
                               xgf.ROOT_CLEARANCE, places=3)
        self.assertAlmostEqual(box.curveClearanceSpin.value(),
                               xgf.CURVE_CLEARANCE, places=3)
        self.assertAlmostEqual(box.maskRadiusSpin.value(),
                               xgf.MASK_ROOT_RADIUS, places=2)
        self.assertEqual(box.xgenDirEdit.text(), '')
        self.assertTrue(box.xgenDirEdit.placeholderText())

        field_labels = box.findChildren(self.ThUiFieldLabel)
        self.assertEqual(len(field_labels), 1)
        self.assertIs(field_labels[0], box.xgenDirLabel)
        widths = {label.width() for label in field_labels}
        self.assertEqual(len(widths), 1)
        self.assertGreaterEqual(field_labels[0].width(),
                                self.ThUiConfig.fieldLabelWidth)
        self.assertTrue(box.xgenDirLabel.text().endswith(':'))

    def test_section_separator_buttons_and_no_status_widgets(self):
        box = self.box
        group = box.optionsSection
        self.assertIsInstance(group, self.QtWidgets.QGroupBox)
        self.assertIs(box.optionsSeparator.parentWidget(), group)
        self.assertIsInstance(box.optionsSeparator, self.ThUiSeparationLine)
        self.assertEqual(box.optionsSeparator.frameShape(),
                         self.QtWidgets.QFrame.HLine)
        buttons = (box.runButton, box.resetButton)
        for button, text in zip(buttons, ('校正並同步髮絲', '重置')):
            self.assertEqual(button.text(), text)
            self.assertTrue(group.isAncestorOf(button))
            self.assertTrue(button.isVisible())
        self.assertGreaterEqual(box.resetButton.width(),
                                self.ThUiConfig.pxF(48))
        self.assertGreater(box.runButton.width(), box.resetButton.width())
        sep_pos = box.optionsSeparator.mapTo(
            group, box.optionsSeparator.rect().topLeft()).y()
        button_pos = box.runButton.mapTo(
            group, box.runButton.rect().topLeft()).y()
        dir_bottom = box.xgenDirEdit.mapTo(
            group, box.xgenDirEdit.rect().bottomLeft()).y()
        self.assertGreater(sep_pos, dir_bottom)
        self.assertLess(sep_pos, button_pos)
        # 一次性工具不建立狀態列／結果框
        self.assertEqual(box.findChildren(self.QtWidgets.QPlainTextEdit), [])
        self.assertEqual(box.findChildren(self.QtWidgets.QTextEdit), [])
        # help 說明文字在框外
        self.assertIs(box.helpLabel.parentWidget(), box.widget)
        self.assertIsNot(box.helpLabel.parentWidget(), group)
        self.assertTrue(box.isAncestorOf(box.helpLabel))

    def test_source_has_no_local_framework_copies_or_hardcoded_cjk(self):
        ui_path = os.path.join(
            TH_TOOLS_DIR, 'thRigToolsFiles', 'thXGenGuideFixUI.py')
        with open(ui_path, encoding='utf-8') as handle:
            source = handle.read()
        self.assertNotIn('class _ThUi', source)
        self.assertNotIn('setStyleSheet', source)
        self.assertNotIn('QGroupBox(', source)
        self.assertNotIn('QFormLayout(', source)
        self.assertNotIn('ThGetSysMessageF', source)
        tree = ast.parse(source)
        allowed = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Constant):
                        allowed.add(id(sub))
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
                if node.body:
                    first = node.body[0]
                    if (isinstance(first, ast.Expr)
                            and isinstance(first.value, ast.Constant)
                            and isinstance(first.value.value, str)):
                        allowed.add(id(first.value))
        bad = [node.value for node in ast.walk(tree)
               if isinstance(node, ast.Constant)
               and isinstance(node.value, str)
               and id(node) not in allowed
               and any('\u4e00' <= c <= '\u9fff' for c in node.value)]
        self.assertEqual(bad, [])

    # ------------------------------------------------------------ 操作與視窗

    def test_reset_restores_defaults_and_prints(self):
        box = self.box
        box.scalpEdit.setText('customScalpShape')
        box.rootClearanceSpin.setValue(0.5)
        box.curveClearanceSpin.setValue(0.4)
        box.maskRadiusSpin.setValue(2.0)
        box.xgenDirEdit.setText('C:/tmp/xgen')
        output = io.StringIO()
        with redirect_stdout(output):
            box._resetF()
        self.assertEqual(box.scalpEdit.text(), xgf.DEFAULT_SCALP_SHAPE)
        self.assertAlmostEqual(box.rootClearanceSpin.value(),
                               xgf.ROOT_CLEARANCE, places=3)
        self.assertAlmostEqual(box.curveClearanceSpin.value(),
                               xgf.CURVE_CLEARANCE, places=3)
        self.assertAlmostEqual(box.maskRadiusSpin.value(),
                               xgf.MASK_ROOT_RADIUS, places=2)
        self.assertEqual(box.xgenDirEdit.text(), '')
        self.assertIn(self.ui.TOOL_LOG_PREFIX, output.getvalue())
        self.assertIn('已重置選項', output.getvalue())

    def test_run_with_empty_selection_prints_prefixed_feedback(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        output = io.StringIO()
        with redirect_stdout(output):
            self.box._runF()
        text = output.getvalue()
        self.assertIn(self.ui.TOOL_LOG_PREFIX, text)
        self.assertIn('請先選取', text)
        self.assertIn('NURBS', text)

    def test_run_forwards_panel_values_and_prints_report(self):
        cmds.select(clear=True)
        box = self.box
        box.scalpEdit.setText('MyScalpShape')
        box.rootClearanceSpin.setValue(0.12)
        box.curveClearanceSpin.setValue(0.34)
        box.maskRadiusSpin.setValue(2.5)
        box.xgenDirEdit.setText('C:/tmp/xgen_dir')
        fake_result = {'status': 'ok', 'ok': True,
                       'report': 'line one\nline two'}
        output = io.StringIO()
        with mock.patch.object(self.ui.xg, 'thFixSelectedCurveF',
                               return_value=fake_result) as mocked:
            with redirect_stdout(output):
                box._runF()
        kwargs = mocked.call_args.kwargs
        self.assertEqual(kwargs['scalp_shape'], 'MyScalpShape')
        self.assertAlmostEqual(kwargs['root_clearance'], 0.12)
        self.assertAlmostEqual(kwargs['curve_clearance'], 0.34)
        self.assertAlmostEqual(kwargs['mask_root_radius'], 2.5)
        self.assertEqual(kwargs['xgen_dir'], 'C:/tmp/xgen_dir')
        self.assertFalse(kwargs['verbose'])
        lines = output.getvalue().splitlines()
        self.assertEqual(lines, [self.ui.TOOL_LOG_PREFIX + ' line one',
                                 self.ui.TOOL_LOG_PREFIX + ' line two'])

    def test_run_exception_prints_failure_with_prefix(self):
        cmds.select(clear=True)
        output = io.StringIO()
        with mock.patch.object(self.ui.xg, 'thFixSelectedCurveF',
                               side_effect=RuntimeError('boom')):
            with redirect_stdout(output):
                self.box._runF()
        self.assertIn(self.ui.TOOL_LOG_PREFIX, output.getvalue())
        self.assertIn('boom', output.getvalue())

    def test_run_non_dict_or_none_result_prints_prefixed_failure_without_error(self):
        cmds.select(clear=True)
        for bad in (None, 'unexpected'):
            with self.subTest(result=bad):
                output = io.StringIO()
                with mock.patch.object(
                        self.ui.xg, 'thFixSelectedCurveF',
                        return_value=bad):
                    with redirect_stdout(output):
                        self.box._runF()
                text = output.getvalue()
                self.assertIn(self.ui.TOOL_LOG_PREFIX, text)
                self.assertTrue(text.strip(), '非 dict 回傳也要印可讀訊息')

    def test_run_single_curve_keeps_single_api(self):
        cmds.select(clear=True)
        box = self.box
        fake_result = {'status': 'ok', 'ok': True, 'report': 'single report'}
        output = io.StringIO()
        with mock.patch.object(
                self.ui.xg, 'thResolveSelectedCurvesF',
                return_value={'curves': [{'tr': '|a'}]}), \
             mock.patch.object(self.ui.xg, 'thFixSelectedCurveF',
                               return_value=fake_result) as single, \
             mock.patch.object(self.ui.xg, 'thFixSelectedCurvesF') as multi:
            with redirect_stdout(output):
                box._runF()
        self.assertEqual(single.call_count, 1)
        multi.assert_not_called()
        self.assertEqual(
            output.getvalue().splitlines(),
            [self.ui.TOOL_LOG_PREFIX + ' single report'])

    def test_run_multiple_curves_uses_multi_api_and_prints_summary(self):
        box = self.box
        box.scalpEdit.setText('MyScalpShape')
        box.rootClearanceSpin.setValue(0.2)
        box.curveClearanceSpin.setValue(0.3)
        box.maskRadiusSpin.setValue(1.5)
        box.xgenDirEdit.setText('C:/tmp/xgen_dir')
        fake_result = {'status': 'partial', 'ok': False,
                       'report': 'curve one\ncurve two\nsummary'}
        output = io.StringIO()
        with mock.patch.object(
                self.ui.xg, 'thResolveSelectedCurvesF',
                return_value={'curves': [{'tr': '|a'}, {'tr': '|b'}]}), \
             mock.patch.object(self.ui.xg, 'thFixSelectedCurvesF',
                               return_value=fake_result) as multi, \
             mock.patch.object(self.ui.xg, 'thFixSelectedCurveF') as single:
            with redirect_stdout(output):
                box._runF()
        self.assertEqual(multi.call_count, 1)
        single.assert_not_called()
        kwargs = multi.call_args.kwargs
        self.assertEqual(kwargs['scalp_shape'], 'MyScalpShape')
        self.assertAlmostEqual(kwargs['root_clearance'], 0.2)
        self.assertAlmostEqual(kwargs['curve_clearance'], 0.3)
        self.assertAlmostEqual(kwargs['mask_root_radius'], 1.5)
        self.assertEqual(kwargs['xgen_dir'], 'C:/tmp/xgen_dir')
        self.assertFalse(kwargs['verbose'])
        self.assertEqual(
            output.getvalue().splitlines(),
            [self.ui.TOOL_LOG_PREFIX + ' curve one',
             self.ui.TOOL_LOG_PREFIX + ' curve two',
             self.ui.TOOL_LOG_PREFIX + ' summary'])

    def test_window_reuse_close_and_embedded_not_closed(self):
        ui = self.ui
        parent = self.QtWidgets.QWidget()
        layout = self.QtWidgets.QVBoxLayout()
        parent.setLayout(layout)
        embedded = ui.ThUiToolBoxXGenGuideFix(layout, True)
        parent.show()
        self._settleF()
        first = ui.thShowXGenGuideFixWindowF(parent)
        self._settleF()
        second = ui.thShowXGenGuideFixWindowF(parent)
        self.assertIs(first, second, '同版本重開應重用同一扇視窗')
        self.assertTrue(embedded.isVisible())
        ui.thCloseXGenGuideFixWindowF()
        self._settleF()
        self.assertTrue(embedded.isVisible(), '關獨立視窗不可關掉內嵌實例')
        third = ui.thShowXGenGuideFixWindowF(parent)
        self._settleF()
        self.assertIsNot(first, third, '關閉後再開應重建新視窗')
        # 版本不同 → 重建
        with mock.patch.object(ui.xg, '__version__', '9.9.9'):
            fourth = ui.thShowXGenGuideFixWindowF(parent)
            self._settleF()
        self.assertIsNot(third, fourth)
        self.assertIn('v9.9.9', fourth.windowTitle())
        ui.thCloseXGenGuideFixWindowF()
        self._settleF()
        parent.close()
        embedded.close()
        parent.deleteLater()
        self._settleF()

    def test_live_language_switch_updates_widgets(self):
        box = self.box
        self._setLanguageF('zh_TW')
        self.assertEqual(box.optionsSection.title(), '校正選項')
        self.assertEqual(box.runButton.text(), '校正並同步髮絲')
        self._setLanguageF('en')
        self.assertEqual(box.optionsSection.title(), 'Correction Options')
        self.assertEqual(box.runButton.text(), 'Fix and Sync Hair')
        self.assertTrue(box.xgenDirLabel.text().endswith(':'))
        self._setLanguageF('zh_CN')
        self.assertEqual(box.optionsSection.title(), '校正选项')
        self.assertEqual(box.runButton.text(), '校正并同步发丝')
        self._setLanguageF('zh_TW')
        self.assertEqual(box.optionsSection.title(), '校正選項')

    def test_window_content_fits_at_default_width(self):
        window = self.window
        self._settleF()
        self.assertGreater(window.width(), 0)
        bottom = self.box.helpLabel.mapTo(
            window, self.box.helpLabel.rect().bottomLeft()).y()
        self.assertLessEqual(bottom, window.height() + 1,
                             '說明文字不可被視窗底邊切掉')
        helper = self.box.helpLabel
        need = helper.heightForWidth(max(helper.width(), 1))
        if need > 0:
            self.assertGreaterEqual(
                helper.height(), need - 2,
                '說明文字高度 %d 小於換行所需 %d' % (helper.height(), need))


class XGenGuideFixDirectRunUiTest(unittest.TestCase):
    """thDevRunUiF（direct-run 尾端）開的是完整 ThUiOther 視窗，不是只有內容。"""

    @classmethod
    def setUpClass(cls):
        cls.skipReason = None
        cls.app = _widgetAppF()
        if cls.app is None:
            cls.skipReason = '這個環境沒有可建 QWidget 的 QApplication'
            return
        cls.QtWidgets = _qtWidgetsF()
        from thRigToolsFiles.rig.ui.widgets import ThUiConfig, ThUiOther
        cls.ThUiConfig = ThUiConfig
        cls.ThUiOther = ThUiOther
        cls.parent = cls.QtWidgets.QMainWindow()
        cls.window = None

    @classmethod
    def tearDownClass(cls):
        if cls.skipReason is None and cls.parent is not None:
            cls.parent.close()
            cls.parent.deleteLater()

    @classmethod
    def _settleF(cls):
        for _ in range(3):
            cls.app.processEvents()

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)

    def test_direct_run_dev_runner_opens_full_ui_other_window(self):
        from dev.thDevInstall import thDevRunUiF
        import thRigToolsFiles.thXGenGuideFixUI as ui
        from thRigToolsFiles.rig.ui import widgets as widgets_mod
        parent = self.parent
        # 先開一扇舊同標題視窗，direct-run 應先關舊再開新的完整視窗
        old = ui.thShowXGenGuideFixWindowF(parent)
        oldTitle = old.windowTitle()
        self._settleF()
        # offscreen mayapy 沒有 Maya 主視窗可包；提供測試 parent 當 ThUiOther 父級
        with mock.patch.object(
                widgets_mod, 'thGetParentMainWindowF', return_value=parent):
            result = thDevRunUiF(
                'thXGenGuideFix', 'thShowXGenGuideFixWindowF')
        self._settleF()
        self.addCleanup(self._settleF)
        self.assertEqual(result['status'], 'ok')
        self.assertIn(oldTitle, result['closed'])
        window = result['window']
        self.assertIsInstance(window, self.ThUiOther)
        self.assertTrue(window.isWindow())
        self.assertTrue(window.isVisible())
        box = window.toolBox
        self.assertEqual(box.__class__.__name__, 'ThUiToolBoxXGenGuideFix')
        self.assertTrue(box.topBotton.isVisible(),
                        'direct-run 視窗必須保留 top title bar')
        self.assertEqual(box.topBotton.text(), 'XGen Guide 校正')
        self.assertGreater(box.topBotton.height(), 0)
        self.assertTrue(box.check)
        self.assertTrue(box.widget.isVisible())
        self.assertTrue(box.helpLabel.isVisible())
        self.assertEqual(window.doWidth, 380)
        self.assertEqual(window.width(), int(self.ThUiConfig.pxF(380)))
        self.assertIn('v', window.windowTitle())
        window.close()
        window.deleteLater()
        self._settleF()



if __name__ == '__main__':
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        _QtWidgets = _qtWidgetsF()
        if _QtWidgets is not None and _QtWidgets.QApplication.instance() is None:
            _app = _QtWidgets.QApplication([])
    except Exception:
        pass
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
