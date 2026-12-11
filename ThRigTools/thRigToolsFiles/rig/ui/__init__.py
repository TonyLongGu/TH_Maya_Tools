# -*- coding:utf-8 -*-
"""rig.ui —— 原 rig.py 的 GUI 兩段（「GUI (通用性)」＋「GUI (選擇性)」）。

載入順序（基底類別在 import 時就要解析，所以順序不能亂）：
  widgets → toolboxes_1..6 → main → progress

widgets 提供 ThUiToolBox／ThUiModifyClassData 等基底；toolboxes 只 import widgets。
方法內的跨檔引用在呼叫時才解析，由檔案末尾的注入迴圈補齊。
"""
from .widgets import *        # noqa: F401,F403
from .toolboxes_1 import *    # noqa: F401,F403
from .toolboxes_2 import *    # noqa: F401,F403
from .toolboxes_3 import *    # noqa: F401,F403
from .toolboxes_4 import *    # noqa: F401,F403
from .toolboxes_5 import *    # noqa: F401,F403
from .toolboxes_6 import *    # noqa: F401,F403
from .main import *           # noqa: F401,F403
from .progress import *       # noqa: F401,F403

# ---------------------------------------------------------------------------
# 讓每個 UI 子模組都看得到彼此的名字（方法內的跨檔引用靠這一步）。
# 類別本體層級的引用已由上面的 import 順序滿足；本迴圈只做 setdefault，不覆蓋。
# 原 rig.py 的 GUI 段有 0 處類別本體層級跨檔引用，所以這段在 import 期不會被用到。
# ---------------------------------------------------------------------------
from . import widgets, main, progress  # noqa: F401
from . import (toolboxes_1, toolboxes_2, toolboxes_3,
               toolboxes_4, toolboxes_5, toolboxes_6)  # noqa: F401

_ui_modules = (widgets, toolboxes_1, toolboxes_2, toolboxes_3,
               toolboxes_4, toolboxes_5, toolboxes_6, main, progress)

for _m in _ui_modules:
    for _other in _ui_modules:
        if _other is _m:
            continue
        for _k, _v in vars(_other).items():
            if not _k.startswith('__'):
                _m.__dict__.setdefault(_k, _v)

for _n in ('_m', '_other', '_k', '_v', '_ui_modules'):
    globals().pop(_n, None)
del _n

# 子模組名稱不列入對外命名空間（原 rig.py 沒有這些名字），
# 只影響 star-import 的內容；`import thRigToolsFiles.rig.ui.widgets` 照常可用。
for _mod_name in ('widgets', 'main', 'progress',
                  'toolboxes_1', 'toolboxes_2', 'toolboxes_3',
                  'toolboxes_4', 'toolboxes_5', 'toolboxes_6'):
    globals().pop(_mod_name, None)
del _mod_name

__all__ = sorted(name for name in list(globals()) if not name.startswith('_'))
