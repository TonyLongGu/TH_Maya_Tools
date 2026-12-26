# TH_Maya_Tools

## Overview

TH_Maya_Tools is an open-source rigging toolbox for Autodesk Maya. It provides a main
rig window (selection sets, skinning, naming/mirroring, controllers, IK, blendShape and
dynamics, animation utilities), FK chain selection, Tentacle Spring/Wave simulation, and
hair-card to NURBS-guide conversion.
It is pure Python: put the folder anywhere, run the installer, and use the shelf button.
Licensed under the MIT License; see the support matrix below for verified Maya versions.

Maya 綁定（rig）與臉部工具集。整包是純 Python，不需要編譯、不需要額外套件，
把資料夾放到任何位置，執行主工具安裝檔 `install.py` 就會在主 shelf 上長出按鈕。

## 這是什麼

| 工具 | 進入點 | 做什麼 |
| --- | --- | --- |
| **ThRigTools 主工具** | `install.py` → `ThUiMain` | 綁定工作總視窗：選擇集、蒙皮關節／複製權重、改名鏡射（含「通用」分頁的**髮片轉曲線**）、控制器編輯、IK 與曲線關節、blendShape／wrap／動力學、動畫工具（對齊 key、時間轉換、ARKit、以及「動畫」分頁的**觸手跟隨**與**觸手波動**）等。 |
| **fk_select** | 直接 import，無 UI | 選兩顆 FK 控制器，沿 FK 層級把同方向的控制器一次選起來（吃 DAG、parentConstraint、offsetParentMatrix）。 |
| **Tentacle Spring** | 主工具「動畫」分頁 | 觸手跟隨模擬：拖根控制器，下游關節延遲跟隨；可 bake 成關鍵影格（獨立視窗：`thShowTentacleSpringWindowF()`）。 |
| **Tentacle Wave** | 主工具「動畫」分頁 | 觸手波動：用表達式驅動整條鏈的擺動，可指定軸、振幅、相位，可 bake（獨立視窗：`thShowTentacleWaveWindowF()`）。 |
| **髮片轉曲線 Hair Card 2 Curve** | 主工具「通用」分頁 | 把選取的髮片 mesh 一張卡片抽一條置中 NURBS 曲線（`<mesh>_NURBS_grp`／`<prefix>_guide_##`），可直接餵 XGen Interactive Groom 的 Guide；面板在「轉換選項」框內集中參數與「轉換選取／重置」按鈕，「曲線頂點選取」為獨立框（獨立視窗：`thShowHairCard2CurveWindowF()`）。 |
| **CV 點平滑 Curve CV Smooth** | 主工具「通用」分頁 | 對選取的 NURBS 曲線 CV 做 Laplacian 平滑：λ 可調（預設 0.5）、預設固定根端／尾端 CV，每按一次一步、可重複累積，適合微調 XGen guide 曲線；面板在「平滑選項」框內集中參數與「平滑選取／重置」按鈕（獨立視窗：`thShowCurveCVSmoothWindowF()`）。 |
| **時間／影格換算 TimeFrameConvert** | 主工具「動畫」分頁 | 把「時:分:秒:影格」與總影格數互換（純計算、不改場景）：面板分「影格 → 時間」「時間 → 影格」兩區段，FPS 可輸入小數（預設 30），結果以 `[thTimeFrameConvert]` 前綴印到 Script Editor；核心 `thTimeFrameConvert.py` 不 import rig／Qt（獨立視窗：`thShowTimeFrameConvertWindowF()`）。 |
| **_other 小工具** | 單檔執行 | `thCopyToDesktopF`（複製工具到桌面）、`removeScriptNodeF`（清 scene 內的 scriptNode）、`startMcp`、`ThQtTranslationManager`（UI 翻譯）。 |

## 環境需求

- **Maya 2021–2027**（本 repo 以 Maya 2027 驗證；2021 以前的 Qt／Python 版本沒有測）。
- **PySide2 或 PySide6**：Maya 2024 及以前是 PySide2，Maya 2025 起是 PySide6。
  程式在 `ThRigTools/thRigToolsFiles/rig/_boot.py` 自動偵測，不需要改設定。
- **Python**：跟著 Maya 走（Maya 2027 是 3.13）。不要用系統 Python 跑工具本體，
  需要 Maya 模組的程式一律用 `mayapy`。
