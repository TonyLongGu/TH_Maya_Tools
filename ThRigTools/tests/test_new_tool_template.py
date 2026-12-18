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
6. 乾淨直譯 UI 檔（無預先 sys.path，模擬 Maya __main__／persistent globals
   __name__ 非 __main__／__package__ 有舊值／__file__ 缺失或 stale／多個 executer
   且 focused 不是目前檔名／cwd 或 sys.path fallback）時頂部核心 import 必須先由檔頭
   bootstrap 生效並正確定位 repo；無 bootstrap 或 checker 放鬆的 mutation 要轉紅。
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


def _pythonExeF():
    """找可當獨立子程序的 Python 直譯器（Maya GUI 內 sys.executable 是 maya.exe）。"""
    candidates = [sys.executable or '']
    for name in ('python', 'python3', 'mayapy'):
        path = shutil.which(name)
        if path:
            candidates.append(path)
    for exe in candidates:
        base = os.path.basename(exe).lower()
        if base.startswith(('python', 'mayapy')):
            return exe
    return None


def _stripBootstrapF(source):
    """移除頂部 bootstrap 實作，供 direct-run negative／mutation 測試使用。

    保留 ``_thDevDirectRun = True``（走直接執行分支），但不做任何 sys.path 定位，
    重現「沒有 bootstrap 就會 ModuleNotFoundError」的原 bug。
    """
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    drop = set()
    replaced = False
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef)
                and node.name == '_thDevPrepareDirectRunF'):
            for lineno in range(node.lineno, node.end_lineno + 1):
                drop.add(lineno)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Name)
                        and target.id == '_thDevDirectRun'):
                    lines[node.lineno - 1] = '_thDevDirectRun = True\n'
                    replaced = True
    if not drop or not replaced:
        raise AssertionError('找不到頂部 bootstrap 可移除')
    return ''.join(line for idx, line in enumerate(lines, 1)
                   if idx not in drop)


