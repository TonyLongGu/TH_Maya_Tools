# -*- coding:utf-8 -*-
"""觸手波動 UI（thTentacleWaveUI）的契約測試。

這裡刻意**不建立 QWidget**：mayapy 沒有可靠的 GUI 事件迴圈，測視窗開關只會得到
假失敗。畫面正確性由 L3 證據包（真 Maya 的 widget.grab()）負責；這個檔案只釘住
「UI 依賴的那組名字與資料還在」——改名、刪屬性、預設組漏欄位都會在這裡轉紅。
"""

import inspect
import unittest

import maya.cmds as cmds

import thRigToolsFiles.thTentacleWave as tw
import thRigToolsFiles.thTentacleWaveUI as ui
from thRigToolsFiles.rig.ui.widgets import ThUiToolBox

WAVE_ATTR_NAMES = set(name for name, _d, _mn, _mx, _t, _e in tw.WAVE_ATTRS)


class _FakeItem(object):
    """假的 QListWidgetItem：只實作 ``data()``，不必建 QWidget。"""

    def __init__(self, node):
        self._node = node

    def data(self, _role):
        return self._node


class _FakeBox(object):
    """假的工具箱：只收狀態訊息，用來測不需要真 widget 的處理函式。"""

    status = None

    def _statusF(self, text, error=False):
        self.status = (text, bool(error))

    def _statusKeyF(self, key, error=False, **params):
        self.status = (key, bool(error))

    def _statusProviderF(self, provider, error=False):
        self.status = (provider, bool(error))


