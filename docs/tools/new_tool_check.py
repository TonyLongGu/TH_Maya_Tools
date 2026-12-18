#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""新工具靜態檢查（純 Python，不需要 Maya／Qt）。

用法：
    python docs/tools/new_tool_check.py thNewTool
    python docs/tools/new_tool_check.py thNewTool --ui <UI.py> --stage promoted
    python docs/tools/new_tool_check.py docs/templates/new_tool/thNewTool.py \
        --ui docs/templates/new_tool/thNewToolUI.py --template --prefix newtool
    # 例外 install_dev wrapper 模板若要一起驗，才加 --dev-wrapper：
    python docs/tools/new_tool_check.py docs/templates/new_tool/thNewTool.py \
        --ui docs/templates/new_tool/thNewToolUI.py --template --prefix newtool \
        --dev-wrapper docs/templates/new_tool/install_dev.py

  * 預設 direct-run：不要求、也不需要 ``install_dev`` wrapper；核心與 UI 兩檔放好即可在
    Maya Script Editor 執行 UI 檔測試。開發期（prototype）checker 會強制驗證 UI 檔有
    檔頭 ``_thDevPrepareDirectRunF()`` bootstrap（以 ``_thDevDirectRun`` 判斷直接執行，
    正常 package import 不碰 sys.path），且尾端在 ``if _thDevDirectRun:`` 守衛內呼叫共用
    ``thDevRunUiF``；不要求 main.py／共用 install.py 註冊。
  * 例外才驗 dev wrapper：``ThRigTools/dev/install_<Name>.py``（只有要把個別 UI 做成獨立
    安裝檔分享給別人或需要 dev shelf 按鈕時才建）存在時自動驗它是薄 wrapper；
    ``--dev-wrapper`` 可另外指定模板路徑。
  * 升格後（--stage promoted）：除了既有 main.py／install.py 一致性，也會要求
    ``ThRigTools/dev/install_<Name>.py`` 已刪除（若曾例外建立）、ThRigTools 根目錄沒有
    per-tool 安裝檔。

檢查項目（違規時印出原因並以 exit 1 結束）：
  1. 檔案命名：核心 ``th<Name>.py`` 與 UI ``th<Name>UI.py`` 成對存在。
  2. 核心：docstring 有用途／用法／不做的事、``__version__``、``__all__``、
     公開 ``th*F`` 函式；只 import maya／標準庫／i18n，不 import Qt 或 rig。
  3. UI：``ThUiToolBox<Name>`` 繼承 ``ThUiToolBox``、有 label_key／connShowOtherWinF／
     _runF／_resetF，提供 ``thShow<Name>WindowF``／``thClose<Name>WindowF``，使用
     框架畫布（thUiSectionF／ThUiFormLayout／ThUiFieldLabel／ThTrLabelF／
     ThUiSeparationLine／thUiButtonRowF／ThUiLabelAnnotation）與 ThUiOther；
     ``ThUiOther`` 接受直接呼叫或類別繼承（``class X(ThUiOther)``）；
     只從 rig.ui.widgets 取 Qt／框架，不直接 import PySide／Qt。
     已審閱的 legacy 舊版面 UI 有明確且範圍限定的例外（見
     ``_LEGACY_UI_REQUIRED_CALL_EXCEPTIONS``：CurveCVSmooth／HairCard2Curve 免
     ThUiFieldLabel，TentacleWave 免 ThUiFormLayout，TentacleSpring 免
     ThUiFormLayout／thTrLabelF）；只按 UI 檔名精確豁免列出的 helper，模板與新工具
     仍要求全部框架畫布。
  4. 禁止寫法：舊 i18n API（ThLanguage 等）、私有子類框架（class _ThUi）、自訂
     樣式（QGroupBox::title／subcontrol-position／非狀態色的 setStyleSheet）、
     QGridLayout、直接 QGroupBox／QFormLayout／QLabel、全域 QApplication 主題、
     直接改 ThUiConfig.pxSize、本機絕對路徑、repo_guard 禁止的敏感字樣。
  5. 硬寫中文：可執行程式碼不得有中文 UI 字串（docstring 與 raise 例外）。
  6. 語意 key：掃描 tr／tr_key／label_key／title_key／thUiButtonRowF／
     setKeyText／bindText／addTrItem／addLabelItem／setItemKeyText／thTr*F；
     檢查格式 `<tool>.(ui|core).*`、同一前綴；非 template 模式檢查三語 catalog
     存在同名 key。
  7. 升格一致性：若 main.py 或 install.py 任一處已註冊，另一處也要完整：
     main.py 有函式內 import 與 append；install.py 的 _TH_INTERNAL_TOOLS 有核心與
     UI 模組、_closeOldWindowsF 有 WINDOW_TITLE／TITLE_BASE；ThRigTools 根目錄
     不得有 install_<name>.py；升格後 ThRigTools/dev/install_<Name>.py 也必須刪除。
     --stage promoted 強制要求全部完成。
  8. direct-run（必要機制，沒有 wrapper 也要驗）：UI 檔要有頂部精簡 bootstrap
     ``_thDevPrepareDirectRunF()``（約 15 行，在任何 ``thRigToolsFiles``／相對匯入之前
     執行，正常 package import 只回 False、不碰 sys.path）；它需以
     ``globals().get('__name__')``／``globals().get('__package__')``／
     ``globals().get('__file__')``＋``sys.modules``＋``__spec__`` 安全分辨直接執行與
     package import，並以標準 File > Open Script 流程收集線索（``__file__``、目前／
     最後 focused 與列舉所有 Script Editor 分頁：``cmdScrollFieldExecuter``／``lsUI``／
     ``$gLastFocusedCommandExecuter``／``getCurrentExecuterFilename``），從
     ``<ThRigTools>/thRigToolsFiles`` 往上找到 repo 後載入共用
     ``dev/thDevInstall.py`` 的 ``thDevPrepareDirectRunF``；完整 Script Editor 查詢、
     repo 定位與 ``sys.path`` 正規化去重插入都由共用 helper 負責（bootstrap 需保持
     精簡，不可把完整定位邏輯貼回 UI，也不使用已載入模組／cwd／sys.path fallback；
     檢查器限制 AST statement 數與行數）。UI 檔尾端要有模組層
     ``if _thDevDirectRun:`` 守衛，內含 ``from dev.thDevInstall import thDevRunUiF``
     與字面 tool id／show 函式的共用呼叫；``thDevRunUiF`` 不得在守衛外被呼叫
     （正常 import 不執行）。
  9. dev wrapper（可選例外）：``ThRigTools/dev/install_<Name>.py``（模板
     ``docs/templates/new_tool/install_dev.py``）必須是薄 wrapper：只 import os／sys／
     dev.thDevInstall、只有一個呼叫 thDevInstallF('<tool_id>')、不得直接碰 Maya／Qt／
     shelf API 或複製安裝邏輯、不得寫檔或直接呼叫 exec/compile/open。
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH_TOOLS_DIR = os.path.join(REPO_DIR, 'ThRigTools')
DEFAULT_LANGUAGES_DIR = os.path.join(
    TH_TOOLS_DIR, 'thRigToolsFiles', 'files', 'languages')
