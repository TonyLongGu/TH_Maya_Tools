# 新工具開發指南（NEW_TOOL_GUIDE）

> 新增工具的第一入口。先看本檔的流程、檔案結構與硬規則；版型、色彩、間距、按鈕
> 用字與檢查表一律以 [docs/UI_STYLE.md](UI_STYLE.md) 為準，本檔不重抄。
> 一般交付關卡、Maya 版本偵測、證據目錄與物件身分規則見
> [docs/WORKFLOW.md](WORKFLOW.md)。

## 1. 檔案實況：新工具實際要動哪些檔

主人常說的「三個檔」在現況對照如下：**核心腳本＋UI 檔＋（升格後）共用安裝入口**。
新流程預設 **direct-run**：不新增、也不需要個別安裝檔。直接開 UI 檔在 Maya 執行測試，
確認通過後才升格整合 `main.py`／`install.py`。

1. **開發期（原型，direct-run）**：只新增核心與 UI 兩個檔。在 Maya Script Editor 用
   `File > Open Script` 開啟 `ThRigTools/thRigToolsFiles/th<Name>UI.py`（Maya 會建立
   新分頁並把分頁與檔案路徑關聯；不要改成把內容貼到舊的無檔名 Python 分頁），在該
   Python 分頁按 `Ctrl+Enter`／按 Execute 執行整份檔案；UI 檔開頭約 15 行的精簡
   bootstrap `_thDevPrepareDirectRunF()` 從 Script Editor 分頁或 `__file__` 找到 repo，
   載入 `ThRigTools/dev/thDevInstall.py` 的共用 `thDevPrepareDirectRunF` 定位並設定
   `_thDevDirectRun`，尾端 dev run 段在 `if _thDevDirectRun:` 呼叫共用
   `ThRigTools/dev/thDevInstall.py` 的 `thDevRunUiF`（內部呼叫 `thDevRunF`），從磁碟
   重載本工具核心／UI 模組、必要時初始化 UI、重載 i18n catalog、關舊同標題獨立視窗，
   再開 `ThUiOther` 原型窗（`thShow<Name>WindowF()`）。**這階段不需要
   `install_dev.py`／`install_<Name>.py`，不建立安裝檔**；不改 `rig/ui/main.py`、不改共用
   `ThRigTools/install.py`，也不產生正式 `TH RIG TOOLS` 按鈕。
2. **確認完成後升格**：才把工具加進 `main.py` 分頁與共用 `ThRigTools/install.py`
   （`_TH_INTERNAL_TOOLS`／`_closeOldWindowsF`），補正式測試，最後重拖
   `ThRigTools/install.py` 重建正式 shelf。若曾走例外路徑建 dev shelf 按鈕，升格前先刪
   `ThRigTools/dev/install_<Name>.py` 並在 Maya 執行 `thDevUninstallF('<tool_id>')`
   移除 dev shelf 按鈕與舊視窗。

**例外：要把個別 UI 做成獨立安裝檔分享給別人，或需要 dev shelf 按鈕時才用**
`ThRigTools/dev/thDevInstall.py` 的 shelf 安裝入口與 `docs/templates/new_tool/install_dev.py`
薄 wrapper。它只是例外路徑，不是新工具開發的必要步驟：複製模板到
`ThRigTools/dev/install_<Name>.py`，只宣告 tool id 並呼叫共用 `thDevInstallF`，在目前 shelf
建立／替換這支工具自己的 `DEV <WINDOW_TITLE>` 按鈕；按鈕命令每次 fresh exec 同一份 helper
再呼叫 `thDevRunF`，與預設 direct-run 的 `thDevRunUiF`→`thDevRunF` 共用同一套重載／初始化／
關窗邏輯。薄 wrapper 不複製 shelf／重載邏輯、不碰正式 `TH RIG TOOLS` 按鈕或共用
`install.py`／`main.py`；使用方式與移除見 §2「例外」小節。

舊的三支 legacy `install_*.py` 已於 commit `955cde6` 移除——它們各自複製整套安裝與重載
邏輯，這正是現在改成「共用 helper＋UI 檔尾端 direct-run；例外才用薄 wrapper」的原因。
正式發佈的 shelf 仍然只有 `ThRigTools/install.py` 一個 `TH RIG TOOLS` 入口；不要在
`ThRigTools/` 根目錄新增 `install_<tool>.py` 或在正式 shelf 加第二顆按鈕。

| 檔案 | 角色 | 必要內容 |
|---|---|---|
| `ThRigTools/thRigToolsFiles/th<Name>.py` | 核心腳本 | 只 import `maya.cmds`／`maya.api.OpenMaya`、標準庫、`i18n.tr` 與非 UI 共用套件 `thRigToolsFiles.shared`（共用 helper 只能從這裡取，不可複製進工具）；不 import Qt／PySide，也不 import `rig`。模組開頭 docstring 寫「用途／用法／不做的事」，有 `__version__`、`__all__`、公開 `th...F` API；會改場景的入口用 `cmds.undoInfo(openChunk=True, chunkName=...)`／`finally: closeChunk=True`；回傳可測試的結果 dict。 |
| `ThRigTools/thRigToolsFiles/th<Name>UI.py` | UI 檔（direct-run 標準配備） | 只從 `thRigToolsFiles.rig.ui.widgets` 取框架元件，呼叫同一套 `thUiSectionF`／`ThUiFormLayout`／`ThUiFieldLabel`／`ThUiSeparationLine`／`thUiButtonRowF`；提供 `ThUiToolBox<Name>(ThUiToolBox)`、`thShow<Name>WindowF(parent=None)`、`thClose<Name>WindowF()`，`__all__` 列出這三個名字，並有 `WINDOW_TITLE`／`TITLE_BASE` 常數供獨立視窗標題與正式 installer（及例外 dev installer）關舊窗。尾端有模組層 `if _thDevDirectRun:` 的 dev run 段呼叫共用 `thDevRunUiF('<tool_id>', 'thShow<Name>WindowF')`（正常 import 不觸發、不需要安裝檔）；**檔頭最前面（任何核心／widgets import 之前）**有約 15 行精簡 bootstrap `_thDevPrepareDirectRunF()` → `_thDevDirectRun`：以 `globals().get('__name__')`／`globals().get('__package__')`／`globals().get('__file__')`、`sys.modules` 與 `__spec__` 安全分辨正常 package import（回 False、不碰 `sys.path`）與直接執行；直接執行時只取 `__file__` 與 Maya Script Editor 目前分頁檔名（`cmdScrollFieldExecuter`／`lsUI`、`getCurrentExecuterFilename()` 與 focused `$gLastFocusedCommandExecuter`），從 `<ThRigTools>/thRigToolsFiles` 往上找到 repo 後載入共用 `ThRigTools/dev/thDevInstall.py` 的 `thDevPrepareDirectRunF`，由它完成 Script Editor 查詢、正規化去重並把 repo 的 `ThRigTools` 插入 `sys.path`；**不掃描鄰近資料夾、不使用已載入模組／`getcwd`／`sys.path` fallback**（避免同時開多個 checkout 時挑錯 repo），UI 檔不複製完整定位邏輯；之後核心 import 一律走 `from thRigToolsFiles import ...`（不再用頂層模組 fallback）。 |
| `ThRigTools/dev/install_<Name>.py` | **例外（可選）**：獨立 dev 安裝檔／dev shelf 薄 wrapper | 預設 direct-run **不需要**本檔。只有要把個別 UI 做成獨立安裝檔分享給別人，或需要 dev shelf 按鈕時，才從 `docs/templates/new_tool/install_dev.py` 複製，只做路徑設定與 `thDevInstallF('<tool_id>')`；不複製 shelf／重載邏輯、不 import Maya／Qt、不改共用 `install.py`／`main.py`。升格前刪除並用 `thDevUninstallF` 移除 dev 按鈕。 |
| `ThRigTools/dev/thDevInstall.py` | **共用** dev runner／shelf helper（direct-run 與例外 wrapper 共用） | 預設 direct-run：UI 檔約 15 行 bootstrap 載入共用 `thDevPrepareDirectRunF(callerGlobals, anchors, helperFile)`，由共用 helper 做完整 Script Editor 分頁查詢（`cmdScrollFieldExecuter`／`lsUI`／`getCurrentExecuterFilename`／`$gLastFocusedCommandExecuter`）、驗證 repo root、正規化去重後插入 `sys.path`（不用已載入模組／`getcwd`／`sys.path` fallback）；`thDevRunUiF`／`thDevRunUiFileF` 內部呼叫 `thDevRunF`，從磁碟重載本工具核心／UI、重載 i18n catalog、首次直接執行時呼叫 `ThInitUi.initDataF()`（主工具已開著則沿用、不開第二個主視窗）、關舊同標題 `ThUiOther` 視窗再開原型窗，不建任何 shelf 按鈕。例外 wrapper 的 `thDevInstallF` 走同一個 `thDevRunF` 流程，額外建立／替換自己工具 marker 的 dev shelf 按鈕（annotation 預設 `DEV <WINDOW_TITLE>`、共用 `icon.png`），按鈕命令每次 fresh exec 本檔再呼叫 `thDevRunF`；另提供 `thDevUninstallF`／`thDevUninstallAllF`；不清 `rig` 快取、不動正式 shelf。 |
| `ThRigTools/install.py` | **共用**正式安裝／重載入口（升格時才動） | 升格時在 `_TH_INTERNAL_TOOLS` 加 `<tool>` 的核心與 UI 模組名稱；在 `_closeOldWindowsF()` 的標題前綴清單加獨立視窗標題（`WINDOW_TITLE`／`TITLE_BASE`）。不改 shelf 建立邏輯；開發期不要動它。 |
| `ThRigTools/thRigToolsFiles/rig/ui/main.py` | 主視窗分頁（升格時才動） | 升格時才動：在對應的 `commonModeF`／`skinModeF`／`ctrlModeF`／`dynamicModeF` 內加函式內 `from thRigToolsFiles.th<Name>UI import ThUiToolBox<Name>` 與 `widgetList.append(ThUiToolBox<Name>(layout, False))`。 |
| `ThRigTools/thRigToolsFiles/files/languages/{zh_TW,zh_CN,en}.json` | 三語語意 key catalog | 三檔同名 key 同步加；`<tool>.core.*` 與 `<tool>.ui.*`；規則見 §4。 |
| `ThRigTools/tests/test_<name>.py` 等 | 測試 | 核心行為、UI 版面契約、i18n 掃描；升格後再更新 `test_installers.py`、`test_ui_panel_widths.py`、`ui_snapshot.json` 等（§3）。 |
| `docs/tools/<name>.md`、`docs/tools/IMPORTABLE_TOOLBOX.md`、`README.md` | 文件 | 每個工具一頁說明；可 import／有 UI 的表各加一列；README 工具表加一列。 |

