# 髮片轉曲線（thHairCard2Curve）

把選取的髮片 mesh 卡片沿長軸抽出一條置中 NURBS 曲線，輸出到
`<mesh>_NURBS_grp`／`<prefix>_guide_##`，可直接餵給 XGen Interactive Groom 的
Guide。核心檔是 `ThRigTools/thRigToolsFiles/thHairCard2Curve.py`，UI 檔是
`thHairCard2CurveUI.py`；本頁對應 `docs/tools/IMPORTABLE_TOOLBOX.md` 的 UI 工具表。

## 入口

- 主工具：`ThRigTools/install.py` 的 `TH RIG TOOLS` shelf 按鈕 → `ThUiMain`
  「通用」分頁 → **髮片轉曲線**。
- 獨立視窗（Script Editor，Python 分頁）：

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.thHairCard2CurveUI as ui
ui.thShowHairCard2CurveWindowF()      # 關閉用 ui.thCloseHairCard2CurveWindowF()
```

- 無 UI 核心：

```python
import thRigToolsFiles.thHairCard2Curve as h2c
h2c.thConvertSelectedHairCardsF(samples=12, min_len=3.0, orient="y")
h2c.thSelectCurveEndpointCVsF(end=h2c.CURVE_END_HEAD)
```

## 面板結構

- 工具箱展開標題：**髮片轉曲線**（toolbox 的 `label_key` 由語意 key
  `hair.ui.hair_card2_curve.hair_card_2_curve` 綁定，主工具列右上角 `+` 由
  `ThUiOther` 另開副本小視窗）。
- **轉換選項**（`thUiSectionF` 建立的 `QGroupBox`）：`ThUiFormLayout` 參數表
  （每條點數、最短長度、髮根方向、scalp 物件、檔名前綴）＋ `ThUiSeparationLine('H')`
  水平分隔線＋**轉換選取**、**重置** 按鈕列（`thUiButtonRowF`）。按鈕列與表單
  在同一個框內；scalp 列是唯讀欄位＋「用選取」小按鈕的組合控件。
- **說明文字**：`ThUiLabelAnnotation`，在框外下方，會依視窗寬度換行並補高度。
- **曲線頂點選取**（另一個 `thUiSectionF` 框，固定在面板最底部）：**選取頭頂點**、
  **選取尾頂點** 兩顆等寬按鈕，把目前選取的 NURBS 曲線換成頭／尾 CV。
- 沒有狀態列／結果框；操作結果用 `[thHairCard2Curve]` 前綴 `print` 到 Maya
  Script Editor（`TOOL_LOG_PREFIX`），包含每張 mesh 的失敗原因與總計。

## 操作

1. 在 Maya 選取髮片 mesh（可多選），按 **轉換選取**。
2. 可先調參數：每條點數（預設 12）、最短長度（預設 3.0，場景單位，較短跳過）、
   髮根方向（`y` 較高的一端／`scalp` 靠近 scalp 物件／不調整）、scalp 物件、
   檔名前綴（留空用 mesh 名稱推導）。
3. 在獨立視窗首次開啟且欄位仍是預設值時，若場景單選一個非髮片 mesh，會自動把
   該 mesh 填成 scalp；嵌入主工具時不做自動填入，手動按過「用選取」後也不再覆蓋。
4. **重置** 只還原這一頁的選項，不動場景也不刪已建立的曲線。

## 測試與限制

- 核心與 UI 測試：`ThRigTools/tests/test_haircard2curve.py`（幾何行為、端點選取、
  `ThUiFormLayout` 欄位對齊、按鈕在選項框內、無硬寫中文、install.py 去重與清舊窗）。
- UI 寬度回歸：`ThRigTools/tests/test_ui_panel_widths.py`；GUI 快照與即時語系切換：
  `test_ui_snapshot_gui.py`。
- 限制：卡片幾何以 mesh shell 與邊界推導中軸；極短／退化卡片可能被略過；輸出群組
  命名沿用 `<mesh>_NURBS_grp`／`<prefix>_guide_##`，不覆寫既有曲線。
