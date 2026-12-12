# -*- coding:utf-8 -*-
"""thRigToolsFiles.rig —— 套件入口（原 31,275 行單檔 rig.py，2026-11-09 階段1 拆檔）。

結構：
  _boot.py        匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 1-164 行）
  core.py         核心：Language／QSS／Function／Class／VL scale／main（原 165-14807、31217-31260 行）
  ui/widgets.py   GUI 通用性元件
  ui/progress.py  ThUiProgressBar（單獨成檔，見該檔說明）
  ui/main.py      ThUiMain 主視窗外殼
  ui/toolboxes_1~6.py  工具箱分頁
  __main__.py     `python -m thRigToolsFiles.rig` 的入口（原 test 段）

對外契約不變：`from thRigToolsFiles.rig import *`、`import thRigToolsFiles.rig as rig`
拿到的公開名稱與拆檔前完全相同。

# === INDEX BEGIN ===
# ——————————————————————————————————————————————————————————————————————
# 【套件索引｜由 docs/tools/th_rig_index.py 自動產生，勿手改行號】
#   原 rig.py 已改為 rig/ 套件；21 個檔案、32583 行、241 個類別、114 個頂層函數。
#   不要整檔讀：先看下表定位檔案，再用 grep 或行號偏移讀那一段。
#   完整索引（每個類別／函數的檔案:行號）：docs/RIG_PY_NAVIGATION.md
#
#   檔案                      行數    類別    函數   用途
#   __init__.py              201     0     0   入口  re-export 全部公開名字＋相容層（UI 名字注入 core）
#   __main__.py               20     0     0   __main__ 套件直接執行入口（原 test 段）
#   _boot.py                 155     0     4   _boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行）
#   core.py                 5450    34   108   core    base：108 個頂層函數＋ThLanguage／ThUiConfig＋孤兒類
#   core_anim.py            2250    18     0   anim    動畫／ARKit（階段 2 第 5 批，18 類）
#   core_ctrl.py             445     3     0   ctrl    控制器（階段 2 第 1 批，3 類）
#   core_data.py              59     0     2   data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）
#   core_deform.py          2202    18     0   deform  變形／blendShape（階段 2 第 4 批，18 類）
#   core_naming.py          1654    18     0   naming  命名／權重（階段 2 第 2 批，18 類）
#   core_rig.py             2518    20     0   rig     骨架／控制器（階段 2 第 6 批，20 類）
#   core_skin.py             962    15     0   skin    蒙皮／權重（階段 2 第 3 批，15 類）
#   ui/__init__.py            52     0     0   ui      子套件入口：依基底類別順序載入 widgets → toolboxes → main → progress
#   ui/main.py               864    11     0   ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）
#   ui/progress.py           112     1     0   ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain）
#   ui/toolboxes_1.py       2449     9     0   ui       工具箱分頁 1
#   ui/toolboxes_2.py       2306    11     0   ui       工具箱分頁 2
#   ui/toolboxes_3.py       2458    13     0   ui       工具箱分頁 3
#   ui/toolboxes_4.py       2560    15     0   ui       工具箱分頁 4
#   ui/toolboxes_5.py       2330    13     0   ui       工具箱分頁 5
#   ui/toolboxes_6.py       2503    16     0   ui       工具箱分頁 6
#   ui/widgets.py           1033    26     0   ui       GUI 通用性元件（原「GUI (通用性)」段）
#
#   關鍵入口：thGetResourcePathF:_boot.py:72   thGetSysMessageF:_boot.py:79   thDoUndoF:_boot.py:132   ThLanguage:core.py:13   ThUiConfig:core.py:53   ThUiMain:ui/main.py:13   ThUiLogoShow:ui/main.py:380   ThInitUi:core.py:5415   ThUiProgressBar:ui/progress.py:11
#   命名統計：頂層函數 114 個，其中嚴格符合 th*F 的 103 個（例外 11 個）；類別 241 個（ThUi* 115、非 UI 126）。
# ——————————————————————————————————————————————————————————————————————
# === INDEX END ===
"""
from ._boot import *          # noqa: F401,F403  路徑／版本／Qt／cmds／裝飾器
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
# rig/*.py 之間、以及 rig/ui/*.py 對 core 的引用，都是**星號進口**：名字在
# import 當下就被複製走。類別搬出 core.py 之後，只有把名字補回去，「呼叫時才
# 解析」的那些引用（函式／方法體內）才找得到；漏補不會讓 import 或測試變紅，
# 是使用者按下按鈕才 NameError。三種注入、順序不能換：
#   1. feature → core：必須在 `from .ui import *` 之前，ui 的快照才吃得到。
#   2. feature ↔ feature：彼此的 globals 都是星號進口的舊快照，要互補。
#   3. ui → core／feature：`from .ui import *` 之後才做（core class body 的
#      ThUiProgressBar 這類引用靠它）。
# 只搬「來源模組自己定義的」名字（__module__ 相符），不把 cmds／os／sys 這種
# 星號帶進來的東西倒進別人的 namespace。
# ---------------------------------------------------------------------------
_FEATURE_MODULES = ('core_ctrl', 'core_naming', 'core_skin', 'core_deform', 'core_anim', 'core_rig')

