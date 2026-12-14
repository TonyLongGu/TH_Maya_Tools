# -*- coding:utf-8 -*-
r"""髮片轉曲線（thHairCard2Curve）的行為測試。

測試場景自己用 MFnMesh 建，不讀任何外部檔案：
* 4x20 的四邊形卡片（扁平卡片 → 中軸法）
* 三角截面的管狀卡片（只有兩端是邊界 → 主軸切片法）
* 一張很短的小卡片（驗證 min_len 會跳過）

預期值一律用幾何自己算（卡片長度、CV 到卡面的最近距離），不重用被測模組的
內部函式；所以曲線偏掉、長度不對、群組疊資料都會在這裡轉紅。

另外有一組「版面契約」測試（HairCard2CurveLayoutTest）：參數表必須是真正的
兩欄表格——標籤同 x 同寬、欄位同 x 同寬同高、說明文字不被視窗底邊切掉。
這組要能建 Qt widget 才跑得起來：Maya GUI 直接跑，或 mayapy 用 offscreen Qt
（**QApplication 要在 maya.standalone.initialize 之前建立**）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_haircard2curve.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，建不了 widget，這組會 skip
（不是通過，是那條路徑測不到），其餘測試照跑。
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
    """版面契約：參數表是兩欄表格，不是手擺座標。

    量的是真的 ``geometry()``（不是 sizeHint），所以「標籤被擠歪、spin box
    只有 58px、說明文字被視窗底邊切掉」這些都會在這裡轉紅。
    """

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
        cls.ui = ui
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

    def _labelGeometryF(self):
        return [(label.text(), label.geometry().x(), label.geometry().width())
                for label in self.box._fieldLabels]

    def _bottomInWindowF(self, widget):
        topLeft = widget.mapTo(self.window, widget.rect().topLeft())
        return topLeft.y() + widget.height()

    def _restoreSizeF(self):
        width, height = self.window.width(), self.window.height()
        self.addCleanup(self._resizeWindowF, width, height)

    def _resizeWindowF(self, width, height):
        self.window.resize(width, height)
        self._settleF()

    # ------------------------------------------------------------ 兩欄

    def test_label_column_has_one_x_and_one_width(self):
        """所有標籤同一個 x、同一個寬度（不是每列各自貼左／貼右）。"""
        rows = self._labelGeometryF()
        self.assertEqual(len(rows), 5, rows)
        xs = {row[1] for row in rows}
        widths = {row[2] for row in rows}
        self.assertEqual(len(xs), 1,
                         '標籤欄的 x 不一致（每一列各自貼邊就是這個症狀）: %s' % (rows,))
        self.assertEqual(len(widths), 1, '標籤欄的寬度不一致: %s' % (rows,))

    def test_widest_label_fits_without_clipping(self):
        """最長的那個標籤（scalp 物件:）文字寬 <= 配置寬，左右都不會被切。"""
        widest = max(self.box._fieldLabels, key=self.box._textWidthF)
        need = self.box._textWidthF(widest)
        self.assertLessEqual(
            need, widest.width(),
            '標籤 %r 需要 %dpx，只配置 %dpx → 會被截字'
            % (widest.text(), need, widest.width()))

    def test_field_column_has_one_x_width_and_height(self):
        """所有輸入控件同一個 x、寬度、高度（spin box 不再另外一個寬）。"""
        fields = self.box._fields
        self.assertEqual(len(fields), 5)
        xs = {field.geometry().x() for field in fields}
        widths = {field.geometry().width() for field in fields}
        heights = {field.geometry().height() for field in fields}
        self.assertEqual(len(xs), 1, '欄位欄的 x 不一致: %s'
                         % [(type(f).__name__, f.geometry().x()) for f in fields])
        self.assertEqual(len(widths), 1, '欄位欄的寬度不一致: %s'
                         % [(type(f).__name__, f.geometry().width()) for f in fields])
        self.assertEqual(len(heights), 1, '欄位欄的高度不一致: %s'
                         % [(type(f).__name__, f.geometry().height()) for f in fields])

    def test_spin_boxes_use_the_full_field_width(self):
        """兩個 spin box 不再自己一個 58px 的窄框，跟 combo／line edit 一樣寬。"""
        reference = self.box.orientCombo.geometry().width()
        for spin in (self.box.samplesSpin, self.box.minLenSpin):
            self.assertEqual(spin.geometry().width(), reference,
                             '%s 沒有吃到欄位寬度' % type(spin).__name__)

    def test_pick_button_sits_beside_scalp_field(self):
        """「取選取」在同一列右側，line edit 沒有被按鈕擠短。"""
        scalp = self.box.scalpEdit.geometry()
        pick = self.box.pickButton.geometry()
        prefix = self.box.prefixEdit.geometry()
        self.assertEqual(scalp.width(), prefix.width(),
                         'scalp 欄位被按鈕擠窄了：%d vs %d'
                         % (scalp.width(), prefix.width()))
        self.assertGreaterEqual(pick.x(), scalp.x() + scalp.width(),
                                '按鈕壓到 scalp 欄位')
        self.assertEqual(pick.y(), scalp.y(), '按鈕沒有跟 scalp 欄位同一列')

    def test_prefix_field_is_empty_with_placeholder(self):
        """檔名前綴是空的欄位，提示文字用 placeholder，不是欄位的值。"""
        self.assertEqual(self.box.prefixEdit.text(), '')
        self.assertTrue(self.box.prefixEdit.placeholderText().strip(),
                        'placeholder 是空的')

    # ------------------------------------------------------------ 日誌框

    def test_log_has_placeholder_and_sane_height(self):
        log = self.box.resultEdit
        self.assertTrue(log.placeholderText().strip(), '日誌框沒有 placeholder')
        self.assertGreaterEqual(log.minimumHeight(), 80, '日誌框最小高度太小')
        self.assertGreaterEqual(log.height(), log.minimumHeight())

    def test_log_grows_with_the_window(self):
        """空日誌框不再吃掉固定四成：視窗變高時由它吸收多出來的空間。"""
        self._restoreSizeF()
        before = self.box.resultEdit.height()
        self._resizeWindowF(self.window.width(), self.window.height() + 160)
        self.assertGreaterEqual(
            self.box.resultEdit.height(), before + 120,
            '視窗加高 160px，日誌框只長了 %d px（沒有吸收空間）'
            % (self.box.resultEdit.height() - before))

    # ------------------------------------------------------------ 說明文字

    def test_help_and_status_fit_inside_window(self):
        """說明文字整段在視窗內：預設寬度與 -20% 寬度都要成立。"""
        self._assertWrappedLabelsInsideF('預設寬度')
        self._restoreSizeF()
        narrow = int(round(self.window.width() * 0.8))
        self._resizeWindowF(narrow, self.window.height())
        self.assertEqual(self.window.width(), narrow,
                         '視窗無法縮到 -20%%（最小寬 %d）' % self.window.minimumWidth())
        self._assertWrappedLabelsInsideF('-20%% 寬度（%dpx）' % narrow)

    def _assertWrappedLabelsInsideF(self, tag):
        for name in ('helpLabel', 'statusLabel'):
            label = getattr(self.box, name)
            self.assertGreater(label.width(), 0, '%s 沒有寬度（%s）' % (name, tag))
            need = label.heightForWidth(label.width())
            self.assertLessEqual(
                need, label.height() + 1,
                '%s 需要 %dpx 高，實際只有 %dpx（%s）'
                % (name, need, label.height(), tag))
            bottom = self._bottomInWindowF(label)
            self.assertLessEqual(
                bottom, self.window.height(),
                '%s 底邊 %dpx 超出視窗高度 %dpx（%s）'
                % (name, bottom, self.window.height(), tag))

    def test_window_can_shrink_twenty_percent(self):
        """視窗可以縮到 -20%，而且不需要水平捲軸（沒有捲軸區）。"""
        narrow = int(round(self.window.width() * 0.8))
        self.assertLessEqual(self.window.minimumWidth(), narrow,
                             '最小寬度 %d 比 -20%% 還寬' % self.window.minimumWidth())
        scrollAreas = self.window.findChildren(self.QtWidgets.QScrollArea)
        self.assertEqual(len(scrollAreas), 0,
                         '短表單不需要捲軸區（會出現水平捲軸）')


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
