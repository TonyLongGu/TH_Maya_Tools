# -*- coding:utf-8 -*-
r"""髮片轉曲線（thHairCard2Curve）的行為測試。

測試場景自己用 MFnMesh 建，不讀任何外部檔案：
* 4x20 的四邊形卡片（扁平卡片 → 中軸法）
* 三角截面的管狀卡片（只有兩端是邊界 → 主軸切片法）
* 一張很短的小卡片（驗證 min_len 會跳過）

預期值一律用幾何自己算（卡片長度、CV 到卡面的最近距離），不重用被測模組的
內部函式；所以曲線偏掉、長度不對、群組疊資料都會在這裡轉紅。

另外有一組「版面契約」測試（HairCard2CurveLayoutTest）：參數表必須是框架的
``ThUiFormLayout`` 兩欄表單——標籤的冒號線（右緣）對齊、欄位格同 x／寬／高、
列距一致、scalp 列是一個組合控件、說明文字不被視窗底邊切掉，而且本檔不得
自己覆寫 QGroupBox 標題或把中文字串寫在 ``ThLanguage.tr()`` 外面。
這組要能建 Qt widget 才跑得起來：Maya GUI 直接跑，或 mayapy 用 offscreen Qt
（**QApplication 要在 maya.standalone.initialize 之前建立**）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_haircard2curve.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，建不了 widget，這組會 skip
（不是通過，是那條路徑測不到），其餘測試照跑。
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

import thRigToolsFiles.thHairCard2Curve as h2c  # noqa: E402

CARD_LENGTH = 6.0
CARD_WIDTH = 4.0


# ---------------------------------------------------------------- 測試場景

def _createMeshF(name, points, faces):
    """用 MFnMesh 建 poly mesh，回傳 transform 名稱。"""
    pointArray = om.MPointArray()
    for point in points:
        pointArray.append(om.MPoint(*point))
    counts = om.MIntArray()
    connects = om.MIntArray()
    for face in faces:
        counts.append(len(face))
        for index in face:
            connects.append(index)
    meshFn = om.MFnMesh()
    meshFn.create(pointArray, counts, connects)
    transform = om.MFnTransform(meshFn.parent(0))
    transform.setName(name)
    return transform.name()


def buildQuadCardF(name, length=CARD_LENGTH, width=CARD_WIDTH,
                   across=4, along=20, cx=0.0, cz=0.0):
    """4x20 的四邊形卡片：``across`` 顆寬、``along`` 段長，沿 Y 往上長。"""
    points = []
    for j in range(along):
        v = j / float(along - 1)
        # 沿長度微微鼓起，避免測試資料是「完全平面」這種特例
        z = cz + 0.35 * math.sin(math.pi * v)
        for i in range(across):
            u = i / float(across - 1)
            points.append((cx + width * (u - 0.5), length * v, z))
    faces = []
    for j in range(along - 1):
        for i in range(across - 1):
            a = j * across + i
            faces.append((a, a + 1, a + across + 1, a + across))
    return _createMeshF(name, points, faces)


def buildTubeCardF(name, length=CARD_LENGTH, radius=0.08, ridges=20, sides=3,
                   cx=0.0):
    """三角截面的管狀卡片：側面連成一圈，只有兩端是邊界。"""
    points = []
    for j in range(ridges):
        v = j / float(ridges - 1)
        for s in range(sides):
            angle = 2.0 * math.pi * s / sides
            points.append((cx + radius * math.cos(angle), length * v,
                           radius * math.sin(angle)))
    faces = []
    for j in range(ridges - 1):
        for s in range(sides):
            a = j * sides + s
            b = j * sides + (s + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    return _createMeshF(name, points, faces)


def maxSurfaceDistanceF(curve, mesh):
    """曲線每個 CV 到 mesh 表面的最近距離取最大值（世界座標）。"""
    selection = om.MSelectionList()
    selection.add(mesh)
    meshFn = om.MFnMesh(selection.getDagPath(0))
    cvCount = len(cmds.ls('%s.cv[*]' % curve, flatten=True) or [])
    worst = 0.0
    for index in range(cvCount):
        position = cmds.xform('%s.cv[%d]' % (curve, index),
                              query=True, worldSpace=True, translation=True)
        hit = meshFn.getClosestPoint(om.MPoint(*position), om.MSpace.kWorld)
        worst = max(worst, (om.MVector(hit[0]) - om.MVector(position)).length())
    return worst


class HairCardSceneTest(unittest.TestCase):
    """每個測試都從乾淨場景開始，卡片位置分開擺。"""

    def setUp(self):
        cmds.file(new=True, force=True)

    # ------------------------------------------------------------ 主要行為

    def test_one_curve_per_card_along_card_axis(self):
        """一張卡片一條曲線，長度貼近卡片長度、CV 不偏離卡面。"""
        quad = buildQuadCardF('Bangs02_lod0_mesh', cx=0.0)
        tube = buildTubeCardF('Tube01_lod0_mesh', cx=5.0)
        cmds.select([quad, tube], replace=True)

        results = h2c.thConvertSelectedHairCardsF(verbose=False)

        self.assertEqual(len(results), 2)
        for stats in results:
            self.assertEqual(stats['curves'], 1, stats)
            self.assertEqual(stats['skipped'], 0, stats)
            curve = cmds.listRelatives(stats['group'], children=True)[0]
            length = cmds.arclen(curve)
            self.assertAlmostEqual(length, CARD_LENGTH, delta=CARD_LENGTH * 0.10,
                                   msg='%s 曲線長度 %.3f 偏離卡片長度 %.1f'
                                       % (curve, length, CARD_LENGTH))
            self.assertLess(maxSurfaceDistanceF(curve, stats['mesh']), 0.5,
                            '%s 偏離卡面太遠' % curve)
            self.assertLess(stats['offset_max'], 0.5, stats)

    def test_group_and_curve_naming(self):
        """群組＝<mesh>_NURBS_grp，曲線＝<prefix>_guide_##。"""
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)
        results = h2c.thConvertSelectedHairCardsF(verbose=False)
        stats = results[0]
        self.assertEqual(stats['group'], 'Bangs02_lod0_mesh_NURBS_grp')
        self.assertEqual(cmds.objExists('Bangs02_lod0_mesh_NURBS_grp'), True)
        curve = cmds.listRelatives(stats['group'], children=True)[0]
        self.assertTrue(curve.startswith('Bangs02_guide_'),
                        '預設前綴應是 mesh 名第一個底線前的字，實際：%s' % curve)

    def test_rerun_uses_numbered_group(self):
        """重跑不得疊進非空群組：第二個群組要有 _NURBS_grp1 後綴。"""
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)
        first = h2c.thConvertSelectedHairCardsF(verbose=False)[0]
        # 轉換完選取會停在新建的曲線上（XGen 接著要用），重跑前要重選 mesh
        cmds.select(quad, replace=True)
        second = h2c.thConvertSelectedHairCardsF(verbose=False)[0]

        self.assertEqual(first['group'], 'Bangs02_lod0_mesh_NURBS_grp')
        self.assertEqual(second['group'], 'Bangs02_lod0_mesh_NURBS_grp1')
        self.assertEqual(len(cmds.listRelatives(first['group'], children=True)), 1)
        self.assertEqual(len(cmds.listRelatives(second['group'], children=True)), 1)

    def test_min_len_skips_short_cards(self):
        """比 min_len 短的卡片跳過，但群組照樣建出來（沒 curve 也不留半套）。"""
        short = buildQuadCardF('Short01_mesh', length=1.0, width=1.0,
                              across=4, along=6)
        cmds.select(short, replace=True)

        results = h2c.thConvertSelectedHairCardsF(verbose=False)

        self.assertEqual(results[0]['curves'], 0)
        self.assertEqual(results[0]['skipped'], 1)
        self.assertTrue(cmds.objExists('Short01_mesh_NURBS_grp'))
        self.assertFalse(cmds.listRelatives('Short01_mesh_NURBS_grp', children=True))

    def test_explicit_prefix_is_used(self):
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)

        stats = h2c.thConvertSelectedHairCardsF(prefix='Hair', verbose=False)[0]

        curve = cmds.listRelatives(stats['group'], children=True)[0]
        self.assertTrue(curve.startswith('Hair_guide_01'), curve)

    def test_orient_y_puts_root_on_higher_end(self):
        """orient='y'：第一個 CV（髮根）在較高的一端。"""
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)
        stats = h2c.thConvertSelectedHairCardsF(orient='y', verbose=False)[0]
        curve = cmds.listRelatives(stats['group'], children=True)[0]
        count = len(cmds.ls('%s.cv[*]' % curve, flatten=True))
        first = cmds.xform('%s.cv[0]' % curve, query=True, worldSpace=True,
                           translation=True)
        last = cmds.xform('%s.cv[%d]' % (curve, count - 1), query=True,
                          worldSpace=True, translation=True)
        self.assertGreater(first[1], last[1],
                           '髮根應在 Y 較高的一端：%s → %s' % (first, last))

    def test_samples_controls_cv_count(self):
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)
        stats = h2c.thConvertSelectedHairCardsF(samples=8, verbose=False)[0]
        curve = cmds.listRelatives(stats['group'], children=True)[0]
        self.assertEqual(len(cmds.ls('%s.cv[*]' % curve, flatten=True)), 8)

    def test_empty_selection_returns_empty_list(self):
        cmds.select(clear=True)
        self.assertEqual(h2c.thConvertSelectedHairCardsF(verbose=False), [])

    def test_stats_summary_fields(self):
        """摘要要有：曲線數、跳過數、長度範圍、離卡面中位與最大。"""
        quad = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(quad, replace=True)
        stats = h2c.thConvertSelectedHairCardsF(verbose=False)[0]
        for key in ('mesh', 'group', 'curves', 'skipped', 'length_min',
                    'length_max', 'offset_median', 'offset_max'):
            self.assertIn(key, stats)
        self.assertLessEqual(stats['length_min'], stats['length_max'])
        self.assertLessEqual(stats['offset_median'], stats['offset_max'])


    def test_samples_below_two_raises_value_error(self):
        quad = buildQuadCardF("SamplesBad_mesh")
        with self.assertRaises(ValueError):
            h2c.thConvertHairCardMeshF(quad, samples=1)
        with self.assertRaises(ValueError):
            h2c.thConvertSelectedHairCardsF(samples=1, verbose=False)
        with self.assertRaises(ValueError):
            h2c._resample([om.MVector(0, 0, 0)], 1)

    def test_multi_chain_average_keeps_direction_and_tail(self):
        base = [om.MVector(0, 0, v) for v in (0.0, 5.0, 10.0)]
        shortReversed = [om.MVector(0, 0, 4.0), om.MVector(0, 0, 2.0),
                         om.MVector(0, 0, 0.0)]
        averaged = h2c._average_chains([base, shortReversed], samples=5)
        self.assertEqual(len(averaged), 5)
        self.assertAlmostEqual(averaged[0].z, 0.0, places=4)
        self.assertAlmostEqual(averaged[-1].z, 7.0, places=4,
                               msg="短鏈重取樣對齊後尾端應平均到 7，不可往原點縮")
        zs = [p.z for p in averaged]
        self.assertEqual(zs, sorted(zs), "方向對齊後必須單調往同一方向")
        self.assertTrue(all(p.z >= -1e-6 for p in averaged))

    def test_per_mesh_failure_does_not_drop_other_meshes(self):
        from unittest import mock
        fail = buildQuadCardF("Fail01_lod0_mesh", cx=-5.0)
        good = buildQuadCardF("Good01_lod0_mesh", cx=5.0)
        cmds.select([fail, good], replace=True)
        original = h2c.thConvertHairCardMeshF

        def flaky(mesh, *args, **kwargs):
            if "Fail01" in mesh:
                raise RuntimeError("invalid card")
            return original(mesh, *args, **kwargs)

        with mock.patch.object(h2c, "thConvertHairCardMeshF", side_effect=flaky):
            results = h2c.thConvertSelectedHairCardsF(verbose=False)
        self.assertEqual(len(results), 2)
        failed = [r for r in results if r.get("error")]
        ok = [r for r in results if not r.get("error")]
        self.assertEqual(len(failed), 1)
        self.assertIn("invalid card", failed[0]["error"])
        self.assertEqual(len(ok), 1)
        self.assertEqual(ok[0]["curves"], 1)