SUPPORTED_LANGUAGES = ('zh_TW', 'zh_CN', 'en')
KEY_SHAPE_RE = re.compile(r'^[a-z][a-z0-9_]*\.(?:ui|core)\.[A-Za-z0-9_.-]+$')
CJK_RE = re.compile(r'[\u4e00-\u9fff]')

# 以片段組裝，避免本檔自身被 repo_guard 的本機路徑／敏感字樣規則掃到。
_ABS_LITERALS = (
    'D' + ':' + '\\',
    'C' + ':' + '\\Users' + '\\',
    'Maya' + 'Pj',
    'Program Files' + '\\Autodesk',
)
_SENSITIVE_RES = (
    re.compile('pass' + 'word', re.IGNORECASE),
    re.compile('api' + r'[_-]?' + 'key', re.IGNORECASE),
    re.compile('sec' + 'ret', re.IGNORECASE),
    re.compile('BEGIN' + r'.*PRIVATE KEY', re.IGNORECASE),
)
_FORBIDDEN_TOKENS = ('ThLanguage', 'QT_TRANSLATE_NOOP', 'QTranslator')
_FORBIDDEN_STYLE_TEXT = (
    'QGroupBox::title',
    'subcontrol-position',
)
_APP_THEME_RE = re.compile(
    r'QApplication\s*\.\s*(?:setStyleSheet|setPalette)\s*\(')
_PX_SIZE_ASSIGN_RE = re.compile(r'ThUiConfig\s*\.\s*pxSize\s*=[^=]')
_RAW_WIDGET_NAMES = ('QGroupBox', 'QFormLayout', 'QGridLayout', 'QLabel')

_UI_REQUIRED_CALLS = (
    'thUiSectionF',
    'ThUiFormLayout',
    'thTrLabelF',
    'ThUiFieldLabel',
    'ThUiSeparationLine',
    'thUiButtonRowF',
    'ThUiLabelAnnotation',
    'ThUiOther',
    'connShowOtherWinF',
    'topLevelWidgets',
    'deleteLater',
)

# 已審閱的 legacy 舊版面 UI 例外（方案 A：保留舊 UI，不改版面／版權，只在 checker
# 明確豁免已確認不適用或屬舊架構的 helper）。範圍只按 UI 檔名 stem 精確比對：
# * 不從 _UI_REQUIRED_CALLS 移除任何項目，模板與新工具仍全部必檢。
# * 只豁免列出的 token，其他框架畫布照常要求。
# * template=True 不套用，避免模板被當成 legacy。
_LEGACY_UI_REQUIRED_CALL_EXCEPTIONS = {
    # CV 點平滑：全部表單走 ThUiFormLayout，沒有手排列標籤，不需 ThUiFieldLabel。
    'thCurveCVSmoothUI': frozenset({'ThUiFieldLabel'}),
    # 髮片轉曲線：全部表單走 ThUiFormLayout，沒有手排列標籤，不需 ThUiFieldLabel。
    'thHairCard2CurveUI': frozenset({'ThUiFieldLabel'}),
    # 觸手波動：舊手排版面，未使用 ThUiFormLayout；ThUiOther 由 _WaveWindow 繼承使用。
    'thTentacleWaveUI': frozenset({'ThUiFormLayout'}),
    # 觸手彈簧：舊手排列／舊標籤架構，未使用 ThUiFormLayout 與 thTrLabelF。
    'thTentacleSpringUI': frozenset({'ThUiFormLayout', 'thTrLabelF'}),
}

# dev thin wrapper（ThRigTools/dev/install_<Name>.py）只允許的最終呼叫名稱。
# 目的不是防惡意程式，而是防止把 shelf／重載／寫檔邏輯複製回 wrapper。
_DEV_ALLOWED_CALLS = frozenset({
    'thDevInstallF',
    'globals', 'get',
    'join', 'dirname', 'abspath', 'isdir', 'getcwd', 'replace',
    'remove', 'insert',
    'IOError', 'OSError', 'RuntimeError', 'ValueError',
})
_DEV_ALLOWED_IMPORTS = frozenset({'os', 'sys', 'dev.thDevInstall'})
_DEV_MAX_STATEMENTS = 30
_DIRECT_RUN_MAX_BOOTSTRAP_STMTS = 20
_DIRECT_RUN_MAX_BOOTSTRAP_LINES = 20


def _readF(path):
    with open(path, 'r', encoding='utf-8') as handle:
        return handle.read()


def _relF(path):
    try:
        return os.path.relpath(path, REPO_DIR).replace('\\', '/')
    except ValueError:
        return path


def _errF(errors, path, message, lineno=None):
    where = _relF(path)
    if lineno is not None:
        where = '%s:%d' % (where, lineno)
    errors.append('%s: %s' % (where, message))


def _funcNameF(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _docstringIdsF(tree):
    ids = set()
    nodes = [tree] + [n for n in ast.walk(tree)
                      if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef,
                                        ast.ClassDef))]
    for node in nodes:
        if not getattr(node, 'body', None):
            continue
        first = node.body[0]
        if (isinstance(first, ast.Expr)
                and isinstance(first.value, ast.Constant)
                and isinstance(first.value.value, str)):
            ids.add(id(first.value))
    return ids


def _raiseStringIdsF(tree):
    ids = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Raise):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    ids.add(id(sub))
    return ids


def findRawCjkStringsF(source):
    """回傳 (lineno, text) 清單：不在 docstring／raise 的中文常數字串。"""
    tree = ast.parse(source)
    allowed = _docstringIdsF(tree) | _raiseStringIdsF(tree)
    bad = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in allowed
                and CJK_RE.search(node.value)):
            bad.append((getattr(node, 'lineno', 0), node.value))
    return bad


def _literalAssignmentF(tree, name):
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return node.value
        if isinstance(node, ast.AnnAssign):
            if isinstance(node.target, ast.Name) and node.target.id == name:
                return node.value
    return None


def _literalListF(tree, name, errors, path):
    value = _literalAssignmentF(tree, name)
    if value is None:
        _errF(errors, path, '缺少必要符號 %s' % name)
        return []
    try:
        result = ast.literal_eval(value)
    except (ValueError, SyntaxError):
        _errF(errors, path, '%s 必須是常數 list／tuple' % name,
              getattr(value, 'lineno', None))
        return []
    if not isinstance(result, (list, tuple)) or not result:
        _errF(errors, path, '%s 不可為空' % name, getattr(value, 'lineno', None))
        return []
    return list(result)


def _importsF(tree):
    """回傳 [(module, names, lineno)]；``from X import a, b`` 的 module 是 X。"""
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                out.append((alias.name, [], node.lineno))
        elif isinstance(node, ast.ImportFrom):
            out.append((node.module or '', [a.name for a in node.names], node.lineno))
    return out


