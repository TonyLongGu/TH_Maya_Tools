# -*- coding:utf-8 -*-
"""新工具指南／模板／靜態檢查器的契約測試（純 Python，不需要 Maya／Qt）。

釘住五件事：
1. docs/templates/new_tool/thNewTool.py 與 thNewToolUI.py 是可 compile 的正式 .py，
   結構、框架符號、i18n named placeholder、無硬寫中文都符合 NEW_TOOL_GUIDE。
2. docs/tools/new_tool_check.py 不是空殼：對模板 PASS（不需要 install_dev wrapper 也能過
   dev 階段），對刻意破壞的模板副本（mutation）要轉紅；catalog key 檢查、direct-run
   必要機制與升格 main/install 一致性也要真的會抓。
3. 模板留在 docs/templates，不可放進 thRigToolsFiles（會被安裝包帶走／被 i18n 掃描）。
4. 尾端 direct-run 段只在 __main__ 執行：正常 import 不呼叫 dev helper；install_dev.py
   模板保留為可選例外並仍通過薄 wrapper 驗證。
5. 流程入口文件互相連得到 GUIDE，且已修正舊 legacy install／ThLanguage／舊按鈕名稱的漂移。
"""

import ast
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
CHECKER_PATH = os.path.join(REPO_DIR, 'docs', 'tools', 'new_tool_check.py')
TEMPLATE_DIR = os.path.join(REPO_DIR, 'docs', 'templates', 'new_tool')
TEMPLATE_CORE = os.path.join(TEMPLATE_DIR, 'thNewTool.py')
TEMPLATE_UI = os.path.join(TEMPLATE_DIR, 'thNewToolUI.py')
TEMPLATE_DEV = os.path.join(TEMPLATE_DIR, 'install_dev.py')
DEV_HELPER_PATH = os.path.join(TH_TOOLS_DIR, 'dev', 'thDevInstall.py')
WIDGETS_PATH = os.path.join(
    TH_TOOLS_DIR, 'thRigToolsFiles', 'rig', 'ui', 'widgets.py')
GUIDE_PATH = os.path.join(REPO_DIR, 'docs', 'NEW_TOOL_GUIDE.md')
REAL_XGEN_UI_PATH = os.path.join(
    TH_TOOLS_DIR, 'thRigToolsFiles', 'thXGenGuideFixUI.py')
UI_STYLE_PATH = os.path.join(REPO_DIR, 'docs', 'UI_STYLE.md')
WORKFLOW_PATH = os.path.join(REPO_DIR, 'docs', 'WORKFLOW.md')
IMPORTABLE_PATH = os.path.join(
    REPO_DIR, 'docs', 'tools', 'IMPORTABLE_TOOLBOX.md')
README_PATH = os.path.join(REPO_DIR, 'README.md')

# rig.ui.widgets 會從 _boot／core 星號匯入這些公開名字，不在 widgets.py 本體定義。
_WIDGET_REEXPORTS = {
    'QtCore', 'QtGui', 'QtWidgets', 'tr', 'ThI18n', 'ThUiConfig',
    'bindText', 'setKeyText', 'bindCallback', 'addTrItem', 'addLabelItem',
    'setItemKeyText', 'registerTrWidget', 'unbindWidget', 'clearBindingsF',
    'thTrLabelF', 'thTrGroupBoxF', 'thTrCheckBoxF', 'thTrRadioButtonF',
    'thTrListItemF', 'isTrKeyF',
}


def _loadCheckerF():
    spec = importlib.util.spec_from_file_location('new_tool_check', CHECKER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _readF(path):
    with open(path, 'r', encoding='utf-8') as handle:
        return handle.read()


def _topLevelNamesF(path):
    tree = ast.parse(_readF(path), path)
    return {n.name for n in tree.body
            if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))}


