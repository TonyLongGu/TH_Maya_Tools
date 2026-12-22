# -*- coding:utf-8 -*-
r"""XGen 髮絲穿插頭皮校正（thXGenScalpClearance）核心與 UI 契約測試。

核心幾何測試用合成資料，不需要 XGen 場景；UI 元件測試需要 QApplication，
在 mayapy 批次模式會 skip，可用 offscreen Qt 實跑：

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\tests\test_xgen_scalp_clearance.py
"""

import ast
import importlib.util
import math
import os
import shutil
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import thRigToolsFiles.thXGenScalpClearance as xsc  # noqa: E402


def _uiF():
    import thRigToolsFiles.thXGenScalpClearanceUI as ui
    return ui

CHECKER_PATH = os.path.join(REPO_DIR, 'docs', 'tools', 'new_tool_check.py')


def _loadCheckerF():
    spec = importlib.util.spec_from_file_location('new_tool_check', CHECKER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sourceF(relPath):
    with open(os.path.join(TH_TOOLS_DIR, relPath), 'r', encoding='utf-8') as handle:
        return handle.read()


class TestCoreGeometryHelpers(unittest.TestCase):
    """不依賴 Maya 場景的純計算 helper。"""

    @classmethod
    def setUpClass(cls):
        try:
            import numpy as np
        except ImportError:
            raise unittest.SkipTest('numpy 不可用')
        cls.np = np

    def test_plane_signed_distance_and_outside_bbox_nan(self):
        np = self.np
        V = np.array([
            [-1.0, -1.0, 0.0],
            [1.0, -1.0, 0.0],
            [1.0, 1.0, 0.0],
            [-1.0, 1.0, 0.0],
        ], dtype=np.float64)
        F = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int32)
        index = xsc._buildMeshIndexF(V, F, np)
        pts = np.array([
            [0.0, 0.0, 0.5],
            [0.0, 0.0, -0.25],
            [10.0, 10.0, 10.0],
        ], dtype=np.float64)
        sd, nrm = xsc._queryShapeF(pts, index, np)
        self.assertAlmostEqual(float(sd[0]), 0.5, places=6)
        self.assertAlmostEqual(float(sd[1]), -0.25, places=6)
        self.assertTrue(math.isnan(float(sd[2])))
        self.assertAlmostEqual(float(nrm[0, 2]), 1.0, places=6)
        self.assertAlmostEqual(float(nrm[1, 2]), 1.0, places=6)

    def test_validate_params(self):
        ok, err = xsc._validateParamsF(0.05, True, 0.01, True)
        self.assertIsNone(err)
        self.assertAlmostEqual(ok['margin'], 0.05)
        self.assertTrue(ok['fix_midpoints'])
        self.assertTrue(ok['fix_roots'])
        self.assertIsNotNone(xsc._validateParamsF(-0.1, True, 0.01, True)[1])
        self.assertIsNotNone(xsc._validateParamsF(float('nan'), True, 0.01, True)[1])
        self.assertIsNotNone(xsc._validateParamsF(0.05, True, -1.0, True)[1])

    def test_match_converted_curves_unique_and_noisy(self):
        np = self.np
        rng = np.random.RandomState(7)
        P = rng.rand(30, 6, 3).astype(np.float64)
        picked = np.array([21, 3, 17, 0, 9], dtype=np.int64)
        centers = P[picked].copy()
        centers += rng.randn(*centers.shape) * 1e-6
        matched = xsc._matchConvertedCurvesF(centers, P, np)
        self.assertIsNotNone(matched)
        self.assertEqual(sorted(matched.tolist()), sorted(picked.tolist()))

    def test_match_converted_curves_rejects_ambiguous_duplicate(self):
        np = self.np
        rng = np.random.RandomState(11)
        P = rng.rand(5, 4, 3).astype(np.float64)
        P[2] = P[1]  # 完全重複的曲線無法唯一匹配
        centers = P[[0, 1]].copy()
        self.assertIsNone(xsc._matchConvertedCurvesF(centers, P, np))

    def test_match_converted_curves_rejects_unknown(self):
        np = self.np
        rng = np.random.RandomState(13)
        P = rng.rand(8, 4, 3).astype(np.float64)
        centers = P[[1, 2]].copy()
        centers[0, 1, 0] += 0.5
        self.assertIsNone(xsc._matchConvertedCurvesF(centers, P, np))

    def test_unique_abc_path_never_overwrites(self):
        tmp = tempfile.mkdtemp(prefix='thxgsc_test_')
        try:
            first = xsc._allocateUniqueAbcPathF(tmp, '/some/where/base.abc', 'Fringe', '20260101_000000')
            self.assertTrue(first.endswith('.abc'))
            self.assertIn('base_Clearance_Fringe_20260101_000000', os.path.basename(first))
            with open(first, 'wb') as handle:
                handle.write(b'x')
            second = xsc._allocateUniqueAbcPathF(tmp, '/some/where/base.abc', 'Fringe', '20260101_000000')
            self.assertNotEqual(first, second)
            self.assertFalse(os.path.exists(second))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_message_key_normalization(self):
        self.assertEqual(
            xsc._normalizeMessageKeyF('scalp_missing'),
            'xgen_scalp_clearance.core.message.scalp_missing')
        self.assertEqual(
            xsc._normalizeMessageKeyF('xgen_scalp_clearance.ui.apply'),
            'xgen_scalp_clearance.ui.apply')


