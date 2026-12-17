# -*- coding:utf-8 -*-
"""集中式翻譯服務：目前語系、catalog、偏好持久化與 languageChanged 通知。

純 Python 核心可在沒有 PySide6 的環境測試；有 PySide6 時 ThI18n 繼承
QObject 並提供真正的 Qt Signal(languageChanged)。
"""
import json
import os
import re
import sys
import tempfile

from .catalog import (
    DEFAULT_LANGUAGE,
    SUPPORTED_LANGUAGES,
    catalogDirF,
    loadCatalogF,
    normalizeLanguageF,
)

try:  # Maya 2027 = PySide6；純 Python 測試可沒有 Qt
    from PySide6 import QtCore as _QtCore
except ImportError:  # pragma: no cover - 只在無 PySide6 的純 Python 測試
    try:
        from PySide2 import QtCore as _QtCore
    except ImportError:
        _QtCore = None


class _PySignal(object):
    """PySide6 不在時的最小 Signal 替代品（僅測試／無 Qt 環境用）。"""

    def __init__(self):
        self._slots = []

    def connect(self, slot):
        if slot not in self._slots:
            self._slots.append(slot)

    def disconnect(self, slot=None):
        if slot is None:
            self._slots = []
        elif slot in self._slots:
            self._slots.remove(slot)

    def emit(self, *args):
        for slot in list(self._slots):
            slot(*args)


class _PySignalDescriptor(object):
    """無 Qt 時每個 instance 各自持有 _PySignal（避免 class 屬性共用 listener）。"""

    def __set_name__(self, owner, name):
        self._attr = '_pySignal_' + name

    def __get__(self, instance, owner=None):
        if instance is None:
            return self
        signal = instance.__dict__.get(self._attr)
        if signal is None:
            signal = _PySignal()
            instance.__dict__[self._attr] = signal
        return signal


def _makeSignal():
    if _QtCore is not None:
        return _QtCore.Signal(str)
    return _PySignalDescriptor()


_QObjectBase = _QtCore.QObject if _QtCore is not None else object

_PARAM_RE = re.compile(
    r'\{([A-Za-z_][A-Za-z0-9_]*)(?:!([rsa]))?(?::([^{}]*))?\}')


def _formatF(text, params):
    """只替換有提供的 named placeholder；未知／大字括號字面值原樣保留。"""
    if not params:
        return text

    def repl(match):
        name, conv, spec = match.group(1), match.group(2), match.group(3)
        if name not in params:
            return match.group(0)
        value = params[name]
        if callable(value):
            value = value()
        if conv == 'r':
            value = repr(value)
        elif conv == 's':
            value = str(value)
        elif conv == 'a':
            value = ascii(value)
        try:
            return format(value, spec or '')
        except (TypeError, ValueError):
            return str(value)

    return _PARAM_RE.sub(repl, text)


def _defaultPreferencesPathF():
    here = os.path.dirname(os.path.abspath(__file__))
    packageDir = os.path.dirname(here)
    return os.path.join(packageDir, 'files', 'json', 'preferences.json')


