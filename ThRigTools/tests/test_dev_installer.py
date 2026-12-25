# -*- coding:utf-8 -*-
"""開發中工具共用 dev runner（ThRigTools/dev/thDevInstall.py）與薄 wrapper 測試。

全部是純 Python + mock maya／Qt／暫存假 repo，不碰真正 Maya shelf 或既有 session：
1. 預設 direct-run（thDevRunUiF）重載本工具核心／UI、必要時初始化 UI、關舊同標題視窗，
   不建立 shelf 按鈕、也不需要 install_dev wrapper。
2. 例外路徑（thDevInstallF／薄 wrapper）建立／更新／移除自己的 dev shelf 按鈕，重複執行
   安全、不影響正式 TH RIG TOOLS 按鈕；與 thDevRunF 共用同一套重載／關窗 helper。
3. shelf command 每次從磁碟 fresh exec helper、重載本工具核心／UI（不靠舊模組或 .pyc），
   關舊同標題 dev 視窗再開新原型窗。
4. metadata 自動推導 show 函式／標題、明確覆寫與錯誤訊息；只清本工具模組不快取到 rig。
5. 例外 wrapper 模板薄度、結構（檔頭標明例外用途）、禁止共用 install.py／main.py 被修改，
   以及模板可在暫存 repo 執行。
6. 乾淨隔離 Python 子程序模擬 Maya Script Editor 直接執行（__main__、無 __package__／
   __file__、無預先 sys.path）：頂部套件 import 真的執行、真的走到 thDevRunUiF 重載／
   開窗；移除頂部 bootstrap 的 mutation 必須轉紅。
"""

import ast
import contextlib
import importlib.util
import io
import itertools
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
DEV_DIR = os.path.join(TH_TOOLS_DIR, 'dev')
DEV_HELPER = os.path.join(DEV_DIR, 'thDevInstall.py')
DEV_INIT = os.path.join(DEV_DIR, '__init__.py')
TEMPLATE_DEV = os.path.join(
    REPO_DIR, 'docs', 'templates', 'new_tool', 'install_dev.py')
TEMPLATE_UI = os.path.join(
    REPO_DIR, 'docs', 'templates', 'new_tool', 'thNewToolUI.py')

_HELPER_COUNTER = itertools.count(1)
_MISSING = object()
_SENTINEL_TITLE = object()


def _readF(path):
    with open(path, 'r', encoding='utf-8') as handle:
        return handle.read()


def _writeF(path, text):
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def _loadHelperF(path=DEV_HELPER):
    name = 'thDevInstall_test_%d' % next(_HELPER_COUNTER)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _FakeMaya(object):
    """假 maya.cmds／maya.mel：只實作 dev installer 用到的 shelf API。"""

    def __init__(self):
        self.tabs = {'shelfTab': []}
        self.buttons = {}
        self.commands = {}
        self.deleted = []
        self.created = []
        self._serial = 0

    def eval(self, expression):
        if expression == '$gShelfTopLevel=$gShelfTopLevel':
            return 'shelfTop'
        raise AssertionError('unexpected mel.eval: %r' % expression)

    def tabLayout(self, node, **kwargs):
        if kwargs.get('q') or kwargs.get('query'):
            if kwargs.get('childArray'):
                return ['shelfTab']
            if kwargs.get('selectTab'):
                return 'shelfTab'
        raise AssertionError('unexpected tabLayout: %r %r' % (node, kwargs))

    def shelfLayout(self, node, **kwargs):
        if kwargs.get('q') or kwargs.get('query'):
            if kwargs.get('childArray'):
                return list(self.tabs.get(node, []))
        raise AssertionError('unexpected shelfLayout: %r %r' % (node, kwargs))

    def objectType(self, node):
        return 'shelfButton' if node in self.commands else 'layout'

    def shelfButton(self, *args, **kwargs):
        if kwargs.get('q') or kwargs.get('query'):
            if kwargs.get('command'):
                return self.commands.get(args[0], '')
            raise AssertionError('unexpected shelfButton query: %r %r' % (args, kwargs))
        if args:
            raise AssertionError('unexpected shelfButton call: %r %r' % (args, kwargs))
        self._serial += 1
        name = 'devShelfButton%d' % self._serial
        self.buttons[name] = dict(kwargs)
        self.commands[name] = kwargs.get('command', '')
        for children in self.tabs.values():
            children.append(name)
        self.created.append(name)
        return name

    def deleteUI(self, name):
        self.deleted.append(name)
        self.buttons.pop(name, None)
        self.commands.pop(name, None)
        for children in self.tabs.values():
            if name in children:
                children.remove(name)

    def addExistingButton(self, name, command, annotation='existing'):
        self.buttons[name] = {'command': command, 'annotation': annotation}
        self.commands[name] = command
        self.tabs['shelfTab'].append(name)

    def buttonsWithMarker(self, marker):
        return [name for name, command in self.commands.items()
                if marker in command]


class _FakeWindow(object):
    def __init__(self, title):
        self.title = title
        self.closed = 0
        self.deleted = 0

    def windowTitle(self):
        return self.title

    def close(self):
        self.closed += 1

    def deleteLater(self):
        self.deleted += 1


