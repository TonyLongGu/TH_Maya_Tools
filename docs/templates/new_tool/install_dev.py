# -*- coding:utf-8 -*-
r"""開發期「例外」薄 wrapper 模板（thNewTool）：獨立 dev 安裝檔／dev shelf 按鈕才用。

何時才需要（例外路徑，非常態）
------------------------------
預設新工具開發**不需要本檔、也不需要建立任何安裝檔**：把核心 ``thNewTool.py`` 與 UI
``thNewToolUI.py`` 放進 ``ThRigTools/thRigToolsFiles/``，在 Maya Script Editor「File >
Open Script」開啟 UI 檔後執行整份檔案；尾端 dev run 段會呼叫共用
``ThRigTools/dev/thDevInstall.py`` 的 ``thDevRunUiF``（內部走 ``thDevRunF``），重載本工具
核心／UI、必要時初始化 UI、關舊同標題視窗並開 ``ThUiOther`` 原型窗（詳見
docs/NEW_TOOL_GUIDE.md §2）。

**例外：只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要 dev shelf 按鈕時才用**
本模板。它讓這支工具有一個可執行的獨立 dev 安裝檔（``ThRigTools/dev/install_<Name>.py``），
建立自己的 ``DEV <WINDOW_TITLE>`` shelf 按鈕，不必每次切 Script Editor。

用途與共用 helper 的關係
------------------------
本檔只是薄 wrapper，只宣告工具 id 與路徑，其餘全部交給共用
``ThRigTools/dev/thDevInstall.py`` 的 ``thDevInstallF``：

* 在目前 shelf 分頁建立／替換**這個工具自己的** dev shelf 按鈕
  （annotation 預設 ``DEV <WINDOW_TITLE>``、共用 ``icon.png``）。
* 按鈕命令每次都會從磁碟 fresh exec 同一份 helper，再呼叫 ``thDevRunF``：清掉本工具
  核心／UI 模組快取重載、關閉舊的同標題獨立視窗，再呼叫 ``thShow<Name>WindowF()`` 開
  ``ThUiOther`` 原型窗。預設 direct-run 的 ``thDevRunUiF`` 內部也走同一個 ``thDevRunF``，
  兩者共用同一套重載／初始化／關窗 helper；差別只在 ``thDevInstallF`` 會建立／替換 shelf 按鈕。
* 不動正式 ``TH RIG TOOLS`` shelf 按鈕、不改共用 ``ThRigTools/install.py``／
  ``rig/ui/main.py``，也不註冊正式主視窗分頁。

用法
----
1. 只有例外需要時才複製本檔到 ``ThRigTools/dev/install_NewTool.py``，把
   NewTool／new_tool 換成工具名（tool_id 要與核心 ``thNewTool.py`` 一致）。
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

升格後若有建這個 wrapper，刪掉它、跑上面的 uninstall，再執行正式
``ThRigTools/install.py``；只用 direct-run 則沒有 wrapper 要刪。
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