class ThI18n(_QObjectBase):
    """集中式翻譯服務單例（用 ThI18n.instance()；classmethod API 也直接可用）。"""

    languageChanged = _makeSignal()
    _instance = None

    def __init__(self, catalogDir=None, preferencesPath=None):
        super().__init__()
        self._catalogDir = catalogDir or catalogDirF()
        self._preferencesPath = preferencesPath or _defaultPreferencesPathF()
        self._language = DEFAULT_LANGUAGE
        self._catalog = {}
        self._fallbackCatalog = loadCatalogF(DEFAULT_LANGUAGE, self._catalogDir)
        self._warnedMissing = set()
        self._catalog = loadCatalogF(self._language, self._catalogDir)
        if not self._catalog and self._fallbackCatalog:
            self._catalog = dict(self._fallbackCatalog)

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def resetInstanceF(cls):
        """測試用：丟掉單例（下一次 instance() 重新建立）。"""
        cls._instance = None

    # ------------------------------------------------------------------ 語系與偏好

    def catalogDir(self):
        return self._catalogDir

    def preferencesPath(self):
        return self._preferencesPath

    def setPreferencesPathF(self, path):
        self._preferencesPath = path

    def setCatalogDirF(self, path):
        self._catalogDir = path
        self._fallbackCatalog = loadCatalogF(DEFAULT_LANGUAGE, path)
        self._catalog = loadCatalogF(self._language, path)

    def language(self):
        return self._language

    def availableLanguages(self):
        return SUPPORTED_LANGUAGES

    def reloadCatalogsF(self):
        self._fallbackCatalog = loadCatalogF(DEFAULT_LANGUAGE, self._catalogDir)
        self._catalog = loadCatalogF(self._language, self._catalogDir)

    def _saveLanguagePreferenceF(self, lang):
        """UTF-8 + 同目錄暫存檔 + os.replace 原子寫回 preferences.json。"""
        path = self._preferencesPath
        data = {}
        try:
            if os.path.isfile(path):
                with open(path, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    data = loaded
        except (OSError, ValueError):
            data = {}
        data['Lang'] = lang
        folder = os.path.dirname(os.path.abspath(path))
        if folder:
            os.makedirs(folder, exist_ok=True)
        fd, tmpPath = tempfile.mkstemp(
            dir=folder or None, prefix='.preferences.', suffix='.tmp')
        try:
            with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(data, f, ensure_ascii=False)
            os.replace(tmpPath, path)
        except Exception:
            try:
                os.unlink(tmpPath)
            except OSError:
                pass
            raise

    def setLanguage(self, lang, persist=True):
        """切換語系（預設原子寫回偏好 JSON）並發出 languageChanged。

        先載入 catalog、再寫回偏好，全部成功才更新記憶體狀態並發 signal。
        任何一步失敗都維持舊語系且不發 signal，避免 UI 與 service 半套狀態。
        """
        normalized = normalizeLanguageF(lang)
        if normalized is None:
            sys.stderr.write('[ThI18n] 不支援的語系：%r\n' % (lang,))
            return False
        catalog = loadCatalogF(normalized, self._catalogDir)
        if not catalog:
            sys.stderr.write('[ThI18n] 找不到或無法載入語系檔：%s\n' % normalized)
            return False
        if persist:
            try:
                self._saveLanguagePreferenceF(normalized)
            except Exception as exc:
                sys.stderr.write('[ThI18n] 無法寫入偏好設定：%s\n' % exc)
                return False
        self._language = normalized
        self._catalog = catalog
        if normalized == DEFAULT_LANGUAGE:
            self._fallbackCatalog = dict(catalog)
        self.languageChanged.emit(normalized)
        return True

    # ------------------------------------------------------------------ 翻譯

    def catalog(self):
        return self._catalog

    def missingKeysF(self):
        return sorted(self._warnedMissing)

    def _warnMissingF(self, key, lang):
        marker = (lang, key)
        if marker in self._warnedMissing:
            return
        self._warnedMissing.add(marker)
        sys.stderr.write('[ThI18n] 缺少翻譯 key：%s（%s）；使用 fallback\n'
                         % (key, lang))

    def tr(self, key, **params):
        if not isinstance(key, str):
            key = str(key)
        template = self._catalog.get(key)
        if template is None:
            if key in self._fallbackCatalog:
                template = self._fallbackCatalog[key]
            else:
                template = key
            self._warnMissingF(key, self._language)
        return _formatF(template, params) if params else template

    # ---- classmethod 便利入口（內部都走單例；保留舊呼叫風格） ----

    @classmethod
    def trF(cls, key, **params):
        return cls.instance().tr(key, **params)

    @classmethod
    def setLanguageF(cls, lang, persist=True):
        return cls.instance().setLanguage(lang, persist=persist)

    @classmethod
    def languageF(cls):
        return cls.instance().language()


def tr(key, **params):
    """模組層翻譯函式：等於 ThI18n.instance().tr(key, **params)。"""
    return ThI18n.instance().tr(key, **params)
