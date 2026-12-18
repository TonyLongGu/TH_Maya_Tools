# -*- coding:utf-8 -*-
"""UI 版面通則的契約測試：

1. 清單高度滑桿一律排在清單**下方**（2026-11-13 使用者定案）：
   `ThRigTools` 主工具「列表工具/ 選擇集」、觸手波動「鏈」、標籤列表。
2. 工具列只有單一子工具列時，不顯示多餘的巢狀小標題（2026-12-16 版型原則）：
   例如「選擇: "指定" 物件」「選擇: "序列" 物件」「選擇: "相對" 頂點」只在
   toolbox 展開標題顯示名稱，內部用無標題的 ThUiFrameGrp，不再套一層小標題。
3. 新區段標題（平滑選項／轉換選項／曲線頂點選取）在三語 JSON catalog 都有翻譯。

mayapy 沒有可靠的 GUI 事件迴圈，這裡只比對原始碼的**插入順序**：
`QVBoxLayout` 看 `addWidget` 的先後，`ThUiFormLayout` 看 `fIndex` 遞增的先後。
畫面本身仍由 L3 截圖人眼核。
"""

import ast
import inspect
import os
import re
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
THRIG_DIR = os.path.dirname(TESTS_DIR)                      # <repo>\ThRigTools
if THRIG_DIR not in sys.path:
    sys.path.insert(0, THRIG_DIR)
LANGUAGES_DIR = os.path.join(
    THRIG_DIR, 'thRigToolsFiles', 'files', 'languages')

import thRigToolsFiles.thTentacleWaveUI as twUi  # noqa: E402
from thRigToolsFiles.i18n import loadCatalogF, validateCatalogsF  # noqa: E402


def _sourceF(relPath):
    with open(os.path.join(THRIG_DIR, relPath), 'rb') as f:
        return f.read().decode('utf-8')


def _classSourceF(source, className):
    match = re.search(r'\nclass %s\b.*?(?=\nclass |\Z)' % className,
                      source, re.S)
    if not match:
        raise AssertionError('找不到 class %s' % className)
    return match.group(0)


class TestListSliderPlacement(unittest.TestCase):
    """滑桿要排在清單後面（＝畫面下方），不能又在上面。"""

    def test_tentacle_wave(self):
        src = inspect.getsource(twUi.ThUiToolBoxTentacleWave._chainSectionF)
        self.assertLess(src.index('addWidget(self.chainList)'),
                        src.index('addWidget(self.listSlider)'))

    def test_select_set_toolbox(self):
        src = _sourceF('thRigToolsFiles/rig/ui/toolboxes_1.py')
        self.assertLess(src.index('layout1.addWidget(self.listWidget)'),
                        src.index('layout1.addWidget(self.listSlider)'))

    def test_label_list_toolbox(self):
        src = _sourceF('thRigToolsFiles/rig/ui/toolboxes_4.py')
        self.assertLess(
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelList'),
            src.index('QtWidgets.QFormLayout.FieldRole, self.labelListSlider'))