def _widgetNamesF(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
    return names


def _writeF(path, content):
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(content)


class TestNewToolTemplate(unittest.TestCase):

    def setUp(self):
        self.checker = _loadCheckerF()

    # ------------------------------------------------------------ 模板本身

    def test_template_files_exist_and_compile(self):
        for path in (TEMPLATE_CORE, TEMPLATE_UI, TEMPLATE_DEV,
                     CHECKER_PATH, DEV_HELPER_PATH):
            self.assertTrue(os.path.isfile(path), path)
        for path in (TEMPLATE_CORE, TEMPLATE_UI, TEMPLATE_DEV):
            source = _readF(path)
            compile(source, path, 'exec')
            tree = ast.parse(source, path)
            self.assertTrue(ast.get_docstring(tree), '%s 沒有 docstring' % path)

    def test_template_is_not_shipped_inside_package(self):
        for name in ('thNewTool.py', 'thNewToolUI.py'):
            self.assertFalse(
                os.path.exists(os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', name)),
                '模板 %s 不可放進 thRigToolsFiles（會進安裝包、被 i18n 掃描）' % name)

    def test_template_passes_checker_and_cli(self):
        # 例外 install_dev.py 模板仍要驗（可選路徑，不是預設必要）
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=REPO_DIR, template=True,
            prefix='newtool', stage='prototype',
            devWrapperPath=TEMPLATE_DEV)
        self.assertEqual(errors, [], errors)
        result = subprocess.run(
            [sys.executable, CHECKER_PATH, TEMPLATE_CORE,
             '--ui', TEMPLATE_UI, '--template', '--prefix', 'newtool',
             '--dev-wrapper', TEMPLATE_DEV],
            cwd=REPO_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding='utf-8', errors='replace')
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn('SUMMARY errors=0 status=PASS', result.stdout)

    def test_template_passes_dev_stage_without_install_dev_wrapper(self):
        # 預設 direct-run：沒有 install_dev wrapper／dev wrapper 也要通過 prototype 檢查
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=REPO_DIR, template=True,
            prefix='newtool', stage='prototype')
        self.assertEqual(errors, [], errors)
        result = subprocess.run(
            [sys.executable, CHECKER_PATH, TEMPLATE_CORE,
             '--ui', TEMPLATE_UI, '--template', '--prefix', 'newtool'],
            cwd=REPO_DIR, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding='utf-8', errors='replace')
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn('SUMMARY errors=0 status=PASS', result.stdout)
        self.assertFalse(
            os.path.exists(os.path.join(TH_TOOLS_DIR, 'dev', 'install_NewTool.py')),
            '預設 direct-run 不應需要或建立 dev wrapper')
        # 例外 wrapper 模板仍須是有效薄 wrapper
        self.assertEqual(
            self.checker.checkDevWrapperF(TEMPLATE_DEV, 'thNewTool'), [])
        devDoc = ast.get_docstring(ast.parse(_readF(TEMPLATE_DEV))) or ''
        for token in ('例外', '獨立安裝檔', 'dev shelf', 'thDevRunF', 'thDevRunUiF'):
            self.assertIn(token, devDoc, '例外 wrapper 模板 docstring 需說明：%s' % token)

    def test_template_structure_and_framework_symbols(self):
        coreSrc = _readF(TEMPLATE_CORE)
        uiSrc = _readF(TEMPLATE_UI)
        coreTree = ast.parse(coreSrc, TEMPLATE_CORE)
        uiTree = ast.parse(uiSrc, TEMPLATE_UI)

        coreDoc = ast.get_docstring(coreTree) or ''
        for token in ('用途', '用法', '不做的事'):
            self.assertIn(token, coreDoc)
        coreAssigns = {
            target.id for node in coreTree.body if isinstance(node, ast.Assign)
            for target in node.targets if isinstance(target, ast.Name)
        }
        self.assertIn('__version__', coreAssigns)
        self.assertIn('__all__', coreAssigns)
        self.assertIn('thNewToolApplyF', _topLevelNamesF(TEMPLATE_CORE))
        self.assertIn('undoInfo(openChunk=True', coreSrc)
        self.assertIn('closeChunk=True', coreSrc)

        self.assertIn('ThUiToolBoxNewTool', _topLevelNamesF(TEMPLATE_UI))
        for func in ('thShowNewToolWindowF', 'thCloseNewToolWindowF'):
            self.assertIn(func, _topLevelNamesF(TEMPLATE_UI))
        for token in (
                'class ThUiToolBoxNewTool(ThUiToolBox)',
                "label_key='newtool.ui.new_tool.title'",
                'self.topBotton.connShowOtherWinF(self.__class__)',
                '_runF', '_resetF',
                'thUiSectionF(',
                'ThUiFormLayout(',
                'thTrLabelF(',
                'ThUiFieldLabel(',
                'ThUiSeparationLine(',
                'thUiButtonRowF(',
                'ThUiLabelAnnotation(',
                'ThUiOther(',
                'ThUiConfig.pxF(',
                'setKeyText(',
                'addTrItem(',
                'bindCallback(',
                'bindCallback(self, self._onLanguageChangedF)',
                'TOOL_LOG_PREFIX = \'[thNewTool]\'',
                'topLevelWidgets',
                'deleteLater'):
            self.assertIn(token, uiSrc, '模板 UI 缺少：%s' % token)
        # 模板從 widgets 匯入的名字必須真的存在（widgets.py 定義或 _boot/core 轉出）
        widgetsTree = ast.parse(_readF(WIDGETS_PATH), WIDGETS_PATH)
        available = _widgetNamesF(widgetsTree) | _WIDGET_REEXPORTS
        imported = []
        for node in ast.walk(uiTree):
            if (isinstance(node, ast.ImportFrom)
                    and node.module == 'thRigToolsFiles.rig.ui.widgets'):
                imported.extend(alias.name for alias in node.names)
        self.assertTrue(imported)
        missing = sorted(set(imported) - available)
        self.assertEqual(missing, [], '模板匯入不存在的框架符號：%s' % missing)

    def test_template_keys_use_named_placeholders_and_prefix(self):
        coreSrc = _readF(TEMPLATE_CORE)
        uiSrc = _readF(TEMPLATE_UI)
        keys = [key for _lineno, key in self.checker.extractKeysF(coreSrc)]
        keys += [key for _lineno, key in self.checker.extractKeysF(uiSrc)]
        self.assertTrue(keys)
        self.assertTrue(all(key.startswith('newtool.') for key in keys), keys)
        self.assertTrue(any('.core.' in key for key in keys))
        self.assertTrue(any('.ui.' in key for key in keys))
        # tr 呼叫只能用 named placeholder kwargs（p0=...），不可帶位置格式化參數
        for source in (coreSrc, uiSrc):
            for node in ast.walk(ast.parse(source)):
                if (isinstance(node, ast.Call)
                        and self.checker._funcNameF(node.func) == 'tr'
                        and node.args and isinstance(node.args[0], ast.Constant)):
                    self.assertEqual(len(node.args), 1,
                                     'tr() 只可帶 key 位置參數：%r' % node.args[0].value)
                    for kw in node.keywords:
                        self.assertNotEqual(kw.arg, None)

    # ------------------------------------------------------------ 檢查器會抓錯

    def test_raw_cjk_scanner_is_not_vacuous(self):
        sample = "x = '硬寫中文'\ny = tr('some.key')\n"
        bad = self.checker.findRawCjkStringsF(sample)
        self.assertEqual([text for _line, text in bad], ['硬寫中文'])
        allowed = (
            '"""docstring 中文"""\n'
            'def fF():\n'
            '    raise ValueError("例外中文")\n')
        self.assertEqual(self.checker.findRawCjkStringsF(allowed), [])

    def _mutateAndCheckF(self, coreMutate=None, uiMutate=None):
        tmp = tempfile.mkdtemp(prefix='new_tool_tpl_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        coreSrc = _readF(TEMPLATE_CORE)
        uiSrc = _readF(TEMPLATE_UI)
        if coreMutate is not None:
            coreSrc = coreMutate(coreSrc)
        if uiMutate is not None:
            uiSrc = uiMutate(uiSrc)
        corePath = os.path.join(tmp, 'thNewTool.py')
        uiPath = os.path.join(tmp, 'thNewToolUI.py')
        _writeF(corePath, coreSrc)
        _writeF(uiPath, uiSrc)
        return self.checker.checkFilesF(
            corePath, uiPath, repoRoot=REPO_DIR, template=True,
            prefix='newtool', stage='prototype')

    def test_mutation_rejected_cases(self):
        cases = [
            ('硬寫中文', None,
             lambda s: s.replace(
                 "self._printF(tr('newtool.ui.new_tool.options_reset_scene_unchanged'))",
                 "self._printF('硬寫中文')"),
             '硬寫中文'),
            ('舊 i18n API', None,
             lambda s: s + "\nLEGACY_NAME = 'ThLanguage'\n", '舊 i18n'),
            ('非狀態色 setStyleSheet', None,
             lambda s: s.replace(
                 '        self._buildUiF()\n',
                 "        self._buildUiF()\n        self.setStyleSheet('color: red;')\n"),
             'setStyleSheet'),
            ('缺少 connShowOtherWinF', None,
             lambda s: s.replace(
                 '        self.topBotton.connShowOtherWinF(self.__class__)\n', ''),
             'connShowOtherWinF'),
            ('key 前綴／格式', None,
             lambda s: s.replace('newtool.ui.new_tool.title', 'BadKey'),
             'key 不符'),
            ('缺少 __version__', lambda s: s.replace(
                '__version__ = "0.1.0"\n', ''), None, '__version__'),
            ('直接 QGroupBox', None,
             lambda s: s.replace(
                 '        self._helpSectionF()\n',
                 '        self._helpSectionF()\n        QtWidgets.QGroupBox()\n'),
             '禁止直接建立 QGroupBox'),
            ('本機絕對路徑', None,
             lambda s: s + "\nBAD_PATH = r'" + 'C' + ':' + '\\Users' + '\\' + "demo'\n",
             '絕對路徑'),
        ]
        for label, coreMutate, uiMutate, expected in cases:
            with self.subTest(case=label):
                errors = self._mutateAndCheckF(coreMutate, uiMutate)
                joined = '\n'.join(errors)
                self.assertTrue(errors, '%s 應該被 checker 抓到' % label)
                self.assertIn(expected, joined, errors)

    def test_direct_run_checker_catches_mutations(self):
        footer = (
            "if __name__ == '__main__':\n"
            "    from dev.thDevInstall import thDevRunUiF\n"
            "    thDevRunUiF('thNewTool', 'thShowNewToolWindowF')\n")

        def removeFooterF(source):
            self.assertIn(footer, source)
            return source.replace(footer, '')

        cases = [
            ('缺少 direct-run 尾端段', removeFooterF, '缺少 direct-run'),
            ('thDevRunUiF 移到模組最上層',
             lambda s: s.replace(
                 footer,
                 "from dev.thDevInstall import thDevRunUiF\n"
                 "thDevRunUiF('thNewTool', 'thShowNewToolWindowF')\n"),
             '不可執行'),
            ('direct-run 工具 id 不一致',
             lambda s: s.replace(
                 "thDevRunUiF('thNewTool'", "thDevRunUiF('thOtherTool'"),
             '字面工具 id'),
            ('direct-run show 函式不一致',
             lambda s: s.replace(
                 "'thShowNewToolWindowF')", "'thShowOtherToolWindowF')"),
             'show 函式'),
            ('缺少共用 thDevRunUiF 匯入',
             lambda s: s.replace(
                 '    from dev.thDevInstall import thDevRunUiF\n', ''),
             'from dev.thDevInstall import thDevRunUiF'),
            ('缺少 Script Editor bootstrap',
             lambda s: s.replace(
                 "if __name__ == '__main__' and not __package__:",
                 "if '__never__' == '__never__':"),
             'bootstrap'),
        ]
        for label, mutate, expected in cases:
            with self.subTest(case=label):
                errors = self._mutateAndCheckF(uiMutate=mutate)
                joined = '\n'.join(errors)
                self.assertTrue(errors, '%s 應該被 checker 抓到' % label)
                self.assertIn(expected, joined, errors)

    def test_ui_dev_run_section_is_main_guarded_and_uses_shared_helper(self):
        import re
        targets = (
            (TEMPLATE_UI, 'thNewTool', 'thShowNewToolWindowF'),
            (REAL_XGEN_UI_PATH, 'thXGenGuideFix', 'thShowXGenGuideFixWindowF'),
        )
        for path, toolId, showName in targets:
            source = _readF(path)
            tree = ast.parse(source, path)
            self.assertIn(
                "if __name__ == '__main__':", source,
                '%s 缺少尾端 dev run 區段' % path)
            self.assertIn(
                "thDevRunUiF(%r, %r)" % (toolId, showName), source,
                '%s 未用共用 thDevRunUiF 一行呼叫' % path)
            self.assertIn('from dev.thDevInstall import thDevRunUiF', source)
            # dev run helper 呼叫只能在 module-level 的 __name__ == '__main__' 區塊內
            guardedCalls = []
            topLevelCalls = []
            for node in tree.body:
                if not isinstance(node, ast.If):
                    for sub in ast.walk(node):
                        if (isinstance(sub, ast.Call)
                                and self.checker._funcNameF(sub.func) == 'thDevRunUiF'):
                            topLevelCalls.append(sub)
                    continue
                testSrc = ast.get_source_segment(source, node.test) or ''
                for sub in ast.walk(node):
                    if (isinstance(sub, ast.Call)
                            and self.checker._funcNameF(sub.func) == 'thDevRunUiF'):
                        if '__name__' in testSrc and '__main__' in testSrc:
                            guardedCalls.append(sub)
                        else:
                            topLevelCalls.append(sub)
            self.assertEqual(topLevelCalls, [],
                             '%s dev runner 不可在正常 import 時觸發' % path)
            self.assertTrue(guardedCalls,
                            '%s dev runner 呼叫未包在 __name__ == __main__ 守衛內' % path)
            # 檔頭必須有 Script Editor 無 __file__ 的 bootstrap，且也只在 __main__ 跑
            bootstrap = re.search(
                r"if __name__ == '__main__' and not __package__:", source)
            self.assertIsNotNone(bootstrap, '%s 缺少 Script Editor bootstrap' % path)
            self.assertIn('cmdScrollFieldExecuter', source)
            self.assertIn('$gLastFocusedCommandExecuter', source)

    def test_template_ui_normal_import_does_not_run_dev_footer(self):
        """正常 import（__name__ 非 __main__）不執行尾端 dev run，也不呼叫共用 helper。"""
        uiSource = _readF(TEMPLATE_UI)
        moduleNames = (
            'thRigToolsFiles', 'thRigToolsFiles.thNewTool',
            'thRigToolsFiles.rig', 'thRigToolsFiles.rig.ui',
            'thRigToolsFiles.rig.ui.widgets', 'dev', 'dev.thDevInstall',
        )
        saved = {name: sys.modules.get(name) for name in moduleNames}
        calls = []
        try:
            for name in moduleNames:
                sys.modules.pop(name, None)
            pkg = types.ModuleType('thRigToolsFiles')
            pkg.__path__ = []
            core = types.ModuleType('thRigToolsFiles.thNewTool')
            core.__version__ = '0.1.0'
            core.MODE_NORMAL = 'normal'
            core.MODE_STRONG = 'strong'
            core.thNewToolApplyF = lambda **kwargs: {'status': 'ok', 'moved': 0}
            pkg.thNewTool = core
            rig = types.ModuleType('thRigToolsFiles.rig')
            rig.__path__ = []
            rigUi = types.ModuleType('thRigToolsFiles.rig.ui')
            rigUi.__path__ = []
            widgets = types.ModuleType('thRigToolsFiles.rig.ui.widgets')
            widgets.QtCore = types.SimpleNamespace()
            widgets.QtWidgets = types.SimpleNamespace()
            for attr in (
                    'ThUiConfig', 'ThUiComboBox', 'ThUiDoubleSpinBox',
                    'ThUiFieldLabel', 'ThUiFormLayout', 'ThUiLabelAnnotation',
                    'ThUiOther', 'ThUiSeparationLine', 'ThUiToolBox'):
                setattr(widgets, attr, type(attr, (object,), {}))
            for name in (
                    'addTrItem', 'bindCallback', 'setKeyText', 'thTrLabelF',
                    'thUiButtonRowF', 'thUiSectionF', 'tr'):
                setattr(widgets, name, lambda *args, **kwargs: None)
            rig.ui = rigUi
            rigUi.widgets = widgets
            pkg.rig = rig
            devPkg = types.ModuleType('dev')
            devPkg.__path__ = []
            devHelper = types.ModuleType('dev.thDevInstall')

            def _fakeRunUi(*args, **kwargs):
                calls.append((args, kwargs))
                return {'status': 'ok'}

            devHelper.thDevRunUiF = _fakeRunUi
            devPkg.thDevInstall = devHelper
            sys.modules['thRigToolsFiles'] = pkg
            sys.modules['thRigToolsFiles.thNewTool'] = core
            sys.modules['thRigToolsFiles.rig'] = rig
            sys.modules['thRigToolsFiles.rig.ui'] = rigUi
            sys.modules['thRigToolsFiles.rig.ui.widgets'] = widgets
            sys.modules['dev'] = devPkg
            sys.modules['dev.thDevInstall'] = devHelper

            namespace = {
                '__name__': 'thRigToolsFiles.thNewToolUI',
                '__package__': 'thRigToolsFiles',
            }
            exec(compile(uiSource, TEMPLATE_UI, 'exec'), namespace)
            self.assertIn('ThUiToolBoxNewTool', namespace)
            self.assertEqual(calls, [], '正常 import 不可執行尾端 dev run 段')
            # 對照：__main__ 執行時尾端 dev run 段確實會呼叫共用 thDevRunUiF
            mainNamespace = {
                '__name__': '__main__',
                '__package__': 'thRigToolsFiles',
            }
            exec(compile(uiSource, TEMPLATE_UI, 'exec'), mainNamespace)
            self.assertEqual(calls, [(('thNewTool', 'thShowNewToolWindowF'), {})])
        finally:
            for name in moduleNames:
                sys.modules.pop(name, None)
                if saved[name] is not None:
                    sys.modules[name] = saved[name]

    def test_catalog_key_check_is_not_vacuous(self):
        # 不給 catalog（template=False）：模板的 key 不在正式 catalog，應報缺 key
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=REPO_DIR, template=False,
            prefix='newtool', stage='prototype')
        self.assertTrue(any('未同步到三語 catalog' in err for err in errors), errors)
        # 建一份含齊 key 與對應 named placeholder 的暫存 catalog：key 檢查應通過
        keys = [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_CORE))]
        keys += [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_UI))]
        tmp = tempfile.mkdtemp(prefix='new_tool_cat_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        values = {key: 'placeholder' for key in keys}
        values.update({
            'newtool.core.message.moved_d_objects_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.running_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.failed_fmt': '{p0}',
            'newtool.ui.new_tool.done_fmt': '{p0} {p1}',
        })
        for lang in ('zh_TW', 'zh_CN', 'en'):
            _writeF(os.path.join(tmp, lang + '.json'),
                    json.dumps(values, ensure_ascii=False))
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=REPO_DIR, template=False,
            prefix='newtool', stage='prototype', catalogDir=tmp)
        self.assertEqual(errors, [], errors)

    def test_template_compatible_with_latest_i18n_validation(self):
        """與最新 main（b5d3055）的 catalog／呼叫端 named placeholder 驗證相容。"""
        if TH_TOOLS_DIR not in sys.path:
            sys.path.insert(0, TH_TOOLS_DIR)
        from thRigToolsFiles.i18n import catalog as catalogMod
        keys = [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_CORE))]
        keys += [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_UI))]
        values = {key: 'placeholder' for key in keys}
        values.update({
            'newtool.core.message.moved_d_objects_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.running_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.failed_fmt': '{p0}',
            'newtool.ui.new_tool.done_fmt': '{p0} {p1}',
        })
        tmp = tempfile.mkdtemp(prefix='new_tool_i18n_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        catDir = os.path.join(tmp, 'catalogs')
        srcDir = os.path.join(tmp, 'src')
        os.makedirs(catDir)
        os.makedirs(srcDir)
        for lang in ('zh_TW', 'zh_CN', 'en'):
            _writeF(os.path.join(catDir, lang + '.json'),
                    json.dumps(values, ensure_ascii=False))
        _writeF(os.path.join(srcDir, 'thNewTool.py'), _readF(TEMPLATE_CORE))
        _writeF(os.path.join(srcDir, 'thNewToolUI.py'), _readF(TEMPLATE_UI))
        self.assertEqual(catalogMod.validateCatalogsF(catDir), [])
        self.assertEqual(
            catalogMod.validateSourcePlaceholdersF(sourceDir=srcDir, directory=catDir), [])
        # mutation：呼叫端少傳 p1 → 最新驗證器要抓到（證明不是空殼）
        broken = _readF(TEMPLATE_UI).replace(
            "p0=result.get('moved', 0),\n            p1=offset,\n",
            "p0=result.get('moved', 0),\n")
        self.assertNotEqual(broken, _readF(TEMPLATE_UI))
        _writeF(os.path.join(srcDir, 'thNewToolUI.py'), broken)
        errors = catalogMod.validateSourcePlaceholdersF(
            sourceDir=srcDir, directory=catDir)
        self.assertTrue(any('缺 placeholder 參數' in err for err in errors), errors)

    def test_integration_consistency_detects_partial_and_complete(self):
        tmp = tempfile.mkdtemp(prefix='new_tool_repo_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        mainDir = os.path.join(tmp, 'ThRigTools', 'thRigToolsFiles', 'rig', 'ui')
        os.makedirs(mainDir)
        installPath = os.path.join(tmp, 'ThRigTools', 'install.py')
        mainPath = os.path.join(mainDir, 'main.py')
        uiTree = ast.parse(_readF(TEMPLATE_UI))
        kwargs = dict(coreStem='thNewTool', uiStem='thNewToolUI',
                      toolboxClass='ThUiToolBoxNewTool', uiTree=uiTree,
                      repoRoot=tmp, stage='promoted')
        _writeF(installPath, '')
        _writeF(mainPath, '')
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertTrue(any('main.py' in err for err in errors), errors)
        self.assertTrue(any('install.py' in err for err in errors), errors)

        goodMain = (
            "def commonModeF(self, layout):\n"
            "    from thRigToolsFiles.thNewToolUI import ThUiToolBoxNewTool\n"
            "    widgetList.append(ThUiToolBoxNewTool(layout, False))\n")
        _writeF(mainPath, goodMain)
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertTrue(any('install.py' in err for err in errors), errors)
        self.assertFalse(any('main.py' in err for err in errors), errors)

        goodInstall = (
            "_TH_INTERNAL_TOOLS = (\n"
            "    'thRigToolsFiles.thNewTool',\n"
            "    'thRigToolsFiles.thNewToolUI',\n"
            ")\n"
            "def _closeOldWindowsF():\n"
            "    titles = ('New Tool',)\n"
            "    return titles\n")
        _writeF(installPath, goodInstall)
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertEqual(errors, [], errors)

        # 只有 install.py 有項目但 _closeOldWindowsF 沒加標題 → 仍要轉紅
        _writeF(installPath, goodInstall.replace("('New Tool',)", "('Other',)"))
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertTrue(any('_closeOldWindowsF' in err for err in errors), errors)

        # 禁止 per-tool installer（ThRigTools 根目錄）
        _writeF(installPath, goodInstall)
        _writeF(os.path.join(tmp, 'ThRigTools', 'install_newTool.py'), '# bad\n')
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertTrue(any('禁止新增 per-tool 安裝檔' in err for err in errors), errors)
        os.remove(os.path.join(tmp, 'ThRigTools', 'install_newTool.py'))

        # 升格後殘留 dev 薄 wrapper → 要轉紅
        devDir = os.path.join(tmp, 'ThRigTools', 'dev')
        os.makedirs(devDir)
        leftover = os.path.join(devDir, 'install_NewTool.py')
        _writeF(leftover, _readF(TEMPLATE_DEV))
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertTrue(any('升格後必須刪除 dev wrapper' in err for err in errors),
                        errors)
        os.remove(leftover)
        errors = self.checker.checkIntegrationF(**kwargs)
        self.assertEqual(errors, [], errors)

    def test_dev_wrapper_checker_catches_mutations(self):
        self.assertEqual(
            self.checker.checkDevWrapperF(TEMPLATE_DEV, 'thNewTool'), [])
        base = _readF(TEMPLATE_DEV)
        call = "thDevInstallF('thNewTool')"
        self.assertIn(call, base)
        cases = [
            ('直接 shelfButton', lambda s: s.replace(
                call, "thDevInstallF('thNewTool')\nshelfButton()"), '不可直接呼叫 shelfButton'),
            ('工具 id 不一致', lambda s: s.replace(
                call, "thDevInstallF('thOtherTool')"), '字面工具 id'),
            ('直接 import maya', lambda s: s + '\nimport maya.cmds\n', '只能 import'),
            ('直接寫檔 open', lambda s: s.replace(
                call, "open('x.txt', 'w')\n" + call), '不可直接呼叫 open'),
            ('直接 exec', lambda s: s.replace(
                call, "exec('x = 1')\n" + call), '不可直接呼叫 exec'),
            ('重複呼叫 helper', lambda s: s.replace(
                call, call + '\n' + call), '恰好呼叫一次'),
            ('缺少 docstring', lambda s: 'import os\n' + s,
             '缺少 docstring'),
        ]
        for label, mutate, expected in cases:
            with self.subTest(case=label):
                tmp = tempfile.mkdtemp(prefix='dev_wrapper_mut_')
                self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
                path = os.path.join(tmp, 'install_NewTool.py')
                _writeF(path, mutate(base))
                errors = self.checker.checkDevWrapperF(path, 'thNewTool')
                self.assertTrue(errors, '%s 應該被 checker 抓到' % label)
                self.assertIn(expected, '\n'.join(errors), errors)

    def test_dev_stage_wrapper_validated_and_promoted_rejects_leftover(self):
        tmp = tempfile.mkdtemp(prefix='new_tool_dev_repo_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        toolsDir = os.path.join(tmp, 'ThRigTools')
        devDir = os.path.join(toolsDir, 'dev')
        os.makedirs(devDir)
        os.makedirs(os.path.join(toolsDir, 'thRigToolsFiles', 'rig', 'ui'))
        _writeF(os.path.join(toolsDir, 'install.py'), '')
        _writeF(os.path.join(toolsDir, 'thRigToolsFiles', 'rig', 'ui', 'main.py'), '')
        wrapperPath = os.path.join(devDir, 'install_NewTool.py')
        _writeF(wrapperPath, _readF(TEMPLATE_DEV))

        keys = [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_CORE))]
        keys += [k for _line, k in self.checker.extractKeysF(_readF(TEMPLATE_UI))]
        catDir = os.path.join(tmp, 'catalogs')
        os.makedirs(catDir)
        values = {key: 'placeholder' for key in keys}
        values.update({
            'newtool.core.message.moved_d_objects_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.running_fmt': '{p0} {p1}',
            'newtool.ui.new_tool.failed_fmt': '{p0}',
            'newtool.ui.new_tool.done_fmt': '{p0} {p1}',
        })
        for lang in ('zh_TW', 'zh_CN', 'en'):
            _writeF(os.path.join(catDir, lang + '.json'),
                    json.dumps(values, ensure_ascii=False))

        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=tmp, template=False,
            prefix='newtool', stage='prototype', catalogDir=catDir)
        self.assertEqual(errors, [], errors)

        # dev 期根目錄放 legacy per-tool 安裝檔仍要被抓
        legacy = os.path.join(toolsDir, 'install_NewTool.py')
        _writeF(legacy, '# legacy\n')
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=tmp, template=False,
            prefix='newtool', stage='prototype', catalogDir=catDir)
        self.assertTrue(any('禁止新增 per-tool 安裝檔' in err for err in errors),
                        errors)
        os.remove(legacy)

        # dev wrapper 被塞入 Maya 邏輯 → prototype 檢查要轉紅
        _writeF(wrapperPath, _readF(TEMPLATE_DEV) + '\nimport maya.cmds\n')
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=tmp, template=False,
            prefix='newtool', stage='prototype', catalogDir=catDir)
        self.assertTrue(any('只能 import' in err for err in errors), errors)
        _writeF(wrapperPath, _readF(TEMPLATE_DEV))

        # 升格（main/install 完成但 wrapper 還在）→ promoted 要轉紅
        errors = self.checker.checkFilesF(
            TEMPLATE_CORE, TEMPLATE_UI, repoRoot=tmp, template=False,
            prefix='newtool', stage='promoted', catalogDir=catDir)
        self.assertTrue(any('升格後必須刪除 dev wrapper' in err for err in errors),
                        errors)