class TestTentacleWaveUi(unittest.TestCase):

    def test_public_names(self):
        for name in ("ThUiToolBoxTentacleWave",
                     "thShowTentacleWaveWindowF",
                     "thCloseTentacleWaveWindowF",
                     "thGetTentacleWavePresetF"):
            self.assertTrue(hasattr(ui, name), name)
            self.assertIn(name, ui.__all__)

    def test_toolbox_is_thuitoolbox(self):
        # 主工具列靠這個基底類別收進分頁，必須維持子類別關係
        self.assertTrue(issubclass(ui.ThUiToolBoxTentacleWave, ThUiToolBox))

    def test_toolbox_handlers(self):
        for name in ("refreshF", "_loadSelectionF", "_loadNamingChainF",
                     "_applyChainF", "_removeChainF", "_applyPresetF",
                     "_togglePreviewF", "_previewTickF", "_writeF",
                     "_clearUiF", "_upgradeAttrsF", "_rebuildF",
                     "_triChangedF", "_updateTriVisibilityF",
                     "_selectChainItemF", "_setFieldRowsEnabledF",
                     "_installedSectionF", "_syncInstalledPickerF",
                     "_pickerChangedF", "_rescanF", "_removeAllF"):
            self.assertTrue(callable(getattr(ui.ThUiToolBoxTentacleWave, name, None)),
                            name)

    def test_installed_api_present(self):
        # 「場景中已安裝的效果」面板的資料來源（使用者 2026-11-14 要求）
        for name in ("thGetInstalledTentacleWaveRootsF",
                     "thRemoveAllTentacleWavesF"):
            self.assertTrue(hasattr(tw, name), name)
            self.assertIn(name, tw.__all__)

    def test_creation_axis_and_direction_items(self):
        # 建立時的主彎曲軸（空字串＝自動）與播放方向都要有對應的值
        self.assertEqual([v for v, _t in ui.CREATE_AXIS_ITEMS], ['', 'x', 'y', 'z'])
        self.assertEqual([v for v, _t in ui.DIRECTION_ITEMS], [0, 1])
        enums = dict((name, enum) for name, _d, _mn, _mx, _t, enum in tw.WAVE_ATTRS)
        self.assertEqual(enums["waveDirection"], "forward:reverse")
        # 使用者要求把數值框縮到約原本 2/3（原本 74）
        self.assertGreaterEqual(ui.SPIN_WIDTH, 44)
        self.assertLessEqual(ui.SPIN_WIDTH, 56)

    def test_presets_use_known_attrs(self):
        for preset, values in ui.TENTACLE_WAVE_PRESETS.items():
            self.assertTrue(values, preset)
            unknown = set(values) - WAVE_ATTR_NAMES
            self.assertEqual(unknown, set(),
                             "%s 有模組不認得的屬性：%s" % (preset, unknown))

    def test_preset_lookup_returns_copy(self):
        values = ui.thGetTentacleWavePresetF("spiral")
        self.assertEqual(values["wave2Enable"], 1.0)
        values["waveAmp"] = 99.0
        # 回傳必須是副本，改它不能污染常數表
        self.assertNotEqual(
            ui.TENTACLE_WAVE_PRESETS["spiral"]["waveAmp"], 99.0)

    def test_preset_unknown_raises(self):
        with self.assertRaises(ValueError):
            ui.thGetTentacleWavePresetF("no_such_preset")

    def test_axis_items_match_enum(self):
        # 屬性 enum 是 vertical:side:both，值 0/1/2 不可變
        values = [value for value, _label in ui.AXIS_ITEMS]
        self.assertEqual(values, [0, 1, 2])
        enums = dict((name, enum) for name, _d, _mn, _mx, _t, enum in tw.WAVE_ATTRS)
        self.assertEqual(enums["waveAxis"], "vertical:side:both")
        self.assertEqual(enums["wave2Axis"], "vertical:side:both")

    def test_layer_specs_cover_wave_attrs(self):
        specs = ui.LAYER_SPECS + ui.LAYER2_SPECS
        attrs = set(spec[0] for spec in specs)
        self.assertEqual(len(attrs), len(specs), "同一個屬性被列了兩次")
        self.assertEqual(attrs - WAVE_ATTR_NAMES, set())
        # UI 用到的每一列都要有可用的滑桿區間
        for attr, _label, hardMin, hardMax, softMin, softMax, _dec in specs:
            self.assertLess(hardMin, hardMax, attr)
            self.assertLessEqual(hardMin, softMin, attr)
            self.assertGreaterEqual(hardMax, softMax, attr)

    def test_defaults_cover_all_attrs(self):
        self.assertEqual(set(ui._ATTR_DEFAULTS), WAVE_ATTR_NAMES)
        self.assertGreater(ui._ATTR_DEFAULTS["waveLength"], 0.0)

    def test_layer_specs_are_data_driven(self):
        """第 N 層的滑桿規格由模組的屬性表推出來：拉到 6 層不必改 UI 表。"""
        for layer in range(1, tw.MAX_LAYERS + 1):
            prefix = tw._layerPrefixF(layer)
            names = [spec[0] for spec in ui.layerSpecsF(layer)]
            self.assertEqual(names, [prefix + suffix for suffix in
                                     ('Amp', 'Length', 'Phase', 'TipGain')])
            # 硬限一定要跟屬性定義一致（滑桿區間才不會超出）
            defs = dict((name, (low, high))
                        for name, _d, low, high, _t, _e in tw._attrDefsF(layer))
            for attr, _label, hardMin, hardMax, _smin, _smax, _dec in ui.layerSpecsF(layer):
                low, high = defs[attr]
                if low is not None:
                    self.assertEqual(hardMin, low, attr)
                if high is not None:
                    self.assertEqual(hardMax, high, attr)
        self.assertEqual(ui.LAYER3_SPECS, ui.layerSpecsF(3))
        self.assertEqual(ui.LAYER4_SPECS, ui.layerSpecsF(4))

    def test_layer_count_items_cover_module_range(self):
        values = [value for value, _label in ui.LAYER_COUNT_ITEMS]
        self.assertEqual(values, list(range(tw.MIN_LAYERS, tw.MAX_LAYERS + 1)))
        self.assertEqual(values[0], 2)
        self.assertEqual(values[-1], 4)

    def test_tri_specs_and_mode_items(self):
        """三軸：規格由模組的屬性表推出來，模式只有 legacy／三軸兩種。"""
        for layer in range(1, tw.MAX_LAYERS + 1):
            prefix = tw._layerPrefixF(layer)
            names = [spec[0] for spec in ui.layerTriSpecsF(layer)]
            self.assertEqual(names, [prefix + suffix for suffix in
                                     ('AmpX', 'AmpY', 'AmpZ',
                                      'PhaseX', 'PhaseY', 'PhaseZ')])
        self.assertEqual([v for v, _t in ui.TRI_MODE_ITEMS], [0, 1])
        # 三軸屬性不在 legacy 的規格表裡（legacy 面板不會被塞 6 列）
        legacy = set(spec[0] for spec in ui.LAYER_SPECS)
        self.assertNotIn('waveAmpX', legacy)

    def test_close_without_window_is_safe(self):
        ui.thCloseTentacleWaveWindowF()  # 沒開也不能拋錯

    def test_chain_item_click_selects_node(self):
        """點鏈清單的一節＝在場景選取那顆控制器（單選）。"""
        node = cmds.createNode('transform', name='tw_ui_click_probe')
        self.addCleanup(lambda: cmds.delete(node) if cmds.objExists(node) else None)
        cmds.select(clear=True)
        box = _FakeBox()
        ui.ThUiToolBoxTentacleWave._selectChainItemF(box, _FakeItem(node))
        self.assertEqual(cmds.ls(sl=True) or [], [node])
        self.assertFalse(box.status[1])

    def test_chain_item_click_ignores_placeholder_and_missing(self):
        box = _FakeBox()
        cmds.select(clear=True)
        # 佔位列（尚未讀取鏈）沒有節點：不動選取、不必報錯
        ui.ThUiToolBoxTentacleWave._selectChainItemF(box, _FakeItem(None))
        self.assertEqual(cmds.ls(sl=True) or [], [])
        # 場景裡已經沒有這顆：報錯，也不去動選取
        ui.ThUiToolBoxTentacleWave._selectChainItemF(
            box, _FakeItem('tw_ui_missing_node'))
        self.assertTrue(box.status[1])
        self.assertEqual(cmds.ls(sl=True) or [], [])

    def test_axis_mode_rows_belong_to_field_rows(self):
        """軸向／軸模式的標籤要跟整列一起停用，否則停用時標籤不會變灰。"""
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._layerSectionF)
        self.assertIn('self._fieldRows.append(axisRow)', src)
        self.assertIn('self._fieldRows.append(modeRow)', src)

        class _Row(object):
            enabled = None

            def setEnabled(self, value):
                self.enabled = bool(value)

        row = _Row()
        box = _FakeBox()
        box._fieldRows = [row]
        ui.ThUiToolBoxTentacleWave._setFieldRowsEnabledF(box, False)
        self.assertFalse(row.enabled)
        ui.ThUiToolBoxTentacleWave._setFieldRowsEnabledF(box, True)
        self.assertTrue(row.enabled)

    def test_separator_between_axis_mode_and_window(self):
        """「軸模式」與「起點／終點」之間要有一條分隔線（2026-11-13）。"""
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._layerSectionF)
        self.assertLess(src.index("ThUiSeparationLine('H')"),
                        src.index("'waveStart'"))

    def test_direction_default_is_reverse(self):
        """播放方向預設反向：未掛載／清空時下拉就顯示「反向」。"""
        self.assertEqual(ui._ATTR_DEFAULTS['waveDirection'], 1)
        self.assertEqual(dict(ui.DIRECTION_ITEMS)[1], 'wave.ui.module.reverse')

    def test_refresh_button_width_is_limited(self):
        # ↻ 已於 2026-11-14 換成「重新掃描」（與觸手跟隨面板同名同功能），
        # 這個常數不再需要；留著測試只是為了擋「又長回小小的圖示按鈕」。
        self.assertFalse(hasattr(ui, 'REFRESH_BUTTON_WIDTH'))

    def test_refresh_syncs_installed_picker(self):
        """按「建立 / 套用」「移除」後，最上面那塊要自己更新（2026-11-14 退件）。

        沒有這個自呼叫，使用者第一次裝完會看到「（場景裡沒有安裝）」、
        「移除全部」還是灰的，得手動按「重新掃描」才對——與那顆按鈕的提示矛盾。
        """
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave.refreshF)
        self.assertIn('_syncInstalledPickerF()', src)
        # 呼叫要在 _syncing 區塊之後（區塊內呼叫會和正在同步的控件打架）
        self.assertGreater(src.index('_syncInstalledPickerF()'),
                           src.index('self._syncing = False'))

    def test_remove_all_drops_current_root(self):
        """「移除全部」之後不能再拿著舊根去讀屬性。"""
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._removeAllF)
        self.assertIn('self._root = None', src)

    def test_no_dead_button_hint(self):
        """↻ 已移除，訊息不能再叫使用者按「重新讀取場景狀態」。"""
        src = inspect.getsource(ui)
        self.assertNotIn('重新讀取場景狀態', src)

    def test_button_labels_are_unified(self):
        """按鈕命名統一（2026-11-14 使用者定案）：同功能同一個字。

        觸手跟隨面板已經在用「重置／重新掃描／移除全部」，波動面板照同一組字，
        使用者不用記兩套說法。
        """
        self.assertEqual(ui.LABEL_RESET, 'wave.ui.labels.label_reset')
        self.assertEqual(ui.LABEL_RESCAN, 'wave.ui.labels.label_rescan')
        self.assertEqual(ui.LABEL_REMOVE_ALL, 'wave.ui.labels.label_remove_all')
        # 「清空」不再當成按鈕文字用（它是「只重設面板」的舊說法）
        for name in ('_actionSectionF', '_installedSectionF'):
            src = inspect.getsource(
                getattr(ui.ThUiToolBoxTentacleWave, name))
            self.assertNotIn("'清空'", src, name)
        # 觸手跟隨面板用的是同一組字（跨工具一致性）
        from thRigToolsFiles.i18n import loadCatalogF
        zh = loadCatalogF('zh_TW')
        self.assertEqual(zh[ui.LABEL_RESET], zh['spring.ui.tentacle_spring.reset'])
        self.assertEqual(zh[ui.LABEL_RESCAN], zh['spring.ui.tentacle_spring.rescan'])
        self.assertEqual(zh[ui.LABEL_REMOVE_ALL], zh['spring.ui.tentacle_spring.remove_all'])

    def test_disabled_controls_have_gray_qss(self):
        """停用（setEnabled(False)）的按鈕／下拉／數值框／滑桿要有專屬灰色。"""
        qss = ui.ThUiConfig.getQss()
        for selector in ('QPushButton:disabled',
                         'QComboBox#thQComboBox:disabled',
                         'QDoubleSpinBox:disabled',
                         'QSlider::handle:horizontal:disabled',
                         'QCheckBox::indicator:disabled',
                         'QLabel#fieldLabel:disabled'):
            self.assertIn(selector, qss)
        # ThUiAppPushButton 自己 setStyleSheet，會蓋掉視窗層級的 QSS，
        # 所以它自己的那份也必須有 :disabled。
        self.assertIn('QPushButton:disabled',
                      ui.ThUiAppPushButton.DISABLED_QSS)

    def test_preview_phase_attrs_cover_all_layers(self):
        """預覽要轉的不是只有前兩層：1..N 層都算，三軸層改抓 X／Y／Z。"""
        node = cmds.createNode('transform', name='tw_ui_phase_probe')
        self.addCleanup(lambda: cmds.delete(node) if cmds.objExists(node) else None)
        for name in ('wavePhase', 'wave2Phase', 'wave3Phase', 'wave4Phase'):
            cmds.addAttr(node, ln=name, at='double', k=True)
        cmds.addAttr(node, ln='waveLayerCount', at='long', dv=2, k=True)

        cmds.setAttr(node + '.waveLayerCount', 4)
        self.assertEqual(ui.wavePhaseAttrsF(node),
                         ('wavePhase', 'wave2Phase', 'wave3Phase', 'wave4Phase'))

        # 舊場景沒有 waveLayerCount＝2 層
        cmds.setAttr(node + '.waveLayerCount', 2)
        self.assertEqual(ui.wavePhaseAttrsF(node), ('wavePhase', 'wave2Phase'))

        # 三軸層沒有 legacy Phase 的作用，改轉 X／Y／Z
        cmds.addAttr(node, ln='wave3AxisMode', at='enum', en='legacy:tri', k=True)
        cmds.setAttr(node + '.wave3AxisMode', 1)
        for axis in 'XYZ':
            cmds.addAttr(node, ln='wave3Phase' + axis, at='double', k=True)
        cmds.setAttr(node + '.waveLayerCount', 3)
        self.assertEqual(ui.wavePhaseAttrsF(node),
                         ('wavePhase', 'wave2Phase',
                          'wave3PhaseX', 'wave3PhaseY', 'wave3PhaseZ'))

        self.assertEqual(ui.wavePhaseAttrsF('tw_ui_missing_node'), ())