def _runDirectUiFileF(uiSource, coreSource, coreStem, uiStem, toolboxClass,
                      mode='no_package_key'):
    """在乾淨的隔離 Python 子程序直譯 UI 檔（模擬 Maya Script Editor 直接執行）。

    - 子程序用 -I 啟動，sys.path 不含 repo／ThRigTools（測試 sys.path fallback 除外）；
      cwd 為系統暫存區以外的空白暫存目錄。
    - 模式可模擬：__name__／__package__ 缺失或 persistent globals 有舊值、__file__
      缺失或 stale、單一／多個 executer 且 focused 不是目前檔名、cwd／sys.path／已載入
      套件 fallback，以及完全無線索時的明確 ImportError 訊息。
    - 頂部核心／widgets import 會真的執行，fake dev.thDevInstall 只記錄呼叫。
    """
    pythonExe = _pythonExeF()
    if not pythonExe:
        raise unittest.SkipTest('找不到可用 Python 子程序直譯器')
    tmp = tempfile.mkdtemp(prefix='new_tool_direct_exec_')
    otherTmp = tempfile.mkdtemp(prefix='new_tool_other_')
    neutralCwd = tempfile.mkdtemp(prefix='new_tool_neutral_cwd_')
    try:
        toolsRoot = os.path.join(tmp, 'ThRigTools')
        pkgDir = os.path.join(toolsRoot, 'thRigToolsFiles')
        rigUiDir = os.path.join(pkgDir, 'rig', 'ui')
        devDir = os.path.join(toolsRoot, 'dev')
        for folder in (pkgDir, rigUiDir, devDir):
            os.makedirs(folder, exist_ok=True)
        _writeF(os.path.join(pkgDir, '__init__.py'), '# fake package\n')
        _writeF(os.path.join(pkgDir, 'rig', '__init__.py'), '# fake rig\n')
        _writeF(os.path.join(rigUiDir, '__init__.py'), '# fake rig.ui\n')
        _writeF(os.path.join(rigUiDir, 'widgets.py'), (
            'for _name in (\n'
            "        'QtCore', 'QtWidgets', 'ThUiConfig', 'ThUiComboBox',\n"
            "        'ThUiDoubleSpinBox', 'ThUiFieldLabel', 'ThUiFormLayout',\n"
            "        'ThUiLabelAnnotation', 'ThUiOther', 'ThUiSeparationLine',\n"
            "        'ThUiToolBox'):\n"
            '    globals()[_name] = type(_name, (object,), {})\n'
            'for _name in (\n'
            "        'addTrItem', 'bindCallback', 'setKeyText', 'thTrLabelF',\n"
            "        'thUiButtonRowF', 'thUiSectionF', 'tr'):\n"
            '    globals()[_name] = lambda *args, **kwargs: None\n'
        ))
        _writeF(os.path.join(devDir, '__init__.py'), '# fake dev\n')
        logPath = os.path.join(toolsRoot, 'dev_calls.json')
        # 共用 dev helper 用 repo 真正的 thDevInstall.py（涵蓋 shared bootstrap 定位），
        # 只覆寫尾端 thDevRunUiF 記錄呼叫內容。
        _writeF(os.path.join(devDir, 'thDevInstall.py'),
                _readF(DEV_HELPER_PATH) + '\n\n' + (
            'import json\n'
            'def thDevRunUiF(tool_id, show_func_name=None, **kwargs):\n'
            '    data = {"tool_id": tool_id, "show_func": show_func_name,\n'
            '            "ui_file": globals().get("__file__"),\n'
            '            "sys_path": list(sys.path)}\n'
            '    with open(%r, "w", encoding="utf-8") as handle:\n'
            '        json.dump(data, handle)\n'
            '    return data\n'
        ) % logPath)
        corePath = os.path.join(pkgDir, coreStem + '.py')
        uiPath = os.path.join(pkgDir, uiStem + '.py')
        otherPath = os.path.join(otherTmp, 'other_script.py')
        _writeF(corePath, coreSource)
        _writeF(uiPath, uiSource)
        secondCore = os.path.join(pkgDir, 'thSecondTool.py')
        secondUi = os.path.join(pkgDir, 'thSecondToolUI.py')
        _writeF(secondCore, coreSource)
        secondSource = _readF(TEMPLATE_UI)
        secondSource = secondSource.replace('thNewTool', 'thSecondTool')
        secondSource = secondSource.replace('NewTool', 'SecondTool')
        _writeF(secondUi, secondSource)
        _writeF(otherPath, '# unrelated script outside any ThRigTools repo\n')
        driverPath = os.path.join(tmp, 'driver.py')
        resultPath = os.path.join(tmp, 'result.json')
        _writeF(driverPath, (
            'import json, os, sys, traceback, types\n'
            'mode, tools_root, ui_path, core_mod, toolbox_class, log_path, result_path, other_path = sys.argv[1:9]\n'
            'def write_result(data):\n'
            '    with open(result_path, "w", encoding="utf-8") as handle:\n'
            '        json.dump(data, handle, ensure_ascii=False, indent=2)\n'
            'result = {}\n'
            '# Keep the child isolated from the temp parent containing ThRigTools.\n'
            'tmp_root = os.path.normcase(os.path.abspath(os.path.dirname(tools_root)))\n'
            'sys.path[:] = [p for p in sys.path if not (p and os.path.normcase(os.path.abspath(p)).startswith(tmp_root))]\n'
            'if mode == "sys_path_root":\n'
            '    sys.path.insert(0, tools_root)\n'
            'if mode == "cwd_repo_parent":\n'
            '    os.chdir(os.path.dirname(tools_root))\n'
            'result["before_thrig_path"] = [p for p in sys.path if "ThRigTools" in p]\n'
            'if mode == "loaded_module_no_executers":\n'
            '    pkg_dir = os.path.join(tools_root, "thRigToolsFiles")\n'
            '    fake_pkg = types.ModuleType("thRigToolsFiles")\n'
            '    fake_pkg.__path__ = [pkg_dir]\n'
            '    fake_pkg.__file__ = os.path.join(pkg_dir, "__init__.py")\n'
            '    fake_pkg.__package__ = "thRigToolsFiles"\n'
            '    sys.modules["thRigToolsFiles"] = fake_pkg\n'
            'result["before_thrig_modules"] = [n for n in sys.modules if n == "thRigToolsFiles" or n.startswith("thRigToolsFiles.") or n == "dev" or n.startswith("dev.")]\n'
            'if mode != "file_present":\n'
            '    maya = types.ModuleType("maya")\n'
            '    cmds = types.ModuleType("maya.cmds")\n'
            '    mel = types.ModuleType("maya.mel")\n'
            '    last_focused = "cmdScrollFieldExecuter1"\n'
            '    current_filename = ui_path\n'
            '    executer_files = {"cmdScrollFieldExecuter1": ui_path}\n'
            '    if mode == "last_focused_empty":\n'
            '        last_focused = "cmdScrollFieldExecuter2"\n'
            '        executer_files = {"cmdScrollFieldExecuter1": ui_path,\n'
            '                          "cmdScrollFieldExecuter2": ""}\n'
            '    elif mode in ("multi_executer_wrong_focus", "stale_file_wrong_focus"):\n'
            '        last_focused = "cmdScrollFieldExecuter2"\n'
            '        current_filename = ""\n'
            '        executer_files = {"cmdScrollFieldExecuter1": ui_path,\n'
            '                          "cmdScrollFieldExecuter2": other_path,\n'
            '                          "cmdScrollFieldExecuter3": ""}\n'
            '    elif mode in ("cwd_repo_parent", "sys_path_root", "no_location",\n'
            '                  "loaded_module_no_executers"):\n'
            '        last_focused = ""\n'
            '        current_filename = ""\n'
            '        executer_files = {"cmdScrollFieldExecuter1": "",\n'
            '                          "cmdScrollFieldExecuter2": ""}\n'
            '    def cmdScrollFieldExecuter(ctrl, **kwargs):\n'
            '        if (kwargs.get("q") or kwargs.get("query")) and kwargs.get("filename"):\n'
            '            return executer_files.get(ctrl, "")\n'
            '        return ""\n'
            '    def lsUI(**kwargs):\n'
            '        if kwargs.get("type") == "cmdScrollFieldExecuter":\n'
            '            return list(executer_files)\n'
            '        return []\n'
            '    def mel_eval(expr):\n'
            '        if expr == "$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter":\n'
            '            return last_focused\n'
            '        if expr == "getCurrentExecuterFilename()":\n'
            '            return current_filename\n'
            '        raise RuntimeError("unexpected mel.eval: %r" % (expr,))\n'
            '    cmds.cmdScrollFieldExecuter = cmdScrollFieldExecuter\n'
            '    cmds.lsUI = lsUI\n'
            '    mel.eval = mel_eval\n'
            '    maya.cmds = cmds\n'
            '    maya.mel = mel\n'
            '    sys.modules["maya"] = maya\n'
            '    sys.modules["maya.cmds"] = cmds\n'
            '    sys.modules["maya.mel"] = mel\n'
            'namespace = {"__name__": "__main__"}\n'
            'if mode == "persistent_globals":\n'
            '    namespace["__name__"] = "persistent_session_name"\n'
            '    namespace["__package__"] = "stale_package_value"\n'
            'elif mode == "persistent_package_like":\n'
            '    namespace["__name__"] = "thRigToolsFiles." + os.path.basename(ui_path)[:-3]\n'
            '    namespace["__package__"] = "thRigToolsFiles"\n'
            'elif mode != "no_package_key":\n'
            '    namespace["__package__"] = None\n'
            'if mode == "file_present":\n'
            '    namespace["__file__"] = ui_path\n'
            'elif mode == "file_none":\n'
            '    namespace["__file__"] = None\n'
            'elif mode in ("stale_file", "stale_file_wrong_focus"):\n'
            '    namespace["__file__"] = other_path\n'
            'try:\n'
            '    with open(ui_path, encoding="utf-8") as handle:\n'
            '        source = handle.read()\n'
            '    exec(compile(source, "<maya console>", "exec"), namespace)\n'
            '    result["error"] = None\n'
            'except BaseException:\n'
            '    result["error"] = traceback.format_exc()\n'
            'if mode == "two_tools_script_editor":\n'
            '    with open(log_path, encoding="utf-8") as handle:\n'
            '        result["dev_call_1"] = json.load(handle)\n'
            '    os.remove(log_path)\n'
            '    second_ui_path = os.path.join(os.path.dirname(ui_path), "thSecondToolUI.py")\n'
            '    current_filename = second_ui_path\n'
            '    last_focused = "cmdScrollFieldExecuter2"\n'
            '    executer_files = {"cmdScrollFieldExecuter1": ui_path,\n'
            '                      "cmdScrollFieldExecuter2": second_ui_path}\n'
            '    try:\n'
            '        with open(second_ui_path, encoding="utf-8") as handle:\n'
            '            second_source = handle.read()\n'
            '        exec(compile(second_source, "<maya console>", "exec"), namespace)\n'
            '        result["error_second"] = None\n'
            '    except BaseException:\n'
            '        result["error_second"] = traceback.format_exc()\n'
            '    result["has_second_toolbox"] = "ThUiToolBoxSecondTool" in namespace\n'
            'result["after_thrig_path"] = [p for p in sys.path if "ThRigTools" in p]\n'
            'result["core_file"] = getattr(sys.modules.get(core_mod), "__file__", None)\n'
            'result["widgets_file"] = getattr(sys.modules.get("thRigToolsFiles.rig.ui.widgets"), "__file__", None)\n'
            'result["has_toolbox"] = toolbox_class in namespace\n'
            'result["direct_flag"] = namespace.get("_thDevDirectRun")\n'
            'if os.path.isfile(log_path):\n'
            '    with open(log_path, encoding="utf-8") as handle:\n'
            '        result["dev_call"] = json.load(handle)\n'
            'else:\n'
            '    result["dev_call"] = None\n'
            'write_result(result)\n'
        ))
        env = dict(os.environ)
        env.pop('PYTHONPATH', None)
        env['PYTHONIOENCODING'] = 'utf-8'
        proc = subprocess.run(
            [pythonExe, '-I', driverPath, mode, toolsRoot, uiPath,
             'thRigToolsFiles.' + coreStem, toolboxClass, logPath,
             resultPath, otherPath],
            cwd=neutralCwd, env=env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding='utf-8',
            errors='replace', timeout=45)
        if not os.path.isfile(resultPath):
            raise AssertionError(
                'direct-run 子程序沒有寫出結果（returncode=%r）：\n%s'
                % (proc.returncode, proc.stdout))
        with open(resultPath, 'r', encoding='utf-8') as handle:
            result = json.load(handle)
        result['_returncode'] = proc.returncode
        result['_output'] = proc.stdout
        result['_root'] = toolsRoot
        return result
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(otherTmp, ignore_errors=True)
        shutil.rmtree(neutralCwd, ignore_errors=True)