class TestSingleSubtoolbarTitles(unittest.TestCase):
    """只有單一子工具列的面板不顯示多餘小標題，toolbox 展開標題保留。"""

    def test_namespace_select_has_no_inner_small_title(self):
        source = _sourceF('thRigToolsFiles/rig/ui/toolboxes_2.py')
        clsSrc = _classSourceF(source, 'ThUiToolBoxNamespaceSelect')
        self.assertIn('ui.toolboxes_2.namespace_select.select_specify_object', clsSrc,
                      'toolbox 展開標題的語意 key 不可被拿掉')
        self.assertNotIn('QGroupBox(', clsSrc,
                         '單一子工具列面板不可再加 QGroupBox 小標題')
        self.assertEqual(clsSrc.count('ThUiFrameGrp()'), 2,
                         '內容應維持無標題的 ThUiFrameGrp 區塊')

    def test_sel_range_and_select_index_keep_only_toolbox_title(self):
        cases = (
            ('thRigToolsFiles/rig/ui/toolboxes_6.py',
             'ThUiToolBoxSelRangeNameObj',
             'ui.toolboxes_6.sel_range_name_obj.select_sequence_object', 1),
            ('thRigToolsFiles/rig/ui/toolboxes_2.py',
             'ThUiToolBoxSelectIndex',
             'ui.toolboxes_2.select_index.select_relative_vretex', 1),
        )
        for relPath, className, title, frameCount in cases:
            clsSrc = _classSourceF(_sourceF(relPath), className)
            self.assertIn(title, clsSrc,
                          '%s 的 toolbox 展開標題不可被拿掉' % className)
            self.assertNotIn('QGroupBox(', clsSrc,
                             '%s 不可加多餘的小標題' % className)
            self.assertEqual(clsSrc.count('ThUiFrameGrp()'), frameCount,
                             '%s 的無標題區塊數變了' % className)

    def test_smooth_and_conversion_sections_have_no_extra_nested_title(self):
        for relPath, key in (
                ('thRigToolsFiles/thCurveCVSmoothUI.py',
                 'cvs.ui.curve_cv_smooth.smoothing_options'),
                ('thRigToolsFiles/thHairCard2CurveUI.py',
                 'hair.ui.hair_card2_curve.conversion_options')):
            source = _sourceF(relPath)
            pattern = r"thUiSectionF\(\s*self\.layout,\s*title_key='%s'\)" % re.escape(key)
            self.assertEqual(len(re.findall(pattern, source)), 1,
                             '%s 的「%s」框只能有一個' % (relPath, key))
            self.assertNotIn('class _ThUi', source)
        smooth = _sourceF('thRigToolsFiles/thCurveCVSmoothUI.py')
        self.assertEqual(smooth.count('QGroupBox('), 0,
                         '平滑選項框應由 thUiSectionF 建立，不另外自製')
        self.assertIn('thUiButtonRowF(layout1,', smooth,
                      '平滑按鈕列應放進平滑選項框的 layout')
        self.assertIn("ThUiSeparationLine('H')", smooth,
                      '平滑選項框內應有框架水平分隔線')
        self.assertLess(smooth.index('layout1.addLayout(layout2)'),
                        smooth.index('layout1.addWidget(self.optionsSeparator)'))
        self.assertLess(smooth.index('layout1.addWidget(self.optionsSeparator)'),
                        smooth.index('thUiButtonRowF(layout1,'),
                        '分隔線應在表單之後、按鈕列之前')
        hair = _sourceF('thRigToolsFiles/thHairCard2CurveUI.py')
        self.assertIn("ThUiSeparationLine('H')", hair,
                      '轉換選項框內應有框架水平分隔線')
        self.assertLess(hair.index('layout1.addLayout(layout2)'),
                        hair.index('layout1.addWidget(self.optionsSeparator)'))
        self.assertLess(hair.index('layout1.addWidget(self.optionsSeparator)'),
                        hair.index('thUiButtonRowF(layout1,'),
                        '分隔線應在表單之後、按鈕列之前')
        titles = re.findall(
            r"thUiSectionF\(\s*self\.layout,\s*title_key='([^']+)'",
            hair)
        self.assertEqual(titles, [
            'hair.ui.hair_card2_curve.conversion_options',
            'hair.ui.hair_card2_curve.curve_endpoint_selection'])
        tree = ast.parse(hair)
        sectionCalls = [node for node in ast.walk(tree)
                        if isinstance(node, ast.Call)
                        and isinstance(node.func, ast.Name)
                        and node.func.id == 'thUiSectionF']
        self.assertEqual(len(sectionCalls), 2)
        self.assertIn('thUiButtonRowF(layout1,', hair,
                      '轉換按鈕列應放進轉換選項框的 layout')


class TestTentacleSpringParamActionRow(unittest.TestCase):
    """觸手跟隨的動作按鈕列要住進「參數（存在根控制器上）」框，分隔線在按鈕列上方。"""

    def test_action_row_and_separator_are_in_param_group(self):
        source = _sourceF('thRigToolsFiles/thTentacleSpringUI.py')
        self.assertEqual(
            source.count("thTrGroupBoxF('spring.ui.tentacle_spring.parameters_stored_on_root_controller')"),
            1, '參數框標題只能建立一次')
        action = re.search(
            r'\n    def _actionSectionF\(self\):(.*?)(?=\n    def |\n    # ---|\Z)',
            source, re.S)
        self.assertIsNotNone(action)
        body = action.group(1)
        self.assertIn("ThUiSeparationLine('H')", body,
                      '參數框內應有框架水平分隔線')
        self.assertIn('self._paramLayout.addWidget(self.optionsSeparator)', body,
                      '分隔線要加進參數框的 layout')
        self.assertIn('self._paramLayout.addLayout(layout)', body,
                      '動作按鈕列要加進參數框的 layout')
        self.assertNotIn('self.layout.addLayout(layout)', body,
                         '框外不可殘留動作按鈕列 layout')
        self.assertLess(body.index('self.optionsSeparator'),
                        body.index('self.installButton'),
                        '分隔線要在按鈕列之前建立（位於按鈕列正上方）')
        self.assertIn('self.installButton', body)
        self.assertIn('self.removeButton', body)
        self.assertIn('self.resetButton', body)


