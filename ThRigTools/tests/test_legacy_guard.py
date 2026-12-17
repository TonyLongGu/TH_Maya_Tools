# -*- coding:utf-8 -*-
"""舊工具拆解防倒退靜態檢查（純 Python，不需要 Maya／Qt）。

對應「舊工具拆解 Phase 0」護欄，防止拆分過程中出現：
1. 動態指令字串／funcList 的 ``Th*``／``th*F`` 名稱漏改（例如刪掉或搬走符號後，
   ``eval('ThRenameExchange(...)')`` 仍指向不存在的名字， import 時不會紅、按下
   按鈕才 NameError）。
2. 已搬進 ``thRigToolsFiles/shared/`` 的共用 helper 或報告 §3.4 列出的共用名單，
   被新工具核心重複定義（共用碼不可複製進單一工具）。
3. 新工具核心 import ``rig``／UI／Qt，或 shared 套件反向 import ``rig``／Qt。
4. ``new_tool_check.py`` 的核心 import 允許清單沒有真正放行 shared、仍禁止 rig。

本檔只讀原始碼做 AST／字串檢查，可直接用系統 Python 執行：
    python ThRigTools/tests/test_legacy_guard.py
"""
import ast
import builtins
import importlib.util
import os
import re
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
PKG_DIR = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles')
SHARED_DIR = os.path.join(PKG_DIR, 'shared')
CHECKER_PATH = os.path.join(REPO_DIR, 'docs', 'tools', 'new_tool_check.py')

#: 已經實際搬到 thRigToolsFiles/shared/ 的共用 helper（搬家時同步擴充）。
MIGRATED_SHARED_HELPERS = frozenset({
    'readNotesF',
    'writeNotesF',
})

#: 報告 §3.4 列出、屬共用層／不可複製進新工具核心的名單（可逐步擴充）。
#: 先建立禁止重複定義的框架，之後把 helper 搬進 shared 時再移到上表。
PLANNED_SHARED_HELPERS = frozenset({
    # 查詢／擷取 helper
    'thGetMainChannelBoxF', 'thTypeF', 'thGetVtxDataF', 'thAverageDataF',
    'thRemoveStrNumF', 'thGetPolyUvPosF', 'thFindSkinNodeF',
    'thFindSkinJointF', 'thFindJointConnectMeshF', 'thFindBlendShapeNodeF',
    'thGetSkinJointF', 'thLockHiddenAttrF', 'thScaleValueRangeF',
    'thFindVtxSameF', 'thGetMaterialF', 'thSortByHierarchyF',
    # 建構／操作 helper
    'thGrpParentF', 'thLocatorGrpF', 'thEditPivotF', 'thSetCtrlColorF',
    'thMyControllerF', 'thObjectCurveF', 'thCreateTxtF',
    'thCreateProximityWrapF', 'thAdsorptionAndConstrainF', 'thBatchEnableF',
    'thReverseConnectF', 'thDeleteDrivenKeyF', 'thCreateVlScaleClusterF',
    # 共用工具邏輯類
    'ThAdsorptionObj', 'ThCopyWeightApi', 'ThGrpSaveData', 'ThEditBlendShape',
    'ThClearChShapeNode', 'ThDisconnectConnect', 'ThSetMeshPoint',
    'ThConversionMatrix', 'ThAttrLockManager', 'ThFreeParent',
    'ThMultipleControl', 'ThCopySkinAndWeight', 'ThEditSkinWeightSmooth',
    'ThLockJointWeight', 'ThSoftToSkin', 'ThReconstructionParent',
    'ThDefToSkin', 'ThVtxLocator', 'ThDrivenKeySystem', 'ThRigCreateCtrl',
    'ThEditCvShape', 'ThSaveObjsAttrData', 'ThDistanceSoftLocator',
})

#: 動態字串呼叫形式：ThXxx(...)／thXxxF(...)
_DYNAMIC_CALL_RE = re.compile(r'\b(Th[A-Z][A-Za-z0-9_]*|th[A-Za-z0-9_]*F)\s*\(')
#: eval／exec 直接執行的字串裡的任何 Th*／th*F 名稱
_DYNAMIC_NAME_RE = re.compile(r'\b(Th[A-Z][A-Za-z0-9_]*|th[A-Za-z0-9_]*F)\b')


def _pyFilesF(folder):
    out = []
    for base, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in ('__pycache__', 'i18n')]
        for name in sorted(names):
            if name.endswith('.py'):
                out.append(os.path.join(base, name))
    return sorted(out)


def _relF(path):
    return os.path.relpath(path, PKG_DIR).replace('\\', '/')


def _sourceTreeF(path):
    with open(path, encoding='utf-8') as handle:
        source = handle.read()
    return source, ast.parse(source, path)