class _FakeToolRepo(object):
    """暫存假 repo：提供 thRigToolsFiles 套件、核心／UI 模組與共用檔 sentinel。"""

    def __init__(self, tool_id='thDevDummyTool', title='Dev Dummy',
                 version='0.1.0', core_value='core-v1', ui_mark='ui-v1'):
        self.tool_id = tool_id
        self.base = tool_id[2:]
        self.title = title
        self.tmp = tempfile.mkdtemp(prefix='th_dev_install_')
        self.root = os.path.join(self.tmp, 'ThRigTools')
        self.pkg = os.path.join(self.root, 'thRigToolsFiles')
        os.makedirs(self.pkg)
        os.makedirs(os.path.join(self.root, 'dev'))
        os.makedirs(os.path.join(self.pkg, 'rig', 'ui'))
        self.log_path = os.path.join(self.tmp, 'show.log')
        self.version = version
        self.core_path = os.path.join(self.pkg, tool_id + '.py')
        self.ui_path = os.path.join(self.pkg, tool_id + 'UI.py')
        self.install_py = os.path.join(self.root, 'install.py')
        self.main_py = os.path.join(self.pkg, 'rig', 'ui', 'main.py')
        _writeF(self.install_py, '# shared install.py sentinel\n')
        _writeF(self.main_py, '# shared main.py sentinel\n')
        _writeF(os.path.join(self.pkg, '__init__.py'), '# fake package\n')
        self.write_core(core_value)
        self.write_ui(ui_mark, title)
        self._saved_parent = _MISSING
        self._saved_tool_modules = {}
        self._saved_path = None
        self._parent = None

    def write_core(self, value='core-v1', version=None):
        if version is None:
            version = self.version
        _writeF(self.core_path,
                '__version__ = %r\nVALUE = %r\n' % (version, value))

    def write_ui(self, mark='ui-v1', title=_SENTINEL_TITLE):
        if title is _SENTINEL_TITLE:
            title = self.title
        title_line = '' if title is None else 'WINDOW_TITLE = %r\n' % title
        source = (
            '# -*- coding:utf-8 -*-\n'
            '%s'
            'LOAD_MARK = %r\n'
            'from . import %s as core\n\n'
            'def thShow%sWindowF(parent=None):\n'
            '    line = "%%s|%%s\\n" %% (LOAD_MARK, core.VALUE)\n'
            '    with open(%r, "a", encoding="utf-8") as handle:\n'
            '        handle.write(line)\n'
            '    return {"mark": LOAD_MARK, "core_value": core.VALUE,\n'
            '            "title": %r, "version": getattr(core, "__version__", "")}\n\n'
            'def thClose%sWindowF():\n'
            '    return None\n'
        ) % (
            title_line, mark, self.tool_id, self.base,
            self.log_path.replace('\\', '/'), title, self.base)
        _writeF(self.ui_path, source)

    def readLogLines(self):
        if not os.path.isfile(self.log_path):
            return []
        with open(self.log_path, 'r', encoding='utf-8') as handle:
            return handle.read().splitlines()

    def clearLog(self):
        if os.path.isfile(self.log_path):
            os.remove(self.log_path)

    def sharedSnapshot(self):
        return {
            'install': _readF(self.install_py),
            'main': _readF(self.main_py),
            'files': sorted(
                os.path.relpath(os.path.join(dirpath, name), self.tmp)
                for dirpath, dirnames, names in os.walk(self.tmp)
                for name in names
                if '__pycache__' not in dirpath and not name.endswith(('.pyc', '.pyo'))
                and not name.endswith('show.log')
            ),
        }

    def __enter__(self):
        self._saved_parent = sys.modules.get('thRigToolsFiles', _MISSING)
        self._saved_path = list(sys.path)
        for name in list(sys.modules):
            if name.startswith('thRigToolsFiles.'):
                self._saved_tool_modules[name] = sys.modules.pop(name)
        parent = types.ModuleType('thRigToolsFiles')
        parent.__path__ = [self.pkg]
        parent.__file__ = os.path.join(self.pkg, '__init__.py')
        parent.__package__ = 'thRigToolsFiles'
        sys.modules['thRigToolsFiles'] = parent
        self._parent = parent
        return self

    def __exit__(self, exc_type, exc, tb):
        for name in list(sys.modules):
            if name.startswith('thRigToolsFiles.'):
                sys.modules.pop(name, None)
        if self._saved_parent is _MISSING:
            sys.modules.pop('thRigToolsFiles', None)
        else:
            sys.modules['thRigToolsFiles'] = self._saved_parent
        sys.modules.update(self._saved_tool_modules)
        if self._saved_path is not None:
            sys.path[:] = self._saved_path
        shutil.rmtree(self.tmp, ignore_errors=True)
        return False


class _DevHelperTestBase(unittest.TestCase):

    def setUp(self):
        self.helper = _loadHelperF()
        self.repo = _FakeToolRepo()
        self.repo.__enter__()
        self.addCleanup(self.repo.__exit__, None, None, None)
        self.maya = _FakeMaya()
        self.maya.addExistingButton(
            'officialButton',
            '# thRigToolsFiles.rig (marker used by install.py shelf-button dedupe)\n'
            "print('official')",
            annotation='TH RIG TOOLS')
        self.maya.addExistingButton(
            'otherToolButton', "print('other tool')", annotation='Other Tool')
        self.helper._mayaF = lambda: (self.maya, self.maya)
        self.windows = []
        self._patchQt()

    def _patchQt(self):
        windows = self.windows

        class _App(object):
            def topLevelWidgets(self):
                return list(windows)

        class _QApplication(object):
            @staticmethod
            def instance():
                return _App()

        fake_qt = types.SimpleNamespace(QApplication=_QApplication)
        self.helper._qtWidgetsF = lambda: fake_qt


