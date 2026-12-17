# XGen 曲線一鍵校正（thXGenGuideFix）

把目前選取的一條 XGen guide／work curve 做一次校正，並同步 dynamic guide 連線
與 Density Mask。核心檔是 `ThRigTools/thRigToolsFiles/thXGenGuideFix.py`，UI 檔是
`thXGenGuideFixUI.py`；幾何與 mask 邏輯移植自已驗證的單檔工具
`xgen_guide_fix_tool.py` v0.3（演算法與門檻值沒有改動）。本頁對應
`docs/tools/IMPORTABLE_TOOLBOX.md` 的 UI 工具表。

## 入口

- 主工具：`ThRigTools/install.py` 的 `TH RIG TOOLS` shelf 按鈕 → `ThUiMain`
  「通用」分頁 → **XGen Guide 校正**。
- 獨立視窗（Script Editor，Python 分頁）：

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.thXGenGuideFixUI as ui
ui.thShowXGenGuideFixWindowF()      # 關閉用 ui.thCloseXGenGuideFixWindowF()
```

- 無 UI 核心：

```python
import thRigToolsFiles.thXGenGuideFix as xgf
result = xgf.thFixSelectedCurveF()              # 用目前選取＋預設值
print(result['report'])
xgf.thFixSelectedCurveF(xgen_dir=r"<xgen_dir>",
                        scalp_shape="SCALP_growShape")
xgf.thCorrectCurveF(shape="guide_curve|curveShape")   # 只做幾何校正
```

## 面板結構

- 工具箱展開標題：**XGen Guide 校正**（主工具列右上角 `+` 由 `ThUiOther` 另開副本）。
- **校正選項**（`thUiSectionF` 建立的 `QGroupBox`）：`ThUiFormLayout` 參數表
  （頭皮形狀、Root 淨空、曲線淨空、Mask 半徑）＋手排列 `ThUiFieldLabel`
  ＋XGen 目錄欄（`QLineEdit`，留空＝從場景檔所在資料夾推導）＋
  `ThUiSeparationLine('H')` 水平分隔線＋**校正並同步髮絲**／**重置** 按鈕列
  （`thUiButtonRowF`）。按鈕列在選項框內。
- **說明文字**：`ThUiLabelAnnotation`，在框外下方，依視窗寬度換行並補高度。
- 沒有狀態列／結果框／日誌控件；操作結果用 `[thXGenGuideFix]` 前綴 `print` 到
  Maya Script Editor（`TOOL_LOG_PREFIX`），內容含曲線、目標、類型、幾何校正統計、
  mask 變更與備份路徑、baseline 警告。框架的 `thGetSysMessageF` 只適用舊
  `ThUiMain` 工具箱方法的日誌框，不涵蓋本工具或 `ThUiOther`（詳見
  `docs/NEW_TOOL_GUIDE.md` §5）。

## 操作

1. 在場景中選取**一條** NURBS 曲線（原本的 work curve，或複製出來調整好的新曲線），
   按 **校正並同步髮絲**。
2. 工具會依原工具流程處理：
   - Root CV0 吸附頭皮 `SCALP_grow` 表面外 `Root 淨空`（預設 0.08 cm）。
   - 曲線穿入頭皮的 CV／取樣點推回 `曲線淨空`（預設 0.08 cm）。
   - 尚未接入 description 的 dynamic guide：移入對應的 `XGEN_<Part>_guides_grp`，
     連到 `xgmCurveToSpline.inputCurves` 下一個 index，並在 Density Mask 新 root
     周圍半徑 `Mask 半徑`（預設 1.0 cm）補生長區。
   - 已連接的 work curve：root 有搬動時，對照 baseline 舊 root 移除未被其他 root
     覆蓋的舊 mask 白面，並補新 root 附近白面。
   - Mask 修改前備份到 `<xgen_dir>/mask_backups/`；baseline 更新到
     `<xgen_dir>/tools/xgen_guide_roots_baseline.json`。
   - 更新 XGen preview；**不自動存檔**。
3. `XGen 目錄` 留空時使用目前場景檔所在資料夾（此專案即 `...\XGen`）；也可直接輸入
   或呼叫核心時傳 `xgen_dir=`。頭皮 shape 預設 `SCALP_growShape`，可改欄位或
   `scalp_shape=`。
4. **重置** 只還原這一頁的選項，不動場景，也不刪除已改的曲線或 mask。

## 測試與限制

- 核心與 UI 測試：`ThRigTools/tests/test_xgen_guide_fix.py`（合成頭皮球＋真實
  `xgmSplineBase`／`xgmModifierGuide`／`xgmCurveToSpline`／`file` 節點鏈；涵蓋
  幾何校正、undo、baseline、mask 新增／移除與備份、新舊 guide 一鍵流程、UI 表單
  對齊／分隔線／按鈕在框內／print 回饋／獨立視窗重用與關閉／即時語系切換／無硬寫中文）。
- UI 寬度回歸：`ThRigTools/tests/test_ui_panel_widths.py`。
- 寫出的 mask PNG 為 8-bit 灰階、2048×2048。原工具使用 Pillow；目前 Maya 2027
  mayapy 沒有 Pillow，核心改成「有 PIL 時走原 PIL 路徑，沒有時用 numpy＋stdlib
  PNG 解碼、掃描線填色、3×3 最大值與 sigma=1.2 可分離高斯的內建 fallback」，
  確保無 Pillow 也能執行；fallback 的像素結果與 PIL 可能有些微差異（白面判定與
  視覺結果一致，備份仍先存原檔）。
- Mask PNG、mask 備份與 baseline JSON 的檔案寫入**不在 Maya undo 範圍**（原工具
  相同）；按 Ctrl+Z 只還原曲線 CV、parent、guide 連線等場景操作。
- 原 `xgen_guide_fix_tool.py` 把 XGen 目錄寫死在本機；移植後改為場景資料夾推導／
  參數指定，不寫死本機路徑，其餘邏輯保留。
- 未在真實 XGen 髮絲場景（132 MB 以上、566 條 guide）上做完整操作實測；已用合成
  XGen 節點鏈與空白場景驗證核心／UI，真實場景的 XGen preview 與 mask 貼圖更新仍
  需在實際專案場景確認。
