# -*- coding:utf-8 -*-
"""thFixNonManifoldVertices direct-run bootstrap 與 synthetic mesh 行為測試。

涵蓋：
1. Maya Script Editor 直接執行（__name__ == '__main__'、__package__ is None、
   co_filename == '<maya console>'）且 sys.path 沒有 ThRigTools、sys.modules
   沒有 thRigToolsFiles 時，仍可從 __file__ 或 cmdScrollFieldExecuter 定位
   repo 並修復含重複座標非流形頂點的 synthetic mesh。
2. 沒有 __file__ 時可由 cwd fallback 找到 repo。
3. i18n 套件無法匯入時，standalone fallback 直接讀 zh_TW catalog，訊息仍中文。
4. 正常套件匯入不觸發 bootstrap，維持相對 i18n 匯入與原有修復／undo 行為。
"""

import builtins
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import maya.api.OpenMaya as om
import maya.cmds as cmds
import maya.mel as mel

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
SCRIPT_PATH = os.path.join(
    TH_TOOLS_DIR, "thRigToolsFiles", "thFixNonManifoldVertices.py")
ZH_TW_PATH = os.path.join(
    TH_TOOLS_DIR, "thRigToolsFiles", "files", "languages", "zh_TW.json")


def _readSourceF():
    with open(SCRIPT_PATH, "r", encoding="utf-8") as handle:
        return handle.read()


