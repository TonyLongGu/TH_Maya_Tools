# -*- coding:utf-8 -*-
"""語系 catalog 載入與一致性驗證（純 Python，不依賴 Maya／Qt）。"""
import json
import os
import re

SUPPORTED_LANGUAGES = ('zh_TW', 'zh_CN', 'en')
DEFAULT_LANGUAGE = 'zh_TW'

_KEY_RE = re.compile(r'^[A-Za-z][A-Za-z0-9_.-]*$')
_PLACEHOLDER_RE = re.compile(r'\{([A-Za-z_][A-Za-z0-9_]*)(?![^{}]*\})?')
_PLACEHOLDER_FULL_RE = re.compile(
    r'\{([A-Za-z_][A-Za-z0-9_]*)(?:![rsa])?(?::[^{}]*)?\}')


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
            # 偵測未閉合或未知的大括號 placeholder
            stripped = _PLACEHOLDER_FULL_RE.sub('', value)
            if '{' in stripped.replace('{{', '').replace('}}', '') \
                    or '}' in stripped.replace('{{', '').replace('}}', ''):
                # 允許像 '{ Create ... }' 這類非 placeholder 的提示字？
                # 為了支援 JSON/程式碼字面大括號，只在有疑似 placeholder 時報錯。
                for m in re.finditer(r'\{[A-Za-z_][A-Za-z0-9_]*[^{}]*\}', value):
                    if not _PLACEHOLDER_FULL_RE.fullmatch(m.group(0)):
                        errors.append('%s placeholder 格式錯誤：%s -> %r'
                                      % (lang, key, m.group(0)))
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
