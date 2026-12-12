# TH_MAYA_TOOLS 後續優化計畫（ROADMAP）

> 2026-12-12：dd／removed_tool／removed_tool 已從 repo 移除；以下相關段落保留為當時紀錄，
> 需要舊版請 checkout tag `archive/pre-free-cleanup-20261212`。
>
> 建立 2026-11-09。**權威規則在頻道說明「Maya 工具開發」**，本檔只寫「接下來做什麼、怎麼算做完」。
> 現況：2026-11-12 觸手波動 UI 已完成（commit `edeb4f7`），HEAD 以 `git log -1` 為準；階段 0（索引）、階段 1（GUI 拆檔）、階段 2（Class 段拆分）全部完成並 push；L3 自動驗證工具可用；可 import 工具：`fk_select`、`thTentacleWave`（另有 UI：`thTentacleWaveUI`）。

## 已完成（不要再做）

- **階段 0**：`rig.py` 檔頭段落索引 ＋ `docs/RIG_PY_NAVIGATION.md`，352 個符號行號全對。
- **階段 1**：`rig.py` → `rig/` 套件 14 檔 31,514 行（`core.py` 14,697、UI 最大 2,553）。352 符號原文逐字不變、`dir(rig)` 394→394、`__all__` 388、py_compile 14/14。
- **階段 2**（2026-11-09，六批各自 commit／push）：`core.py` 的 Class 段 116 類拆成六個 feature 模組，搬 92 類／9,246 行，`core.py` 14,697 → **5,267** 行（只留 base 108 函數＋`ThLanguage`／`ThUiConfig`＋24 個孤兒）。新增 `core_ctrl` 387、`core_naming` 1,529、`core_skin` 963、`core_deform` 2,064、`core_anim` 2,146、`core_rig` 2,370 行。`dir(rig)` 394／352 符號／12 簽名／14 測試全程不變，每批 AST 逐字、py_compile、mutation、L3 12 張全過。commit：`a09f5ed`→`d38e333`→`9f7eb68`→`ed11ab1`→`a9d6bae`→`1d79e36`。
- **L3**：`docs/tools/l3_smoke.py` ＋ `.bat`，無人值守跑 Maya 產 12 張 PNG＋manifest（git HEAD／模組 sha256／PNG sha256），回 0／1。
- **任務 B**（2026-11-09，commit `275e9b7`）：三支安裝腳本 fallback 改指向現行路徑，3 檔各 1 行。
- **任務 A**（2026-11-09，commit `2f70e3d`）：`docs/CORE_SPLIT_ANALYSIS.md` ＋ `docs/tools/core_split_analysis.py`。結論：耦合只部分成立（116/234 被 toolbox 用到），建議方案 B（依賴收斂），階段 2 估 **3.32 人日（±30%）**。
- **任務 C**（2026-11-09，commit 見 git log）：`ThRigTools/tests/`，14 個測試（原 13 ok＋1 skip；2026-11-09 修 bug 後為 **14 ok＋0 skip**）、mutation 可轉紅，執行約 0.18 秒。
- **觸手波動 v4**（2026-11-11，commit `92560e9`）：表達式拿掉 `time`，動態只靠 `wavePhase`；`waveSpeed`／尾端釘點移除。
- **觸手波動 UI**（2026-11-12，commit `edeb4f7`）：`thTentacleWaveUI.py`（`ThUiOther` 獨立視窗＋`ThUiToolBox` 子類別）、`install_tentacleWave.py`（拖進 Maya 加 shelf 按鈕）、UI 契約測試 10 項、`l3_smoke_tw_ui.py` 畫面證據。順帶修掉 `thRemoveTentacleWaveF` 對「根控制器在世界層」的拆除失敗。
- **觸手波動 UI v2**（2026-11-12，commit `edeb4f7`）：`waveDirection`（正／反播放）、建立時可選主彎曲軸（鏈不是沿 X 時必用）、清空按鈕、數值框統一寬度；修掉「世界層根群組量不到鏈軸」與「命名空間節點會撞名／表達式建到根命名空間」；reference 節點改成明確擋下。測試 88/88。
- **dd 套件化（階段 B，2026-11-12 完成）**：`dd.py`（10,908 行、70 類＋2 函式）→ `dd/` 套件，9 支程式（不含 `ui/` 下 8 支則見下表），最大單檔 1,816 行。對外契約不變：`from thRigToolsFiles.dd import *` 仍是 461 個名字、`__all__` 不含子模組名、`dir(dd)` 只多 7 個子模組、`dir(removed_tool)` 仍 478。
  | 檔案 | 行數 | 類別 | 內容 |
  |---|---|---|---|
  | `dd/__init__.py` | 80 | 0 | 入口：星號 re-export＋`__all__`＋子模組注入 |
  | `dd/__main__.py` | 22 | 0 | `python -m thRigToolsFiles.dd` |
  | `dd/core.py` | 107 | 0 | `ddGetSysMessageF`、`thPoseDriverCleanJsonFileF` |
  | `dd/mh.py` | 1,878 | 15 | MetaHuman／表情 |
  | `dd/mocap.py` | 1,298 | 9 | mocap／Xsens／動作套用 |
  | `dd/arkit.py` | 773 | 7 | ARKit 與 blendShape 合併拆分 |
  | `dd/fbx.py` | 787 | 5 | FBX 匯出 |
  | `dd/ue.py` | 532 | 3 | UE 關節與雜項 |
  | `dd/ui/__init__.py` | 54 | 0 | UI 入口：7 個子模組 re-export＋`DdUiMain` 注入 |
  | `dd/ui/main.py` | 275 | 2 | `DdUiMain`（含 `_toolListF`）、`DdUiLogoShow` |
  | `dd/ui/tb_rig.py` | 770 | 5 | RIG 群組 |
  | `dd/ui/tb_face.py` | 1,816 | 11 | Face／Material 群組＋4 個 Modify 輔助類 |
  | `dd/ui/tb_adv.py` | 382 | 3 | ADV 群組 |
  | `dd/ui/tb_anim.py` | 645 | 3 | Anim 群組 |
  | `dd/ui/tb_ue.py` | 1,441 | 4 | UE／MetaHuman 群組 |
  | `dd/ui/tb_export.py` | 688 | 3 | Export 群組 |
  面板順序仍由 `DdUiMain._toolListF` 決定（21 個生效、4 個未掛載面板保留未刪）；免費版由 `_other/thCopyToDesktopF.py` 排除整個 `dd/` 資料夾。