_TEMPLATE_CORE_STUB = (
    '__version__ = "0.1.0"\n'
    'MODE_NORMAL = "normal"\n'
    'MODE_STRONG = "strong"\n'
    'def thNewToolApplyF(**kwargs):\n'
    '    return {"status": "ok", "moved": 0}\n'
)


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
        # 獨立視窗必須保留 top title bar（只隱藏 +／...／? 按鈕），不能 top.hide()
        self.assertNotIn('top.hide()', uiSrc,
                         '模板獨立視窗不可隱藏 top title bar')
        self.assertIn('top.show()', uiSrc)
        for path in (TEMPLATE_UI, REAL_XGEN_UI_PATH):
            realSrc = _readF(path)
            self.assertNotIn('top.hide()', realSrc,
                             '%s 獨立視窗不可隱藏 top title bar' % path)
            self.assertIn('top.show()', realSrc)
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

    def test_reviewed_legacy_tools_pass_promoted_and_required_helpers_kept(self):
        # 六支已升格工具都應 PASS；四支 legacy 只放寬明確列出的 helper 例外。
        for name in ('thCurveCVSmooth', 'thHairCard2Curve',
                     'thTentacleWave', 'thTentacleSpring',
                     'thXGenGuideFix', 'thTimeFrameConvert'):
            with self.subTest(tool=name):
                corePath = os.path.join(
                    TH_TOOLS_DIR, 'thRigToolsFiles', name + '.py')
                uiPath = os.path.join(
                    TH_TOOLS_DIR, 'thRigToolsFiles', name + 'UI.py')
                errors = self.checker.checkFilesF(
                    corePath, uiPath, repoRoot=REPO_DIR, stage='promoted')
                self.assertEqual(errors, [], errors)
        # 必檢清單本身不可被刪項目；例外只是獨立、範圍限定的豁免表。
        for token in ('ThUiFormLayout', 'thTrLabelF', 'ThUiFieldLabel',
                      'ThUiOther'):
            self.assertIn(token, self.checker._UI_REQUIRED_CALLS)
        for stem, allowed in (
                ('thCurveCVSmoothUI', {'ThUiFieldLabel'}),
                ('thHairCard2CurveUI', {'ThUiFieldLabel'}),
                ('thTentacleWaveUI', {'ThUiFormLayout'}),
                ('thTentacleSpringUI', {'ThUiFormLayout', 'thTrLabelF'})):
            self.assertEqual(
                set(self.checker._LEGACY_UI_REQUIRED_CALL_EXCEPTIONS[stem]),
                allowed)
        # 例外限縮：同一支 legacy UI 換成非例外檔名，仍要因缺 helper 轉紅。
        tmp = tempfile.mkdtemp(prefix='new_tool_legacy_scope_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        cloneCore = os.path.join(tmp, 'thTentacleSpringClone.py')
        cloneUi = os.path.join(tmp, 'thTentacleSpringCloneUI.py')
        _writeF(cloneCore, _readF(os.path.join(
            TH_TOOLS_DIR, 'thRigToolsFiles', 'thTentacleSpring.py')))
        _writeF(cloneUi, _readF(os.path.join(
            TH_TOOLS_DIR, 'thRigToolsFiles', 'thTentacleSpringUI.py')))
        errors = self.checker.checkFilesF(
            cloneCore, cloneUi, repoRoot=REPO_DIR, stage='prototype')
        joined = '\n'.join(errors)
        self.assertIn('UI 必須使用框架元件／helper：ThUiFormLayout', joined,
                      errors)
        self.assertIn('UI 必須使用框架元件／helper：thTrLabelF', joined,
                      errors)

    def test_thuiother_accepts_inheritance_and_reports_unused(self):
        # 模板直接用 ThUiOther(...) 已由 PASS 證明；改成 class 繼承也要通過。
        def toSubclassF(source):
            self.assertIn('window = ThUiOther(', source)
            source = source.replace(
                'window = ThUiOther(', 'window = _NewToolWindow(')
            marker = 'def thShowNewToolWindowF(parent=None):'
            self.assertIn(marker, source)
            return source.replace(
                marker,
                'class _NewToolWindow(ThUiOther):\n'
                '    pass\n\n\n'
                + marker)

        errors = self._mutateAndCheckF(uiMutate=toSubclassF)
        self.assertEqual(errors, [], errors)
        # 真正沒用到（既非直接呼叫也非繼承）才報錯。
        errors = self._mutateAndCheckF(
            uiMutate=lambda s: s.replace(
                'window = ThUiOther(', 'window = _MissingOther('))
        joined = '\n'.join(errors)
        self.assertIn('UI 必須使用框架元件／helper：ThUiOther', joined, errors)

    def test_template_missing_framework_helpers_still_fails(self):
        cases = [
            ('ThUiFormLayout',
             lambda s: s.replace('ThUiFormLayout()', '_FakeFormLayout()')),
            ('thTrLabelF',
             lambda s: s.replace('thTrLabelF(', '_fakeTrLabel(')),
            ('ThUiFieldLabel',
             lambda s: s.replace('ThUiFieldLabel(', '_fakeFieldLabel(')),
            ('ThUiOther',
             lambda s: s.replace('ThUiOther(', '_fakeOther(')),
        ]
        for token, mutate in cases:
            with self.subTest(token=token):
                errors = self._mutateAndCheckF(uiMutate=mutate)
                joined = '\n'.join(errors)
                self.assertIn(
                    'UI 必須使用框架元件／helper：%s' % token, joined, errors)

    def test_direct_run_checker_catches_mutations(self):
        footer = (
            "if _thDevDirectRun:\n"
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
            ('direct-run 尾端退回只用 __main__ 判斷',
             lambda s: s.replace(
                 "if _thDevDirectRun:\n    from dev.thDevInstall",
                 "if __name__ == '__main__':\n    from dev.thDevInstall"),
             'direct-run'),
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
                 "def _thDevPrepareDirectRunF():",
                 "def _notBootstrapF():").replace(
                 "_thDevDirectRun = _thDevPrepareDirectRunF()",
                 "_thDevDirectRun = True"),
             'bootstrap'),
            ('bootstrap 排在套件 import 之後',
             lambda s: "from thRigToolsFiles import thNewTool as _badOrder\n" + s,
             '必須排在所有'),
            ('bootstrap 未委派共用定位 helper',
             lambda s: s.replace(
                 "return runpy.run_path(_h)['thDevPrepareDirectRunF'](_g, _files, _h)",
                 'return True'),
             '委派共用 thDevPrepareDirectRunF'),
            ('bootstrap 未載入 dev/thDevInstall.py',
             lambda s: s.replace("'thDevInstall.py'", "'other.py'"),
             'dev/thDevInstall.py'),
            ('bootstrap 過於肥大（回到複製大段定位）',
             lambda s: s.replace(
                 '    return True\n\n\n_thDevDirectRun',
                 ''.join('    _extra%d = 1\n' % i for i in range(70))
                 + '    return True\n\n\n_thDevDirectRun'),
             '過於肥大'),
            ('bootstrap 未用 globals 安全判斷 __package__',
             lambda s: s.replace(
                 "globals().get('__package__')",
                 '__package__'),
             'globals()'),
            ('bootstrap 未用 globals 安全判斷 __name__',
             lambda s: s.replace(
                 "globals().get('__name__')",
                 '__name__'),
             'globals()'),
            ('bootstrap 未用 globals 安全取得 __file__',
             lambda s: s.replace(
                 "globals().get('__file__')",
                 '__file__'),
             '__file__'),
            ('bootstrap 只看單一 focused executer（缺 lsUI）',
             lambda s: s.replace(
                 "(_cmds.lsUI(type='cmdScrollFieldExecuter') or [])",
                 '[]'),
             'lsUI'),
            ('bootstrap 缺少 getCurrentExecuterFilename',
             lambda s: s.replace(
                 "'getCurrentExecuterFilename()'",
                 "''"),
             'getCurrentExecuterFilename'),
            ('bootstrap 未檢查 __spec__',
             lambda s: s.replace(
                 "getattr(_g.get('__spec__'), 'name', None)",
                 'None'),
             '__spec__'),
            ('_thDevDirectRun 寫死 True',
             lambda s: s.replace(
                 '_thDevDirectRun = _thDevPrepareDirectRunF()',
                 '_thDevDirectRun = True'),
             '必須由 _thDevPrepareDirectRunF'),
            ('核心 import 分支只看 __package__ 真值',
             lambda s: s.replace(
                 'if not _thDevDirectRun:\n    from . import thNewTool as nt',
                 "if globals().get('__package__'):\n    from . import thNewTool as nt"),
             '匯入分支'),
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
                "if _thDevDirectRun:", source,
                '%s 缺少尾端 dev run 區段' % path)
            self.assertIn(
                "thDevRunUiF(%r, %r)" % (toolId, showName), source,
                '%s 未用共用 thDevRunUiF 一行呼叫' % path)
            self.assertIn('from dev.thDevInstall import thDevRunUiF', source)
            # dev run helper 呼叫只能在模組層 _thDevDirectRun 守衛內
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
                        if '_thDevDirectRun' in testSrc:
                            guardedCalls.append(sub)
                        else:
                            topLevelCalls.append(sub)
            self.assertEqual(topLevelCalls, [],
                             '%s dev runner 不可在正常 import 時觸發' % path)
            self.assertTrue(guardedCalls,
                            '%s dev runner 呼叫未包在 _thDevDirectRun 守衛內' % path)
            # 檔頭必須有強健 bootstrap（正常 package import 不碰 sys.path）
            self.assertIn('def _thDevPrepareDirectRunF():', source)
            self.assertIn(
                '_thDevDirectRun = _thDevPrepareDirectRunF()', source)
            for token in (
                    'cmdScrollFieldExecuter', 'lsUI',
                    '$gLastFocusedCommandExecuter',
                    'getCurrentExecuterFilename',
                    "globals().get('__file__')",
                    "globals().get('__name__')",
                    "globals().get('__package__')",
                    '__spec__'):
                self.assertIn(token, source, '%s bootstrap 缺少 %s' % (path, token))
            self.assertTrue(
                'sys.modules' in source or '_thDevSys.modules' in source,
                '%s bootstrap 缺少 sys.modules 判斷' % path)
            # 共用的 dev helper 承擔 Script Editor 查詢、定位與 sys.path 去重插入。
            helperSource = _readF(DEV_HELPER_PATH)
            for token in ('cmdScrollFieldExecuter', 'lsUI',
                          '$gLastFocusedCommandExecuter',
                          'getCurrentExecuterFilename',
                          'sys.path.insert', 'thDevPrepareDirectRunF'):
                self.assertIn(token, helperSource,
                              'dev helper 缺少 %s' % token)
            # bootstrap 函式與 _thDevDirectRun 行號必須早於所有 thRigToolsFiles／相對匯入
            tree = ast.parse(source, path)
            bootstrapLine = None
            flagLine = None
            for node in tree.body:
                if (isinstance(node, ast.FunctionDef)
                        and node.name == '_thDevPrepareDirectRunF'):
                    bootstrapLine = node.lineno
                if isinstance(node, ast.Assign):
                    for target in node.targets:
                        if (isinstance(target, ast.Name)
                                and target.id == '_thDevDirectRun'):
                            flagLine = node.lineno
            self.assertIsNotNone(bootstrapLine)
            self.assertIsNotNone(flagLine)
            firstImportLine = None
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    mod = node.module or ''
                    if node.level > 0 or mod == 'thRigToolsFiles' \
                            or mod.startswith('thRigToolsFiles.'):
                        firstImportLine = (node.lineno if firstImportLine is None
                                           else min(firstImportLine, node.lineno))
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name == 'thRigToolsFiles' \
                                or alias.name.startswith('thRigToolsFiles.'):
                            firstImportLine = (node.lineno if firstImportLine is None
                                               else min(firstImportLine, node.lineno))
            self.assertIsNotNone(firstImportLine)
            self.assertLess(bootstrapLine, firstImportLine,
                            '%s bootstrap 必須在頂部套件 import 之前' % path)
            self.assertLess(flagLine, firstImportLine,
                            '%s _thDevDirectRun 必須在頂部套件 import 之前' % path)

    def test_all_six_ui_use_short_shared_bootstrap_and_visible_top_bar(self):
        targets = (
            (TEMPLATE_UI, 'thNewTool', 'thShowNewToolWindowF'),
            (REAL_XGEN_UI_PATH, 'thXGenGuideFix', 'thShowXGenGuideFixWindowF'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thTimeFrameConvertUI.py'),
             'thTimeFrameConvert', 'thShowTimeFrameConvertWindowF'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thCurveCVSmoothUI.py'),
             'thCurveCVSmooth', 'thShowCurveCVSmoothWindowF'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thHairCard2CurveUI.py'),
             'thHairCard2Curve', 'thShowHairCard2CurveWindowF'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thTentacleWaveUI.py'),
             'thTentacleWave', 'thShowTentacleWaveWindowF'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'thTentacleSpringUI.py'),
             'thTentacleSpring', 'thShowTentacleSpringWindowF'),
        )
        for path, toolId, showName in targets:
            with self.subTest(path=os.path.basename(path)):
                source = _readF(path)
                tree = ast.parse(source, path)
                errors = []
                self.checker.checkDirectRunF(
                    source, tree, path, errors, toolId, showName)
                self.assertEqual(errors, [], path)
                self.assertIn('def _thDevPrepareDirectRunF():', source)
                self.assertIn('_thDevDirectRun = _thDevPrepareDirectRunF()', source)
                self.assertIn('thDevPrepareDirectRunF', source)
                self.assertIn('thDevInstall.py', source)
                self.assertIn("if _thDevDirectRun:", source)
                self.assertIn("thDevRunUiF(%r, %r)" % (toolId, showName), source)
                bootstrapFn = next(
                    node for node in tree.body
                    if isinstance(node, ast.FunctionDef)
                    and node.name == '_thDevPrepareDirectRunF')
                self.assertLessEqual(
                    bootstrapFn.end_lineno - bootstrapFn.lineno + 1, 20,
                    '%s bootstrap 應精簡（10–15 行左右）' % path)
                self.assertLessEqual(
                    sum(1 for node in ast.walk(bootstrapFn)
                        if isinstance(node, ast.stmt)), 20,
                    '%s bootstrap statement 數應精簡' % path)
                self.assertNotIn('top.hide()', source,
                                 '%s 不可隱藏 top title bar' % path)
                self.assertIn('top.show()', source)

    def test_four_windows_and_template_use_scroll_area_spacer(self):
        """四支改造視窗與模板的 ThUiOther 都要走 ifSpacerItem=True（滾動區）。"""
        import re
        targets = (
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles',
                          'thCurveCVSmoothUI.py'),
             'ThUiToolBoxCurveCVSmooth'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles',
                          'thHairCard2CurveUI.py'),
             'ThUiToolBoxHairCard2Curve'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles',
                          'thTimeFrameConvertUI.py'),
             'ThUiToolBoxTimeFrameConvert'),
            (os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles',
                          'thXGenGuideFixUI.py'),
             'ThUiToolBoxXGenGuideFix'),
            (TEMPLATE_UI, 'ThUiToolBoxNewTool'),
        )
        for path, toolbox in targets:
            with self.subTest(path=os.path.basename(path)):
                source = _readF(path)
                pattern = r'ThUiOther\(\s*%s,\s*True,\s*380' % re.escape(toolbox)
                self.assertRegex(
                    source, pattern,
                    '%s 獨立視窗需用 ThUiOther(..., True, 380) 才有滾動區' % path)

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
                '__spec__': types.SimpleNamespace(
                    name='thRigToolsFiles.thNewToolUI',
                    parent='thRigToolsFiles'),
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

    def test_direct_exec_ui_file_imports_top_before_bootstrap_clean_sys_path(self):
        """無預先 sys.path、模擬 Maya __main__／__file__=None，頂部 import 會實際執行。"""
        templateUi = _readF(TEMPLATE_UI)
        modes = (
            'no_package_key',  # __package__ 鍵不存在（舊寫法會 NameError）
            'file_none',       # Maya 直接執行時 __file__ 存在但為 None
            'last_focused_empty',  # 最後焦點分頁沒有檔名 → 退回目前分頁
            'file_present',    # runpy／exec 帶 __file__，不需 maya
        )
        for mode in modes:
            with self.subTest(mode=mode):
                result = _runDirectUiFileF(
                    templateUi, _TEMPLATE_CORE_STUB, 'thNewTool',
                    'thNewToolUI', 'ThUiToolBoxNewTool', mode=mode)
                self.assertEqual(result['before_thrig_path'], [], result)
                self.assertEqual(result['before_thrig_modules'], [], result)
                self.assertIsNone(result['error'], result['_output'])
                self.assertTrue(result['has_toolbox'], result)
                rootNorm = os.path.normcase(os.path.normpath(result['_root']))
                self.assertTrue(any(
                    os.path.normcase(os.path.normpath(p)) == rootNorm
                    for p in result['after_thrig_path']), result)
                self.assertTrue(result['core_file'], result)
                self.assertTrue(result['widgets_file'], result)
                self.assertIn(
                    'thRigToolsFiles', result['core_file'].replace('\\', '/'))
                self.assertIsNotNone(result['dev_call'], result)
                self.assertEqual(result['dev_call']['tool_id'], 'thNewTool')
                self.assertEqual(
                    result['dev_call']['show_func'], 'thShowNewToolWindowF')

    def test_real_xgen_ui_direct_exec_top_import_clean_sys_path(self):
        """實際 thXGenGuideFixUI.py 也要能在乾淨直譯情境完成頂部 import 與 dev run。"""
        xgenCore = (
            '__version__ = "0.5.0"\n'
            'DEFAULT_SCALP_SHAPE = "SCALP_growShape"\n'
            'ROOT_CLEARANCE = 0.08\n'
            'CURVE_CLEARANCE = 0.08\n'
            'MASK_ROOT_RADIUS = 0.2\n'
        )
        for mode in ('no_package_key', 'file_none', 'persistent_globals',
                     'persistent_package_like', 'stale_file',
                     'multi_executer_wrong_focus', 'stale_file_wrong_focus'):
            with self.subTest(mode=mode):
                result = _runDirectUiFileF(
                    _readF(REAL_XGEN_UI_PATH), xgenCore, 'thXGenGuideFix',
                    'thXGenGuideFixUI', 'ThUiToolBoxXGenGuideFix', mode=mode)
                self.assertEqual(result['before_thrig_path'], [], result)
                self.assertIsNone(result['error'], result['_output'])
                self.assertTrue(result['has_toolbox'], result)
                self.assertTrue(result['core_file'], result)
                self.assertIn(
                    'thRigToolsFiles', result['core_file'].replace('\\', '/'))
                self.assertIsNotNone(result['dev_call'], result)
                self.assertEqual(result['dev_call']['tool_id'], 'thXGenGuideFix')
                self.assertEqual(
                    result['dev_call']['show_func'],
                    'thShowXGenGuideFixWindowF')

    def test_direct_exec_persistent_globals_stale_file_and_script_editor_tabs(self):
        """persistent globals／stale __file__／多 Script Editor 分頁仍靠分頁檔名定位。"""
        templateUi = _readF(TEMPLATE_UI)
        modes = (
            'persistent_globals',
            'persistent_package_like',
            'stale_file',
            'last_focused_empty',
            'multi_executer_wrong_focus',
            'stale_file_wrong_focus',
        )
        for mode in modes:
            with self.subTest(mode=mode):
                result = _runDirectUiFileF(
                    templateUi, _TEMPLATE_CORE_STUB, 'thNewTool',
                    'thNewToolUI', 'ThUiToolBoxNewTool', mode=mode)
                self.assertIsNone(result['error'], result['_output'])
                self.assertTrue(result['has_toolbox'], result)
                self.assertIs(result['direct_flag'], True, result)
                rootNorm = os.path.normcase(os.path.normpath(result['_root']))
                self.assertTrue(any(
                    os.path.normcase(os.path.normpath(p)) == rootNorm
                    for p in result['after_thrig_path']), result)
                self.assertTrue(result['core_file'], result)
                self.assertIn(
                    'thRigToolsFiles', result['core_file'].replace('\\', '/'))
                self.assertIsNotNone(result['dev_call'], result)
                self.assertEqual(result['dev_call']['tool_id'], 'thNewTool')
                self.assertEqual(
                    result['dev_call']['show_func'], 'thShowNewToolWindowF')

    def test_direct_exec_second_tool_after_first_tool_from_script_editor(self):
        """先開過第一支工具，再從 Script Editor 另一分頁執行第二支仍可定位並 reload。"""
        result = _runDirectUiFileF(
            _readF(TEMPLATE_UI), _TEMPLATE_CORE_STUB, 'thNewTool',
            'thNewToolUI', 'ThUiToolBoxNewTool',
            mode='two_tools_script_editor')
        self.assertIsNone(result['error'], result['_output'])
        self.assertIsNone(result.get('error_second'), result['_output'])
        self.assertTrue(result.get('has_second_toolbox'), result)
        self.assertEqual(result['dev_call_1']['tool_id'], 'thNewTool')
        self.assertEqual(result['dev_call_1']['show_func'], 'thShowNewToolWindowF')
        self.assertEqual(result['dev_call']['tool_id'], 'thSecondTool')
        self.assertEqual(
            result['dev_call']['show_func'], 'thShowSecondToolWindowF')
        rootNorm = os.path.normcase(os.path.normpath(result['_root']))
        rootEntries = [
            p for p in result['after_thrig_path']
            if os.path.normcase(os.path.normpath(p)) == rootNorm
        ]
        self.assertEqual(len(rootEntries), 1, result['after_thrig_path'])

    def test_direct_exec_unlocatable_reports_clear_actionable_error(self):
        """完全沒有可定位線索時，ImportError 要給明確可執行的下一步。"""
        result = _runDirectUiFileF(
            _readF(TEMPLATE_UI), _TEMPLATE_CORE_STUB, 'thNewTool',
            'thNewToolUI', 'ThUiToolBoxNewTool', mode='no_location')
        self.assertIsNotNone(result['error'], result)
        self.assertIn('ImportError', result['error'])
        self.assertIn('File > Open Script', result['error'])
        self.assertIn('sys.path.insert', result['error'])
        self.assertIn('thDevRunUiF', result['error'])
        self.assertIn('No module named', result['error'])
        self.assertFalse(result['has_toolbox'], result)
        self.assertIsNone(result['dev_call'], result)

    def test_direct_exec_negative_without_top_bootstrap_reproduces_error(self):
        """mutation：拿掉頂部 bootstrap 後，乾淨直譯必須真的炸（原 bug 會被抓到）。"""
        broken = _stripBootstrapF(_readF(TEMPLATE_UI))
        self.assertNotEqual(broken, _readF(TEMPLATE_UI))
        result = _runDirectUiFileF(
            broken, _TEMPLATE_CORE_STUB, 'thNewTool', 'thNewToolUI',
            'ThUiToolBoxNewTool', mode='no_package_key')
        self.assertIsNotNone(result['error'], result)
        self.assertIn('ModuleNotFoundError', result['error'])
        self.assertTrue(
            'thRigToolsFiles' in result['error']
            or 'thNewTool' in result['error'], result['error'])
        self.assertFalse(result['has_toolbox'], result)
        self.assertIsNone(result['dev_call'], result)
        # 對照：把套件 import 搬到 bootstrap 之前，同樣在頂部 import 就先失敗
        moved = (
            'from thRigToolsFiles import thNewTool as _lateBootstrap\n'
            + _readF(TEMPLATE_UI))
        resultMoved = _runDirectUiFileF(
            moved, _TEMPLATE_CORE_STUB, 'thNewTool', 'thNewToolUI',
            'ThUiToolBoxNewTool', mode='no_package_key')
        self.assertIsNotNone(resultMoved['error'], resultMoved)
        self.assertIn('ModuleNotFoundError', resultMoved['error'])
        self.assertIsNone(resultMoved['dev_call'], resultMoved)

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