class TestElidedLineEdit(unittest.TestCase):
    """根控制器欄位要截斷，不能把視窗撐寬（2026-11-13 使用者回報）。"""

    class _FakeMetrics(object):
        """假的 QFontMetrics：只記下呼叫參數，不碰 GUI。"""

        def __init__(self):
            self.calls = []

        def elidedText(self, text, mode, width):
            self.calls.append((text, mode, width))
            return text[:2] + '\u2026'

    def test_elide_uses_middle_and_given_width(self):
        metrics = self._FakeMetrics()
        got = ui._elidedTextF('|grp1|joint1_ctrl_grp1|joint1_ctrl', metrics, 40)
        self.assertEqual(got, '|g\u2026')
        self.assertEqual(metrics.calls, [
            ('|grp1|joint1_ctrl_grp1|joint1_ctrl',
             ui.QtCore.Qt.ElideMiddle, 40)])

    def test_elide_leaves_short_or_empty_text_alone(self):
        metrics = self._FakeMetrics()
        self.assertEqual(ui._elidedTextF('', metrics, 40), '')
        self.assertEqual(ui._elidedTextF('joint1_ctrl', metrics, 0), 'joint1_ctrl')
        self.assertEqual(metrics.calls, [])

    def test_root_field_uses_elided_edit(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._chainSectionF)
        self.assertIn('ThUiElidedLineEdit()', src)
        self.assertNotIn('QtWidgets.QLineEdit()', src)

    def test_elided_edit_bounds_its_size_hint(self):
        cls = ui.ThUiElidedLineEdit
        self.assertTrue(issubclass(cls, ui.QtWidgets.QLineEdit))
        for name in ('sizeHint', 'minimumSizeHint', 'resizeEvent',
                     '_applyElideF', 'fullTextF'):
            self.assertIn(name, cls.__dict__, name)
        src = inspect.getsource(cls)
        # 水平 sizePolicy 必須 Ignored，否則 sizeHint 還是會把版面撐開
        self.assertIn('QSizePolicy.Ignored', src)
        self.assertLessEqual(cls.ELIDE_HINT_CHARS, 24)

    def test_elided_edit_keeps_full_text(self):
        """text()／fullTextF() 回完整路徑，只有畫面是截斷版（tooltip 也放全路徑）。"""
        src = inspect.getsource(ui.ThUiElidedLineEdit)
        self.assertIn('return self._fullText', src)
        self.assertIn('setToolTip(self._fullText)', src)


