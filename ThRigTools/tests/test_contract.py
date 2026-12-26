# -*- coding:utf-8 -*-
"""契約測試：rig 套件的對外介面不能悄悄變形。

鎖的三件事：
1. mayapy + maya.standalone 之後能 import thRigToolsFiles.rig。
2. 對外名稱集合與導覽索引都能核對。
3. 12 個常用公開函數的簽名逐字固定（含預設值）。

拆 Class 段（階段 2）時這些數字不該變；舊工具試點升格移出 rig
（TimeFrameConvert 移至 thRigToolsFiles/thTimeFrameConvertUI.py）時同步更新。
"""
import ast
import hashlib
import inspect
import os
import re
import unittest

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
RIG_DIR = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles', 'rig')
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
NAV_DOC = os.path.join(REPO_DIR, 'docs', 'RIG_PY_NAVIGATION.md')

EXPECTED_PUBLIC_NAMES = 422          # dir(rig) 非 dunder；含集中式 i18n API（ThI18n/tr/bindText...）
EXPECTED_TOP_LEVEL_SYMBOLS = 377     # 241 class + 136 頂層函數
EXPECTED_STAR_SHA256 = 'eb8e51129759b63d40884b058d860a35c74d1cbae128aed525233496b0479e0c'

EXPECTED_SIGNATURES = {
    'thListToMelF': '(list_)',
    'thTimeToFrameF': '(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0)',
    'thFilterNameListF': "(list_, str_, mode='yes')",
    'thAverageDataF': '(dataList, max_=1.0)',
    'thScaleValueRangeF': '(list_, max_)',
    'thRemoveStrNumF': '(str_, isClearHyphen=True)',
    'thGetFullNamespaceF': '(objName)',
    'thDefToBlendShapeF': '(meshList=None, **kwargs)',
    '_thVlScalePointInTriF': '(point, tri, eps=1e-06)',
    'thGetVtxDataF': "(mesh, doRound=0, space='object')",
    'thFindSkinJointF': '(objs)',
    'thCopyAndAlignF': '(objs, main, ifAgainst=False)',
}


def rig_python_files():
    files = []
    for base, _dirs, names in os.walk(RIG_DIR):
        for n in sorted(names):
            if n.endswith('.py'):
                files.append(os.path.join(base, n))
    return files


def count_top_level_symbols():
    classes = funcs = 0
    per_file = {}
    for p in rig_python_files():
        src = open(p, 'rb').read().decode('utf-8')
        tree = ast.parse(src, p)
        c = sum(1 for n in tree.body if isinstance(n, ast.ClassDef))
        f = sum(1 for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)))
        per_file[os.path.relpath(p, RIG_DIR)] = (c, f)
        classes += c
        funcs += f
    return classes, funcs, per_file


class TestImportContract(unittest.TestCase):
    def test_import_succeeded(self):
        self.assertTrue(rig.__file__.replace('\\', '/').endswith('rig/__init__.py'),
                        'rig 的 __file__ 應指向 rig/__init__.py，實際：%s' % rig.__file__)

    def test_public_name_count(self):
        got = len([n for n in dir(rig) if not n.startswith('__')])
        self.assertEqual(got, EXPECTED_PUBLIC_NAMES,
                         'dir(rig) 非 dunder 名稱數變了（階段 1 為 %d）' % EXPECTED_PUBLIC_NAMES)

    def test_key_entry_points_exist(self):
        for name in ('ThI18n', 'ThUiConfig', 'ThUiMain', 'ThUiProgressBar', 'ThInitUi'):
            self.assertTrue(hasattr(rig, name), '缺少對外名稱 %s' % name)
        self.assertFalse(hasattr(rig, 'ThLanguage'), '舊 ThLanguage facade 應已移除')

    def test_star_import_has_same_names_as_before_ui_separation(self):
        scope = {}
        exec('from thRigToolsFiles.rig import *', scope)
        self.assertEqual(set(scope) - {'__builtins__'}, set(rig.__all__))
        names = '\n'.join(sorted(rig.__all__))
        self.assertEqual(hashlib.sha256(names.encode('utf-8')).hexdigest(), EXPECTED_STAR_SHA256)
        from thRigToolsFiles.rig.core import ThUiConfig
        self.assertIs(ThUiConfig, rig.ThUiConfig)

    def test_ast_top_level_symbol_count(self):
        classes, funcs, per_file = count_top_level_symbols()
        self.assertEqual(classes + funcs, EXPECTED_TOP_LEVEL_SYMBOLS,
                         'rig/ 頂層符號總數變了：%d class + %d func = %d，預期 %d'
                         % (classes, funcs, classes + funcs, EXPECTED_TOP_LEVEL_SYMBOLS))
        self.assertEqual((classes, funcs), (241, 136),
                         'class／func 組成變了，逐檔：%s' % per_file)

    def test_navigation_doc_agrees(self):
        """導覽以檔名分段，符號總列數與 AST 一致。"""
        self.assertTrue(os.path.isfile(NAV_DOC), '找不到導覽文件：%s' % NAV_DOC)
        sec = re.compile(r'^###\s*`([A-Za-z_0-9./]+\.py)`')
        row = re.compile(r'^\|\s*`([^`]+)`\s*\|\s*(\d+)\s*\|\s*$')
        current, rows, sections = None, [], []
        with open(NAV_DOC, 'rb') as f:
            for line in f.read().decode('utf-8').splitlines():
                m = sec.match(line)
                if m:
                    current = m.group(1)
                    sections.append(current)
                    continue
                m = row.match(line)
                if m and current:
                    rows.append((current, m.group(1), int(m.group(2))))
        self.assertEqual(len(rows), EXPECTED_TOP_LEVEL_SYMBOLS,
                         '導覽文件列出的符號數 %d，與 AST 的 %d 不一致（分段：%s）'
                         % (len(rows), EXPECTED_TOP_LEVEL_SYMBOLS, sections))
        names = [r[1] for r in rows]
        self.assertEqual(len(set(names)), len(names), '導覽文件有重複符號')


class TestSignatures(unittest.TestCase):
    def test_signatures_unchanged(self):
        for name, expected in EXPECTED_SIGNATURES.items():
            with self.subTest(func=name):
                self.assertTrue(hasattr(rig, name), '缺少函數 %s' % name)
                got = str(inspect.signature(getattr(rig, name)))
                self.assertEqual(got, expected, '%s 簽名變了' % name)


if __name__ == '__main__':
    unittest.main(verbosity=2)
