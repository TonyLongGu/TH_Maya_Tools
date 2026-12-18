# -*- coding:utf-8 -*-
r"""CV 點平滑（thCurveCVSmooth）的行為與 UI 契約測試。

核心測試只用測試自己建立的曲線與獨立寫的參考 Laplacian 公式，不重用被測
模組的內部函式；涵蓋 S 形曲線、多曲線混合選取、重複累積、不同 λ、端點保護
開關、undo chunk、選取保留、degree／knots／CV 數／歷史／連線不變與無效選取。

UI 測試需要能建 QWidget 的 QApplication：Maya GUI 直接跑，或 mayapy 用
offscreen Qt（QApplication 要在 maya.standalone.initialize 之前建立）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_curve_cv_smooth.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，UI 這組會 skip。
"""

import ast
import io
import math
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest import mock

import maya.api.OpenMaya as om
import maya.cmds as cmds

TH_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import thRigToolsFiles.thCurveCVSmooth as cvs  # noqa: E402


# ---------------------------------------------------------------- 測試場景

def buildCurveF(name, points, degree=3):
    """建立 NURBS 曲線，回傳 (transform, shape 完整路徑)。"""
    curve = cmds.curve(name=name, degree=degree, point=points)
    shape = cmds.listRelatives(
        curve, shapes=True, type='nurbsCurve', fullPath=True)[0]
    return curve, shape


def buildSCurveF(name, offsetX=0.0):
    """12 CV、degree 3 的 S 形曲線（與主人手動驗證的形狀同類型）。"""
    raw = [
        (0.0, 0.0, 0.0), (0.2, 0.2, 0.05), (0.9, 0.5, 0.10),
        (1.6, 1.3, 0.05), (1.9, 2.1, -0.05), (1.6, 2.9, -0.10),
        (0.9, 3.7, -0.05), (0.2, 4.4, 0.05), (-0.2, 5.1, 0.10),
        (0.2, 5.8, 0.05), (0.9, 6.4, 0.0), (1.4, 7.0, 0.0),
    ]
    return buildCurveF(name, [(x + offsetX, y, z) for x, y, z in raw])


def readCurvePointsF(shape):
    count = len(cmds.ls(shape + '.cv[*]', flatten=True) or [])
    points = []
    for index in range(count):
        pos = cmds.pointPosition('%s.cv[%d]' % (shape, index), world=True)
        points.append([float(pos[0]), float(pos[1]), float(pos[2])])
    return points


def readCurveKnotsF(shape):
    selection = om.MSelectionList()
    selection.add(shape)
    fn = om.MFnNurbsCurve(selection.getDagPath(0))
    return [float(k) for k in fn.knots()]


def referenceStepF(points, selected, lam, protect_endpoints=True):
    """獨立參考實作：同步 Laplacian，只動 selected、可選端點保護。"""
    count = len(points)
    out = [[float(c) for c in point] for point in points]
    targets = sorted(set(selected))
    for index in targets:
        if index < 0 or index >= count:
            continue
        if protect_endpoints and count > 1 and index in (0, count - 1):
            continue
        neighbors = [i for i in (index - 1, index + 1) if 0 <= i < count]
        if not neighbors:
            continue
        current = points[index]
        for axis in range(3):
            total = sum(points[n][axis] for n in neighbors)
            total += current[axis] * (2 - len(neighbors))
            delta = lam / 2.0 * (total - 2.0 * current[axis])
            out[index][axis] = current[axis] + delta
    return out


def assertPointsMatchF(testCase, actual, expected, places=5, msg=''):
    testCase.assertEqual(len(actual), len(expected), msg)
    for index, (got, want) in enumerate(zip(actual, expected)):
        for axis in range(3):
            testCase.assertAlmostEqual(
                got[axis], want[axis], places=places,
                msg='%s cv[%d] axis %d: %r != %r' % (msg, index, axis, got, want))


def maxPointDeltaF(before, after):
    worst = 0.0
    for old, new in zip(before, after):
        distance = math.sqrt(sum((new[a] - old[a]) ** 2 for a in range(3)))
        worst = max(worst, distance)
    return worst


def changedIndicesF(before, after, epsilon=1e-7):
    changed = []
    for index, (old, new) in enumerate(zip(before, after)):
        if any(abs(new[a] - old[a]) > epsilon for a in range(3)):
            changed.append(index)
    return changed


class CurveCVSmoothCoreTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)

    # ------------------------------------------------------------ 主要公式

    def test_reference_s_curve_cv1_to_5_matches_laplacian(self):
        """Maya 介面 CV 1–5（Python cv[0:4]）λ=0.5：公式一致、cv1／cv6 不動。"""
        curve, shape = buildSCurveF('XG_Back02_guide_53')
        before = readCurvePointsF(shape)
        # Maya 的 CV 編號是 1 起算：cv1–cv5 = Python cv[0:4]
        cmds.select(curve + '.cv[0:4]', replace=True)
        selectedBefore = sorted(cmds.ls(selection=True, flatten=True) or [])

        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=True, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['curves'], 1)
        self.assertEqual(stats['moved_cvs'], 4)
        self.assertEqual(stats['protected_cvs'], 1)
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, [0, 1, 2, 3, 4], 0.5, True)
        assertPointsMatchF(self, after, expected, msg='cv1-5')
        # 根端 cv1 (=cv[0]) 與未選的邊界 cv6 (=cv[5]) 不動；cv2–cv5 有動
        assertPointsMatchF(self, [after[0]], [before[0]], msg='root held')
        assertPointsMatchF(self, [after[5]], [before[5]], msg='boundary held')
        self.assertEqual(changedIndicesF(before, after), [1, 2, 3, 4])
        self.assertAlmostEqual(
            stats['max_displacement'],
            maxPointDeltaF(before, after), places=5)
        self.assertEqual(sorted(cmds.ls(selection=True, flatten=True) or []),
                         selectedBefore, 'CV 選取狀態應保留')

    def test_literal_python_range_cv1_to_5_matches_formula(self):
        """Python 字面 cv[1:5]（索引 1–5）：索引 0 與 6 邊界不動，1–5 全移動。"""
        curve, shape = buildSCurveF('literal_range_curve')
        before = readCurvePointsF(shape)
        cmds.select(shape + '.cv[1:5]', replace=True)

        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=True, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['moved_cvs'], 5)
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, [1, 2, 3, 4, 5], 0.5, True)
        assertPointsMatchF(self, after, expected, msg='literal cv[1:5]')
        self.assertEqual(changedIndicesF(before, after), [1, 2, 3, 4, 5])
        assertPointsMatchF(self, [after[0]], [before[0]], msg='cv[0] fixed')
        assertPointsMatchF(self, [after[6]], [before[6]], msg='cv[6] fixed')

    def test_repeated_smoothing_accumulates_and_trends_smoother(self):
        """重複按 4 次：每次都跟前一次套公式一致，越跑越平滑。"""
        curve, shape = buildSCurveF('repeat_curve')
        initial = readCurvePointsF(shape)
        cmds.select(curve + '.cv[0:4]', replace=True)

        expected = [list(p) for p in initial]
        previous = initial
        stepMaxes = []
        for _step in range(4):
            stats = cvs.thSmoothSelectedCurveCVsF(
                lam=0.5, protect_endpoints=True, verbose=False)
            self.assertEqual(stats['status'], 'ok')
            expected = referenceStepF(expected, [0, 1, 2, 3, 4], 0.5, True)
            after = readCurvePointsF(shape)
            assertPointsMatchF(self, after, expected, msg='step')
            stepMaxes.append(stats['max_displacement'])
            previous = after

        # 二次差分能量（彎曲程度）下降、前後未選 CV 完全不動
        def bendingEnergyF(points, indices):
            total = 0.0
            for index in indices:
                for axis in range(3):
                    second = (points[index - 1][axis]
                              - 2.0 * points[index][axis]
                              + points[index + 1][axis])
                    total += second * second
            return total

        self.assertLess(bendingEnergyF(previous, [1, 2, 3, 4]),
                        bendingEnergyF(initial, [1, 2, 3, 4]))
        self.assertGreater(stepMaxes[0], 0.0)
        self.assertLess(stepMaxes[3], stepMaxes[0],
                        '重複平滑應該逐步變平、每步位移遞減')
        assertPointsMatchF(self, [previous[0]], [initial[0]], msg='root')
        assertPointsMatchF(self, [previous[5]], [initial[5]], msg='boundary')

    def test_lambda_changes_strength_as_expected(self):
        """不同 λ：一步位移與 λ 成正比，各自與參考公式一致。"""
        curveA, shapeA = buildSCurveF('lambda_low')
        curveB, shapeB = buildSCurveF('lambda_high', offsetX=10.0)
        beforeA = readCurvePointsF(shapeA)
        beforeB = readCurvePointsF(shapeB)

        cmds.select(curveA + '.cv[0:4]', replace=True)
        low = cvs.thSmoothSelectedCurveCVsF(lam=0.2, verbose=False)
        cmds.select(curveB + '.cv[0:4]', replace=True)
        high = cvs.thSmoothSelectedCurveCVsF(lam=0.6, verbose=False)

        afterA = readCurvePointsF(shapeA)
        afterB = readCurvePointsF(shapeB)
        assertPointsMatchF(
            self, afterA,
            referenceStepF(beforeA, [0, 1, 2, 3, 4], 0.2, True), msg='lam .2')
        assertPointsMatchF(
            self, afterB,
            referenceStepF(beforeB, [0, 1, 2, 3, 4], 0.6, True), msg='lam .6')
        self.assertAlmostEqual(low['lam'], 0.2)
        self.assertAlmostEqual(high['lam'], 0.6)
        self.assertLess(low['max_displacement'], high['max_displacement'])
        self.assertAlmostEqual(
            high['max_displacement'] / low['max_displacement'], 3.0, places=3)

    def test_pure_math_step_endpoint_rule_when_protection_off(self):
        """純數學：關閉端點保護時端點用單一鄰居、與內部同一個 λ/2 權重。"""
        points = [(0.0, 0.0, 0.0), (1.0, 2.0, 0.0), (4.0, 0.0, 1.0)]
        newPoints, moved, candidates, maxDisp = cvs.thComputeSmoothStepF(
            points, [0, 1, 2], lam=0.5, protect_endpoints=False)
        self.assertEqual(candidates, [0, 1, 2])
        self.assertEqual(moved, [0, 1, 2])
        # 端點 0：p0 + 0.25 * (p1 - p0)
        self.assertAlmostEqual(newPoints[0][0], 0.25)
        self.assertAlmostEqual(newPoints[0][1], 0.5)
        # 內部 1：p1 + 0.25 * (p0 + p2 - 2*p1)
        self.assertAlmostEqual(newPoints[1][0], 1.0 + 0.25 * (0 + 4 - 2))
        self.assertAlmostEqual(newPoints[1][1], 2.0 + 0.25 * (0 + 0 - 4))
        # 端點 2：p2 + 0.25 * (p1 - p2)
        self.assertAlmostEqual(newPoints[2][0], 4.0 + 0.25 * (1 - 4))
        self.assertAlmostEqual(newPoints[2][1], 0.0 + 0.25 * (2 - 0))
        self.assertGreater(maxDisp, 0.0)

    # ------------------------------------------------------------ 多曲線

    def test_multiple_curves_mixed_selection_are_independent(self):
        """多條曲線＋非曲線混合選取：各自獨立平滑、未選曲線不動、選取保留。"""
        curveA, shapeA = buildSCurveF('multi_A')
        curveB, shapeB = buildSCurveF('multi_B', offsetX=20.0)
        _curveC, shapeC = buildSCurveF('multi_untouched', offsetX=40.0)
        cube = cmds.polyCube(name='multi_cube')[0]
        beforeA = readCurvePointsF(shapeA)
        beforeB = readCurvePointsF(shapeB)
        beforeC = readCurvePointsF(shapeC)

        cmds.select([cube, curveA + '.cv[0:4]', curveB + '.cv[2:6]'],
                    replace=True)
        selectedBefore = sorted(cmds.ls(selection=True, flatten=True) or [])
        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.4, protect_endpoints=True, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['curves'], 2)
        self.assertEqual(stats['selected_curves'], 2)
        afterA = readCurvePointsF(shapeA)
        afterB = readCurvePointsF(shapeB)
        afterC = readCurvePointsF(shapeC)
        assertPointsMatchF(
            self, afterA,
            referenceStepF(beforeA, [0, 1, 2, 3, 4], 0.4, True), msg='A')
        assertPointsMatchF(
            self, afterB,
            referenceStepF(beforeB, [2, 3, 4, 5, 6], 0.4, True), msg='B')
        assertPointsMatchF(self, afterC, beforeC, msg='untouched curve C')
        self.assertEqual(changedIndicesF(beforeC, afterC), [])
        self.assertEqual(
            sorted(cmds.ls(selection=True, flatten=True) or []),
            selectedBefore, '混合選取（含非曲線物件）應保留')
        self.assertTrue(cmds.objExists(cube))

    # ------------------------------------------------------------ 端點保護

    def test_endpoint_protection_on_holds_selected_root_and_tail(self):
        curve, shape = buildSCurveF('protect_on')
        before = readCurvePointsF(shape)
        cmds.select(shape + '.cv[0:11]', replace=True)

        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=True, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['protected_cvs'], 2)
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, list(range(12)), 0.5, True)
        assertPointsMatchF(self, after, expected, msg='all selected protected')
        assertPointsMatchF(self, [after[0]], [before[0]], msg='root')
        assertPointsMatchF(self, [after[11]], [before[11]], msg='tail')
        self.assertEqual(stats['moved_cvs'], 10)

    def test_endpoint_protection_off_moves_endpoints_by_one_sided_rule(self):
        curve, shape = buildSCurveF('protect_off')
        before = readCurvePointsF(shape)
        cmds.select(shape + '.cv[0:11]', replace=True)

        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=False, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['protected_cvs'], 0)
        self.assertEqual(stats['moved_cvs'], 12)
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, list(range(12)), 0.5, False)
        assertPointsMatchF(self, after, expected, msg='protect off')
        # 根端朝下一個 CV 移動，尾端朝前一個 CV 移動（λ/2 權重）
        self.assertNotEqual(after[0], before[0])
        self.assertNotEqual(after[11], before[11])
        for axis in range(3):
            self.assertAlmostEqual(
                after[0][axis],
                before[0][axis] + 0.25 * (before[1][axis] - before[0][axis]),
                places=6)
            self.assertAlmostEqual(
                after[11][axis],
                before[11][axis]
                + 0.25 * (before[10][axis] - before[11][axis]),
                places=6)

    # ------------------------------------------------------------ undo／資料不變

    def test_undo_restores_coordinates_and_preserves_curve_data(self):
        """一次 undo 還原該次座標；選取、degree、knots、CV 數、歷史、連線保留。"""
        curve = cmds.circle(name='guide_with_history', ch=True)[0]
        shape = cmds.listRelatives(
            curve, shapes=True, type='nurbsCurve', fullPath=True)[0]
        driven = cmds.createNode('transform', name='xgen_connection_target')
        cmds.connectAttr(shape + '.visibility', driven + '.visibility',
                         force=True)

        before = readCurvePointsF(shape)
        degreeBefore = cmds.getAttr(shape + '.degree')
        spansBefore = cmds.getAttr(shape + '.spans')
        knotsBefore = readCurveKnotsF(shape)
        countBefore = len(before)
        historyBefore = list(cmds.listHistory(shape) or [])
        connsBefore = sorted(
            cmds.listConnections(shape, source=False, plugs=True) or [])

        cmds.select(curve + '.cv[1:4]', replace=True)
        selectedBefore = sorted(cmds.ls(selection=True, flatten=True) or [])
        stats = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=True, verbose=False)
        self.assertEqual(stats['status'], 'ok')
        after = readCurvePointsF(shape)
        self.assertEqual(changedIndicesF(before, after), [1, 2, 3, 4])

        # 只改 CV 位置：degree、spans、knots、CV 數、歷史、輸出連線不變
        self.assertEqual(cmds.getAttr(shape + '.degree'), degreeBefore)
        self.assertEqual(cmds.getAttr(shape + '.spans'), spansBefore)
        self.assertEqual(readCurveKnotsF(shape), knotsBefore)
        self.assertEqual(len(readCurvePointsF(shape)), countBefore)
        self.assertEqual(list(cmds.listHistory(shape) or []), historyBefore)
        self.assertEqual(
            sorted(cmds.listConnections(shape, source=False, plugs=True) or []),
            connsBefore)
        self.assertTrue(cmds.isConnected(shape + '.visibility',
                                         driven + '.visibility'))
        self.assertEqual(
            sorted(cmds.ls(selection=True, flatten=True) or []),
            selectedBefore)

        cmds.undo()
        restored = readCurvePointsF(shape)
        assertPointsMatchF(self, restored, before, msg='after single undo')
        self.assertEqual(
            sorted(cmds.ls(selection=True, flatten=True) or []),
            selectedBefore, 'undo 後選取狀態仍應保留')

    def test_curve_under_moved_parent_uses_world_positions(self):
        """曲線在平移過的群組下：平滑以世界座標計算，寫回世界位置。"""
        curve, shape = buildSCurveF('local_curve')
        group = cmds.group(curve, name='offset_group')
        cmds.setAttr(group + '.translateX', 10.0)
        longCurve = cmds.ls(curve, long=True)[0]
        shape = cmds.listRelatives(
            longCurve, shapes=True, type='nurbsCurve', fullPath=True)[0]
        before = readCurvePointsF(shape)
        cmds.select(['%s.cv[0:4]' % longCurve], replace=True)

        stats = cvs.thSmoothSelectedCurveCVsF(lam=0.5, verbose=False)

        self.assertEqual(stats['status'], 'ok')
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, [0, 1, 2, 3, 4], 0.5, True)
        assertPointsMatchF(self, after, expected, msg='world space parented')

    # ------------------------------------------------------------ 無效選取／邊界

    def test_empty_selection_reports_friendly_status_without_error(self):
        out = io.StringIO()
        with redirect_stdout(out):
            stats = cvs.thSmoothSelectedCurveCVsF(verbose=True)
        self.assertEqual(stats['status'], 'no_selection')
        self.assertEqual(stats['moved_cvs'], 0)
        self.assertIn('[thCurveCVSmooth]', out.getvalue())
        self.assertIn('沒有選取', out.getvalue())

    def test_non_curve_selection_reports_no_curve_cv(self):
        cube = cmds.polyCube(name='not_curve')[0]
        cmds.select(cube, replace=True)
        before = sorted(cmds.ls(selection=True, long=True) or [])
        out = io.StringIO()
        with redirect_stdout(out):
            stats = cvs.thSmoothSelectedCurveCVsF(verbose=True)
        self.assertEqual(stats['status'], 'no_curve_cv')
        self.assertIn('沒有 NURBS 曲線的 CV', out.getvalue())
        self.assertEqual(sorted(cmds.ls(selection=True, long=True) or []),
                         before, '無效選取不應改變原本選取')

        # 整條曲線物件（不是 CV 元件）也不接受
        curve, _shape = buildSCurveF('object_only')
        cmds.select(curve, replace=True)
        stats2 = cvs.thSmoothSelectedCurveCVsF(verbose=False)
        self.assertEqual(stats2['status'], 'no_curve_cv')

    def test_single_cv_and_no_movable_are_safe(self):
        curve, shape = buildSCurveF('single_cv')
        before = readCurvePointsF(shape)

        # 單一內部 CV：正常平滑該點，不 traceback
        cmds.select(shape + '.cv[3]', replace=True)
        out = io.StringIO()
        with redirect_stdout(out):
            stats = cvs.thSmoothSelectedCurveCVsF(verbose=True)
        self.assertEqual(stats['status'], 'ok')
        self.assertEqual(stats['moved_cvs'], 1)
        self.assertIn('平滑完成', out.getvalue())
        after = readCurvePointsF(shape)
        expected = referenceStepF(before, [3], 0.5, True)
        assertPointsMatchF(self, after, expected, msg='single interior cv')
        self.assertEqual(changedIndicesF(before, after), [3])

        # 只選受保護的根端 CV：沒有可動 CV，友善訊息、不改座標
        curve2, shape2 = buildSCurveF('protected_only')
        before2 = readCurvePointsF(shape2)
        cmds.select(shape2 + '.cv[0]', replace=True)
        out2 = io.StringIO()
        with redirect_stdout(out2):
            stats2 = cvs.thSmoothSelectedCurveCVsF(
                lam=0.5, protect_endpoints=True, verbose=True)
        self.assertEqual(stats2['status'], 'no_movable')
        self.assertEqual(stats2['moved_cvs'], 0)
        self.assertIn('沒有可移動的 CV', out2.getvalue())
        assertPointsMatchF(self, readCurvePointsF(shape2), before2,
                           msg='protected only unchanged')

        # 關掉保護後，同一個端點 CV 可以動
        cmds.select(shape2 + '.cv[0]', replace=True)
        stats3 = cvs.thSmoothSelectedCurveCVsF(
            lam=0.5, protect_endpoints=False, verbose=False)
        self.assertEqual(stats3['status'], 'ok')
        self.assertEqual(stats3['moved_cvs'], 1)

    def test_verbose_print_contains_counts_displacement_and_lambda(self):
        curve, shape = buildSCurveF('verbose_curve')
        cmds.select(shape + '.cv[0:4]', replace=True)
        out = io.StringIO()
        with redirect_stdout(out):
            stats = cvs.thSmoothSelectedCurveCVsF(
                lam=0.35, protect_endpoints=True, verbose=True)
        text = out.getvalue()
        self.assertEqual(stats['status'], 'ok')
        self.assertIn('[thCurveCVSmooth]', text)
        self.assertIn('影響 1 條曲線', text)
        self.assertIn('移動 4 個 CV', text)
        self.assertIn('最大位移', text)
        self.assertIn('λ=0.35', text)
        self.assertIn('端點保護 開', text)

    def test_invalid_lambda_raises_value_error(self):
        for bad in (0.0, -0.1, 1.01, float('nan'), 'abc'):
            with self.assertRaises(ValueError):
                cvs.thSmoothSelectedCurveCVsF(lam=bad, verbose=False)
        with self.assertRaises(ValueError):
            cvs.thComputeSmoothStepF([(0, 0, 0), (1, 0, 0)], [1], lam=2.0)