- **已知未定義名（既有 bug，未修）**：`ThMirrorData`／`spPath`／`ThModifyAffectArkitAttr`／`yjhRivetJointLoopF`／`n`。這些名字在舊 `dd.py` 就沒有定義，按到對應路徑會 NameError；重構時刻意原樣保留、**不補**，因為補上會讓原本必炸的路徑默默不炸（那是行為改變，不是重構）。要修請另開單並先確認原意圖。
- **removed_tool 套件化（2026-11-12 完成，commit `efda9c8`）**：`removed_tool.py`（2,283 行、11 類＋4 函式）→ `removed_tool/` 套件 7 檔，最大單檔 1,035 行。對外契約不變：原 478 個名字逐名仍在、`__all__` 478 且不含子模組名、11 類＋4 函式與舊檔逐字相同（15 個單元 sha256 凍結在契約測試）。
  | 檔案 | 行數 | 內容 |
  |---|---|---|
  | `removed_tool/__init__.py` | 95 | 入口：星號 re-export＋`__all__`＋`REMOVED_TOOLUiMain`／`ThExportAbc` 注入 |
  | `removed_tool/__main__.py` | 23 | `python -m thRigToolsFiles.removed_tool` |
  | `removed_tool/core.py` | 157 | `removed_toolSysMessageF` 等 3 個工具函式 |
  | `removed_tool/namespace.py` | 300 | `ThNamespaceTool`／`ThReferenceCloner`／`ThSgMatSetNamespace` |
  | `removed_tool/abcExport.py` | 498 | `ThExportAbc`／`ThExportAbcNoUi`（檔名避開 stdlib `abc`） |
  | `removed_tool/bake.py` | 369 | `ThBakeDynToCtrlData`／`ThBakeDynToCtrl` |
  | `removed_tool/ui.py` | 1,035 | `REMOVED_TOOLUiMain`＋3 個工具架面板 |
  `namespace` ↔ `abcExport` 是雙向參照，靠套件層注入解循環，**類別原始碼一個字未改**。免費版排除由「檔案」改成整個 `removed_tool/` 資料夾，實測 157 檔不含 `dd/`／`removed_tool/`。L3 證據：`.smoke-evidence\removed_tool_20261112-152822`（HEAD `efda9c8`、7 項 PASS、5 張 PNG，模組與 PNG sha 全符；`docs/tools/l3_smoke_removed_tool.py` 含 `--break-log`／`--break-inject`／`--force-fail` 三個失敗鉤子）。

