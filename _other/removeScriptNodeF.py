import os
import shutil
import tempfile


def removeScriptNodeF(filePath, backupPath=None):
    """
    若 .ma 檔案中包含自動化 scriptNode：
    1. 在同路徑建立 removeScriptNode_backup 資料夾
    2. 將原檔複製到該資料夾
    3. 移除原檔中的 scriptNode 並存檔

    Args:
        filePath  (str): 目標 .ma 檔案路徑
        backupPath(str): 備份資料夾路徑（可選，預設與原檔同目錄）

    Returns:
        dict: {'time': [minFrame, maxFrame]} 或 {'time': None}
    """
    data = {'time': None}

    # 檢查副檔名與檔案是否存在
    if not filePath.lower().endswith(".ma") or not os.path.isfile(filePath):
        print(f"[跳過] 非 .ma 檔案或路徑不存在: {filePath}")
        return data

    # 1. 預讀檔案，判斷是否需要修改
    needsFix = False
    fileLines = []
    try:
        with open(filePath, "r", encoding="utf-8", errors="ignore") as fIn:
            fileLines = fIn.readlines()
        for line in fileLines:
            if "createNode script" in line:
                needsFix = True
                break
        if not needsFix:
            print(f"[乾淨] 無 scriptNode，略過: {filePath}")
            return data
    except Exception as e:
        print(f"[讀取錯誤] {e}")
        return data

    # 2. 備份原檔
    fileDir  = os.path.dirname(filePath)
    fileName = os.path.basename(filePath)
    backupDir = os.path.join(backupPath or fileDir, "removeScriptNode_backup")

    if not os.path.exists(backupDir):
        os.makedirs(backupDir)

    backupFilePath = os.path.join(backupDir, fileName)
    if not os.path.exists(backupFilePath):
        shutil.copy2(filePath, backupFilePath)
        print(f"[備份] {backupFilePath}")

    # 3. 過濾 scriptNode 內容
    safeLines = []
    skipMode  = False

    for line in fileLines:
        # 抓取時間軸資訊
        if "playbackOptions" in line and "-min" in line and "-max" in line:
            tokens = line.split()
            try:
                minVal = float(tokens[tokens.index("-min") + 1])
                maxVal = float(tokens[tokens.index("-max") + 1])
                data['time'] = [int(minVal), int(maxVal)]
            except (ValueError, IndexError):
                pass

        # 偵測 scriptNode 開始，進入略過模式
        if "createNode script" in line:
            skipMode = True
            continue

        if not skipMode:
            safeLines.append(line)

        # 偵測 scriptNode 結束（分號結尾且非續行符）
        if skipMode and ";" in line and not line.rstrip().endswith("\\"):
            skipMode = False

    # 4. 安全寫回原檔
    try:
        tempFd, tempPath = tempfile.mkstemp(dir=fileDir, text=True)
        with os.fdopen(tempFd, 'w', encoding="utf-8") as fOut:
            fOut.writelines(safeLines)
        os.remove(filePath)
        shutil.move(tempPath, filePath)
        print(f"[完成] scriptNode 已清除: {filePath}")
    except Exception as e:
        print(f"[寫入錯誤] {e}")
        if 'tempPath' in locals() and os.path.exists(tempPath):
            os.remove(tempPath)

    return data


def cleanFolder(folderPath, backupPath=None, recursive=False):
    """
    掃描資料夾內所有 .ma 檔案並清除 scriptNode。

    Args:
        folderPath (str) : 目標資料夾路徑
        backupPath (str) : 備份根目錄（可選）
        recursive  (bool): 是否遞迴掃描子資料夾
    """
    if not os.path.isdir(folderPath):
        print(f"[錯誤] 資料夾不存在: {folderPath}")
        return

    if recursive:
        maFiles = []
        for root, _, files in os.walk(folderPath):
            for f in files:
                if f.lower().endswith(".ma"):
                    maFiles.append(os.path.join(root, f))
    else:
        maFiles = [
            os.path.join(folderPath, f)
            for f in os.listdir(folderPath)
            if f.lower().endswith(".ma")
        ]

    if not maFiles:
        print("[無檔案] 找不到任何 .ma 檔案")
        return

    print(f"[掃描] 共找到 {len(maFiles)} 個 .ma 檔案")
    for path in maFiles:
        removeScriptNodeF(path, backupPath)


# ── 執行區域 ──────────────────────────────────────────────
if __name__ == "__main__":

    # 單一檔案清除
    # removeScriptNodeF(r"C:/your/scene.ma")

    # 整個資料夾清除（recursive=True 可掃子資料夾）
    # cleanFolder(r"C:/your/scenes_folder", recursive=True)

    # 範例測試
    target = r"D:\example_project\REMOVED_TOOL\removed_tool_tool_test\Anim/__EP04_SH174_Ani_v02.ma"
    result = removeScriptNodeF(target)
    print(f"時間軸資訊: {result['time']}")