class TestUiContract(unittest.TestCase):

    def test_exports_and_window_functions(self):
        ui = _uiF()
        self.assertIn('ThUiToolBoxXGenScalpClearance', ui.__all__)
        self.assertIn('thShowXGenScalpClearanceWindowF', ui.__all__)
        self.assertIn('thCloseXGenScalpClearanceWindowF', ui.__all__)
        self.assertTrue(issubclass(ui.ThUiToolBoxXGenScalpClearance, ui.ThUiToolBox))
        self.assertTrue(callable(ui.thShowXGenScalpClearanceWindowF))
        self.assertTrue(callable(ui.thCloseXGenScalpClearanceWindowF))
        self.assertTrue(ui.WINDOW_TITLE)
        self.assertEqual(ui.TOOL_LOG_PREFIX, '[thXGenScalpClearance]')

    def test_new_tool_checker_passes_prototype(self):
        checker = _loadCheckerF()
        core = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thXGenScalpClearance.py')
        ui_path = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thXGenScalpClearanceUI.py')
        errors = checker.checkFilesF(core, ui_path, repoRoot=REPO_DIR, stage='auto')
        self.assertEqual(errors, [])

    def test_no_hardcoded_cjk_in_executable_strings(self):
        checker = _loadCheckerF()
        for rel in ('thRigToolsFiles/thXGenScalpClearance.py',
                    'thRigToolsFiles/thXGenScalpClearanceUI.py'):
            source = _sourceF(rel)
            self.assertEqual(checker.findRawCjkStringsF(source), [], rel)

    def test_core_public_api_docstring_and_all(self):
        self.assertIn('用途', xsc.__doc__)
        self.assertIn('用法', xsc.__doc__)
        self.assertIn('不做的事', xsc.__doc__)
        for name in ('thXgenScalpClearanceDiscoverF',
                     'thXgenScalpClearanceInspectF',
                     'thXgenScalpClearanceApplyF',
                     'thXgenScalpClearanceRestoreF'):
            self.assertIn(name, xsc.__all__)
            self.assertTrue(callable(getattr(xsc, name)))

    def test_catalog_form_labels_colon_and_pick_button_symbol(self):
        import json
        base = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'files', 'languages')
        label_keys = (
            'xgen_scalp_clearance.ui.scalp',
            'xgen_scalp_clearance.ui.scope',
            'xgen_scalp_clearance.ui.margin',
            'xgen_scalp_clearance.ui.midpoints',
            'xgen_scalp_clearance.ui.roots',
        )
        for lang in ('zh_TW', 'zh_CN', 'en'):
            with open(os.path.join(base, lang + '.json'), encoding='utf-8') as handle:
                data = json.load(handle)
            for key in label_keys:
                value = data.get(key, '')
                self.assertTrue(value.endswith(':'), '%s %s=%r' % (lang, key, value))
                self.assertFalse(value.endswith('\uff1a'))
            self.assertEqual(data.get('xgen_scalp_clearance.ui.pick_selection'), '<')
            self.assertTrue(data.get('xgen_scalp_clearance.ui.pick_selection_accessible', '').strip())
            self.assertTrue(data.get('xgen_scalp_clearance.ui.pick_selection_tip', '').strip())

    def test_buttons_inside_section_and_separator_between_form_and_buttons(self):
        source = _sourceF('thRigToolsFiles/thXGenScalpClearanceUI.py')
        self.assertLess(source.index('ThUiSeparationLine(\'H\')'),
                        source.index('thUiButtonRowF(layout1,'))
        self.assertIn('ThUiListWidget', source)
        self.assertIn('ThUiSlider', source)
        self.assertLess(source.index('addWidget(self.descList)'),
                        source.index('addWidget(self.listSlider)'))


