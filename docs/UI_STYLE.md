# ThRigTools UI 樣式

本頁定義 UI 元件、版面、主題及三語。原型與整合走 [NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md)，驗收指令及範圍見 [WORKFLOW.md](WORKFLOW.md)。

## 1. 版面選型

| 版面 | 選用的共用元件 | 現有範例 |
| --- | --- | --- |
| 純表單 | `ThUiFormLayout` 搭配 `thTrLabelF`，由 Qt 對齊標籤欄 | [CV 點平滑](../ThRigTools/thRigToolsFiles/thCurveCVSmoothUI.py)、[髮片轉曲線](../ThRigTools/thRigToolsFiles/thHairCard2CurveUI.py) |
| 手排列 | `ThUiFieldLabel` 搭配欄位與水平 layout，可用 `thUiRowF` 處理列容器及間距。適用於滑桿加數值、按鈕和欄位同列等配置 | [觸手波動](../ThRigTools/thRigToolsFiles/thTentacleWaveUI.py)、[觸手跟隨](../ThRigTools/thRigToolsFiles/thTentacleSpringUI.py) |
| 混合 | 表單與手排列依各自慣例，僅在有該排版需求的區段使用 | [時間影格換算](../ThRigTools/thRigToolsFiles/thTimeFrameConvertUI.py) |
| 單動作面板 | 沿用 `ThUiToolBox`，以 `thUiButtonF` 放單一動作，需要成列才用 `thUiButtonRowF` | 無須額外建立欄位或表單 |

**必須**。從 `thRigToolsFiles.rig.ui.widgets` 取框架與 Qt 型別。屬性標籤靠右，結尾一個半形冒號 `:`。表單標籤的冒號寫入三語詞條，手排標籤交由 `ThUiFieldLabel` 補齊。有數列需要對齊時，於 `showEvent` 用實際字型量最寬標籤，包含隱藏列。切語言後重算。表單使用 Qt 內建欄寬計算。停用整列時連同標籤一起停用，仍可執行的操作維持可用。

**依需要**。相關參數和操作分成明確區段時用 `thUiSectionF`，同組按鈕放在該區段參數下方，需區隔時用 `ThUiSeparationLine('H')`。有說明或狀態再用 `ThUiLabelAnnotation`。既有 Spring／Wave 手排、Wave 的獨立窗子類與舊 toolbox 歷史版面在維護時保留，新增工具依這張表選元件，無需複製舊幾何、自有控件或框架。純表單與手排原先的檔名豁免，現由通用規則表示。

表單可用 `ThUiFormLayout(spacing=2, margins=0)` 和 `setFieldF(row, label, field)` 放單一控件或組合列。用 `thUiRowF` 建水平列，`thUiButtonRowF` 接同組操作。手排欄寬可用 `ThUiFieldLabel.alignColumnsF(labels)`，說明換行後的高度可用 `ThUiLabelAnnotation.fitHeightF()`，都在顯示、重排或切語言所需的時機量測。

## 2. 主題與尺寸

- 所有新增的非零固定尺寸、間距、內距、分隔線和視窗大小使用 `ThUiConfig.pxF(設計值)`，或沿用框架的 `pxSize` 換算。主題已換算的 QSS 數值維持單次縮放。應透過 UI Size 和框架 setter 調整全域倍率。
- `ThUiOther` 已套用共用主題。自建頂層窗用 `ThUiConfig.applyThemeF(widget)`。主題來源是 `thRigToolsFiles/th_theme.py` 和 `files/style/th_theme.qss`。全域 QApplication 的 palette／QSS 屬 Maya 共同資源。工具直接改樣式僅適用下列共用狀態色。
- 同區的滑桿數值框固定同寬並隨倍率縮放。標籤過長時把補充資訊移到 tooltip，避免壓短輸入區。清單需要高度滑桿時放在清單下方，再放清單操作。

## 3. UI 回饋與操作

一次性結果與場景安裝型狀態的適用情境見 [開發指南 §5](NEW_TOOL_GUIDE.md#5-核心結果與-ui-回饋)。場景安裝型的狀態放在相關群組框外，用 `ThUiLabelAnnotation`。唯讀狀態用同色、左對齊的「標籤：內容」一行。用既有正常／錯誤色 `STATUS_COLOR_OK`（`rgb(150,200,170)`）和 `STATUS_COLOR_ERROR`（`rgb(220,150,140)`），切語言時重算狀態。僅在需要重置等動作時加入對應按鈕。

| 動作 | 繁中用字 |
| --- | --- |
| 還原面板預設，場景原樣 | 重置 |
| 重掃已安裝效果 | 重新掃描 |
| 拆掉目前／全部安裝 | 移除／移除全部 |
| 首次建立或再次更新安裝 | 安裝 / 更新 |
| 套用一組數值 | 套用 |

有控制器鏈清單時，操作列在清單和高度滑桿下方，等寬排列「讀取選取」、「補齊下游」、「選取鏈」。清單可顯示短名，選取操作使用 item data 的完整路徑。

## 4. 三語與狀態

- 使用 `files/languages/{zh_TW,zh_CN,en}.json`，每個工具以同一個 ASCII 語意前綴搭配 `.core.*`、`.ui.*`，同步增加三語翻譯。用 named placeholder（如 `{count}`）及對應 kwargs。三語 key 集合、placeholder 和尾端冒號須一致，表單樣式仍採半形冒號。固定識別字、圖示與非譯文資料可保留原值。
- 用 `tr`、`tr_key`、`bindText`、`setKeyText` 和 `thTr*F` 取得／綁定譯文。動態文字保存 key＋params 或 provider，切語言時以 `bindCallback` 更新，保留使用者輸入。
- Combo／清單用 `addTrItem`、`addLabelItem`、`setItemKeyText` 等綁定。邏輯用 item data 的穩定 id 或 index。動態組合的 key 另有測試涵蓋。共用 i18n 採語意 key catalog，舊 Qt 翻譯 API 與檔案維持移除狀態。

## 5. 視覺驗收

- 在獨立原型驗證版面，再於正式整合檢查內嵌與 `+` 副本。至少看 UI Size 1、2，以及 `zh_TW`、`zh_CN`、`en` 即時切換。確認標籤、單位、按鈕和說明可讀，收合、隱藏、停用、長文及視窗縮放時可正常操作。
- 主工具在倍率 1 的面板內容以既有 281px 回歸測試驗證，倍率 2 依框架比例。檢查獨立窗與內嵌版各自的標題、間距、按鈕和捲動，確認切語言保留選取及資料。
- 對齊與不裁字須實際渲染。純 Python 檢查可攔下一部分禁止寫法與缺少的詞條，Maya GUI 或適用的 offscreen 測試用於視覺驗證。