def _checkImportsF(tree, path, errors, kind):
    for module, names, lineno in _importsF(tree):
        mod = module or ''
        if mod.startswith('PySide') or mod.startswith('PyQt'):
            _errF(errors, path, '%s 不可直接 import Qt（透過 rig.ui.widgets）' % kind,
                  lineno)
            continue
        if kind == 'core':
            if mod == 'rig' or mod.startswith('rig.') or mod.startswith('thRigToolsFiles.rig'):
                _errF(errors, path, '核心不可 import rig／UI 套件', lineno)
            elif mod == 'thRigToolsFiles':
                # 只允許取共用層與 i18n：from thRigToolsFiles import shared／i18n
                if not names or any(
                        name not in ('i18n', 'shared') for name in names):
                    _errF(errors, path,
                          '核心只能 import maya／標準庫／i18n／shared', lineno)
            elif (mod.startswith('thRigToolsFiles.')
                  and mod != 'thRigToolsFiles.i18n'
                  and mod != 'thRigToolsFiles.shared'
                  and not mod.startswith('thRigToolsFiles.shared.')):
                _errF(errors, path,
                      '核心只能 import maya／標準庫／i18n／shared', lineno)
        else:
            if mod.startswith('thRigToolsFiles.rig') and mod != 'thRigToolsFiles.rig.ui.widgets':
                _errF(errors, path, 'UI 只能從 thRigToolsFiles.rig.ui.widgets 取框架元件',
                      lineno)


def _checkForbiddenTextF(source, path, errors, kind):
    lines = source.splitlines()
    for lineno, line in enumerate(lines, 1):
        for token in _FORBIDDEN_TOKENS:
            if token in line:
                _errF(errors, path, '禁止使用已移除的舊 i18n API：%s' % token, lineno)
        for token in _FORBIDDEN_STYLE_TEXT:
            if token in line:
                _errF(errors, path, '禁止自訂樣式：%s' % token, lineno)
        if _APP_THEME_RE.search(line):
            _errF(errors, path, '禁止改全域 QApplication 的樣式／palette', lineno)
        if _PX_SIZE_ASSIGN_RE.search(line):
            _errF(errors, path, '禁止直接改 ThUiConfig.pxSize，改用 pxF()', lineno)
        for literal in _ABS_LITERALS:
            if literal in line:
                _errF(errors, path, '禁止本機絕對路徑字樣，請用 <repo> 佔位', lineno)
        for pattern in _SENSITIVE_RES:
            if pattern.search(line):
                _errF(errors, path, '禁止 repo_guard 敏感字樣', lineno)
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Call):
            name = _funcNameF(node.func)
            if kind == 'ui' and name in _RAW_WIDGET_NAMES:
                _errF(errors, path,
                      '禁止直接建立 %s，請用 rig.ui.widgets 框架元件／helper' % name,
                      getattr(node, 'lineno', None))
            if name == 'setStyleSheet':
                lineno = getattr(node, 'lineno', 0)
                lo = max(0, lineno - 4)
                hi = min(len(lines), lineno + 4)
                nearby = '\n'.join(lines[lo:hi])
                if 'STATUS_COLOR_OK' not in nearby and 'STATUS_COLOR_ERROR' not in nearby:
                    _errF(errors, path,
                          '禁止 setStyleSheet 覆蓋版型（狀態列只能用共用 STATUS_COLOR_*）',
                          lineno)
        # class _ThUi 私有子類框架
        if isinstance(node, ast.ClassDef) and node.name.startswith('_ThUi'):
            _errF(errors, path, '禁止私有子類框架：%s' % node.name, node.lineno)
        # tr('key') % value 或 tr('key').format(...)
        if (isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mod)
                and isinstance(node.left, ast.Call)
                and _funcNameF(node.left.func) == 'tr'):
            _errF(errors, path, 'tr() 不可用 % 格式化，請改 named placeholder kwargs',
                  getattr(node, 'lineno', None))
        if (isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == 'format'
                and isinstance(node.func.value, ast.Call)
                and _funcNameF(node.func.value.func) == 'tr'):
            _errF(errors, path, 'tr() 不可用 .format()，請改 named placeholder kwargs',
                  getattr(node, 'lineno', None))


def _checkCoreF(tree, source, path, errors):
    doc = ast.get_docstring(tree) or ''
    for token in ('用途', '用法', '不做的事'):
        if token not in doc:
            _errF(errors, path, '核心模組 docstring 缺少「%s」段落' % token)
    version = _literalAssignmentF(tree, '__version__')
    if not (isinstance(version, ast.Constant) and isinstance(version.value, str)
            and version.value.strip()):
        _errF(errors, path, '核心模組缺少字串 __version__')
    exports = _literalListF(tree, '__all__', errors, path)
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    public = []
    for name in exports:
        if isinstance(name, str) and name.startswith('th') and name.endswith('F'):
            public.append(name)
    if not public:
        _errF(errors, path, '__all__ 至少要有公開 th...F 入口')
    for name in exports:
        if isinstance(name, str) and name.startswith('th') and name not in funcs:
            _errF(errors, path, '__all__ 列出的 %s 未在模組定義' % name)
    _checkImportsF(tree, path, errors, 'core')


def _uiUsedSymbolsF(tree):
    """回傳 UI 實際使用的框架符號名稱：直接呼叫，以及 class 繼承（ThUiOther）。"""
    used = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            used.add(_funcNameF(node.func))
        elif isinstance(node, ast.ClassDef):
            for base in node.bases:
                if _funcNameF(base) == 'ThUiOther':
                    used.add('ThUiOther')
    return used