def _docstringIdsF(tree):
    ids = set()
    nodes = [tree] + [n for n in ast.walk(tree)
                      if isinstance(n, (ast.ClassDef, ast.FunctionDef,
                                        ast.AsyncFunctionDef))]
    for node in nodes:
        body = getattr(node, 'body', None)
        if not body:
            continue
        first = body[0]
        if (isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)):
            ids.add(id(first.value))
    return ids


def _knownNamesF():
    """thRigToolsFiles 內任何模組層級定義／匯入的名字＋Python builtins。"""
    names = set(dir(builtins))
    for path in _pyFilesF(PKG_DIR):
        _src, tree = _sourceTreeF(path)
        for node in ast.walk(tree):
            if isinstance(node, (ast.ClassDef, ast.FunctionDef,
                                 ast.AsyncFunctionDef)):
                names.add(node.name)
            elif isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        names.add(target.id)
            elif isinstance(node, ast.AnnAssign):
                if isinstance(node.target, ast.Name):
                    names.add(node.target.id)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    names.add(alias.asname or alias.name.split('.')[0])
            elif isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    names.add(alias.asname or alias.name)
    return names


def _targetSourceFilesF():
    """toolboxes_*.py／main.py／widgets.py／core*.py／root th*.py。"""
    out = []
    for path in _pyFilesF(PKG_DIR):
        rel = _relF(path)
        base = os.path.basename(path)
        if (rel.startswith('rig/ui/toolboxes_')
                or rel in ('rig/ui/main.py', 'rig/ui/widgets.py')
                or re.match(r'^rig/core.*\.py$', rel)
                or ('/' not in rel and base.startswith('th') and base.endswith('.py'))):
            out.append(path)
    return out


def _stringCodeRefsF(path):
    """回傳 [(lineno, token, kind)]：字串裡看似動態 Python 的名稱引用。"""
    source, tree = _sourceTreeF(path)
    docIds = _docstringIdsF(tree)
    evalArgIds = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id in ('eval', 'exec')):
            for arg in node.args:
                evalArgIds.add(id(arg))
    refs = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or not isinstance(node.value, str):
            continue
        if id(node) in docIds:
            continue
        text = node.value
        for match in _DYNAMIC_CALL_RE.finditer(text):
            refs.append((getattr(node, 'lineno', 0), match.group(1), 'call'))
        # eval/exec 的直接字串參數：連沒有加括號的裸名稱也檢查
        if id(node) in evalArgIds:
            for match in _DYNAMIC_NAME_RE.finditer(text):
                refs.append((getattr(node, 'lineno', 0), match.group(1), 'eval'))
    return refs


def _importsF(path):
    """回傳 [(module, names, lineno)]；保留 relative import 的 module 字串。"""
    source, tree = _sourceTreeF(path)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                out.append((alias.name, [], node.lineno))
        elif isinstance(node, ast.ImportFrom):
            out.append((node.module or '', [a.name for a in node.names],
                        node.lineno))
    return out


def _isRigImportF(module, names):
    if module == 'rig' or module.startswith('rig.'):
        return True
    if module.startswith('thRigToolsFiles.rig'):
        return True
    if module == 'thRigToolsFiles' and 'rig' in names:
        return True
    if module == '' and 'rig' in names:
        return True
    return False