import sys as _sys                      # noqa: E402

from . import core as _core             # noqa: E402

_feature_objs = [_sys.modules[__name__ + '.' + _m] for _m in _FEATURE_MODULES]

# 只取「模組自己定義的」公開名（排除星號進口帶進來的 cmds／os／sys 等）。
# 先算成 dict：套件層不能多一個 def，rig/ 頂層函數數必須維持 112。
_feature_defs = {}
for _mod in _feature_objs:
    _feature_defs[_mod.__name__] = [
        _n for _n in dir(_mod)
        if not _n.startswith('__')
        and getattr(getattr(_mod, _n), '__module__', None) == _mod.__name__]

# 1. feature → core（ui 進口前，順序不可移動）
for _mod in _feature_objs:
    for _name in _feature_defs[_mod.__name__]:
        _core.__dict__.setdefault(_name, getattr(_mod, _name))

# 2. feature ↔ feature
for _src in _feature_objs:
    for _dst in _feature_objs:
        if _src is not _dst:
            for _name in _feature_defs[_src.__name__]:
                _dst.__dict__.setdefault(_name, getattr(_src, _name))

from .ui import *             # noqa: F401,F403  GUI

# ---------------------------------------------------------------------------
# 私有名字（底線開頭）
#
# `from .core import *` 不會帶出底線開頭的名字，但原 rig.py 這 6 個
# `_thVlScale*` 是模組層可直接存取的屬性（`thRigToolsFiles.rig._thVlScaleXxx`），
# 拆檔後若不放回套件層就是行為差異。這裡明確逐一綁回；
# **不列入 __all__**，所以 `from thRigToolsFiles.rig import *`（dd.py／removed_tool.py）
# 拿到的名字與拆檔前完全相同。
# ---------------------------------------------------------------------------
from .core import (_thVlScalePointInTriF, _thVlScaleLiveShapeF,  # noqa: F401
                   _thVlScaleVtxSetsF, _thVlScaleFaceDataF,
                   _thVlScaleFollicleListF, _thVlScaleReorderF)

# ---------------------------------------------------------------------------
# 相容層（第 3 段，必要，勿刪）
#
# thGetSysMessageF 是用 `func.__globals__.get(uiName)` 找 UI 的（原 rig.py:119），
# 被裝飾的函式都在 core.py，所以 core 的 namespace 必須有 ThUiMain；
# feature 模組（core_ctrl／core_naming）的方法內也直接呼叫 ThUiProgressBar，
# 它們的 globals 同樣是在 ui 進口前定型的快照，這裡一併補。
# 兩個必要項是 ThUiMain 與 ThUiProgressBar；補全部是為了以後新增 UI 類別時
# 不會再出現「log 退成 print 到 stdout、使用者看不到」這種靜默失效。
# ---------------------------------------------------------------------------
from . import ui as _ui       # noqa: E402

for _name in dir(_ui):
    if not _name.startswith('__'):
        _core.__dict__.setdefault(_name, getattr(_ui, _name))

for _mod in _feature_objs:
    for _name in dir(_ui):
        if _name.startswith('__'):
            continue
        _obj = getattr(_ui, _name)
        if not getattr(_obj, '__module__', '').startswith('thRigToolsFiles.rig.ui'):
            continue
        _mod.__dict__.setdefault(_name, _obj)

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

for _tmp in ('_sys', '_core', '_ui', '_feature_objs', '_FEATURE_MODULES',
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

# ---------------------------------------------------------------------------
# UI 專用零件不進包裝層的公開名單
#
# ThUiFieldLabel 是屬性列標籤，只有 rig/ui 內部（與 thTentacleWaveUI）會用；
# 放進 rig 的星號匯出會讓 dd／removed_tool 的公開名單各多一個名字（那兩邊的契約測試
# 把名單鎖死）。要用的話直接 `from thRigToolsFiles.rig.ui.widgets import
# ThUiFieldLabel`，跟 thTentacleWaveUI.py 一樣。
# ---------------------------------------------------------------------------
globals().pop('ThUiFieldLabel', None)

__all__ = sorted(name for name in list(globals()) if not name.startswith('_'))
