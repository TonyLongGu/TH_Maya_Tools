# 階段 2：Class 段拆分執行計畫

> 建立 2026-11-09。**權威規則在頻道說明「Maya 工具開發」**；本檔只寫「這一階段怎麼做、怎麼算做完」。
> 上游依據：`docs/ROADMAP.md`（任務順序）與 `docs/CORE_SPLIT_ANALYSIS.md`（耦合量測，609 行）。
> 起點：HEAD `556060e`（即本計畫所在的 commit）。**回滾點就是 `556060e`。**

> **2026-11-09 狀態：已完成（六批全部驗收並 push）。** 實際結果：
> `core.py` 14,697 → **5,267** 行；新增 `core_ctrl.py` 387、`core_naming.py` 1,529、`core_skin.py` 963、
> `core_deform.py` 2,064、`core_anim.py` 2,146、`core_rig.py` 2,370（後兩者含表頭順序說明）。
> commit：`a09f5ed`（ctrl）→ `d38e333`（naming）→ `9f7eb68`（skin）→ `ed11ab1`（deform）→
> `a9d6bae`（anim）→ `1d79e36`（rig）。`dir(rig)`=394、352 符號、12 簽名、14 測試全程不變。
> 實際做法的兩處偏離（已核准）：①feature 模組表頭用 `from .core import *`（不是 `core_base`）；
> ②`__init__.py` 的相容層改成通用注入（feature→core／feature↔feature／ui→feature），每批只加三個字串。

---

## 0. 開工前必須先決定的事（使用者拍板）

| # | 事項 | 選項 | 建議 |
|---|---|---|---|
| 1 | 要不要做階段 2 | 做／不做／先只做一批試水 | 先做「第 1 批：core_ctrl」驗證流程，再決定要不要走完 |
| 2 | 切法 | 方案 A（純 toolbox 主導，15 對雙向依賴）／**方案 B（依賴收斂，9 對循環）** | **B** |
| 3 | 孤兒 24 類怎麼處理 | **留原位不動**／一併搬／刪除 | **留原位**（刪除屬不可逆，另案、需使用者同意） |

決定之後，把結論寫回 `docs/ROADMAP.md` 那行，再開工。

---

## 1. 現況基線（都是實測值，驗收時要能重現）

| 項目 | 數值 | 來源 |
|---|---|---|
| `rig/` 檔數 | 14 | AST 實測 |
| 頂層符號 | 240 class ＋ 112 函數 ＝ **352** | AST；與 `docs/RIG_PY_NAVIGATION.md` 列數一致 |
| `dir(rig)` 非 dunder | **394** | 階段 1 驗收值 |
| Class 段 | `core.py` 2,788–13,612，**10,825 行**、116 類 | AST |
| 要切的類 | **92 類／9,246 行** | 方案 B |
| 孤兒類 | **24 類／1,339 行** | 無 toolbox 也無 core 引用 |
| 循環依賴 | **9 對**（feature 之間 6 對） | `CORE_SPLIT_ANALYSIS.md` §6 |
| 跨段函數 | **9 個頂層函數、10 次引用** Class 段類別 | AST |
| 回歸測試 | 14 個測試（當時 13 ok＋1 skip；修 bug 後為 **14 ok＋0 skip**）、**0.19 秒** | `tests/run_tests.py` |
| 估時 | **3.32 人日（±30%＝18.6–34.5 人時）** | `CORE_SPLIT_ANALYSIS.md` §7 |

---

## 2. 目標佈局（方案 B）

`core.py` 只切 Class 段，頂層函數全部留在 `core_base`：

| 模組 | 類數 | 行數 | 備註 |
|---|---|---|---|
| `core_ctrl` | 3 | 378 | 最小，當第一批試水 |
| `core_skin` | 15 | 930 | |
| `core_naming` | 18 | 1,490 | 與 base 有 1/33 循環 |
| `core_deform` | 18 | 2,025 | |
| `core_anim` | 18 | 2,101 | |
| `core_rig` | 20 | 2,322 | 與 base 有 13/58 循環，最大 |
| `core_base`（原檔） | 0 | 3,615 | 108 個頂層函數＋`ThLanguage`／`ThUiConfig` |
| 孤兒（留在原檔） | 24 | 1,339 | 不搬不刪 |

依賴方向：**feature → base** 為主。已知 9 對循環，處理手段只有兩種：
1. 把少數類別改歸屬（微調 1–2 類）；
2. 循環點用**函式內 import**（不要模組層互相 import）。

---

## 3. 執行順序（一批一個 commit，出錯只回退一批）