## 任務順序：B → A → C

3D 技術美術原建議 1→2→3；秘書改為 **B 先行**，理由：B 只需 0.5–1 小時、風險最低、且是使用者真的會踩到的 bug。A、C 相對順序不變。

> 2026-11-09：B、A、C 三項已完成。階段 2（Class 段拆分）已於同日完成並 push，六批各自 commit。
> `thTimeToFrameF` 與同型的 `thPrintUseNucleusF` 的 `sys.stdout.write` 型別錯誤已於 2026-11-09 修好（commit `0f0e18f`，測試改為驗實際輸出，基線變 14 ok／0 skip）。
> 「孤兒 24 類」已於 2026-11-09 盤點結案：**全部不是死碼**，它們是透過 UI 選單的指令字串呼叫（`rig/ui/toolboxes_1.py:206-211` 建按鈕、點擊 `eval(button[1])`），另有 4 類由 `removed_tool.py`／`dd.py`／`core.py` 直接呼叫。**不得批次刪除**；詳見 `CORE_SPLIT_ANALYSIS.md` 的更正註記。
> `thGetSysMessageF` 單一路徑重構：業主 2026-11-09 定案**本次不做**。若日後要做，須 C 級並逐個選單按鈕實跑——它就掛在同一條 eval 路徑上（`toolboxes_1.py:211`），改壞會影響全部選單按鈕。

### B. 修三支安裝腳本的舊路徑 fallback（估 0.5–1h，風險低）

**問題**：`install(free).py:14`、`install_DD.py:14`、`install_REMOVED_TOOL.py:14` 的 except 分支寫死已不存在的 `D:\PythonPj\...`。把安裝碼貼進 Maya Script Editor 執行時沒有 `__file__`，會落到這條死路徑。
（注意：`install_REMOVED_TOOL.py` 的舊值又多包了一層資料夾，三支的值不一致；已於拆成獨立 repo 時統一改成由 `__file__` 推算。）

**驗收**
1. 三個檔的 fallback 各自指向現行正確路徑（不要互相複製錯）
2. 模擬「無 `__file__`」情境實測：mayapy 以 `exec(compile(open(p,'rb').read().decode('utf-8'), p, 'exec'))` 執行（不經 import，`__file__` 不存在），確認 `TH_TOOLS_FILE_PATH` 正確且不拋例外
3. 找不到路徑時訊息要說清楚「期望路徑是什麼」，不要只印 Cannot find
4. 三個檔 `py_compile` 通過

### A. 量 `core.py` 耦合，決定階段 2 切法（估 1–2h，風險低，只讀不改）

**目的**：3D 判斷「耦合跟著工具箱走」，但還沒量過 class→toolbox 的實際對應。先量再切，避免 2–3 天切錯形狀。

**產出** `docs/CORE_SPLIT_ANALYSIS.md`
- 126 個 class／108 個頂層函數 → 被哪些 `rig/ui/toolboxes_*.py` 使用（次數）
- 建議模組切法（feature-first，對齊 toolbox）＋每個模組的行數估算
- 跨模組循環依賴清單（若有）

**驗收**：表格可查、每個建議模組的依賴列得出來、估時修正到 ±30%

### C. mayapy 行為測試（估 4–6h，風險低，不開 GUI）

**目的**：現在只有「搬对了」（AST 逐字比對），沒有「行為沒變」。沒有它，拆 Class 段只能靠人眼。

**位置**：`ThRigTools/tests/`（會隨工具一起散布，約 200–300 行，可接受。要改放 repo 根 `tests/` 需使用者同意）

**內容**
- 契約測試：import 成功、352 符號存在、關鍵函數簽名不變
- 行為測試：20–30 個 assert，挑不碰場景的純函數（`thTimeToFrameF`／`thListToMelF`／`thScaleValueRangeF`／`thGetFullNamespaceF` 這類）
- 「故意改壞要轉紅」的驗證（mutation 檢查），證明測試真的會失敗

**驗收**：全部通過、執行 < 30 秒、附「改壞一個函數 → 測試轉紅」的原始輸出

## 可 import 的獨立模組（無 UI）