六支已整合的新工具可直接當成參考實作（UI 檔都共用同一份約 15 行精簡 direct-run
bootstrap：檔頭從 Script Editor 分頁／`__file__` 載入 `ThRigTools/dev/thDevInstall.py`
的 `thDevPrepareDirectRunF`，尾端 `if _thDevDirectRun:` 呼叫 `thDevRunUiF`）：
`thCurveCVSmooth.py`／`thCurveCVSmoothUI.py`、`thHairCard2Curve.py`／`thHairCard2CurveUI.py`、
`thTentacleSpring.py`／`thTentacleSpringUI.py`、`thTentacleWave.py`／`thTentacleWaveUI.py`、
`thXGenGuideFix.py`／`thXGenGuideFixUI.py`、`thTimeFrameConvert.py`／`thTimeFrameConvertUI.py`。
舊工具箱（`rig/ui/toolboxes_1..6.py` 內的 `ThUiToolBox*`）是歷史寫法，**不要**把新工具
類別塞進 `rig/`：`test_contract.py` 鎖定 `rig/` 的類別／函式數與 `RIG_PY_NAVIGATION.md`
列數，新增工具請放 `thRigToolsFiles/` 根目錄。

## 2. 開發期入口：「other 視窗」與原型

程式裡的「other 視窗」是 `ThUiOther`（`rig/ui/widgets.py`）：

- 主工具列每個 toolbox 標題列右上角的 `+` 按鈕由 `ThUiToolBoxTopBtn.connShowOtherWinF()`
  接到 `showOtherWinF()`，它建立 `self.otherWin = ThUiOther(func, ...)` 並 `show()`；
  原本的 `ThUiToolBox` 類別直接放進另一個 `QMainWindow` 外殼，外觀與主題相同。
- 六支新工具的 `thShow<Name>WindowF()` 也是把**同一個** `ThUiToolBox<Name>` 包進
  `ThUiOther`（`ifSpacerItem=True`、寬 380，和主工具「+」按鈕一致：內容包在
  `ThUiScrollAreaWithAnimation`、垂直滾動條 `AlwaysOn`、底部 Expanding spacer），
  設定版本標題、重用已開視窗、關掉舊版／已關閉的隱藏實例，只隱藏
  `copyWidgetButton`／`help`／`demo` 三個按鈕；**保留 top title bar**（工具標題列），
  讓獨立視窗（含 direct-run）與主工具「+」的完整 `ThUiOther` 版面一致。
  `thDevRunUiF`／`thDevInstallF` 也會在開窗後驗證並還原完整外殼（缺
  `ThUiOther`／`toolBox` 會報錯，top 被隱藏或內容被收合會自動展開並重算尺寸）。
- 注意：`+` 按鈕只存在於已嵌入 `ThUiMain` 的 toolbox。**升格前**沒有 `+` 可按，
  所以開發期先用 `thShow<Name>WindowF()` 這個獨立 `ThUiOther` 原型視窗；它與升格
  後的 `+` 視窗共用同一個 UI 類別，行為一致。升格後 constructor 裡的
  `connShowOtherWinF(self.__class__)` 會讓 `+` 自動可用。

預設開發方式是在 Script Editor 直接執行 UI 檔（direct-run），**不需要建立任何安裝檔**，
也不用先做 shelf 按鈕。

### 預設主流程：Script Editor 直接執行 UI 檔（dev run 尾端）

直接改 UI 檔、在 Maya Script Editor 執行整份 UI 檔就重載並開最新原型窗；
尾端 dev run 段呼叫共用 helper（`thDevRunUiF` → `thDevRunF`）：

1. 把核心 `ThRigTools/thRigToolsFiles/th<Name>.py` 與 UI
   `ThRigTools/thRigToolsFiles/th<Name>UI.py` 放好（模板已含標準 dev run 段）。
2. 在 Maya Script Editor 選 `File > Open Script`，開啟
   `ThRigTools/thRigToolsFiles/th<Name>UI.py`。Maya 的 `loadFileInNewTab` 會**建立新分頁**
   並把分頁的 `cmdScrollFieldExecuter` 檔案路徑設成這個檔案，所以請在**這個新分頁**
   按 `Ctrl+Enter`／按 Execute 執行**整份檔案**；不要只選尾端 dev 段單獨執行，也不要
   把整份內容貼到既有的無檔名 Python 分頁（貼上／拖曳會失去檔名關聯，bootstrap 找不到
   repo 會直接炸 `No module named 'thRigToolsFiles'`，ImportError 會提示改用
   `File > Open Script`；標準操作一律以開檔關聯為準）。