class TestDevInstallerHelper(_DevHelperTestBase):

    def test_install_creates_dev_button_from_metadata_and_opens_prototype(self):
        old_dev = _FakeWindow('Dev Dummy v0.0.1')
        official_win = _FakeWindow('TH RIG TOOLS')
        other_win = _FakeWindow('Other Tool')
        self.windows.extend([old_dev, official_win, other_win])
        before_shared = self.repo.sharedSnapshot()

        result = self.helper.thDevInstallF(
            self.repo.tool_id, tools_root=self.repo.root)

        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['show_func'], 'thShowDevDummyToolWindowF')
        self.assertEqual(result['title_prefix'], 'Dev Dummy')
        self.assertEqual(result['shelf_label'], 'DEV Dev Dummy')
        self.assertEqual(result['closed'], ['Dev Dummy v0.0.1'])
        self.assertIsNotNone(result['window'])
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1'])
        marker = self.helper.thDevShelfMarkerF(self.repo.tool_id)
        buttons = self.maya.buttonsWithMarker(marker)
        self.assertEqual(buttons, [result['button']])
        flags = self.maya.buttons[result['button']]
        self.assertEqual(flags['annotation'], 'DEV Dev Dummy')
        self.assertEqual(flags['sourceType'], 'Python')
        self.assertEqual(flags['imageOverlayLabel'], '')
        expected_icon = (
            self.repo.root.replace('\\', '/')
            + '/thRigToolsFiles/files/icons/icon.png')
        self.assertEqual(flags['image'], expected_icon)
        self.assertEqual(flags['image1'], expected_icon)
        self.assertEqual(flags['parent'], 'shelfTab')
        command = flags['command']
        self.assertIn(marker, command)
        self.assertIn("TH_DEV_TOOL_ID = 'thDevDummyTool'", command)
        self.assertIn("TH_DEV_SHOW_FUNC = 'thShowDevDummyToolWindowF'", command)
        self.assertIn("TH_DEV_INSTALL_FILE = TH_DEV_TOOLS_PATH + '/dev/thDevInstall.py'",
                      command)
        self.assertIn("open(TH_DEV_INSTALL_FILE", command)
        self.assertIn("exec(compile(_thDevSource", command)
        self.assertIn("'thDevRunF'", command)
        self.assertNotIn('# thDevInstall tool:', self.maya.commands['officialButton'])
        # 正式與其他 shelf 按鈕原封不動
        self.assertIn('officialButton', self.maya.buttons)
        self.assertIn('otherToolButton', self.maya.buttons)
        self.assertEqual(self.maya.buttons['officialButton']['annotation'],
                         'TH RIG TOOLS')
        self.assertIn("print('other tool')", self.maya.commands['otherToolButton'])
        # 只關同標題舊 dev 視窗
        self.assertEqual((old_dev.closed, old_dev.deleted), (1, 1))
        self.assertEqual((official_win.closed, official_win.deleted), (0, 0))
        self.assertEqual((other_win.closed, other_win.deleted), (0, 0))
        # 共用 install.py／main.py 與 repo 檔案沒有被 dev installer 改寫
        self.assertEqual(self.repo.sharedSnapshot(), before_shared)

    def test_repeated_install_safely_replaces_own_button_once(self):
        first = self.helper.thDevInstallF(
            self.repo.tool_id, tools_root=self.repo.root)
        old_window = _FakeWindow('Dev Dummy v0.1.0')
        self.windows.append(old_window)
        second = self.helper.thDevInstallF(
            self.repo.tool_id, tools_root=self.repo.root)

        marker = self.helper.thDevShelfMarkerF(self.repo.tool_id)
        buttons = self.maya.buttonsWithMarker(marker)
        self.assertEqual(buttons, [second['button']])
        self.assertEqual(first['deleted'], [])
        self.assertEqual(second['deleted'], [first['button']])
        self.assertIn(first['button'], self.maya.deleted)
        self.assertEqual(len(self.maya.created), 2)
        self.assertEqual(old_window.closed, 1)
        self.assertEqual(old_window.deleted, 1)
        self.assertEqual(self.maya.buttons['officialButton']['annotation'],
                         'TH RIG TOOLS')
        self.assertEqual(
            len([name for name, flags in self.maya.buttons.items()
                 if flags.get('annotation') == 'TH RIG TOOLS']), 1)
        self.assertEqual(len(self.repo.readLogLines()), 2)

    def test_uninstall_removes_only_own_dev_button_and_is_repeat_safe(self):
        result = self.helper.thDevInstallF(
            self.repo.tool_id, tools_root=self.repo.root)
        dev_window = _FakeWindow('Dev Dummy v0.1.0')
        self.windows.append(dev_window)
        self.maya.addExistingButton(
            'secondDevButton',
            '# thDevInstall tool: thDevSecondTool\nprint("second")\n',
            annotation='DEV Second')
        before_official = self.maya.commands['officialButton']

        uninstalled = self.helper.thDevUninstallF(self.repo.tool_id)

        self.assertEqual(uninstalled['deleted'], [result['button']])
        self.assertEqual(uninstalled['closed'], ['Dev Dummy v0.1.0'])
        self.assertEqual(dev_window.closed, 1)
        self.assertEqual(dev_window.deleted, 1)
        self.assertEqual(
            self.maya.buttonsWithMarker(
                self.helper.thDevShelfMarkerF(self.repo.tool_id)), [])
        self.assertIn('officialButton', self.maya.buttons)
        self.assertIn('otherToolButton', self.maya.buttons)
        self.assertIn('secondDevButton', self.maya.buttons)
        self.assertEqual(self.maya.commands['officialButton'], before_official)
        # 重複 uninstall 不報錯、不誤刪
        again = self.helper.thDevUninstallF(self.repo.tool_id)
        self.assertEqual(again['deleted'], [])
        self.assertIn('secondDevButton', self.maya.buttons)

        uninstalled_all = self.helper.thDevUninstallAllF()
        self.assertEqual(uninstalled_all['deleted'], ['secondDevButton'])
        self.assertIn('officialButton', self.maya.buttons)
        self.assertIn('otherToolButton', self.maya.buttons)
        self.assertEqual(
            self.maya.buttonsWithMarker('# thDevInstall tool:'), [])

    def test_shelf_command_fresh_execs_helper_and_reloads_latest_modules(self):
        # shelf command 會從磁碟 fresh exec 這份 helper：把 helper 複製到暫存 repo。
        temp_helper = os.path.join(self.repo.root, 'dev', 'thDevInstall.py')
        helper_source = _readF(DEV_HELPER)
        signature = (
            'def thDevRunF(tool_id, show_func_name=None, cleanup_title_prefix=None,\n'
            '              tools_root=None):\n')
        self.assertIn(signature, helper_source)
        _writeF(temp_helper, helper_source.replace(
            signature, signature + "    print('FRESH_HELPER_CODE')\n", 1))

        result = self.helper.thDevInstallF(
            self.repo.tool_id, tools_root=self.repo.root)
        command = self.maya.buttons[result['button']]['command']
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1'])

        # 同一秒內改檔且維持相同位元組數：fresh loader 仍必須讀到 v2（不靠舊 .pyc）
        self.repo.write_core('core-v2')
        self.repo.write_ui('ui-v2')
        stale_ui = types.ModuleType('thRigToolsFiles.%sUI' % self.repo.tool_id)
        stale_ui.WINDOW_TITLE = 'Stale Title'
        stale_ui.thShowDevDummyToolWindowF = lambda: (_ for _ in ()).throw(
            RuntimeError('stale module used'))
        stale_ui.__file__ = self.repo.ui_path
        sys.modules['thRigToolsFiles.%sUI' % self.repo.tool_id] = stale_ui

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            exec(compile(command, '<dev-shelf-command>', 'exec'), {})
        output = buffer.getvalue()
        self.assertIn('FRESH_HELPER_CODE', output)
        self.assertIn('[thDevInstall] thDevDummyTool -> thShowDevDummyToolWindowF()',
                      output)
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1', 'ui-v2|core-v2'])
        self.assertEqual(
            sys.modules['thRigToolsFiles.' + self.repo.tool_id].VALUE, 'core-v2')
        self.assertEqual(
            sys.modules['thRigToolsFiles.' + self.repo.tool_id + 'UI'].LOAD_MARK,
            'ui-v2')

    def test_metadata_override_and_invalid_metadata_errors(self):
        custom_window = _FakeWindow('Custom Title v9')
        self.windows.append(custom_window)
        result = self.helper.thDevInstallF(
            self.repo.tool_id,
            show_func_name='thShowDevDummyToolWindowF',
            shelf_label='DEV CUSTOM',
            cleanup_title_prefix='Custom Title',
            icon='custom/icon.png',
            tools_root=self.repo.root)
        self.assertEqual(result['shelf_label'], 'DEV CUSTOM')
        self.assertEqual(result['title_prefix'], 'Custom Title')
        flags = self.maya.buttons[result['button']]
        self.assertEqual(flags['annotation'], 'DEV CUSTOM')
        self.assertEqual(flags['image'], 'custom/icon.png')
        self.assertEqual(custom_window.closed, 1)

        created_before = len(self.maya.created)
        with self.assertRaises(ValueError):
            self.helper.thDevInstallF('Bad-Id', tools_root=self.repo.root)
        with self.assertRaises(AttributeError):
            self.helper.thDevInstallF(
                self.repo.tool_id, show_func_name='thShowMissingWindowF',
                tools_root=self.repo.root)
        self.repo.write_ui('ui-v1', title=None)
        with self.assertRaises(ValueError):
            self.helper.thDevInstallF(self.repo.tool_id, tools_root=self.repo.root)
        self.assertEqual(len(self.maya.created), created_before)

    def test_dev_install_leaves_official_modules_and_other_tools_untouched(self):
        sentinel_rig = types.ModuleType('thRigToolsFiles.rig')
        sentinel_other = types.ModuleType('thRigToolsFiles.thOtherTool')
        other_ui = types.ModuleType('thRigToolsFiles.thOtherToolUI')
        sys.modules['thRigToolsFiles.rig'] = sentinel_rig
        sys.modules['thRigToolsFiles.thOtherTool'] = sentinel_other
        sys.modules['thRigToolsFiles.thOtherToolUI'] = other_ui
        parent = sys.modules['thRigToolsFiles']
        parent.rig = sentinel_rig
        parent.thOtherTool = sentinel_other
        parent.thOtherToolUI = other_ui
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.rig', None)
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.thOtherTool', None)
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.thOtherToolUI', None)
        before = self.repo.sharedSnapshot()

        self.helper.thDevInstallF(self.repo.tool_id, tools_root=self.repo.root)
        self.helper.thDevUninstallF(self.repo.tool_id)

        self.assertIs(sys.modules['thRigToolsFiles.rig'], sentinel_rig)
        self.assertIs(sys.modules['thRigToolsFiles.thOtherTool'], sentinel_other)
        self.assertIs(sys.modules['thRigToolsFiles.thOtherToolUI'], other_ui)
        self.assertIs(parent.rig, sentinel_rig)
        self.assertIs(parent.thOtherTool, sentinel_other)
        self.assertIs(parent.thOtherToolUI, other_ui)
        self.assertEqual(self.repo.sharedSnapshot(), before)


