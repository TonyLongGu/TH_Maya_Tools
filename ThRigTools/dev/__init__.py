# -*- coding:utf-8 -*-
"""開發期工具目錄：共用 dev runner／shelf installer（thDevInstall）。

預設新工具走 direct-run：UI 檔檔頭短 bootstrap 呼叫
``dev.thDevInstall.thDevPrepareDirectRunF`` 共用定位 repo／插入 sys.path，尾端 dev run
段呼叫 ``dev.thDevInstall.thDevRunUiF``（內部 ``thDevRunF``）重載本工具核心／UI、
必要時初始化 UI、關舊同視窗再開原型窗，不需要安裝檔。薄 wrapper ``install_<Name>.py`` 是例外路徑：只有要把個別 UI 做成
獨立安裝檔分享給別人，或需要自己的 dev shelf 按鈕時，才宣告 tool_id 並呼叫
``dev.thDevInstall.thDevInstallF``；它與 ``thDevRunF`` 共用同一 helper，移除 dev 按鈕用
``dev.thDevInstall.thDevUninstallF``。正式安裝仍只走 ``ThRigTools/install.py``。
"""