3. 實測 Maya 2027 Script Editor 執行已開啟檔案時：`__name__ == '__main__'`，但
   `__file__` **不存在**，`__package__` 是 `None`（或鍵不存在），frame 的
   `co_filename` 是 `<maya console>`；長時間使用／多分頁／persistent `__main__` globals
   時 `__name__`、`__package__`、`__file__` 也可能殘留舊值（例如舊腳本路徑或舊
   `__package__`），且 `$gLastFocusedCommandExecuter` 可能因分頁切換／殘留狀態指向
   另一個分頁。因此 UI 檔**import 順序與 bootstrap 設計是硬規則**：
   - **檔頭最前面、任何核心／widgets import 之前**先有約 15 行 bootstrap：定義
     `_thDevPrepareDirectRunF()` 並以 `_thDevDirectRun = _thDevPrepareDirectRunF()`
     決定是否直接執行。它用 `globals().get('__name__')`／`globals().get('__package__')`／
     `globals().get('__file__')` 安全取值（避免 __package__／__file__ 不存在或為 None 時
     NameError），只有在 `__package__` 是有效
     套件且 `sys.modules` 裡有同名 parent package、`__name__` 為其子模組（且 `__spec__`
     相符）時才視為正常 package import 回 `False`；此時完全不碰 `sys.path`，正常被
     `main.py` 匯入與 `thDevRunUiF` fresh reload 都不受影響。
   - 直接執行時定位方式以標準 `File > Open Script` 流程為主：約 15 行 bootstrap 只取
     `__file__`（import／exec 情境）與 Maya Script Editor 分頁檔名（目前分頁
     `getCurrentExecuterFilename()`；最後 focused 分頁
     `$gLastFocusedCommandExecuter`＋`cmdScrollFieldExecuter -q -filename`；**列舉所有
     已開啟的 `cmdScrollFieldExecuter` 分頁**，由 `cmdScrollFieldExecuter`／`lsUI`
     查詢），從 `<ThRigTools>/thRigToolsFiles` 往上找 repo 後載入共用
     `ThRigTools/dev/thDevInstall.py` 的 `thDevPrepareDirectRunF`。完整 Script Editor
     查詢、含 `thRigToolsFiles/` 與 `dev/` 的合法 repo 驗證、正規化去重後插入
     `sys.path` 都由共用 helper 負責；**不掃描鄰近資料夾**（同時開多個 checkout 時
     可能挑錯 repo），也不再靠已載入模組／`getcwd`／`sys.path` fallback；若 Script
     Editor 分頁查詢失敗（例如直接 exec 檔案的測試情境），必須仍能靠 `__file__` 找到
     repo。UI bootstrap 只保留必要的 repo 定位、載入共用 helper 與 direct-run 入口，
     重載／開窗邏輯都在 `ThRigTools/dev/thDevInstall.py`，不可把長段定位邏輯貼回 UI。
   - 接著才做核心與框架 import：核心 import 分支以 `_thDevDirectRun` 判斷，正常
     package 匯入走 `from . import th<Name>`；直接執行走
     `from thRigToolsFiles import th<Name>`（此時 bootstrap 已把 repo root 放進
     `sys.path`），**不可**再退回 `import th<Name>` 頂層模組載入，也不可只用原始
     `__package__` 真值判斷（persistent globals 有舊值時會誤走相對匯入）。若真的無法
     自動定位而匯入失敗，拋出的 ImportError 要清楚提示：用 `File > Open Script` 開檔
     在新分頁執行、先在 Script Editor 跑
     `import sys; sys.path.insert(0, r"<repo>\\ThRigTools")` 再重跑，或呼叫
     `thDevRunUiF('<tool_id>', 'thShow<Name>WindowF')`，不要只丟
     `No module named 'th<Name>'`。
   - 尾端 `if _thDevDirectRun:` 呼叫共用 helper：
     `from dev.thDevInstall import thDevRunUiF; thDevRunUiF('<tool_id>',
     'thShow<Name>WindowF')`。正常被 `main.py` import 時 `_thDevDirectRun` 為 False，
     檔頭定位與尾端都不會執行、也不會開窗；即使 Script Editor persistent globals 的
     `__name__` 不是 `'__main__'`，只要是直接執行仍會正確跑尾端。
   - `python docs/tools/new_tool_check.py` 會靜態檢查：檔頭
     `_thDevPrepareDirectRunF()`／`_thDevDirectRun` 存在且行號排在所有
     `thRigToolsFiles`／相對匯入之前，函式內含安全 `globals().get('__name__')`／
     `__package__`／`__file__`、`sys.modules` 與 `__spec__` 正常 import 判斷、
     `cmdScrollFieldExecuter`／`lsUI`／`$gLastFocusedCommandExecuter`／
     `getCurrentExecuterFilename`、`dev` 特徵、載入並委派共用
     `thDevPrepareDirectRunF`（`dev/thDevInstall.py`）與精簡度（AST statement 與行數
     上限，禁止把完整定位邏輯貼回 UI）；共用 helper 也須含完整 Script Editor 查詢與
     `sys.path` 正規化去重插入。尾端 `thDevRunUiF` 必須在 `if _thDevDirectRun:` 守衛內
     恰好一次，避免未來模板或工具把 bootstrap 擺錯位置、退回單一判斷或又變成 200 行複製。
4. `thDevRunUiF` 只 evict `thRigToolsFiles.<tool_id>` 與
   `...<tool_id>UI`（含父套件屬性），不重載 `rig` 套件、不重啟 `ThUiMain`；會在原
   `ThI18n` 單例上 `reloadCatalogsF()`（不 evict i18n 模組，避免既有 UI 綁定失聯），
   首次在空白 Maya 直接執行時呼叫既有 `ThInitUi.initDataF()` 初始化字型／偏好／
   `ThUiConfig.pxSize`／語系（`ThUiOther` 建構時再套 theme）；主工具 `ThUiMain`
   已開著時沿用現有 instance、不開第二個主視窗。最後先關掉同標題舊 `ThUiOther`
   再呼叫 `thShow<Name>WindowF()`，不會疊窗。
5. 也可在 Script Editor 用 `thDevRunUiFileF(r"<repo>\ThRigTools\thRigToolsFiles\
   th<Name>UI.py")`（由 UI 檔路徑推導 tool_id／repo root）或 `thDevRunUiF(
   '<tool_id>', 'thShow<Name>WindowF')` 手動重載；改完核心／UI／catalog JSON
   後重跑即可，不用重開 Maya、不用安裝任何安裝檔。若只想手動 import 開一次既有模組，
   也可在 Script Editor 執行：

   ```python
   import sys
   sys.path.insert(0, r"<repo>\ThRigTools")
   import thRigToolsFiles.thNewToolUI as ui
   ui.thShowNewToolWindowF()      # 關閉用 ui.thCloseNewToolWindowF()
   ```

### 例外：dev shelf 按鈕／獨立 dev 安裝檔（install_dev.py 薄 wrapper）

**只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期需要 dev shelf 按鈕時才用。**
預設 direct-run 不需要本小節的檔案。

`ThRigTools/dev/thDevInstall.py` 是兩條路徑共用的 helper：預設 direct-run 由 UI 檔尾端
`thDevRunUiF` 呼叫 `thDevRunF`；本例外模板的薄 wrapper 只宣告 tool id 並呼叫
`thDevInstallF`，在建立／替換自己的 `DEV <WINDOW_TITLE>` shelf 按鈕後，按鈕命令每次從磁碟
fresh exec 同一份 helper 再呼叫 `thDevRunF`。兩者共用同一套重載範圍（只清本工具核心／UI）、
初始化、關舊同標題視窗行為，不動 `rig`／不重啟 `ThUiMain`；差別只在 `thDevInstallF` 會多
建立 dev shelf 按鈕，本身不複製 shelf 或重載邏輯。

1. 複製 `docs/templates/new_tool/install_dev.py` 到
   `ThRigTools/dev/install_<Name>.py`（把 `thNewTool`／`NewTool` 換成工具名）。
2. 在 Maya 執行該 wrapper（Script Editor 沒有 `__file__` 時 cwd 需在
   `ThRigTools/dev`）：

   ```python
   p = r"<repo>\ThRigTools\dev\install_NewTool.py"
   exec(open(p, encoding="utf-8").read(), {"__file__": p})
   ```

3. shelf 會出現一顆 `DEV <WINDOW_TITLE>` 按鈕（圖示共用 `icon.png`）並開啟
   `ThUiOther` 原型窗。之後改核心／UI 檔，只要按這顆按鈕：命令會從磁碟 fresh exec
   `ThRigTools/dev/thDevInstall.py`，清掉本工具 `thRigToolsFiles.<tool_id>` 與
   `thRigToolsFiles.<tool_id>UI` 快取（含父套件屬性、直接讀原始碼避開舊 `.pyc`），
   關掉同標題舊 `ThUiOther` 視窗，再呼叫 `thShow<Name>WindowF()` 開最新原型窗。