def _checkUiF(tree, source, path, errors, coreStem, toolboxClass, showName,
              closeName, uiStem=None, template=False):
    doc = ast.get_docstring(tree) or ''
    if not doc.strip():
        _errF(errors, path, 'UI 模組缺少 docstring（說明用法與版型）')
    exports = _literalListF(tree, '__all__', errors, path)
    for required in (toolboxClass, showName, closeName):
        if required not in exports:
            _errF(errors, path, '__all__ 缺少 %s' % required)
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    funcs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    cls = classes.get(toolboxClass)
    if cls is None:
        _errF(errors, path, '缺少類別 %s' % toolboxClass)
    else:
        bases = [_funcNameF(b) for b in cls.bases]
        if 'ThUiToolBox' not in bases:
            _errF(errors, path, '%s 必須繼承 ThUiToolBox' % toolboxClass,
                  cls.lineno)
        methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
        for method in ('__init__', '_runF', '_resetF'):
            if method not in methods:
                _errF(errors, path, '%s 缺少方法 %s' % (toolboxClass, method),
                      cls.lineno)
        init = methods.get('__init__')
        if init is not None:
            hasLabelKey = False
            hasOtherWin = False
            for node in ast.walk(init):
                if isinstance(node, ast.Call):
                    if _funcNameF(node.func) == '__init__':
                        for kw in node.keywords:
                            if kw.arg == 'label_key':
                                hasLabelKey = True
                if (isinstance(node, ast.Call)
                        and _funcNameF(node.func) == 'connShowOtherWinF'):
                    hasOtherWin = True
            if not hasLabelKey:
                _errF(errors, path, '%s.__init__ 必須傳 label_key=' % toolboxClass,
                      init.lineno)
            if not hasOtherWin:
                _errF(errors, path, '%s.__init__ 必須接 connShowOtherWinF(self.__class__)'
                      % toolboxClass, init.lineno)
    for name in (showName, closeName):
        if name not in funcs:
            _errF(errors, path, '缺少函式 %s' % name)
    # 框架畫布必須真的被呼叫（不是只 import）；ThUiOther 亦接受 class 繼承。
    # 已審閱 legacy UI 只豁免列出的 helper，模板與新工具仍全部要求。
    usedSymbols = _uiUsedSymbolsF(tree)
    legacyExceptions = frozenset()
    if not template and uiStem:
        legacyExceptions = _LEGACY_UI_REQUIRED_CALL_EXCEPTIONS.get(
            uiStem, frozenset())
    for token in _UI_REQUIRED_CALLS:
        if token in legacyExceptions:
            continue
        if token not in usedSymbols:
            _errF(errors, path, 'UI 必須使用框架元件／helper：%s' % token)
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    if 'ThUiConfig' not in names:
        _errF(errors, path, 'UI 尺寸必須走 ThUiConfig.pxF()／pxSize')
    # 必須從 rig.ui.widgets 取框架
    widgetImports = [
        mod for mod, _names, _line in _importsF(tree)
        if mod == 'thRigToolsFiles.rig.ui.widgets'
    ]
    if not widgetImports:
        _errF(errors, path, 'UI 必須從 thRigToolsFiles.rig.ui.widgets 取框架元件')
    # 引用核心模組版本做獨立視窗標題／重建
    if coreStem not in source:
        _errF(errors, path, 'UI 未引用核心模組 %s（版本標題／呼叫核心）' % coreStem)
    _checkImportsF(tree, path, errors, 'ui')


def _testReferencesNameF(test, name):
    """判斷 AST if test 是否提到指定名稱（例如 _thDevDirectRun）。"""
    return any(isinstance(node, ast.Name) and node.id == name
               for node in ast.walk(test))


def _findBootstrapCallF(tree):
    """回傳 (bootstrap 函式節點, _thDevDirectRun 指派節點)。"""
    funcs = {node.name: node for node in tree.body
             if isinstance(node, ast.FunctionDef)}
    bootstrapFn = funcs.get('_thDevPrepareDirectRunF')
    flagAssign = None
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if (isinstance(target, ast.Name)
                        and target.id == '_thDevDirectRun'):
                    flagAssign = node
        elif isinstance(node, ast.AnnAssign):
            target = node.target
            if (isinstance(target, ast.Name)
                    and target.id == '_thDevDirectRun'):
                flagAssign = node
    return bootstrapFn, flagAssign