# ---------------------------------------------------------------- UI 測試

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
    """回傳「可以建 QWidget」的 QApplication；沒有就回 None。"""
    QtWidgets = _qtWidgetsF()
    if QtWidgets is None:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return None
    return app


class CurveCVSmoothUiTest(unittest.TestCase):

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
        import thRigToolsFiles.thCurveCVSmoothUI as ui
        from thRigToolsFiles.rig.ui.widgets import (
            ThUiConfig, ThUiFormLayout, ThUiSeparationLine, ThUiToolBox)
        cls.ui = ui
        cls.ThUiConfig = ThUiConfig
        cls.ThUiFormLayout = ThUiFormLayout
        cls.ThUiSeparationLine = ThUiSeparationLine
        cls.ThUiToolBox = ThUiToolBox
        cls.parent = cls.QtWidgets.QMainWindow()
        cls.window = ui.thShowCurveCVSmoothWindowF(cls.parent)
        cls.box = cls.window.toolBox
        cls._settleF()

    @classmethod
    def tearDownClass(cls):
        if cls.window is None:
            return
        cls.ui.thCloseCurveCVSmoothWindowF()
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
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.box.lambdaSpin.setValue(cvs.DEFAULT_LAMBDA)
        self.box.protectCheck.setChecked(cvs.DEFAULT_PROTECT_ENDPOINTS)
        self.box._syncSliderFromSpinF()
        self._settleF()

    # ------------------------------------------------------------ 契約

    def test_public_names_and_framework_base(self):
        for name in ('ThUiToolBoxCurveCVSmooth',
                     'thShowCurveCVSmoothWindowF',
                     'thCloseCurveCVSmoothWindowF'):
            self.assertTrue(hasattr(self.ui, name), name)
            self.assertIn(name, self.ui.__all__)
        self.assertTrue(issubclass(self.ui.ThUiToolBoxCurveCVSmooth,
                                   self.ThUiToolBox))
        self.assertEqual(self.window.windowTitle(),
                         'Curve CV Smooth v%s' % cvs.__version__)

    def test_form_layout_and_defaults(self):
        self.assertIsInstance(self.box.formLayout, self.ThUiFormLayout)
        self.assertEqual(self.box.formLayout.rowCount(), 2)
        group = self.box.formLayout.parentWidget()
        self.assertIsInstance(group, self.QtWidgets.QGroupBox)
        self.assertIs(group, self.box.smoothOptionsSection)
        self.assertEqual(group.title(), '平滑選項')

        labels = []
        for index in range(2):
            item = self.box.formLayout.itemAt(
                index, self.QtWidgets.QFormLayout.LabelRole)
            labels.append(item.widget())
        rights = {label.x() + label.width() for label in labels}
        self.assertEqual(len(rights), 1, '表單標籤冒號線沒對齊')
        texts = [label.text() for label in labels]
        self.assertIn('強度 λ:', texts)
        self.assertIn('端點保護:', texts)

        self.assertAlmostEqual(self.box.lambdaSpin.value(), 0.5)
        self.assertEqual(self.box.lambdaSpin.decimals(), 2)
        self.assertEqual(self.box.lambdaSpin.text(), '0.50',
                         'UI 要清楚顯示目前強度')
        self.assertTrue(self.box.protectCheck.isChecked())

    def test_action_buttons_live_in_smooth_options_group(self):
        """平滑選取／重置在同一個「平滑選項」框內、表單下方，不另開同名框。"""
        group = self.box.smoothOptionsSection
        self.assertIsInstance(group, self.QtWidgets.QGroupBox)
        self.assertEqual(group.title(), '平滑選項')
        self.assertTrue(group.isVisible())
        sections = self.box.findChildren(self.QtWidgets.QGroupBox)
        self.assertEqual([section.title() for section in sections],
                         ['平滑選項'],
                         '面板只能有一個「平滑選項」框，不可重複或巢狀小標題')
        for button, text in ((self.box.runButton, '平滑選取'),
                             (self.box.resetButton, '重置')):
            self.assertEqual(button.text(), text)
            self.assertIs(button.parentWidget(), group,
                          '按鈕 %r 不在「平滑選項」區塊框內' % text)
            self.assertTrue(group.isAncestorOf(button))
            self.assertTrue(button.isVisible())
            topLeft = button.mapTo(group, button.rect().topLeft())
            bottomRight = button.mapTo(group, button.rect().bottomRight())
            margin = 4 * self.ThUiConfig.pxSize
            self.assertGreaterEqual(topLeft.x(), margin, '按鈕超出區塊左緣')
            self.assertGreaterEqual(topLeft.y(), margin, '按鈕超出區塊上緣')
            self.assertLessEqual(bottomRight.x(),
                                 group.width() - margin,
                                 '按鈕超出區塊右緣')
            self.assertLessEqual(bottomRight.y(),
                                 group.height() - margin,
                                 '按鈕超出區塊下緣')
        # 按鈕列在既有參數表（λ／端點保護）下方
        self.assertGreater(
            self.box.runButton.mapTo(group, self.box.runButton.rect().topLeft()).y(),
            self.box.protectCheck.mapTo(group, self.box.protectCheck.rect().bottomLeft()).y(),
            '按鈕列應在參數表下方')
        self.assertEqual(
            self.box.runButton.mapTo(group, self.box.runButton.rect().topLeft()).y(),
            self.box.resetButton.mapTo(group, self.box.resetButton.rect().topLeft()).y(),
            '兩顆按鈕應在同一列')
        self.assertEqual(self.box.runButton.height(), self.box.resetButton.height())

    def test_separator_is_inside_group_between_form_and_buttons(self):
        """「平滑選項」框內有一條框架水平分隔線，位於表單下方、按鈕列上方。"""
        group = self.box.smoothOptionsSection
        separators = group.findChildren(self.ThUiSeparationLine)
        self.assertEqual(
            len(separators), 1,
            '「平滑選項」框內應有且只有一條 ThUiSeparationLine')
        separator = separators[0]
        self.assertIs(separator, self.box.optionsSeparator)
        self.assertIs(separator.parentWidget(), group,
                      '分隔線必須直接屬於「平滑選項」QGroupBox')
        self.assertTrue(group.isAncestorOf(separator))
        self.assertEqual(separator.objectName(), 'spLine',
                         '分隔線要沿用框架 spLine 共用 QSS')
        self.assertEqual(
            separator.frameShape(), self.QtWidgets.QFrame.HLine,
            '分隔線應為水平線')
        self.assertTrue(separator.isVisible())

        margin = 4 * self.ThUiConfig.pxSize
        topLeft = separator.mapTo(group, separator.rect().topLeft())
        bottomRight = separator.mapTo(group, separator.rect().bottomRight())
        self.assertGreaterEqual(topLeft.x(), margin, '分隔線超出區塊左緣')
        self.assertGreaterEqual(topLeft.y(), margin, '分隔線超出區塊上緣')
        self.assertLessEqual(bottomRight.x(), group.width() - margin,
                             '分隔線超出區塊右緣')
        self.assertLessEqual(bottomRight.y(), group.height() - margin,
                             '分隔線超出區塊下緣')
        runLeft = self.box.runButton.mapTo(
            group, self.box.runButton.rect().topLeft()).x()
        resetRight = self.box.resetButton.mapTo(
            group, self.box.resetButton.rect().topRight()).x()
        self.assertEqual(topLeft.x(), runLeft,
                         '分隔線左緣應與按鈕列左緣對齊')
        self.assertEqual(bottomRight.x(), resetRight,
                         '分隔線右緣應與按鈕列右緣對齊')

        formBottom = self.box.protectCheck.mapTo(
            group, self.box.protectCheck.rect().bottomLeft()).y()
        buttonTop = self.box.runButton.mapTo(
            group, self.box.runButton.rect().topLeft()).y()
        self.assertGreater(topLeft.y(), formBottom,
                           '分隔線應在參數表下方')
        self.assertLess(bottomRight.y(), buttonTop,
                        '分隔線應在「平滑選取／重置」按鈕列上方')
        self.assertLessEqual(buttonTop - bottomRight.y(),
                             4 * self.ThUiConfig.pxSize,
                             '分隔線與按鈕列間距不應過大')

    def test_slider_and_spin_stay_in_sync(self):
        box = self.box
        box.lambdaSpin.setValue(0.3)
        expectedSlider = int(round((0.3 - cvs.LAMBDA_MIN)
                                   / (cvs.LAMBDA_MAX - cvs.LAMBDA_MIN) * 1000))
        self.assertEqual(box.lambdaSlider.value(), expectedSlider)
        box.lambdaSlider.setValue(1000)
        self.assertAlmostEqual(box.lambdaSpin.value(), cvs.LAMBDA_MAX)
        box.lambdaSlider.setValue(0)
        self.assertAlmostEqual(box.lambdaSpin.value(), cvs.LAMBDA_MIN)

    def test_no_local_framework_copies_or_legacy_status_widgets(self):
        with open(self.ui.__file__, encoding='utf-8') as handle:
            source = handle.read()
        self.assertNotIn('QGroupBox::title', source)
        self.assertNotIn('QGridLayout', source)
        self.assertNotIn('class _ThUi', source)
        self.assertNotIn('setStyleSheet', source)
        self.assertNotIn('STATUS_COLOR_', source)
        self.assertEqual(
            self.box.findChildren(self.QtWidgets.QPlainTextEdit), [])
        self.assertEqual(self.box.findChildren(self.QtWidgets.QTextEdit), [])
        self.assertFalse(hasattr(self.box, 'statusLabel'))
        self.assertFalse(hasattr(self.box, 'resultEdit'))

    def test_ui_strings_live_in_semantic_key_catalog(self):
        with open(self.ui.__file__, encoding='utf-8') as handle:
            source = handle.read()
        tree = ast.parse(source)
        allowed = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Constant):
                        allowed.add(id(sub))
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.ClassDef)):
                if not node.body:
                    continue
                first = node.body[0]
                if (isinstance(first, ast.Expr)
                        and isinstance(first.value, ast.Constant)
                        and isinstance(first.value.value, str)):
                    allowed.add(id(first.value))
        bad = []
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant)
                    and isinstance(node.value, str)
                    and id(node) not in allowed
                    and any('\u4e00' <= char <= '\u9fff' for char in node.value)):
                bad.append(node.value)
        self.assertEqual(bad, [], 'UI 字串必須走語意 key catalog，不可硬寫中文')
        self.assertNotIn('ThLanguage', source)
        self.assertNotIn('QT_TRANSLATE_NOOP', source)

    # ------------------------------------------------------------ 操作

    def test_run_button_smooths_prints_feedback_and_undo_restores(self):
        curve, shape = buildSCurveF('ui_curve')
        before = readCurvePointsF(shape)
        cmds.select(shape + '.cv[0:4]', replace=True)
        selectedBefore = sorted(cmds.ls(selection=True, flatten=True) or [])
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.runButton.click()
            self._settleF()
        text = out.getvalue()
        self.assertIn('[thCurveCVSmooth]', text)
        self.assertIn('平滑完成', text)
        self.assertIn('影響 1 條曲線', text)
        self.assertIn('移動 4 個 CV', text)
        self.assertIn('最大位移', text)
        self.assertIn('λ=0.50', text)
        self.assertIn('端點保護 開', text)
        after = readCurvePointsF(shape)
        assertPointsMatchF(
            self, after, referenceStepF(before, [0, 1, 2, 3, 4], 0.5, True),
            msg='ui default run')
        self.assertEqual(changedIndicesF(before, after), [1, 2, 3, 4])
        self.assertEqual(
            sorted(cmds.ls(selection=True, flatten=True) or []),
            selectedBefore, '按鈕操作後 CV 選取應保留')
        cmds.undo()
        assertPointsMatchF(self, readCurvePointsF(shape), before,
                           msg='ui one undo')

    def test_invalid_selection_prints_friendly_message(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.runButton.click()
            self._settleF()
        self.assertIn('[thCurveCVSmooth]', out.getvalue())
        self.assertIn('沒有選取', out.getvalue())

        cube = cmds.polyCube(name='ui_cube')[0]
        cmds.select(cube, replace=True)
        out2 = io.StringIO()
        with redirect_stdout(out2):
            self.box.runButton.click()
            self._settleF()
        self.assertIn('沒有 NURBS 曲線的 CV', out2.getvalue())

    def test_protect_off_and_lambda_controls_affect_run(self):
        curve, shape = buildSCurveF('ui_options')
        before = readCurvePointsF(shape)
        cmds.select(shape + '.cv[0]', replace=True)
        self.box.protectCheck.setChecked(False)
        self.box.lambdaSpin.setValue(0.3)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.runButton.click()
            self._settleF()
        text = out.getvalue()
        self.assertIn('λ=0.30', text)
        self.assertIn('端點保護 關', text)
        after = readCurvePointsF(shape)
        assertPointsMatchF(
            self, after,
            referenceStepF(before, [0], 0.3, False), msg='ui protect off')
        self.assertEqual(changedIndicesF(before, after), [0])

    def test_reset_button_restores_defaults_and_prints(self):
        self.box.protectCheck.setChecked(False)
        self.box.lambdaSpin.setValue(0.2)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.resetButton.click()
            self._settleF()
        self.assertAlmostEqual(self.box.lambdaSpin.value(), 0.5)
        self.assertTrue(self.box.protectCheck.isChecked())
        self.assertIn('[thCurveCVSmooth]', out.getvalue())
        self.assertIn('已重置選項', out.getvalue())

    # ------------------------------------------------------------ 圖形尺寸

    def test_window_content_fits_with_scroll_area(self):
        from thRigToolsFiles.rig.ui.widgets import (
            QtCore, ThUiScrollAreaWithAnimation)
        label = self.box.helpLabel
        self.assertGreater(label.width(), 0)
        need = label.heightForWidth(label.width())
        self.assertLessEqual(need, label.height() + 1,
                             '說明文字被切掉：需要 %d，實際 %d'
                             % (need, label.height()))
        scrollAreas = self.window.findChildren(ThUiScrollAreaWithAnimation)
        self.assertEqual(len(scrollAreas), 1,
                         '獨立視窗要跟主工具「+」一樣包在滾動區')
        self.assertEqual(scrollAreas[0].verticalScrollBarPolicy(),
                         QtCore.Qt.ScrollBarAlwaysOn,
                         '垂直滾動條必須 AlwaysOn')
        bottom = label.mapTo(self.window, label.rect().bottomLeft()).y()
        self.assertLessEqual(bottom, self.window.height())
        group = self.box.smoothOptionsSection
        groupRight = group.mapTo(self.box, group.rect().topRight()).x()
        self.assertLessEqual(groupRight, self.box.width(),
                             '平滑選項框超出面板寬度')
        self.assertLessEqual(
            self.box.minimumSizeHint().width(), 281,
            '面板最小寬超過主工具內容寬 281px')
        narrow = int(round(self.window.width() * 0.8))
        self.assertLessEqual(self.window.minimumWidth(), narrow)
        self.window.resize(narrow, self.window.height())
        self._settleF()
        needNarrow = label.heightForWidth(label.width())
        self.assertLessEqual(needNarrow, label.height() + 1)
        bottomNarrow = label.mapTo(
            self.window, label.rect().bottomLeft()).y()
        self.assertLessEqual(bottomNarrow, self.window.height())


if __name__ == '__main__':
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        _QtWidgets = _qtWidgetsF()
        if _QtWidgets is not None and _QtWidgets.QApplication.instance() is None:
            _app = _QtWidgets.QApplication([])
    except Exception:  # pragma: no cover
        pass
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