def _readCatalogF(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _isToolsPathF(entry):
    if not entry:
        return False
    try:
        full = os.path.abspath(entry)
    except (OSError, TypeError, ValueError):
        return False
    if os.path.normcase(full) == os.path.normcase(os.path.abspath(TH_TOOLS_DIR)):
        return True
    return os.path.isfile(
        os.path.join(full, "thRigToolsFiles", "i18n", "__init__.py"))


@contextlib.contextmanager
def _isolatedNoToolsEnvF():
    """移除 ThRigTools sys.path 與 thRigToolsFiles 模組，結束後完整還原。"""
    savedPath = list(sys.path)
    savedCwd = os.getcwd()
    savedModules = {
        name: module for name, module in sys.modules.items()
        if name == "thRigToolsFiles" or name.startswith("thRigToolsFiles.")
    }
    for name in savedModules:
        sys.modules.pop(name, None)
    sys.path[:] = [entry for entry in sys.path if not _isToolsPathF(entry)]
    tmpdir = tempfile.mkdtemp(prefix="fixnm_direct_")
    os.chdir(tmpdir)
    try:
        yield tmpdir
    finally:
        os.chdir(savedCwd)
        shutil.rmtree(tmpdir, ignore_errors=True)
        for name in list(sys.modules):
            if name == "thRigToolsFiles" or name.startswith("thRigToolsFiles."):
                sys.modules.pop(name, None)
        sys.modules.update(savedModules)
        sys.path[:] = savedPath


def _buildSplitFanMeshF(name="splitFan"):
    """4 個三角面共用邊界頂點，但中心座標拆成 2 個重複頂點（V、D）。

    合併前 V/D 與邊界頂點都有非流形頂點；把兩個同座標中心合併後形成
    封閉三角扇，nonManifoldVertices 歸零、面數不變、頂點少 1。
    """
    vertices = [
        om.MPoint(0.0, 0.0, 0.0),   # 0: V
        om.MPoint(1.0, 0.0, 0.0),   # 1: a
        om.MPoint(0.0, 0.0, 1.0),   # 2: b
        om.MPoint(-1.0, 0.0, 0.0),  # 3: c
        om.MPoint(0.0, 0.0, -1.0),  # 4: d
        om.MPoint(0.0, 0.0, 0.0),   # 5: D（與 V 同座標）
    ]
    counts = [3, 3, 3, 3]
    connects = [
        0, 1, 2,
        5, 2, 3,
        0, 3, 4,
        5, 4, 1,
    ]
    transform = cmds.createNode("transform", name=name)
    selection = om.MSelectionList()
    selection.add(transform)
    parent = selection.getDependNode(0)
    mesh_fn = om.MFnMesh()
    mesh_fn.create(vertices, counts, connects, parent=parent)
    return transform


def _meshShapeF(transform):
    return cmds.listRelatives(transform, shapes=True, fullPath=True)[0]


def captureF(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = func(*args, **kwargs)
    return ret, buf.getvalue()


def _hasNonManifoldVerticesF(shape):
    return bool(cmds.polyInfo(shape, nonManifoldVertices=True))


class FixNonManifoldDirectRunTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)
        self.source = _readSourceF()

    def tearDown(self):
        cmds.file(new=True, force=True)

    def test_direct_run_with_file_bootstraps_without_tools_on_sys_path(self):
        mesh = _buildSplitFanMeshF("fixnm_direct_file")
        shape = _meshShapeF(mesh)
        cmds.select(mesh, replace=True)
        self.assertTrue(_hasNonManifoldVerticesF(shape))
        with _isolatedNoToolsEnvF():
            self.assertFalse(any(_isToolsPathF(p) for p in sys.path))
            self.assertNotIn("thRigToolsFiles", sys.modules)
            ns = {
                "__name__": "__main__",
                "__package__": None,
                "__file__": SCRIPT_PATH,
            }
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                exec(compile(self.source, "<maya console>", "exec"), ns)
            self.assertFalse(ns["_TH_I18N_FALLBACK"])
            self.assertTrue(any(
                os.path.normcase(os.path.abspath(p))
                == os.path.normcase(os.path.abspath(TH_TOOLS_DIR))
                for p in sys.path if p))
            self.assertIn("[FixNonManifold]", out.getvalue())
            self.assertIn("已合併 1 組重複頂點", out.getvalue())
            self.assertIn("nonManifoldVertices=0", out.getvalue())
        self.assertFalse(_hasNonManifoldVerticesF(shape))
        self.assertEqual(cmds.polyEvaluate(shape, vertex=True), 5)
        self.assertEqual(cmds.polyEvaluate(shape, face=True), 4)

    def test_direct_run_without_file_uses_script_editor_filename(self):
        mesh = _buildSplitFanMeshF("fixnm_direct_console")
        shape = _meshShapeF(mesh)
        cmds.select(mesh, replace=True)
        with _isolatedNoToolsEnvF():
            self.assertFalse(any(_isToolsPathF(p) for p in sys.path))
            ns = {"__name__": "__main__", "__package__": None}
            out = io.StringIO()
            with mock.patch.object(
                    mel, "eval", return_value="cmdScrollFieldExecuter1"
                    ) as melEval:
                with mock.patch.object(
                        cmds, "cmdScrollFieldExecuter",
                        return_value=SCRIPT_PATH, create=True):
                    with contextlib.redirect_stdout(out):
                        exec(compile(self.source, "<maya console>", "exec"), ns)
            melEval.assert_called_once_with(
                "$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter")
            self.assertFalse(ns["_TH_I18N_FALLBACK"])
            self.assertIn("[FixNonManifold]", out.getvalue())
            self.assertIn("nonManifoldVertices=0", out.getvalue())
        self.assertFalse(_hasNonManifoldVerticesF(shape))
        self.assertEqual(cmds.polyEvaluate(shape, vertex=True), 5)
        self.assertEqual(cmds.polyEvaluate(shape, face=True), 4)

    def test_direct_run_without_file_falls_back_to_cwd_search(self):
        with _isolatedNoToolsEnvF():
            os.chdir(REPO_DIR)
            ns = {"__name__": "__main__", "__package__": None}
            out = io.StringIO()
            with mock.patch.object(mel, "eval", return_value=""):
                with contextlib.redirect_stdout(out):
                    exec(compile(self.source, "<maya console>", "exec"), ns)
            self.assertFalse(ns["_TH_I18N_FALLBACK"])
            self.assertTrue(ns["_TH_TOOLS_ROOT"])
            self.assertEqual(
                os.path.normcase(os.path.abspath(ns["_TH_TOOLS_ROOT"])),
                os.path.normcase(os.path.abspath(TH_TOOLS_DIR)))
            self.assertTrue(any(
                os.path.normcase(os.path.abspath(p))
                == os.path.normcase(os.path.abspath(TH_TOOLS_DIR))
                for p in sys.path if p))

    def test_direct_run_i18n_fallback_loads_zh_tw_catalog(self):
        catalog = _readCatalogF(ZH_TW_PATH)
        realImport = builtins.__import__

        def blockedImport(name, *args, **kwargs):
            if name == "thRigToolsFiles.i18n" or name.startswith(
                    "thRigToolsFiles.i18n."):
                raise ImportError("blocked i18n for fallback test")
            return realImport(name, *args, **kwargs)

        cmds.select(clear=True)
        with _isolatedNoToolsEnvF():
            ns = {
                "__name__": "__main__",
                "__package__": None,
                "__file__": SCRIPT_PATH,
            }
            with mock.patch("builtins.__import__", side_effect=blockedImport):
                exec(compile(self.source, "<maya console>", "exec"), ns)
            self.assertTrue(ns["_TH_I18N_FALLBACK"])
            self.assertEqual(
                ns["tr"]("fixnm.message.msg_1"),
                catalog["fixnm.message.msg_1"])
            self.assertEqual(
                ns["tr"]("fixnm.message.msg_17", p0=3),
                catalog["fixnm.message.msg_17"].format(p0=3))


class FixNonManifoldPackageImportTest(unittest.TestCase):

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)

    def tearDown(self):
        cmds.file(new=True, force=True)

    def test_package_import_keeps_relative_i18n_and_fix_undo(self):
        with _isolatedNoToolsEnvF():
            sys.path.insert(0, TH_TOOLS_DIR)
            import thRigToolsFiles.thFixNonManifoldVertices as fixnm
            import thRigToolsFiles.i18n as i18n

            self.assertEqual(fixnm.__package__, "thRigToolsFiles")
            self.assertIs(fixnm.tr, i18n.tr)
            self.assertFalse(fixnm._TH_DIRECT_RUN)
            self.assertFalse(fixnm._TH_I18N_FALLBACK)

            mesh = _buildSplitFanMeshF("fixnm_package")
            shape = _meshShapeF(mesh)
            cmds.select(mesh, replace=True)
            self.assertTrue(_hasNonManifoldVerticesF(shape))

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                results = fixnm.thFixSelectedNonManifoldVerticesF()
            self.assertEqual(len(results), 1)
            stats = results[0]
            self.assertTrue(stats["changed"])
            self.assertEqual(stats["vertices_before"], 6)
            self.assertEqual(stats["vertices_after"], 5)
            self.assertEqual(stats["faces_before"], 4)
            self.assertEqual(stats["faces_after"], 4)
            self.assertTrue(stats["nonmanifold_vertices_before"])
            self.assertEqual(stats["nonmanifold_vertices_after"], [])
            self.assertFalse(_hasNonManifoldVerticesF(shape))
            self.assertIn("[FixNonManifold]", out.getvalue())

            cmds.undo()
            self.assertEqual(cmds.polyEvaluate(shape, vertex=True), 6)
            self.assertTrue(_hasNonManifoldVerticesF(shape))


