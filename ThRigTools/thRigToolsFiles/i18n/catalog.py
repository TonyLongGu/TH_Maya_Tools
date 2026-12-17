# -*- coding:utf-8 -*-
"""語系 catalog 載入與一致性驗證（純 Python，不依賴 Maya／Qt）。"""
import json
import os
import re

SUPPORTED_LANGUAGES = ('zh_TW', 'zh_CN', 'en')
DEFAULT_LANGUAGE = 'zh_TW'

_KEY_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_.-]*$')
_PLACEHOLDER_FULL_RE = re.compile(
    r'\{([A-Za-z_][A-Za-z0-9_]*)(?:![rsa])?(?::[^{}]*)?\}')
_LEGACY_PCT_RE = re.compile(
    r'%(?:\([^)]+\))?[#0\- +]*\d*(?:\.\d+)?[hlL]?[diouxXeEfFgGcrsa]')
_BRACE_TOKEN_RE = re.compile(r'\{[^{}]*\}')


def catalogDirF():
    """回傳 catalog 目錄：thRigToolsFiles/files/languages。"""
    here = os.path.dirname(os.path.abspath(__file__))
    packageDir = os.path.dirname(here)
    return os.path.join(packageDir, 'files', 'languages')


def normalizeLanguageF(lang):
    """把外部語系代碼正規化；未知語系回傳 None。"""
    if not lang:
        return None
    lang = str(lang).strip().replace('-', '_')
    if lang in SUPPORTED_LANGUAGES:
        return lang
    lower = lang.lower()
    aliases = {
        'zh': 'zh_TW',
        'zhtw': 'zh_TW',
        'zh_tw': 'zh_TW',
        'zhcn': 'zh_CN',
        'zh_cn': 'zh_CN',
        'en_us': 'en',
        'en_gb': 'en',
    }
    return aliases.get(lower)


def loadCatalogF(lang, directory=None):
    """讀取單一語系 JSON catalog；找不到或格式錯誤時回傳空 dict。"""
    lang = normalizeLanguageF(lang)

    if lang is None:
        return {}
    base = directory or catalogDirF()
    path = os.path.join(base, '%s.json' % lang)
    try:
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {str(k): str(v) for k, v in data.items() if isinstance(v, str)}


def extractPlaceholdersF(text):
    """回傳文字中的 named placeholder 名稱集合（忽略 format spec / conversion）。"""
    if not isinstance(text, str):
        return set()
    return set(_PLACEHOLDER_FULL_RE.findall(text))


def _trailingColonF(text):
    return bool(text) and text.rstrip().endswith((':', '\uff1a'))


def validateCatalogsF(directory=None, languages=SUPPORTED_LANGUAGES):
    """驗證三語 catalog。

    回傳 list of error strings（空 = 通過）：
      * 每個語系檔可讀、JSON 物件
      * 三語系 key 集合一致、key 格式合法、譯文非空
      * named placeholder 集合三語系一致，且沒有格式錯誤／重複 placeholder
      * 冒號（半形 :／全形 ：）結尾與 zh_TW 來源一致
    """
    base = directory or catalogDirF()
    errors = []
    catalogs = {}
    for lang in languages:
        path = os.path.join(base, '%s.json' % lang)
        if not os.path.isfile(path):
            errors.append('缺少語系檔：%s' % path)
            catalogs[lang] = {}
            continue
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except ValueError as exc:
            errors.append('%s JSON 格式錯誤：%s' % (lang, exc))
            catalogs[lang] = {}
            continue
        if not isinstance(data, dict):
            errors.append('%s 頂層必須是 JSON object' % lang)
            catalogs[lang] = {}
            continue
        badValues = [k for k, v in data.items() if not isinstance(v, str)]
        if badValues:
            errors.append('%s 有非字串譯文：%s' % (lang, sorted(badValues)[:5]))
        catalogs[lang] = {
            str(k): str(v) for k, v in data.items() if isinstance(v, str)}

    known = set()
    for lang, data in catalogs.items():
        for key, value in data.items():
            if not _KEY_RE.match(key):
                errors.append('%s key 格式不合法：%r' % (lang, key))
            if not value.strip():
                errors.append('%s 譯文空白：%s' % (lang, key))
            if _LEGACY_PCT_RE.search(value):
                errors.append('%s 使用舊式 %% placeholder：%s -> %r'
                              % (lang, key, value))
            # 只允許命名 placeholder（{p0}/{name!r}/{name:spec}）；
            # 舊式 {}、{!r}、位置參數 {0}、未閉合或打錯格式都要抓。
            valueWithoutNamed = _PLACEHOLDER_FULL_RE.sub('', value)
            for m in _BRACE_TOKEN_RE.finditer(valueWithoutNamed):
                token = m.group(0)
                if token == '{}' or re.match(r'^\{[!:0-9]', token):
                    errors.append('%s placeholder 格式錯誤（需 named）：%s -> %r'
                                  % (lang, key, token))
                elif re.match(r'^\{[A-Za-z_][A-Za-z0-9_]*[^{}]*\}$', token):
                    errors.append('%s placeholder 格式錯誤：%s -> %r'
                                  % (lang, key, token))
                # 其餘如 '{ 附屬功能 }' 是 UI 裝飾字面值，允許。
            leftover = _BRACE_TOKEN_RE.sub('', valueWithoutNamed)
            if '{' in leftover or '}' in leftover:
                errors.append('%s placeholder 未閉合或大括號不合法：%s -> %r'
                              % (lang, key, value))
        known |= set(data)

    for key in sorted(known):
        values = {}
        for lang in languages:
            if key not in catalogs.get(lang, {}):
                errors.append('%s 缺少 key：%s' % (lang, key))
            else:
                values[lang] = catalogs[lang][key]
        if not values:
            continue
        sets = {lang: extractPlaceholdersF(text) for lang, text in values.items()}
        refLang = 'zh_TW' if 'zh_TW' in sets else next(iter(sets))
        ref = sets[refLang]
        for lang, names in sets.items():
            if names != ref:
                errors.append('placeholder 不一致：%s [%s]=%s vs [%s]=%s'
                              % (key, refLang, sorted(ref), lang, sorted(names)))
        refColon = _trailingColonF(values.get(refLang, ''))
        for lang, text in values.items():
            if _trailingColonF(text) != refColon:
                errors.append('冒號不一致：%s [%s]=%r vs [%s]=%r'
                              % (key, refLang, values.get(refLang),
                                 lang, text))
    return errors


