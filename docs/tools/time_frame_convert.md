# 時間／影格換算（TimeFrameConvert）

把「時：分：秒：影格」與總影格數互換的純計算工具，也是舊工具拆解 Phase 1 的
第一個試點。核心檔是 `ThRigTools/thRigToolsFiles/thTimeFrameConvert.py`，UI 檔是
`thTimeFrameConvertUI.py`；兩者都不依賴場景狀態，換算邏輯與舊
`ThFrameToTime`／`thTimeToFrameF` 相同。

## 入口

- 主工具：`ThRigTools/install.py` 的 `TH RIG TOOLS` shelf 按鈕 → `ThUiMain`
  「動畫」分頁 → **時間／影格換算**（位於「對位並 KEY」之後、「Solver display」之前）。
- 獨立視窗（Script Editor，Python 分頁）：

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.thTimeFrameConvertUI as ui
ui.thShowTimeFrameConvertWindowF()      # 關閉用 ui.thCloseTimeFrameConvertWindowF()
```

- 無 UI 核心（純 Python 可跑，不輸出 stdout）：

```python
import thRigToolsFiles.thTimeFrameConvert as tfc

tfc.thTimeToFrameF(hour=1, minute=24)   # -> 151200（驗證失敗丟 ValueError）
r = tfc.thTimeToFrameResultF(hour=1, minute=24, addFrame=4)
# r = {'status': 'ok', 'ok': True, 'frame': 151204, 'text': '151204',
#      'fps': 30, 'add_frame': 4, 'parts': [1, 24, 0, 0],
#      'message': '<三語訊息>'}
r = tfc.thFrameToTimeF(151200)          # fps 預設 30
# r['status'] == 'ok'、r['parts'] == [1, 24, 0, 0]、
# r['text'] == '1:24:0:0'、r['message'] == '<三語訊息>'
```

## 核心契約

- `thTimeToFrameF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0)`
  回傳換算後的影格數（int／float 型別依輸入決定，與舊算式逐字一致）；輸入非
  有限數值或 `fps <= 0` 時丟 `ValueError`（訊息來自 `time_frame_convert.core.*`）。
- `thTimeToFrameResultF(...)` 與 `thFrameToTimeF(frame, fps=30)` 不丟例外、不輸出
  stdout，一律回傳含 `status`／`ok`／`message` 的 dict；失敗狀態為
  `invalid_fps`、`invalid_frame`、`invalid_time_part`，成功時提供 `frame`／`text`／
  `parts`（影格→時間另有 `[hour, minute, second, 餘格]`）。
- 保留舊行為：負數與小數影格、負數時間、fps 預設 30；舊 `rig` 介面
  `rig.thTimeToFrameF(...)` 與 `rig.ThFrameToTime` 仍維持原簽名與 stdout 行為，
  內部只呼叫新核心的內部換算函式，不複製算式。
- 模組只依賴標準庫與 `i18n.tr`，不 import `rig`／Qt、不碰 Maya 場景。

## 面板結構

- 工具箱展開標題：**時間／影格換算**（主工具列右上角 `+` 由 `ThUiOther` 另開副本）。
- **影格 → 時間**（`thUiSectionF`）：`ThUiFormLayout` 的影格數、FPS 兩列＋
  `ThUiSeparationLine('H')`＋「影格轉時間／重置」按鈕列（`thUiButtonRowF`）。
- **時間 → 影格**（`thUiSectionF`）：手排列 `ThUiFieldLabel`＋時／分／秒／格四個
  數值框、FPS 與加格表單列＋分隔線＋「時間轉影格」按鈕列。
- **說明文字**：`ThUiLabelAnnotation` 在區段外，依視窗寬度換行補高。
- 沒有狀態列／結果框／日誌控件；結果用 `[thTimeFrameConvert]` 前綴 `print` 到
  Maya Script Editor（`TOOL_LOG_PREFIX`）。框架的 `thGetSysMessageF` 只適用舊
  `ThUiMain` 工具箱方法的日誌框，不涵蓋本工具或 `ThUiOther`（見
  `docs/NEW_TOOL_GUIDE.md` §5）。
- 所有尺寸走 `ThUiConfig.pxF()`／`* ThUiConfig.pxSize`；語系 key 前綴
  `time_frame_convert.core.*`／`time_frame_convert.ui.*`，三語 JSON catalog 同步。

## 操作

1. 在「影格 → 時間」輸入影格數與 FPS，按 **影格轉時間**，Script Editor 會印出
   `時:分:秒:影格`。
2. 在「時間 → 影格」輸入時／分／秒／影格、FPS 與加格，按 **時間轉影格**，印出
   換算後的總影格數。
3. **重置** 只把兩邊欄位還原成預設（影格 0、FPS 30、加格 0），不動場景。
4. 也可以直接呼叫 `tfc.thTimeToFrameF()`／`tfc.thTimeToFrameResultF()`／
   `tfc.thFrameToTimeF()` 在腳本內使用。

## 測試

- 核心純 Python 測試：`ThRigTools/tests/test_time_frame_convert.py`（合法值回歸、
  負數／小數／超大值、錯誤訊息、不依賴 stdout）。
- 舊 rig 相容測試：`test_rig_smalltools.py`、`test_behaviors.py`、`test_contract.py`
  （`thTimeToFrameF` 簽名不變）。
- 靜態與 catalog：`python docs/tools/new_tool_check.py thTimeFrameConvert --stage promoted`、
  `python docs/tools/ui_i18n_check.py`、`python ThRigTools/tests/test_i18n.py`、
  `test_legacy_guard.py`。
- UI 寬度：`tests/test_ui_panel_widths.py`（pxSize=1 需小於主內容寬 281px、pxSize=2
  跟著放大）；面板快照：`tests/fixtures/ui_snapshot.json` 只更新此面板 entry。
- 未驗風險：舊 UI 的整數 FPS 欄改成可輸入小數（例如 23.976）；新面板版面與舊面板
  不同（已依 UI_STYLE 重排），其餘舊工具不受影響。
