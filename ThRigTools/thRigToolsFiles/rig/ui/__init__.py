# -*- coding:utf-8 -*-
"""舊 UI 匯出入口。共用元件與各工具箱由宣告模組提供。"""
from importlib import import_module as _import_module

from .. import __all__ as _rigNames
from .._ui_exports import GUI_MODULES as _GUI_MODULES

__all__ = sorted([*_rigNames, 'ThUiFieldLabel'])
_rigModule = __package__.rsplit('.', 1)[0]


def _getUiExportF(name):
    if name in _GUI_MODULES:
        return getattr(_import_module(_GUI_MODULES[name], _rigModule), name)
    if name in _rigNames:
        return getattr(_import_module(_rigModule), name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def _uiDirF():
    return sorted(set(__all__) | {name for name in globals() if name.startswith('__')})


__getattr__ = _getUiExportF
__dir__ = _uiDirF
