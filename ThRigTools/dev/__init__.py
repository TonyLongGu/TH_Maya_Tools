# -*- coding:utf-8 -*-
"""開發期工具目錄：共用 dev shelf installer（thDevInstall）與各工具的薄 wrapper。

開發期薄 wrapper（``install_<Name>.py``）只宣告 tool_id 並呼叫
``dev.thDevInstall.thDevInstallF``；正式安裝仍只走 ``ThRigTools/install.py``。
"""
