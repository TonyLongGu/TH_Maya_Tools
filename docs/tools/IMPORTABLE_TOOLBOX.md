# 可 import 工具索引（無 UI）

這裡列出「不經 UI、直接 import 就能用」的現成工具。開工前先看這張表，
就知道專案裡已經有什麼可以直接叫，不必翻 `rig/` 的 3 萬行。

| 工具 | 模組 | 進入點 | 一行說明 | 文件 |
|---|---|---|---|---|
| 觸手跟隨自檢 | `docs\tools\thTentacleSpring_selfcheck.py` | `thSelfCheckF()`／`thDemoF()` | 自己驗安裝狀態、驅動來源判定、逐節 key 與最大旋轉；demo 會加示範旋轉並烘焙到動畫層 | [thTentacleSpring.md](thTentacleSpring.md) |
| Maya 埠健檢／修復 | `docs\tools\maya_port_health.py`／`maya_port_repair.py` | `thHealthF()`／`thRepairPortF()` | 用「寫 token 檔」判斷埠是否真的在執行；卡死時同名 close→open，不必重開 Maya | [maya_command_port.md](maya_command_port.md) |
| FK 控制器鏈選取 | `thRigToolsFiles.fk_select` | `thSelectFkChainF()`／`thGetFkChainF()` | 選兩顆 FK 控制器，沿層級往頭或往尾全選同一條鏈 | [fk_select.md](fk_select.md) |
| 觸手波動 | `thRigToolsFiles.thTentacleWave` | `thAddTentacleWaveF()`／`thRemoveTentacleWaveF()` | 在 FK 鏈上掛正弦表達式做觸手起伏；吃控制器清單，可自動在控制器上方建群組 | [thTentacleWave.md](thTentacleWave.md) |
| 觸手跟隨模擬 | `thRigToolsFiles.thTentacleSpring` | `thAddTentacleSpringF()`／`thBakeTentacleSpringF()`／`thRemoveTentacleSpringF()` | 所選即鏈（依選取順序）＋驅動源自動判定：上層有動作就 N 節全寫、只有第 1 節有動作就寫後 N-1 節，預設不烘焙，可一鍵烤成 key 或獨立動畫層 | [thTentacleSpring.md](thTentacleSpring.md) |
| 時間／影格換算 | `thRigToolsFiles.thTimeFrameConvert` | `thTimeToFrameF()`／`thTimeToFrameResultF()`／`thFrameToTimeF()` | 時間（時:分:秒:影格）與總影格數互換；純計算回傳可測 dict（status／text／parts／message），不輸出 stdout | [time_frame_convert.md](time_frame_convert.md) |

## 有 UI 的工具

| 工具 | UI 模組 | 獨立視窗 | 併進主工具列 | 文件 |
|---|---|---|---|---|
| 觸手波動 | `thRigToolsFiles.thTentacleWaveUI` | `thShowTentacleWaveWindowF()` | `ThUiToolBoxTentacleWave(layout, False)`（主工具「動畫」分頁，Dynamics outliner 之後、平滑動畫曲線之前） | [thTentacleWaveUI.md](thTentacleWaveUI.md) |
| 觸手跟隨模擬 | `thRigToolsFiles.thTentacleSpringUI` | `thShowTentacleSpringWindowF()` | `ThUiToolBoxTentacleSpring(layout, False)`（主工具「動畫」分頁，與 Wave 相鄰） | [thTentacleSpring.md](thTentacleSpring.md) |
| 髮片轉曲線 | `thRigToolsFiles.thHairCard2CurveUI` | `thShowHairCard2CurveWindowF()` | `ThUiToolBoxHairCard2Curve(layout, False)`（主工具「通用」分頁） | [thHairCard2Curve.md](thHairCard2Curve.md) |
| CV 點平滑 | `thRigToolsFiles.thCurveCVSmoothUI` | `thShowCurveCVSmoothWindowF()` | `ThUiToolBoxCurveCVSmooth(layout, False)`（主工具「通用」分頁，與髮片轉曲線相鄰） | [thCurveCVSmooth.md](thCurveCVSmooth.md) |
| XGen 曲線一鍵校正 | `thRigToolsFiles.thXGenGuideFixUI` | `thShowXGenGuideFixWindowF()` | `ThUiToolBoxXGenGuideFix(layout, False)`（主工具「通用」分頁，與 CV 點平滑相鄰；支援多選曲線批次） | [thXGenGuideFix.md](thXGenGuideFix.md) |
| 時間／影格換算 | `thRigToolsFiles.thTimeFrameConvertUI` | `thShowTimeFrameConvertWindowF()` | `ThUiToolBoxTimeFrameConvert(layout, True)`（主工具「動畫」分頁，對位並 KEY 之後、Solver display 之前） | [time_frame_convert.md](time_frame_convert.md) |

UI 模組是唯一允許 import `rig` 的例外（它要用 `ThUiOther`／`ThUiToolBox`）；
工具本體 `thTentacleWave.py`／`thTentacleSpring.py`／`thHairCard2Curve.py`／`thCurveCVSmooth.py`／`thXGenGuideFix.py`／`thTimeFrameConvert.py`
仍然只依賴 maya、標準庫、`i18n.tr` 與非 UI 共用套件 `thRigToolsFiles.shared`。

六支工具都由主工具 `install.py` 的 shelf 按鈕直接載入（包含在 `ThUiMain` 的
「通用」／「動畫」分頁，右上角 `+` 仍可另開小視窗）；六支 UI 仍可用
`thShowTentacleWaveWindowF()`／`thShowTentacleSpringWindowF()`／
`thShowHairCard2CurveWindowF()`／`thShowCurveCVSmoothWindowF()`／
`thShowXGenGuideFixWindowF()`／`thShowTimeFrameConvertWindowF()` 開各自的獨立視窗。
`install.py` 按主按鈕時會一併清掉 `thRigToolsFiles.rig*` 與這六支工具的 UI／核心模組快取
（含父套件屬性）並關閉舊獨立視窗，所以改過程式、UI Size 或語系後按主按鈕就是最新版。