class TestDevRunnerHelper(_DevHelperTestBase):

    def _installSentinelRigF(self, preferences=None, mainOpen=False,
                             initRaises=False):
        rig = types.ModuleType('thRigToolsFiles.rig')

        class _InitUi(object):
            pass

        _InitUi.preferences = {} if preferences is None else preferences
        _InitUi.calls = []

        @classmethod
        def initDataF(cls):
            _InitUi.calls.append(1)
            if initRaises:
                raise AssertionError('initDataF must not be called')
            cls.preferences = {'Lang': 'zh_TW', 'UI Size': 1}

        _InitUi.initDataF = initDataF

        class _MainUi(object):
            instanceCls = object() if mainOpen else None

            def __init__(self):
                raise AssertionError('dev runner must not create ThUiMain')

        rig.ThInitUi = _InitUi
        rig.ThUiMain = _MainUi
        sys.modules['thRigToolsFiles.rig'] = rig
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.rig', None)
        return rig, _InitUi, _MainUi

    def _installSentinelI18nF(self):
        mod = types.ModuleType('thRigToolsFiles.i18n')

        class _Signal(object):
            def __init__(self):
                self.emitted = []

            def emit(self, *args):
                self.emitted.append(args)

        class _ThI18n(object):
            _inst = None

            def __init__(self):
                self._catalog = {'k': 'v1'}
                self.reloadCalls = 0
                self.languageChanged = _Signal()

            @classmethod
            def instance(cls):
                if cls._inst is None:
                    cls._inst = cls()
                return cls._inst

            def catalog(self):
                return self._catalog

            def reloadCatalogsF(self):
                self.reloadCalls += 1
                self._catalog = {'k': 'v2'}

            def language(self):
                return 'zh_TW'

        mod.ThI18n = _ThI18n
        sys.modules['thRigToolsFiles.i18n'] = mod
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.i18n', None)
        return mod, _ThI18n.instance()

    def test_run_ui_is_default_direct_run_without_wrapper_or_shelf_button(self):
        # 預設 direct-run：沒有 install_dev wrapper 也能重載開窗，不應建立任何 shelf 按鈕
        marker = self.helper.thDevShelfMarkerF(self.repo.tool_id)
        self.assertEqual(self.maya.buttonsWithMarker(marker), [])
        buttons_before = sorted(self.maya.buttons)
        result = self.helper.thDevRunUiF(
            self.repo.tool_id, 'thShowDevDummyToolWindowF',
            tools_root=self.repo.root)
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['show_func'], 'thShowDevDummyToolWindowF')
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1'])
        self.assertEqual(self.maya.created, [])
        self.assertEqual(sorted(self.maya.buttons), buttons_before)
        self.assertEqual(self.maya.buttonsWithMarker(marker), [])
        self.assertTrue(os.path.isfile(self.repo.ui_path))
        self.assertFalse(
            os.path.exists(os.path.join(self.repo.root, 'dev', 'install_DevDummyTool.py')))

    def test_run_ui_reloads_only_tool_and_catalog_without_evicting_rig(self):
        rig, _init, _main = self._installSentinelRigF(
            preferences={'Lang': 'zh_TW', 'UI Size': 1})
        i18nMod, i18n = self._installSentinelI18nF()
        other = types.ModuleType('thRigToolsFiles.thOtherTool')
        otherUi = types.ModuleType('thRigToolsFiles.thOtherToolUI')
        sys.modules['thRigToolsFiles.thOtherTool'] = other
        sys.modules['thRigToolsFiles.thOtherToolUI'] = otherUi
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.thOtherTool', None)
        self.addCleanup(sys.modules.pop, 'thRigToolsFiles.thOtherToolUI', None)
        parent = sys.modules['thRigToolsFiles']
        parent.rig = rig
        parent.i18n = i18nMod
        parent.thOtherTool = other
        parent.thOtherToolUI = otherUi

        result = self.helper.thDevRunUiF(
            self.repo.tool_id, 'thShowDevDummyToolWindowF',
            tools_root=self.repo.root)

        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['tool_id'], self.repo.tool_id)
        self.assertEqual(result['show_func'], 'thShowDevDummyToolWindowF')
        self.assertEqual(result['title_prefix'], 'Dev Dummy')
        self.assertEqual(result['closed'], [])
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1'])
        self.assertEqual(
            sys.modules['thRigToolsFiles.rig'], rig)
        self.assertEqual(
            sys.modules['thRigToolsFiles.i18n'], i18nMod)
        self.assertIs(sys.modules['thRigToolsFiles.thOtherTool'], other)
        self.assertIs(sys.modules['thRigToolsFiles.thOtherToolUI'], otherUi)
        self.assertIs(parent.rig, rig)
        self.assertIs(parent.i18n, i18nMod)
        self.assertIs(parent.thOtherTool, other)
        self.assertIs(parent.thOtherToolUI, otherUi)
        self.assertEqual(i18n.reloadCalls, 1)
        self.assertEqual(i18n.languageChanged.emitted, [('zh_TW',)])
        self.assertEqual(
            sys.path[0], self.repo.root.replace('\\', '/'))
        self.assertEqual(
            sys.modules['thRigToolsFiles.' + self.repo.tool_id].VALUE,
            'core-v1')
        self.assertEqual(
            sys.modules['thRigToolsFiles.' + self.repo.tool_id + 'UI'].LOAD_MARK,
            'ui-v1')

    def test_run_ui_first_use_initializes_ui_once_without_main_window(self):
        _rig, initCls, mainCls = self._installSentinelRigF(preferences={})
        result = self.helper.thDevRunUiF(
            self.repo.tool_id, tools_root=self.repo.root)
        self.assertEqual(initCls.calls, [1])
        self.assertTrue(result['init']['initialized'])
        self.assertFalse(result['init']['main_open'])
        self.assertIsNone(mainCls.instanceCls)
        # 第二次已初始化：不重跑 initDataF
        result2 = self.helper.thDevRunUiF(
            self.repo.tool_id, tools_root=self.repo.root)
        self.assertEqual(initCls.calls, [1])
        self.assertFalse(result2['init']['initialized'])

    def test_run_ui_keeps_open_main_and_does_not_init_twice(self):
        _rig, initCls, mainCls = self._installSentinelRigF(
            preferences={}, mainOpen=True, initRaises=True)
        originalMain = mainCls.instanceCls
        result = self.helper.thDevRunUiF(
            self.repo.tool_id, tools_root=self.repo.root)
        self.assertEqual(initCls.calls, [])
        self.assertTrue(result['init']['main_open'])
        self.assertFalse(result['init']['initialized'])
        self.assertIs(mainCls.instanceCls, originalMain)

    def test_prepare_direct_run_helper_normal_import_and_shared_path_insert(self):
        package = 'thRigToolsFiles'
        globalsDict = {
            '__name__': package + '.thNewToolUI',
            '__package__': package,
            '__spec__': types.SimpleNamespace(name=package + '.thNewToolUI'),
        }
        pathBefore = list(sys.path)
        self.assertIs(
            self.helper.thDevPrepareDirectRunF(globalsDict, [], None), False)
        self.assertEqual(sys.path, pathBefore,
                         '正常 package import 不可碰 sys.path')

        helperFile = os.path.join(self.repo.root, 'dev', 'thDevInstall.py')
        _writeF(helperFile, '# helper sentinel\n')
        self.assertIs(
            self.helper.thDevPrepareDirectRunF(
                {'__name__': '__main__'}, [], helperFile),
            True)
        self.assertEqual(
            os.path.normcase(os.path.normpath(sys.path[0])),
            os.path.normcase(os.path.normpath(self.repo.root)))

    def test_prepare_direct_run_uses_file_or_tab_anchor_not_ambient_fallbacks(self):
        # 不再靠 cwd／sys.path／已載入模組：沒有 __file__ 或 Script Editor 線索時不插 path
        self.helper._scriptEditorAnchorsF = lambda: []
        savedPath = list(sys.path)
        self.addCleanup(sys.path.__setitem__, slice(None), savedPath)
        normRepo = os.path.normcase(os.path.normpath(REPO_DIR))
        self.addCleanup(sys.path.__setitem__, slice(None), savedPath)
        before = [p for p in sys.path
                  if p and os.path.normcase(os.path.normpath(p)) == normRepo]
        self.assertIs(
            self.helper.thDevPrepareDirectRunF(
                {'__name__': '__main__', '__file__': None}, [], None),
            True)
        after = [p for p in sys.path
                 if p and os.path.normcase(os.path.normpath(p)) == normRepo]
        self.assertEqual(len(after), len(before),
                         '沒有 __file__／Script Editor 線索時不可用 cwd／sys.path fallback')

        # 模擬 Script Editor 查詢失敗：caller __file__ 是 UI 檔時仍要找到 repo、
        # 正規化去重插入 sys.path（即使 helper 不拿到 helperFile）。
        uiPath = self.repo.ui_path
        self.assertIs(
            self.helper.thDevPrepareDirectRunF(
                {'__name__': '__main__', '__file__': uiPath}, [], None),
            True)
        normRoot = os.path.normcase(os.path.normpath(self.repo.root))
        hits = [p for p in sys.path
                if p and os.path.normcase(os.path.normpath(p)) == normRoot]
        self.assertEqual(len(hits), 1, sys.path[:4])
        self.assertEqual(os.path.normcase(os.path.normpath(sys.path[0])), normRoot)

    def test_run_ui_file_derives_tool_and_rejects_bad_paths(self):
        result = self.helper.thDevRunUiFileF(
            self.repo.ui_path, tools_root=self.repo.root)
        self.assertEqual(result['tool_id'], self.repo.tool_id)
        self.assertEqual(self.repo.readLogLines(), ['ui-v1|core-v1'])

        badName = os.path.join(self.repo.pkg, 'badUI.py')
        _writeF(badName, '# bad name\n')
        with self.assertRaises(ValueError):
            self.helper.thDevRunUiFileF(badName)
        outside = os.path.join(self.repo.root, 'thDevDummyToolUI.py')
        _writeF(outside, '# outside package\n')
        with self.assertRaises(ValueError):
            self.helper.thDevRunUiFileF(outside)
        with self.assertRaises(IOError):
            self.helper.thDevRunUiFileF(
                os.path.join(self.repo.pkg, 'thMissingUI.py'))
        otherRoot = os.path.join(self.repo.tmp, 'OtherThRigTools')
        os.makedirs(os.path.join(otherRoot, 'thRigToolsFiles'))
        with self.assertRaises(ValueError):
            self.helper.thDevRunUiFileF(
                self.repo.ui_path, tools_root=otherRoot)

    def test_run_ui_closes_same_title_window_without_touching_main(self):
        oldDev = _FakeWindow('Dev Dummy v0.1.0')
        official = _FakeWindow('TH RIG TOOLS')
        other = _FakeWindow('Other Tool v1')
        self.windows.extend([oldDev, official, other])
        result = self.helper.thDevRunUiF(
            self.repo.tool_id, tools_root=self.repo.root)
        self.assertEqual(result['closed'], ['Dev Dummy v0.1.0'])
        self.assertEqual((oldDev.closed, oldDev.deleted), (1, 1))
        self.assertEqual((official.closed, official.deleted), (0, 0))
        self.assertEqual((other.closed, other.deleted), (0, 0))

    def test_prototype_window_normalization_keeps_full_ui_other(self):
        class _FakeWidget(object):
            def __init__(self, hidden=True):
                self.hidden = hidden
                self.shown = 0

            def isHidden(self):
                return self.hidden

            def show(self):
                self.hidden = False
                self.shown += 1

        class _FakeToolBox(object):
            def __init__(self):
                self.topBotton = _FakeWidget(hidden=True)
                self.widget = _FakeWidget(hidden=True)
                self.check = False

        class _FakeTopWidget(object):
            def __init__(self, tool_box=True, top_level=True,
                         visible=True):
                self.toolBox = _FakeToolBox() if tool_box else None
                self._top_level = top_level
                self._visible = visible
                self.size_calls = 0
                self.show_calls = 0

            def isWindow(self):
                return self._top_level

            def isVisible(self):
                return self._visible

            def setSizeF(self):
                self.size_calls += 1

            def show(self):
                self._visible = True
                self.show_calls += 1

        fake_qt = types.SimpleNamespace(QWidget=_FakeTopWidget)
        self.helper._qtWidgetsF = lambda: fake_qt

        window = _FakeTopWidget(tool_box=True, top_level=True, visible=False)
        normalized = self.helper._normalizePrototypeWindowF(window)
        self.assertIs(normalized, window)
        self.assertFalse(window.toolBox.widget.isHidden())
        self.assertTrue(window.toolBox.check)
        self.assertFalse(window.toolBox.topBotton.isHidden())
        self.assertEqual(window.toolBox.topBotton.shown, 1)
        self.assertEqual(window.size_calls, 1)
        self.assertEqual(window.show_calls, 1)
        self.assertTrue(window.isVisible())

        # 內容與 top title bar 都已正常：不重複 show／setSizeF
        self.helper._normalizePrototypeWindowF(window)
        self.assertEqual(window.toolBox.topBotton.shown, 1)
        self.assertEqual(window.size_calls, 2)

        # 只有內容 widget／沒有 ThUiOther 外殼（缺 toolBox）必須明確報錯
        bare = _FakeTopWidget(tool_box=False, top_level=True)
        with self.assertRaises(RuntimeError):
            self.helper._normalizePrototypeWindowF(bare)
        # 非頂層視窗（內容 widget 誤當獨立視窗回傳）也要報錯
        child = _FakeTopWidget(tool_box=True, top_level=False)
        with self.assertRaises(RuntimeError):
            self.helper._normalizePrototypeWindowF(child)
        with self.assertRaises(RuntimeError):
            self.helper._normalizePrototypeWindowF(None)

        # 純 Python 測試的假視窗（非 Qt widget）原樣回傳
        sentinel = {'fake': 'window'}
        self.assertIs(
            self.helper._normalizePrototypeWindowF(sentinel), sentinel)