class TestStatusWrap(unittest.TestCase):
    """狀態列印整串表達式名時要能換行，不能把面板撐寬（2026-11-13 使用者回報）。"""

    def test_inserts_zero_width_break_after_separators(self):
        got = ui._breakableTextF('thTentacleWave_a_b|c')
        self.assertEqual(got, 'thTentacleWave_\u200ba_\u200bb|\u200bc')

    def test_idempotent(self):
        once = ui._breakableTextF('a_b_c')
        self.assertEqual(ui._breakableTextF(once), once)
        self.assertEqual(once.count('\u200b'), 2)

    def test_leaves_plain_text_and_empty_alone(self):
        self.assertEqual(ui._breakableTextF(''), '')
        self.assertEqual(ui._breakableTextF(None), '')
        self.assertEqual(ui._breakableTextF('已建立 10 節'), '已建立 10 節')

    def test_status_label_cannot_push_layout(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._statusSectionF)
        self.assertIn('statusLabel.setWordWrap(True)', src)
        self.assertIn('statusLabel.setSizePolicy', src)
        self.assertIn('QSizePolicy.Ignored', src)

    def test_status_label_sits_outside_chain_group(self):
        """狀態訊息要放在「鏈」group box 之外（2026-11-14 使用者要求）。

        留在群組框裡時訊息被邊框框住、看起來像在講清單本身，可用寬度也少了
        群組內距；觸手跟隨面板本來就把狀態列放在「鏈」外面，兩支要一致。
        """
        chain = inspect.getsource(ui.ThUiToolBoxTentacleWave._chainSectionF)
        self.assertNotIn('statusLabel', chain)
        build = inspect.getsource(ui.ThUiToolBoxTentacleWave._buildUiF)
        self.assertLess(build.index('_chainSectionF()'),
                        build.index('_statusSectionF()'))

    def test_status_uses_breakable_text_and_raw_tooltip(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._renderStatusF)
        self.assertIn('_breakableTextF', src)
        self.assertIn('setToolTip', src)


