# -*- coding:utf-8 -*-
"""開發期工具目錄：共用 dev runner／shelf installer（thDevInstall）與各工具的薄 wrapper。

開發期薄 wrapper（``install_<Name>.py``）只宣告 tool_id 並呼叫
``dev.thDevInstall.thDevInstallF``；UI 檔尾端 dev 段呼叫同一個 helper 的
``thDevRunUiF``（重載本工具核心／UI、必要時初始化 UI、關舊同視窗再開原型窗）。
正式安裝仍只走 ``ThRigTools/install.py``。
"""