class TestWorkflowDocsLinks(unittest.TestCase):

    def test_new_tool_guide_is_linked_from_entry_docs(self):
        workflow = _readF(WORKFLOW_PATH)
        self.assertIn('NEW_TOOL_GUIDE.md', workflow)
        self.assertIn('UI_STYLE.md', workflow)
        readme = _readF(README_PATH)
        self.assertIn('NEW_TOOL_GUIDE.md', readme)
        self.assertIn('docs/templates/new_tool/', readme)
        importable = _readF(IMPORTABLE_PATH)
        self.assertIn('NEW_TOOL_GUIDE.md', importable)
        uiStyle = _readF(UI_STYLE_PATH)
        self.assertIn('NEW_TOOL_GUIDE.md', uiStyle)

    def test_guide_referenced_files_exist(self):
        guide = _readF(GUIDE_PATH)
        for required in (
                'docs/UI_STYLE.md',
                'docs/WORKFLOW.md',
                'docs/templates/new_tool/thNewTool.py',
                'docs/templates/new_tool/thNewToolUI.py',
                'docs/templates/new_tool/install_dev.py',
                'ThRigTools/dev/thDevInstall.py',
                'docs/tools/new_tool_check.py'):
            self.assertIn(required, guide)
        self.assertTrue(os.path.isfile(TEMPLATE_CORE))
        self.assertTrue(os.path.isfile(TEMPLATE_UI))
        self.assertTrue(os.path.isfile(TEMPLATE_DEV))
        self.assertTrue(os.path.isfile(DEV_HELPER_PATH))
        self.assertTrue(os.path.isfile(CHECKER_PATH))
        # GUIDE 裡反引號標的具體 repo 路徑必須存在（跳過 <Name> 佔位）
        import re
        for match in re.finditer(r'`([^`]+\.(?:py|md|json))`', guide):
            rel = match.group(1)
            if '<' in rel or '>' in rel or '{' in rel or '*' in rel:
                continue
            if rel.startswith(('docs/', 'ThRigTools/')) or rel == 'README.md':
                self.assertTrue(
                    os.path.exists(os.path.join(REPO_DIR, rel)),
                    'GUIDE 指向不存在的檔案：%s' % rel)

    def test_stale_docs_are_fixed(self):
        uiStyle = _readF(UI_STYLE_PATH)
        self.assertNotIn('舊三支安裝檔保留為 legacy', uiStyle)
        self.assertNotIn('lupdate／lrelease 6.x 重出）並通過', uiStyle)
        cvDoc = _readF(os.path.join(REPO_DIR, 'docs', 'tools', 'thCurveCVSmooth.md'))
        self.assertNotIn('ThLanguage.tr', cvDoc)
        self.assertNotIn('ThLanguage', cvDoc)
        nav = _readF(os.path.join(REPO_DIR, 'docs', 'RIG_PY_NAVIGATION.md'))
        self.assertNotIn('ThLanguage', nav)
        waveDoc = _readF(os.path.join(REPO_DIR, 'docs', 'tools', 'thTentacleWaveUI.md'))
        self.assertNotIn('8. **清空**', waveDoc)
        self.assertTrue(os.path.isfile(
            os.path.join(REPO_DIR, 'docs', 'tools', 'thHairCard2Curve.md')))
        # 預設 direct-run 流程：新工具不需要安裝檔、在 Script Editor 直接執行 UI 檔測試；
        # install_dev.py／thin wrapper 要明寫是例外（獨立安裝檔分享或 dev shelf 按鈕）。
        guide = _readF(GUIDE_PATH)
        importable = _readF(IMPORTABLE_PATH)
        readme = _readF(README_PATH)
        workflow = _readF(WORKFLOW_PATH)
        self.assertIn('ThRigTools/dev/install_<Name>.py', guide)
        self.assertIn('thDevUninstallF', guide)
        self.assertIn('install_dev.py', guide)
        self.assertIn('DEV ', guide)
        self.assertNotIn('不新增 temporary shelf、不改 `main.py`', guide)
        self.assertIn('dev', importable.lower())
        self.assertIn('install_dev.py', importable)
        self.assertIn('install_dev.py', readme)
        # Script Editor 直接執行 UI 檔的 dev run 流程與共用 helper 要有文件
        for text in (guide, readme, workflow, uiStyle, importable):
            self.assertIn('thDevRunUiF', text)
            self.assertIn('File > Open Script', text)
        self.assertIn('thDevRunUiF', guide)
        self.assertIn('thDevRunUiFileF', guide)
        self.assertIn('thDevRunF', guide)
        self.assertIn('__file__', guide)
        self.assertIn('__name__', guide)
        self.assertIn('cmdScrollFieldExecuter', guide)
        self.assertIn('不需要安裝檔', guide)
        self.assertIn('例外', guide)
        self.assertIn('獨立安裝檔', guide)
        self.assertIn('dev shelf', guide)
        for text in (guide, readme, workflow, uiStyle, importable):
            self.assertNotIn('兩階段流程', text)
            self.assertNotIn('走兩階段', text)
        self.assertNotIn('安裝分兩階段', guide)
        self.assertNotIn('流程是兩階段', workflow)
        self.assertIn('不需要安裝檔', readme)
        self.assertIn('例外', readme)
        self.assertIn('不需要安裝檔', workflow)
        self.assertIn('例外', workflow)
        # 例外 install_dev wrapper 文件仍要說明與共用 helper 的關係與移除
        for token in ('thDevRunF', 'thDevUninstallF', 'DEV '):
            self.assertIn(token, guide)
            self.assertIn(token, importable)


if __name__ == '__main__':
    unittest.main(verbosity=2)