def checkDirectRunF(source, tree, path, errors, toolId, showName):
    """驗證 UI 檔 direct-run 機制（檔頭短 bootstrap＋尾端共用 dev runner）。

    要求：
    * 檔頭（所有 thRigToolsFiles／相對匯入之前）有 ``_thDevPrepareDirectRunF()``
      並以 ``_thDevDirectRun = _thDevPrepareDirectRunF()`` 決定是否直接執行；正常
      package import 只回 False、不碰 sys.path。bootstrap 需用
      ``globals().get('__name__')``／``globals().get('__package__')``／
      ``globals().get('__file__')`` 安全取值、以 ``sys.modules`` 與 ``__spec__``
      驗證正常 package import，以標準 File > Open Script 流程收集 __file__ 與
      Script Editor 分頁（cmdScrollFieldExecuter／lsUI／$gLastFocusedCommandExecuter／
      getCurrentExecuterFilename），找到 repo 後載入共用 ``thDevPrepareDirectRunF``
      （位於 dev/thDevInstall.py）由它做定位與 sys.path 插入；bootstrap 必須保持
      精簡（不用已載入模組／cwd／sys.path fallback）。
    * 核心／框架 import 分支以 ``_thDevDirectRun`` 判斷，不再只看原始
      ``__package__``（避免 persistent globals 有值時誤走相對匯入）。
    * 模組層 ``if _thDevDirectRun:`` 守衛內恰好呼叫一次 ``thDevRunUiF``，以字面
      tool id／show 函式呼叫且含 ``from dev.thDevInstall import thDevRunUiF``；
      守衛外不可呼叫（正常 import 不執行）。
    """
    result = errors
    bootstrapFn, flagAssign = _findBootstrapCallF(tree)
    if bootstrapFn is None:
        _errF(result, path,
              'UI 缺少 direct-run bootstrap 函式 _thDevPrepareDirectRunF()'
              '（需在檔頭、任何 thRigToolsFiles／相對匯入之前）')
    if flagAssign is None:
        _errF(result, path,
              'UI 缺少 _thDevDirectRun = _thDevPrepareDirectRunF() 直接執行判斷')
    else:
        value = flagAssign.value
        if not (isinstance(value, ast.Call)
                and _funcNameF(value.func) == '_thDevPrepareDirectRunF'):
            _errF(result, path,
                  '_thDevDirectRun 必須由 _thDevPrepareDirectRunF() 計算'
                  '（不可寫死 True／False）', flagAssign.lineno)

    if bootstrapFn is not None:
        fnSrc = ast.get_source_segment(source, bootstrapFn) or ''
        for patterns, label in (
            (("globals().get('__name__')", 'globals().get("__name__")'),
             "globals().get('__name__') 安全取得 __name__"),
            (("globals().get('__package__')", 'globals().get("__package__")'),
             "globals().get('__package__') 安全取得 __package__"),
            (("globals().get('__file__')", 'globals().get("__file__")'),
             "globals().get('__file__')（__file__ 缺失時仍可執行）"),
        ):
            if not any(pattern in fnSrc for pattern in patterns):
                _errF(result, path,
                      'UI direct-run bootstrap 需用 %s' % label,
                      bootstrapFn.lineno)
        if not re.search(r'\b(?:sys|_thDevSys)\.modules\b', fnSrc):
            _errF(result, path,
                  'UI direct-run bootstrap 需檢查 sys.modules 以分辨正常 package import'
                  '（正常 import 不可碰 sys.path）', bootstrapFn.lineno)
        if '__spec__' not in fnSrc:
            _errF(result, path,
                  'UI direct-run bootstrap 需以 __spec__ 驗證正常 package import'
                  '（避免 persistent globals 或 exec 誤判）', bootstrapFn.lineno)
        for token, label in (
            ('cmdScrollFieldExecuter', 'cmdScrollFieldExecuter 取得分頁檔名'),
            ('lsUI', 'lsUI 列舉所有開啟的 Script Editor 分頁'),
            ('$gLastFocusedCommandExecuter', '$gLastFocusedCommandExecuter'),
            ('getCurrentExecuterFilename', 'getCurrentExecuterFilename'),
            ("'dev'", 'dev 目錄特徵'),
        ):
            if token not in fnSrc:
                _errF(result, path,
                      'UI direct-run bootstrap 缺少 %s' % label,
                      bootstrapFn.lineno)
        helperCalls = []
        for sub in ast.walk(bootstrapFn):
            if not isinstance(sub, ast.Call):
                continue
            if _funcNameF(sub.func) == 'thDevPrepareDirectRunF':
                helperCalls.append(sub)
            elif (isinstance(sub.func, ast.Subscript)
                  and isinstance(sub.func.slice, ast.Constant)
                  and sub.func.slice.value == 'thDevPrepareDirectRunF'):
                helperCalls.append(sub)
        if not helperCalls:
            _errF(result, path,
                  'UI direct-run bootstrap 需委派共用 thDevPrepareDirectRunF()'
                  '（dev/thDevInstall.py）定位 repo 與插入 sys.path',
                  bootstrapFn.lineno)
        if ('thDevInstall.py' not in fnSrc
                and 'dev.thDevInstall' not in fnSrc):
            _errF(result, path,
                  'UI direct-run bootstrap 需載入 dev/thDevInstall.py 的共用 helper',
                  bootstrapFn.lineno)
        stmtCount = sum(
            1 for node in ast.walk(bootstrapFn)
            if isinstance(node, ast.stmt))
        lineCount = bootstrapFn.end_lineno - bootstrapFn.lineno + 1
        if (stmtCount > _DIRECT_RUN_MAX_BOOTSTRAP_STMTS
                or lineCount > _DIRECT_RUN_MAX_BOOTSTRAP_LINES):
            _errF(result, path,
                  'UI direct-run bootstrap 過於肥大（%d 個 statement，%d 行，'
                  '上限 %d／%d）：請把定位邏輯留在 dev/thDevInstall.py 的 '
                  'thDevPrepareDirectRunF'
                  % (stmtCount, lineCount, _DIRECT_RUN_MAX_BOOTSTRAP_STMTS,
                     _DIRECT_RUN_MAX_BOOTSTRAP_LINES),
                  bootstrapFn.lineno)
        helperPath = os.path.join(TH_TOOLS_DIR, 'dev', 'thDevInstall.py')
        if os.path.isfile(helperPath):
            helperSource = _readF(helperPath)
            if 'def thDevPrepareDirectRunF(' not in helperSource:
                _errF(result, helperPath,
                      '共用 dev helper 缺少 thDevPrepareDirectRunF(...)')
            elif 'sys.path.insert' not in helperSource:
                _errF(result, helperPath,
                      '共用 dev helper 需把 repo 的 ThRigTools 插入 sys.path')
            for token in ('cmdScrollFieldExecuter', 'lsUI',
                          '$gLastFocusedCommandExecuter',
                          'getCurrentExecuterFilename'):
                if token not in helperSource:
                    _errF(result, helperPath,
                          '共用 dev helper 缺少 Script Editor 查詢：%s' % token)

    # 核心 import 分支需以 _thDevDirectRun 判斷，不能只看 __package__ 真值。
    guardBranchFound = False
    for node in tree.body:
        if not isinstance(node, ast.If):
            continue
        if not _testReferencesNameF(node.test, '_thDevDirectRun'):
            continue
        hasCoreImport = any(
            isinstance(sub, ast.ImportFrom)
            and (sub.level > 0 or (sub.module or '').startswith('thRigToolsFiles'))
            for sub in ast.walk(node)
        )
        if hasCoreImport:
            guardBranchFound = True
            break
    if not guardBranchFound:
        _errF(result, path,
              'UI 核心／框架匯入分支需以 _thDevDirectRun 判斷直接執行或 package import'
              '（不可只依賴原始 __package__ 真值）')

    # 尾端 direct-run：thDevRunUiF 必須在所有 _thDevDirectRun 守衛內恰好呼叫一次
    guardedIfs = []
    for node in tree.body:
        if (isinstance(node, ast.If)
                and _testReferencesNameF(node.test, '_thDevDirectRun')):
            guardedIfs.append(node)
    guardedCalls = []
    guardedCallIds = set()
    for guard in guardedIfs:
        for sub in ast.walk(guard):
            if (isinstance(sub, ast.Call)
                    and _funcNameF(sub.func) == 'thDevRunUiF'):
                guardedCalls.append(sub)
                guardedCallIds.add(id(sub))
    unguardedCalls = []
    for node in tree.body:
        if isinstance(node, ast.If) and _testReferencesNameF(
                node.test, '_thDevDirectRun'):
            continue
        for sub in ast.walk(node):
            if (isinstance(sub, ast.Call)
                    and _funcNameF(sub.func) == 'thDevRunUiF'
                    and id(sub) not in guardedCallIds):
                unguardedCalls.append(sub)
    if not guardedCalls:
        _errF(result, path,
              'UI 缺少 direct-run 尾端段：需在 if _thDevDirectRun: 守衛內呼叫共用 '
              'thDevRunUiF(%r, %r)（預設開發不需要 install_dev wrapper）'
              % (toolId, showName))
    elif len(guardedCalls) != 1:
        _errF(result, path,
              'UI 尾端 direct-run 必須恰好呼叫一次 thDevRunUiF（實際 %d 次）'
              % len(guardedCalls))
    else:
        call = guardedCalls[0]
        toolArg = call.args[0] if call.args else None
        if toolArg is None:
            for kw in call.keywords:
                if kw.arg == 'tool_id':
                    toolArg = kw.value
                    break
        if not (isinstance(toolArg, ast.Constant)
                and isinstance(toolArg.value, str)
                and toolArg.value == toolId):
            _errF(result, path,
                  'direct-run 的 thDevRunUiF 必須以字面工具 id %r 呼叫' % toolId,
                  getattr(call, 'lineno', None))
        showArg = None
        showProvided = False
        if len(call.args) >= 2:
            showArg = call.args[1]
            showProvided = True
        else:
            for kw in call.keywords:
                if kw.arg == 'show_func_name':
                    showArg = kw.value
                    showProvided = True
                    break
        if showProvided and not (isinstance(showArg, ast.Constant)
                                  and showArg.value == showName):
            _errF(result, path,
                  'direct-run 的 thDevRunUiF show 函式必須是字面 %r' % showName,
                  getattr(call, 'lineno', None))
    for call in unguardedCalls:
        _errF(result, path,
              'thDevRunUiF 只能在 if _thDevDirectRun 守衛內呼叫，正常 import 不可執行',
              getattr(call, 'lineno', None))
    hasImport = any(
        module == 'dev.thDevInstall' and 'thDevRunUiF' in names
        for module, names, _lineno in _importsF(tree)
    )
    if not hasImport:
        _errF(result, path,
              'UI direct-run 需 from dev.thDevInstall import thDevRunUiF（共用 helper）')

    # bootstrap 必須在所有 thRigToolsFiles／相對匯入之前：否則頂部核心 import 會在
    # sys.path 設定前先失敗（ModuleNotFoundError: No module named 'th<Name>'）。
    packageImportLines = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ''
            if node.level > 0 or module == 'thRigToolsFiles' \
                    or module.startswith('thRigToolsFiles.'):
                packageImportLines.append(node.lineno)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == 'thRigToolsFiles' \
                        or alias.name.startswith('thRigToolsFiles.'):
                    packageImportLines.append(node.lineno)
    if bootstrapFn is not None and packageImportLines:
        firstPackageImportLine = min(packageImportLines)
        if bootstrapFn.lineno > firstPackageImportLine:
            _errF(result, path,
                  'UI direct-run bootstrap 必須排在所有 thRigToolsFiles／相對匯入之前'
                  '（實際 bootstrap 函式在 line %d，套件匯入在 line %d）'
                  % (bootstrapFn.lineno, firstPackageImportLine),
                  bootstrapFn.lineno)
        elif flagAssign is not None and flagAssign.lineno > firstPackageImportLine:
            _errF(result, path,
                  'UI _thDevDirectRun bootstrap 必須排在所有 thRigToolsFiles／相對匯入之前'
                  '（實際判斷在 line %d，套件匯入在 line %d）'
                  % (flagAssign.lineno, firstPackageImportLine),
                  flagAssign.lineno)
    return result