class TestTentacleWaveUiBakeAndLayout(unittest.TestCase):
    """2026-11-14 使用者要求：烘焙區塊、標題與觸手跟隨一致、三軸/預覽提示。"""

    def test_chain_group_title_matches_spring(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._chainSectionF)
        self.assertIn("wave.ui.tentacle_wave.controllers_selection_order", src)
        self.assertNotIn("QGroupBox(tr(", src)

    def test_bake_section_has_range_layer_and_buttons(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._bakeSectionF)
        for token in ("wave.ui.tentacle_wave.start_frame",
                      "wave.ui.tentacle_wave.end_frame",
                      "bakeLayerCheck", "bakeButton", "bakeClearButton",
                      "wave.ui.tentacle_wave.bake"):
            self.assertIn(token, src)
        build = inspect.getsource(ui.ThUiToolBoxTentacleWave._buildUiF)
        self.assertLess(build.index("_actionSectionF()"),
                        build.index("_bakeSectionF()"),
                        "烘焙區塊要排在預覽與預設之後")

    def test_bake_calls_core_and_stops_preview(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._bakeF)
        self.assertIn("thBakeTentacleWaveF", src)
        self.assertIn("_stopPreviewF", src)
        self.assertIn("bakeLayerCheck.isChecked", src)
        clear = inspect.getsource(ui.ThUiToolBoxTentacleWave._clearBakeF)
        self.assertIn("thClearTentacleWaveBakeF", clear)

    def test_phase_animation_button_exists(self):
        """按「烘焙」沒反應的根因是相位沒 key（2026-11-14 使用者回報）。"""
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._bakeSectionF)
        self.assertIn("phaseKeyButton", src)
        self.assertIn("wave.ui.tentacle_wave.create_phase_animation", src)
        handler = inspect.getsource(ui.ThUiToolBoxTentacleWave._keyPhaseF)
        self.assertIn("thKeyTentacleWavePhaseF", handler)
        # 烘焙速度要吃「預覽速度」的度／格（2026-11-14 使用者要求）
        self.assertIn("degreesPerFrame", handler)
        self.assertIn("speedSlider.value()", handler)
        # 失敗原因要同時寫在按鈕旁那一行，不只狀態列
        bake = inspect.getsource(ui.ThUiToolBoxTentacleWave._bakeF)
        self.assertIn("_setBakeLabelKeyF", bake)

    def test_preview_warns_when_amps_are_zero(self):
        """三軸切過去振幅全 0 時，預覽要直接說「看不到動作」，不能靜默。"""
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._togglePreviewF)
        self.assertIn("_previewAmpTotalF", src)
        self.assertIn("amplitude_of_all_d_layers_is_0", src)
        helper = inspect.getsource(ui._previewAmpTotalF)
        self.assertIn("Enable", helper)
        self.assertIn("AXIS_MODE_SUFFIX", helper)

    def test_tri_switch_reports_seeded_amps(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._triChangedF)
        self.assertIn("seededAmps", src)
        self.assertIn("all_tri_amps_were_0_seeded", src)

    def test_core_exposes_bake_api(self):
        for name in ("thBakeTentacleWaveF", "thClearTentacleWaveBakeF"):
            self.assertIn(name, tw.__all__)