class FixNonManifoldPolygonEntryTest(unittest.TestCase):
    """主工具 Polygon 區按鈕與公開入口 wiring。"""

    KEY = 'ui.toolboxes_1.common_box.fix_non_manifold_vertices_select_mesh_apply'

    def setUp(self):
        cmds.file(new=True, force=True)
        cmds.select(clear=True)

    def tearDown(self):
        cmds.file(new=True, force=True)

    def test_catalog_has_three_language_button_text(self):
        expected_substrings = {
            'zh_TW': '修復非流形頂點',
            'zh_CN': '修复非流形顶点',
            'en': 'fix non-manifold vertices',
        }
        for lang, needle in expected_substrings.items():
            path = os.path.join(os.path.dirname(ZH_TW_PATH), lang + '.json')
            data = _readCatalogF(path)
            self.assertIn(self.KEY, data, lang)
            self.assertIn(needle, data[self.KEY], lang)
            self.assertIn('(選擇模型執行)' if lang == 'zh_TW' else
                          ('(选择模型执行)' if lang == 'zh_CN' else
                           '(select mesh apply)'), data[self.KEY], lang)

    def test_polygon_func_list_wiring_and_public_entry(self):
        import inspect
        if TH_TOOLS_DIR not in sys.path:
            sys.path.insert(0, TH_TOOLS_DIR)
        import thRigToolsFiles.rig as rig
        import thRigToolsFiles.thFixNonManifoldVertices as fixnm

        src = inspect.getsource(rig.ThUiToolBoxCommonBox.setFuncListF)
        self.assertIn(self.KEY, src)
        self.assertIn(
            'ThUiToolBoxCommonBox.thFixNonManifoldVerticesF()', src)
        polygon_start = src.index("'ui.toolboxes_1.common_box.polygon'")
        entry_pos = src.index(self.KEY)
        self.assertGreater(entry_pos, polygon_start,
                           '按鈕需位於 Polygon 分類內')
        # 下一個分類（shape_node）之前
        next_group = src.index("'ui.toolboxes_1.common_box.shape_node'")
        self.assertLess(entry_pos, next_group)

        sentinel = [{'status': 'sentinel'}]
        with mock.patch.object(
                fixnm, 'thFixSelectedNonManifoldVerticesF',
                return_value=sentinel) as entryMock:
            result = rig.ThUiToolBoxCommonBox.thFixNonManifoldVerticesF()
        self.assertIs(result, sentinel)
        entryMock.assert_called_once_with()

    def test_no_selection_warns_without_changing_scene(self):
        if TH_TOOLS_DIR not in sys.path:
            sys.path.insert(0, TH_TOOLS_DIR)
        import thRigToolsFiles.rig as rig
        import thRigToolsFiles.thFixNonManifoldVertices as fixnm
        before = sorted(cmds.ls(type='mesh', long=True) or [])
        warnings = []
        with mock.patch.object(
                cmds, 'warning', side_effect=lambda msg: warnings.append(msg)):
            result, out = captureF(
                rig.ThUiToolBoxCommonBox.thFixNonManifoldVerticesF)
        self.assertEqual(result, [])
        self.assertEqual(warnings, [fixnm.tr('fixnm.message.msg_1')])
        self.assertEqual(out, '')
        after = sorted(cmds.ls(type='mesh', long=True) or [])
        self.assertEqual(before, after)

    def test_selected_split_fan_is_fixed_and_single_undo_restores(self):
        if TH_TOOLS_DIR not in sys.path:
            sys.path.insert(0, TH_TOOLS_DIR)
        import thRigToolsFiles.rig as rig
        mesh = _buildSplitFanMeshF('fixnm_polygon_btn')
        shape = _meshShapeF(mesh)
        cmds.select(mesh, replace=True)
        self.assertTrue(_hasNonManifoldVerticesF(shape))
        result, out = captureF(
            rig.ThUiToolBoxCommonBox.thFixNonManifoldVerticesF)
        self.assertEqual(len(result), 1)
        self.assertTrue(result[0]['changed'])
        self.assertIn('[FixNonManifold]', out)
        self.assertEqual(cmds.polyEvaluate(shape, vertex=True), 5)
        self.assertEqual(cmds.polyEvaluate(shape, face=True), 4)
        self.assertFalse(_hasNonManifoldVerticesF(shape))
        cmds.undo()
        self.assertEqual(cmds.polyEvaluate(shape, vertex=True), 6)
        self.assertTrue(_hasNonManifoldVerticesF(shape))


if __name__ == "__main__":
    unittest.main(verbosity=2)