def checkDevWrapperF(wrapperPath, toolId, errors=None):
    """驗證 dev 薄 wrapper（ThRigTools/dev/install_<Name>.py 或其模板）。

    只允許 shell 路徑設定（os.path／sys.path）＋單一 thDevInstallF('<toolId>') 呼叫；
    任何 Maya／Qt／shelf／寫檔邏輯都應該在共用 helper，不在 wrapper 複製。
    """
    result = list(errors) if errors is not None else []
    path = os.path.abspath(wrapperPath)
    if not os.path.isfile(path):
        result.append('%s: 找不到 dev wrapper' % _relF(path))
        return result
    source = _readF(path)
    try:
        compile(source, path, 'exec')
    except SyntaxError as exc:
        _errF(result, path, 'compile 失敗：%s' % exc.msg, exc.lineno)
        return result
    tree = ast.parse(source, path)
    if not (ast.get_docstring(tree) or '').strip():
        _errF(result, path, 'dev wrapper 缺少 docstring（說明複製到哪裡與如何移除）')
    _checkForbiddenTextF(source, path, result, 'dev')
    for lineno, text in findRawCjkStringsF(source):
        _errF(result, path, 'dev wrapper 不可硬寫中文字串：%r' % text, lineno)
    for module, names, lineno in _importsF(tree):
        if module not in _DEV_ALLOWED_IMPORTS:
            _errF(result, path,
                  'dev wrapper 只能 import os／sys／dev.thDevInstall：%s' % module,
                  lineno)
        elif module == 'dev.thDevInstall' and names:
            badNames = [name for name in names if name != 'thDevInstallF']
            if badNames:
                _errF(result, path,
                      'dev wrapper 只可 from dev.thDevInstall import thDevInstallF（多的：%s）'
                      % ', '.join(badNames), lineno)
    devCalls = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _funcNameF(node.func)
        if name == 'thDevInstallF':
            devCalls.append(node)
            arg = node.args[0] if node.args else None
            if arg is None:
                for kw in node.keywords:
                    if kw.arg == 'tool_id':
                        arg = kw.value
                        break
            if not (isinstance(arg, ast.Constant) and arg.value == toolId):
                _errF(result, path,
                      'dev wrapper 的 thDevInstallF 必須以字面工具 id %r 呼叫' % toolId,
                      getattr(node, 'lineno', None))
        elif name not in _DEV_ALLOWED_CALLS:
            _errF(result, path,
                  'dev wrapper 只可宣告並呼叫共用 helper，不可直接呼叫 %s'
                  % (name or '<call>'),
                  getattr(node, 'lineno', None))
    if len(devCalls) != 1:
        _errF(result, path,
              'dev wrapper 必須恰好呼叫一次 thDevInstallF（實際 %d 次）' % len(devCalls))
    stmts = [node for node in ast.walk(tree) if isinstance(node, ast.stmt)]
    if tree.body and isinstance(tree.body[0], ast.Expr):
        first = tree.body[0]
        stmts = [node for node in stmts if node is not first]
    if len(stmts) > _DEV_MAX_STATEMENTS:
        _errF(result, path,
              'dev wrapper 太厚（%d 個 statement，上限 %d）；請把邏輯留在共用 thDevInstall.py'
              % (len(stmts), _DEV_MAX_STATEMENTS))
    return result


def extractKeysF(source):
    """回傳 [(lineno, key)]：所有明顯是語意 key 的 literal 呼叫參數。"""
    tree = ast.parse(source)
    found = []

    def addF(node, value):
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            found.append((getattr(value, 'lineno', getattr(node, 'lineno', 0)),
                          value.value))

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _funcNameF(node.func)
        args = node.args
        if name == 'tr' and args:
            addF(node, args[0])
        elif name in ('setKeyText', 'bindText', 'addTrItem', 'addLabelItem') and len(args) >= 2:
            addF(node, args[1])
        elif name == 'setItemKeyText' and len(args) >= 3:
            addF(node, args[2])
        elif name in ('thTrLabelF', 'thTrGroupBoxF', 'thTrCheckBoxF',
                      'thTrRadioButtonF', 'thTrListItemF') and args:
            addF(node, args[0])
        elif name == 'thUiButtonRowF' and len(args) >= 2:
            specs = args[1]
            if isinstance(specs, (ast.List, ast.Tuple)):
                for spec in specs.elts:
                    if isinstance(spec, (ast.Tuple, ast.List)) and spec.elts:
                        addF(node, spec.elts[0])
        for kw in node.keywords:
            if kw.arg in ('tr_key', 'label_key', 'title_key'):
                addF(node, kw.value)
            elif kw.arg == 'key' and name in ('thUiButtonF', 'thUiSectionF',
                                              'ThUiToolBox', 'ThUiAppPushButton'):
                addF(node, kw.value)
    return found


def _loadCatalogsF(catalogDir):
    catalogs = {}
    for lang in SUPPORTED_LANGUAGES:
        path = os.path.join(catalogDir, lang + '.json')
        try:
            with open(path, 'r', encoding='utf-8') as handle:
                data = json.load(handle)
        except (OSError, ValueError):
            data = {}
        catalogs[lang] = data if isinstance(data, dict) else {}
    return catalogs