def _subprocessPythonExeF():
    """找真正的 Python 直譯器；Maya GUI 內 sys.executable 是 maya.exe。"""
    candidates = [sys.executable or '']
    for name in ('python', 'python3', 'mayapy'):
        path = shutil.which(name)
        if path:
            candidates.append(path)
    for exe in candidates:
        if os.path.basename(exe).lower().startswith(('python', 'mayapy')):
            return exe
    return None


def _templateBootstrapF():
    source = _readF(TEMPLATE_UI)
    tree = ast.parse(source, TEMPLATE_UI)
    funcSrc = None
    assignSrc = None
    for node in tree.body:
        if (isinstance(node, ast.FunctionDef)
                and node.name == '_thDevPrepareDirectRunF'):
            funcSrc = ast.get_source_segment(source, node)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Name)
                        and target.id == '_thDevDirectRun'):
                    assignSrc = ast.get_source_segment(source, node)
    if funcSrc and assignSrc:
        return funcSrc + '\n\n' + assignSrc
    raise AssertionError('模板 UI 找不到頂部 direct-run bootstrap')


def _directUiSourceF(logPath, mark='ui-v1', withBootstrap=True):
    bootstrap = _templateBootstrapF().replace('thNewTool', 'thDirectDummy') if withBootstrap else ''
    return '\n'.join([
        bootstrap,
        "if globals().get('__package__'):",
        '    from . import thDirectDummy as core',
        'else:',
        '    from thRigToolsFiles import thDirectDummy as core',
        'from thRigToolsFiles.rig.ui.widgets import ThUiToolBox',
        "WINDOW_TITLE = 'Direct Dummy'",
        'MARK = %r' % mark,
        'def thShowDirectDummyWindowF(parent=None):',
        '    with open(%r, "a", encoding="utf-8") as handle:'
        % logPath.replace('\\', '/'),
        "        handle.write('%s|%s\\n' % (MARK, core.VALUE))",
        "    return {'mark': MARK, 'value': core.VALUE}",
        'def thCloseDirectDummyWindowF():',
        '    return None',
        'if globals().get("_thDevDirectRun"):',
        '    thDevRunUiF = _thDevDirectRun',
        "    thDevRunUiF('thDirectDummy', 'thShowDirectDummyWindowF')",
        '',
    ])