class TestTentacleWaveUiLayerContracts(unittest.TestCase):
    """layer 模式的 UI 契約（2026-11-13 退件）：拿到的手把必須是「現在有效」的。"""

    def test_window_title_carries_version(self):
        src = inspect.getsource(ui.thShowTentacleWaveWindowF)
        self.assertIn("twVersion", src)
        self.assertIn("TITLE_BASE", src)
        self.assertIn("__version__", src)
        # 舊視窗版本不同時要關掉重建，不能沿用
        self.assertIn("_closeWaveWindowF", src)

    def test_apply_uses_returned_live_paths(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._applyChainF)
        self.assertIn("info.get('controls')", src)
        self.assertIn("cmds.objExists", src)

    def test_remove_resolves_root_after_unwrap(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._removeChainF)
        self.assertIn("rootUuid", src)
        self.assertIn("controlUuids", src)
        # 沒東西被拆掉時要報錯，不能靜默顯示成功
        self.assertIn("error=True", src)

    def test_upgrade_keeps_root_in_sync(self):
        src = inspect.getsource(ui.ThUiToolBoxTentacleWave._upgradeAttrsF)
        self.assertIn("rootCtrl=info.get('root')", src)
        self.assertIn("self._setChainListF", src)
        writeSrc = inspect.getsource(ui.ThUiToolBoxTentacleWave._writeF)
        self.assertIn("newRoot", writeSrc)




