# 動工規則（WORKFLOW）

> 給所有在這個專案工作的 AI bot 與人。三段，沒有例外。
> 本檔只是入口與常數；需要細節時才讀完整版，不要每次動工都整份載入。
> **新增工具**：先讀 [docs/NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md)（流程、檔案結構、硬規則與模板）
> 與 [docs/UI_STYLE.md](UI_STYLE.md)（版型、色彩、i18n 與檢查表）。新工具預設 direct-run、
> 不需要安裝檔也不新增安裝檔：開發期只加核心與 UI 檔，在 Maya Script Editor 用 `File > Open Script` 開啟
> UI 檔後於 Python 分頁按 `Ctrl+Enter`／Execute 執行整份檔案，尾端 dev run 段呼叫共用
> `ThRigTools/dev/thDevInstall.py`（`thDevRunUiF`→`thDevRunF`）重載本工具核心／UI、必要時
> 初始化 UI、關舊同標題 `ThUiOther` 視窗並開原型窗；不改 `main.py`／共用 `install.py`。
> 確認完成升格才註冊正式分頁與 `install.py`，並由正式 `install.py` 重建 `TH RIG TOOLS` shelf。
> 例外：只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要自己的 dev shelf 按鈕
> （`DEV <WINDOW_TITLE>`）時，才用薄 wrapper `docs/templates/new_tool/install_dev.py` →
> `ThRigTools/dev/install_<Name>.py` 呼叫共用 `ThRigTools/dev/thDevInstall.py`（與 `thDevRunF`
> 共用 helper），升格前刪 wrapper 並用 `thDevUninstallF` 移除 dev shelf 按鈕。

## 0. 環境常數與 Maya 版本

> 2026-12-02 改為「偵測優先」：不再把安裝路徑寫死在文件或腳本裡。**本節是唯一一份**，其他文件要提版本或路徑時引用本節。

- **唯一真相來源**：`python docs\tools\maya_env.py --check`（純 Python，不需要 Maya 本體）。它同時回報 `can_run_l3` 與解析來源。
- **版本決策順序**（第一個成立為準，有值就不再往下問）：
  1. 工單或交付裡明寫的版號（相容性驗證用）
  2. 環境變數 `MAYAPY`（要 `maya.exe` 時看 `MAYA_EXE`）
  3. repo 根的 `.maya-version`（單行版號，例如 `2027`；**不進版控**，一機一份）
  4. 這台只裝了一個 Maya → 就用它
  5. 裝了多個又沒指定 → `maya_env.py` 以 exit 2 停下並列出可選版本，**由人決定一次**，決定後跑 `--pin <版號>` 寫進 `.maya-version`
- **不要每次動工前問版本**：`.maya-version` 就是常駐答案，要換版本才改它。只有「多版本且沒 pin」那一次會問，問完就固定下來。
- **支援版本**：2024／2026／2027 皆可；L3 的 manifest 會記錄實際跑的版本。跨版本相容性驗證須在交付寫明用哪一版、為什麼。
- **沒有 Maya 的機器**（例如目前的開發機）：`maya_env.py` 回 exit 3，L3 腳本印 `NOT RUN` 並回 exit 3。**NOT RUN 不是 FAIL**：不得寫成通過、不得偽造證據；交付要明寫「L3 未執行（本機無 Maya）」。

## 1. 交付關卡（依改動大小分三級）

任何交付都要過第 ① 關；②③ 依改動類型往上加。

### ① 機械檢查（永遠要做，執行者自己跑）

- 測試全過：L3 12 張、`tests/` 單元測試；**兩者都需要 Maya**——本機沒有 Maya 時標 `NOT RUN`（見 §0），不得算通過
- 版本由 `docs\tools\maya_env.py` 決定（見 §0），不要在指令裡寫死 mayapy 路徑
- CI 語法檢查最低 **Python 3.10**（matrix 3.10／3.11；`compileall` 範圍：`ThRigTools`、`_other`、`docs`）：不可以用 3.11+ 才有的語法或 PEP 701-only f-string 寫法（例如內層字串與外層同引號、運算式內註解／反斜線）；本機可先跑 `python docs/tools/repo_guard.py`
- `dir()`／`__all__`／函式簽章不變
- diff 範圍合理：沒動到無關檔案
- 改到的 `.py` 檔，在 `mayapy docs/tools/scan_names.py ThRigTools --csv <存到 .smoke-evidence>` 的 `broken` 為 0；存量不清，只清你碰過的檔
- 把指令與**實際輸出**貼進交付，不是「應該可以」

> 這一關不需要 AI 判斷，錯了就是錯了。它比任何人讀一遍都可靠。

### ② 自我審查（執行者交付前自己過）

- 拿工單的「完成條件」逐條自問：這一條我證明得了嗎？
- 只抓明顯漏項；抓不到「意圖落差」，那是 ③ 的工作
- 不通過就不要送出，先補完

### ③ 獨立驗收（`MAYA-驗收者`）

- 只在需要時啟動：動到既有行為、重構、跨模組、要給人用的版本
- 它看的是**原始工單 + 交付內容**，不是執行者的解釋
- 只有它能說「通過」

### 分級對照

| 改動類型 | 走哪幾關 |
|---|---|
| 單檔小修、行為不變（文件、註解、字串） | ① + ② |
| 新功能、動到 UI、動到單一子系統 | ① + ② + ③ |
| 重構、動既有行為、跨模組 | ① + ② + ③ + 使用者最終確認 |

### 為什麼不取消 ③

自我審查看到的是執行者消化後的版本，不是原始工單。標準客觀時它有用；標準模糊時它會退化成「我覺得應該可以」。

**誰有權說通過，不能交給做的人。**

## 2. 邊界

- 證據（腳本、log、CSV、截圖）放 `.smoke-evidence/<主題>_<日期>/`，同樣不進 repo；交付裡寫路徑就好
- commit 訊息：`type(範圍): 說明`，功能性變更加版本號（例：`feat(ui): 觸手波動 1.4.0 烘焙相位`）

## 3. 物件身分（重名場景）

> 一個場景可以有兩顆同名節點，Maya 不會報錯：`ls()[0]`、`objExists`、`connectAttr` 會安靜地挑錯顆。實測數據見 `.smoke-evidence/dupname_20261115/`。

節點只有兩種狀態：**未解析**（使用者輸入、字串拼出來的、從別處拿回來的短名）與**已解析**（完整 `|A|B|C` 或 uuid）。`cmds.*` 只接受已解析的。

- **取節點**：`cmds.ls(name, long=True)`，剛好 1 筆才往下走；0 或 ≥2 筆就 raise，訊息帶候選清單。這是最省事的一支 resolver，各模組共用同一種寫法。
- **傳遞**：用那條長路徑一路傳下去。`listRelatives`／`listConnections` 帶 `fullPath=True`，`duplicate` 的結果先轉長路徑再用。
- **記身分**（跨改名、換父、換 namespace）：存 uuid，取回 `cmds.ls(uuid, long=True)`；uuid 只交給 `cmds.ls()`。
- **看全域**（namespace 下）：`ls('*:ctrl', long=True)` 或 `recursive=True`，短名只看得到 root 那一顆。
- **歧義當錯誤**：`More than one object matches name` 往上拋或轉成「找到 N 顆同名：…」；`getAttr` 回 list 就是歧義。