4. 重複執行 wrapper 安全取代自己的 dev shelf 按鈕（用 command 內專屬 marker 辨識，不
   會疊按鈕，也不會碰正式 `TH RIG TOOLS` 或別支工具按鈕）；不動 `rig`／其他工具快取、
   不寫 `main.py`／共用 `install.py`。
5. 移除：在 Maya 執行 `thDevUninstallF('<tool_id>')`（或 `thDevUninstallAllF()` 清所有
   dev 按鈕）；可加 `close_window=False` 只刪按鈕。它只刪自己 marker 的按鈕並關同標題
   舊獨立視窗，正式 `TH RIG TOOLS` 不受影響。`thDevRunF('<tool_id>')` 是 shelf 按鈕實際
   呼叫的重新載入＋開窗入口；預設 direct-run 的 `thDevRunUiF` 內部也走同一個 `thDevRunF`。
6. 升格前（或不想用時）刪掉 wrapper 並執行上面的 `thDevUninstallF`；只刪檔案不會刪 Maya
   shelf 上的按鈕。

原型期間**不改 `main.py`、共用 `install.py`**；確認操作、版面與測試都過關後，再依 §3
步驟升格。獨立視窗要有版本標題與重用邏輯：標題帶 `__version__`、用 Qt property 記版本；
版本不同或已關閉就 `close()`＋`deleteLater()` 重建；同時掃 `QApplication.topLevelWidgets()`
找回模組 reload 後殘留的同標題 `ThUiOther` 視窗；關閉函式只關 `ThUiOther` 獨立視窗，
不可關掉 `ThUiMain` 內嵌的實例。`install.py` 的 `_closeOldWindowsF()` 也要能依同一個
標題前綴關掉舊獨立視窗。

## 3. 逐步流程（從原型到升格）

### 0) 命名與骨架

先決定工具名 `<Name>`（沿用 PascalCase，例 `CurveCVSmooth`），複製骨架：

- `docs/templates/new_tool/thNewTool.py` → `ThRigTools/thRigToolsFiles/th<Name>.py`（核心）
- `docs/templates/new_tool/thNewToolUI.py` → `ThRigTools/thRigToolsFiles/th<Name>UI.py`（UI，
  已含檔頭 Script Editor bootstrap 與尾端標準 dev run 段；這是 direct-run 必要機制）
- **不用**複製安裝檔。例外才需要：只有要把個別 UI 做成獨立安裝檔分享給別人，或開發期
  需要 dev shelf 按鈕時，才把 `docs/templates/new_tool/install_dev.py` 複製到
  `ThRigTools/dev/install_<Name>.py`（薄 wrapper 只保留工具 id 宣告與 `thDevInstallF` 呼叫）。

命名對照：核心 `th<Name>.py`、UI `th<Name>UI.py`、類別 `ThUiToolBox<Name>`、入口
`thShow<Name>WindowF()`／`thClose<Name>WindowF()`、log 前綴 `[th<Name>]`、語系 key
`<tool>.core.*`／`<tool>.ui.*`。骨架裡的 `newtool`／`NewTool` 要整體換掉；`<repo>`
等佔位不可留成真實本機路徑。

### 1) 核心先寫完、先測

1. 寫 `th<Name>.py`：docstring「用途／用法／不做的事」、`__version__`、`__all__`、公開
   `th...F` 入口；場景寫入包 undo chunk；回傳含 `status`／統計的 dict 而不是只 print。
2. 先加三語 key（`<tool>.core.*`）到三份 JSON catalog，核心訊息用
   `tr('key', p0=...)` 與 named placeholder。
3. 核心測試 `ThRigTools/tests/test_<name>.py`：正常路徑、空選取／錯誤選取、重複執行、
   undo 還原、不改選取或只還原原選取（依工具語意）。測試資料產生器另放
   `th<Name>_cases.py`，不要混進公開模組。

### 2) UI 用獨立 `ThUiOther` 原型

1. 複製 UI 骨架：`ThUiToolBox<Name>` 繼承 `ThUiToolBox`；`super().__init__(label_key=..., check=check)`；
   `self.topBotton.connShowOtherWinF(self.__class__)`；`if parent is not None: parent.addWidget(self)`。
2. 版型照 `docs/UI_STYLE.md`：區段 `thUiSectionF(self.layout, title_key=...)`；表單
   `ThUiFormLayout`＋`thTrLabelF`；手排列（例如 preset／滑桿列）用 `ThUiFieldLabel`，
   用到多個手排標籤時在 `showEvent` 以 `fontMetrics()` 量測後 `_alignFieldLabelsF()`
   統一欄寬（隱藏列也要量）。動作按鈕列放在同一個區段內、表單下方，中間用
   `ThUiSeparationLine('H')` 隔開，按鈕用 `thUiButtonRowF`。說明用 `ThUiLabelAnnotation`。
3. 所有尺寸（寬高、內距、間距、spin 固定寬）一律 `ThUiConfig.pxF(...)`；有 `pxSize`
   的地方用 `ThUiConfig.pxSize` 相乘，禁止寫死像素或直接改 `ThUiConfig.pxSize = ...`。
4. 回饋慣例（見 §5）：一次性工具用 `print`＋`[th<Name>]` 前綴到 Script Editor，
   不自行新增狀態列／結果框／反饋文字控件；場景安裝型（像 Spring／Wave）才做狀態列。
   舊 `@thGetSysMessageF` 只把輸出接到 `ThUiMain` 日誌，不適用新工具 UI 或
   `ThUiOther`，邊界見 §5。
5. 預設用 direct-run 測試：在 Maya Script Editor 以 `File > Open Script` 開啟
   `ThRigTools/thRigToolsFiles/th<Name>UI.py`（會開新分頁並關聯檔案路徑；請在這個
   分頁執行，不要把內容貼到舊的無檔名分頁），於 Python 分頁按 `Ctrl+Enter`／Execute
   執行整份檔案；檔頭短 bootstrap `_thDevPrepareDirectRunF()` 會委派共用
   `thDevPrepareDirectRunF` 定位 repo，尾端 dev run 段在
   `if _thDevDirectRun:` 呼叫共用 `thDevRunUiF`→`thDevRunF` 重載並開
   `ThUiOther` 原型窗（正常 import 不觸發），**不需要安裝檔**。若真的無法自動定位，
   錯誤訊息會提示先在 Script Editor 跑一行
   `import sys; sys.path.insert(0, r"<repo>\\ThRigTools")` 再重跑，或直接呼叫
   `thDevRunUiF('<tool_id>', 'thShow<Name>WindowF')`。也可在 Script Editor 手動
   用 `thShow<Name>WindowF()` 開獨立視窗試操作。只有例外需要自己的 dev shelf 按鈕或
   獨立 dev 安裝檔分享時，才複製 `docs/templates/new_tool/install_dev.py` 到
   `ThRigTools/dev/install_<Name>.py` 後在 Maya 執行（建立這支工具自己的
   `DEV <WINDOW_TITLE>` 按鈕、只開 `ThUiOther` 原型窗；不改 `main.py`／共用
   `install.py`）。UI 測試可用 offscreen Qt（見 §3 測試）。

### 3) 原型測試（升格前就要過）

- 核心行為測試（mayapy 或 GUI 皆可，視核心依賴）。
- UI 契約測試：基底是 `ThUiToolBox`、表單是 `ThUiFormLayout`、標籤右緣對齊、按鈕列
  在區段框內、分隔線在表單與按鈕列之間、無自製樣式、無硬寫中文 UI 字串（docstring 與
  `raise` 例外）、所有 literal key 在三語 catalog 存在、`__all__` 與獨立視窗函式存在。
- 互動：連續開窗重用、關閉後再開重建、版本不同重建、`thClose<Name>WindowF()` 不關
  內嵌視窗。