def _checkKeysF(source, path, errors, prefix=None, catalogs=None):
    keys = extractKeysF(source)
    prefixes = set()
    for lineno, key in keys:
        if not KEY_SHAPE_RE.match(key):
            _errF(errors, path,
                  'key 不符 <tool>.(ui|core).* 命名規則：%r' % key, lineno)
            continue
        prefixes.add(key.split('.', 1)[0])
        if prefix and not key.startswith(prefix + '.'):
            _errF(errors, path,
                  'key 前綴應為 %s.*，實際 %r' % (prefix, key), lineno)
        if catalogs is not None:
            missing = [lang for lang in SUPPORTED_LANGUAGES
                       if key not in catalogs.get(lang, {})]
            if missing:
                _errF(errors, path,
                      'key 未同步到三語 catalog（缺 %s）：%s'
                      % ('／'.join(missing), key), lineno)
    if len(prefixes) > 1:
        _errF(errors, path, '同一工具的 key 前綴不一致：%s' % sorted(prefixes))
    if prefix is None and len(prefixes) == 1:
        prefix = next(iter(prefixes))
    return len(keys), prefix


def _findFunctionSourceF(source, tree, name):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            segment = ast.get_source_segment(source, node)
            return segment or ''
    return ''


def _installInternalToolsF(installSource, tree):
    value = _literalAssignmentF(tree, '_TH_INTERNAL_TOOLS')
    if value is not None:
        try:
            result = ast.literal_eval(value)
            if isinstance(result, (list, tuple)):
                return [str(item) for item in result]
        except (ValueError, SyntaxError):
            pass
    return []


def _extractWindowTitleF(tree):
    for name in ('WINDOW_TITLE', 'TITLE_BASE'):
        value = _literalAssignmentF(tree, name)
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            return value.value
    return None


def checkIntegrationF(coreStem, uiStem, toolboxClass, uiTree, repoRoot=None,
                      stage='auto'):
    """檢查升格後 main.py／install.py 註冊一致性；回傳 error list。"""
    errors = []
    root = repoRoot or REPO_DIR
    mainPath = os.path.join(root, 'ThRigTools', 'thRigToolsFiles', 'rig', 'ui', 'main.py')
    installPath = os.path.join(root, 'ThRigTools', 'install.py')
    mainSrc = _readF(mainPath) if os.path.isfile(mainPath) else ''
    installSrc = _readF(installPath) if os.path.isfile(installPath) else ''
    title = _extractWindowTitleF(uiTree)

    mainRegistered = (
        ('thRigToolsFiles.%s' % uiStem) in mainSrc
        and toolboxClass in mainSrc
        and re.search(r'\b%s\s*\(\s*layout\s*,' % re.escape(toolboxClass), mainSrc)
        is not None
    )
    moduleNames = []
    if installSrc:
        try:
            moduleNames = _installInternalToolsF(installSrc, ast.parse(installSrc))
        except SyntaxError:
            moduleNames = []
    coreMod = 'thRigToolsFiles.%s' % coreStem
    uiMod = 'thRigToolsFiles.%s' % uiStem
    installHasModules = coreMod in moduleNames and uiMod in moduleNames
    installHasTitle = False
    if installSrc and title:
        try:
            installTree = ast.parse(installSrc)
            closeSrc = _findFunctionSourceF(installSrc, installTree, '_closeOldWindowsF')
            installHasTitle = title in closeSrc
        except SyntaxError:
            installHasTitle = False
    installRegistered = installHasModules and installHasTitle

    # 任何階段都不得在 ThRigTools 根目錄出現 per-tool 安裝檔（舊 legacy 寫法）；
    # 開發期唯一允許的薄 wrapper 是 ThRigTools/dev/install_<Name>.py。
    installDir = os.path.join(root, 'ThRigTools')
    if os.path.isdir(installDir):
        for name in sorted(os.listdir(installDir)):
            if (name.startswith('install_') and name.endswith('.py')
                    and name != 'install.py'):
                _errF(errors, os.path.join(installDir, name),
                      '禁止新增 per-tool 安裝檔，安裝只走共用 install.py')

    registered = mainRegistered or installHasModules or installHasTitle
    if stage == 'promoted':
        registered = True
    if not registered:
        return errors  # prototype/dev 階段：尚未升格是正常的

    if not mainRegistered:
        _errF(errors, mainPath,
              '升格不完整：main.py 需有 from thRigToolsFiles.%s import %s 與 %s(layout, ...)'
              % (uiStem, toolboxClass, toolboxClass))
    if not installHasModules:
        _errF(errors, installPath,
              '升格不完整：_TH_INTERNAL_TOOLS 需同時包含 %s 與 %s'
              % (coreMod, uiMod))
    if title and not installHasTitle:
        _errF(errors, installPath,
              '升格不完整：_closeOldWindowsF 需加入獨立視窗標題前綴 %r' % title)
    if not title:
        _errF(errors, installPath,
              'UI 缺少 WINDOW_TITLE／TITLE_BASE 字串常數，無法驗 install.py 關舊窗一致性')

    # 升格後 dev wrapper 必須刪除（先跑 thDevUninstallF 移除 dev shelf 按鈕）
    base = coreStem[2:] if coreStem.startswith('th') else coreStem
    devWrapper = os.path.join(root, 'ThRigTools', 'dev',
                              'install_%s.py' % base)
    if os.path.isfile(devWrapper):
        _errF(errors, devWrapper,
              '升格後必須刪除 dev wrapper，並用 thDevUninstallF 移除 dev shelf 按鈕'
              '（正式安裝只走共用 install.py）')
    return errors


def _validateWithRepoI18nF(corePath, uiPath, catalogDir, errors):
    """用 repo 最新的 i18n 驗證器檢查 catalog 與呼叫端 named placeholder。"""
    if TH_TOOLS_DIR not in sys.path:
        sys.path.insert(0, TH_TOOLS_DIR)
    try:
        from thRigToolsFiles.i18n import catalog as catalogMod
    except Exception:
        return
    try:
        for err in catalogMod.validateCatalogsF(catalogDir):
            errors.append('i18n catalog: %s' % err)
        seenDirs = []
        for path in (corePath, uiPath):
            folder = os.path.dirname(os.path.abspath(path))
            if folder in seenDirs:
                continue
            seenDirs.append(folder)
            for err in catalogMod.validateSourcePlaceholdersF(
                    sourceDir=folder, directory=catalogDir):
                errors.append('i18n source: %s' % err)
    except Exception as exc:  # pragma: no cover - 驗證器本身異常要看得見
        errors.append('i18n 驗證異常：%s' % exc)