- **Windows**：主工具安裝檔 `install.py` 用 `maya.mel` 操作 shelf，只在 Windows 的 Maya 上驗證過。

## 支援矩陣

| Maya 版本 | Qt／Python | 驗證狀態 |
| --- | --- | --- |
| 2021 以前 | PySide2；Python 2.7／3.x | 未驗證（沒有對應環境） |
| 2024 | PySide2 5.15；Python 3.10 | mayapy 自動測試：538 項（535 ok、3 skip、0 fail） |
| 2026 | PySide6 6.5；Python 3.11 | mayapy 自動測試：538 項（535 ok、3 skip、0 fail） |
| 2027.1 | PySide6；Python 3.13 | GUI 實機驗證；mayapy 自動測試無法執行（`OpenMayaUI` DLL 載入失敗） |

「mayapy 自動測試」是在該版本 `mayapy` 跑 `ThRigTools\tests\run_tests.py` 的結果；
3 項 skip 是需要真的 GUI 事件迴圈才能驗證的版面測試，在 batch 模式下不執行。

## 安裝

1. 把整個 repo 放到要用的電腦上，路徑不拘（不要放在會被同步工具鎖住的網路磁碟）。
2. 打開 Maya，把主工具安裝檔 `ThRigTools\install.py` **拖進視窗**，或開 Script Editor 執行
   `exec(open(r"<repo>\ThRigTools\install.py", encoding="utf-8").read())`。
3. 拖入／執行 `install.py` 會立刻更新或重建 shelf 上的 `TH RIG TOOLS` 按鈕（重複執行不會疊按鈕），
   並馬上關舊主工具視窗與獨立工具視窗、清除模組快取、從磁碟重新載入最新程式、開啟新的
   `ThUiMain` 與 logo 視窗，不必再按第二次。Script Editor 的 `exec` 沒有 `__file__` 時會沿用目前
   工作目錄；工作目錄不是 repo 的 `ThRigTools` 會直接報錯提示，不會靜默用錯路徑。
4. 之後只改 repo 內的程式時，直接再拖一次 `install.py`，或按 shelf 上的 `TH RIG TOOLS` 按鈕即可重載
   最新版；shelf 按鈕每次都會從磁碟讀最新的 `install.py` 重新載入流程，不依賴已快取的舊模組。
5. 安裝檔只動 shelf 與工具視窗，不動場景；場景端的安裝（屬性、節點）是工具視窗裡的按鈕負責。

| 安裝檔 | shelf 按鈕 | 開的視窗 |
| --- | --- | --- |
| `ThRigTools/install.py` | 圖示 `icon.png`（annotation `TH RIG TOOLS`） | `ThUiMain`（含五支內建工具；另有啟動 logo 視窗） |

> 五支工具都內建在主工具，正式 shelf 安裝只有 `install.py` 這一個入口：
> 「通用」分頁包含髮片轉曲線及 CV 點平滑。「動畫」分頁包含時間／影格換算、觸手跟隨及觸手波動。
> 需要獨立視窗時可直接呼叫 `thShowHairCard2CurveWindowF()`／`thShowCurveCVSmoothWindowF()`／`thShowTimeFrameConvertWindowF()`／`thShowTentacleSpringWindowF()`／`thShowTentacleWaveWindowF()`。
>
> 開發新工具的獨立原型與正式整合見 [新工具開發指南](docs/NEW_TOOL_GUIDE.md)。

移除 shelf 按鈕：在 Maya shelf 上對 `TH RIG TOOLS` 按鈕按右鍵選 Delete。

### 即時調整文字大小

在「通用」的「偏好設定」用 `−`、`+` 微調文字，或選同一列的「重設」回到 12 px。
焦點在 TH 工具內時，也可按 `Ctrl+-`、`Ctrl++` 或 `Ctrl+0`。字級以 1 px 為一步，
範圍為 10–20 px，調整立即套用並自動儲存。這是視窗倍率 1 的基準字級，
例如基準 14 px 在「視窗大小 2」會顯示為 28 px。預設倍率 1 沿用 Maya 的介面縮放，
偏好設定會隱藏「視窗大小」。若仍使用舊倍率，可在該列調回 1。從 shelf 重開工具套用後，
該列才會隱藏，原有字級及語言設定會繼續沿用。