def _runDirectExecWithDevHelperF(withBootstrap=True):
    """在乾淨子程序用 __main__／沒有 __package__／沒有 __file__ 直譯 UI 檔。

    真的把 repo 裡的 ThRigTools/dev/thDevInstall.py 複製進假 repo，因此測到
    「頂部套件 import → 尾端 thDevRunUiF → fresh reload 核心／UI → 開窗呼叫」全鏈。
    """
    pythonExe = _subprocessPythonExeF()
    if not pythonExe:
        raise unittest.SkipTest('找不到可用 Python 子程序直譯器')
    tmp = tempfile.mkdtemp(prefix='dev_installer_direct_')
    try:
        toolsRoot = os.path.join(tmp, 'ThRigTools')
        pkgDir = os.path.join(toolsRoot, 'thRigToolsFiles')
        rigUiDir = os.path.join(pkgDir, 'rig', 'ui')
        devDir = os.path.join(toolsRoot, 'dev')
        neutralCwd = os.path.join(tmp, 'neutral_cwd')
        for folder in (pkgDir, rigUiDir, devDir, neutralCwd):
            os.makedirs(folder, exist_ok=True)
        _writeF(os.path.join(pkgDir, '__init__.py'), '# fake package\n')
        _writeF(os.path.join(pkgDir, 'rig', '__init__.py'), '# fake rig\n')
        _writeF(os.path.join(rigUiDir, '__init__.py'), '# fake rig.ui\n')
        _writeF(os.path.join(rigUiDir, 'widgets.py'), (
            'for _name in (\n'
            "        'QtCore', 'QtWidgets', 'ThUiConfig', 'ThUiDoubleSpinBox',\n"
            "        'ThUiFieldLabel', 'ThUiFormLayout', 'ThUiLabelAnnotation',\n"
            "        'ThUiOther', 'ThUiSeparationLine', 'ThUiToolBox'):\n"
            '    globals()[_name] = type(_name, (object,), {})\n'
            'for _name in (\n'
            "        'bindCallback', 'setKeyText', 'thTrLabelF',\n"
            "        'thUiButtonRowF', 'thUiSectionF', 'tr'):\n"
            '    globals()[_name] = lambda *args, **kwargs: None\n'
        ))
        _writeF(os.path.join(devDir, '__init__.py'), _readF(DEV_INIT))
        _writeF(os.path.join(devDir, 'thDevInstall.py'), _readF(DEV_HELPER))
        corePath = os.path.join(pkgDir, 'thDirectDummy.py')
        uiPath = os.path.join(pkgDir, 'thDirectDummyUI.py')
        logPath = os.path.join(tmp, 'show.log')
        coreV1 = '__version__ = "1.0.0"\nVALUE = "core-v1"\n'
        coreV2 = '__version__ = "1.0.0"\nVALUE = "core-v2"\n'
        _writeF(corePath, coreV1)
        uiV1 = _directUiSourceF(logPath, 'ui-v1', withBootstrap)
        uiV2 = _directUiSourceF(logPath, 'ui-v2', withBootstrap)
        _writeF(uiPath, uiV1)
        uiV1Path = os.path.join(tmp, 'ui_v1.txt')
        uiV2Path = os.path.join(tmp, 'ui_v2.txt')
        coreV2Path = os.path.join(tmp, 'core_v2.txt')
        _writeF(uiV1Path, uiV1)
        _writeF(uiV2Path, uiV2)
        _writeF(coreV2Path, coreV2)
        driverPath = os.path.join(tmp, 'driver.py')
        resultPath = os.path.join(tmp, 'result.json')
        _writeF(driverPath, (
            'import json, os, sys, traceback, types\n'
            '(tools_root, core_path, ui_path, log_path, ui_v1_path,\n'
            ' ui_v2_path, core_v2_path, result_path) = sys.argv[1:9]\n'
            'result = {\n'
            '    "before_path": [p for p in sys.path if "ThRigTools" in p],\n'
            '    "before_modules": [n for n in sys.modules if n == "thRigToolsFiles" or n.startswith("thRigToolsFiles.") or n == "dev" or n.startswith("dev.")],\n'
            '}\n'
            'maya = types.ModuleType("maya")\n'
            'cmds = types.ModuleType("maya.cmds")\n'
            'mel = types.ModuleType("maya.mel")\n'
            'cmds.lsUI = lambda **kw: ["cmdScrollFieldExecuter1"]\n'
            'cmds.cmdScrollFieldExecuter = lambda ctrl, **kw: (ui_path if (kw.get("q") or kw.get("query")) and kw.get("filename") else "")\n'
            'def mel_eval(expr):\n'
            '    if expr == "$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter":\n'
            '        return "cmdScrollFieldExecuter1"\n'
            '    if expr == "getCurrentExecuterFilename()":\n'
            '        return ui_path\n'
            '    raise RuntimeError("unexpected mel.eval: %r" % (expr,))\n'
            'mel.eval = mel_eval\n'
            'maya.cmds = cmds\n'
            'maya.mel = mel\n'
            'sys.modules["maya"] = maya\n'
            'sys.modules["maya.cmds"] = cmds\n'
            'sys.modules["maya.mel"] = mel\n'
            'namespace = {"__name__": "__main__"}\n'
            'def read_log():\n'
            '    if not os.path.isfile(log_path):\n'
            '        return []\n'
            '    with open(log_path, encoding="utf-8") as handle:\n'
            '        return handle.read().splitlines()\n'
            'def read_text(path):\n'
            '    with open(path, encoding="utf-8") as handle:\n'
            '        return handle.read()\n'
            'def write_text(path, text):\n'
            '    with open(path, "w", encoding="utf-8", newline="\\n") as handle:\n'
            '        handle.write(text)\n'
            'try:\n'
            '    exec(compile(read_text(ui_v1_path), "<maya console>", "exec"), namespace)\n'
            '    result["error1"] = None\n'
            'except BaseException:\n'
            '    result["error1"] = traceback.format_exc()\n'
            'result["log_after_1"] = read_log()\n'
            'result["core_file"] = getattr(sys.modules.get("thRigToolsFiles.thDirectDummy"), "__file__", None)\n'
            'result["ui_file"] = getattr(sys.modules.get("thRigToolsFiles.thDirectDummyUI"), "__file__", None)\n'
            'result["package_file"] = getattr(sys.modules.get("thRigToolsFiles"), "__file__", None)\n'
            'result["syspath_after_1"] = list(sys.path)\n'
            '# 同一秒內改檔且改回相同大小：重跑必須 fresh reload 最新核心／UI\n'
            'write_text(core_path, read_text(core_v2_path))\n'
            'write_text(ui_path, read_text(ui_v2_path))\n'
            'try:\n'
            '    exec(compile(read_text(ui_v2_path), "<maya console>", "exec"), namespace)\n'
            '    result["error2"] = None\n'
            'except BaseException:\n'
            '    result["error2"] = traceback.format_exc()\n'
            'result["log_after_2"] = read_log()\n'
            'result["core_value_2"] = getattr(sys.modules.get("thRigToolsFiles.thDirectDummy"), "VALUE", None)\n'
            'result["ui_mark_2"] = getattr(sys.modules.get("thRigToolsFiles.thDirectDummyUI"), "MARK", None)\n'
            'result["syspath_after_2"] = list(sys.path)\n'
            'with open(result_path, "w", encoding="utf-8") as handle:\n'
            '    json.dump(result, handle, ensure_ascii=False, indent=2)\n'
        ))
        env = dict(os.environ)
        env.pop('PYTHONPATH', None)
        env['PYTHONIOENCODING'] = 'utf-8'
        proc = subprocess.run(
            [pythonExe, '-I', driverPath, toolsRoot, corePath, uiPath,
             logPath, uiV1Path, uiV2Path, coreV2Path, resultPath],
            cwd=neutralCwd, env=env, stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding='utf-8',
            errors='replace', timeout=45)
        if not os.path.isfile(resultPath):
            raise AssertionError(
                'direct-run 子程序沒有寫出結果（returncode=%r）：\n%s'
                % (proc.returncode, proc.stdout))
        with open(resultPath, 'r', encoding='utf-8') as handle:
            result = json.load(handle)
        result['_root'] = toolsRoot
        result['_output'] = proc.stdout
        return result
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


