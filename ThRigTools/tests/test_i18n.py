# -*- coding:utf-8 -*-
"""集中式 i18n 服務／binding／catalog 的純 Python 單元測試（不需要 Maya／Qt）。"""
import json
import os
import shutil
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

from thRigToolsFiles.i18n import (  # noqa: E402
    ThI18n,
    addTrItem,
    addLabelItem,
    bindCallback,
    bindText,
    clearBindingsF,
    extractPlaceholdersF,
    loadCatalogF,
    setKeyText,
    tr,
    validateCatalogsF,
)
from thRigToolsFiles.i18n import binding as bindingMod  # noqa: E402
from thRigToolsFiles.i18n.catalog import catalogDirF  # noqa: E402


class _FakeDestroyed(object):
    def __init__(self):
        self.slots = []

    def connect(self, slot):
        self.slots.append(slot)

    def emit(self):
        for slot in list(self.slots):
            slot(self)


class _FakeWidget(object):
    def __init__(self):
        self._text = ''
        self._tooltip = ''
        self._title = ''
        self._placeholder = ''
        self.destroyed = _FakeDestroyed()

    def setText(self, text):
        self._text = text

    def setToolTip(self, text):
        self._tooltip = text

    def setTitle(self, text):
        self._title = text

    def setPlaceholderText(self, text):
        self._placeholder = text

    def selfDestroy(self):
        self.destroyed.emit()


class _FakeCombo(object):
    def __init__(self):
        self._items = []
        self._data = {}
        self.currentIndex = 0

    def count(self):
        return len(self._items)

    def addItem(self, text, userData=None):
        row = len(self._items)
        self._items.append(text)
        if userData is not None:
            self._data[(row, 0)] = userData

    def itemText(self, row):
        return self._items[row]

    def setItemText(self, row, text):
        self._items[row] = text

    def itemData(self, row, role=0):
        if role == 0:
            return self._data.get((row, 0))
        return self._data.get((row, role))

    def setItemData(self, row, value, role=0):
        self._data[(row, role)] = value


class _FakeListItem(object):
    def __init__(self):
        self._text = ''
        self._data = {}

    def setText(self, text):
        self._text = text

    def text(self):
        return self._text

    def setData(self, role, value):
        self._data[role] = value

    def data(self, role):
        return self._data.get(role)


class _FakeList(object):
    def __init__(self):
        self._items = []

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def item(self, row):
        return self._items[row]

    def clear(self):
        self._items = []