def _sourceKeyParamSpecF(node):
    """回傳 (key literal, provided param names, allowsVarKw) 或 None。"""
    import ast

    if not isinstance(node, ast.Call):
        return None
    func = node.func
    name = func.id if isinstance(func, ast.Name) else (
        func.attr if isinstance(func, ast.Attribute) else '')
    keyNode = None
    kwargs = {kw.arg: kw.value for kw in node.keywords if kw.arg}
    varKw = any(kw.arg is None for kw in node.keywords)
    paramsAllowed = False
    optionNames = set()
    if name == 'tr' and node.args:
        keyNode = node.args[0]
        paramsAllowed = True
    elif name in ('bindText', 'setKeyText') and len(node.args) >= 2:
        keyNode = node.args[1]
        paramsAllowed = True
        optionNames = {'prop'}
    elif name == 'addTrItem' and len(node.args) >= 2:
        keyNode = node.args[1]
        paramsAllowed = True
    elif name == 'thTrListItemF' and len(node.args) >= 1:
        keyNode = node.args[0]
        paramsAllowed = True
    elif name == 'setItemKeyText' and len(node.args) >= 3:
        keyNode = node.args[2]
        paramsAllowed = True
    elif name == 'thTrWidgetF' and len(node.args) >= 2:
        keyNode = node.args[1]
    elif name in ('thTrLabelF', 'thTrGroupBoxF',
                  'thTrCheckBoxF', 'thTrRadioButtonF') and node.args:
        keyNode = node.args[0]
    elif name == 'thUiButtonF' and 'key' in kwargs:
        keyNode = kwargs['key']
        paramsAllowed = True
        optionNames = {'key', 'slot', 'stretch'}
    elif name == 'thUiSectionF' and 'title_key' in kwargs:
        keyNode = kwargs['title_key']
    if 'tr_key' in kwargs:
        keyNode = kwargs['tr_key']
    if keyNode is None:
        return None
    keyNode = keyNode.value if isinstance(keyNode, ast.Constant) else None
    if not isinstance(keyNode, str):
        return None
    if name == 'tr':
        provided = set(kwargs)
    elif paramsAllowed:
        provided = set(kwargs) - optionNames
    else:
        provided = set()
    return keyNode, provided, varKw


def validateSourcePlaceholdersF(sourceDir=None, directory=None):
    """靜態掃描 Python 呼叫端與 catalog 的 placeholder 契約。

    抓缺參數、多參數、參數名稱打錯、未知 key（僅檢查字面 key）；回傳 errors。
    """
    import ast

    if sourceDir is None:
        here = os.path.dirname(os.path.abspath(__file__))
        sourceDir = os.path.dirname(here)
    base = directory or catalogDirF()
    catalogs = {}
    for lang in SUPPORTED_LANGUAGES:
        catalogs[lang] = loadCatalogF(lang, base)
    placeholders = {}
    for key in set().union(*[set(c) for c in catalogs.values()]):
        sets = {lang: extractPlaceholdersF(catalogs[lang].get(key, ''))
                for lang in SUPPORTED_LANGUAGES}
        if len({frozenset(v) for v in sets.values()}) > 1:
            continue  # 由 validateCatalogsF 報 placeholder 不一致
        placeholders[key] = sets['zh_TW']

    errors = []
    for baseDir, dirs, names in os.walk(sourceDir):
        dirs[:] = [d for d in dirs if d not in ('__pycache__', 'i18n')]
        for name in sorted(names):
            if not name.endswith('.py'):
                continue
            path = os.path.join(baseDir, name)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    tree = ast.parse(f.read(), path)
            except (OSError, SyntaxError) as exc:
                errors.append('無法解析原始碼：%s (%s)' % (path, exc))
                continue
            for node in ast.walk(tree):
                spec = _sourceKeyParamSpecF(node)
                if spec is None:
                    continue
                key, provided, varKw = spec
                if key not in placeholders:
                    errors.append('%s:%d 未知 key：%s' % (path, node.lineno, key))
                    continue
                if varKw:
                    continue
                required = placeholders[key]
                missing = sorted(required - provided)
                extra = sorted(provided - required)
                if missing:
                    errors.append('%s:%d 缺 placeholder 參數：%s -> %s'
                                  % (path, node.lineno, key, ', '.join(missing)))
                if extra:
                    errors.append('%s:%d 多 placeholder 參數：%s -> %s'
                                  % (path, node.lineno, key, ', '.join(extra)))
    return errors