class TestDirectRunFreshInterpreter(unittest.TestCase):

    def test_direct_exec_ui_with_real_dev_runner_clean_sys_path_and_reload(self):
        result = _runDirectExecWithDevHelperF(withBootstrap=True)
        self.assertEqual(result['before_path'], [], result)
        self.assertEqual(result['before_modules'], [], result)
        self.assertIsNone(result['error1'], result['_output'])
        self.assertIsNone(result['error2'], result['_output'])
        self.assertEqual(result['log_after_1'], ['ui-v1|core-v1'])
        self.assertEqual(
            result['log_after_2'], ['ui-v1|core-v1', 'ui-v2|core-v2'])
        self.assertEqual(result['core_value_2'], 'core-v2')
        self.assertEqual(result['ui_mark_2'], 'ui-v2')
        for key in ('core_file', 'ui_file', 'package_file'):
            self.assertTrue(result[key], result)
            self.assertIn(result['_root'].replace('\\', '/').lower(),
                          result[key].replace('\\', '/').lower(), result)
        # sys.path 只留一份 repo root（bootstrap 與 dev helper 正規化去重）
        normRoot = os.path.normcase(os.path.normpath(result['_root']))
        rootEntries = [
            p for p in result['syspath_after_2']
            if os.path.normcase(os.path.normpath(p)) == normRoot
        ]
        self.assertEqual(len(rootEntries), 1, result['syspath_after_2'])

    def test_direct_exec_negative_without_bootstrap_fails_before_footer(self):
        result = _runDirectExecWithDevHelperF(withBootstrap=False)
        self.assertEqual(result['before_path'], [], result)
        self.assertIsNotNone(result['error1'], result)
        self.assertIn('ModuleNotFoundError', result['error1'])
        self.assertEqual(result['log_after_1'], [])
        self.assertIsNone(result['core_file'], result)


