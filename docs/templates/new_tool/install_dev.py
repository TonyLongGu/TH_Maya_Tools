# -*- coding:utf-8 -*-
r"""開發期薄 wrapper 模板（thNewTool）：建立／更新 dev shelf 按鈕並開 ThUiOther 原型窗。

用途
----
只宣告工具 id，其餘交給共用 helper ``ThRigTools/dev/thDevInstall.py``：

* 在目前 shelf 分頁建立／替換**這個工具自己的** dev shelf 按鈕
  （annotation 預設 ``DEV <WINDOW_TITLE>``、共用 ``icon.png``）。
* 按鈕每次都會從磁碟 fresh exec helper、清掉本工具核心／UI 模組快取重載、
  關閉舊的同標題獨立視窗，再呼叫 ``thShow<Name>WindowF()`` 開 ``ThUiOther`` 原型窗。
* 不動正式 ``TH RIG TOOLS`` shelf 按鈕、不改共用 ``ThRigTools/install.py``／
  ``rig/ui/main.py``，也不註冊正式主視窗分頁。

用法
----
1. 複製本檔到 ``ThRigTools/dev/install_NewTool.py``，把 NewTool／new_tool 換成
   工具名（tool_id 要與核心 ``thNewTool.py`` 一致）。
2. 在 Maya Script Editor 執行（沒有 ``__file__`` 時 cwd 需在 ``ThRigTools/dev``）::

       p = r"<repo>\ThRigTools\dev\install_NewTool.py"
       exec(open(p, encoding="utf-8").read(), {"__file__": p})

   執行後 shelf 會出現 ``DEV New Tool`` 按鈕並開啟原型窗；之後改程式只要按按鈕
   就會載到最新版。
3. 移除 dev shelf 按鈕與舊視窗（升格時或不想用時都可跑）::

       import sys
       sys.path.insert(0, r"<repo>\ThRigTools")
       from dev.thDevInstall import thDevUninstallF
       thDevUninstallF("thNewTool")

升格後刪掉這個 wrapper、跑上面的 uninstall，再執行正式 ``ThRigTools/install.py``。
開發時不想用 shelf 按鈕，也可在 Maya Script Editor 開啟 UI 檔後直接執行整份檔案；
UI 檔尾端的 dev run 段呼叫同一個共用 helper（``thDevRunUiF``），不重載整個 rig、
不重啟 ``ThUiMain``（詳見 docs/NEW_TOOL_GUIDE.md §2）。
"""

import os
import sys

_WRAPPER_FILE = globals().get('__file__')
if not _WRAPPER_FILE:
    _WRAPPER_FILE = os.path.join(os.getcwd(), 'install_NewTool.py')
_DEV_DIR = os.path.dirname(os.path.abspath(_WRAPPER_FILE))
_TOOLS_DIR = os.path.dirname(_DEV_DIR)
if not os.path.isdir(os.path.join(_TOOLS_DIR, 'thRigToolsFiles')):
    raise IOError(
        'Cannot find thRigToolsFiles under %s; execute with {"__file__": path} '
        'or keep cwd inside ThRigTools/dev' % _TOOLS_DIR.replace('\\', '/'))
if _TOOLS_DIR in sys.path:
    sys.path.remove(_TOOLS_DIR)
sys.path.insert(0, _TOOLS_DIR)

from dev.thDevInstall import thDevInstallF

thDevInstallF('thNewTool')
