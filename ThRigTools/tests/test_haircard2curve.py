# -*- coding:utf-8 -*-
"""髮片轉曲線（thHairCard2Curve）的行為測試。

測試場景自己用 MFnMesh 建，不讀任何外部檔案：
* 4x20 的四邊形卡片（扁平卡片 → 中軸法）
* 三角截面的管狀卡片（只有兩端是邊界 → 主軸切片法）
* 一張很短的小卡片（驗證 min_len 會跳過）

預期值一律用幾何自己算（卡片長度、CV 到卡面的最近距離），不重用被測模組的
內部函式；所以曲線偏掉、長度不對、群組疊資料都會在這裡轉紅。
"""

import math
import os
import sys
import unittest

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


class _FakeShelfF(object):
    """假 shelf：只實作安裝檔用到的那幾個 mel／cmds 指令。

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
            return self.buttons[args[0]]['annotation']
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


class HairCard2CurveInstallerTest(unittest.TestCase):
    """安裝檔：跑兩次＝換成最新版，不會多出第二顆 shelf 按鈕。"""

    def setUp(self):
        import install_hairCard2Curve
        self.installer = install_hairCard2Curve
        self.fake = _FakeShelfF()

    def test_install_twice_keeps_one_button(self):
        from unittest import mock
        with mock.patch.object(self.installer, 'cmds', self.fake), \
                mock.patch.object(self.installer, 'mel', self.fake):
            self.installer.thAddMenusF()
            self.installer.thAddMenusF()
            self.assertEqual(
                self.fake.annotationCountF(self.installer.SHELF_ANNOTATION), 1,
                '重複安裝後 shelf 按鈕數量應為 1，實際：%s' % list(self.fake.buttons))
            self.assertEqual(len(self.fake.buttons), 1)

    def test_remove_menus_removes_only_own_button(self):
        from unittest import mock
        with mock.patch.object(self.installer, 'cmds', self.fake), \
                mock.patch.object(self.installer, 'mel', self.fake):
            self.installer.thAddMenusF()
            # 別的安裝檔的按鈕（不同 annotation）不能被誤刪
            self.fake.shelfButton(command='', annotation='Tentacle Wave',
                                  sourceType='Python', parent='mainShelfLayout',
                                  label='TentacleWave')
            self.assertEqual(self.installer.thRemoveMenusF(), 1)
            self.assertEqual(self.fake.annotationCountF('Tentacle Wave'), 1)

    def test_required_files_present(self):
        self.assertTrue(self.installer.thCheckFilesF())


if __name__ == '__main__':
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