**開發中、尚未升格進 `ThUiMain` 的新工具**預設走 direct-run，**不需要安裝檔**，也不必先改
`main.py`／共用 `install.py`：直接把核心 `th<Name>.py` 與 UI `th<Name>UI.py` 放進
`ThRigTools/thRigToolsFiles/`，在 Maya Script Editor 選 `File > Open Script` 開啟 UI 檔，
於 Python 分頁按 `Ctrl+Enter`／按 Execute 執行整份檔案；尾端 dev run 段會呼叫共用
`ThRigTools/dev/thDevInstall.py` 的 `thDevRunUiF`（內部 `thDevRunF`），從磁碟重載最新核心／UI、
必要時初始化 UI、關舊同標題獨立視窗並開 `ThUiOther` 原型窗，不影響正式 `TH RIG TOOLS`
按鈕或其他工具。確認通過後才升格：在 `main.py`／`install.py` 註冊、補正式測試，最後由
正式 `install.py` 重建 shelf（流程見 `NEW_TOOL_GUIDE.md` §2–§4）。

**例外**：只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要自己的 dev shelf 按鈕時，
才複製 `docs/templates/new_tool/install_dev.py` 到 `ThRigTools/dev/install_<Name>.py`（薄 wrapper，
只宣告 `thDevInstallF('<tool_id>')`）；執行後共用 `ThRigTools/dev/thDevInstall.py` 會在目前
shelf 建立 `DEV <WINDOW_TITLE>` 按鈕，按鈕每次 fresh exec 同一 helper 呼叫 `thDevRunF`。
移除時在 Maya 執行 `thDevUninstallF('<tool_id>')`；升格前若有建 wrapper 要刪除，正式安裝
仍只走 `install.py`。

## 載入方式（共通）

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.fk_select as fk      # 換成上表的模組
```

同一個 Maya session 內改過檔案要 `importlib.reload(模組)`。

主工具安裝檔 `install.py` **可以重複執行**：會先刪掉主工具的舊 shelf 按鈕再加，不會疊，
並立刻執行同一套重新載入流程（關舊視窗、清翻譯與五支內建工具的核心／UI 模組快取含父套件屬性、
從磁碟重載最新程式、開新的主工具與 logo 視窗），所以拖一次 `install.py`（或 Script Editor 執行）
就等於更新按鈕＋重載＋開新視窗，不必再按第二次。
之後只改 repo 內容時，直接再拖一次 `install.py` 或按 shelf 上的 `TH RIG TOOLS` 按鈕都能載到最新版；
shelf 按鈕命令每次都會從磁碟新鮮讀取 `install.py` 的重新載入流程，不依賴 `sys.modules` 裡的舊快取。
重新載入會在 Script Editor 印出「已載入 <檔案>（mtime <時間>）」，可據此確認是不是最新。
場景內已安裝的工具資料不會自動升級——介面狀態列會顯示版本不符，按「安裝 / 更新」即可（參數沿用）。

## 新增工具的規矩

完整流程、檔案結構（核心腳本＋UI 檔＋共用 `install.py` 註冊＋`main.py` 一行整合）、
可複製骨架與交付關卡見 **[docs/NEW_TOOL_GUIDE.md](../NEW_TOOL_GUIDE.md)**；
模板在 `docs/templates/new_tool/`，靜態檢查用 `python docs/tools/new_tool_check.py th<Name>`。
下面是無 UI 核心工具的最小要求：

1. 程式放 `ThRigTools\thRigToolsFiles\th<Name>.py`，單檔、可獨立 import、
   不 import `rig`（避免把整個 UI 一起拉起來），只依賴 maya、`i18n.tr` 與非 UI
   共用套件 `thRigToolsFiles.shared`（共用 helper 從這裡取，不要複製進工具）。
2. 模組開頭寫「用途／用法／不做的事」，有 `__version__` 與 `__all__`（只列公開介面）。
3. 字串走三語語意 key catalog（`<tool>.core.*`），不硬寫中文、不用 `%s`／`.format()`。
4. 開發用的測試資料產生器另外一支 `<名稱>_cases.py`，不要混進公開模組。
5. 測試放 `ThRigTools\tests\test_<名稱>.py`，由 `run_tests.py` 自動收。
6. 說明放 `docs\tools\<名稱>.md`，並回到本表加一列。
7. 要接 UI 或改安裝腳本前先照 `docs/NEW_TOOL_GUIDE.md` 做獨立 `ThUiOther` 原型（預設
   direct-run：在 Maya Script Editor 開啟 UI 檔執行整份檔案，不需要安裝檔），不改
   `main.py`／共用 `install.py`，也不在 `ThRigTools` 根目錄新增 `install_<tool>.py`。只有
   例外要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要 shelf 按鈕時，才可在
   `ThRigTools/dev/install_<Name>.py` 放薄 wrapper（模板 `docs/templates/new_tool/install_dev.py`，
   呼叫共用 `thDevInstall.py` 建自己的 `DEV ...` 按鈕、只開原型窗）。經使用者同意升格後才
   註冊 `main.py` 與共用 `install.py`、加正式測試；若建過 dev wrapper 要刪除並用
   `thDevUninstallF` 移除 dev shelf 按鈕，最後由正式 `install.py` 重建 `TH RIG TOOLS` shelf。