| 模組 | 進入點 | 文件 |
|---|---|---|
| `thRigToolsFiles.fk_select` | `thSelectFkChainF()`／`thGetFkChainF()` | `docs/tools/fk_select.md` |
| `thRigToolsFiles.thTentacleWave` | `thAddTentacleWaveF()`／`thRemoveTentacleWaveF()`／`thGetTentacleWaveInfoF()`／`thGetWaveChainF()`／`thGetSelectedChainF()`／`thBuildWaveExpressionF()` | `docs/tools/thTentacleWave.md` |
| `thRigToolsFiles.thTentacleWaveUI`（有 UI） | `thShowTentacleWaveWindowF()`／`ThUiToolBoxTentacleWave` | `docs/tools/thTentacleWaveUI.md` |

- 索引：`docs/tools/IMPORTABLE_TOOLBOX.md`（新工具一律回這裡加一列）
- 案例產生器分離：`fk_select_cases.py` 只給測試／驗證用，不進公開模組
- 尚未接 UI：之後在 `ThUiMain` 加按鈕呼叫 `thSelectFkChainF()` 即可，模組不用改

## 下一步（2026-11-12 更新）

| # | 項目 | 狀態 |
| :-: | :--- | :--- |
| — | 觸手波動 **多層（2–4 層）** | **已完成**（`2a30d02`） |
| — | 觸手波動 **增減控制器免重跑** | **已完成**（`12a086a`；換目標的缺陷於 `2a30d02` 修） |
| — | 觸手波動 **每層三軸（tri）＋UI 重建按鈕** | **已完成**（`8d7847b`） |
| — | **`removed_tool.py` 拆套件** | **已完成**（`efda9c8`；GUI 煙霧測試 `.smoke-evidence\removed_tool_20261112-152822`） |
| — | 觸手波動 UI：停用灰化、↻ 縮窄、降層清屬性、預覽跑滿 N 層 | **已完成，待 commit**（2026-11-12；161 tests PASS） |
| — | **重名物件規則（短名 vs 絕對路徑）** | **已完成**（2026-11-15；`docs/WORKFLOW.md` §3，實測＋全 repo 掃描） |

- 舊場景相容用三條釘住：**legacy 表達式 2 層與 4 層逐位元相同**、**切回 legacy 逐位元回原文**、**rebuild／改層數不換驅動目標**（全套 153 tests）。
- L3 證據：`.smoke-evidence\tw_ui_20261112-150852`（HEAD `8d7847b`、53 項 PASS、9 張 PNG，sha 全符）。
- 重名物件：`.smoke-evidence\dupname_20261115\`（四種辨識法實測、`report.log` 283 行）；全 repo 掃描見 `docs/tools/scan_names.py`（正式碼 2,722 個呼叫點：一定壞 260、可能壞 2,435、安全 27），清單在驗收者 `name_audit_20261115\rows.csv`。本輪**只建立理解，不改程式**；交付關卡為「改到的檔 broken = 0」，存量分批收斂。
- **A 觸手波動 UI 併進 `ThUiMain`：暫緩**（使用者：工具仍在優化中）。
- **B soft IK：已移除**（使用者：這類綁定自行手動處理）。
- 已知限制：三軸只支援 `rotate`（`translate` 指定 tri 會 `ValueError`）；只用 `groups=` 建的無法自動跟隨 DAG；舊 meta 沒有 `groupSuffix`；10 節以上長鏈未量；`wave*AxisMode` 按需建立（沒有就是 legacy）。

## 不在這輪

- ~~**Class 段拆分**~~：已於 2026-11-09 階段 2 完成（見上面「已完成」）。
- **`thGetSysMessageF` 改用單一路徑找 UI**（設計債，2h）：另開單
- **其他平台工具與其他專案**：範圍外
- **`_other/ThQtTranslationManager.py` 舊路徑**：範圍外，只記錄

## 停損

- 任一項超過估時 **1.5 倍** → 停下來回報，不硬撐
- 同一問題改兩次不過 → 回報
- 任何一項要動到範圍外檔案 → 先問

## 每項的驗收級別

| 任務 | 級別 | 理由 |
|---|---|---|
| B | B（L1＋L2＋1 樣本） | 改 3 行路徑，風險低但要看實測 |
| A | B（L1＋L2＋1 樣本） | 只讀不改，重點是表格正確性 |
| C | C（三層全做） | 以後要當回歸依據，測試本身錯了比沒有更糟 |
