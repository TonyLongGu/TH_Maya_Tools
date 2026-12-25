# -*- coding:utf-8 -*-
"""集中式 i18n 套件（方案 B）。

對外窗：
  ThI18n             集中式翻譯服務（languageChanged signal、tr、setLanguage）
  tr                 目前語言的翻譯（named placeholder）
  bindText           將 widget property 綁到語意 key（weakref + destroyed 自動解除）
  setKeyText         同上，並允許同一 widget/property 之後改用新 key/params
  bindCallback       狀態相依文字重算 callback
  addTrItem          新增 combo/list item 並綁定語意 key（依 index/userData 更新）
  setItemKeyText     更新（或設定）item 的語意 key 綁定
  validateCatalogF   檢查三語 catalog 的 key/placeholder/冒號一致性
"""
from .catalog import (
    SUPPORTED_LANGUAGES,
    DEFAULT_LANGUAGE,
    catalogDirF,
    loadCatalogF,
    extractPlaceholdersF,
    validateCatalogsF,
    normalizeLanguageF,
)
from .service import ThI18n, tr
from importlib import import_module as _import_module

_BINDING_NAMES = (
    'bindText', 'setKeyText', 'bindCallback', 'unbindWidget', 'clearBindingsF',
    'addTrItem', 'addLabelItem', 'isTrKeyF', 'setItemKeyText', 'registerTrWidget',
    'thTrWidgetF', 'thTrLabelF', 'thTrGroupBoxF', 'thTrCheckBoxF',
    'thTrRadioButtonF', 'thTrListItemF',
)

__all__ = [
    'ThI18n',
    'tr',
    'SUPPORTED_LANGUAGES',
    'DEFAULT_LANGUAGE',
    'catalogDirF',
    'loadCatalogF',
    'extractPlaceholdersF',
    'validateCatalogsF',
    'normalizeLanguageF',
    *_BINDING_NAMES,
]


def __getattr__(name):
    if name in _BINDING_NAMES:
        return getattr(_import_module('.binding', __name__), name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def __dir__():
    return sorted(set(globals()) | set(__all__))