| 批 | 內容 | 預估 |
|---|---|---|
| 1 | `core_ctrl`（3 類／378 行）＋建立 `core/` 套件骨架與 `__init__` re-export 方式 | 0.4 人日 |
| 2 | `core_naming`（18 類／1,490 行）— **提前**，它與 deform／anim／skin 都有循環，早做早暴露 | 0.5 |
| 3 | `core_skin`（15 類／930 行） | 0.5 |
| 4 | `core_deform`（18 類／2,025 行） | 0.5 |
| 5 | `core_anim`（18 類／2,101 行） | 0.5 |
| 6 | `core_rig`（20 類／2,322 行）＋收拾剩下的 feature 循環 | 0.7 |
| 7 | 全套驗收（C 級）＋文件更新 | 0.5 |

順序理由：第 1 批最小、無循環，用來驗證流程；第 2 批挑循環最多的一個，讓「最難的部分」在還有回退空間時先爆出來，不要拖到第 6 批才發現。

第 1 批做完就要停下來回報一次：流程若不順，立刻停損，不要一路做到第 6 批。之後每批各自 commit，出錯只回退那一批。

---

## 4. 每一批的固定步驟（SOP，不得跳步）

1. **取原文**：用 AST 從 `core.py` 取該類別的 `ast.get_source_segment`，逐字寫入新檔（**不要重打、不要格式化**）。
2. **建檔**：新模組表頭 `from .core import *`（實作採用；`core.py` 檔名不變，沒有另立 `core_base`），必要時加 `from . import ...`。
3. **刪原段**：從 `core.py` 移除同一段，確認 `ast.dump` 與搬移前一致。
4. **re-export**：`rig/__init__.py` 照現行方式把新模組納入；**順序固定 base → feature → ui**，每步都跑一次 import，避免半初始化。`from rig import *` 與 `dir(rig)` 不變。
5. **即時檢查**：`py_compile` 全部檔案 → 跑 `tests/run_tests.py` → 必須 `status=PASS`、`fail=0`。
6. **commit**：一個批次一個 commit，訊息寫「refactor: core_ctrl 拆出（階段 2 第 N 批）」。

---

## 5. 驗收門檻（C 級，逐項打勾，缺一不放行）

| # | 項目 | 標準 |
|---|---|---|
| 1 | 符號零差異 | `dir(rig)` 非 dunder ＝ **394**；頂層符號 ＝ **352**（240 class＋112 func） |
| 2 | 簽名不變 | `tests/test_contract.py` 的 12 個簽名全綠 |
| 3 | 逐字搬移 | 每個搬走的類別 `ast.get_source_segment` 與原檔逐位元相同 |
| 4 | 行為不變 | `tests/run_tests.py` → `status=PASS`、`fail=0`、`error=0`；測試本身仍 < 30 秒 |
| 5 | 測試還有效 | mutation 兩個模式仍能轉紅（exit 1） |
| 6 | 編譯 | 全部 `.py` `py_compile` exit 0 |
| 7 | GUI 沒壞 | `docs/tools/l3_smoke.bat` 回 0、`manifest.summary.status=PASS`、12 張 PNG 逐張人眼核 |
| 8 | 圖譜 | update 後節點數 A→B 合理（只增不該減），無散落檔 |
| 9 | 工作區 | `git status` 只有本批預期的檔案 |

驗收方式照頻道說明：3D 自驗（L1）＋秘書實跑（L2）＋證據包與截圖（L3）。**3D 不得自稱驗收通過。**

---

## 6. 風險與停損

| 風險 | 觸發訊號 | 處理 |
|---|---|---|
| 循環依賴打結 | 同一對循環改兩次仍無法收斂 | 停下來回報，改歸屬或改切法，不硬改 |
| 匯出漏掉 | `dir(rig)` ≠ 394 或 `tests` 紅 | 立刻回退該批 commit，不往下做 |
| 搬錯段 | AST 逐字比對有差異 | 回退重搬，不手改 |
| 估時失控 | 單批超過原估 1.5 倍，或累計 > 34.5 人時 | 停下回報，重新估 |
| 孤兒忍不住想動 | 想順手刪孤兒類 | **禁止**，刪除要使用者同意、另案處理 |

---

## 7. 不做什麼

- 不動本 repo 以外的任何專案。
- 不改 `_other\ThQtTranslationManager.py`（範圍外，只記錄）。
- 不修 `thTimeToFrameF`（`core.py:1172` 已知 bug，另開單）→ 已於 2026-11-09 修好（commit `0f0e18f`，連同同型的 `thPrintUseNucleusF`）。
- 不做 `thGetSysMessageF` 單一路徑重構（另開單）。
- 不刪孤兒 24 類、不改任何對外名稱。
- 不在同一批裡混「拆檔」與「修 bug」。

---

## 8. 開工檢查清單

- [ ] 使用者已拍板 §0 三項決定，並寫回 `docs/ROADMAP.md`
- [ ] `git status -sb` 乾淨、HEAD 與 origin 同步
- [ ] `tests/run_tests.py` 現況 `PASS`（基線綠燈）
- [ ] 已讀 `docs/CORE_SPLIT_ANALYSIS.md` §5（切法）與 §6（循環）
- [ ] 3D 已回報「本批要動哪些檔＋估時」，秘書同意
