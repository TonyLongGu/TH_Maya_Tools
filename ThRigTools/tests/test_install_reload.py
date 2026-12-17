# -*- coding:utf-8 -*-
"""install.py 執行期行為測試：更新 shelf 按鈕 + 立即重新載入並開新視窗。

全部使用假的 maya.cmds／maya.mel／PySide6／thRigToolsFiles.rig 與假的 shelf 狀態，
不碰真正的 Maya shelf，也不匯入真正的 rig 套件（避免拖慢或干擾其他測試）。
"""

import contextlib
import importlib.machinery
import io
import os
import shutil
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL_FILE = os.path.join(ROOT, "install.py")
RIG_INIT_FILE = os.path.join(ROOT, "thRigToolsFiles", "rig", "__init__.py")

INTEGRATED_MODULES = (
    "thHairCard2Curve",
    "thHairCard2CurveUI",
    "thCurveCVSmooth",
    "thCurveCVSmoothUI",
    "thTentacleSpring",
    "thTentacleSpringUI",
    "thTentacleWave",
    "thTentacleWaveUI",
    "thTimeFrameConvert",
    "thTimeFrameConvertUI",
)

CLEARED_SENTINELS = (
    "thRigToolsFiles.i18n",
    "thRigToolsFiles.rig",
    "thRigToolsFiles.rig.core",
    "thRigToolsFiles.rig.ui",
) + tuple(
    name
    for mod in INTEGRATED_MODULES
    for name in ("thRigToolsFiles." + mod, "thRigToolsFiles." + mod + ".sub")
)