class TestTentacleWaveUiFixes(unittest.TestCase):
    """整合前 UI 修正的原始碼契約。"""

    def test_preview_lifecycle_source(self):
        toggle = inspect.getsource(ui.ThUiToolBoxTentacleWave._togglePreviewF)
        self.assertLess(toggle.index("_previewAmpTotalF"),
                        toggle.index("_previewTimer.start()"),
                        "要先檢查振幅再啟動預覽計時器")
        tick = inspect.getsource(ui.ThUiToolBoxTentacleWave._previewTickF)
        self.assertIn("undoInfo(swf=False)", tick)
        self.assertIn("_sceneFpsF", tick)
        for name in ("_pickerChangedF", "_loadSelectionF", "_loadNamingChainF",
                     "_applyChainF", "_removeChainF", "_applyPresetF",
                     "_triChangedF", "_clearUiF"):
            source = inspect.getsource(getattr(ui.ThUiToolBoxTentacleWave, name))
            self.assertIn("_stopPreview", source, name)
        self.assertIn("hideEvent", ui.ThUiToolBoxTentacleWave.__dict__)
        self.assertIn("closeEvent", ui._WaveWindow.__dict__)

    def test_spin_width_does_not_touch_window_qss(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleWave._applySpinWidthStyleF)
        self.assertNotIn("window.setStyleSheet", source)
        self.assertIn("ThUiConfig.pxF(SPIN_WIDTH)", source)
        self.assertIn("setMinimumWidth", source)
        self.assertIn("setMaximumWidth", source)

    def test_clear_and_field_rows_source(self):
        clear = inspect.getsource(ui.ThUiToolBoxTentacleWave._clearUiF)
        for token in ("layerCountCombo", "_triCombos", "bakeLayerCheck",
                      "speedSlider", "groupCheck", "rebuildButton"):
            self.assertIn(token, clear, token)
        action = inspect.getsource(ui.ThUiToolBoxTentacleWave._actionSectionF)
        self.assertIn("_fieldRows.append(dirRow)", action)
        layer = inspect.getsource(ui.ThUiToolBoxTentacleWave._layerCountSectionF)
        self.assertIn("_fieldRows.append(rowWidget)", layer)
        status = inspect.getsource(ui.ThUiToolBoxTentacleWave._statusSectionF)
        self.assertIn("ThUiLabelAnnotation", status)

    def test_apply_uses_panel_controls_and_groups(self):
        source = inspect.getsource(ui.ThUiToolBoxTentacleWave._applyChainF)
        self.assertIn("controls=controls", source)
        self.assertIn("thResolveWaveGroupsF", source)
        self.assertIn("_undoOpenF", source)
        write = inspect.getsource(ui.ThUiToolBoxTentacleWave._writeF)
        self.assertIn("wave3Axis", write)
        self.assertIn("wave4Axis", write)
        self.assertIn("attrType == 'enum'", write)
        chain = inspect.getsource(ui.ThUiToolBoxTentacleWave._setChainListF)
        self.assertIn("_fullNodeF", chain)
        self.assertIn("palette()", chain)

    def test_picker_uses_single_activated_signal_and_loads_installed(self):
        section = inspect.getsource(ui.ThUiToolBoxTentacleWave._installedSectionF)
        self.assertNotIn("currentIndexChanged.connect(self._pickerChangedF)", section)
        self.assertIn("activated", section)
        rescan = inspect.getsource(ui.ThUiToolBoxTentacleWave._rescanF)
        self.assertIn("_loadInstalledFromPickerF", rescan)
        build = inspect.getsource(ui.ThUiToolBoxTentacleWave._buildUiF)
        self.assertIn("_loadInstalledFromPickerF", build)
        preset = inspect.getsource(ui.ThUiToolBoxTentacleWave._applyPresetF)
        self.assertIn("_legacyLayerAxesF", preset)
        self.assertIn("_undoOpenF", preset)