def checkFilesF(corePath, uiPath=None, repoRoot=None, template=False, prefix=None,
                stage='auto', catalogDir=None, devWrapperPath=None):
    """驗證一組新工具檔案；回傳 error list（空＝PASS）。"""
    errors = []
    root = repoRoot or REPO_DIR
    corePath = os.path.abspath(corePath)
    if uiPath is None:
        uiPath = corePath[:-3] + 'UI.py' if corePath.endswith('.py') else corePath + 'UI.py'
    uiPath = os.path.abspath(uiPath)
    if not os.path.isfile(corePath):
        errors.append('找不到核心檔：%s' % corePath)
    if not os.path.isfile(uiPath):
        errors.append('找不到 UI 檔：%s' % uiPath)
    if errors:
        return errors

    coreName = os.path.basename(corePath)
    uiName = os.path.basename(uiPath)
    coreStem = os.path.splitext(coreName)[0]
    uiStem = os.path.splitext(uiName)[0]
    if not coreStem.startswith('th') or not coreStem[2:3].isupper():
        errors.append('%s: 核心檔名必須是 th<Name>.py' % _relF(corePath))
    if uiStem != coreStem + 'UI':
        errors.append('%s: UI 檔名必須是 %sUI.py（與核心成對）'
                      % (_relF(uiPath), coreStem))
    base = coreStem[2:] if coreStem.startswith('th') else coreStem
    toolboxClass = 'ThUiToolBox' + base
    showName = 'thShow' + base + 'WindowF'
    closeName = 'thClose' + base + 'WindowF'

    coreSource = _readF(corePath)
    uiSource = _readF(uiPath)
    try:
        coreTree = ast.parse(coreSource, corePath)
    except SyntaxError as exc:
        errors.append('%s:%s: 語法錯誤：%s' % (_relF(corePath), exc.lineno, exc.msg))
        coreTree = None
    try:
        uiTree = ast.parse(uiSource, uiPath)
    except SyntaxError as exc:
        errors.append('%s:%s: 語法錯誤：%s' % (_relF(uiPath), exc.lineno, exc.msg))
        uiTree = None
    if coreTree is None or uiTree is None:
        return errors

    # 編譯一次確認可執行語法
    for path, source in ((corePath, coreSource), (uiPath, uiSource)):
        try:
            compile(source, path, 'exec')
        except SyntaxError as exc:
            _errF(errors, path, 'compile 失敗：%s' % exc.msg, exc.lineno)

    _checkCoreF(coreTree, coreSource, corePath, errors)
    _checkUiF(uiTree, uiSource, uiPath, errors, coreStem, toolboxClass,
              showName, closeName, uiStem=uiStem, template=template)
    checkDirectRunF(uiSource, uiTree, uiPath, errors, coreStem, showName)
    _checkForbiddenTextF(coreSource, corePath, errors, 'core')
    _checkForbiddenTextF(uiSource, uiPath, errors, 'ui')

    for path, source in ((corePath, coreSource), (uiPath, uiSource)):
        for lineno, text in findRawCjkStringsF(source):
            _errF(errors, path,
                  '硬寫中文 UI 字串（請走語意 key catalog，或放 docstring／raise）：%r'
                  % text, lineno)

    catalogs = None
    catDir = catalogDir or os.path.join(root, 'ThRigTools', 'thRigToolsFiles',
                                        'files', 'languages')
    if not template:
        catalogs = _loadCatalogsF(catDir)
    keyCount, _ = _checkKeysF(coreSource, corePath, errors, prefix=prefix,
                              catalogs=catalogs)
    uiKeyCount, _ = _checkKeysF(uiSource, uiPath, errors, prefix=prefix,
                                catalogs=catalogs)
    if keyCount + uiKeyCount == 0:
        errors.append('%s: 找不到任何語意 key literal（tr_key／tr／label_key／title_key 等）'
                      % _relF(corePath))
    # dev wrapper：模板模式用 --dev-wrapper 指定；實體工具自動檢查
    # ThRigTools/dev/install_<Name>.py（存在才驗，不存在代表還沒建或已移除）。
    wrapperPath = devWrapperPath
    if wrapperPath is None and not template:
        candidate = os.path.join(root, 'ThRigTools', 'dev',
                                 'install_%s.py' % base)
        if os.path.isfile(candidate):
            wrapperPath = candidate
    if wrapperPath is not None:
        wrapperPath = os.path.abspath(wrapperPath)
        errors.extend(checkDevWrapperF(wrapperPath, coreStem))
    if not template:
        _validateWithRepoI18nF(corePath, uiPath, catDir, errors)
        errors.extend(checkIntegrationF(coreStem, uiStem, toolboxClass, uiTree,
                                        repoRoot=root, stage=stage))
    return errors


def resolveToolPathsF(tool, ui=None, repoRoot=None):
    root = repoRoot or REPO_DIR
    candidate = tool
    if not os.path.isfile(candidate):
        inRepo = os.path.join(root, 'ThRigTools', 'thRigToolsFiles', tool)
        if os.path.isfile(inRepo):
            candidate = inRepo
        elif os.path.isfile(inRepo + '.py'):
            candidate = inRepo + '.py'
        else:
            candidate = os.path.join(root, 'ThRigTools', 'thRigToolsFiles',
                                     tool if tool.endswith('.py') else tool + '.py')
    corePath = os.path.abspath(candidate)
    if os.path.basename(corePath).endswith('UI.py'):
        corePath = corePath[:-5] + '.py'
        uiPath = os.path.abspath(candidate)
    else:
        uiPath = os.path.abspath(ui) if ui else corePath[:-3] + 'UI.py'
    return corePath, uiPath


def mainF(argv=None):
    parser = argparse.ArgumentParser(description='新工具靜態檢查')
    parser.add_argument('tool', help='工具名稱 th<Name> 或核心檔路徑')
    parser.add_argument('--ui', default=None, help='UI 檔路徑（預設同目錄 th<Name>UI.py）')
    parser.add_argument('--repo', default=None, help='repo 根目錄（預設由本檔推算）')
    parser.add_argument('--prefix', default=None, help='語意 key 的工具前綴（例如 newtool）')
    parser.add_argument('--stage', choices=('auto', 'prototype', 'promoted'),
                        default='auto')
    parser.add_argument('--template', action='store_true',
                        help='模板模式：不查 catalog 是否存在、不查 main/install 註冊')
    parser.add_argument('--catalog-dir', default=None)
    parser.add_argument('--dev-wrapper', default=None,
                        help='可選例外：dev 薄 wrapper 路徑（模板模式指 docs/templates/new_tool/install_dev.py；預設 direct-run 不需要）')
    args = parser.parse_args(argv)
    repoRoot = os.path.abspath(args.repo) if args.repo else REPO_DIR
    corePath, uiPath = resolveToolPathsF(args.tool, args.ui, repoRoot=repoRoot)
    errors = checkFilesF(
        corePath, uiPath, repoRoot=repoRoot, template=args.template,
        prefix=args.prefix, stage=args.stage, catalogDir=args.catalog_dir,
        devWrapperPath=args.dev_wrapper)
    if errors:
        for error in errors:
            print('ERROR ' + error)
        print('SUMMARY errors=%d status=FAIL' % len(errors))
        return 1
    print('core: %s' % _relF(corePath))
    print('ui  : %s' % _relF(uiPath))
    print('SUMMARY errors=0 status=PASS')
    return 0


if __name__ == '__main__':
    sys.exit(mainF())