- 靜態檢查（純 Python，不用 Maya）：
  `python docs/tools/new_tool_check.py th<Name>`。原型階段若尚未註冊 main／install，
  checker 會以 prototype 模式通過，且**不要求** `ThRigTools/dev/install_<Name>.py`
  （沒有 install_dev wrapper 也能通過）；checker 會驗證 UI 檔頭
   `_thDevPrepareDirectRunF()`／`_thDevDirectRun` bootstrap 與尾端
   `if _thDevDirectRun:` 守衛內呼叫共用 `thDevRunUiF`（正常 import 不觸發），   這是必要機制。若例外建了 `ThRigTools/dev/install_<Name>.py`，checker 也會加驗它是薄
  wrapper（只可 import os／sys／dev.thDevInstall、單一 `thDevInstallF` 呼叫、不可直接碰
  Maya／Qt／shelf／寫檔）；一旦其中一處已註冊就會要求另一處一致，升格後加
  `--stage promoted` 強制兩處都完成，且殘留 dev wrapper 會轉紅。checker 只對
  `_LEGACY_UI_REQUIRED_CALL_EXCEPTIONS` 明確列出、按舊 UI 檔名限定的 helper 例外放寬
  （見 §5），模板與新工具仍要求全部框架畫布。

### 4) 升格整合主工具（只改必要入口）

0. **（若有例外 dev 安裝檔）先收掉 dev 階段的東西**：預設 direct-run 沒有 dev wrapper
   要刪；若曾例外建立 `ThRigTools/dev/install_<Name>.py`，刪除它並在 Maya 執行
   `thDevUninstallF('<tool_id>')` 移除 dev 階段的 `DEV ...` shelf 按鈕與舊獨立視窗
   （只刪 dev wrapper 檔案不會刪 Maya shelf 上的按鈕）。完成後才動正式入口：

1. **`rig/ui/main.py`**：在對應的模式方法內、不要放模組最上層（避免 `rig.ui` 匯入
   循環；現有 Hair／CV 在 `commonModeF`、Spring／Wave 在 `dynamicModeF`）：

   ```python
   # commonModeF / dynamicModeF 內，對應位置
   from thRigToolsFiles.th<Name>UI import ThUiToolBox<Name>
   widgetList.append(ThUiToolBox<Name>(layout, False))
   ```

   分頁位置：通用工具放 `commonModeF`（髮片轉曲線／CV 點平滑在通用工具後段），
   動畫工具放 `dynamicModeF`（觸手跟隨／波動在 Dynamics outliner 之後、平滑動畫曲線
   之前）；依功能歸屬選擇既有分頁，不另開新分頁。升格後 `+` 會自動開 `ThUiOther`。

2. **`ThRigTools/install.py`**（兩個必要修改點，沒有第三個）：
   - `_TH_INTERNAL_TOOLS` 加入 `thRigToolsFiles.th<Name>` 與 `thRigToolsFiles.th<Name>UI`
     （`_clearModuleCacheF()` 會清 `sys.modules`、父套件屬性與這兩支；漏加會讓
     拖入／按 shelf 重載後仍拿到舊模組）。
   - `_closeOldWindowsF()` 的視窗標題判斷 tuple 加入 UI 檔的 `WINDOW_TITLE`／`TITLE_BASE`
     字串（漏加會留下舊獨立視窗）。
   - **不要**在 `ThRigTools/` 根目錄新增 `install_<tool>.py`、不要在正式 shelf 新增
     第二顆按鈕、不要改 `thAddMenusF()` 的去重 marker／shelf 名稱；例外路徑的薄 wrapper
     `ThRigTools/dev/install_<Name>.py` 若曾建立，升格後必須刪除並跑 `thDevUninstallF`。
     `test_installers.py` 的 `INTEGRATED_MODULES` 與標題清單要補上新工具（它會釘住原始碼內容）。

3. **測試／快照**：
   - `ThRigTools/tests/test_installers.py`：`INTEGRATED_MODULES` 與 `test_main_installer_closes_legacy_windows`
     的標題清單補上新工具。
   - `ThRigTools/tests/test_ui_panel_widths.py`：`panelClasses` 加入新面板（pxSize=1
     嵌入主工具不得撐破 281px 內容寬；pxSize=2 要跟著放大）。
   - `ThRigTools/tests/test_ui_snapshot_gui.py` + `tests/fixtures/ui_snapshot.json`：
     在 Maya GUI 重建 `ThUiMain`，把新面板的 widget 類別計數與按鈕文字加入快照
     （新增面板不會自動被舊快照檢查到，漏更新等於漏測），跑 snapshot 與 live-switch
     （en／zh_CN／zh_TW、combo item、ThUiOther 副本視窗）。
   - `ThRigTools/tests/test_ui_panels.py`、`test_ui_layout.py` 若有新增版面契約
     （例如清單滑桿位置）一起補測試。
4. **文件**：新增 `docs/tools/<name>.md`；`docs/tools/IMPORTABLE_TOOLBOX.md` 的
   「有 UI 的工具」表與「新增工具的規矩」對應列；README 工具表（與 repo 結構若有新概念）。
5. 跑 `python docs/tools/new_tool_check.py th<Name> --stage promoted` 確認
   `main.py`、`install.py`、catalog 與 key 全部一致，且若例外建過 dev wrapper 已刪除。

### 5) 交付關卡

依 `docs/WORKFLOW.md` 分級（新功能／UI ＝ ①機械＋②自我審查＋③獨立驗收；跨模組或
行為改動再加使用者確認）。至少跑完並把實際指令與輸出貼進交付：

| 關卡 | 指令／內容 |
|---|---|
| 語系 catalog | `python docs/tools/ui_i18n_check.py`；三語 key／placeholder／冒號一致，且呼叫端 named placeholder 參數與 catalog 相符（`validateCatalogsF`／`validateSourcePlaceholdersF`） |
| 純 Python i18n 測試 | `python ThRigTools/tests/test_i18n.py`（或 mayapy） |
| 新工具靜態檢查 | `python docs/tools/new_tool_check.py th<Name> --stage promoted` |
| 模板／文件連結測試 | `python ThRigTools/tests/test_new_tool_template.py`（或 mayapy runner 全套） |
| 語法檢查（CI） | `python -m compileall -q ThRigTools _other docs` |
| repo 守門（CI） | `python docs/tools/repo_guard.py`（禁止本機絕對路徑、敏感字樣、舊內部工具） |
| 全套單元／契約 | 依 `WORKFLOW.md`：`mayapy ThRigTools/tests/run_tests.py`（2024／2026）；2027 用 GUI 內 `run_in_maya.py` |
| 名稱掃描 | `mayapy docs/tools/scan_names.py ThRigTools --csv .smoke-evidence/<主題>_<日期>/names.csv`，改到的 `.py` `broken=0` |
| GUI 版面／快照 | 開 Maya：`test_ui_snapshot_gui.py`、`test_ui_panel_widths.py`（或 offscreen Qt）、`hidden_dim` 若有改列表；畫面截圖放 `.smoke-evidence/<主題>_<日期>/` |
| 開發期 Script Editor 直接執行 UI（預設主流程） | 核心／UI 兩檔放好（不需要 install_dev wrapper／安裝檔）→ 在 Script Editor `File > Open Script` 開啟 `thRigToolsFiles/th<Name>UI.py`（新分頁保留檔名，不要貼到無檔名分頁）後執行整份檔案 → 空白 Maya 首次也能初始化 UI 並開 `ThUiOther` 原型窗 → 重跑不疊窗 → 改核心／UI／catalog 後重跑載到新模組 → 多分頁／persistent globals（`__name__` 非 `__main__`、`__package__` 有舊值、`__file__` 缺失或 stale）仍能定位 → 不重載 `rig`／不重啟 `ThUiMain` → 正常 import 不自動開窗 |
| 例外：開發期 dev shelf（原型） | 只有需要 dev shelf 按鈕或獨立 dev 安裝檔時：複製模板建 `ThRigTools/dev/install_<Name>.py` 並執行 → shelf 多一顆 `DEV <WINDOW_TITLE>`（正式 `TH RIG TOOLS` 不變）→ 開 `ThUiOther` 原型窗 → 改 UI／核心檔按按鈕，舊同標題 dev 視窗關掉、新程式生效（不碰正式 `install.py`／`main.py`）→ 重跑 wrapper 只有一顆 dev 按鈕 → `thDevUninstallF('<tool_id>')` 只移除這顆按鈕與舊視窗 |
| 實機安裝流程（升格後） | （預設 direct-run 無 wrapper 可刪；若例外建過才刪 dev wrapper 並跑 `thDevUninstallF('<tool_id>')` 移除 dev shelf）→ 拖 `ThRigTools/install.py` 或 Script Editor 執行 → shelf 只有一顆 `TH RIG TOOLS` → 主視窗分頁出現新工具 → 右上 `+` 開 `ThUiOther` 副本 → 呼叫 `thShow<Name>WindowF()` 開獨立視窗 → 改檔再拖入，舊主視窗與舊獨立視窗都關掉、新程式生效 → `UI Size = 2` 與三語即時切換 |
| commit | 訊息 `type(範圍): 說明`（functional UI 可帶版本號）；不把 `.smoke-evidence/` 或本機 `.maya-version` 進版控 |