class TestTentacleWaveUiApplyAndPickerFixes(unittest.TestCase):
    """_applyChainF 實際參數轉傳、picker 翻譯，以及 rescan 不覆蓋手動清單。"""

    def test_apply_chain_forwards_panel_controls_and_groups(self):
        from unittest import mock

        class _Box(object):
            def __init__(self, checked):
                self._controls = ["|g|c0", "|g|c1"]
                self._root = "|g|c0"
                self.axisCombo = type("C", (), {"currentData": lambda s: "x"})()
                self.groupCheck = type("K", (), {"isChecked": lambda s: checked})()
                self.layerCountCombo = type("L", (), {"currentData": lambda s: 3})()
                self.rootEdit = type("E", (), {
                    "setText": lambda s, t: setattr(s, "text", t)})()
                self.status = None
                self.chain = None
                self.refreshed = 0

            def _stopPreviewForChangeF(self):
                pass

            def _undoOpenF(self):
                pass

            def _undoCloseF(self):
                pass

            def _setChainListF(self, nodes):
                self.chain = list(nodes)
                self._root = nodes[0] if nodes else None

            def refreshF(self):
                self.refreshed += 1

            def _statusF(self, text, error=False):
                self.status = (text, bool(error))

            def _statusKeyF(self, key, error=False, **params):
                self.status = (key, bool(error))

            def _statusProviderF(self, provider, error=False):
                self.status = (provider, bool(error))

        def fakeAdd(**kwargs):
            return {
                "root": kwargs.get("rootCtrl"),
                "controls": kwargs.get("controls"),
                "groups": kwargs.get("groups") or kwargs.get("controls"),
                "expression": "ex_probe",
                "mode": "layer" if kwargs.get("createGroup") else "direct",
                "chainAxis": "z",
                "axis": "x",
            }

        with mock.patch.object(ui.tw, "thAddTentacleWaveF", side_effect=fakeAdd) as add, \
                mock.patch.object(ui.tw, "thResolveWaveGroupsF",
                                  return_value=["|g|g0", "|g|g1"]) as resolve:
            box = _Box(False)
            ui.ThUiToolBoxTentacleWave._applyChainF(box)
            kwargs = add.call_args.kwargs
            self.assertEqual(kwargs["controls"], ["|g|c0", "|g|c1"])
            self.assertEqual(kwargs["groups"], ["|g|g0", "|g|g1"])
            self.assertFalse(kwargs["createGroup"])
            self.assertEqual(kwargs["rootCtrl"], "|g|c0")
            self.assertEqual(kwargs["layers"], 3)
            self.assertTrue(kwargs["replace"])
            self.assertFalse(box.status[1])

            box2 = _Box(True)
            ui.ThUiToolBoxTentacleWave._applyChainF(box2)
            kwargs2 = add.call_args.kwargs
            self.assertTrue(kwargs2["createGroup"])
            self.assertNotIn("groups", kwargs2)
            self.assertEqual(kwargs2["controls"], ["|g|c0", "|g|c1"])

    def test_picker_label_is_translatable_and_rescan_keeps_manual_chain(self):
        sync = inspect.getsource(ui.ThUiToolBoxTentacleWave._syncInstalledPickerF)
        self.assertIn("addTrItem(picker, 'wave.ui.tentacle_wave.02d_s_d_joints_fmt'", sync)
        load = inspect.getsource(ui.ThUiToolBoxTentacleWave._loadInstalledFromPickerF)
        guard = load.index("if self._root and cmds.objExists(self._root):")
        syncIdx = load.index("self._syncInstalledPickerF()")
        self.assertLess(guard, syncIdx)
        self.assertIn("return False", load[guard:syncIdx])

    def test_load_installed_does_not_overwrite_manual_root(self):
        node = cmds.createNode('transform', name='tw_manual_chain_root')
        self.addCleanup(lambda: cmds.delete(node) if cmds.objExists(node) else None)

        class _Box(object):
            def __init__(self):
                self._root = node
                self.synced = 0

            def _syncInstalledPickerF(self):
                self.synced += 1

        box = _Box()
        self.assertFalse(
            ui.ThUiToolBoxTentacleWave._loadInstalledFromPickerF(box))
        self.assertEqual(box.synced, 0)


if __name__ == "__main__":
    unittest.main()