def _qtWidgetsF():
    try:
        from PySide6 import QtWidgets
    except ImportError:
        try:
            from PySide2 import QtWidgets
        except ImportError:
            return None
    return QtWidgets


class TestUiWidgets(unittest.TestCase):
    """需要 QApplication；mayapy batch 會 skip，offscreen 可實跑。"""

    @classmethod
    def setUpClass(cls):
        cls.QtWidgets = _qtWidgetsF()
        if cls.QtWidgets is None:
            raise unittest.SkipTest('no QtWidgets')
        app = cls.QtWidgets.QApplication.instance()
        if (app is None
                or not isinstance(app, cls.QtWidgets.QApplication)
                or not hasattr(app, 'topLevelWidgets')):
            raise unittest.SkipTest(
                '需要 QApplication（QT_QPA_PLATFORM=offscreen 或 Maya GUI）')
        cls.app = app
        from thRigToolsFiles.rig.ui.widgets import ThUiConfig
        cls.ThUiConfig = ThUiConfig
        cls._origPx = ThUiConfig.pxSize
        cls._hosts = []

    @classmethod
    def tearDownClass(cls):
        for host in getattr(cls, '_hosts', []):
            try:
                host.close()
                host.deleteLater()
            except RuntimeError:
                pass
        if getattr(cls, 'app', None) is not None:
            cls.app.processEvents()
        if getattr(cls, 'ThUiConfig', None) is not None:
            cls.ThUiConfig.setPxSizeF(cls._origPx)

    def _makePanelF(self, pxSize=1):
        QtWidgets = self.QtWidgets
        self.ThUiConfig.setPxSizeF(pxSize)
        host = QtWidgets.QWidget()
        self.ThUiConfig.applyThemeF(host)
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        host.setLayout(layout)
        ui = _uiF()
        box = ui.ThUiToolBoxXGenScalpClearance(layout, True)
        self._hosts.append(host)
        host.show()
        for _ in range(3):
            self.app.processEvents()
        return box, host

    def test_panel_fits_main_281_width_and_scales(self):
        ui = _uiF()
        box, host = self._makePanelF(1)
        self.assertLessEqual(box.minimumSizeHint().width(), 281)
        expected1 = self.ThUiConfig.pxF(ui.SPIN_WIDTH)
        self.assertEqual(box.marginSpin.maximumWidth(), expected1)
        self.assertEqual(box.midpointSpin.maximumWidth(), expected1)
        self.assertEqual(box.marginSpin.maximumWidth(),
                         box.midpointSpin.maximumWidth())
        box2, host2 = self._makePanelF(2)
        self.assertEqual(box2.marginSpin.maximumWidth(), ui.SPIN_WIDTH * 2)
        self.assertEqual(box2.midpointSpin.maximumWidth(), ui.SPIN_WIDTH * 2)
        self.assertGreaterEqual(box2.minimumSizeHint().width(),
                                int(box.minimumSizeHint().width() * 1.8))

    def test_pick_button_is_compact_lt_with_tooltip_and_accessible_name(self):
        box, _host = self._makePanelF(1)
        button = box.pickButton
        self.assertEqual(button.text(), '<')
        self.assertTrue(button.toolTip().strip())
        self.assertTrue(button.accessibleName().strip())
        self.assertNotEqual(button.accessibleName().strip(), '<')
        self.assertLessEqual(button.width(), 24)
        self.assertLess(button.width(), button.height() + 8)
        # 與同列輸入框同高（控件高度一致）
        self.assertEqual(button.height(), box.scalpEdit.height())

    def _formGeometryF(self, box):
        from thRigToolsFiles.rig.ui.widgets import QtCore
        form = box.formLayout
        formWidget = form.parentWidget()
        origin = formWidget.mapTo(box, QtCore.QPoint(0, 0))
        rows = []
        for i in range(form.rowCount()):
            li = form.itemAt(i, self.QtWidgets.QFormLayout.LabelRole)
            fi = form.itemAt(i, self.QtWidgets.QFormLayout.FieldRole)
            label = li.widget()
            lp = label.mapTo(box, QtCore.QPoint(0, 0))
            lg = label.geometry()
            fg = fi.geometry()
            rows.append({
                'label': label.text(),
                'label_right': lp.x() + lg.width(),
                'field_x': origin.x() + fg.x(),
                'field_y': origin.y() + fg.y(),
                'field_h': fg.height(),
            })

        def pos(widget):
            p = widget.mapTo(box, QtCore.QPoint(0, 0))
            g = widget.geometry()
            return (p.x(), p.y(), g.width(), g.height())

        return rows, {
            'marginSpin': pos(box.marginSpin),
            'midpointSpin': pos(box.midpointSpin),
            'midpointCheck': pos(box.midpointCheck),
            'rootCheck': pos(box.rootCheck),
        }

    def test_last_three_rows_alignment_and_uniform_geometry(self):
        ui = _uiF()
        box, _host = self._makePanelF(1)
        rows, fields = self._formGeometryF(box)
        self.assertEqual(len(set(r['label_right'] for r in rows)), 1,
                         '屬性標籤要共用右緣：%s' % [r['label_right'] for r in rows])
        self.assertTrue(all(r['label'].endswith(':') for r in rows))
        self.assertEqual(len(set(r['field_x'] for r in rows)), 1,
                         '欄位要共用左緣：%s' % [r['field_x'] for r in rows])
        self.assertEqual(len(set(r['field_h'] for r in rows[2:5])), 1)
        gaps = [rows[i + 1]['field_y'] - rows[i]['field_y'] for i in range(2, 4)]
        self.assertEqual(len(set(gaps)), 1, '列間距要一致：%s' % gaps)
        ms = fields['marginSpin']
        mp = fields['midpointSpin']
        mc = fields['midpointCheck']
        rc = fields['rootCheck']
        self.assertEqual(ms[2], mp[2], '兩個數值欄同寬')
        self.assertEqual(ms[2], self.ThUiConfig.pxF(ui.SPIN_WIDTH))
        self.assertEqual(ms[0], rows[2]['field_x'], '安全距離欄位靠左')
        self.assertEqual(mc[0], rows[3]['field_x'], '段中點修正開關靠左')
        self.assertEqual(rc[0], rows[4]['field_x'], '固定髮根開關靠左')
        self.assertGreater(mp[0], mc[0] + mc[2], '段中點數值欄在開關右側')
        self.assertEqual(mp[0] - (mc[0] + mc[2]),
                         2 * self.ThUiConfig.pxSize,
                         '段中點開關與數值欄間距一致')
        self.assertFalse(hasattr(box, 'midpointSeparator'),
                         '段中點列不應再有垂直分隔線')
        heights = [w.height() for w in box._formControlWidgetsF()]
        self.assertEqual(len(set(heights)), 1, '控件高度要一致：%s' % heights)

    def test_defaults_and_reset(self):
        box, _host = self._makePanelF(1)
        self.assertAlmostEqual(float(box.marginSpin.value()), 0.05, places=6)
        self.assertTrue(box.midpointCheck.isChecked())
        self.assertAlmostEqual(float(box.midpointSpin.value()), 0.01, places=6)
        self.assertTrue(box.rootCheck.isChecked())
        self.assertEqual(box.scopeCombo.currentData(), xsc.SCOPE_ALL)
        box.marginSpin.setValue(0.2)
        box.midpointCheck.setChecked(False)
        box.rootCheck.setChecked(False)
        box.scopeCombo.setCurrentIndex(2)
        box._resetF()
        self.assertAlmostEqual(float(box.marginSpin.value()), 0.05, places=6)
        self.assertTrue(box.midpointCheck.isChecked())
        self.assertAlmostEqual(float(box.midpointSpin.value()), 0.01, places=6)
        self.assertTrue(box.rootCheck.isChecked())
        self.assertEqual(box.scopeCombo.currentData(), xsc.SCOPE_ALL)

    def test_window_wrapper_reuses_and_closes(self):
        ui = _uiF()
        parent = self.QtWidgets.QWidget()
        self._hosts.append(parent)
        win = ui.thShowXGenScalpClearanceWindowF(parent=parent)
        self.assertIsInstance(win, ui.ThUiOther)
        self.assertTrue(win.windowTitle().startswith(ui.WINDOW_TITLE))
        self.assertIsInstance(win.toolBox, ui.ThUiToolBoxXGenScalpClearance)
        self.assertFalse(win.toolBox.topBotton.isHidden())
        win2 = ui.thShowXGenScalpClearanceWindowF(parent=parent)
        self.assertIs(win, win2)
        ui.thCloseXGenScalpClearanceWindowF()
        self.app.processEvents()
        ui.thCloseXGenScalpClearanceWindowF()


if __name__ == '__main__':
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    try:
        _widgets = _qtWidgetsF()
        if _widgets is not None and _widgets.QApplication.instance() is None:
            _app = _widgets.QApplication([])
    except Exception:
        pass
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