class TestDevWrapperTemplate(unittest.TestCase):

    def test_dev_helper_and_wrapper_template_files_exist(self):
        for path in (DEV_HELPER, DEV_INIT, TEMPLATE_DEV):
            self.assertTrue(os.path.isfile(path), path)
        for path in (DEV_HELPER, DEV_INIT, TEMPLATE_DEV):
            compile(_readF(path), path, 'exec')
        self.assertTrue(ast.get_docstring(ast.parse(_readF(TEMPLATE_DEV))))
        self.assertIn('thDevInstallF', _readF(DEV_INIT))
        # 兩份文件都要把薄 wrapper 標明為例外路徑（預設 direct-run 不需要安裝檔）
        for text in (_readF(DEV_INIT), _readF(TEMPLATE_DEV)):
            self.assertIn('direct-run', text)
            self.assertIn('例外', text)
        self.assertIn('thDevRunUiF', _readF(DEV_INIT))
        self.assertIn('thDevUninstallF', _readF(DEV_INIT))

    def test_wrapper_template_is_thin_and_declares_only_helper_call(self):
        source = _readF(TEMPLATE_DEV)
        tree = ast.parse(source, TEMPLATE_DEV)
        body_stmt_count = len([
            node for node in ast.walk(tree)
            if isinstance(node, ast.stmt) and node is not tree.body[0]
        ])
        self.assertLessEqual(body_stmt_count, 20, 'dev wrapper 模板應保持薄殼')
        self.assertIn("thDevInstallF('thNewTool')", source)
        self.assertIn('from dev.thDevInstall import thDevInstallF', source)
        self.assertNotIn('maya', source.split('"""', 2)[2])
        self.assertNotIn('shelfButton', source.split('"""', 2)[2])
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.append(node.module or '')
        self.assertEqual(set(imports), {'os', 'sys', 'dev.thDevInstall'})
        calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)]
        for node in calls:
            name = node.func.id if isinstance(node.func, ast.Name) else getattr(
                node.func, 'attr', None)
            self.assertIn(name, {
                'thDevInstallF', 'globals', 'get', 'join', 'dirname', 'abspath',
                'isdir', 'getcwd', 'replace', 'remove', 'insert',
                'IOError', 'OSError', 'RuntimeError', 'ValueError',
            }, 'wrapper 不應直接呼叫 %s' % name)

    def test_wrapper_template_runs_and_calls_helper_with_tool_id(self):
        tmp = tempfile.mkdtemp(prefix='th_dev_wrapper_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        tools_root = os.path.join(tmp, 'ThRigTools')
        os.makedirs(os.path.join(tools_root, 'thRigToolsFiles'))
        os.makedirs(os.path.join(tools_root, 'dev'))
        _writeF(os.path.join(tools_root, 'dev', '__init__.py'), '')
        wrapper_path = os.path.join(tools_root, 'dev', 'install_NewTool.py')
        shutil.copyfile(TEMPLATE_DEV, wrapper_path)
        log_path = os.path.join(tmp, 'wrapper.log')
        _writeF(os.path.join(tools_root, 'dev', 'thDevInstall.py'), (
            'def thDevInstallF(*args, **kwargs):\n'
            '    with open(%r, "w", encoding="utf-8") as handle:\n'
            '        handle.write(repr((args, kwargs)))\n'
        ) % log_path.replace('\\', '/'))

        saved_dev = {name: sys.modules.get(name, _MISSING)
                     for name in ('dev', 'dev.thDevInstall')}
        saved_path = list(sys.path)
        try:
            for name in ('dev', 'dev.thDevInstall'):
                sys.modules.pop(name, None)
            runpy.run_path(wrapper_path, run_name='__main__')
            with open(log_path, 'r', encoding='utf-8') as handle:
                self.assertEqual(handle.read(), "(('thNewTool',), {})")
        finally:
            for name in ('dev', 'dev.thDevInstall'):
                sys.modules.pop(name, None)
                if saved_dev[name] is not _MISSING:
                    sys.modules[name] = saved_dev[name]
            sys.path[:] = saved_path

    def test_wrapper_cwd_fallback_without_file(self):
        tmp = tempfile.mkdtemp(prefix='th_dev_wrapper_cwd_')
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        tools_root = os.path.join(tmp, 'ThRigTools')
        dev_dir = os.path.join(tools_root, 'dev')
        os.makedirs(os.path.join(tools_root, 'thRigToolsFiles'))
        os.makedirs(dev_dir)
        _writeF(os.path.join(dev_dir, '__init__.py'), '')
        wrapper_path = os.path.join(dev_dir, 'install_NewTool.py')
        shutil.copyfile(TEMPLATE_DEV, wrapper_path)
        log_path = os.path.join(tmp, 'wrapper_cwd.log')
        _writeF(os.path.join(dev_dir, 'thDevInstall.py'), (
            'def thDevInstallF(*args, **kwargs):\n'
            '    with open(%r, "w", encoding="utf-8") as handle:\n'
            '        handle.write(repr(args))\n'
        ) % log_path.replace('\\', '/'))
        saved_dev = {name: sys.modules.get(name, _MISSING)
                     for name in ('dev', 'dev.thDevInstall')}
        saved_path = list(sys.path)
        saved_cwd = os.getcwd()
        try:
            os.chdir(dev_dir)
            for name in ('dev', 'dev.thDevInstall'):
                sys.modules.pop(name, None)
            exec(compile(_readF(wrapper_path), wrapper_path, 'exec'),
                 {'__name__': '__main__'})
            with open(log_path, 'r', encoding='utf-8') as handle:
                self.assertEqual(handle.read(), "('thNewTool',)")
        finally:
            os.chdir(saved_cwd)
            for name in ('dev', 'dev.thDevInstall'):
                sys.modules.pop(name, None)
                if saved_dev[name] is not _MISSING:
                    sys.modules[name] = saved_dev[name]
            sys.path[:] = saved_path


if __name__ == '__main__':
    unittest.main(verbosity=2)
