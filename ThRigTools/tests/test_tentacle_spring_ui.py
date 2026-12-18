# -*- coding:utf-8 -*-
"""觸手跟隨模擬 UI（thTentacleSpringUI）的契約與版面測試。

原始碼契約測試不建立 QWidget，在 batch／mayapy 下也能跑；版面測試需要
QApplication，Maya GUI 直接跑，或用 mayapy 的 offscreen Qt（QApplication 要在
maya.standalone.initialize 之前建立）::

    $env:QT_QPA_PLATFORM = "offscreen"
    & mayapy.exe ThRigTools\\tests\\test_tentacle_spring_ui.py

run_tests.py 的 mayapy 環境只有 QGuiApplication，版面測試會 skip。
"""

import inspect
import os
import sys
import unittest

TH_TOOLS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

# 直接以 mayapy 執行本檔時，QApplication 必須在載入 UI 模組前建立，
# 否則 rig._boot 只會拿到 QGuiApplication，offscreen 版面測試全被 skip。
if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    try:
        from PySide6 import QtWidgets as _bootstrapWidgets
    except ImportError:
        try:
            from PySide2 import QtWidgets as _bootstrapWidgets
        except ImportError:
            _bootstrapWidgets = None
    if (_bootstrapWidgets is not None
            and _bootstrapWidgets.QApplication.instance() is None):
        _bootstrapApp = _bootstrapWidgets.QApplication([])

import thRigToolsFiles.thTentacleSpring as ts
import thRigToolsFiles.thTentacleSpringUI as ui
from thRigToolsFiles.rig.ui.widgets import ThUiToolBox


