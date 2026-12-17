# -*- coding:utf-8 -*-
"""集中式 i18n 服務／binding／catalog 的純 Python 單元測試（不需要 Maya／Qt）。"""
import gc
import json
import os
import shutil
import sys
import tempfile
import unittest
import weakref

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
from thRigToolsFiles.i18n.catalog import validateSourcePlaceholdersF  # noqa: E402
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

    def test_legacy_format_placeholders_rejected(self):
        for bad in ('總共 %s 項', '總共 %d 項', '總共 {} 項', '總共 {!r} 項',
                    '總共 {0} 項', '總共 {count 項'):
            for lang, val in (('zh_TW', bad), ('zh_CN', bad), ('en', bad)):
                path = os.path.join(self.tmp, lang + '.json')
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump({'common.apply': val}, f, ensure_ascii=False)
            errors = validateCatalogsF(self.tmp)
            self.assertTrue(errors, '應抓到舊式／壞掉的 placeholder：%r' % bad)

    def test_missing_extra_and_typo_placeholder_rejected(self):
        cases = (
            ('共 {count} 項', '共 {count} 项', '共 {count} {extra} 项'),
            ('共 {count} 項', '共 {count} 项', '共 {cont} 项'),
        )
        for tw, cn, en in cases:
            for lang, val in (('zh_TW', tw), ('zh_CN', cn), ('en', en)):
                path = os.path.join(self.tmp, lang + '.json')
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump({'common.apply': val}, f, ensure_ascii=False)
            errors = validateCatalogsF(self.tmp)
            self.assertTrue(any('placeholder 不一致' in e for e in errors),
                            (tw, cn, en, errors))

    def test_source_placeholders_are_complete(self):
        self.assertEqual(validateSourcePlaceholdersF(), [])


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
                'common.tip': '提示',
            },
            'zh_CN': {
                'common.apply': '应用',
                'common.count': '共 {count} 项',
                'common.two': '{a} → {b}',
                'common.missing': '只有简中',
                'common.tip': '提示',
            },
            'en': {
                'common.apply': 'Apply',
                'common.count': '{count} items',
                'common.two': '{a} → {b}',
                'common.missing': 'only en',
                'common.tip': 'Tip',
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

    def test_persist_failure_keeps_old_language_and_no_signal(self):
        seen = []
        self.svc.languageChanged.connect(seen.append)
        blocker = os.path.join(self.tmp, 'blocker')
        with open(blocker, 'w', encoding='utf-8') as f:
            f.write('not a directory')
        oldPrefs = self.svc.preferencesPath()
        oldLang = self.svc.language()
        oldText = self.svc.tr('common.apply')
        self.svc.setPreferencesPathF(os.path.join(blocker, 'preferences.json'))
        self.assertFalse(self.svc.setLanguage('en'))
        self.assertEqual(self.svc.language(), oldLang)
        self.assertEqual(self.svc.tr('common.apply'), oldText)
        self.assertEqual(seen, [])
        self.svc.setPreferencesPathF(oldPrefs)
        self.assertTrue(self.svc.setLanguage('en', persist=False))
        self.assertEqual(seen, ['en'])

    def test_py_signal_is_per_instance(self):
        svc2 = ThI18n(catalogDir=self.svc.catalogDir(),
                      preferencesPath=self.svc.preferencesPath())
        seen = []
        svc2.languageChanged.connect(lambda lang: seen.append(lang))
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(seen, [])


class TestBindings(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='thi18n_bind_')
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.catDir = os.path.join(self.tmp, 'catalogs')
        os.makedirs(self.catDir)
        for lang, val, tip in (
                ('zh_TW', '套用 {n}', '提示'), ('zh_CN', '应用 {n}', '提示'),
                ('en', 'Apply {n}', 'Tip')):
            with open(os.path.join(self.catDir, lang + '.json'), 'w',
                      encoding='utf-8') as f:
                json.dump({'common.apply': val, 'common.tip': tip}, f,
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
        self.assertEqual(w._tooltip, 'Tip')
        # overwrite key/params on same widget/property
        setKeyText(w, 'common.apply', 'text', n=2)
        self.assertEqual(w._text, 'Apply 2')
        w.selfDestroy()
        w._text = 'sentinel'
        self.svc.setLanguage('zh_TW', persist=False)
        self.assertEqual(w._text, 'sentinel')

    def test_repeated_bind_text_connects_destroyed_once(self):
        w = _FakeWidget()
        bindText(w, 'common.apply', 'text', n=1)
        setKeyText(w, 'common.apply', 'text', n=2)
        bindText(w, 'common.apply', 'text', n=3)
        self.assertEqual(len(w.destroyed.slots), 1)
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(w._text, 'Apply 3')
        w.selfDestroy()
        self.assertEqual(bindingMod._TEXT_BINDINGS, {})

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

    def test_bind_callback_bound_method_does_not_keep_owner_alive(self):
        class Owner(object):
            def __init__(self):
                self.calls = []

            def onLanguage(self):
                self.calls.append(self_svc.language())

        self_svc = self.svc
        owner = Owner()
        ref = weakref.ref(owner)
        bindCallback(owner, owner.onLanguage, run_now=True)
        self.assertEqual(owner.calls, ['zh_TW'])
        self.assertEqual(len(bindingMod._CALLBACK_BINDINGS), 1)
        del owner
        gc.collect()
        self.assertIsNone(ref())
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(bindingMod._CALLBACK_BINDINGS, [])

    def test_bind_callback_plain_function_owner_gc_removes_listener(self):
        owner = _FakeWidget()
        calls = []
        bindCallback(owner, lambda: calls.append(self.svc.language()))
        ref = weakref.ref(owner)
        del owner
        gc.collect()
        self.assertIsNone(ref())
        self.svc.setLanguage('en', persist=False)
        self.assertEqual(calls, [])
        self.assertEqual(bindingMod._CALLBACK_BINDINGS, [])

    def test_clear_bindings_disconnects_and_reconnects_single_listener(self):
        class _CountingSignal(object):
            def __init__(self):
                self.slots = []
                self.connectCount = 0
                self.disconnectCount = 0

            def connect(self, slot):
                self.connectCount += 1
                self.slots.append(slot)

            def disconnect(self, slot=None):
                self.disconnectCount += 1
                if slot in self.slots:
                    self.slots.remove(slot)

            def emit(self, *args):
                for slot in list(self.slots):
                    slot(*args)

        class _FakeService(object):
            def __init__(self, realSvc):
                self.languageChanged = _CountingSignal()
                self._realSvc = realSvc

            def tr(self, key, **params):
                return self._realSvc.tr(key, **params)

        class _FakeI18nClass(object):
            _svc = None

            @classmethod
            def instance(cls):
                return cls._svc

        signal = _CountingSignal()
        fakeSvc = _FakeService(self.svc)
        fakeSvc.languageChanged = signal
        _FakeI18nClass._svc = fakeSvc
        oldClass = bindingMod.ThI18n
        bindingMod.ThI18n = _FakeI18nClass
        try:
            w = _FakeWidget()
            bindText(w, 'common.apply', 'text', n=1)
            self.assertEqual(signal.connectCount, 1)
            self.assertEqual(len(signal.slots), 1)
            clearBindingsF()
            self.assertEqual(signal.disconnectCount, 1)
            self.assertEqual(signal.slots, [])
            w2 = _FakeWidget()
            bindText(w2, 'common.apply', 'text', n=2)
            self.assertEqual(signal.connectCount, 2)
            self.assertEqual(len(signal.slots), 1)
            self.svc.setLanguage('en', persist=False)
            signal.emit('en')
            self.assertEqual(w2._text, 'Apply 2')
            self.assertEqual(len(signal.slots), 1)
        finally:
            clearBindingsF()
            bindingMod.ThI18n = oldClass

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
        self.assertEqual(combo.itemText(0), 'Tip')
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
        firstArg = ('tr', 'thTrLabelF', 'thTrGroupBoxF', 'thTrCheckBoxF',
                    'thTrRadioButtonF', 'thTrListItemF')
        secondArg = ('setKeyText', 'bindText', 'addTrItem')
        for path in self._pySourcesF():
            with open(path, encoding='utf-8') as f:
                tree = ast.parse(f.read(), path)
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                fn = node.func
                name = fn.id if isinstance(fn, ast.Name) else (
                    fn.attr if isinstance(fn, ast.Attribute) else '')
                keyNodes = []
                if name in firstArg and node.args:
                    keyNodes.append(node.args[0])
                if name == 'thTrWidgetF' and len(node.args) > 1:
                    keyNodes.append(node.args[1])
                if name in secondArg and len(node.args) > 1:
                    keyNodes.append(node.args[1])
                if name == 'setItemKeyText' and len(node.args) > 2:
                    keyNodes.append(node.args[2])
                for kw in node.keywords:
                    if kw.arg in ('tr_key', 'label_key'):
                        keyNodes.append(kw.value)
                    elif kw.arg == 'key' and name == 'thUiButtonF':
                        keyNodes.append(kw.value)
                    elif kw.arg == 'title_key' and name == 'thUiSectionF':
                        keyNodes.append(kw.value)
                for kn in keyNodes:
                    if isinstance(kn, ast.Constant) and isinstance(kn.value, str):
                        key = kn.value
                        if not all(key in self.catalogs[lang]
                                   for lang in self.catalogs):
                            missing.append((os.path.relpath(path, TH_TOOLS_DIR),
                                            node.lineno, key))
        self.assertEqual(missing, [])

    def test_dynamic_key_table_literals_exist_in_catalogs(self):
        import ast
        import re
        prefixes = {k.split('.', 1)[0] for k in self.catalogs['zh_TW']}
        keyRe = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$')
        missing = []
        for path in self._pySourcesF():
            with open(path, encoding='utf-8') as f:
                tree = ast.parse(f.read(), path)
            for node in ast.walk(tree):
                if not (isinstance(node, ast.Constant)
                        and isinstance(node.value, str)
                        and keyRe.match(node.value)
                        and node.value.split('.', 1)[0] in prefixes):
                    continue
                if node.value not in self.catalogs['zh_TW']:
                    missing.append((os.path.relpath(path, TH_TOOLS_DIR),
                                    getattr(node, 'lineno', 0), node.value))
        self.assertEqual(missing, [])

    def test_source_placeholders_and_no_legacy_formatting(self):
        import ast
        self.assertEqual(validateSourcePlaceholdersF(), [])
        bad = []
        for path in self._pySourcesF():
            with open(path, encoding='utf-8') as f:
                tree = ast.parse(f.read(), path)
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and node.attr == 'format' \
                        and isinstance(node.value, ast.Call) \
                        and isinstance(node.value.func, ast.Name) \
                        and node.value.func.id == 'tr':
                    bad.append((os.path.relpath(path, TH_TOOLS_DIR),
                                node.lineno, 'tr(...).format'))
                if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod) \
                        and isinstance(node.left, ast.Call) \
                        and isinstance(node.left.func, ast.Name) \
                        and node.left.func.id == 'tr':
                    bad.append((os.path.relpath(path, TH_TOOLS_DIR),
                                node.lineno, 'tr(...) % ...'))
        self.assertEqual(bad, [])

    def test_legacy_language_api_and_translation_files_removed(self):
        imports = ('ThLanguage', 'QT_TRANSLATE_NOOP')
        hits = []
        for path in self._pySourcesF():
            with open(path, encoding='utf-8') as f:
                src = f.read()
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
