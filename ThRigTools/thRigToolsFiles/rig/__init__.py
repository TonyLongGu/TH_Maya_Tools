# -*- coding:utf-8 -*-
"""舊 rig API 的相容入口。核心載入時只載場景模組，GUI 入口在取用時解析。

# === INDEX BEGIN ===
# ——————————————————————————————————————————————————————————————————————
# 【套件索引｜由 docs/tools/th_rig_index.py 自動產生，勿手改行號】
#   原 rig.py 已改為 rig/ 套件；26 個檔案、32829 行、241 個類別、136 個頂層函數。
#   不要整檔讀：先看下表定位檔案，再用 grep 或行號偏移讀那一段。
#   完整索引（每個類別／函數的檔案:行號）：docs/RIG_PY_NAVIGATION.md
#
#   檔案                      行數    類別    函數   用途
#   __init__.py              170     0     2   入口  核心相容層及延遲 UI 匯出
#   __main__.py               20     0     0   __main__ 套件直接執行入口（原 test 段）
#   _boot.py                  92     0     3   _boot   Maya 核心匯入、資源路徑、翻譯和 undo
#   _clipboard.py             16     0     1   host     依需要使用 Maya 工作階段的文字剪貼簿
#   _host_ui.py              256     3     5   ui       Qt、UI 啟動與訊息轉接
#   _progress_api.py          35     1     2   core    操作範圍的進度介面
#   _ui_exports.py           170     0     0   入口  舊 UI 名稱的宣告模組
#   core.py                 4675    31   108   core    場景函數、共用類別與 VL scale
#   core_anim.py            2228    18     0   anim    動畫／ARKit（階段 2 第 5 批，18 類）
#   core_ctrl.py             445     3     0   ctrl    控制器（階段 2 第 1 批，3 類）
#   core_data.py              35     0     2   data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）
#   core_deform.py          2201    18     0   deform  變形／blendShape（階段 2 第 4 批，18 類）
#   core_naming.py          1865    18     0   naming  命名／權重（階段 2 第 2 批，18 類）
#   core_rig.py             2517    20     0   rig     骨架／控制器（階段 2 第 6 批，20 類）
#   core_skin.py             961    15     0   skin    蒙皮／權重（階段 2 第 3 批，15 類）
#   ui/__init__.py            25     0     2   ui      在取用名稱時匯入其宣告模組
#   ui/main.py               854     3     0   ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）
#   ui/progress.py           147     1     1   ui       ThUiProgressBar 與進度呈現轉接
#   ui/text_size.py           98     0     6   ui       即時字級、局部快捷鍵與文字版面
#   ui/toolboxes_1.py       2519     9     0   ui       工具箱分頁 1
#   ui/toolboxes_2.py       2293    11     0   ui       工具箱分頁 2
#   ui/toolboxes_3.py       2453    13     0   ui       工具箱分頁 3
#   ui/toolboxes_4.py       2549    15     0   ui       工具箱分頁 4
#   ui/toolboxes_5.py       2320    13     0   ui       工具箱分頁 5
#   ui/toolboxes_6.py       2381    15     0   ui       工具箱分頁 6
#   ui/widgets.py           1504    34     4   ui       GUI 通用性元件（原「GUI (通用性)」段）
#
#   關鍵入口：thGetResourcePathF:_boot.py:61   thGetSysMessageF:_host_ui.py:202   thDoUndoF:_boot.py:68   ThUiConfig:_host_ui.py:47   ThUiMain:ui/main.py:12   ThUiLogoShow:ui/main.py:650   ThInitUi:_host_ui.py:138   ThUiProgressBar:ui/progress.py:11
#   命名統計：頂層函數 136 個，其中嚴格符合 th*F 的 107 個（例外 29 個）；類別 241 個（ThUi* 114、非 UI 127）。
# ——————————————————————————————————————————————————————————————————————
# === INDEX END ===
"""
from ._boot import *          # noqa: F401,F403  路徑、Maya 與翻譯
from .core_data import *      # noqa: F401,F403  .notes 共用讀寫層
from .core import *           # noqa: F401,F403  核心
from .core_ctrl import *      # noqa: F401,F403  控制器（階段 2 第 1 批）
from .core_naming import *    # noqa: F401,F403  命名／權重（階段 2 第 2 批）
from .core_skin import *      # noqa: F401,F403  蒙皮／權重（階段 2 第 3 批）
from .core_deform import *    # noqa: F401,F403  變形／blendShape（階段 2 第 4 批）
from .core_anim import *      # noqa: F401,F403  動畫／ARKit（階段 2 第 5 批）
from .core_rig import *       # noqa: F401,F403  骨架／控制器（階段 2 第 6 批）

# ---------------------------------------------------------------------------
# 相容層（通用版，階段 2 起）
#
# 舊功能類別和選單字串仍會在執行方法時解析其他功能類別。
# 這裡保留 feature → core 及 feature ↔ feature 的相容層。
# ---------------------------------------------------------------------------
_FEATURE_MODULES = ('core_ctrl', 'core_naming', 'core_skin', 'core_deform', 'core_anim', 'core_rig')