> mayapy 的 batch 模式沒有完整 GUI 事件迴圈，`test_ui_snapshot_gui.py`／
> `test_ui_panel_widths.py` 這類需要真的建 widget 的測試會 skip；**skip 不是通過**，
> 要用 Maya GUI 或照測試檔指示的 offscreen Qt 真的跑。

## 4. i18n 硬規則（語意 key JSON catalog）

架構：`ThRigTools/thRigToolsFiles/files/languages/{zh_TW,zh_CN,en}.json`（UTF-8）＋
`thRigToolsFiles/i18n/` 的 `ThI18n` 單例與 binding（`tr`、`bindText`、`setKeyText`、
`bindCallback`、`addTrItem`、`addLabelItem`、`setItemKeyText`）。舊 `ThLanguage`／
`QTranslator`／`.ts`／`.qm` 已移除，不要新增或引用。

1. **key 命名**：語意 ID，`<tool>.core.*` 給核心訊息、`<tool>.ui.<工具或區段>.*` 給 UI；
   不要用中文原文當 key。key 只允許 ASCII 識別字與 dot（`^[A-Za-z][A-Za-z0-9_.-]*$`），
   同一工具所有 key 共用同一個 `<tool>` 前綴。參考：`cvs.ui.*`／`hair.ui.*`／
   `spring.ui.*`／`wave.ui.*`、`*.core.message.*`。
2. **三語同步**：新 key 一次加到 `zh_TW`／`zh_CN`／`en` 三檔，三語 key 集合必須一致、
   譯文不可空、placeholder 名稱集合一致、結尾冒號（半形 `:`／全形 `：`）三語一致；
   `ui_i18n_check.py` 會驗。繁體中文是正式 locale，不可只寫英文或空字串。
3. **named placeholder**：只用 `{name}`（可帶 format spec，例如 `{ratio:.2f}`），呼叫
   `tr('key', p0=value)`；禁止 `%s`、`%d`、`{}`、位置參數 `{0}`，也不要先把翻譯結果用
   `%`／`.format()`／字串拼接塞值。需要多段時一個 key 帶多個 named placeholder；呼叫端
   傳的參數名稱要與 catalog 的 placeholder 一致（最新 i18n 驗證會同時檢查 catalog 與
   原始碼呼叫端，`new_tool_check.py` 也禁止 `tr(...) %`／`tr(...).format()`）。
4. **不要硬寫使用者可見文字**：UI 與核心 `.py` 的可執行程式碼不可出現中文 UI 字串
   （docstring 與 `raise` 訊息除外）；`tr_key='key'`、`ThUiAppPushButton(tr_key=...)`、
   `thTrLabelF`／`thTrGroupBoxF`／`thTrCheckBoxF`／`thTrRadioButtonF`、
   `thTrListItemF`、`bindText(widget, key, prop)`、`setKeyText` 都是綁定 API。
5. **狀態／動態文字存 key＋params，不存格式化字串**：即時切換語言時要重算；用
   `setKeyText(widget, 'key', params...)` 覆寫同一 widget/property，或保存
   `('key', key, params)`／provider callback 並 `bindCallback(self, self._onLanguageChangedF)`。
   不要在切換語言時重建 widget 或清掉使用者輸入。
6. **combo／list**：用 `addTrItem(combo, key, userData)`／`addLabelItem`／`setItemKeyText`
   綁定；邏輯一律看 `userData`（穩定 id）或 index，**不要用 `currentText()` 判斷**。
   item 的 key/params 存在 Qt item data，切換語言只改顯示文字、不動 userData 與
   currentIndex。
7. **雙重同步**：UI 與核心各有訊息時各自用 `<tool>.ui.*`／`<tool>.core.*`，不要互相
   借 key；共用字（例如 `套用`、`重置`）仍以各工具語意 key 為準，按鈕用字依
   `UI_STYLE.md` 的固定對照表。
8. **檢查**：每次改字串後跑 `python docs/tools/ui_i18n_check.py` 與 `test_i18n.py`；
   `new_tool_check.py` 會掃出新工具所有 literal key（含 `tr_key`、`label_key`、
   `title_key`、`tr()`、`setKeyText`／`bindText`／`addTrItem`／`addLabelItem`、
   `setItemKeyText`、`thTr*F`、`thUiButtonRowF` 的 spec 與 `thUiButtonF(key=)`），
   確認三語都存在。literal key 只能用常數；動態組合 key 要另外有測試覆蓋。

## 5. 程式與 UI 硬規則

### 核心腳本

- 只 import `maya.cmds`／`maya.api.OpenMaya`、標準庫、`i18n.tr`（套件內用
  `try: from .i18n import tr except ImportError: from thRigToolsFiles.i18n import tr`），
  以及非 UI 共用套件 `thRigToolsFiles.shared`（例如 `.notes` 的 `readNotesF`／
  `writeNotesF`；共用 helper 一律放 `ThRigTools/thRigToolsFiles/shared/`，不要在工具裡
  重複定義或複製既有的 shared helper）。不可 import `PySide`／Qt，也不可 import
  `rig` 或 `thRigToolsFiles.rig`（會把整個 UI 拉起來）。`shared/` 本身也不可 import
  `rig`／Qt，只依賴標準庫、Maya 與 `i18n`。
- 模組 docstring 寫清楚「用途／用法／不做的事」；`__all__` 只列真正公開的 `th...F`
  API；模組有 `__version__` 字串。公開入口回傳可斷言的 dict（含 `status`／統計），
  不要只 print 完就回 `None`。
- 會改場景的操作包 undo chunk（`openChunk=True, chunkName=...`，`finally` 內
  `closeChunk=True`）；盡量保留操作前選取，失敗要有可讀訊息。
- 字串與節點身分：多語訊息走 `tr`；節點要解析成長路徑（`cmds.ls(name, long=True)`）
  並用長路徑傳遞，重名／歧義視為錯誤（詳見 `docs/WORKFLOW.md` §3）。

### UI 檔

- 只從 `thRigToolsFiles.rig.ui.widgets` 取框架元件（`ThUiToolBox`、`ThUiOther`、
  `ThUiFormLayout`、`ThUiFieldLabel`、`ThUiLabelAnnotation`、`ThUiSeparationLine`、
  `ThUiDoubleSpinBox`／`ThUiSpinBox`、`ThUiComboBox`、`ThUiListWidget`、`ThUiSlider`、
  `thUiSectionF`、`thUiRowF`、`thUiButtonF`、`thUiButtonRowF`、`ThUiConfig` 與 i18n
  binding）；不要自己貼一份框架類別、不要 `class _ThUi...` 私有子類框架。
- 不可直接 `import PySide`／Qt（要 Qt 型別從 widgets 轉出 `QtCore`／`QtWidgets`）。
- 版型：`ThUiFormLayout` 作參數表；手排列用 `ThUiFieldLabel`（右對齊、自動冒號、共用
  欄寬；`showEvent` 量測，含隱藏列）；區段用 `thUiSectionF`；水平分隔線用
  `ThUiSeparationLine('H')`；按鈕列用 `thUiButtonRowF`；說明用 `ThUiLabelAnnotation`。
  不要直接 `QGroupBox(`／`QFormLayout(`／`QGridLayout`，不要用 `QLabel(...) + setMinimumWidth`
  自製屬性標籤。完整幾何／顏色／按鈕命名表見 `docs/UI_STYLE.md`。