class TestTentacleSpringUi(unittest.TestCase):

    def test_public_names(self):
        for name in ("ThUiToolBoxTentacleSpring",
                     "thShowTentacleSpringWindowF",
                     "thCloseTentacleSpringWindowF"):
            self.assertTrue(hasattr(ui, name), name)
            self.assertIn(name, ui.__all__)

    def test_toolbox_is_thuitoolbox(self):
        # 主工具列靠這個基底類別收進分頁，必須維持子類別關係
        self.assertTrue(issubclass(ui.ThUiToolBoxTentacleSpring, ThUiToolBox))

    def test_toolbox_handlers(self):
        for name in ("refreshF", "_loadSelectionF", "_loadChainF", "_selectChainF",
                     "_installF", "_removeF", "_bakeF", "_clearBakeF",
                     "_writeF", "_enabledChangedF", "_axisChangedF",
                     "_applyPresetF",
                     "_syncAttrsF", "_setChainListF", "_setEnabledStateF",
                     "_statusF", "_selectChainItemF", "_resetF", "_applyStateF",
                     "_installedTextF", "_logF", "_installedSectionF", "_pickerChangedF",
                     "_syncInstalledPickerF", "_removeAllF", "_rescanF"):
            self.assertTrue(callable(getattr(ui.ThUiToolBoxTentacleSpring, name, None)),
                            name)

    def test_field_specs_cover_module_attrs(self):
        defs = ui.attrDefsF()
        for name in ts.ATTR_NAMES:
            self.assertIn(name, defs, name)
        for name, _label, softMin, softMax, _decimals in ui.SPRING_FIELDS:
            kind, _default, low, high = defs[name]
            self.assertEqual(kind, "double", name)
            # 滑桿的常用區間必須落在屬性硬限內，不然 UI 會寫不進去
            self.assertGreaterEqual(softMin, low, name)
            self.assertLessEqual(softMax, high, name)
            self.assertLess(softMin, softMax, name)

    def test_axis_labels_match_module_enum(self):
        self.assertEqual([value for value, _text in ui.AXIS_MODE_LABELS],
                         list(range(len(ts.AXIS_MODES))))
        self.assertEqual(len(ui.AXIS_MODE_LABELS), len(ts.AXIS_MODES))

    def test_list_is_above_its_height_slider(self):
        """全專案版面慣例：清單在上、高度滑桿在下。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._chainSectionF)
        self.assertLess(source.index("self.chainList"),
                        source.index("self.listSlider"))

    def test_slider_range_is_soft_window(self):
        """滑桿走 0–1000；數值框才是硬限（避免高精度調不動）。"""
        source = inspect.getsource(ui._SliderRow)
        self.assertIn("setRange(0, 1000)", source)

    def test_chain_list_numbering(self):
        """清單編號要跟觸手波動一致：兩位數字 01／02，第一列標「（屬性）」。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._setChainListF)
        self.assertIn("spring.ui.tentacle_spring.02d_s_attributes_fmt", source)
        self.assertIn("spring.ui.tentacle_spring.02d_s_fmt", source)

    def test_driver_row_is_read_only(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._driverSectionF)
        self.assertIn("driverLabel", source)
        self.assertIn("spring.ui.tentacle_spring.not_determined_yet", source)
        self.assertNotIn("setEnabled(True)", source)

    def test_bake_disabled_without_motion_source(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._refreshDriverStateF)
        self.assertIn("mode != 'none'", source)
        self.assertIn("thResolveTentacleSpringDriverF", source)

    def test_extend_chain_button(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._chainSectionF)
        self.assertIn("spring.ui.tentacle_spring.extend_downstream", source)
        self.assertIn("_extendChainF", source)

    def test_no_read_without_write_attributes(self):
        """硬性檢查：全檔不得有「只讀不寫」的 self 屬性（rootEdit 那次就是這種）。"""
        import ast
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "thRigToolsFiles", "thTentacleSpringUI.py")
        with open(path, encoding="utf-8") as handle:
            tree = ast.parse(handle.read())
        stores, loads, methods = set(), set(), set()
        for node in ast.walk(tree):
            if (isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "self"):
                (stores if isinstance(node.ctx, ast.Store) else loads).add(node.attr)
            if isinstance(node, ast.FunctionDef):
                methods.add(node.name)
        baseAllow = {"__class__", "layout", "setLayout", "topBotton"}
        orphan = sorted(loads - stores - methods - baseAllow)
        self.assertEqual(orphan, [], "只讀不寫的 self 屬性：%s" % orphan)
        self.assertNotIn("rootEdit", loads | stores)

    def test_maya_scripts_avoid_port_blocking_calls(self):
        """跑在 Maya 指令埠裡的腳本不得有會卡死 port 的阻塞呼叫（看 AST，不看註解）。"""
        import ast
        import inspect
        target = inspect.getsourcefile(ui)
        toolsDir = os.path.abspath(os.path.join(
            os.path.dirname(os.path.dirname(target)), "..", "docs", "tools"))
        guarded = ["l3_smoke_ts_ui.py", "maya_port_repair.py"]
        # thTentacleSpring_selfcheck.py 不列入：它的 cmds.file 只在 mayapy 的
        # `--scene` 分支用到，Maya 內直接 runpy 時不會走到那一行。
        banned = ("processEvents", "cmds.file", "confirmDialog", "promptDialog")
        for name in guarded:
            path = os.path.join(toolsDir, name)
            if not os.path.exists(path):
                continue
            with open(path, encoding="utf-8") as handle:
                tree = ast.parse(handle.read())
            calls = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    try:
                        calls.append(ast.unparse(node.func))
                    except Exception:
                        continue
            for call in calls:
                for token in banned:
                    self.assertNotIn(token, call, "%s: %s" % (name, call))

    def test_window_rebuilds_when_version_changes(self):
        """重載模組後舊視窗不能沿用（否則標題一直停在舊版）。"""
        source = inspect.getsource(ui.thShowTentacleSpringWindowF)
        self.assertIn("tsVersion", source)
        self.assertIn("deleteLater", source)
        close = inspect.getsource(ui.thCloseTentacleSpringWindowF)
        self.assertIn("topLevelWidgets", close)

    def test_no_root_field(self):
        """使用者不該手動填根控制器：介面上不該再有根欄位。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._chainSectionF)
        self.assertNotIn("rootEdit", source)
        self.assertIn("spring.ui.tentacle_spring.load_selection", source)

    def test_install_uses_chain_list_head(self):
        """安裝時屬性的家＝清單第一個（使用者選取順序的第一顆）。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installF)
        self.assertIn("names[0]", source)
        self.assertIn("controls=names", source)

    def test_multi_selection_is_used_as_chain(self):
        """「讀取選取」多選時要直接把選取當鏈清單，不是只取第一個再自動抓。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._loadSelectionF)
        self.assertIn("orderedSelection", source)
        self.assertIn("_setChainListF(selected)", source)
        self.assertIn("thValidateTentacleSpringChainF", source)

    def test_load_selection_follows_scene_selection(self):
        """清單已有東西時，按「讀取選取」要讀**這次選到的**那一顆（2026-11-13 回報）。

        舊行為：單選走 ``_loadChainF()``，根優先用清單第一節 → 永遠抓回舊的鏈。
        """
        loadSel = inspect.getsource(ui.ThUiToolBoxTentacleSpring._loadSelectionF)
        self.assertIn("_loadChainF(selected[0])", loadSel)
        loadChain = inspect.getsource(ui.ThUiToolBoxTentacleSpring._loadChainF)
        # 場景選取要排在清單第一節前面（清單只是備援）
        self.assertLess(loadChain.index("selected[0] if selected"),
                        loadChain.index("names[0]"))

    def test_load_selection_syncs_installed_state(self):
        """讀完鏈要順便重讀安裝狀態，已安裝的鏈按一次就該亮參數區。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._loadChainF)
        self.assertIn("thGetTentacleSpringInfoF", source)
        self.assertIn("_applyStateF", source)

    def test_reset_button_clears_panel_only(self):
        """「重置」＝清單與參數回預設；不得順手拆掉場景裡的安裝（那是「移除」）。"""
        action = inspect.getsource(ui.ThUiToolBoxTentacleSpring._actionSectionF)
        self.assertIn("spring.ui.tentacle_spring.reset", action)
        self.assertIn("_resetF", action)
        reset = inspect.getsource(ui.ThUiToolBoxTentacleSpring._resetF)
        self.assertIn("_setChainListF([])", reset)
        self.assertIn("defaultAttrsF()", reset)
        self.assertIn("_setEnabledStateF(False)", reset)
        self.assertNotIn("thRemoveTentacleSpringF", reset)
        self.assertNotIn("thClearTentacleSpringBakeF", reset)

    def test_action_row_and_separator_live_in_param_group_source(self):
        """三個動作鈕與分隔線接在「參數（存在根控制器上）」框的 layout 裡。"""
        param = inspect.getsource(ui.ThUiToolBoxTentacleSpring._paramSectionF)
        action = inspect.getsource(ui.ThUiToolBoxTentacleSpring._actionSectionF)
        self.assertIn('spring.ui.tentacle_spring.parameters_stored_on_root_controller', param)
        self.assertIn('self._paramLayout = outer', param)
        self.assertIn("ThUiSeparationLine('H')", action)
        self.assertLess(action.index('self.optionsSeparator'),
                        action.index('self.installButton'))
        self.assertIn('self._paramLayout.addWidget(self.optionsSeparator)', action)
        self.assertIn('self._paramLayout.addLayout(layout)', action)
        self.assertNotIn('self.layout.addWidget(self.optionsSeparator)', action)
        self.assertNotIn('self.layout.addLayout(layout)', action)
        self.assertIn('self.layout.addWidget(self.recaptureCheck)', action)

    def test_default_attrs_match_module_defaults(self):
        defaults = ui.defaultAttrsF()
        for name, _kind, default, _low, _high, _nice in ts.ROOT_ATTRS:
            self.assertEqual(defaults[name], default, name)

    def test_panel_state_refresh_from_info(self):
        """沒安裝時要重判驅動來源（以前會留著上一條鏈的字）。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._applyStateF)
        self.assertIn("_refreshDriverStateF", source)
        self.assertIn("updateChain", source)

    def test_remove_only_touches_panel_chain(self):
        """「移除」只拆面板這條；面板這條沒安裝時不得改拆 installed[0]。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._removeF)
        self.assertIn("thGetTentacleSpringInfoF", source)
        self.assertNotIn("installed[0]", source)

    def test_status_color_is_green_and_error_red(self):
        """狀態列顏色要自己指定：全域 QSS 把 annotation 固定成紅色（2026-11-13 回報）。"""
        self.assertEqual(ui.STATUS_COLOR_OK, 'rgb(150,200,170)')
        self.assertEqual(ui.STATUS_COLOR_ERROR, 'rgb(220,150,140)')
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._renderStatusF)
        self.assertIn('setStyleSheet', source)
        self.assertIn('STATUS_COLOR_OK', source)
        self.assertIn('STATUS_COLOR_ERROR', source)

    def test_rescan_does_not_load_selection(self):
        """「重新掃描」只掃安裝，不得把目前選取載進清單（2026-11-13 回報）。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._rescanF)
        self.assertIn('_syncInstalledPickerF', source)
        self.assertNotIn('refreshF', source)
        self.assertIn('scan_result_no_installation_of_this_tool_in_the', source)

    def test_chain_title_shows_installed_state(self):
        """清單有東西 ≠ 已安裝：標題要標 `· 已安裝 N 節` / `· 未安裝`。"""
        state = inspect.getsource(ui.ThUiToolBoxTentacleSpring._setChainGroupStateF)
        self.assertIn('installed_d_joints_fmt', state)
        self.assertIn('not_installed', state)
        apply = inspect.getsource(ui.ThUiToolBoxTentacleSpring._applyStateF)
        self.assertIn('_setChainGroupStateF', apply)

    def test_remove_all_disabled_explains_why(self):
        sync = inspect.getsource(ui.ThUiToolBoxTentacleSpring._syncInstalledPickerF)
        self.assertIn('setEnabled(False)', sync)
        self.assertIn('setKeyText', sync)
        self.assertIn('nothing_is_installed_in_the_scene_so_this_is_dis', sync)

    def test_installed_picker_loads_existing_effect(self):
        """要能從 UI 載入場景裡已裝好的效果（不是只能靠開窗自動挑一套）。"""
        section = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installedSectionF)
        self.assertIn('effects_installed_in_scene', section)
        self.assertIn('_syncInstalledPickerF', section)
        self.assertIn('_pickerChangedF', section)
        picker = inspect.getsource(ui.ThUiToolBoxTentacleSpring._pickerChangedF)
        self.assertIn('thGetTentacleSpringInfoF', picker)
        self.assertIn('_setChainListF', picker)
        self.assertIn('_applyStateF', picker)
        sync = inspect.getsource(ui.ThUiToolBoxTentacleSpring._syncInstalledPickerF)
        self.assertIn('thGetInstalledTentacleSpringRootsF', sync)
        self.assertIn('addTrItem', sync)

    def test_remove_all_button(self):
        """要有一顆「移除全部」，走核心 API 而不是 UI 自己迴圈。"""
        section = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installedSectionF)
        self.assertIn('remove_all', section)
        self.assertIn('_removeAllF', section)
        handler = inspect.getsource(ui.ThUiToolBoxTentacleSpring._removeAllF)
        self.assertIn('thRemoveAllTentacleSpringsF', handler)
        self.assertIn('_logProviderF', handler)

    def test_button_actions_log_to_script_editor(self):
        """按鈕動作要同時寫面板與 Script Editor，格式照安裝檔的 [TentacleSpring]。"""
        log = inspect.getsource(ui.ThUiToolBoxTentacleSpring._logF)
        self.assertIn("[TentacleSpring]", log)
        self.assertIn("_statusF", log)
        self.assertIn("print", log)
        for name in ("_loadSelectionF", "_installF", "_removeF", "_bakeF",
                     "_clearBakeF", "_resetF", "_extendChainF", "_selectChainF"):
            source = inspect.getsource(getattr(ui.ThUiToolBoxTentacleSpring, name))
            self.assertTrue(any(tag in source for tag in
                                ("_logF", "_logKeyF", "_logProviderF")), name)
        # 滑桿寫入不得印訊息（會洗版）
        self.assertNotIn("_log", inspect.getsource(
            ui.ThUiToolBoxTentacleSpring._writeF))

    def test_install_warns_static_driver(self):
        """裝好後若根沒有旋轉，狀態列要直接說「目前不會有變化」。"""
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installF)
        self.assertIn("_warnStaticDriverF", source)
        warn = inspect.getsource(ui.ThUiToolBoxTentacleSpring._warnStaticDriverF)
        self.assertIn("thCheckTentacleSpringDriverF", warn)
        self.assertIn("installed_but_nothing_will_move_yet", warn)

    def test_installed_roots_api(self):
        self.assertTrue(callable(ts.thGetInstalledTentacleSpringRootsF))
        import maya.cmds as cmds
        cmds.file(new=True, force=True)
        self.assertEqual(ts.thGetInstalledTentacleSpringRootsF(), [])


class TestStatusWrap(unittest.TestCase):
    """狀態列印整串節點路徑時要能換行，不能把面板撐寬（2026-11-13 使用者回報）。"""

    def test_inserts_zero_width_break_after_separators(self):
        got = ui._breakableTextF('group2_joint1_ctrl|grp1')
        self.assertEqual(got, 'group2_\u200bjoint1_\u200bctrl|\u200bgrp1')

    def test_idempotent(self):
        # 這個工具會把狀態列的文字讀回來再接新訊息：零寬空白不能越疊越多
        once = ui._breakableTextF('a_b_c')
        self.assertEqual(ui._breakableTextF(once), once)
        self.assertEqual(once.count('\u200b'), 2)

    def test_leaves_plain_text_and_empty_alone(self):
        self.assertEqual(ui._breakableTextF(''), '')
        self.assertEqual(ui._breakableTextF(None), '')
        self.assertEqual(ui._breakableTextF('已安裝 6 節'), '已安裝 6 節')

    def test_status_label_cannot_push_layout(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleSpring._statusSectionF)
        self.assertIn('setWordWrap(True)', src)
        self.assertIn('setSizePolicy', src)
        self.assertIn('QSizePolicy.Ignored', src)

    def test_status_uses_breakable_text_and_raw_tooltip(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleSpring._renderStatusF)
        self.assertIn('_breakableTextF', src)
        self.assertIn('setToolTip', src)


class TestTentacleSpringUiVersion(unittest.TestCase):

    def test_version_is_visible_and_stale_is_detected(self):
        self.assertTrue(callable(ui.thStaleFilesF))
        self.assertIn('thStaleFilesF', ui.__all__)
        title = inspect.getsource(ui.thShowTentacleSpringWindowF)
        self.assertIn('Tentacle Spring v%s', title)
        check = inspect.getsource(ui.ThUiToolBoxTentacleSpring._checkVersionF)
        self.assertIn('version_install', check)


class TestTentacleSpringUiFixes(unittest.TestCase):
    """整合前 UI 修正的原始碼契約。"""

    def test_rescan_refreshes_without_loading_selection(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._rescanF)
        self.assertIn('_syncInstalledPickerF', source)
        self.assertIn('thGetInstalledTentacleSpringRootsF', source)
        self.assertIn('_applyStateF', source)
        self.assertNotIn('cmds.ls(selection', source)
        self.assertIn('scan_result_no_installation_of_this_tool_in_the', source)

    def test_bake_range_initialized_and_updates_driver_state(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleSpring._bakeSectionF)
        self.assertIn('playbackOptions(q=True, min=True)', source)
        self.assertIn('playbackOptions(q=True, max=True)', source)
        self.assertIn('startSpin.valueChanged.connect', source)
        self.assertIn('endSpin.valueChanged.connect', source)
        self.assertIn('_refreshDriverStateF', source)
        driver = inspect.getsource(ui.ThUiToolBoxTentacleSpring._refreshDriverStateF)
        self.assertIn('startSpin.value()', driver)
        self.assertIn('chainMatches', driver)

    def test_picker_single_signal_and_missing_attrs(self):
        section = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installedSectionF)
        self.assertNotIn('currentIndexChanged.connect(self._pickerChangedF)', section)
        self.assertIn('activated', section)
        apply = inspect.getsource(ui.ThUiToolBoxTentacleSpring._applyStateF)
        self.assertIn('springAxisMode', apply)
        self.assertIn('springEnabled', apply)
        self.assertIn('_axisRowWidget', apply)
        extend = inspect.getsource(ui.ThUiToolBoxTentacleSpring._extendChainF)
        self.assertIn('_setChainGroupStateF', extend)
        self.assertIn('extended_downstream_d_joints_press_install_updat_fmt', extend)
        reset = inspect.getsource(ui.ThUiToolBoxTentacleSpring._resetF)
        self.assertIn('_setChainGroupStateF(None)', reset)

    def test_align_widths_and_style_fixes(self):
        align = inspect.getsource(ui.ThUiToolBoxTentacleSpring._alignFieldWidthsF)
        self.assertIn('findChildren', align)
        self.assertIn('ThUiConfig.fieldLabelWidth * ThUiConfig.pxSize', align)
        self.assertIn('setFixedWidth', align)
        self.assertIn('ThUiConfig.pxF(58)', align)
        show = inspect.getsource(ui.ThUiToolBoxTentacleSpring.showEvent)
        self.assertIn('_alignFieldWidthsF', show)
        self.assertIn('refreshF', show)
        warn = inspect.getsource(ui.ThUiToolBoxTentacleSpring._warnStaticDriverF)
        self.assertNotIn('只有平移不算', warn)
        self.assertIn('installed_but_nothing_will_move_yet', warn)
        installed = inspect.getsource(ui.ThUiToolBoxTentacleSpring._installedTextF)
        self.assertIn('lastError', installed)
        picker = inspect.getsource(ui.ThUiToolBoxTentacleSpring._syncInstalledPickerF)
        self.assertIn("addTrItem(picker, 'spring.ui.tentacle_spring.02d_s_d_joints_fmt'", picker)
        chainlist = inspect.getsource(ui.ThUiToolBoxTentacleSpring._setChainListF)
        self.assertIn("spring.ui.tentacle_spring.02d_s_attributes_fmt", chainlist)
        self.assertIn('_fullNodeF', chainlist)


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
    """回傳可以建 QWidget 的 QApplication；沒有（batch 只有 QGuiApplication）回 None。"""
    QtWidgets = _qtWidgetsF()
    if QtWidgets is None:
        return None
    app = QtWidgets.QApplication.instance()
    if app is None or not hasattr(app, 'topLevelWidgets'):
        return None
    return app


class TentacleSpringUiWidgetTest(unittest.TestCase):
    """實際建 offscreen 視窗，驗證按鈕列與分隔線在參數框內且狀態同步不變。"""

    @classmethod
    def setUpClass(cls):
        cls.skipReason = None
        cls.app = _widgetAppF()
        cls.window = None
        cls.parent = None
        if cls.app is None:
            cls.skipReason = (
                '這個環境沒有可建 QWidget 的 QApplication（mayapy 只有 '
                'QGuiApplication）；版面測試要 Maya GUI 或 offscreen Qt '
                '（QT_QPA_PLATFORM=offscreen 且 QApplication 先於 standalone 建立）')
            return
        cls.QtWidgets = _qtWidgetsF()
        from thRigToolsFiles.rig.ui.widgets import (
            ThUiConfig, ThUiSeparationLine)
        cls.ThUiConfig = ThUiConfig
        cls.ThUiSeparationLine = ThUiSeparationLine
        cls.parent = cls.QtWidgets.QMainWindow()
        cls.window = ui.thShowTentacleSpringWindowF(cls.parent)
        cls.box = cls.window.toolBox
        cls._settleF()

    @classmethod
    def tearDownClass(cls):
        if cls.window is None:
            return
        ui.thCloseTentacleSpringWindowF()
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
        import maya.cmds as cmds
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.box.refreshF()
        self._settleF()

    def _assertInsideF(self, widget, group, label):
        margin = 4 * self.ThUiConfig.pxSize
        topLeft = widget.mapTo(group, widget.rect().topLeft())
        bottomRight = widget.mapTo(group, widget.rect().bottomRight())
        self.assertGreaterEqual(topLeft.x(), margin, '%s 超出框左緣' % label)
        self.assertGreaterEqual(topLeft.y(), margin, '%s 超出框上緣' % label)
        self.assertLessEqual(bottomRight.x(), group.width() - margin,
                             '%s 超出框右緣' % label)
        self.assertLessEqual(bottomRight.y(), group.height() - margin,
                             '%s 超出框下緣' % label)
        return topLeft, bottomRight

    def test_window_keeps_visible_top_title_bar_and_window_title_constant(self):
        self.assertEqual(ui.WINDOW_TITLE, 'Tentacle Spring')
        self.assertTrue(self.window.isWindow())
        self.assertTrue(self.box.topBotton.isVisible(),
                        '獨立視窗必須保留 top title bar')
        self.assertGreater(self.box.topBotton.height(), 0)

    def test_action_buttons_live_in_param_group(self):
        group = self.box._paramGroup
        self.assertIsInstance(group, self.QtWidgets.QGroupBox)
        self.assertEqual(group.title(), '參數（存在根控制器上）')
        self.assertTrue(group.isVisible())
        boxes = [section.title() for section in
                 self.box.findChildren(self.QtWidgets.QGroupBox)]
        self.assertEqual(boxes.count('參數（存在根控制器上）'), 1,
                         '「參數（存在根控制器上）」框只能有一個')
        for button, text in ((self.box.installButton, '安裝 / 更新'),
                             (self.box.removeButton, '移除'),
                             (self.box.resetButton, '重置')):
            self.assertEqual(button.text(), text)
            self.assertIs(button.parentWidget(), group,
                          '按鈕 %r 的 parent 應是參數框' % text)
            self.assertTrue(group.isAncestorOf(button))
            self.assertTrue(button.isVisible())
            self._assertInsideF(button, group, '按鈕 %r' % text)
        # 原本框外不能殘留重複按鈕
        texts = [button.text() for button in
                 self.box.findChildren(self.QtWidgets.QAbstractButton)]
        for text in ('安裝 / 更新', '移除', '重置'):
            self.assertEqual(texts.count(text), 1,
                             '「%s」在面板裡只能有一顆' % text)
        # 三顆同一列、在參數內容下方
        tops = [button.mapTo(group, button.rect().topLeft()).y()
                for button in (self.box.installButton, self.box.removeButton,
                               self.box.resetButton)]
        self.assertEqual(len(set(tops)), 1, '三顆動作鈕應在同一列')
        paramBottom = self.box._axisRowWidget.mapTo(
            group, self.box._axisRowWidget.rect().bottomLeft()).y()
        self.assertGreater(tops[0], paramBottom, '動作鈕列應在參數內容下方')
        heights = {button.height() for button in
                   (self.box.installButton, self.box.removeButton,
                    self.box.resetButton)}
        self.assertEqual(len(heights), 1)

    def test_separator_inside_group_between_params_and_buttons(self):
        group = self.box._paramGroup
        separators = group.findChildren(self.ThUiSeparationLine)
        self.assertEqual(len(separators), 1,
                         '參數框內只能有一條 ThUiSeparationLine')
        separator = separators[0]
        self.assertIs(separator, self.box.optionsSeparator)
        self.assertIs(separator.parentWidget(), group)
        self.assertTrue(group.isAncestorOf(separator))
        self.assertEqual(separator.objectName(), 'spLine')
        self.assertEqual(separator.frameShape(), self.QtWidgets.QFrame.HLine)
        self.assertTrue(separator.isVisible())
        sepTopLeft, sepBottomRight = self._assertInsideF(
            separator, group, '分隔線')
        # 左右緣與按鈕列對齊
        installLeft = self.box.installButton.mapTo(
            group, self.box.installButton.rect().topLeft()).x()
        resetRight = self.box.resetButton.mapTo(
            group, self.box.resetButton.rect().topRight()).x()
        self.assertEqual(sepTopLeft.x(), installLeft,
                         '分隔線左緣要對齊按鈕列左緣')
        self.assertEqual(sepBottomRight.x(), resetRight,
                         '分隔線右緣要對齊按鈕列右緣')
        axisBottom = self.box._axisRowWidget.mapTo(
            group, self.box._axisRowWidget.rect().bottomLeft()).y()
        buttonTop = self.box.installButton.mapTo(
            group, self.box.installButton.rect().topLeft()).y()
        self.assertGreater(sepTopLeft.y(), axisBottom,
                           '分隔線要在參數內容下方')
        self.assertLess(sepBottomRight.y(), buttonTop,
                        '分隔線要在按鈕列上方')
        self.assertLessEqual(buttonTop - sepBottomRight.y(),
                             4 * self.ThUiConfig.pxSize,
                             '分隔線與按鈕列間距不可過大')

    def test_enabled_state_sync_kept_with_buttons_in_param_group(self):
        box = self.box
        group = box._paramGroup
        # 未安裝：移除 disabled；安裝 / 更新、重置仍可按；參數與烘焙控件停用
        self.assertFalse(box.removeButton.isEnabled())
        self.assertTrue(box.installButton.isEnabled())
        self.assertTrue(box.resetButton.isEnabled())
        self.assertTrue(group.isEnabled(),
                        '參數框本身不可整框停用（會連安裝／重置一起灰掉）')
        for widget in (box.enabledCheck, box.axisCombo, box.presetCombo,
                       box.presetButton, box._axisRowWidget,
                       box.startSpin, box.endSpin, box.bakeButton,
                       box.clearButton):
            self.assertFalse(widget.isEnabled())
        for row in box._rows.values():
            self.assertFalse(row.isEnabled())
        self.assertFalse(box._bakeGroup.isEnabled())
        # 模擬已安裝：移除與參數控件一起恢復可用
        box._setEnabledStateF(True)
        self._settleF()
        self.assertTrue(box.removeButton.isEnabled())
        self.assertTrue(box.installButton.isEnabled())
        self.assertTrue(box.resetButton.isEnabled())
        for widget in (box.enabledCheck, box.axisCombo, box.presetCombo,
                       box.presetButton, box.startSpin, box.endSpin,
                       box.bakeButton, box.clearButton):
            self.assertTrue(widget.isEnabled())
        for row in box._rows.values():
            self.assertTrue(row.isEnabled())
        self.assertTrue(box._bakeGroup.isEnabled())
        # 回到未安裝狀態，確認移除又變灰
        box._setEnabledStateF(False)
        self._settleF()
        self.assertFalse(box.removeButton.isEnabled())
        self.assertTrue(box.installButton.isEnabled())
        self.assertTrue(box.resetButton.isEnabled())

    def test_button_tooltips_and_recapture_stay_outside_group(self):
        box = self.box
        self.assertIn('跟隨模擬', box.installButton.toolTip())
        self.assertIn('拆掉', box.removeButton.toolTip())
        self.assertIn('不會被拆', box.resetButton.toolTip())
        self.assertFalse(box._paramGroup.isAncestorOf(box.recaptureCheck),
                         '重新擷取靜止姿態不是動作按鈕列，留在框外')
        self.assertTrue(box.isAncestorOf(box.recaptureCheck))


if __name__ == "__main__":
    import maya.standalone
    try:
        maya.standalone.initialize(name='python')
    except Exception:
        pass
    unittest.main(verbosity=2)
