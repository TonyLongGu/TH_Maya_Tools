# -*- coding:utf-8 -*-
"""UI 版面通則的契約測試：

1. 清單高度滑桿一律排在清單**下方**（2026-11-13 使用者定案）：
   `ThRigTools` 主工具「列表工具/ 選擇集」、觸手波動「鏈」、標籤列表。
2. 工具列只有單一子工具列時，不顯示多餘的巢狀小標題（2026-12-16 版型原則）：
   例如「選擇: "指定" 物件」「選擇: "序列" 物件」「選擇: "相對" 頂點」只在
   toolbox 展開標題顯示名稱，內部用無標題的 ThUiFrameGrp，不再套一層小標題。
3. 新區段標題（平滑選項／轉換選項／曲線頂點選取）在 en／zh_CN `.ts` 都有翻譯。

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
import xml.etree.ElementTree as ET

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
THRIG_DIR = os.path.dirname(TESTS_DIR)                      # <repo>\ThRigTools
if THRIG_DIR not in sys.path:
    sys.path.insert(0, THRIG_DIR)
LANGUAGES_DIR = os.path.join(
    THRIG_DIR, 'thRigToolsFiles', 'files', 'languages')

import thRigToolsFiles.thTentacleWaveUI as twUi  # noqa: E402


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
        self.assertIn('選擇: "指定" 物件', clsSrc,
                      'toolbox 展開標題「選擇: "指定" 物件」不可被拿掉')
        self.assertNotIn('QGroupBox(', clsSrc,
                         '單一子工具列面板不可再加 QGroupBox 小標題')
        self.assertEqual(clsSrc.count('ThUiFrameGrp()'), 2,
                         '內容應維持無標題的 ThUiFrameGrp 區塊')

    def test_sel_range_and_select_index_keep_only_toolbox_title(self):
        cases = (
            ('thRigToolsFiles/rig/ui/toolboxes_6.py',
             'ThUiToolBoxSelRangeNameObj', '選擇: "序列" 物件', 1),
            ('thRigToolsFiles/rig/ui/toolboxes_2.py',
             'ThUiToolBoxSelectIndex', '選擇: "相對" 頂點', 1),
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
        for relPath, title, sectionCount in (
                ('thRigToolsFiles/thCurveCVSmoothUI.py', '平滑選項', 1),
                ('thRigToolsFiles/thHairCard2CurveUI.py', '轉換選項', 2)):
            source = _sourceF(relPath)
            pattern = r"thUiSectionF\(\s*self\.layout,\s*ThLanguage\.tr\('%s'\)\)" % title
            self.assertEqual(len(re.findall(pattern, source)), 1,
                             '%s 的「%s」框只能有一個' % (relPath, title))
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
            r"thUiSectionF\(\s*self\.layout,\s*ThLanguage\.tr\('([^']+)'\)",
            hair)
        self.assertEqual(titles, ['轉換選項', '曲線頂點選取'])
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
        self.assertEqual(source.count("ThLanguage.tr('參數（存在根控制器上）')"), 1,
                         '參數框標題只能建立一次')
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
    """新區段標題與既有翻譯都要在 en／zh_CN `.ts` 裡有非空譯文。"""

    TITLES = ('平滑選項', '轉換選項', '曲線頂點選取')
    EXPECTED = {
        'en.ts': {
            '平滑選項': 'Smoothing Options',
            '轉換選項': 'Conversion Options',
            '曲線頂點選取': 'Curve Endpoint Selection',
        },
        'zh_CN.ts': {
            '平滑選項': '平滑选项',
            '轉換選項': '转换选项',
            '曲線頂點選取': '曲线顶点选取',
        },
    }

    def _translationsF(self, langFile):
        tree = ET.parse(os.path.join(LANGUAGES_DIR, langFile))
        result = {}
        for message in tree.iter('message'):
            source = message.findtext('source')
            translation = message.findtext('translation')
            if source is not None and translation:
                result[source] = translation
        return result

    def test_en_and_zh_cn_have_section_title_translations(self):
        for langFile in ('en.ts', 'zh_CN.ts'):
            translations = self._translationsF(langFile)
            for source in self.TITLES:
                self.assertIn(source, translations,
                              '%s 缺少標題「%s」' % (langFile, source))
                self.assertTrue(translations[source].strip(),
                                '%s 的「%s」譯文空白' % (langFile, source))
            for source, expected in self.EXPECTED[langFile].items():
                self.assertEqual(translations.get(source), expected,
                                 '%s 的「%s」譯文與預期不符'
                                 % (langFile, source))

    def test_qm_files_exist_for_both_languages(self):
        for langFile in ('en.qm', 'zh_CN.qm'):
            path = os.path.join(LANGUAGES_DIR, langFile)
            self.assertTrue(os.path.isfile(path), '缺少 %s' % langFile)
            self.assertGreater(os.path.getsize(path), 0, '%s 是空檔' % langFile)


if __name__ == "__main__":
    unittest.main(verbosity=2)