`ThRigTools/install_demo.mp4` 是安裝與操作的螢幕錄影。

## repo 結構

```
Th_Maya_Tools/
  ThRigTools/
    install.py                  主工具安裝檔（正式唯一 shelf 入口）
    dev/
      thDevInstall.py           開發期共用 dev runner／shelf helper（direct-run 與例外 wrapper 共用；預設不需 installer）
      install_<Name>.py         例外才建的薄 wrapper（獨立 dev 安裝檔／dev shelf 按鈕；升格後刪除）
    tests/                      測試（mayapy + unittest）
    thRigToolsFiles/
      rig/                      主工具（core_* 功能模組 + ui/toolboxes_1~6）
      shared/                   非 UI 共用套件（readNotesF／writeNotesF 等；核心可 import，不碰 rig／Qt）
      fk_select.py              FK 鏈選取
      fk_select_cases.py        測試場景產生器
      thTentacleSpring.py       Tentacle Spring 核心
      thTentacleSpringUI.py     Tentacle Spring UI
      thTentacleWave.py         Tentacle Wave 核心
      thTentacleWaveUI.py       Tentacle Wave UI
      thHairCard2Curve.py       髮片轉曲線核心（幾何演算法）
      thHairCard2CurveUI.py     髮片轉曲線 UI
      thCurveCVSmooth.py        CV 點平滑核心（Laplacian 平滑／undo／選取保留）
      thCurveCVSmoothUI.py      CV 點平滑 UI
      thTimeFrameConvert.py     時間／影格換算核心（純計算、回傳 dict）
      thTimeFrameConvertUI.py   時間／影格換算 UI
      files/                    圖示、json 設定、.ma 範例場景、翻譯檔、字型
  _other/                       獨立小工具
  docs/                         開發文件（導覽、規格、驗收紀錄）
    NEW_TOOL_GUIDE.md           新工具開發流程／規則入口
    UI_STYLE.md                 工具 UI 版型規範
    templates/new_tool/         新工具可複製骨架（thNewTool.py／thNewToolUI.py；install_dev.py 為例外選用）
  docs/tools/                   開發輔助腳本（索引產生器、new_tool_check、smoke 腳本）
```

開發文件入口見 [AGENTS.md](AGENTS.md)。可複製骨架位於 [docs/templates/new_tool/](docs/templates/new_tool/)。

## 測試

測試分級、純 Python 指令、Maya 版本偵測與正式發行驗收見 [docs/WORKFLOW.md](docs/WORKFLOW.md)。

## 已知限制

- `fk_select` 沒有 UI，只能 import 後呼叫（整合進主視窗還沒做）。
- Tentacle Spring／Wave 依賴 Qt 計時器；在 `mayapy` 這種沒有事件迴圈的地方只能由
  呼叫端手動推進模擬，看不到即時效果。
- 臉部相關面板需要對應的節點與命名規範（ARKit 形態鍵），空場景按下去只會得到提示訊息。
- 部分 GUI 測試需要 Maya GUI 或 offscreen Qt，需要真的點 UI 的項目
  仍要人工開 Maya 看（`docs/tools/` 有 smoke 腳本可以半自動截圖）。
- CI 只做靜態檢查（`compileall` 與 `docs/tools/repo_guard.py`），不執行 Maya 或 GUI 測試。
- Maya 2027.1 的 `mayapy` 目前有 `OpenMayaUI` DLL 載入問題，因此自動測試只涵蓋 2024／2026。
- `thRigToolsFiles/files/font/NotoSansTC-VF.ttf` 約 11 MB，是 UI 用的中文字型，
  授權見 `LICENSE-NotoSansTC.txt`；不需要中文介面時可以自行移除，但 UI 會退回系統字型。
- 部分文件（`docs/`）是開發過程的紀錄，裡面的行號與 commit 參照的是當時的版本。

## 授權

本 repo 是這套工具的公開子集；未包含在 repo 內的工具屬公司版權，不隨本 repo 發布。
repo 內可見的程式碼與素材，授權以以下各項為準。

- 程式碼：MIT License，見 `LICENSE`（Copyright (c) 2026 TonyLongGu）。
- `ThRigTools/thRigToolsFiles/files/font/NotoSansTC-VF.ttf`：SIL Open Font License 1.1，
  見 `LICENSE-NotoSansTC.txt`。
