# 開發與驗收

先確認變更範圍與現有工作樹。工具原型到正式註冊見 [NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md)，版面與三語的驗收條件見 [UI_STYLE.md](UI_STYLE.md)。本頁以可驗證的行為與風險決定驗收範圍。

## 分級與指令

所有改動都須自查需求、diff 和受影響契約。正式發行前保留機械檢查、執行者自審和獨立驗收。

| 變更 | 必須驗證 |
| --- | --- |
| 文件、註解 | 檢查連結、路徑、指令、範本與實際程式一致。若改到規範或範本，跑對應純 Python 測試與檢查器。 |
| 純計算或不需 Maya 的工具 | 跑對應純 Python 行為測試，保護既有 API、簽章與資料契約。 |
| Maya 核心或新 UI 原型 | 跑對應核心／場景測試。原型加上獨立開啟、正常匯入、重跑、閉窗與版面驗證。有新 UI 時做獨立驗收。 |
| 正式整合、跨模組或改既有行為 | 走下節正式驗收，跨模組及既有行為改動須使用者確認。 |

在 repo 根執行與改動有關的純 Python 檢查。指令中的 `thExample` 換成實際模組名。

```sh
python docs/tools/repo_guard.py
python docs/tools/ui_i18n_check.py
python ThRigTools/tests/test_i18n.py
python ThRigTools/tests/test_new_tool_template.py
python docs/tools/new_tool_check.py thExample --stage prototype
python docs/tools/new_tool_check.py thExample --stage promoted
```

- 語法基線 Python 3.10，正式發行跑 `python -m compileall -q ThRigTools _other docs`。目前 CI 涵蓋 Python 3.10／3.11 語法與 repo guard。
- 依需要直接跑純 Python 測試檔，例如 `python ThRigTools/tests/test_time_frame_convert.py`。直接以套件名載入 `ThRigTools.tests` 會初始化 Maya。
- 涉及 Maya 場景名稱時，用實際選定版本的 `mayapy docs/tools/scan_names.py ThRigTools --csv <輸出路徑>`，確認改到的檔案 `broken=0`。測試指令、版本、結果與 skip 原因寫入交付。證據可放未版控的 `.smoke-evidence/<主題>_<日期>/`。

## Maya 環境

以 `python docs/tools/maya_env.py --check` 確認版本、來源及能否執行 L3。優先順序為交付指定版號、`MAYAPY`／`MAYA_EXE`、本機 `.maya-version`、唯一已安裝版本。多個候選且未指定時確認一次，可用 `--pin <版號>` 存本機預設。以解析出的執行檔執行 Maya 工具。腳本和文件用可解析路徑或佔位，`.maya-version` 留在本機。

測試使用獨立 Maya 程序、測試偏好及空場景或副本。啟動前為該程序指定暫存 `MAYA_APP_DIR`，停用個人啟動腳本。測試如涉及工具自身的偏好檔，使用 checkout 副本或獨立偏好檔。有些場景測試會強制開新場景。Maya 不可用時將 Maya／L3 列為 `NOT RUN`，skip 另記。已完成的純 Python 檢查仍可單獨回報。

## 正式發行與整合驗收

- **機械檢查**。跑適用的靜態檢查、受影響契約、Maya 全套行為回歸與 L3 smoke。2024／2026 以所選 `mayapy` 跑 `ThRigTools/tests/run_tests.py`；2027.1 遇到 OpenMayaUI DLL 問題時，改在獨立 Maya GUI 執行 [run_in_maya.py](../ThRigTools/tests/run_in_maya.py)。逐一記錄要支援的環境及未驗項目。
- **GUI 與安裝**。依 UI 樣式驗版面，GUI 快照及 live switch 用 [test_ui_snapshot_gui.py](../ThRigTools/tests/test_ui_snapshot_gui.py)，寬度測試依 [test_ui_panel_widths.py](../ThRigTools/tests/test_ui_panel_widths.py) 的 GUI／offscreen 指示。獨立開啟、重跑、`+`、shelf、正式重載必須在相應的 Maya 模式驗證。使用 [L3 smoke](tools/l3_smoke.py) 與 [Windows 入口](tools/l3_smoke.bat) 的 12 張圖及 manifest 保存主窗回歸證據，新增面板另驗其完整操作。
- **主工具模式**。開窗先建通用頁，其餘模式由使用者首次點開，之後沿用面板與輸入狀態。快照與寬度驗收須走過四頁。量測載入調整時，在獨立程序下比對同一版本 Maya 的安裝、shelf 首開及重載，分列首個 UI 閒置點和各模式首次／再次切入，場景準備與程序關閉另計。
- **舊 rig 核心與進度**。核心腳本用具名匯入。舊 UI 操作在呼叫範圍傳入進度呈現，直接呼叫核心可在 mayapy 執行。改動邊界時驗核心匯入、原公開名稱、內嵌和獨立進度、取消／例外清理及 undo。星號匯入適用於需要整組舊 UI 名稱的腳本。
- **獨立驗收**。由驗收者依原始需求和實際結果檢查發行，有跨模組、重構或既有行為變更時由使用者做最終確認。任何須執行但因環境跳過的項目保留為未驗，原型通過僅代表原型階段。
- 交付報告記錄實際指令與結果。若獲授權提交，訊息採 `type(範圍): 說明`，功能性變更可帶版本號。

## 場景節點身分

以 `cmds.ls(name, long=True)` 解析使用者輸入或短名。恰有一筆才操作，找不到或有多筆時明確回報，並列出候選。後續傳遞完整長路徑，關聯查詢使用該 API 支援的完整路徑旗標。跨改名、reparent、namespace 變更時保存 UUID，再以 `cmds.ls(uuid, long=True)` 解析。測試資料應涵蓋實際的重名節點，避免用第一筆結果代替身分判定。