def buildCurveF(name, degree, points):
    """建立指定 degree／CV 座標的 NURBS 曲線，回傳 (transform, shape 完整路徑)。"""
    curve = cmds.curve(name=name, degree=degree, point=points)
    shape = cmds.listRelatives(
        curve, shapes=True, type='nurbsCurve', fullPath=True)[0]
    return curve, shape


def assertPointsAlmostEqualF(testCase, actual, expected, places=4):
    for got, want in zip(actual, expected):
        testCase.assertAlmostEqual(got, want, places=places,
                                   msg='座標不一致：%r != %r' % (actual, expected))


class CurveEndpointSelectionTest(unittest.TestCase):
    """曲線頭／尾端點選取（thSelectCurveEndpointCVsF）的行為測試。"""

    #: degree 3、12 CV → spans = 12 - 3 = 9，尾索引 = 9 + 3 - 1 = 11
    POINTS12 = [(0.15 * i * i, 0.4 * i, 0.25 * i) for i in range(12)]
    #: degree 3、8 CV → spans = 5，尾索引 = 5 + 3 - 1 = 7
    POINTS8 = [(0.1 * i * i, 0.3 * i, -0.1 * i) for i in range(8)]
    #: degree 1、4 CV → spans = 3，尾索引 = 3 + 1 - 1 = 3
    POINTS4 = [(0.0, 0.0, 0.0), (1.0, 1.0, 0.0),
               (2.0, 0.5, 0.2), (3.0, 1.5, 0.4)]

    def setUp(self):
        cmds.file(new=True, force=True)

    def test_single_curve_head_and_tail(self):
        """單條 degree 3／12 CV：頭是 cv[0]、尾是 cv[11]（不是 cv[0]）。"""
        curve, shape = buildCurveF('guide_curve', 3, self.POINTS12)
        self.assertEqual(cmds.getAttr(shape + '.spans'), 9)
        self.assertEqual(cmds.getAttr(shape + '.degree'), 3)
        self.assertEqual(
            h2c.thGetCurveEndpointIndexF(shape, h2c.CURVE_END_TAIL), 11)

        cmds.select(curve, replace=True)
        heads = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_HEAD, verbose=False)
        self.assertEqual(heads, [shape + '.cv[0]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].endswith('.cv[0]'), selected)
        assertPointsAlmostEqualF(
            self, cmds.pointPosition(heads[0], world=True), self.POINTS12[0])

        cmds.select(curve, replace=True)
        tails = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_TAIL, verbose=False)
        self.assertEqual(tails, [shape + '.cv[11]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].endswith('.cv[11]'),
                        '尾頂點應是 cv[11]，實際選到 %s' % selected)
        assertPointsAlmostEqualF(
            self, cmds.pointPosition(tails[0], world=True), self.POINTS12[-1])

    def test_multiple_curves_head_and_tail(self):
        """多條曲線（degree 1 與 degree 3、不同 CV 數）一次選到全部頭／尾。"""
        c1, s1 = buildCurveF('curve_deg1', 1, self.POINTS4)
        c2, s2 = buildCurveF('curve_deg3_long', 3, self.POINTS12)
        c3, s3 = buildCurveF('curve_deg3_short', 3, self.POINTS8)
        self.assertEqual(cmds.getAttr(s1 + '.spans'), 3)
        self.assertEqual(cmds.getAttr(s2 + '.spans'), 9)
        self.assertEqual(cmds.getAttr(s3 + '.spans'), 5)

        cmds.select([c1, c2, c3], replace=True)
        tails = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_TAIL, verbose=False)
        self.assertEqual(set(tails), {
            s1 + '.cv[3]', s2 + '.cv[11]', s3 + '.cv[7]'})
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 3)
        self.assertEqual(set(selected), {
            'curve_deg1.cv[3]', 'curve_deg3_long.cv[11]',
            'curve_deg3_short.cv[7]'})

        cmds.select([c1, c2, c3], replace=True)
        heads = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_HEAD, verbose=False)
        self.assertEqual(set(heads), {
            s1 + '.cv[0]', s2 + '.cv[0]', s3 + '.cv[0]'})
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 3)
        self.assertEqual(set(selected), {
            'curve_deg1.cv[0]', 'curve_deg3_long.cv[0]',
            'curve_deg3_short.cv[0]'})

    def test_curve_under_group_and_shape_selection(self):
        """曲線在（多層）group 下：用 shape 完整路徑組出 cv 節點仍選得到。"""
        curve, _shape = buildCurveF('grouped_curve', 3, self.POINTS12)
        inner = cmds.group(curve, name='guide_inner_grp')
        cmds.group(inner, name='guide_outer_grp')
        curveLong = cmds.ls(curve, long=True)[0]
        shapeLong = cmds.listRelatives(
            curveLong, shapes=True, type='nurbsCurve', fullPath=True)[0]
        self.assertIn('|guide_outer_grp|guide_inner_grp|', shapeLong)

        cmds.select(curveLong, replace=True)
        tails = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_TAIL, verbose=False)
        self.assertEqual(tails, [shapeLong + '.cv[11]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].endswith('.cv[11]'), selected)
        assertPointsAlmostEqualF(
            self, cmds.pointPosition(tails[0], world=True), self.POINTS12[-1])

        # 直接選 shape 也支援
        cmds.select(shapeLong, replace=True)
        heads = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_HEAD, verbose=False)
        self.assertEqual(heads, [shapeLong + '.cv[0]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertTrue(selected[0].endswith('.cv[0]'), selected)

    def test_no_curve_selection_keeps_selection_and_warns(self):
        """選取集沒有曲線（含空選取）：不崩潰、不清選取、發出 warning。"""
        cube = cmds.polyCube(name='not_a_curve')[0]
        cmds.select(cube, replace=True)
        before = cmds.ls(selection=True, long=True)
        with mock.patch.object(cmds, 'warning') as warning:
            for end in (h2c.CURVE_END_HEAD, h2c.CURVE_END_TAIL):
                self.assertEqual(
                    h2c.thSelectCurveEndpointCVsF(end=end, verbose=False), [])
                self.assertTrue(warning.called, '沒有曲線時應發出 warning')
                self.assertEqual(cmds.ls(selection=True, long=True), before,
                                 '沒有曲線時不可清掉原本選取')

        cmds.select(clear=True)
        with mock.patch.object(cmds, 'warning') as warning:
            self.assertEqual(
                h2c.thSelectCurveEndpointCVsF(verbose=False), [])
            self.assertTrue(warning.called)
            self.assertEqual(cmds.ls(selection=True) or [], [])

    def test_mixed_curve_and_non_curve_only_selects_curve_cvs(self):
        """混合選取：只把曲線換成端點 CV，忽略 polyCube 等其他物件。"""
        curve, shape = buildCurveF('mixed_curve', 3, self.POINTS12)
        cube = cmds.polyCube(name='mixed_cube')[0]
        cmds.select([cube, curve], replace=True)
        heads = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_HEAD, verbose=False)
        self.assertEqual(heads, [shape + '.cv[0]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected, ['mixed_curve.cv[0]'])

        cmds.select([cube, curve], replace=True)
        tails = h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_TAIL, verbose=False)
        self.assertEqual(tails, [shape + '.cv[11]'])
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(len(selected), 1)
        self.assertEqual(selected, ['mixed_curve.cv[11]'])

    def test_selection_only_does_not_modify_geometry(self):
        """端點選取只改選取，不改任何 CV 座標或曲線資料。"""
        curve, shape = buildCurveF('untouched_curve', 3, self.POINTS12)
        cvNames = [shape + '.cv[%d]' % index
                   for index in range(len(self.POINTS12))]
        before = [cmds.pointPosition(name, world=True) for name in cvNames]
        cmds.select(curve, replace=True)
        h2c.thSelectCurveEndpointCVsF(
            end=h2c.CURVE_END_TAIL, verbose=False)
        after = [cmds.pointPosition(name, world=True) for name in cvNames]
        for old, new in zip(before, after):
            assertPointsAlmostEqualF(self, new, old)
        self.assertEqual(cmds.getAttr(shape + '.spans'), 9)
        self.assertEqual(cmds.getAttr(shape + '.degree'), 3)

    def test_invalid_end_raises_value_error(self):
        with self.assertRaises(ValueError):
            h2c.thSelectCurveEndpointCVsF(end='middle', verbose=False)
        with self.assertRaises(ValueError):
            h2c.thGetCurveEndpointIndexF('x', end='middle')


def _qtWidgetsF():
    """回傳 QtWidgets 模組；沒有 PySide 就回 None。"""
    try:
        from PySide6 import QtWidgets
    except ImportError:
        try:
            from PySide2 import QtWidgets
        except ImportError:
            return None
    return QtWidgets


def _widgetAppF():
    """回傳「可以建 QWidget」的 QApplication；沒有就回 None。

    這裡刻意不自己建：mayapy 先起 ``maya.standalone`` 之後，Qt 只剩
    QGuiApplication，補建 QApplication 會讓 process 直接結束。要用 offscreen
    Qt 跑版面測試，呼叫端必須在 standalone 之前先建 QApplication（見檔案開頭）。
    """
    QtWidgets = _qtWidgetsF()
    if QtWidgets is None:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return None
    return app


class HairCard2CurveLayoutTest(unittest.TestCase):
    """版面契約：參數表是框架的 ThUiFormLayout 兩欄表單（不是手擺座標）。

    量的是真的 ``geometry()``，所以「標籤冒號線沒對齊、欄位格不一樣寬、列距
    跳行、scalp 列比較高、說明文字被視窗底邊切掉」都會在這裡轉紅。
    """

    #: 表單列數（每條點數／最短長度／髮根方向／scalp 物件／檔名前綴）
    ROW_COUNT = 5

    @classmethod
    def setUpClass(cls):
        cls.skipReason = None
        cls.app = _widgetAppF()
        cls.window = None
        cls.parent = None
        if cls.app is None:
            cls.skipReason = (
                '這個環境沒有可建 QWidget 的 QApplication（mayapy 只有 '
                'QGuiApplication）；版面契約要 Maya GUI 或 offscreen Qt '
                '（QT_QPA_PLATFORM=offscreen 且 QApplication 先於 standalone 建立）')
            return
        cls.QtWidgets = _qtWidgetsF()
        import thRigToolsFiles.thHairCard2CurveUI as ui
        from thRigToolsFiles.rig.ui.widgets import (
            ThUiConfig, ThUiFormLayout, ThUiSeparationLine)
        cls.ui = ui
        cls.ThUiConfig = ThUiConfig
        cls.ThUiFormLayout = ThUiFormLayout
        cls.ThUiSeparationLine = ThUiSeparationLine
        cls.parent = cls.QtWidgets.QMainWindow()
        cls.window = ui.thShowHairCard2CurveWindowF(cls.parent)
        cls.box = cls.window.toolBox
        cls._settleF()

    @classmethod
    def tearDownClass(cls):
        if cls.window is None:
            return
        cls.ui.thCloseHairCard2CurveWindowF()
        cls.app.processEvents()
        if cls.parent is not None:
            cls.parent.deleteLater()

    @classmethod
    def _settleF(cls):
        """把版面跑完（Qt 的第一次排版要等事件迴圈轉一圈）。"""
        for _ in range(3):
            cls.app.processEvents()

    def setUp(self):
        if self.skipReason:
            self.skipTest(self.skipReason)

    # ------------------------------------------------------------ 小工具

    def _rowsF(self):
        """回傳 [(列號, 標籤 widget, 欄位格 geometry)]，全部取自表單本身。"""
        form = self.box.formLayout
        rows = []
        for index in range(form.rowCount()):
            labelItem = form.itemAt(index, self.QtWidgets.QFormLayout.LabelRole)
            cellItem = form.itemAt(index, self.QtWidgets.QFormLayout.FieldRole)
            rows.append((index, labelItem.widget(), cellItem.geometry()))
        return rows

    def _bottomInWindowF(self, widget):
        topLeft = widget.mapTo(self.window, widget.rect().topLeft())
        return topLeft.y() + widget.height()

    def _restoreSizeF(self):
        width, height = self.window.width(), self.window.height()
        self.addCleanup(self._resizeWindowF, width, height)

    def _resizeWindowF(self, width, height):
        self.window.resize(width, height)
        self._settleF()

    @staticmethod
    def _rawCjkStringsF(source):
        """找出沒有經過翻譯機制的字串（docstring 與 exception 訊息不算）。

        新架構：所有 UI 文案存於語意 key catalog，程式碼不應再出現中文 UI 字串；
        只允許 docstring、``raise ...(...)`` 的訊息。
        """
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
                if (isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant)
                        and isinstance(first.value.value, str)):
                    allowed.add(id(first.value))
        bad = []
        for node in ast.walk(tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str)
                    and id(node) not in allowed
                    and any('\u4e00' <= char <= '\u9fff' for char in node.value)):
                bad.append(node.value)
        return bad

    # ------------------------------------------------------------ 框架表單

    def test_form_is_the_framework_form_layout(self):
        """參數表是 ThUiFormLayout、區段是 thUiSectionF 建的 QGroupBox。"""
        self.assertIsInstance(self.box.formLayout, self.ThUiFormLayout)
        self.assertEqual(self.box.formLayout.rowCount(), self.ROW_COUNT,
                         '表單列數變了')
        group = self.box.formLayout.parentWidget()
        self.assertIsInstance(group, self.QtWidgets.QGroupBox,
                              '區段應該是 thUiSectionF 建的 QGroupBox')
        self.assertIs(group, self.box.conversionOptionsSection)
        self.assertEqual(group.title(), '轉換選項',
                         '區段沒有標題或標題不是「轉換選項」')

    def test_labels_share_one_colon_line(self):
        """標籤右緣（冒號線）全部對齊，寬度 >= ThUiConfig.fieldLabelWidth。"""
        rows = self._rowsF()
        self.assertEqual(len(rows), self.ROW_COUNT)
        rights = {label.x() + label.width() for _, label, _ in rows}
        self.assertEqual(len(rights), 1,
                         '標籤右緣不一致（冒號線沒對齊）: %s'
                         % [(label.text(), label.x() + label.width())
                            for _, label, _ in rows])
        for _index, label, _cell in rows:
            self.assertIs(type(label), self.QtWidgets.QLabel,
                          '標籤要用框架的 QLabel（LabelRole），不是自製控件')
            self.assertGreaterEqual(
                label.width(), self.ThUiConfig.fieldLabelWidth,
                '標籤 %r 只有 %dpx，比 fieldLabelWidth(%d) 窄'
                % (label.text(), label.width(), self.ThUiConfig.fieldLabelWidth))
            need = label.fontMetrics().horizontalAdvance(label.text())
            self.assertLessEqual(need, label.width(),
                                 '標籤 %r 文字 %dpx > 配置 %dpx（會被截字）'
                                 % (label.text(), need, label.width()))

    def test_field_cells_are_one_column_with_one_pitch(self):
        """每個欄位格的 x／寬／高相同，而且列距一致（scalp 列沒有比較高）。"""
        cells = [cell for _index, _label, cell in self._rowsF()]
        xs = {(cell.x(), cell.width(), cell.height()) for cell in cells}
        self.assertEqual(len(xs), 1,
                         '欄位格不一致（x, 寬, 高）: %s'
                         % [((cell.x(), cell.width(), cell.height())) for cell in cells])
        pitches = [cells[i + 1].y() - cells[i].y() for i in range(len(cells) - 1)]
        self.assertEqual(len(set(pitches)), 1, '列距不一致: %s' % (pitches,))

    def test_every_field_fills_its_cell(self):
        """Spin box／combo／line edit 各自貼滿自己的欄位格（不是自己一個窄框）。"""
        rows = self._rowsF()
        for index, field in ((0, self.box.samplesSpin), (1, self.box.minLenSpin),
                             (2, self.box.orientCombo), (4, self.box.prefixEdit)):
            cell = rows[index][2]
            geo = field.geometry()
            self.assertEqual((geo.x(), geo.width(), geo.height()),
                             (cell.x(), cell.width(), cell.height()),
                             '%s 沒有貼滿欄位格' % type(field).__name__)

    def test_secondary_button_has_padding_and_row_keeps_edge(self):
        """重置按鈕補到 48px（sizeHint 只有 30px），列右緣仍對齊表單區塊。

        這條同時釘住「只改按鈕寬度，不動列高／列距」：表單的列距由
        test_field_cells_are_one_column_with_one_pitch 顧，這裡確認按鈕列
        自己的高度沒被撐高，也不會把區塊右緣推出去。
        """
        reset = self.box.resetButton
        run = self.box.runButton
        self.assertGreaterEqual(
            reset.width(), self.ThUiConfig.pxF(48),
            '重置按鈕只有 %dpx，文字會貼著邊緣' % reset.width())
        self.assertGreater(
            reset.width(), reset.sizeHint().width(),
            '重置按鈕沒有比 sizeHint 寬（沒有留白）')
        self.assertGreater(run.width(), reset.width(),
                           '主要動作應該比次要動作寬')
        self.assertEqual(run.height(), reset.height(), '兩顆按鈕不同高')

        section = self.box.conversionOptionsSection
        margin = 4 * self.ThUiConfig.pxSize
        innerRect = section.contentsRect()
        innerLeft = section.mapTo(self.box, innerRect.topLeft()).x()
        innerRight = section.mapTo(self.box, innerRect.topRight()).x()
        runLeft = run.mapTo(self.box, run.rect().topLeft()).x()
        resetRight = reset.mapTo(self.box, reset.rect().topRight()).x()
        self.assertEqual(resetRight, innerRight - margin,
                         '按鈕列右緣沒有對齊「轉換選項」區塊內容右緣')
        self.assertEqual(runLeft, innerLeft + margin,
                         '按鈕列左緣沒有對齊「轉換選項」區塊內容左緣')

    def test_conversion_buttons_live_in_conversion_options_group(self):
        """轉換選取／重置在「轉換選項」框內表單下方；端點選取維持獨立框。"""
        from thRigToolsFiles.rig.ui.widgets import ThUiAppPushButton
        section = self.box.conversionOptionsSection
        self.assertIsInstance(section, self.QtWidgets.QGroupBox)
        self.assertEqual(section.title(), '轉換選項')
        self.assertTrue(section.isVisible())
        sections = self.box.findChildren(self.QtWidgets.QGroupBox)
        self.assertEqual([group.title() for group in sections],
                         ['轉換選項', '曲線頂點選取'],
                         '區段標題應只有「轉換選項」與「曲線頂點選取」')
        self.assertIs(self.box.curveEndpointSection, sections[1])
        margin = 4 * self.ThUiConfig.pxSize
        for button, text in ((self.box.runButton, '轉換選取'),
                             (self.box.resetButton, '重置')):
            self.assertIsInstance(button, ThUiAppPushButton)
            self.assertEqual(button.text(), text)
            self.assertIs(button.parentWidget(), section,
                          '按鈕 %r 不在「轉換選項」區塊框內' % text)
            self.assertTrue(section.isAncestorOf(button))
            self.assertTrue(button.isVisible())
            topLeft = button.mapTo(section, button.rect().topLeft())
            bottomRight = button.mapTo(section, button.rect().bottomRight())
            self.assertGreaterEqual(topLeft.x(), margin, '按鈕超出區塊左緣')
            self.assertGreaterEqual(topLeft.y(), margin, '按鈕超出區塊上緣')
            self.assertLessEqual(bottomRight.x(),
                                 section.width() - margin,
                                 '按鈕超出區塊右緣')
            self.assertLessEqual(bottomRight.y(),
                                 section.height() - margin,
                                 '按鈕超出區塊下緣')
        self.assertGreater(
            self.box.runButton.mapTo(
                section, self.box.runButton.rect().topLeft()).y(),
            self.box.prefixEdit.mapTo(
                section, self.box.prefixEdit.rect().bottomLeft()).y(),
            '按鈕列應在參數表下方')
        self.assertEqual(
            self.box.runButton.mapTo(section, self.box.runButton.rect().topLeft()).y(),
            self.box.resetButton.mapTo(section, self.box.resetButton.rect().topLeft()).y(),
            '兩顆按鈕應在同一列')

    def test_conversion_separator_is_inside_group_between_form_and_buttons(self):
        """「轉換選項」框內有一條框架水平分隔線，位於表單下方、按鈕列上方。"""
        section = self.box.conversionOptionsSection
        separators = section.findChildren(self.ThUiSeparationLine)
        self.assertEqual(
            len(separators), 1,
            '「轉換選項」框內應有且只有一條 ThUiSeparationLine')
        separator = separators[0]
        self.assertIs(separator, self.box.optionsSeparator)
        self.assertIs(separator.parentWidget(), section,
                      '分隔線必須直接屬於「轉換選項」QGroupBox')
        self.assertTrue(section.isAncestorOf(separator))
        self.assertEqual(separator.objectName(), 'spLine',
                         '分隔線要沿用框架 spLine 共用 QSS')
        self.assertEqual(
            separator.frameShape(), self.QtWidgets.QFrame.HLine,
            '分隔線應為水平線')
        self.assertTrue(separator.isVisible())

        margin = 4 * self.ThUiConfig.pxSize
        topLeft = separator.mapTo(section, separator.rect().topLeft())
        bottomRight = separator.mapTo(section, separator.rect().bottomRight())
        self.assertGreaterEqual(topLeft.x(), margin, '分隔線超出區塊左緣')
        self.assertGreaterEqual(topLeft.y(), margin, '分隔線超出區塊上緣')
        self.assertLessEqual(bottomRight.x(), section.width() - margin,
                             '分隔線超出區塊右緣')
        self.assertLessEqual(bottomRight.y(), section.height() - margin,
                             '分隔線超出區塊下緣')
        runLeft = self.box.runButton.mapTo(
            section, self.box.runButton.rect().topLeft()).x()
        resetRight = self.box.resetButton.mapTo(
            section, self.box.resetButton.rect().topRight()).x()
        self.assertEqual(topLeft.x(), runLeft,
                         '分隔線左緣應與按鈕列左緣對齊')
        self.assertEqual(bottomRight.x(), resetRight,
                         '分隔線右緣應與按鈕列右緣對齊')

        formBottom = self.box.prefixEdit.mapTo(
            section, self.box.prefixEdit.rect().bottomLeft()).y()
        buttonTop = self.box.runButton.mapTo(
            section, self.box.runButton.rect().topLeft()).y()
        self.assertGreater(topLeft.y(), formBottom,
                           '分隔線應在參數表下方')
        self.assertLess(bottomRight.y(), buttonTop,
                        '分隔線應在「轉換選取／重置」按鈕列上方')
        self.assertLessEqual(buttonTop - bottomRight.y(),
                             4 * self.ThUiConfig.pxSize,
                             '分隔線與按鈕列間距不應過大')
        # 分隔線不屬於「曲線頂點選取」框
        self.assertEqual(
            self.box.curveEndpointSection.findChildren(
                self.ThUiSeparationLine), [],
            '「曲線頂點選取」框不應有分隔線')

    # ------------------------------------------------------------ 曲線端點選取

    def test_curve_endpoint_buttons_exist_and_follow_framework(self):
        """工具列有「選取頭頂點」「選取尾頂點」，用框架按鈕、尺寸與既有按鈕一致。"""
        from thRigToolsFiles.rig.ui.widgets import ThUiAppPushButton
        head = self.box.selectHeadButton
        tail = self.box.selectTailButton
        self.assertIsInstance(head, ThUiAppPushButton)
        self.assertIsInstance(tail, ThUiAppPushButton)
        self.assertEqual(head.text(), '選取頭頂點')
        self.assertEqual(tail.text(), '選取尾頂點')
        self.assertIn('CV', head.toolTip())
        self.assertIn('CV', tail.toolTip())
        self.assertIn('頭', head.toolTip())
        self.assertIn('尾', tail.toolTip())

        section = self.box.curveEndpointSection
        self.assertIsInstance(section, self.QtWidgets.QGroupBox)
        self.assertEqual(section.title(), '曲線頂點選取')
        self.assertEqual(head.height(), tail.height())
        self.assertEqual(head.height(), self.box.resetButton.height(),
                         '端點按鈕與其他按鈕不同高')
        self.assertLessEqual(abs(head.width() - tail.width()), 1,
                             '兩顆端點按鈕應等寬（允許 1px 版面取整）')
        gap = tail.x() - (head.x() + head.width())
        self.assertEqual(gap, 2 * self.ThUiConfig.pxSize,
                         '按鈕間距應走框架 2px 間距')
        margin = 4 * self.ThUiConfig.pxSize
        self.assertGreaterEqual(head.x(), margin)
        self.assertLessEqual(tail.x() + tail.width(),
                             section.width() - margin,
                             '端點按鈕超出區段右緣')

    def test_endpoint_buttons_select_head_and_tail_cvs(self):
        """按「選取頭頂點／尾頂點」把選取的曲線換成對應 CV，並 print 反饋。"""
        cmds.file(new=True, force=True)
        points = CurveEndpointSelectionTest.POINTS12
        curve = cmds.curve(name='ui_curve', degree=3, point=points)
        shape = cmds.listRelatives(
            curve, shapes=True, type='nurbsCurve', fullPath=True)[0]

        cmds.select(curve, replace=True)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.selectTailButton.click()
            self._settleF()
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(selected, ['ui_curve.cv[11]'])
        text = out.getvalue()
        self.assertIn('[thHairCard2Curve]', text)
        self.assertIn('尾頂點', text)
        self.assertIn('1', text)
        assertPointsAlmostEqualF(
            self, cmds.pointPosition(shape + '.cv[11]', world=True),
            points[-1])

        cmds.select(curve, replace=True)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.selectHeadButton.click()
            self._settleF()
        selected = cmds.ls(selection=True, flatten=True)
        self.assertEqual(selected, ['ui_curve.cv[0]'])
        text = out.getvalue()
        self.assertIn('[thHairCard2Curve]', text)
        self.assertIn('頭頂點', text)
        self.assertIn('1', text)

    def test_endpoint_button_without_curve_keeps_selection_and_reports(self):
        """沒有曲線時按按鈕：原本選取不變、print 清楚訊息、不出例外。"""
        cmds.file(new=True, force=True)
        cube = cmds.polyCube(name='ui_cube')[0]
        cmds.select(cube, replace=True)
        before = cmds.ls(selection=True, long=True)
        out = io.StringIO()
        with mock.patch.object(cmds, 'warning'):
            with redirect_stdout(out):
                self.box.selectHeadButton.click()
                self._settleF()
        self.assertEqual(cmds.ls(selection=True, long=True), before)
        text = out.getvalue()
        self.assertIn('[thHairCard2Curve]', text)
        self.assertIn('沒有 NURBS 曲線', text)

    def test_curve_endpoint_section_is_the_last_section(self):
        """「曲線頂點選取」是最後一個區段（在表單、按鈕、說明等之後）。"""
        layout = self.box.layout
        widgets = []
        for index in range(layout.count()):
            item = layout.itemAt(index)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widgets.append(widget)
        self.assertTrue(widgets, '面板 layout 沒有任何控件')
        self.assertIs(widgets[-1], self.box.curveEndpointSection,
                      '最後一個控件不是「曲線頂點選取」區段')
        sections = [w for w in widgets
                    if isinstance(w, self.QtWidgets.QGroupBox)]
        self.assertIs(sections[-1], self.box.curveEndpointSection,
                      '最後一個 QGroupBox 不是「曲線頂點選取」區段')
        self.assertIn(self.box.helpLabel, widgets)
        self.assertLess(widgets.index(self.box.helpLabel),
                        widgets.index(self.box.curveEndpointSection),
                        '說明文字應在曲線頂點選取之前')
        formGroup = self.box.formLayout.parentWidget()
        self.assertLess(widgets.index(formGroup),
                        widgets.index(self.box.curveEndpointSection),
                        '轉換選項應在曲線頂點選取之前')
        self.assertGreater(
            self.box.curveEndpointSection.y(),
            self.box.helpLabel.y() + self.box.helpLabel.height(),
            '曲線頂點選取區段應位於說明文字下方')

    def test_status_and_result_widgets_are_removed(self):
        """面板不再有狀態／錯誤文字標籤與結果摘要框。"""
        self.assertFalse(hasattr(self.box, 'statusLabel'),
                         'statusLabel 控件應已移除')
        self.assertFalse(hasattr(self.box, 'resultEdit'),
                         'resultEdit 摘要框應已移除')
        self.assertEqual(
            self.box.findChildren(self.QtWidgets.QPlainTextEdit), [],
            '面板不應再有結果摘要框（QPlainTextEdit）')
        self.assertEqual(
            self.box.findChildren(self.QtWidgets.QTextEdit), [],
            '面板不應再有結果摘要框（QTextEdit）')
        labels = [label.text() for label in
                  self.box.findChildren(self.QtWidgets.QLabel)]
        self.assertFalse(any('尚無結果' in text for text in labels),
                         '仍殘留結果摘要框的 placeholder 文字')
        self.assertFalse(
            any('選取髮片 mesh（可多選）後按' in text for text in labels),
            '仍殘留舊狀態列的初始文字控件')
        with open(self.ui.__file__, encoding='utf-8') as handle:
            source = handle.read()
        self.assertNotIn('STATUS_COLOR_', source)
        self.assertNotIn('_statusF', source)
        self.assertNotIn('_setSummaryF', source)

    def test_conversion_prints_feedback_and_creates_curves(self):
        """執行轉換：stdout 有進度／摘要／完成訊息，曲線與群組仍正常建立。"""
        cmds.file(new=True, force=True)
        buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select('Bangs02_lod0_mesh', replace=True)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.runButton.click()
            self._settleF()
        text = out.getvalue()
        self.assertIn('[thHairCard2Curve]', text)
        self.assertIn('轉換中', text)
        self.assertIn('Bangs02_lod0_mesh', text)
        self.assertIn('Bangs02_lod0_mesh_NURBS_grp', text)
        self.assertIn('長度', text)
        self.assertIn('離卡面', text)
        self.assertIn('合計：1 個 mesh、1 條曲線', text)
        self.assertIn('完成：1 個 mesh、共 1 條曲線', text)
        self.assertTrue(cmds.objExists('Bangs02_lod0_mesh_NURBS_grp'))
        curves = cmds.listRelatives(
            'Bangs02_lod0_mesh_NURBS_grp', children=True) or []
        self.assertEqual(len(curves), 1)

    def test_reset_and_empty_selection_print_without_errors(self):
        """重置與空選取只 print 訊息，不存取已移除的狀態／摘要控件。"""
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        out = io.StringIO()
        with redirect_stdout(out):
            self.box.resetButton.click()
            self.box.runButton.click()
            self._settleF()
        text = out.getvalue()
        self.assertIn('[thHairCard2Curve]', text)
        self.assertIn('已重置選項', text)
        self.assertIn('沒有選取', text)

    # ------------------------------------------------------------ scalp 列
    def test_scalp_row_is_one_compound_control(self):
        """scalp 列＝唯讀 line edit ＋ 小按鈕，都在同一個欄位格裡、不撐高列。"""
        rows = self._rowsF()
        cell = rows[3][2]
        edit = self.box.scalpEdit.geometry()
        pick = self.box.pickButton.geometry()

        self.assertTrue(self.box.scalpEdit.isReadOnly(), 'scalp 欄位應為唯讀')
        self.assertGreaterEqual(edit.x(), cell.x(), 'line edit 跑出欄位格')
        self.assertGreaterEqual(pick.x(), edit.x() + edit.width(),
                                '按鈕壓到 line edit')
        self.assertLessEqual(pick.x() + pick.width(), cell.x() + cell.width(),
                             '按鈕超出欄位格右緣')
        self.assertEqual(edit.height(), pick.height(), '按鈕與 line edit 不同高')
        self.assertEqual(cell.height(), rows[0][2].height(),
                         'scalp 列比其他列高（按鈕撐高了列）')
        self.assertGreater(edit.width(), pick.width(),
                           'line edit 被按鈕擠成一小截')
        self.assertEqual(self.box.pickButton.text(), '用選取')
        self.assertTrue(self.box.pickButton.toolTip().strip(),
                        '「用選取」沒有 tooltip')
        self.assertLessEqual(self.box.pickButton.width(),
                             self.ThUiConfig.pxF(64),
                             '按鈕太寬，失去「窄按鈕」的目的')

    def test_scalp_autofill_from_single_selection(self):
        """開窗時剛好選一個物件 → 自動填進 scalp；不是一個就不動。"""
        cmds.file(new=True, force=True)
        node = cmds.polySphere(name='head_geo')[0]
        cmds.select(node, replace=True)
        box = self.ui.ThUiToolBoxHairCard2Curve(None, True)
        try:
            self.assertEqual(box.scalpEdit.text(), 'head_geo')
        finally:
            box.deleteLater()

        cmds.polySphere(name='other_geo')
        cmds.select(['head_geo', 'other_geo'], replace=True)
        box = self.ui.ThUiToolBoxHairCard2Curve(None, True)
        try:
            self.assertEqual(box.scalpEdit.text(), self.ui.h2c.DEFAULT_SCALP,
                             '選了兩個物件時不該自動填')
        finally:
            box.deleteLater()

    def test_scalp_autofill_gated_for_embedded_and_manual(self):
        cmds.file(new=True, force=True)
        a = cmds.polySphere(name='scalp_a')[0]
        b = cmds.polySphere(name='scalp_b')[0]
        # 嵌入一般 QWidget（主工具分頁）時不自動填
        cmds.select(a, replace=True)
        host = self.QtWidgets.QWidget()
        hostLayout = self.QtWidgets.QVBoxLayout(host)
        box = self.ui.ThUiToolBoxHairCard2Curve(hostLayout, True)
        try:
            self.assertEqual(box.scalpEdit.text(), self.ui.h2c.DEFAULT_SCALP)
            box._pickScalpF()
            cmds.select(b, replace=True)
            box._syncScalpFromSelectionF()
            self.assertEqual(box.scalpEdit.text(), 'scalp_a',
                             '已手動設定的 scalp 不可被後續選取覆蓋')
        finally:
            box.deleteLater()
            host.deleteLater()
        # 獨立開窗：單一選取仍會自動填，但非預設值不可被 showEvent 覆蓋
        cmds.select(b, replace=True)
        standalone = self.ui.ThUiToolBoxHairCard2Curve(None, True)
        try:
            self.assertEqual(standalone.scalpEdit.text(), 'scalp_b')
            standalone.scalpEdit.setText('manual_scalp')
            standalone._syncScalpFromSelectionF()
            self.assertEqual(standalone.scalpEdit.text(), 'manual_scalp')
        finally:
            standalone.deleteLater()

    def test_scalp_autofill_skips_selected_hair_card_mesh(self):
        cmds.file(new=True, force=True)
        card = buildQuadCardF('Bangs02_lod0_mesh')
        cmds.select(card, replace=True)
        box = self.ui.ThUiToolBoxHairCard2Curve(None, True)
        try:
            self.assertEqual(
                box.scalpEdit.text(), self.ui.h2c.DEFAULT_SCALP,
                '選到髮片 mesh transform 時不該把它自動填成 scalp')
        finally:
            box.deleteLater()
        # 一般頭部 mesh（polySphere）單選仍可自動填 scalp
        head = cmds.polySphere(name='head_geo')[0]
        cmds.select(head, replace=True)
        box2 = self.ui.ThUiToolBoxHairCard2Curve(None, True)
        try:
            self.assertEqual(box2.scalpEdit.text(), 'head_geo')
        finally:
            box2.deleteLater()

    def test_prefix_field_is_empty_with_placeholder(self):
        """檔名前綴是空的欄位，提示文字用 placeholder，不是欄位的值。"""
        self.assertEqual(self.box.prefixEdit.text(), '')
        self.assertTrue(self.box.prefixEdit.placeholderText().strip(),
                        'placeholder 是空的')

    # ------------------------------------------------------------ 說明文字與底部區段

    def test_help_and_endpoint_section_fit_inside_window(self):
        """說明文字與最底部的曲線頂點選取區段都在視窗內（預設與 -20% 寬）。"""
        self._assertBottomContentInsideWindowF('預設寬度')
        self._restoreSizeF()
        narrow = int(round(self.window.width() * 0.8))
        self._resizeWindowF(narrow, self.window.height())
        self.assertEqual(self.window.width(), narrow,
                         '視窗無法縮到 -20%%（最小寬 %d）' % self.window.minimumWidth())
        self._assertBottomContentInsideWindowF('-20%% 寬度（%dpx）' % narrow)

    def _assertBottomContentInsideWindowF(self, tag):
        label = self.box.helpLabel
        self.assertGreater(label.width(), 0, 'helpLabel 沒有寬度（%s）' % tag)
        need = label.heightForWidth(label.width())
        self.assertLessEqual(
            need, label.height() + 1,
            'helpLabel 需要 %dpx 高，實際只有 %dpx（%s）'
            % (need, label.height(), tag))
        bottom = self._bottomInWindowF(label)
        self.assertLessEqual(
            bottom, self.window.height(),
            'helpLabel 底邊 %dpx 超出視窗高度 %dpx（%s）'
            % (bottom, self.window.height(), tag))
        section = self.box.curveEndpointSection
        self.assertGreater(section.width(), 0,
                           '曲線頂點選取區段沒有寬度（%s）' % tag)
        sectionBottom = self._bottomInWindowF(section)
        self.assertLessEqual(
            sectionBottom, self.window.height(),
            '曲線頂點選取區段底邊 %dpx 超出視窗高度 %dpx（%s）'
            % (sectionBottom, self.window.height(), tag))

    def test_window_can_shrink_twenty_percent(self):
        """視窗可以縮到 -20%，且跟主工具「+」一樣有 AlwaysOn 垂直滾動區。"""
        from thRigToolsFiles.rig.ui.widgets import (
            QtCore, ThUiScrollAreaWithAnimation)
        narrow = int(round(self.window.width() * 0.8))
        self.assertLessEqual(self.window.minimumWidth(), narrow,
                             '最小寬度 %d 比 -20%% 還寬' % self.window.minimumWidth())
        scrollAreas = self.window.findChildren(ThUiScrollAreaWithAnimation)
        self.assertEqual(len(scrollAreas), 1,
                         '獨立視窗要包在 ThUiScrollAreaWithAnimation')
        self.assertEqual(scrollAreas[0].verticalScrollBarPolicy(),
                         QtCore.Qt.ScrollBarAlwaysOn,
                         '垂直滾動條必須 AlwaysOn')

    # ------------------------------------------------------------ 框架一致性

    def test_no_local_group_title_override(self):
        """不在本檔覆寫 QGroupBox::title（標題置中由共用 QSS 決定）。"""
        with open(self.ui.__file__, encoding='utf-8') as handle:
            source = handle.read()
        self.assertNotIn('QGroupBox::title', source,
                         '本檔不該自己改 group box 標題樣式')
        self.assertNotIn('subcontrol-position', source,
                         '本檔不該自己改 group box 標題位置')
        self.assertNotIn('QGridLayout', source,
                         '表單要用框架的 ThUiFormLayout，不是自製 grid')
        self.assertNotIn('class _ThUi', source,
                         '不要私自子類框架 widget（要客製就回報框架）')

    def test_user_strings_go_through_semantic_key_catalog(self):
        """UI 文案全部在語意 key catalog，程式碼不硬寫中文（docstring 除外）。"""
        with open(self.ui.__file__, encoding='utf-8') as handle:
            source = handle.read()
        self.assertEqual(self._rawCjkStringsF(source), [],
                         '有中文字串沒有走語意 key catalog')
        self.assertNotIn('ThLanguage', source)
        self.assertNotIn('QT_TRANSLATE_NOOP', source)

    def test_raw_string_scanner_is_not_vacuous(self):
        """掃描器本身要被驗證：程式碼裡的中文字串一定要抓得到。"""
        sample = "x = '中文'\ny = tr('some.key')\n"
        self.assertEqual(self._rawCjkStringsF(sample), ['中文'])



class _FakeShelfF(object):
    """假 shelf：只實作主工具安裝檔用到的那幾個 mel／cmds 指令。

    mayapy 是 batch 模式，``$gShelfTopLevel`` 這種 UI 全域變數不存在，真的
    shelf 指令跑不起來；這裡用假的 shelf 驗證「跑兩次只有一顆按鈕」，
    真正的 shelf 排版仍要開 Maya 看（安裝檔只加按鈕、不動場景）。
    """

    def __init__(self):
        self.tabs = {'mainShelfLayout': []}
        self.buttons = {}
        self._serial = 0

    # ---------------------------------------------------------- mel 端
    def eval(self, command):
        return 'ShelfTop'

    # ---------------------------------------------------------- cmds 端
    def tabLayout(self, name, *args, **kwargs):
        if kwargs.get('childArray'):
            return ['mainShelfLayout']
        if kwargs.get('selectTab'):
            return 'mainShelfLayout'
        return None

    def shelfLayout(self, name, *args, **kwargs):
        if kwargs.get('childArray'):
            return list(self.tabs.get(name, []))
        return None

    def objectType(self, node):
        return 'shelfButton'

    def shelfButton(self, *args, **kwargs):
        if kwargs.get('q') or kwargs.get('query'):
            button = self.buttons[args[0]]
            if kwargs.get('command'):
                return button.get('command')
            return button.get('annotation')
        self._serial += 1
        name = 'shelfButton%d' % self._serial
        self.buttons[name] = kwargs
        self.tabs['mainShelfLayout'].append(name)
        return name

    def deleteUI(self, name):
        self.buttons.pop(name, None)
        for children in self.tabs.values():
            if name in children:
                children.remove(name)

    def annotationCountF(self, annotation):
        return len([kwargs for kwargs in self.buttons.values()
                    if kwargs.get('annotation') == annotation])


class HairCard2CurveMainInstallerTest(unittest.TestCase):
    """主工具 install.py：跑兩次＝換成最新版，不會多出第二顆 shelf 按鈕；
    髮片轉曲線內建在主工具，按鈕命令要一併清掉它的快取與舊視窗。"""

    def setUp(self):
        import install as installer
        self.installer = installer
        self.fake = _FakeShelfF()

    def test_install_twice_keeps_one_main_button(self):
        with mock.patch.object(self.installer, 'cmds', self.fake), \
                mock.patch.object(self.installer, 'mel', self.fake):
            self.installer.thAddMenusF()
            self.installer.thAddMenusF()
            self.assertEqual(
                self.fake.annotationCountF('TH RIG TOOLS'), 1,
                '重複安裝後 shelf 按鈕數量應為 1，實際：%s' % list(self.fake.buttons))
            self.assertEqual(len(self.fake.buttons), 1)

    def test_install_keeps_other_tools_button(self):
        with mock.patch.object(self.installer, 'cmds', self.fake), \
                mock.patch.object(self.installer, 'mel', self.fake):
            self.fake.shelfButton(
                command='thShowTentacleWaveWindowF()',
                annotation='Tentacle Wave', sourceType='Python',
                parent='mainShelfLayout', label='TentacleWave')
            self.installer.thAddMenusF()
            self.assertEqual(self.fake.annotationCountF('Tentacle Wave'), 1)
            self.assertEqual(self.fake.annotationCountF('TH RIG TOOLS'), 1)

    def test_main_button_clears_haircard_modules_and_closes_old_window(self):
        with mock.patch.object(self.installer, 'cmds', self.fake), \
                mock.patch.object(self.installer, 'mel', self.fake):
            self.installer.thAddMenusF()
            command = next(
                kwargs['command'] for kwargs in self.fake.buttons.values()
                if kwargs.get('annotation') == 'TH RIG TOOLS')
            # command 不再內嵌一大段重載程式，而是每次從磁碟新鮮執行 install.py 的
            # thReloadToolsF；清理清單與關窗邏輯由 install.py 單一來源負責。
            self.assertIn('TH_TOOLS_INSTALL_FILE', command)
            self.assertIn("open(TH_TOOLS_INSTALL_FILE", command)
            self.assertIn('exec(compile(_thInstallSource', command)
            self.assertIn("thReloadToolsF", command)
            with open(self.installer.__file__, encoding='utf-8') as handle:
                installerSource = handle.read()
            for name in ("'thRigToolsFiles.thHairCard2Curve'",
                         "'thRigToolsFiles.thHairCard2CurveUI'"):
                self.assertIn(name, installerSource)
            self.assertIn("delattr(_pkg", installerSource)
            self.assertIn('Hair Card 2 Curve', installerSource)
            self.assertIn('deleteLater()', installerSource)


if __name__ == '__main__':
    # QApplication 要在 maya.standalone 之前建立，否則 mayapy 只剩
    # QGuiApplication，版面測試會 skip。預設用 offscreen，不閃視窗。
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        _QtWidgets = _qtWidgetsF()
        if _QtWidgets is not None and _QtWidgets.QApplication.instance() is None:
            _app = _QtWidgets.QApplication([])
    except Exception:  # pragma: no cover - 沒有 GUI 的平台就讓版面測試自己 skip
        pass
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