import sys as _sys                      # noqa: E402

from . import core as _core             # noqa: E402

_feature_objs = [_sys.modules[__name__ + '.' + _m] for _m in _FEATURE_MODULES]

# 只取「模組自己定義的」公開名（排除星號進口帶進來的 cmds／os／sys 等）。
_feature_defs = {}
for _mod in _feature_objs:
    _feature_defs[_mod.__name__] = [
        _n for _n in dir(_mod)
        if not _n.startswith('__')
        and getattr(getattr(_mod, _n), '__module__', None) == _mod.__name__]

# 1. feature → core
for _mod in _feature_objs:
    for _name in _feature_defs[_mod.__name__]:
        _core.__dict__.setdefault(_name, getattr(_mod, _name))

# 2. feature ↔ feature
for _src in _feature_objs:
    for _dst in _feature_objs:
        if _src is not _dst:
            for _name in _feature_defs[_src.__name__]:
                _dst.__dict__.setdefault(_name, getattr(_src, _name))

# ---------------------------------------------------------------------------
# 私有名字（底線開頭）
#
# `from .core import *` 不會帶出底線開頭的名字，但原 rig.py 這 6 個
# `_thVlScale*` 是模組層可直接存取的屬性（`thRigToolsFiles.rig._thVlScaleXxx`），
# 拆檔後若不放回套件層就是行為差異。這裡明確逐一綁回；
# **不列入 __all__**，所以 `from thRigToolsFiles.rig import *` 拿到的名字與拆檔前
# 完全相同。
# ---------------------------------------------------------------------------
from .core import (_thVlScalePointInTriF, _thVlScaleLiveShapeF,  # noqa: F401
                   _thVlScaleVtxSetsF, _thVlScaleFaceDataF,
                   _thVlScaleFollicleListF, _thVlScaleReorderF)

# ---------------------------------------------------------------------------
# 注入一致性硬檢查（fail-fast，不用 assert：python -O 會拿掉 assert）
#
# setdefault 遇到同名衝突會靜默保留舊的，這裡把所有不一致一次收集完再 raise，
# 訊息帶符號名、宣告模組、core／目標模組內那個物件的來源模組。
# ---------------------------------------------------------------------------
_errors = []
for _mod in _feature_objs:
    for _name in _feature_defs[_mod.__name__]:
        _obj = getattr(_mod, _name)
        _got = getattr(_core, _name, None)
        if _got is not _obj:
            _errors.append('  %s：定義於 %s；core 內同名物件來自 %s'
                           % (_name, getattr(_obj, '__module__', type(_obj).__name__),
                              getattr(_got, '__module__', type(_got).__name__)
                              if _got is not None else '<缺>'))
        for _dst in _feature_objs:
            if _dst is _mod:
                continue
            _got2 = getattr(_dst, _name, None)
            if _got2 is not _obj:
                _errors.append('  %s：定義於 %s；%s 內同名物件來自 %s'
                               % (_name, getattr(_obj, '__module__', type(_obj).__name__),
                                  _dst.__name__,
                                  getattr(_got2, '__module__', type(_got2).__name__)
                                  if _got2 is not None else '<缺>'))

if _errors:
    raise ImportError('rig 相容層注入不一致（%d 筆），中止 import：\n%s'
                      % (len(_errors), '\n'.join(_errors)))

for _tmp in ('_sys', '_core', '_feature_objs', '_FEATURE_MODULES',
             '_feature_defs', '_mod', '_name', '_src', '_dst', '_obj',
             '_got', '_got2', '_errors'):
    globals().pop(_tmp, None)
globals().pop('_tmp', None)

# ---------------------------------------------------------------------------
# 讓對外命名空間與原 rig.py 完全一致：
# import 子模組時，Python 會把 core／ui／_boot 綁成這個套件的屬性，
# 原 rig.py 沒有這些名字，這裡移掉（子模組仍在 sys.modules，`import ...core` 照常可用），
# 再用 __all__ 固定 star-import 的內容。
# ---------------------------------------------------------------------------
for _mod_name in ('core', 'core_data', 'core_ctrl', 'core_naming', 'core_skin', 'core_deform', 'core_anim', 'core_rig', 'ui', '_boot'):
    globals().pop(_mod_name, None)
del _mod_name

from importlib import import_module as _import_module
from ._ui_exports import GUI_MODULES as _GUI_MODULES

# ThUiFieldLabel 一向只由 UI 子套件匯出。
__all__ = sorted(
    {name for name in globals() if not name.startswith('_')}
    | (_GUI_MODULES.keys() - {'ThUiFieldLabel'}))
_privateCoreNames = tuple(name for name in globals() if name.startswith('_thVlScale'))


def _getRigExportF(name):
    if name in _GUI_MODULES and name != 'ThUiFieldLabel':
        return getattr(_import_module(_GUI_MODULES[name], __name__), name)
    raise AttributeError(f'module {__name__!r} has no attribute {name!r}')


def _rigDirF():
    return sorted(set(__all__) | set(_privateCoreNames)
                  | {name for name in globals() if name.startswith('__')})


__getattr__ = _getRigExportF
__dir__ = _rigDirF