class TestCatalogValidation(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='thi18n_cat_')
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        for lang, val in (('zh_TW', '套用'), ('zh_CN', '应用'), ('en', 'Apply')):
            with open(os.path.join(self.tmp, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump({'common.apply': val}, f, ensure_ascii=False)

    def test_repo_catalogs_are_consistent(self):
        self.assertEqual(validateCatalogsF(), [])

    def test_valid_temp_catalog(self):
        self.assertEqual(validateCatalogsF(self.tmp), [])

    def test_missing_key_detected(self):
        path = os.path.join(self.tmp, 'en.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({}, f)
        errors = validateCatalogsF(self.tmp)
        self.assertTrue(any('缺少 key' in e for e in errors), errors)

    def test_placeholder_mismatch_detected(self):
        for lang, val in (('zh_TW', '共 {count} 項'), ('zh_CN', '共 {count} 项'),
                          ('en', 'Total {count} items')):
            with open(os.path.join(self.tmp, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump({'common.apply': val}, f, ensure_ascii=False)
        self.assertEqual(validateCatalogsF(self.tmp), [])
        with open(os.path.join(self.tmp, 'en.json'), 'w', encoding='utf-8') as f:
            json.dump({'common.apply': 'Total items'}, f, ensure_ascii=False)
        errors = validateCatalogsF(self.tmp)
        self.assertTrue(any('placeholder 不一致' in e for e in errors), errors)

    def test_colon_mismatch_detected(self):
        for lang, val in (('zh_TW', '名稱:'), ('zh_CN', '名称:'), ('en', 'Name:')):
            with open(os.path.join(self.tmp, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump({'common.apply': val}, f, ensure_ascii=False)
        self.assertEqual(validateCatalogsF(self.tmp), [])
        with open(os.path.join(self.tmp, 'en.json'), 'w', encoding='utf-8') as f:
            json.dump({'common.apply': 'Name'}, f, ensure_ascii=False)
        errors = validateCatalogsF(self.tmp)
        self.assertTrue(any('冒號不一致' in e for e in errors), errors)

    def test_extract_placeholders(self):
        self.assertEqual(
            extractPlaceholdersF('共 {count} 項，{name!r}，{ratio:.2f}'),
            {'count', 'name', 'ratio'})


class TestTranslationService(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='thi18n_svc_')
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        catDir = os.path.join(self.tmp, 'catalogs')
        os.makedirs(catDir)
        self.catalogs = {
            'zh_TW': {
                'common.apply': '套用',
                'common.count': '共 {count} 項',
                'common.two': '{a} → {b}',
                'common.missing': '只有繁中',
            },
            'zh_CN': {
                'common.apply': '应用',
                'common.count': '共 {count} 项',
                'common.two': '{a} → {b}',
                'common.missing': '只有简中',
            },
            'en': {
                'common.apply': 'Apply',
                'common.count': '{count} items',
                'common.two': '{a} → {b}',
                'common.missing': 'only en',
            },
        }
        for lang, data in self.catalogs.items():
            with open(os.path.join(catDir, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False)
        self.prefs = os.path.join(self.tmp, 'preferences.json')
        with open(self.prefs, 'w', encoding='utf-8') as f:
            json.dump({'UI Size': 2, 'Lang': 'zh_TW'}, f)
        self.svc = ThI18n(catalogDir=catDir, preferencesPath=self.prefs)

    def test_named_placeholders_and_format_specs(self):
        self.assertEqual(self.svc.tr('common.count', count=3), '共 3 項')
        self.assertEqual(self.svc.tr('common.two', a='A', b='B'), 'A → B')

        # 後備語系缺英文 key：回退 zh_TW 並警告一次
        catDir = self.svc.catalogDir()
        enPath = os.path.join(catDir, 'en.json')
        with open(enPath, 'w', encoding='utf-8') as f:
            json.dump({'common.apply': 'Apply'}, f, ensure_ascii=False)
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(self.svc.tr('common.apply'), 'Apply')
        self.assertEqual(self.svc.tr('common.missing'), '只有繁中')
        self.svc.tr('common.missing')
        missing = [k for _lang, k in self.svc.missingKeysF()]
        self.assertEqual(missing, ['common.missing'])

    def test_missing_key_falls_back_to_key_with_warning(self):
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(self.svc.tr('does.not.exist'), 'does.not.exist')
        self.assertIn(('en', 'does.not.exist'), self.svc.missingKeysF())

    def test_set_language_persists_utf8_preserving_keys_and_emits(self):
        seen = []
        self.svc.languageChanged.connect(seen.append)
        self.assertTrue(self.svc.setLanguage('zh_CN'))
        self.assertEqual(self.svc.language(), 'zh_CN')
        self.assertEqual(self.svc.tr('common.apply'), '应用')
        self.assertEqual(seen, ['zh_CN'])
        with open(self.prefs, 'r', encoding='utf-8') as f:
            data = json.load(f)
        self.assertEqual(data, {'UI Size': 2, 'Lang': 'zh_CN'})
        self.assertFalse(self.svc.setLanguage('xx'))
        self.assertEqual(self.svc.language(), 'zh_CN')

    def test_atomic_replace_leaves_no_tmp_files(self):
        self.svc.setLanguage('en')
        left = [n for n in os.listdir(self.tmp) if n.endswith('.tmp')]
        self.assertEqual(left, [])


class TestBindings(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='thi18n_bind_')
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.catDir = os.path.join(self.tmp, 'catalogs')
        os.makedirs(self.catDir)
        for lang, val in (('zh_TW', '套用 {n}'), ('zh_CN', '应用 {n}'),
                          ('en', 'Apply {n}')):
            with open(os.path.join(self.catDir, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump({'common.apply': val, 'common.tip': '提示'}, f,
                          ensure_ascii=False)
        self.prefs = os.path.join(self.tmp, 'preferences.json')
        old = ThI18n._instance
        self.addCleanup(setattr, ThI18n, '_instance', old)
        clearBindingsF()
        self.svc = ThI18n(catalogDir=self.catDir, preferencesPath=self.prefs)
        ThI18n._instance = self.svc

    def tearDown(self):
        clearBindingsF()

    def test_bind_text_updates_property_and_destroy_cleans_up(self):
        w = _FakeWidget()
        bindText(w, 'common.apply', 'text', n=1)
        self.assertEqual(w._text, '套用 1')
        setKeyText(w, 'common.tip', 'toolTip')
        self.assertEqual(w._tooltip, '提示')
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(w._text, 'Apply 1')
        self.assertEqual(w._tooltip, '提示' if False else '提示')
        # overwrite key/params on same widget/property
        setKeyText(w, 'common.apply', 'text', n=2)
        self.assertEqual(w._text, 'Apply 2')
        w.selfDestroy()
        w._text = 'sentinel'
        self.svc.setLanguage('zh_TW', persist=False)
        self.assertEqual(w._text, 'sentinel')

    def test_bind_callback_recomputes_and_unbinds(self):
        owner = _FakeWidget()
        calls = []
        bindCallback(owner, lambda: calls.append(self.svc.language()), run_now=True)
        self.assertEqual(calls, ['zh_TW'])
        self.svc.setLanguage('zh_CN', persist=False)
        self.assertEqual(calls, ['zh_TW', 'zh_CN'])
        owner.selfDestroy()
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(calls, ['zh_TW', 'zh_CN'])

    def test_add_tr_item_updates_by_index_and_keeps_data(self):
        combo = _FakeCombo()
        addTrItem(combo, 'common.apply', 'v1', n=5)
        combo.currentIndex = 0
        self.assertEqual(combo.itemText(0), '套用 5')
        self.assertEqual(combo.itemData(0), 'v1')
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(combo.itemText(0), 'Apply 5')
        self.assertEqual(combo.itemData(0), 'v1')
        self.assertEqual(combo.currentIndex, 0)

    def test_add_label_item_mixed_keys_and_raw(self):
        combo = _FakeCombo()
        addLabelItem(combo, 'common.tip', 'raw-data')
        addLabelItem(combo, 'raw label')
        self.assertEqual(combo.itemText(0), '提示')
        self.assertEqual(combo.itemText(1), 'raw label')
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(combo.itemText(0), '提示' if False else '提示')
        self.assertEqual(combo.itemText(1), 'raw label')

    def test_list_item_binding(self):
        listWidget = _FakeList()
        item = _FakeListItem()
        listWidget.addItem(item)
        bindingMod.setItemKeyText(listWidget, 0, 'common.apply', n=7)
        self.assertEqual(item.text(), '套用 7')
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(item.text(), 'Apply 7')


class TestRepoI18nContracts(unittest.TestCase):
    """原始碼與 catalog 的整體契約（純 Python）。"""

    def setUp(self):
        self.pkgDir = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles')
        self.catalogs = {lang: loadCatalogF(lang)
                         for lang in ('zh_TW', 'zh_CN', 'en')}

    def _pySourcesF(self):
        import glob
        root = self.pkgDir
        out = []
        for base, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ('__pycache__', 'i18n')]
            for name in names:
                if name.endswith('.py'):
                    out.append(os.path.join(base, name))
        return out

    def test_every_literal_ui_key_exists_in_all_catalogs(self):
        import ast
        missing = []
        for path in self._pySourcesF():
            tree = ast.parse(open(path, encoding='utf-8').read(), path)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                fn = node.func
                names = []
                if isinstance(fn, ast.Name):
                    names = [fn.id]
                elif isinstance(fn, ast.Attribute):
                    names = [fn.attr]
                keyNodes = []
                if 'tr' in names and node.args:
                    keyNodes.append(node.args[0])
                if any(n in names for n in ('setKeyText', 'bindText', 'addTrItem',
                                             'addLabelItem')) and len(node.args) > 1:
                    keyNodes.append(node.args[1])
                for kw in node.keywords:
                    if kw.arg == 'tr_key':
                        keyNodes.append(kw.value)
                for kn in keyNodes:
                    if isinstance(kn, ast.Constant) and isinstance(kn.value, str):
                        key = kn.value
                        if not all(key in self.catalogs[lang]
                                   for lang in self.catalogs):
                            missing.append((os.path.relpath(path, TH_TOOLS_DIR),
                                            node.lineno, key))
        self.assertEqual(missing, [])

    def test_legacy_language_api_and_translation_files_removed(self):
        imports = ('ThLanguage', 'QT_TRANSLATE_NOOP')
        hits = []
        for path in self._pySourcesF():
            src = open(path, encoding='utf-8').read()
            for token in imports:
                if token in src:
                    hits.append((os.path.relpath(path, TH_TOOLS_DIR), token))
        self.assertEqual(hits, [])
        langDir = os.path.join(self.pkgDir, 'files', 'languages')
        leftovers = [n for n in os.listdir(langDir)
                     if n.endswith(('.ts', '.qm'))]
        self.assertEqual(leftovers, [])


if __name__ == '__main__':
    unittest.main(verbosity=2)