def _loadCheckerF():
    spec = importlib.util.spec_from_file_location('new_tool_check_guard',
                                                  CHECKER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestDynamicStringReferences(unittest.TestCase):
    """字串／eval funcList 不可引用不存在的 Th*／th*F 名稱。"""

    def test_dynamic_string_symbols_exist(self):
        known = _knownNamesF()
        checked = 0
        missing = []
        for path in _targetSourceFilesF():
            for lineno, token, kind in _stringCodeRefsF(path):
                checked += 1
                if token not in known:
                    missing.append('%s:%d: %s 引用了不存在的符號 %r'
                                   % (_relF(path), lineno, kind, token))
        self.assertGreater(checked, 50,
                           '掃到的動態字串引用太少（%d），檢查可能失效' % checked)
        self.assertEqual(missing, [], '\n'.join(missing))

    def test_detector_catches_missing_name(self):
        known = _knownNamesF()
        self.assertIn('thTimeToFrameF', known)
        self.assertNotIn('ThDefinitelyNotASymbol', known)
        # 直接驗證 regex／名單邏輯對壞字串會抓到，不是空殼
        bad = "s = 'ThDefinitelyNotASymbol()'\n"
        tree = ast.parse(bad)
        text = tree.body[0].value.value
        tokens = [m.group(1) for m in _DYNAMIC_CALL_RE.finditer(text)]
        self.assertEqual(tokens, ['ThDefinitelyNotASymbol'])
        self.assertTrue(any(token not in known for token in tokens))


class TestSharedGuard(unittest.TestCase):
    """共用 helper 不可被複製／重複定義，shared 也不可拉進 rig／Qt。"""

    def test_shared_package_exports_match_migrated_list(self):
        initPath = os.path.join(SHARED_DIR, '__init__.py')
        self.assertTrue(os.path.isfile(initPath), initPath)
        _src, tree = _sourceTreeF(initPath)
        exported = set()
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == '__all__':
                        exported = set(ast.literal_eval(node.value))
        self.assertTrue(exported)
        self.assertEqual(exported, set(MIGRATED_SHARED_HELPERS),
                         'shared/__init__.py 的 __all__ 要與 MIGRATED_SHARED_HELPERS 同步')
        defined = set()
        for path in _pyFilesF(SHARED_DIR):
            _s, sharedTree = _sourceTreeF(path)
            for node in sharedTree.body:
                if isinstance(node, (ast.ClassDef, ast.FunctionDef,
                                     ast.AsyncFunctionDef)):
                    defined.add(node.name)
        self.assertEqual(defined, set(MIGRATED_SHARED_HELPERS))

    def test_new_tool_cores_do_not_redefine_shared_helpers(self):
        allShared = MIGRATED_SHARED_HELPERS | PLANNED_SHARED_HELPERS
        offenders = []
        cores = []
        for name in sorted(os.listdir(PKG_DIR)):
            if (name.startswith('th') and name.endswith('.py')
                    and not name.endswith('UI.py')):
                cores.append(os.path.join(PKG_DIR, name))
        self.assertTrue(cores)
        for path in cores:
            _src, tree = _sourceTreeF(path)
            for node in tree.body:
                if (isinstance(node, (ast.ClassDef, ast.FunctionDef,
                                      ast.AsyncFunctionDef))
                        and node.name in allShared):
                    offenders.append('%s:%d 重複定義共用 helper %s'
                                     % (_relF(path), node.lineno, node.name))
        self.assertEqual(offenders, [], '\n'.join(offenders))

    def test_shared_package_has_no_rig_or_qt_imports(self):
        bad = []
        for path in _pyFilesF(SHARED_DIR):
            for module, names, lineno in _importsF(path):
                if module.startswith(('PySide', 'PyQt')):
                    bad.append('%s:%d shared 不可 import Qt：%s'
                               % (_relF(path), lineno, module))
                elif _isRigImportF(module, names):
                    bad.append('%s:%d shared 不可 import rig：%s'
                               % (_relF(path), lineno, module))
                elif (module.startswith('thRigToolsFiles.')
                      and module != 'thRigToolsFiles.i18n'):
                    bad.append('%s:%d shared 不可 import 套件內其他模組：%s'
                               % (_relF(path), lineno, module))
        self.assertEqual(bad, [], '\n'.join(bad))


class TestNewToolCoreIsolation(unittest.TestCase):
    """新工具核心只依賴 maya／標準庫／i18n／shared，不可 import rig。"""

    def test_cores_do_not_import_rig(self):
        bad = []
        cores = []
        for name in sorted(os.listdir(PKG_DIR)):
            if (name.startswith('th') and name.endswith('.py')
                    and not name.endswith('UI.py')):
                path = os.path.join(PKG_DIR, name)
                cores.append(path)
                for module, names, lineno in _importsF(path):
                    if _isRigImportF(module, names):
                        bad.append('%s:%d 核心不可 import rig：%s'
                                   % (_relF(path), lineno, module))
        self.assertTrue(cores)
        self.assertEqual(bad, [], '\n'.join(bad))

    def test_new_tool_check_allows_shared_and_rejects_rig(self):
        checker = _loadCheckerF()
        sharedTree = ast.parse(
            'from thRigToolsFiles.shared import readNotesF\n'
            'from thRigToolsFiles.shared.notes import writeNotesF\n'
            'from thRigToolsFiles import shared\n')
        errors = []
        checker._checkImportsF(sharedTree, 'thSample.py', errors, 'core')
        self.assertEqual(errors, [], errors)
        rigTree = ast.parse(
            'from thRigToolsFiles.rig import readNotesF\n'
            'from thRigToolsFiles.rig.core_data import readNotesF\n')
        errors = []
        checker._checkImportsF(rigTree, 'thSample.py', errors, 'core')
        self.assertEqual(len(errors), 2, errors)
        otherTree = ast.parse(
            'from thRigToolsFiles.thOtherTool import something\n')
        errors = []
        checker._checkImportsF(otherTree, 'thSample.py', errors, 'core')
        self.assertEqual(len(errors), 1, errors)


if __name__ == '__main__':
    unittest.main(verbosity=2)
