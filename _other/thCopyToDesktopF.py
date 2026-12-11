# -*- coding:utf-8 -*-

import os
import shutil
import datetime

# ————————————————————————————————————————————————————————————————————————————————
# 複製功能

def thCopyToDesktopF(srcDir=None, excludeFolders=None, excludeFiles=None):
    """
    將 ThRigTools 資料夾複製到桌面，並排除指定的資料夾與檔案。
    複製出來的資料夾會加上後綴名 '_v21-26_年月日'。
    
    參數：
    - srcDir: str, 要複製的來源資料夾路徑，若未傳入則預設為 ThRigTools 資料夾
    - excludeFolders: list, 要排除的資料夾路徑清單 (支援相對路徑與絕對路徑)
    - excludeFiles: list, 要排除的檔案路徑清單 (支援相對路徑與絕對路徑)
    """
    # 1. 獲取路徑設定
    # 此腳本位於 _other，目標複製資料夾為同級的 ThRigTools
    scriptDir = os.path.dirname(os.path.abspath(__file__))
    if srcDir is None:
        srcDir = os.path.normpath(os.path.join(scriptDir, "..", "ThRigTools")).replace('\\', '/')
    else:
        srcDir = os.path.normpath(srcDir).replace('\\', '/')
    
    # 獲取桌面路徑
    desktopDir = os.path.join(os.path.expanduser("~"), "Desktop").replace('\\', '/')
    
    # 2. 生成帶有日期後綴的目標資料夾名稱
    dateStr = datetime.datetime.now().strftime("%Y%m%d")
    targetFolderName = f"ThRigTools_v21-26_{dateStr}"
    destDir = os.path.join(desktopDir, targetFolderName).replace('\\', '/')
    
    # 3. 處理未傳入的排除名單 (預設為空清單)
    if excludeFolders is None:
        excludeFolders = []
        
    if excludeFiles is None:
        excludeFiles = []
    
    # 4. 統一轉換為標準的斜線與絕對路徑以進行精確比對
    excludeFoldersSet = {
        os.path.normpath(os.path.abspath(f)).replace('\\', '/') for f in excludeFolders
    }
    
    excludeFilesSet = {
        os.path.normpath(os.path.abspath(f)).replace('\\', '/') for f in excludeFiles
    }
    
    print(f"來源資料夾: {srcDir}")
    print(f"目的地資料夾: {destDir}")
    print("--- 開始執行複製作業 ---")
    
    # 若目的資料夾已存在，先將其移除
    if os.path.exists(destDir):
        print(f"刪除已存在的目的地資料夾: {destDir}")
        shutil.rmtree(destDir)
    #
    copiedFilesCount = 0
    excludedFilesCount = 0
    excludedFoldersCount = 0
    
    # 遞迴走訪目錄樹
    for root, dirs, files in os.walk(srcDir):
        # 統一將 root 路徑中的斜線轉換
        root = root.replace('\\', '/')
        
        # 在原地篩選目錄，防止 os.walk 進入排除的資料夾
        i = len(dirs) - 1
        while i >= 0:
            d = dirs[i]
            fullDirPath = os.path.normpath(os.path.join(root, d)).replace('\\', '/')
            if fullDirPath in excludeFoldersSet:
                print(f"排除資料夾: {fullDirPath}")
                dirs.pop(i)
                excludedFoldersCount += 1
            i -= 1
            
        # 計算目前目的地資料夾的相對路徑
        relPath = os.path.relpath(root, srcDir).replace('\\', '/')
        if relPath == ".":
            currentDestDir = destDir
        else:
            currentDestDir = os.path.join(destDir, relPath).replace('\\', '/')
            
        # 複製檔案
        for file in files:
            fullFilePath = os.path.normpath(os.path.join(root, file)).replace('\\', '/')
            if fullFilePath in excludeFilesSet:
                print(f"排除檔案: {fullFilePath}")
                excludedFilesCount += 1
                continue
                
            # 確保目的地資料夾已建立
            if not os.path.exists(currentDestDir):
                os.makedirs(currentDestDir)
            destFilePath = os.path.join(currentDestDir, file).replace('\\', '/')
            shutil.copy2(fullFilePath, destFilePath)
            copiedFilesCount += 1
    #
    print("--- 複製作業完成 ---")
    print(f"已複製檔案數: {copiedFilesCount}")
    print(f"已排除資料夾數: {excludedFoldersCount}")
    print(f"已排除檔案數: {excludedFilesCount}")
    print(f"輸出目標路徑: {destDir}")

# ————————————————————————————————————————————————————————————————————————————————
if __name__ == "__main__":
    # 此腳本位於 _other，目標複製資料夾為同級的 ThRigTools
    scriptDir = os.path.dirname(os.path.abspath(__file__))
    srcDir = os.path.normpath(os.path.join(scriptDir, "..", "ThRigTools")).replace('\\', '/')
    
    # 定義排除資料夾清單
    excludeFoldersList = [
        os.path.join(scriptDir),
        # dd 已是套件（thRigToolsFiles/dd/）：付費工具，整個資料夾排除。
        # 以前排的是 dd.py 單檔；變成資料夾後若只排檔案，免費版會夾帶部分付費碼。
        os.path.join(srcDir, "thRigToolsFiles", "dd"),
        # removed_tool 同樣已套件化（thRigToolsFiles/removed_tool/）：一樣整個資料夾排除，
        # 只排 removed_tool.py 的話免費版會夾帶 namespace／bake／ui 等付費模組。
        os.path.join(srcDir, "thRigToolsFiles", "removed_tool"),
    ]
    
    # 定義排除檔案清單
    excludeFilesList = [
        os.path.join(srcDir, "install_REMOVED_TOOL.py"),
        os.path.join(srcDir, "install_DD.py"),
    ]
    
    # 執行複製功能並傳入排除名單
    thCopyToDesktopF(srcDir=srcDir, excludeFolders=excludeFoldersList, excludeFiles=excludeFilesList)