- `ThUiOther` 可直接呼叫（`ThUiOther(...)`）或由 UI 類別繼承（`class X(ThUiOther)`），
  `new_tool_check.py` 兩者都承認為實際使用。
- **已審閱 legacy 舊版面例外（方案 A：保留舊 UI，不改版面）**：
  `docs/tools/new_tool_check.py` 的 `_LEGACY_UI_REQUIRED_CALL_EXCEPTIONS` 只按 UI 檔名
  精確豁免列出的 helper：`thCurveCVSmoothUI`／`thHairCard2CurveUI` 免 `ThUiFieldLabel`
  （全用 `ThUiFormLayout`、無手排列）；`thTentacleWaveUI` 免 `ThUiFormLayout`（舊手排
  版面；`ThUiOther` 以 `_WaveWindow` 繼承）；`thTentacleSpringUI` 免
  `ThUiFormLayout`／`thTrLabelF`（舊手排表單／標籤架構）。例外不是從必檢清單刪項目，
  模板與新工具仍須全部使用，非例外工具漏用會 FAIL；`template=True` 不套用例外。
- 尺寸全部乘 `pxSize` 或 `ThUiConfig.pxF(設計值)`（內距、間距、分隔線、spinner 寬、
  視窗初始／最小尺寸都算）；不要寫死 px，不要改 `ThUiConfig.pxSize`。
- 主題：只套在自建頂層視窗（`ThUiOther` 已呼叫 `ThUiConfig.applyThemeF(self)`）；
  **禁止** `QApplication.setStyleSheet`／`setPalette`（Maya 共用 QApplication）。不要
  在工具裡寫 `setStyleSheet` 覆蓋版型；唯一例外是狀態列文字色，且必須使用共用常數
  `STATUS_COLOR_OK = 'rgb(150,200,170)'`／`STATUS_COLOR_ERROR = 'rgb(220,150,140)'`，
  不要自訂第三種顏色或字重。
- 列停用時整列 `setEnabled(False)`（含 `ThUiFieldLabel` 才變灰）；清單高度滑桿固定
  在清單下方；點清單一節在場景以完整長路徑選取；按鈕用字依 `UI_STYLE.md` 對照表。
- 獨立視窗：`thShow<Name>WindowF()`／`thClose<Name>WindowF()` 用 `ThUiOther` 包同一個
  toolbox；標題含版本、property 記版本、重用／重建、`topLevelWidgets()` 清理，
  只關 `ThUiOther` 不關內嵌實例；只隱藏 `+`／`...`／`?` 三個按鈕，**不可隱藏 top
  標題列**（要與主工具「+」的完整 `ThUiOther` 一致，direct-run 也要看到 top title bar）。

### 回饋慣例（print 與框架 `thGetSysMessageF` 的實際邊界）

- **新工具規則（現行）**：一次性工具（按一下對目前選取做一次操作，例如髮片轉曲線、
  CV 點平滑、XGen guide 校正）**不要建立狀態列／結果框／日誌控件**，操作結果用
  `print` 輸出到 Maya Script Editor，固定加工具前綴：

  ```python
  TOOL_LOG_PREFIX = '[thNewTool]'

  def _printF(self, text):
      """一次性工具的回饋一律 print 到 Maya Script Editor，加工具前綴。"""
      lines = str(text or '').splitlines() or ['']
      for line in lines:
          print('%s %s' % (TOOL_LOG_PREFIX, line) if line else TOOL_LOG_PREFIX)
  ```

  成功／失敗／空選取都印出可讀訊息（從 `tr('key', p0=...)` 取字），不要靜默失敗。
  這條規則**不代表 print 會自動出現在 ThRigTools 主視窗的日誌框**；新工具 UI 與
  `ThUiOther` 的 print 只會到 Script Editor（見下方 decorator 邊界）。
- **場景安裝型**（會在場景掛節點／表達式／參數，例如 Spring／Wave）：才做狀態列；
  狀態列用 `ThUiLabelAnnotation`、放在相關 group box 之外（依 `UI_STYLE.md` 狀態區
  規則），狀態存 `('key', key, params)` 或 provider callback，`_renderStatusF()` 用
  `STATUS_COLOR_OK`／`STATUS_COLOR_ERROR` 著色並在 `_onLanguageChangedF()` 重算；
  驅動來源／唯讀狀態行用「標籤：內容」單行左對齊同色。版本提示屬一般提示，不要整行轉紅。

#### 框架 decorator 查證結果（2026-12-17）

主人記憶的「可以接收反饋到 UI 的裝飾器」確實存在，名稱是 `thGetSysMessageF`
（`ThRigTools/thRigToolsFiles/rig/_boot.py:107`），但它**只屬於舊 `rig/ui/toolboxes_*`
方法在 `ThUiMain` 主視窗內使用的機制**，不是新工具 UI 的通用回饋層：

- **正確用法（僅舊 rig 工具箱方法）**：`@thGetSysMessageF` 或
  `@thGetSysMessageF(uiName='ThUiMain')`（例：`rig/ui/toolboxes_1.py:188`）。
  它把被裝飾函式執行期間的 `stdout`／`stderr`（含 `print`）用 `redirect_stdout`
  收集，成功時以綠字 append HTML 到 `ThUiMain.instanceCls.log`
  （`rig/ui/main.py:88` 的日誌框）；沒有輸出時補 `rig.boot.message.execution_complete`；
  發生例外時把 traceback 以紅字 append 到同一個日誌框，且**吞掉例外**、回傳值照舊。
- **Host 邊界**：只對 `ThUiMain` 有效。`ThUiOther` 獨立視窗與新工具面板沒有
  `.log` 控件；decorator 用 `func.__globals__.get(uiName)`／模組屬性找 `ThUiMain`，
  新工具 UI 模組的 globals 沒有它，硬套會找不到 UI 而把錯誤 print 到 stdout；
  即使手動 import，主視窗沒開時 `instanceCls` 為 `None`，訊息會被直接丟掉。
- **作用域／執行緒限制**：`redirect_stdout` 是 process-global，只適合同步、單執行緒
  的短操作；不可用在背景執行緒、計時器回呼或非同步工作。輸出以未 escape 的 HTML
  插入，訊息含 `<`／`>` 時可能破壞日誌格式；它會吞例外，也不適合新的場景修改入口。
- **新工具不要做的事**：不要在 `th<Name>UI.py` 套 `@thGetSysMessageF` 或自建
  日誌框／狀態列「假裝接到 UI」；維持 `_printF`＋`[th<Name>]` 到 Script Editor。
  若主人要讓新工具輸出也顯示在 `ThUiMain`／`ThUiOther` 的日誌，需要先擴充框架
  decorator（支援指定 `ThUiOther` 的 log 或統一 log router）並經主人確認。

## 6. 禁止複製清單

- 不要複製或重貼框架類別（`ThUiToolBox`、`ThUiOther`、`ThUiFormLayout`、`ThUiFieldLabel`、
  `ThUiLabelAnnotation`、`ThUiSeparationLine`、`ThUiAppPushButton` 等）到新檔；也不要
  私有子類框架（`class _ThUi...`）繞過規則——需要新能力就回報框架。
- 不要複製主題 QSS／palette／顏色表／字重，不要 `QApplication.setStyleSheet`／`setPalette`，
  不要覆寫 `QGroupBox::title`、`subcontrol-position` 或自訂 `setStyleSheet`（狀態列共用色除外）。
- 不要硬寫中文或任何使用者可見的未翻譯字串；不要用 `%s`／`{}`／字串拼接做翻譯格式化；
  不要保存格式化後的字串當狀態；不要用 `currentText()` 當邏輯 id。
