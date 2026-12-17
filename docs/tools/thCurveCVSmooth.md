# CV 點平滑（thCurveCVSmooth）

NURBS 曲線的 CV 元件 Laplacian 平滑，主要用在 Maya 2027 的 XGen Interactive Groom
guide 曲線微調：選一排 CV，每按一次平滑就往鄰居平均靠近一步。

## 入口

- 主工具：`install.py` 安裝的 shelf 按鈕 → `ThUiMain`「通用」分頁 → **CV 點平滑**。
- 獨立視窗（Script Editor，Python 分頁）：

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.thCurveCVSmoothUI as ui
ui.thShowCurveCVSmoothWindowF()
```

- 無 UI 核心：`thRigToolsFiles.thCurveCVSmooth.thSmoothSelectedCurveCVsF()`。

## 面板結構

- 工具箱展開標題：**CV 點平滑**。
- **平滑選項**（`QGroupBox`）：上方是強度 λ 與端點保護的 `ThUiFormLayout` 表單，
  中間是一條沿用鏡像工具框架控件 `ThUiSeparationLine('H')`（`QFrame#spLine` 共用
  QSS）的水平分隔線，下方是同一個框內的 **平滑選取**、**重置** 按鈕列。框線與
  標題都由 `thUiSectionF(self.layout, title_key='cvs.ui.curve_cv_smooth.smoothing_options')`
  建立（三語 JSON catalog 的語意 key），沿用共用樣式。
- **說明文字**：在「平滑選項」框外下方；沒有多餘的巢狀小標題，也不會為了單一
  按鈕列另開第二個框。之後要加同級功能（例如「平滑進階選項」）時，直接再呼叫
  一次 `thUiSectionF` 新增同層區塊即可。

## 操作

1. 在 Maya 選取一條或多條 NURBS 曲線的 CV 元件（例如 `guide_curve.cv[0:4]`）。
   只接受 CV 元件；整條曲線物件、mesh 或其他節點會被忽略。
2. 在面板設定 **強度 λ**（滑桿＋數值框，建議 0.05–0.8，預設 0.5；數值框顯示目前值）
   以及 **端點保護**（預設開啟）。
3. 按 **平滑選取**。每次按一下套用一次平滑，可重複點擊累積；一次 Ctrl+Z 還原一次。
4. 結果以 `[thCurveCVSmooth]` 前綴 `print` 到 Script Editor：影響曲線數、移動 CV 數、
   最大位移、λ 與端點保護狀態。

## 演算法

對每條曲線，把該曲線上選取的 CV 依索引排序，同步更新（全部使用更新前座標）：

```text
v_i <- v_i + (λ / 2) * (v_{i-1} + v_{i+1} - 2 * v_i)
```

- 只寫回選取的 CV；未選取的相鄰 CV 固定不動，只當邊界鄰居。
- **端點保護開啟**：曲線第一個（根端 index 0）與最後一個 CV 即使被選到也不移動。
- **端點保護關閉**：端點少了的一側視為停在端點自己（固定邊界），更新量為
  `(λ / 2) * (v_neighbor - v_endpoint)`；與內部公式同一個 λ/2 權重。
- 只有位移大於 `1e-10` 的 CV 會寫回；座標以世界座標讀寫，曲線在平移／旋轉的父群組下也正確。
- 整批寫入在同一個 undo chunk（chunk 名稱 `curveCvSmooth`）；不改 degree、spans、knots、
  CV 數、歷史或輸出連線；操作前後的 CV 選取狀態會還原。

## 限制

- 曲線索引相鄰視為線性，週期性（closed/periodic）曲線不做頭尾環狀鄰居。
- 不支援整條曲線物件選取，避免一次改到沒預期的整條曲線。
- 不做 XGen 專屬 API 操作；只改曲線 CV 位置，因此 XGen 對 guide 曲線的連線維持不變。
