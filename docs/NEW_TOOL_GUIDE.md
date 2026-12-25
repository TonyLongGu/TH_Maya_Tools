# 新工具開發指南

本頁定義核心、原型與正式整合流程。版面、三語與視覺驗收依 [docs/UI_STYLE.md](UI_STYLE.md)，測試指令和交付分級依 [docs/WORKFLOW.md](WORKFLOW.md)。

## 1. 選擇工具形態

| 情境 | 做法 |
| --- | --- |
| 有參數、清單或持續互動的工具 | 核心 `th<Name>.py` 和 UI `th<Name>UI.py` 分放在 `ThRigTools/thRigToolsFiles/`，先用獨立視窗驗證，再整合進主工具列。 |
| 單一無介面操作 | 只做可 import 的核心。如果既有選單適合，可在確認後加一個 action，於執行時匯入核心。Polygon 非流形頂點是現有例子。 |
| 純計算 | 回傳有明確契約且可斷言的數值、字串或資料結構。時間影格換算有數值 API，也有供 UI 使用的結果 dict。 |

**必須**

- 核心說明用途、用法與範圍，提供 `__version__`、`__all__` 和明確的公開 `th...F` 入口。匯入時維持場景原狀。
- 核心直接依賴以標準庫、Maya API、`i18n.tr` 和非 UI 的 `thRigToolsFiles.shared` 為主。Qt 與 `rig` 屬於 UI 路徑。共用邏輯先找 `shared/`，例如 notes 讀寫。i18n 本身可探測 Qt 並提供純 Python fallback。
- 改場景的入口回傳可判斷成功、跳過或失敗的結果（通常是含 `status` 與摘要的 dict），在 `finally` 關閉自身開啟的 undo chunk。處理空／錯誤輸入與重名，依操作語意保留或還原選取。比對節點須先解析唯一長路徑，跨改名或換父時以 UUID 保存身分，細節見 [場景節點身分](WORKFLOW.md#場景節點身分)。
- 有必要的外掛或第三方套件時，在工具操作邊界載入，記錄適用版本、用途和缺依賴時的提示。涉及磁碟檔或非 undoable 動作時，要明定失敗清理與復原語意，另測 Maya undo／redo 與外部資料的一致性。

**建議**先驗測核心。用最小輸入覆蓋正常、空／錯誤、重跑。依用途加同名、undo、回滾或外掛測試。

## 2. 獨立原型

1. 從 [核心骨架](templates/new_tool/thNewTool.py) 與 [UI 骨架](templates/new_tool/thNewToolUI.py) 複製 `docs/templates/new_tool/thNewTool.py`、`docs/templates/new_tool/thNewToolUI.py`，替換 `NewTool`、`newtool` 等識別字。骨架留在 `docs/templates/`，成品放 `thRigToolsFiles/`。三語詞條依 UI 規範同步加入。
2. UI 用來讀取參數、呼叫核心和呈現結果。提供 `ThUiToolBox<Name>(ThUiToolBox)`、`thShow<Name>WindowF(parent=None)`、`thClose<Name>WindowF()` 並列入 `__all__`。請從 `thRigToolsFiles.rig.ui.widgets` 取框架及 Qt 型別，沿用 `label_key`、`connShowOtherWinF(self.__class__)` 及可傳入 layout 的建構方式。既有框架元件集中維護。
3. 獨立窗用 `ThUiOther` 包同一個 toolbox。用 `WINDOW_TITLE` 或 `TITLE_BASE` 作關窗前綴，標題和 property 記版本。同版開啟時重用，版本有變或關閉後重建。清理限獨立窗。保留標題列，獨立窗只隱藏 `+`、`...`、`?`，沿用框架捲動區與展開內容。
4. **預設 direct-run，不需要安裝檔。** 在隔離的 Maya Script Editor 用 **File > Open Script** 開 `th<Name>UI.py`，在有檔名關聯的 Python 分頁執行整檔。保留範本檔頭 bootstrap 與尾端 `if _thDevDirectRun:` 守衛。正常 package import 直接走套件路徑。直跑各自查目前分頁、最後焦點、`cmdScrollFieldExecuter` 分頁。由 [共用 helper](../ThRigTools/dev/thDevInstall.py) `ThRigTools/dev/thDevInstall.py` 依序選目前、焦點、唯一相符分頁，最後才用 `__file__`。多份 checkout 無法辨識時，改用明確檔路徑。
5. 尾端用已綁定來源的 `thDevRunUiF` 呼叫共用 `thDevRunF`，重讀單一工具核心與 UI、必要時初始化共用 UI 或更新 catalog，換掉同標題原型窗。需要固定來源時，可用 `runpy.run_path(<dev helper 絕對路徑>)['thDevRunUiFileF'](<UI 檔絕對路徑>)`。若已載入另一份 checkout，改在新的 Maya 程序啟動。只想開已載入的版本時，可呼叫工具的 show 函式。
6. 原型階段只驗獨立窗，正式分頁與共用 installer 等確認後再註冊。跑 `docs/tools/new_tool_check.py` 的 prototype 檢查及相關測試，指令見 [分級與指令](WORKFLOW.md#分級與指令)。

**依需要**。只有要分享獨立安裝檔或需要 dev shelf 按鈕，才從 [薄 wrapper](templates/new_tool/install_dev.py)（`docs/templates/new_tool/install_dev.py`）建立 `ThRigTools/dev/install_<Name>.py`。wrapper 只設定來源和工具 id，呼叫共用 `thDevInstallF` 建立該工具的 `DEV …` 按鈕；按鈕仍走 `thDevRunF`。升格前以 `thDevUninstallF('<tool_id>')` 移除 dev 按鈕及舊窗，再刪 wrapper。

## 3. 正式整合

1. 原型行為、視覺與重載驗證通過並確認升格後，在 `ThRigTools/thRigToolsFiles/rig/ui/main.py` 對應模式方法內匯入 toolbox 並 append，沿用通用、骨骼、控制器或動畫既有分頁。函式內匯入保留載入順序。
2. 在共用 `ThRigTools/install.py` 的 `_TH_INTERNAL_TOOLS` 登記核心和 UI 模組，在 `_closeOldWindowsF()` 加獨立窗標題前綴，沿用唯一的正式 `TH RIG TOOLS` shelf 入口。單一無介面 action 只登記需要重載的核心，驗收走該選單。
3. 更新安裝測試、面板寬度清單與 GUI 快照，相關版面契約依改動補測。新面板要有快照條目，舊條目保留。補工具說明和 [工具索引](tools/IMPORTABLE_TOOLBOX.md)，面向使用者的入口變更同步更新 [README](../README.md)。
4. 跑 promoted 檢查、相關 Maya 測試及正式發行驗收。用正式 installer 驗拖放、shelf 去重、內嵌與 `+` 視窗、獨立窗、重載後新程式生效，以及三語和倍率。見 [正式發行與整合驗收](WORKFLOW.md#正式發行與整合驗收)。

## 4. 檢查器的範圍

新工具檢查器用於核心／UI 成對工具。它檢查檔名、公開入口、共用視窗、direct-run 守衛、語意 key、禁止寫法及註冊一致性。純表單、手排、混合及單動作面板依 [版面選型](UI_STYLE.md#1-版面選型) 選用 helper，實際對齊、操作與關窗清理由測試和視覺驗收確認。

## 5. 核心結果與 UI 回饋

- 一次性工具把成功、失敗及空選取的結果用 i18n 訊息印到 Script Editor，每行加 `[th<Name>]`。UI 回饋可由回傳結果產生，避免核心與 UI 各印一遍。
- 場景安裝型工具依需要顯示目前狀態，版型與色彩見 [UI 回饋與操作](UI_STYLE.md#3-ui-回饋與操作)。用 key／參數或 provider 重建語系相依文字。
- 舊 `thGetSysMessageF` 捕捉輸出並寫至既有 `ThUiMain` 日誌，也會攔截例外。新工具採 Script Editor 或應用於自身狀態的明確回饋，避免依賴舊 decorator 或另做日誌框。