- 不要使用已移除的 `ThLanguage`、`QT_TRANSLATE_NOOP`、`QTranslator`、`.ts`／`.qm` 流程。
- 不要在 `ThRigTools/` 根目錄新增 `install_<tool>.py`、在正式 shelf 新增額外按鈕，或把
  `+`／重載邏輯抄成第三套：開發期預設直接用 UI 檔尾端 dev run 段（direct-run，呼叫共用
  `thDevRunUiF`→`thDevRunF`），**不需要安裝檔**；只有例外要把個別 UI 做成獨立安裝檔分享
  給別人，或需要 dev shelf 按鈕時，才用 `ThRigTools/dev/install_<Name>.py` 薄 wrapper 呼叫
  共用 `ThRigTools/dev/thDevInstall.py`（不複製 shelf／reload 邏輯、不改 `main.py`／共用
  `install.py`）。升格後若建過 wrapper 就刪掉並用 `thDevUninstallF` 移除 dev shelf 按鈕，
  正式安裝只走共用 `ThRigTools/install.py`，重載快取只維護 `_TH_INTERNAL_TOOLS` 一處。
- 不要把新工具的 UI 類別放進 `rig/ui/toolboxes_*.py` 或把核心放進 `rig/core_*.py`：
  會破壞 `test_contract.py` 的符號契約與 `RIG_PY_NAVIGATION.md`；核心不要 import `rig`。
- 不要在新工具核心重複定義已搬到 `thRigToolsFiles.shared` 的共用 helper
  （`readNotesF`／`writeNotesF` 等，名單由 `tests/test_legacy_guard.py` 維護）；也不要
  把 `rig/core_*.py` 的共用邏輯整段抄進單一工具——需要時先放 `shared/` 再由兩邊呼叫。
- 不要把 `docs/templates/` 的骨架放進 `thRigToolsFiles/`：安裝包會帶走，`test_i18n.py`
  也會把裡面的 literal key 當正式 key 掃描而轉紅。
- 不要寫死本地絕對路徑（使用者目錄、Maya 安裝目錄等）或 repo_guard 禁止的敏感字樣；
  文件與模板用 `<repo>` 佔位。不要把 `.smoke-evidence/`、本機 `.maya-version` 加進版控。
- 不要修改與工具無關的檔案，不要為了讓測試綠而改鬆 `test_contract.py`／
  `ui_snapshot.json` 的既有基準（新增面板才加新條目，不要刪既有條目）。

## 7. 常見陷阱（common pitfalls）

- **開發期直接改共用 `install.py`／`main.py`，或把舊 legacy `install_*.py` 整套複製
  回來**：原型未經確認前不要註冊正式分頁／正式 shelf；預設用 direct-run（在 Script Editor
  執行 UI 檔，尾端 dev run 呼叫共用 `thDevRunUiF`→`thDevRunF`）即可，不需要安裝檔。例外
  需要 dev shelf 按鈕或獨立 dev 安裝檔分享時，只用 `ThRigTools/dev/install_<Name>.py`
  薄 wrapper＋共用 `thDevInstall.py`，正式入口等升格才改。升格若建過 wrapper 忘了刪或
  忘了執行 `thDevUninstallF`，shelf 會殘留 `DEV ...` 按鈕，checker 的 promoted 模式也會
  抓殘留 wrapper。
- **漏改 `install.py`（升格時）**：只加 `main.py` 一行，拖 `install.py` 後舊快取仍在或舊獨立視窗
  沒關。記住 `_TH_INTERNAL_TOOLS`＋`_closeOldWindowsF()` 兩處都要；`test_installers.py`
  會用原始碼字串釘住。
- **在 `main.py` 檔頭 import 新 UI**：`thRigToolsFiles.rig.ui` 載入順序是 widgets →
  toolboxes → main，且外部 UI 模組會反向 import widgets，放檔頭容易循環匯入；放在
  `commonModeF`／`dynamicModeF` 函式內（現有 Hair／CV／Spring／Wave 都這樣）。
- **UI 檔 bootstrap 放在核心 import 之後／只放尾端 dev run 段／只靠單一判斷／把定位
  邏輯整段貼回 UI**：Maya Script Editor 直接執行 UI 檔時，頂部 `from . import th<Name>`／
  `from thRigToolsFiles import ...` 會先執行；若此時還沒把 repo 的 `ThRigTools` 加進
  `sys.path`，就會直接炸 `ModuleNotFoundError: No module named 'th<Name>'`，尾端
  `thDevRunUiF` 根本到不了。檔頭約 15 行精簡 `_thDevPrepareDirectRunF()` bootstrap 必須在
  **第一個 `thRigToolsFiles`／相對 import 之前**；不可只看 `__name__ == '__main__'` 或
  `not __package__`（persistent globals 可能殘留非 `__main__` 的 `__name__`／有值的
  `__package__` 或 stale `__file__`），也不可只信
  `$gLastFocusedCommandExecuter`（多分頁時可能指到別的分頁）；bootstrap 要用
  `__file__` 與 `cmdScrollFieldExecuter`／`lsUI` 列舉所有 Script Editor 分頁檔名，
  找到 repo 後載入共用 `ThRigTools/dev/thDevInstall.py` 的 `thDevPrepareDirectRunF`，
  由它完成 Script Editor 查詢、定位與去重（不再掃描鄰近資料夾，也不再用已載入模組／
  `getcwd`／`sys.path` fallback）。測試要在「無預先 sys.path、`__name__` 非 `__main__`／
  `__package__` 有舊值、`__file__` 缺失或 stale、多個 executer 且 focused 不是目前檔名、
  以及 Script Editor 查詢失敗但 `__file__` 有效」下實際 exec UI 檔；另外
  `File > Open Script` 會開新分頁並保留檔名，把內容貼到舊的無檔名分頁
  會讓執行分頁沒有檔名，是常見誤操作（若真的無法自動定位，ImportError 會提示用
  File > Open Script 或先跑一行 `import sys; sys.path.insert(0, r"<repo>\\ThRigTools")`）。
- **在 `__init__` 量標籤寬**：QSS 字型要第一次 show polish 才生效，欄寬會在第一次
  顯示時跳；量測放 `showEvent`（含預設隱藏列），語言切換 callback 也重跑。
- **停用只停下拉**：`ThUiFieldLabel` 不在同一列被停用就不會變灰；對整列
  `setEnabled(False)`，但本來就可在未安裝時操作的按鈕不要一起停用。
- **把狀態存成格式化後文字**：即時切語言會停在舊語系；存 key＋params 或 provider
  callback，`bindCallback` 持有 bound method 已做 weak 參照（`WeakMethod`），owner
  銷毀會自動解除；`ThUiOther.closeEvent` 也會 `deleteLater` 釋放 i18n 綁定，不要保留
  已關閉視窗的強參照或手動覆寫它的 `closeEvent` 而不呼叫 super。
- **忘了 catalog**：新增 `tr('x')`／`tr_key`／`title_key`／`label_key` 後只改 `zh_TW`，
  或 placeholder 三語不一致；先跑 `ui_i18n_check.py` 再跑 `new_tool_check.py`。
- **把測試 skip 當 PASS**：無 Maya／batch 模式下 GUI snapshot、寬度測試會 skip；
  要在 Maya GUI 或依測試檔指示開 offscreen QApplication 實跑，並把實際輸出貼進交付。
- **誤以為 print 會自動進主視窗日誌**：`thGetSysMessageF` 只作用於舊 `ThUiMain`
  工具箱方法；新工具 UI 的 `print` 只到 Script Editor，別套 decorator 也別自建
  日誌控件（邊界見 §5）。
- **快照漏更新**：新面板加進 `ThUiMain` 但 `ui_snapshot.json` 沒有它，舊測試仍會綠；
  升格時一併更新快照並跑 live-switch，確認新面板的所有綁定跟著三語切換。
- **文件漂移**：改了安裝方式或 i18n 流程要順手修 `docs/UI_STYLE.md`、`docs/tools/<name>.md`、
  `IMPORTABLE_TOOLBOX.md`、`README.md`；`test_new_tool_template.py` 會檢查 GUIDE 與
  模板／檢查器／入口文件的路徑連結存在。
