import subprocess
import os
import sys


class ThQtTranslationManager:
    """用來管理與自動化 Qt 翻譯檔 (.ts 與 .qm) 的工具類別"""

    def __init__(self, pythonFilePath, tsFilePath):
        # 儲存要掃描的 Python 程式碼路徑 (例如: main.py)
        self.pythonFilePath = pythonFilePath
        # 儲存要產生/更新的 .ts 翻譯檔路徑 (例如: en.ts)
        self.tsFilePath = tsFilePath

    def updateTsFileF(self, removeObsolete=True):
        """
        掃描 Python 程式碼，找出所有需要翻譯的字串 (例如 tr("...") )，
        並更新到 .ts 檔案中。
        """
        # 1. 動態取得當前 Python 環境(虛擬環境)底下的 pyside6-lupdate 執行檔路徑
        # sys.executable 是當前執行的 python.exe 的路徑，我們取它的資料夾目錄
        lupdatePath = os.path.join(os.path.dirname(sys.executable), "pyside6-lupdate")
        # 如果作業系統是 Windows ('nt')，就補上 .exe 副檔名
        if os.name == 'nt':
            lupdatePath += ".exe"
        # commandList 是我們最後要丟給系統終端機執行的指令列表
        commandList = [lupdatePath]
        # 2. 如果 removeObsolete 為 True，就加上 -no-obsolete 參數。
        # 這個參數的作用是：當你程式碼中刪除了某些字串，更新 .ts 時也會一併把那些沒用到的舊翻譯刪除，保持檔案乾淨。
        if removeObsolete:
            commandList.append("-no-obsolete")
        # 3. 把要掃描的 python 檔案與輸出的 .ts 檔案路徑加進指令中
        commandList.extend([self.pythonFilePath, "-ts", self.tsFilePath])
        try:
            # 4. 使用 subprocess.run 在背景執行這串指令
            # capture_output=True: 捕捉終端機的輸出文字 (stdout)
            # check=True: 如果指令執行失敗，會自動拋出 CalledProcessError 錯誤
            resultObject = subprocess.run(commandList, capture_output=True, text=True, check=True)
            print(f"TS 更新成功:\n{resultObject.stdout}")
        except subprocess.CalledProcessError as errorObject:
            # 如果發生錯誤，印出系統回傳的錯誤訊息 (stderr)
            print(f"更新失敗: {errorObject.stderr}")

    def releaseQmFileF(self):
        """
        將人工翻譯好的 .ts 檔案，打包編譯成程式讀取速度更快的二進制 .qm 檔案。
        """
        # 1. 把 .ts 檔案路徑替換成 .qm，作為輸出的目標路徑
        qmFilePath = self.tsFilePath.replace(".ts", ".qm")
        # 2. 同樣動態取得 pyside6-lrelease 執行檔的路徑
        lreleasePath = os.path.join(os.path.dirname(sys.executable), "pyside6-lrelease")
        if os.name == 'nt':
            lreleasePath += ".exe"
        # 3. 組合發布指令
        # 組合起來類似於: pyside6-lrelease.exe files/language/en.ts -qm files/language/en.qm
        commandList = [lreleasePath, self.tsFilePath, "-qm", qmFilePath]
        try:
            # 4. 執行打包指令
            subprocess.run(commandList, check=True)
            print(f"QM 發布成功: {qmFilePath}")
        except subprocess.CalledProcessError as errorObject:
            print(f"發布失敗: {errorObject}")


if __name__ == "__main__":
    # 獲取當前這支腳本所在資料夾 (_other)
    currentDir = os.path.dirname(os.path.abspath(__file__))
    # 由腳本位置往上推算，不寫死磁碟路徑
    # 注意：rig.py 已於 2026-11-09 拆成 rig/ 套件，所以掃描目標改成整個套件資料夾
    tsFilePath = os.path.normpath(os.path.join(
        currentDir, "..", "ThRigTools", "thRigToolsFiles", "files", "languages", "en.ts"))
    mainPyPath = os.path.normpath(os.path.join(
        currentDir, "..", "ThRigTools", "thRigToolsFiles", "rig"))
    managerInstance = ThQtTranslationManager(mainPyPath, tsFilePath)
    managerInstance.updateTsFileF(removeObsolete=True)
    #managerInstance.releaseQmFileF()