def _readF(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


class _FakeCmds(types.ModuleType):
    def __init__(self):
        super().__init__("maya.cmds")
        self.buttons = ["otherToolButton"]
        self.commands = {"otherToolButton": "print('other tool')"}
        self.deleted = []
        self.created = []
        self._counter = 0

    def tabLayout(self, node, **kwargs):
        if kwargs.get("q") or kwargs.get("query"):
            if kwargs.get("childArray"):
                return ["shelfTab"]
            if kwargs.get("selectTab"):
                return "shelfTab"
        raise AssertionError("unexpected tabLayout call: %r %r" % (node, kwargs))

    def shelfLayout(self, node, **kwargs):
        if kwargs.get("q") or kwargs.get("query"):
            if kwargs.get("childArray"):
                return list(self.buttons)
        raise AssertionError("unexpected shelfLayout call: %r %r" % (node, kwargs))

    def objectType(self, node):
        return "shelfButton" if node in self.commands else "layout"

    def shelfButton(self, *args, **kwargs):
        if (kwargs.get("q") or kwargs.get("query")) and kwargs.get("command"):
            return self.commands.get(args[0], "")
        if args:
            raise AssertionError("unexpected shelfButton call: %r %r" % (args, kwargs))
        self._counter += 1
        name = "thShelfButton%d" % self._counter
        self.commands[name] = kwargs.get("command", "")
        self.buttons.append(name)
        self.created.append(name)
        return name

    def deleteUI(self, name):
        self.deleted.append(name)
        if name in self.buttons:
            self.buttons.remove(name)
        self.commands.pop(name, None)


class _FakeMel(types.ModuleType):
    def __init__(self):
        super().__init__("maya.mel")

    def eval(self, expr):
        if expr == "$gShelfTopLevel=$gShelfTopLevel":
            return "shelfTop"
        raise AssertionError("unexpected mel.eval: %r" % expr)


class _FakeInstance(object):
    def __init__(self, label, events, raiseOnClose=False):
        self.label = label
        self.events = events
        self.raiseOnClose = raiseOnClose
        self.closed = 0
        self.deleted = 0
        self.shown = 0

    def close(self):
        self.closed += 1
        self.events.append(("close", self.label))
        if self.raiseOnClose:
            raise RuntimeError("close failed: " + self.label)

    def deleteLater(self):
        self.deleted += 1
        self.events.append(("deleteLater", self.label))

    def show(self):
        self.shown += 1
        self.events.append(("show", self.label))


class _FakeStandaloneWindow(object):
    def __init__(self, title, events, withPreview=False, raiseOnClose=False):
        self.title = title
        self.events = events
        self.raiseOnClose = raiseOnClose
        self.closed = 0
        self.deleted = 0
        self.stopCalls = []
        if withPreview:
            self.toolBox = self

    def windowTitle(self):
        return self.title

    def _stopPreviewF(self, refresh=True):
        self.stopCalls.append(refresh)
        self.events.append(("stopPreview", self.title, refresh))

    def close(self):
        self.closed += 1
        self.events.append(("close", self.title))
        if self.raiseOnClose:
            raise RuntimeError("close failed: " + self.title)

    def deleteLater(self):
        self.deleted += 1
        self.events.append(("deleteLater", self.title))


class _FakeRigLoader(object):
    def __init__(self, env):
        self.env = env

    def create_module(self, spec):
        return types.ModuleType(spec.name)

    def exec_module(self, module):
        env = self.env
        env.importCount += 1
        module.__file__ = env.rigFile

        class ThLanguage(object):
            @staticmethod
            def setLanguageF(lang):
                env.languageCalls.append(lang)
                if env.failTranslation:
                    raise RuntimeError("translation cleanup boom")

        class ThInitUi(object):
            @staticmethod
            def initDataF():
                env.initCalls += 1

        def _makeUi(kind):
            def factory():
                inst = _FakeInstance(kind, env.events)
                if kind == "main":
                    env.createdMain.append(inst)
                else:
                    env.createdLogo.append(inst)
                return inst
            return factory

        module.ThLanguage = ThLanguage
        module.ThInitUi = ThInitUi
        module.ThUiMain = _makeUi("main")
        module.ThUiLogoShow = _makeUi("logo")


class _FakeRigFinder(object):
    def __init__(self, env):
        self.env = env

    def find_spec(self, fullname, path=None, target=None):
        if fullname != "thRigToolsFiles.rig":
            return None
        env = self.env
        parent = sys.modules.get("thRigToolsFiles")
        env.importObservations.append({
            "clearedModules": {
                name: name not in sys.modules for name in CLEARED_SENTINELS
            },
            "parentAttrs": {
                name: not hasattr(parent, name)
                for name in ("rig",) + INTEGRATED_MODULES
            },
            "unrelatedModuleKept":
                sys.modules.get("thRigToolsFiles.fk_select") is env.unrelatedModule,
            "unrelatedAttrKept":
                getattr(parent, "fk_select", None) is env.unrelatedModule,
            "parentRigAttr": getattr(parent, "rig", None),
        })
        loader = _FakeRigLoader(self.env)
        spec = importlib.machinery.ModuleSpec(
            fullname, loader, origin=self.env.rigFile, is_package=True)
        spec.submodule_search_locations = [os.path.dirname(self.env.rigFile)]
        return spec


class _FakeInstallEnv(object):
    """提供假 Maya／Qt／thRigToolsFiles 環境，離開時完整還原 sys.modules。"""

    def __init__(self, installFile=None, rigFile=None, cwd=None):
        self.installFile = os.path.abspath(installFile or INSTALL_FILE)
        self.rigFile = os.path.abspath(rigFile or RIG_INIT_FILE)
        self.cwd = os.path.abspath(cwd) if cwd else None
        self.events = []
        self.importCount = 0
        self.importObservations = []
        self.initCalls = 0
        self.languageCalls = []
        self.failTranslation = False
        self.createdMain = []
        self.createdLogo = []
        self.cmds = _FakeCmds()
        self.mel = _FakeMel()
        self.finder = _FakeRigFinder(self)
        self.unrelatedModule = types.ModuleType("thRigToolsFiles.fk_select")

    def __enter__(self):
        self._savedModules = {}
        for key in list(sys.modules):
            if (key == "thRigToolsFiles"
                    or key.startswith("thRigToolsFiles.")
                    or key in ("maya", "maya.cmds", "maya.mel",
                               "PySide6", "PySide6.QtWidgets")):
                self._savedModules[key] = sys.modules[key]
                del sys.modules[key]
        self._savedPath = list(sys.path)
        self._savedCwd = os.getcwd()
        if self.cwd:
            os.chdir(self.cwd)

        # 假 maya 套件與 cmds／mel
        mayaModule = types.ModuleType("maya")
        mayaModule.cmds = self.cmds
        mayaModule.mel = self.mel
        sys.modules["maya"] = mayaModule
        sys.modules["maya.cmds"] = self.cmds
        sys.modules["maya.mel"] = self.mel

        # 假 PySide6.QtWidgets，提供 topLevelWidgets 清單
        env = self

        class _FakeApp(object):
            def topLevelWidgets(self):
                return list(env.topLevelWindows)

        class _FakeQApplication(object):
            @staticmethod
            def instance():
                return _FakeApp()

        qtWidgets = types.ModuleType("PySide6.QtWidgets")
        qtWidgets.QApplication = _FakeQApplication
        pyside6 = types.ModuleType("PySide6")
        pyside6.QtWidgets = qtWidgets
        sys.modules["PySide6"] = pyside6
        sys.modules["PySide6.QtWidgets"] = qtWidgets

        # 父套件與全部要被清掉的 sentinel 模組 + 殘留父屬性
        parent = types.ModuleType("thRigToolsFiles")
        parent.__path__ = [os.path.join(ROOT, "thRigToolsFiles")]
        sys.modules["thRigToolsFiles"] = parent
        for name in CLEARED_SENTINELS:
            module = types.ModuleType(name)
            if name == "thRigToolsFiles.i18n":
                class _FakeI18n(object):
                    @staticmethod
                    def resetInstanceF():
                        env.languageCalls.append("reset")
                        if env.failTranslation:
                            raise RuntimeError("translation cleanup boom")
                module.ThI18n = _FakeI18n
            if name == "thRigToolsFiles.rig":
                module.__file__ = self.rigFile

                class _OldLanguage(object):
                    @staticmethod
                    def setLanguageF(lang):
                        env.languageCalls.append(lang)
                        if env.failTranslation:
                            raise RuntimeError("translation cleanup boom")
                module.ThLanguage = _OldLanguage
            sys.modules[name] = module
        for mod in INTEGRATED_MODULES:
            setattr(parent, mod, sys.modules["thRigToolsFiles." + mod])
        parent.rig = sys.modules["thRigToolsFiles.rig"]
        sys.modules["thRigToolsFiles.fk_select"] = self.unrelatedModule
        parent.fk_select = self.unrelatedModule

        self.topLevelWindows = []
        sys.meta_path.insert(0, self.finder)
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            sys.meta_path.remove(self.finder)
        except ValueError:
            pass
        for key in list(sys.modules):
            if key == "thRigToolsFiles" or key.startswith("thRigToolsFiles."):
                sys.modules.pop(key, None)
        for key in ("maya", "maya.cmds", "maya.mel",
                    "PySide6", "PySide6.QtWidgets"):
            sys.modules.pop(key, None)
        sys.modules.update(self._savedModules)
        sys.path[:] = self._savedPath
        os.chdir(self._savedCwd)
        return False

    def readInstallSource(self):
        return _readF(self.installFile)

    def execInstall(self, name="__main__", namespace=None, withFile=True):
        if namespace is None:
            namespace = {"__name__": name}
            if withFile:
                namespace["__file__"] = self.installFile
        source = self.readInstallSource()
        exec(compile(source, self.installFile, "exec"), namespace)
        return namespace

    def targetButtons(self):
        return [
            name for name in self.cmds.buttons
            if "thRigToolsFiles.rig" in self.cmds.commands.get(name, "")
        ]

    def shelfCommand(self):
        buttons = self.targetButtons()
        assert len(buttons) == 1, buttons
        return self.cmds.commands[buttons[0]]



class TestInstallReloadRuntime(unittest.TestCase):

    def test_first_and_repeated_install_updates_shelf_and_reloads_once(self):
        with _FakeInstallEnv() as env:
            oldMain = _FakeInstance("oldMain", env.events)
            oldLogo = _FakeInstance("oldLogo", env.events)
            env.cmds.thMainUiInstance = oldMain
            env.cmds.thLogoUiInstance = oldLogo
            wave = _FakeStandaloneWindow("Tentacle Wave - test", env.events,
                                         withPreview=True)
            other = _FakeStandaloneWindow("Unrelated Window", env.events)
            env.topLevelWindows = [wave, other]

            ns = {"__name__": "__main__", "__file__": env.installFile}
            with contextlib.redirect_stdout(io.StringIO()) as out:
                env.execInstall(namespace=ns)
            firstButtons = env.targetButtons()
            self.assertEqual(len(firstButtons), 1)
            self.assertIn("otherToolButton", env.cmds.buttons)
            self.assertEqual(env.importCount, 1)
            self.assertEqual(env.initCalls, 1)
            self.assertIsNot(oldMain, env.cmds.thMainUiInstance)
            self.assertEqual(env.cmds.thMainUiInstance.shown, 1)
            self.assertEqual(env.cmds.thLogoUiInstance.shown, 1)
            self.assertEqual(oldMain.closed, 1)
            self.assertEqual(oldMain.deleted, 1)
            self.assertEqual(oldLogo.closed, 1)
            self.assertEqual(oldLogo.deleted, 1)
            self.assertEqual(wave.stopCalls, [False])
            waveEvents = [e for e in env.events
                          if ("Tentacle Wave - test" in e)]
            self.assertLess(
                waveEvents.index(("stopPreview", "Tentacle Wave - test", False)),
                waveEvents.index(("close", "Tentacle Wave - test")))
            self.assertEqual(wave.closed, 1)
            self.assertEqual(wave.deleted, 1)
            self.assertEqual(other.closed, 0)
            self.assertIn("[TH RIG TOOLS] 已載入", out.getvalue())
            self.assertIn("mtime", out.getvalue())

            firstMain = env.cmds.thMainUiInstance
            firstLogo = env.cmds.thLogoUiInstance
            # 第二次在同一 namespace 重跑（模擬重複拖入／重複 exec）
            wave2 = _FakeStandaloneWindow("Tentacle Wave - second", env.events,
                                          withPreview=True)
            env.topLevelWindows = [wave2]
            with contextlib.redirect_stdout(io.StringIO()) as out2:
                env.execInstall(namespace=ns)
            secondButtons = env.targetButtons()
            self.assertEqual(len(secondButtons), 1)
            self.assertEqual(len(env.cmds.created), 2)
            self.assertEqual(firstButtons, env.cmds.deleted[:1])
            self.assertEqual(env.importCount, 2)
            self.assertEqual(env.initCalls, 2)
            self.assertIsNot(firstMain, env.cmds.thMainUiInstance)
            self.assertIsNot(firstLogo, env.cmds.thLogoUiInstance)
            self.assertEqual(firstMain.closed, 1)
            self.assertEqual(firstMain.deleted, 1)
            self.assertEqual(env.cmds.thMainUiInstance.shown, 1)
            self.assertEqual(wave2.stopCalls, [False])
            self.assertIn("[TH RIG TOOLS] 已載入", out2.getvalue())

    def test_module_cleanup_happens_before_import_and_covers_all_tools(self):
        with _FakeInstallEnv() as env:
            env.execInstall()
            self.assertEqual(len(env.importObservations), 1)
            obs = env.importObservations[0]
            for name, cleared in obs["clearedModules"].items():
                self.assertTrue(cleared, "未在 import 前清除 " + name)
            for name, cleared in obs["parentAttrs"].items():
                self.assertTrue(cleared, "未在 import 前清除父套件屬性 " + name)
            self.assertTrue(obs["unrelatedModuleKept"])
            self.assertTrue(obs["unrelatedAttrKept"])
            self.assertIsNone(obs["parentRigAttr"])
            self.assertEqual(env.languageCalls, ["reset"])

    def test_failures_cleaning_translation_and_closing_windows_do_not_abort(self):
        with _FakeInstallEnv() as env:
            env.failTranslation = True
            oldMain = _FakeInstance("old-main-raises", env.events,
                                    raiseOnClose=True)
            oldLogo = _FakeInstance("old-logo-ok", env.events)
            env.cmds.thMainUiInstance = oldMain
            env.cmds.thLogoUiInstance = oldLogo
            badWindow = _FakeStandaloneWindow("Hair Card 2 Curve - bad",
                                              env.events, raiseOnClose=True)
            goodWindow = _FakeStandaloneWindow("Curve CV Smooth - ok",
                                               env.events)
            env.topLevelWindows = [badWindow, goodWindow]

            with contextlib.redirect_stdout(io.StringIO()) as out:
                env.execInstall()

            self.assertEqual(env.importCount, 1)
            self.assertEqual(env.initCalls, 1)
            self.assertEqual(oldMain.closed, 1)
            self.assertEqual(oldLogo.closed, 1)
            self.assertEqual(oldLogo.deleted, 1)
            self.assertEqual(badWindow.closed, 1)
            self.assertEqual(goodWindow.closed, 1)
            self.assertEqual(goodWindow.deleted, 1)
            self.assertEqual(env.cmds.thMainUiInstance.shown, 1)
            self.assertIn("清理語言失敗", out.getvalue())

    def test_import_failure_is_visible(self):
        with _FakeInstallEnv() as env:
            class _BrokenFinder(object):
                def find_spec(self, fullname, path=None, target=None):
                    if fullname != "thRigToolsFiles.rig":
                        return None
                    raise ImportError("fake rig import failure")

            sys.meta_path.insert(0, _BrokenFinder())
            try:
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    with self.assertRaises(ImportError) as ctx:
                        env.execInstall()
            finally:
                sys.meta_path.pop(0)
            self.assertIn("fake rig import failure", str(ctx.exception))
            self.assertIn("重新載入失敗", out.getvalue())

    def test_main_and_dropped_hook_do_not_reload_twice(self):
        with _FakeInstallEnv() as env:
            ns = {"__name__": "__main__", "__file__": env.installFile}
            env.execInstall(namespace=ns)
            self.assertEqual(env.importCount, 1)
            ns["onMayaDroppedPythonFile"]()
            self.assertEqual(env.importCount, 1)
            self.assertEqual(len(env.targetButtons()), 1)
            self.assertEqual(len(env.cmds.created), 1)

    def test_dropped_hook_alone_runs_install_once(self):
        with _FakeInstallEnv() as env:
            ns = {"__name__": "__not_main__", "__file__": env.installFile}
            env.execInstall(namespace=ns)
            self.assertEqual(env.importCount, 0)
            self.assertEqual(len(env.targetButtons()), 0)
            ns["onMayaDroppedPythonFile"](ignored=True)
            self.assertEqual(env.importCount, 1)
            self.assertEqual(len(env.targetButtons()), 1)
            self.assertEqual(env.cmds.thMainUiInstance.shown, 1)

    def test_shelf_command_executes_fresh_install_py_from_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            toolsDir = os.path.join(tmp, "ThRigTools")
            rigDir = os.path.join(toolsDir, "thRigToolsFiles", "rig")
            os.makedirs(rigDir)
            marker = os.path.join(rigDir, "__init__.py")
            with open(marker, "w", encoding="utf-8") as handle:
                handle.write("# fake marker\n")
            tempInstall = os.path.join(toolsDir, "install.py")
            shutil.copyfile(INSTALL_FILE, tempInstall)
            with _FakeInstallEnv(installFile=tempInstall, rigFile=marker) as env:
                env.execInstall()
                self.assertEqual(env.importCount, 1)
                command = env.shelfCommand()
                self.assertIn(toolsDir.replace("\\", "/"), command)
                self.assertNotIn("import thRigToolsFiles.rig\n", command)
                # 改寫磁碟上的 install.py，shelf command 必須讀到新版本而不是舊快取
                source = _readF(tempInstall)
                needle = "    _closeOldWindowsF()\n    _clearTranslationsF()"
                self.assertIn(needle, source)
                source = source.replace(
                    needle,
                    "    print('FRESH_SHELF_CODE')\n" + needle, 1)
                with open(tempInstall, "w", encoding="utf-8") as handle:
                    handle.write(source)
                # 放一個會爆掉的舊 install 模組，證明 command 不靠 sys.modules 舊模組
                stale = types.ModuleType("install")
                stale.thReloadToolsF = lambda: (_ for _ in ()).throw(
                    RuntimeError("stale module used"))
                sys.modules["install"] = stale
                try:
                    with contextlib.redirect_stdout(io.StringIO()) as out:
                        exec(compile(command, "<shelf-command>", "exec"), {})
                finally:
                    sys.modules.pop("install", None)

                self.assertIn("FRESH_SHELF_CODE", out.getvalue())
                self.assertIn("[TH RIG TOOLS] 已載入", out.getvalue())
                self.assertEqual(env.importCount, 2)
                self.assertEqual(env.initCalls, 2)
                self.assertEqual(len(env.targetButtons()), 1)

    def test_script_editor_fallback_uses_cwd_when_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            toolsDir = os.path.join(tmp, "ThRigTools")
            rigDir = os.path.join(toolsDir, "thRigToolsFiles", "rig")
            os.makedirs(rigDir)
            marker = os.path.join(rigDir, "__init__.py")
            with open(marker, "w", encoding="utf-8") as handle:
                handle.write("# fake marker\n")
            tempInstall = os.path.join(toolsDir, "install.py")
            shutil.copyfile(INSTALL_FILE, tempInstall)
            with _FakeInstallEnv(installFile=tempInstall, rigFile=marker,
                                 cwd=toolsDir) as env:
                ns = {"__name__": "__main__"}  # 沒有 __file__
                env.execInstall(namespace=ns, withFile=False)
                self.assertEqual(
                    ns["TH_TOOLS_FILE_PATH"], toolsDir.replace("\\", "/"))
                self.assertEqual(env.importCount, 1)
                self.assertEqual(len(env.targetButtons()), 1)

    def test_script_editor_fallback_rejects_non_repo_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            fakeInstall = os.path.join(tmp, "install.py")
            shutil.copyfile(INSTALL_FILE, fakeInstall)
            with _FakeInstallEnv(installFile=fakeInstall,
                                 rigFile=os.path.join(tmp, "missing", "__init__.py"),
                                 cwd=tmp) as env:
                ns = {"__name__": "__main__"}  # 沒有 __file__
                with self.assertRaises(IOError) as ctx:
                    env.execInstall(namespace=ns, withFile=False)
                self.assertIn("找不到工具資料夾", str(ctx.exception))
                self.assertEqual(env.importCount, 0)


if __name__ == "__main__":
    unittest.main()