class TestOptionTitlesTranslated(unittest.TestCase):
    """新區段標題在三語 JSON catalog 有譯文，且 catalog 通過一致性驗證。"""

    EXPECTED = {
        'zh_TW': {
            'cvs.ui.curve_cv_smooth.smoothing_options': '平滑選項',
            'hair.ui.hair_card2_curve.conversion_options': '轉換選項',
            'hair.ui.hair_card2_curve.curve_endpoint_selection': '曲線頂點選取',
        },
        'en': {
            'cvs.ui.curve_cv_smooth.smoothing_options': 'Smoothing Options',
            'hair.ui.hair_card2_curve.conversion_options': 'Conversion Options',
            'hair.ui.hair_card2_curve.curve_endpoint_selection': 'Curve Endpoint Selection',
        },
        'zh_CN': {
            'cvs.ui.curve_cv_smooth.smoothing_options': '平滑选项',
            'hair.ui.hair_card2_curve.conversion_options': '转换选项',
            'hair.ui.hair_card2_curve.curve_endpoint_selection': '曲线顶点选取',
        },
    }

    def test_catalogs_have_section_title_translations(self):
        for lang, expected in self.EXPECTED.items():
            catalog = loadCatalogF(lang)
            for key, value in expected.items():
                self.assertEqual(catalog.get(key), value,
                                 '%s 的 %s 譯文不符' % (lang, key))

    def test_catalog_files_exist_and_validate(self):
        for langFile in ('zh_TW.json', 'zh_CN.json', 'en.json'):
            path = os.path.join(LANGUAGES_DIR, langFile)
            self.assertTrue(os.path.isfile(path), '缺少 %s' % langFile)
            self.assertGreater(os.path.getsize(path), 0, '%s 是空檔' % langFile)
        self.assertEqual(validateCatalogsF(), [])

    def test_legacy_ts_qm_removed(self):
        for langFile in ('en.ts', 'zh_CN.ts', 'en.qm', 'zh_CN.qm'):
            path = os.path.join(LANGUAGES_DIR, langFile)
            self.assertFalse(os.path.isfile(path),
                             '舊翻譯檔 %s 應已移除（改用 JSON catalog）' % langFile)


class TestPreferencesPanelCleanup(unittest.TestCase):
    """偏好設定面板只留標題與 preferences（視窗大小、語言），作者／權責區塊與官方網站按鈕已移除。"""

    TITLE_EXPECTED = {
        'zh_TW': '< 偏好設定 >',
        'zh_CN': '< 偏好设定 >',
        'en': '< preferences >',
    }
    REMOVED_KEYS = (
        'ui.toolboxes_2.author_information.about_the_author',
        'ui.toolboxes_2.author_information.powers_and_responsibilities',
        'ui.toolboxes_2.author_information.author_tonylonggu_pseudonym_tool_description_th',
        'ui.toolboxes_2.author_information.this_tool_is_released_under_the_mit_license_see',
        'ui.toolboxes_2.author_information.official_website',
    )

    def test_source_removed_author_and_responsibility_blocks(self):
        source = _sourceF('thRigToolsFiles/rig/ui/toolboxes_2.py')
        clsSrc = _classSourceF(source, 'ThUiAuthorInformation')
        self.assertIn(
            'ui.toolboxes_2.author_information.about_this_tool_preferences',
            clsSrc)
        self.assertIn(
            'ui.toolboxes_2.author_information.preferences', clsSrc)
        for gone in (
                'ui.toolboxes_2.author_information.official_website',
                'ThUiAppPushButton', 'webbrowser',
                'about_the_author', 'powers_and_responsibilities',
                'author_tonylonggu', 'this_tool_is_released_under_the_mit_license',
                'textWidget1', 'textWidget2', 'setStretchFactorF',
                'ThUiSplitter', 'ThUiPlainTextEdit'):
            self.assertNotIn(gone, clsSrc, '偏好設定面板不可再殘留 %s' % gone)

    def test_catalog_title_and_removed_keys(self):
        for lang, title in self.TITLE_EXPECTED.items():
            catalog = loadCatalogF(lang)
            self.assertEqual(
                catalog.get('ui.toolboxes_2.author_information.about_this_tool_preferences'),
                title, '%s 的偏好設定標題不符' % lang)
            for key in self.REMOVED_KEYS:
                self.assertNotIn(key, catalog,
                                 '%s catalog 仍殘留孤兒字串 %s' % (lang, key))


if __name__ == "__main__":
    unittest.main(verbosity=2)
