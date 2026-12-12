# ThRigTools `rig/` 盤點與逐功能優化路線圖（只讀分析）

> 分析日期：2026-12-12
> 分析範圍：`ThRigTools/thRigToolsFiles/rig/`（含 `ui/`、`tests/`、`ThRigTools/` 入口檔）
> 本次沒有修改任何程式碼；唯一寫入的檔案是本報告 `docs/refactor-plan.md`。
> 本次沒有開 Maya GUI。基線測試是用 `mayapy` 跑既有 `ThRigTools/tests/run_tests.py`，結果見 §6。
> 行號以目前 repo 的檔案內容為準。任務說明提到 `core.py` 4,880 行，本次 AST 實測是 **5,319 行**（應是版本差異）；本報告一律以實測值為準。
> **2026-12-12 Slice 0 更新**：已合併 main `8fd4dd0`（移除 DD／REMOVED_TOOL／removed_tool），並重算基線。以下凡提到 dd／removed_tool 星號依賴、2021–2026 相容、322 項基線的段落均已改寫或標註。

## 0. 先看這 9 件事

1. **這包不是「20 個獨立模組」，而是一個大型 facade。** `rig/__init__.py` 對外提供 394 個非 dunder 名稱、`__all__` 388 個。DD／REMOVED_TOOL／removed_tool 已在 `8fd4dd0` 移除，現在只剩 rig 自己的 UI、安裝檔與測試依賴這些名字；約束降為「單一工具內自我一致即可」，但 `test_contract.py` 的符號數仍要重算（本次重算 394／388／353 未變）。
2. **真正的耦合點是 `_boot.py` 的兩個裝飾器。** `thGetSysMessageF`（`_boot.py:79`）吃掉所有例外，只把 traceback 丟到 UI log；`thDoUndoF`（`_boot.py:132`）開 undo chunk 後沒有 `try/finally`。UI 約有 **219–221 個方法用 undo、226 個方法用 message**；core 幾乎不靠它們。
3. **UI 的 6 個 toolbox 是複製貼上的面板骨架。** 77 個面板類別、約 463 個按鈕事件、112 個 `funcList` 指令；大量 `__init__` 是 100–350 行的線性 UI 建構。這是最值得抽共用層的地方，但必須先有回歸測試。
4. **場景資料用 `eval()` 讀回。** `.notes` 屬性存 Python repr，再由 `eval(cmds.getAttr(...))` 還原；rig 內至少 40 處。這是安全、版本相容與錯誤處理的共同風險，不建議第一個切片就動。
5. **有 9 個以上的硬編碼 singleton 資料節點。** 例如 `mySetsSystem_data`、`customCtrlMirror_data`、`drivenKeySystem_data`、`extrude_data`、`affectSystem_data`、`ThDefToSkin_data`、`ThEditSelectJointSkinWeight_data`、`ARKIT_ctrl_grp`、`vl_grp`。同一場景只能有一份，第二份系統會互相覆蓋。
6. **`core_anim.ThLiveLinkFace` 是最危險的單一功能。** 405 行、class 級可變狀態、UDP socket、背景執行緒、`while cls.isApp`、裸 `except`；只有 iPhone LiveLink 會走，但一動就可能讓 Maya 卡住或關不掉。
7. **`core_deform.ThShootAttrAnim` 在背景執行緒呼叫 `cmds.getAttr`。** Maya `cmds` 不是執行緒安全；「動作錄製」是目前最可能在長時間操作中出事的工具之一。
8. **`core_skin.ThCopySkinAndWeight.copyWeightF` 有五段幾乎相同的分支。** 而且 `copySkinF` 在列表長度不匹配或找不到 skin 時，可能回傳未定義的 `skinNode`（`UnboundLocalError`）。這是「低風險可先修」的典型。
9. **合併 main 後目前 295 個測試全過（9 個測試檔；約 7.3 秒），但 rig 行為測試原本只有 8 個純函數。** 控制器、蒙皮、blendShape、IK、driven key、動力學、LiveLink 全部沒有場景級回歸。這代表：**第一個切片不能是大重構，必須先補一個最小 harness。**（Slice 0 已補 `rig_harness.py`＋`test_rig_rename.py`，總數 301。）

---

## 1. 模組盤點

### 1.1 依賴方向（實際 import 關係）

```text
ThRigTools/install(free).py
        │  import thRigToolsFiles.rig
        ▼
rig/__init__.py ── star re-export ──► _boot.py
        │                              core.py
        │                              core_ctrl / core_naming / core_skin
        │                              core_deform / core_anim / core_rig
        │                              ui/*
        │
        └── tests/*.py            import thRigToolsFiles.rig as rig
                                  （dd／removed_tool／removed_tool 已於 8fd4dd0 移除）
```

- 原本的 dd／removed_tool 星號消費者已不存在；外部只剩安裝檔、rig 自身 UI 與測試。
- `core_*.py` 全部 `from .core import *`；`core.py` `from ._boot import *`。
- `ui/*.py` 全部 `from ..core import *` 與 `from .widgets import *`；彼此靠 `ui/__init__.py` 的 `setdefault` 注入補名字。
- `rig/__init__.py` 再做三階段注入：feature→core、feature↔feature、ui→core/feature；順序不能換（註解在 `rig/__init__.py:59-72`）。
- **這不是正常的 Python 套件依賴，而是「星號匯入＋執行期補 globals」的固定點。** 只看 import 圖會低估耦合；真正的耦合在「方法內用到的名字」與「`func.__globals__` 找 UI」。

### 1.2 模組表

| 檔案 | 行數 | 職責（一句話） | 主要對外 API | import 了誰 | 被誰 import | 明顯問題 |
|---|---:|---|---|---|---|---|
| `_boot.py` | 155 | 共用前置：stdlib／Maya／Qt 匯入、版本、資源路徑、log 與 undo 裝飾器 | `thGetResourcePathF`、`thGetSysMessageF`、`thDoUndoF`、`thNoUndoF`、`TH_TOOLS_FILE_PATH`、`MAYA_VERSION_STR` | stdlib 20+、`maya.OpenMaya*`、`maya.cmds`、`maya.mel`、`maya.internal.nodes.proximitywrap`、PySide6/PySide2 | 所有 `core*.py`、所有 `ui/*.py`（星號）；再間接被安裝檔使用 | 匯入即載入大量東西；依賴 Maya 內部模組；`thGetSysMessageF` 吞例外、重導 stdout；`thDoUndoF` 無 `finally`；`thNoUndoF` 全 repo 未使用；`windll` 只支援 Windows |
| `core.py` | 5,319 | base namespace：語言／QSS、108 個頂層函數、31 個功能類＋`ThLanguage`／`ThUiConfig`／`ThInitUi`、VL scale、UI 初始化 | `ThLanguage`、`ThUiConfig`、`ThInitUi`；108 個 `th*` 函數（含 6 個私有 `_thVlScale*`，分組見附錄 A）；34 個類別（`ThAimCtrl`、`ThCtrlToObject`、`ThDefToBlendShape`、`ThDistanceSoftLocator`、`ThCurveCreateJoint` 等） | `._boot *` | 所有 `core_*`、所有 `ui/*`、`rig/__init__`、tests | 混合語言／QSS／Maya 操作／UI 資料類；`getQss` 674 行；Qt clipboard 在 core；12 個裸 `except`、7 個 `except: pass`、12 個 `eval`；`thGetObjAnimRangeF__old` 與新版並存；`thGetSkinJointF` 有 `for n in mesh: pass` 後直接假設 skin 存在 |
| `core_ctrl.py` | 387 | 小型控制器／約束功能：BS→skin 權重、limit、driven key system | `ThBsToSkinWeight`、`ThLimitInformation`、`ThDrivenKeySystem` | `.core *` | `rig/__init__`、UI 透過套件注入 | `ThDrivenKeySystem` 258 行、5 個 `eval`、`.notes` 資料節點；3 個類別承擔整個 driven key 系統 |
| `core_naming.py` | 1,529 | 命名、鏡像、權重複製／混合、物件排序、材質指定 | `ThUVComparer`、`ThObjectSorter`、`ThSelectCustomizeObj`、`ThSetToMaterial`、`ThOffsetConnect`、`ThConversionMatrix`、`ThMoveSkinWeightToNewJoint`、`ThMirrorScaleData`、`ThRenameExchange`、`ThRenameClearLen`、`ThCopyWeightApi`、`ThCtrlMirrorData`、`ThTwoListTools`、`ThTwoObjWeightBlend`、`ThMoveSkinWeightOm2`、`ThMoveSkinWeight`、`ThSelectPointIndex`、`ThRemoveDuplicateNames` | `.core *` | `rig/__init__`、UI 透過套件注入 | `ThCopyWeightApi` 329 行、`ThMirrorScaleData` 236 行；13 個裸 `except`／9 個 pass；6 個 `eval`；`ThMoveSkinWeightOm2` 與 `ThMoveSkinWeight` 高度重複 |
| `core_skin.py` | 963 | 蒙皮建立／簡化／平滑、關節數量調整、父子重建、skin 權重複製 | `ThSimplifyPolyDoSkin`、`ThCoordinateCreateMeshLocal`、`ThModifyJointQuantity`、`ThCoordinateCreateMesh`、`ThCreateChPoly`、`ThEditSkinWeightSmooth`、`ThJointAxialToWorld`、`ThTransformDisplay`、`ThSelectTypeObject`、`ThSoftToSkin`、`ThReconstructionParentOld`、`ThReconstructionParent`、`ThSelectWeightVtx`、`ThLockJointWeight`、`ThCopySkinAndWeight` | `.core *` | `rig/__init__`、UI／其他 feature 透過注入 | `ThCopySkinAndWeight.copyWeightF` 五段複製貼上、回傳值可能未定義；`ThReconstructionParentOld` 與新版並存且 UI 仍可選舊版；`ThCoordinateCreateMeshLocal.__init__` 49 行直接做事 |
| `core_deform.py` | 2,064 | blendShape、變形器、動力學控制器、extrude joint、affect system、隨機選取 | `ThAttrLockManager`、`ThBlendShapeCleaner`、`ThReSkinAndBs`、`ThSmoothAnimCv`、`ThBackMocapRotate`、`ThPtInpObjChangeEx`、`ThEditBlendShape`、`ThEditBlendShapeWrap`、`ThSplitMeshPlane`、`ThShootAttrAnim`、`ThSetMeshPoint`、`ThSkinSplitBlendShape`、`ThDynamicsCtrl`、`ThConnDynNode`、`ThExtrudeJoint`、`ThAffectSystemList`、`ThAffectSystem`、`ThRandSelect` | `.core *` | `rig/__init__`、UI 透過注入 | `ThEditBlendShape` 408 行、21 個 static method（God class）；`ThAffectSystem` 320 行；17 個 `eval`；`ThShootAttrAnim` 背景執行緒直接呼叫 `cmds`；`extrude_data`／`affectSystem_data` 硬編碼 singleton |
| `core_anim.py` | 2,146 | 動畫／ARKit／LiveLink、texture path、物件平均、平滑 IK、資料保存、時間換算 | `ThTexturePathSwitcher`、`ThObjAverager`、`ThLiveLinkFaceData`、`ThLiveLinkFace`、`ThEditArkit`、`ThEditArkitAnimation`、`ThArkitCustomFace`、`ThSmoothIkAnim`、`ThModifyPivotBoundingBox`、`ThResetBlendShape`、`ThGrpSaveData`、`ThEditSelectJointSkinWeight`、`ThLoopValueRangeLimit`、`ThDefToSkin`、`ThClearChShapeNode`、`ThFrameToTime`、`ThDisconnectConnect`、`ThRigCreateCtrl` | `.core *` | `rig/__init__`、UI 透過注入 | `ThLiveLinkFace` 405 行＋class 可變狀態＋socket/thread；11 個裸 `except`／8 個 pass；`ThGrpSaveData.getF` 用 `eval`；`ThEditArkit` 是空的命名空間基底類，實際邏輯在子類 |
| `core_rig.py` | 2,370 | 骨架／控制器建立、臉部控制器、IK elasticity、頭髮、捲軸、輪子、頂點 locator | `ThCreateFaceCtrlData`、`ThCreateFaceCtrl`、`ThImportFaceUiCtrl`、`ThFaceRigEyeildFollow`、`ThDuplicateWithoutChildrenCon`、`ThVertexFollicle`、`ThIKElasticity`、`ThReelRig`、`ThTwoListSequential`、`ThDefSoftCtrl`、`ThAdsorptionObj`、`ThRigMouth`、`ThHair`、`ThObjOffsetObjs`、`ThCreateFollowObjsJoint`、`ThWheelRig`、`ThFindVtxMaxDis`、`ThEditCvShape`、`ThTwoObjCtrl`、`ThVtxLocator` | `.core *` | `rig/__init__`、UI 透過注入 | `ThIKElasticity` 393 行、`ThVtxLocator` 297 行；`ThCreateFaceCtrl.__init__` 137 行；`vl_grp` 等硬編碼名字；2 個 `global`、4 個 `eval`；`ThVtxLocator` 直接假設 `vl_grp` 存在 |
| `rig/__init__.py` | 199 | 套件 facade：星號 re-export、三階段 globals 注入、公開名單固定 | 394 個非 dunder 名稱、`__all__` 388、`ThUiMain`／`ThInitUi` 等 | 全部 rig 子模組 | 安裝檔／tests | 執行期改別人的 namespace；順序敏感；迴圈依賴靠手動固定點；改名可能讓 UI 在「按下按鈕」時才 `NameError`（DD／REMOVED_TOOL 已移除，不再有外部星號消費者） |
| `rig/__main__.py` | 20 | `python -m thRigToolsFiles.rig` 的測試入口 | 模組執行 | `maya.cmds` | 直接執行 | `try/except: pass`；只做 smoke，不是回歸測試 |
| `ui/__init__.py` | 52 | UI 子套件入口；載入順序 widgets→toolboxes→main→progress；跨模組 `setdefault` 注入 | re-export 所有 UI 類 | 全部 UI 子模組 | `rig/__init__` | 與 rig 層同樣的 globals 注入；子模組名稱最後被移除，除錯時不好找來源 |
| `ui/main.py` | 865 | 主視窗外殼、logo、時間範圍／資料列 widget、driven key 刪除面板 | `ThUiMain`、`ThUiLogoShow`、`ThUiTimeRangeBox`、`ThUiCreateFaceCtrlData`、`ThUiCtrlStyleListData`、`ThUiLineBox*`、`ThUiToolBoxDeleteDvKey` | `.._boot *`、`..core *`、`.widgets *` | `ui/__init__`、`rig/__init__`、`install(free).py` | `__init__` 第 41–42 行把 `toolBoxListF()` 呼叫兩次（疑似重複建整個面板，待確認是否刻意）；`closeEvent(self)` 少收 event 參數（`main.py:203`，待確認 Qt 實際呼叫行為）；UI 直接 `cmds.*` 21 次 |
| `ui/progress.py` | 112 | 進度條 dialog；同步主視窗進度 | `ThUiProgressBar` | `.._boot *`、`..core *`、`.widgets *` | `ui/__init__`、core 方法透過注入 | `time.sleep(.2)` 在 UI 執行緒；`processEvents()` 重入；直接依賴 `ThUiMain.instanceCls` |
| `ui/widgets.py` | 1,033 | 通用 Qt 元件與 toolbox 基底 | `ThUiTreeWidget`、`ThUiPlainTextEdit`、`ThUiSplitter`、`ThUiFlowLayout`、`ThUiSelectFolders`、`ThUiScrollAreaWithAnimation`、`ThUiFormLayout`、`ThUiLabelAnnotation`、`ThUiFieldLabel`、`ThCheckButton`、`ThUiPushButton`、`ThUiAppPushButton`、`ThUiFrameGrp`、`ThUiSeparationLine`、`ThUiFontComboBox`、`ThUiListWidget`、`ThUiDoubleSpinBox`、`ThUiSpinBox`、`ThUiComboBox`、`ThUiSlider`、`ThUiCheckBox`、`ThUiRadioButtonBox`、`ThUiToolBoxTopBtn`、`ThUiToolBox`、`ThUiModifyClassData`、`ThUiOther` | `.._boot *`、`..core *` | 所有 toolboxes、main、progress；外部 `thTentacleSpringUI`／`thTentacleWaveUI` | 沒有 `cmds`（分層乾淨）；但 4 個 widget 類別目前零引用（`ThUiTreeWidget`、`ThUiFlowLayout`、`ThUiSelectFolders`、`ThCheckButton`，待確認是否為舊版遺留） |
| `ui/toolboxes_1.py` | 2,442 | 9 個面板：通用工具集、選擇集、選擇類別、骨骼工具集、編輯骨骼、複製權重、編輯權重、smooth weight、soft to skin | 9 個 `ThUiToolBox*` 類 | `.._boot *`、`..core *`、`.widgets *` | `ui/__init__`；實例由 `ui/main.py` 建立 | 9 個 `__init__` 共 175–294 行；129 處 `cmds`；38 個 undo／42 個 message 裝飾器；面板骨架與其他 toolbox 大量重複 |
| `ui/toolboxes_2.py` | 2,306 | 11 個面板：權重匯出／匯入、關於、重命名、鏡像、單列表、雙列表、相對頂點、指定物件、轉移 weight、權重規範、顏色資料 | 11 個 `ThUiToolBox*` 類 | 同上 | 同上 | 47 處 `cmds`；5 個 `eval`；`ThUiAuthorInformation` 用 `preferences.json`；`ThUiEditCtrlColorData` 只有資料類、沒有 UI |
| `ui/toolboxes_3.py` | 2,427 | 13 個面板：編輯控制器、rotate order、limit、手柄控制器、help、BS→skin、BS ctrl、ctrl objects、objects ctrl、driven key、animation→driven key、顏色 | 13 個類 | 同上 | 同上 | 66 處 `cmds`；7 個 `eval`；`ThUiToolBoxLimitInformation.__init__` 338 行；`ThUiToolBoxDrivenKeySys.__init__` 290 行 |
| `ui/toolboxes_4.py` | 2,554 | 15 個面板：IK spline、soft ctrl、aim、序列單／雙、嘴型、表情控制器、捲軸、物件 curve、curve joint、跟隨 locator、少數控制多數、輪子、跟隨偏移、dynamics outliner | 15 個類 | 同上 | 同上 | 66 處 `cmds`；9 個裸 `except`／10 個 pass；`ThUiToolBoxIkElasticity.__init__` 326 行；`ThUiToolBoxMouthRig.__init__` 238 行 |
| `ui/toolboxes_5.py` | 2,335 | 13 個面板：dynamics ctrl、隨機、BS 編輯、wrap BS、BS 權重、拆分模型、動畫工具、擾亂場、肌肉系統、牽動系統、平滑動畫曲線、動作錄製、列表屬性 0–1 | 13 個類 | 同上 | 同上 | 47 處 `cmds`；`ThUiToolBoxExtrudeJoint.__init__` 227 行、`AffectSystem` 224 行；`ThShootAttrAnim` 的 UI 直接驅動背景執行緒 |
| `ui/toolboxes_6.py` | 2,502 | 16 個面板：變形器→skin、loop attr、時間換算、對位 key、solver display、指定骨骼權重、序列選擇、BS 縮放、pivot 邊界、平滑 IK、ARKit 自訂表情、LiveLink、物件平均、texture path、edit ADV、VL | 16 個類 | 同上 | 同上 | 93 處 `cmds`；`ThUiLiveLinkFace.__init__` 353 行；4 個裸 `except`／4 個 pass；`ThUiToolBoxEditSelectJointSkinWeight.__init__` 200 行 |

### 1.3 全域狀態、singleton 與硬編碼資料節點

| 類型 | 位置 | 風險 |
|---|---|---|
| 語言單例 | `core.py:12-46` `ThLanguage.lang/_translator` | 切換語言會影響所有已建立 UI；`tr()` 依賴 Qt translator 的安裝順序 |
| UI 尺度單例 | `core.py:52-67` `ThUiConfig.pxSize` | 改大小要重建所有 widget；舊 widget 不會自動套用 |
| 主視窗單例 | `ui/main.py:15` `ThUiMain.instanceCls`；`ui/progress.py:15` | `thGetSysMessageF` 靠 `func.__globals__['ThUiMain']` 找它；UI 關掉後錯誤訊息可能消失 |
| LiveLink 狀態 | `core_anim.py:401-426` `namespace/isApp/port/th/serverSocket/callbackId/arkitData/expression/doExpression/animData/ctrlHead/...` | class 級可變狀態；多場景／多 namespace 會互相污染；執行緒與 socket 生命週期沒有封裝 |
| 硬編碼資料節點 | `mySetsSystem_data`（`toolboxes_1.py:452`）、`customCtrlMirror_data`（`toolboxes_2.py:907/1013/1045`）、`drivenKeySystem_data`（`core_ctrl.py:131`）、`extrude_data`（`core_deform.py:1503`）、`affectSystem_data`（`core_deform.py:1772`）、`ThDefToSkin_data`（`toolboxes_6.py:200`）、`ThEditSelectJointSkinWeight_data`（`toolboxes_6.py:950`）、`ThTexturePathSwitcher_data`（`toolboxes_6.py:2230`）、`ThSimplifyPolyDoSkin_data`（`core_skin.py:7`）、`ThReconstructionParent*_data`（`core_skin.py:571/654`）、`ARKIT_ctrl_grp`（`core_anim.py:539`）、`vl_grp`（`core_rig.py:2133`） | 同一場景只能有一份；名字被使用者改動或 namespace 化就找不到；多個角色／多個工具實例會撞資料 |
| `.notes` + `eval` | `core_ctrl.py:153/173/272/319`、`core_deform.py:1535/1574/1996...`、`core_naming.py:971...`、`core_skin.py:37`、`core_anim.py:1565`、`toolboxes_1.py:668`、`toolboxes_2.py:1007...`、`toolboxes_3.py:2238...`、`toolboxes_5.py:1474/1500` | 讀場景檔等於執行 Python；舊格式沒有版本欄位；`str(dict)` 與 `eval` 的型別／順序不穩定；錯誤會被裸 `except` 吞掉 |
| `global` 宣告 | `core_rig.py` 2 處、`ui/main.py` 1 處、`ui/widgets.py:890`、`toolboxes_3.py:20/1168/1512` | 路徑與 UI 狀態被多處直接改寫；測試之間會互相影響 |

### 1.4 行數與規模的補充

- `rig/` 20 個檔案合計 **31,780 行**（與 `docs/RIG_PY_NAVIGATION.md` 的數字一致）。
- 舊文件寫 `core.py` 留「24 個孤兒類」；本次 AST 實際是 **31 個非 base 功能類＋3 個 base 類**（`ThLanguage`／`ThUiConfig`／`ThInitUi`）。這不影響功能，但文件數字要更正。
- 單檔最大 `core.py` 5,319；其次 `toolboxes_4.py` 2,554、`toolboxes_6.py` 2,502。
- 1265 個 function/method（含巢狀）；其中 38 個 function/method ≥ 120 行，最大是 `core.ThUiConfig.getQss` 674 行。
- UI 的 `__init__` 佔比極高：6 個 toolbox 共有 77 個面板類別，幾乎每個 `__init__` 都在 50–350 行之間。

### 1.5 Python 2 殘留與相容性

- **沒有找到 Python 2 語法殘留**：`print ` 述句、`unicode()`、`basestring`、`xrange`、`iteritems`、`iterkeys`、`has_key`、`raw_input`、`execfile`、`long()` 都是 0 處（AST／grep）。
- **但仍有 Python 2 時代的寫法**：大量裸 `except:`（本次 AST 統計約 70 處，集中在 `core.py`、`core_naming.py`、`core_anim.py` 與 toolboxes）、`except Exception: pass`、用 `eval()` 還原 repr、`sys.stdout.write` 當訊息輸出、以 `str(dict)` 存資料。這些不是語法問題，是錯誤處理與資料格式問題。
- **目標版本（主人已定）：Maya 2024 以上。** Maya 2024 是 Python 3.10.8＋PySide2／Qt 5.15；**Maya 2025 起切到 PySide6／Qt 6**（2025：3.11.4／Qt 6.5.3；2026：3.11／Qt 6.5.3；2027：3.13／Qt 6.8.3）。本報告的 AST 解析與測試只在 Maya 2027.1（Python 3.13、PySide6 6.8.3）實跑；本機 Maya2024 是殘缺安裝，**PySide2 路徑尚未實測**，Slice 0 之後要補一輪 2024 驗證。
- **`_boot.py` 的 Qt 偵測**用 `try PySide6 / except ImportError PySide2`，在 2024（PySide2）與 2025+（PySide6）都能 import，這一段不需要改；風險移到 Qt5／Qt6 API 差異（enum、`exec_`／`exec`、High DPI）與 `maya.internal.nodes.proximitywrap` 這條 Maya 內部路徑。

---

## 2. 使用者功能清單（從 UI 反推）

### 2.1 這份表怎麼讀

- 「UI 入口」寫的是 **目前檔案的行號＋按鈕文字**；`toolboxes_N.py:行` 指按鈕建立或面板類別的位置。
- 「呼叫的 core」以 handler 方法內實際出現的類別／函數為準；若 handler 只是 `thDoUndoF(thGetSysMessageF())` 包裝，會往內看它的 lambda 或下一個方法。
- 「Maya 節點／屬性」只列這個功能會建立或修改的主要節點類型；細節參數（例如 `mi=5`、`tsb=True`）屬於行為契約，切片時要逐項鎖住。
- 「需要選取」= 是／否／視模式。標「待確認」表示我沒有在 Maya 實際點過，從程式碼無法 100% 確定。
- 同一個面板裡重複的數值按鈕（例如重量 0/0.2/0.4…）合併成一列，但會把按鈕文字範圍寫出來；`funcList` 的下拉選單指令完整列在附錄 B。

### 2.2 通用模式（`ui/main.py` 的「通用」分頁）

| 功能 | UI 入口（檔案:行，按鈕） | 呼叫的 core | 會動到的 Maya 節點／屬性 | 需要選取 |
|---|---|---|---|---|
| 關於本工具／官網 | `toolboxes_2.py:223`，`官方網站` `:340` | `webbrowser.open`；無 core | 無 | 否 |
| 介面語言切換 | `toolboxes_2.py:352` `setLangModeF` | `ThLanguage.setLanguageF`、`ThLanguage.tr` | Qt translator；不改場景 | 否 |
| UI 大小 | `toolboxes_2.py:380` `setUiSizeF` | `ThUiConfig.setPxSizeF`、QSS | 無 | 否 |
| 對位：移動／旋轉／移動＋旋轉／頂點 | `toolboxes_1.py:31/34/37/40`，`移動`／`旋轉`／`移動 + 旋轉`／`頂點` | `ThAdsorptionObj` | 前 N 個物件的 `.translate`／`.rotate`；頂點模式改 vertex 位置 | 是；最後選的是參考 |
| center pivot | `toolboxes_1.py:59`，`center pivot` | `cmds.xform(cp=True)` | transform 的 pivot | 是 |
| freeze | `toolboxes_1.py:63`，`freeze` | `cmds.makeIdentity` | `.translate/.rotate/.scale` 歸零、pivot | 是 |
| delete history | `toolboxes_1.py:67`，`delete history` | `cmds.delete(ch=True)` | 建構歷史節點 | 是 |
| 顯示／隱藏物件軸向 | `toolboxes_1.py:75`，`顯示/ 隱藏物件軸向` | `ThTransformDisplay(..., 'axes')` | shape 的 `.displayLocalAxis` | 是 |
| 顯示／隱藏優先選擇手柄 | `toolboxes_1.py:78`，`顯示/ 隱藏優先選擇手柄` | `ThTransformDisplay(..., 'handles')` | shape 的 `.displayHandle` | 是 |
| 批量建立父子關係 | `toolboxes_1.py:122`，`執行` | `thGrpParentF` | DAG parent／group；可反序 | 是 |
| 通用功能集（55 個指令） | `toolboxes_1.py:158` 下拉＋`:211` 按鈕；指令表 `:272-398` | `thPivotToWorldF`、`thEditPivotF`、`thAdsorptionAndConstrainF`、`ThSelectIsTypeCtrl`、`thFindVtxSameF`、`thCopyAndAlignF`、`thDelNamespaceF`、`thDelUnknownF`、`ThPrintSetMatrixData`、`ThPrintSetAttrData`、`ThRenameExchange`、`thSwapPositionsF`、`ThBatchReference`、`ThSetMeshPoint`、`ThEditBlendShape`、`thFaceToCamF`、`ThClearChShapeNode`、`thSetRendAttr`、`ThReSkinAndBs`、`ThSnapVerticesToNearest`、`ThCopyPointNormal`、`ThBlendShapeCleaner`、`thFlattenModelToUvF`、`thSetShapeAttrF`、`thGetMaterialF`、`thUseSelMaterialF`、`thDeleteRepeatMaterialF`、`thUnlockDefaultNodesF`、`thKeyTangentModeF`、`thOpenPathF` 等 | 依指令而異：transform、mesh、curve、材質、animCurve、檔案 | 多數是；完整逐列見附錄 B1 |
| 選擇集／列表工具 | `toolboxes_1.py:416`；`回歸初始值:496`、`刷新列表:500`、`選擇:509`、`選擇(增加):513`、`選擇(交換):517`、`添加到列表:526`、`從列表移出:530`、`創建:596`、`存檔:603`、`讀取:607`、`刪除:611`；列表項 `選:806`／`+ 選:810`／`H:814`／`S:818`／`刪除:850` | `ThSaveObjsAttrData`、`cmds.sets`／`group`／`addAttr`／`setAttr`；`cmds.select` | 空 group `mySetsSystem_data`（`.notes` 字串）；被選物件的屬性快照 | 是（建立／加入）；選擇列表項時否 |
| 選擇「類別」物件 | `toolboxes_1.py:879`；`<:925`、`重置:929`、`執行:966`、`向上選擇:982`、`向下選擇:986` | `ThSelectTypeObject`、`thTypeF`、`cmds.pickWalk` | 依 type／history 選 transform／shape | 是 |
| 重命名：找重複／清除重複 | `toolboxes_2.py:406`；`搜尋場景中的重複名稱:439`、`重命名重複名稱物件:453` | `ThRemoveDuplicateNames` | 物件名稱、DAG 名稱 | 否（掃描全場景）／視選取 |
| 重命名：一般改名／前綴／取代／清除長度／交換 | `toolboxes_2.py:406`；`選擇物件執行:488/527/556/590`、`執行:626` | `thBatchRenameF`、`ThRemoveDuplicateNames`、`thClearStrF`、`ThRenameClearLen`、`ThRenameExchange` | 物件名稱、namespace | 是 |
| 選擇「指定」物件（namespace） | `toolboxes_2.py:1753`；`執行:1821/1841/1860/1879/1888` | `ThSelectCustomizeObj`（filter／modify string／apply all） | 名稱字串、selection | 是 |
| 選擇「序列」物件 | `toolboxes_6.py:1098`；`執行:1161` | `cmds.select`、`cmds.objExists`、字串比對（`ThLanguage`） | 名稱／selection | 是 |
| 選擇「相對」頂點 | `toolboxes_2.py:1705`；輸入 `:1737`、`選擇模型執行:1741` | `ThSelectPointIndex` | mesh vertex indices、selection | 是（模型＋索引） |
| 單列表工具：連接／約束／設值／key／偏移／nonlinear | `toolboxes_2.py:1104`；`連接控制器:1176`、`point/orient/scale/parent:1211-1223`、`normal:1227`、`tangent:1252`、`執行(設值):1287`、`執行(key):1334`、`執行(offset):1363`、`執行(nonlinear):1388` | `cmds.connectAttr`、`cmds.pointConstraint`／`orientConstraint`／`scaleConstraint`／`parentConstraint`／`normalConstraint`／`tangentConstraint`、`thBatchSetKeyF`、`thBatchSetKeyToFrameF`、`thSelCreateNonlinearF` | constraint 節點、animCurve、nonLinear 節點 | 是（列表＋參考物件） |
| 雙列表工具：連接／約束／其他 | `toolboxes_2.py:1492`；`交換:1540`、`執行(連接):1576`、`point/orient/scale/parent:1592-1604`、`執行(其他):1625` | `cmds.connectAttr`、`ThTwoListTools` | constraint 節點、屬性連接 | 是（兩個列表） |
| 鏡像工具（自訂控制器／縮放資料） | `toolboxes_2.py:687`；`交換:736`、`選擇全部:741`、`建立 locator:817`、`get:863`、`執行:871`、`刪除 locator:889`、`讀取存檔:939`、`導回列表:943`、`刪除資料:947`、`保存資料:978` | `ThMirrorScaleData`、`ThCtrlMirrorData` | locator 系統、`customCtrlMirror_data`、parent/point constraint、transform、key | 是 |
| 隨機工具集 | `toolboxes_5.py:135`；`執行:177`（隨機選取）、`目前選擇的:194`、`未選擇過的:198`、`執行:249`（隨機資料）、`執行:292`（合併列表） | `ThRandSelect`、`thRandDataF`、`thIntegrationListF` | selection；自訂屬性／transform 值 | 是 |
| 物件等距對齊 | `toolboxes_6.py:2149`；`選擇物件執行:2183` | `ThObjAverager` | transform 的 translate | 是（至少 3 個） |
| texture path switcher | `toolboxes_6.py:2200`；`執行:2248`、`to old:2273`、`to new:2277` | `ThTexturePathSwitcher` | 所有 `file` 節點的 `.fileTextureName` | 否（掃描全場景） |

### 2.3 骨骼模式（`ui/main.py:248` `skinModeF`）

| 功能 | UI 入口（檔案:行，按鈕） | 呼叫的 core | 會動到的 Maya 節點／屬性 | 需要選取 |
|---|---|---|---|---|
| 骨骼工具集：建立 mesh／skin、平滑、複製新模型 | `toolboxes_1.py:1063`；`執行:1185`、`蒙皮:1189`、`平滑網格:1201`、`複製出新模型:1205` | `ThCoordinateCreateMeshLocal`、`ThCreateChPoly`、`ThDefToSkin`、`cmds.polySmooth`、`cmds.skinCluster` | mesh、joint、skinCluster | 是 |
| 骨骼工具集選單（15 個指令） | `toolboxes_1.py:1228` 下拉＋指令表 `:1329-1371` | `ThSwitchSkinAll`、`thSwitchJointScaleAttrF`、`thResetBindPoseF`、`thVtxJointF`、`thJointDrawStyleF`、`thFindSkinNodeF`、`thSelectSkinVtxF`、`ThMoveSkinWeightToNewJoint`、`ThJointLayoutGrp`、`ThSetTestPoseAnim`、`ThMatrixSetPose`、`ThSetDeltaMushWeight` | skinCluster `.envelope/.skinningMethod`、joint `.segmentScaleCompensate`、bindPose、DeltaMush | 多數是；完整見附錄 B2 |
| 編輯骨骼：joint 工具／建立 joint／改關節數／軸向／選子層級／大小 | `toolboxes_1.py:1405`；`骨骼鍊:1426`、`在世界中心:1430`、`在選擇物件中心:1434`、`起始/結束骨骼:1468`、`顯示軸向:1489`、`設置軸向:1493`、`設置末端軸向:1497`、`選擇子層級:1506`、`設置大小:1510` | `cmds.JointTool`、`cmds.joint`、`thSelCreateJointF`、`ThModifyJointQuantity`、`ThTransformDisplay`、`ThJointAxialToWorld` | joint、joint orient、joint radius、DAG | 是 |
| 重建父子關係（舊／新） | `toolboxes_1.py:1560`、`:1564`；面板選單 `rpMode` | `ThReconstructionParentOld`（`path` 模式）、`ThReconstructionParent` | DAG parent；可保存／還原屬性 | 是 |
| 鏡像 joint | `toolboxes_1.py:1623`，`執行(選擇物件)` | `thMirrorJointF` | joint 的 translate／rotate／orient；可重建 parent | 是 |
| 複製權重（4 種模式） | `toolboxes_1.py:1705`；`交換列表位置:1751`、`執行:1767`、`執行(加選輸入):1801`、`交互複製:1805`、`執行(加選輸入):1827` | `ThCopySkinAndWeight`、`ThCopyWeightApi` | skinCluster 的 weight、maxInfluences | 是（來源／目標列表） |
| 編輯權重：擷取局部／導回／選擇局部／刪除紀錄 | `toolboxes_1.py:1898`；`擷取局部:1924`、`導回權重:1928`、`H:1940`、`S:1944`、`選擇到局部物件:1951`、`刪除紀錄:1955` | `ThSimplifyPolyDoSkin` | 暫存 mesh／skinCluster、selection | 是（面／mesh） |
| 編輯權重：paint 值／透明度／加減／paint | `toolboxes_1.py:1898`；透明度 `0.05–1:1993-2009`、權重 `0–1:2026-2096`、`-:2109`、`paint:2116` | `thSetPaintWeightFreeF`、`ThLockJointWeight`、`cmds.artAttrSkinPaintCtx`、`cmds.polyListComponentConversion` | skinCluster weight；目前 paint context | 是（mesh／vertex／joint） |
| 編輯權重：鎖定／解鎖 joint | `toolboxes_1.py:2156/2160`，`開`／`關` | `ThLockJointWeight` | skinCluster 的 joint weight lock | 是 |
| 編輯權重：其他工具 | `toolboxes_1.py:2191`，`執行` | 面板內組合（`applyOtherToolF`） | 依選項 | 是（待確認） |
| smooth weight | `toolboxes_1.py:2307`；`選擇物件執行:2361` | `ThEditSkinWeightSmooth` | skinCluster weight | 是（mesh） |
| soft to skin weight | `toolboxes_1.py:2372`；`選擇頂點執行:2423` | `ThSoftToSkin` | skinCluster weight；關節 | 是（joint＋vertex） |
| 編輯指定骨骼權重 | `toolboxes_6.py:723`；`讀取存檔:765`、`開始編輯:783`、`導回權重(測試):787`、`導回權重:800/804`、`返回:811`、DeltaMush `1/4/10/20:835-851`、`刪除:866/870`、`返回:877`、`複製權重:881`、`-/+:899/903`、`0.05–1:910-922` | `ThEditSelectJointSkinWeight`、`ThDefToSkin`、`ThCopySkinAndWeight`、`cmds.deltaMush` | skinCluster、deltaMush、`ThEditSelectJointSkinWeight_data` | 是（mesh／joint） |
| 變形器轉蒙皮權重 | `toolboxes_6.py:15`；`import:55`、`讀取存檔:59`、`顯示縮放關節:71`、`執行:152`、`返回編輯指定骨骼:159`、`導回權重:175`、`導回權重(!undo):179` | `ThDefToSkin`、`ThCopySkinAndWeight`、`ThGrpSaveData` | skinCluster、`ThDefToSkin_data`、deformer | 是 |
| 匯出／匯入蒙皮頂點權重 | `toolboxes_2.py:11`；`匯出:42`、`匯入:46`、`打開路徑:50`、`選擇連接骨骼模型:183` | `ThCopyWeightApi.exportWeightFileF/importWeightFileF`、`thFindJointConnectMeshF` | skinCluster weight；外部檔案；模型／joint 名稱 | 是 |
| 轉移 weight | `toolboxes_2.py:1932`；`交換:1985`、`執行:2005`、選關節 `:2032`、`拆分:2075`、`返回:2079` | `ThMoveSkinWeightOm2`、`ThMoveSkinWeight`、`ThTwoObjWeightBlend` | skinCluster weight、influence joints | 是（兩個物件／列表） |
| 權重規範 | `toolboxes_2.py:2131`；`選擇模型執行:2170/2204`、`打印:2211`、`直接執行:2245` | `ThCopyWeightApi`（round／set max influences／print／prune） | skinCluster 的 weight、maxInfluences、normalize | 是（mesh） |

### 2.4 控制器模式（`ui/main.py:274` `ctrlModeF`）

| 功能 | UI 入口（檔案:行，按鈕） | 呼叫的 core | 會動到的 Maya 節點／屬性 | 需要選取 |
|---|---|---|---|---|
| 控制器工具集：建立 ctrl、移動／旋轉／縮放 CV、方向、顏色 | `toolboxes_3.py:12`；`執行:41`、`x/y/z:86-94`、`x/y/z:110-118`、`方向:123`、`執行:139` | `thMyControllerF`、`ThEditCvShape`、`thSetCtrlColorF` | NURBS curve shape、CV、`.overrideColor` | 是 |
| 控制器工具集選單（30 個指令） | `toolboxes_3.py:169` 下拉＋指令表 `:196-267` | `thDeleteConstrainNodeF`、`ThEditBlendShape`、`ThDisconnectConnect`、`ThSetListAttrDataToSelect`、`thLocatorGrpF`、`ThDelNoneConGrp`、`ThDuplicateWithoutChildrenCon`、`ThVertexFollicle`、`thVertexCreateLocF`、`thReplaceCurveShapeF`、`thSetNoAniF`、`ThFindVtxMaxDis`、`thFilterTransformMoveF`、`ThDuplicateObjConGrpWeight`、`ThSplitAttrData`、`ThCreateInBetweenAttr`、`thSortByHierarchyF`、`thCopyAndConnectAttributesF`、`ThAttrTypeConverter`、`ThDeformEdit` | constraint、blendShape、locator、follicle、curve、custom attrs、lattice | 多數是；完整見附錄 B3 |
| rotate order | `toolboxes_3.py:322`；`選擇物件執行:350` | `cmds.setAttr(..., 'rotateOrder')` | transform `.rotateOrder` | 是 |
| limit information | `toolboxes_3.py:360`；9 個 `執行:413-697` | `ThLimitInformation` | transform 的 `.limitMin*`／`.limitMax*`／enable | 是；依欄位 |
| 手柄控制器 | `toolboxes_3.py:729`；`執行:798` | `ThRigCreateCtrl` | controller shape／CV | 是 |
| help word（文字控制器） | `toolboxes_3.py:810`；`選擇物件執行:882` | `thCreateTxtF` | text curve、transform | 是 |
| BS：BS→skin 權重 | `toolboxes_3.py:908`；`選 BS 節點:955`、`執行:972` | `ThBsToSkinWeight` | blendShape target → skinCluster weight | 是 |
| BS：edit blend shape ctrl | `toolboxes_3.py:984`；`選 BS 節點:1023`、`上左/上/上右/左/右/下左/下/下右:1053-1094` | `ThEditBlendShape.ctrlF` | blendShape 的 target weight、ctrl 屬性 | 是 |
| 控制器顏色資料 | `toolboxes_3.py:1121`；顏色按鈕 `:1141/1153` | `thSetCtrlColorF` | shape `.overrideEnabled/.overrideColor` | 是 |
| ctrl objects（依物件建立控制器） | `toolboxes_3.py:1160`；`顏色:1345`、`創建於選擇物件:1351`、`執行:1373`、`物件:1404`、`控制器:1408`、`轉換為頂點:1412`、`parent:1416` | `ThCtrlToObject`、`ThCtrlToObject.batchCreateF`、`thMyControllerF` | ctrl curve、group 層級、constraint／connect、transform | 是 |
| objects ctrl（依頂點／物件建立 locator） | `toolboxes_3.py:1504`；`顏色:1633`、`測試大小:1690`、`執行:1699`、`constrain:1706`、`follicle:1737`、`控制器:1741`、`選擇三角定位器:1757`、`重定位:1786`、`vl 模型:1802` | `ThVtxLocator`、`thCreateVlScaleClusterF`、`cmds.parentConstraint` | locator、follicle、curve、ctrl、cluster | 是（物件／頂點） |
| IK spline | `toolboxes_4.py:13`；`導入骨骼鍊:60`、`創建 curve:81`、`編輯 curve:85`、`顏色:132`、`執行:187`、`骨骼鍊:221`、`控制器:225`、`轉換為頂點:229`、`ik joint:239`、`ik node:243`、`ik curve:247`、`parent ctrl:266`、`選擇根骨骼:309`、`執行(hair):338` | `ThIKElasticity`、`ThHair`、`thObjectCurveF` | ikHandle、NURBS curve、hairSystem、ctrl、joint | 是（joint chain） |
| 少數控制多數 | `toolboxes_4.py:2203`；`測試定位器大小:2252`、`執行:2256`、`選擇定位器:2272`、`重定位:2301` | `thWeightToCtrlF`、`ThVtxLocator` | skinCluster weight、locator、constraints | 是 |
| soft ctrl | `toolboxes_4.py:422`；`選擇物件執行:468` | `ThDefSoftCtrl` | ctrl、soft modifier／constraint | 是 |
| 目標控制器（Aim） | `toolboxes_4.py:478`；`選擇中心物件:543`、`設定父層資料:578`、`選擇控制器:581` | `ThAimCtrl` | locator、aim／parent constraint、ctrl | 是 |
| 序列控制器（雙） | `toolboxes_4.py:606`；`交換:659`、`執行:682`、`交換:730`、`執行:762` | `ThTwoObjCtrl`、`ThTwoListSequential` | ctrl、constraints、DAG | 是（兩個列表） |
| 序列控制器（單） | `toolboxes_4.py:795`；`選擇物件執行:901`、`選擇物件執行:986` | `thBatchEnableF`、`thBatchOffsetF`、`ThDistanceSoftLocator` | ctrl、constraints、distance locator | 是 |
| 拉鍊嘴型 | `toolboxes_4.py:1030`；`L/R 選取:1105-1111`、`執行:1267` | `ThRigMouth` | joint、ctrl、constraints | 是（嘴型 joint） |
| 建立表情控制器 | `toolboxes_4.py:1321`；`import:1371`、`L→R:1392`、`R→L:1396`、`刪除 R/L:1409/1413`、`apply:1429`、`create:1458`、`face:1476`、`eyeild:1480`、`編輯設定檔:1487`、`apply:1511`、`import UI ctrl:1541` | `ThCreateFaceCtrl`、`ThFaceRigEyeildFollow`、`ThImportFaceUiCtrl`、`ThDrivenKeySystem` | face joint、ctrl、blendShape、driven key、資料節點 | 是 |
| 捲軸控制器 | `toolboxes_4.py:1838`；`執行:1911`、`連接到控制器:1918` | `ThReelRig` | ctrl、curve、constraint | 是 |
| 依物件建立 curve | `toolboxes_4.py:1948`；`選擇物件執行:1987`、`rebuild options:2003` | `thObjectCurveF` | NURBS curve、CV | 是 |
| 依 curve 建立 joint | `toolboxes_4.py:2017`；`執行:2092`、`polygon edges to curve:2108`、`reverse curve:2112` | `ThCurveCreateJoint`、`cmds.polyToCurve`、`cmds.reverseCurve` | joint、ikHandle、curve | 是 |
| 跟隨 curve 的 locator | `toolboxes_4.py:2148`；`選擇物件執行:2190` | `thCvToFollowLocF` | locator、curve、pointOnCurveInfo | 是 |
| 輪子控制器 | `toolboxes_4.py:2321`；`執行:2383` | `ThWheelRig` | ctrl、curve、constraint | 是 |
| 物件跟隨序列偏移 | `toolboxes_4.py:2397`；`執行:2438` | `ThObjOffsetObjs` | transform、constraint、offset | 是（序列） |
| edit ADV | `toolboxes_6.py:2298`；`執行:2384`、`選擇中間 profile:2400` | 直接 `cmds.getAttr/setAttr`、`cmds.select` | 自訂屬性、profile 節點 | 是 |
| driven key system | `toolboxes_3.py:1871`；`讀取存檔:1903`、`-1/-0.5/0/0.5/1:1912-1928`、`執行:1984`、`輸出 group:2010`、`全部 ctrl:2020`、`全部 group:2024`、`to frame:2059`、`to group:2066`、`rename:2086`、`delete:2098`、`select system:2110`、`delete tool:2114`、`update:2118`、`handles:2130`、`graph:2134`、`delete static key:2138`、`save:2152`、`load:2156`、`path:2160` | `ThDrivenKeySystem`、`ThTransformDisplay`、`thDataTransferF`、`thCtrlDefaultPoseF` | animCurve、driven key、`drivenKeySystem_data`、自訂屬性 | 是 |
| animation to driven key | `toolboxes_3.py:2352`；`執行:2410` | `ThAnimKeyChangeType` | animCurve、time range、keys | 是 |
| BS：匹配目標並連接屬性（wrap） | `toolboxes_5.py:535`；`加載:565`、`選 BS 節點:601`、`創建 wrap:666`、`撤銷:670`、`創建控制:682`、`撤銷:686`、`烘焙 BS:693` | `ThEditBlendShapeWrap`、`ThGrpSaveData` | proximityWrap、blendShape、ctrl、屬性連接 | 是 |
| BS：依 skin 權重設定 blend 權重 | `toolboxes_5.py:748`；`選 BS 節點:786`、`創建 joint:794`、`執行:798` | `ThEditBlendShape.isSkinWeightCreateJointF`／`isSkinWeightF` | skinCluster、blendShape weight、joint | 是 |
| BS：依 skin 權重拆分模型 | `toolboxes_5.py:814`；`選擇複製模型:856`、`選擇複製＋工具模型:870`、`選 BS 節點:895`、`創建按鈕:910`、`復原權重:914`、`拆解並複製:918`、`選擇物件:960` | `ThSplitMeshPlane`、`ThSkinSplitBlendShape`、`ThCopySkinAndWeight`、`ThEditSkinWeightSmooth` | mesh split、blendShape、skinCluster、ctrl | 是 |
| BS：縮放權重值 | `toolboxes_6.py:1188`；`選 BS 節點:1227`、`執行:1244` | `ThEditBlendShape.scaleWeightF` | blendShape target weight | 是 |
| 列表屬性驅動 0–1 | `toolboxes_5.py:2203`；`分類:2242`、`輸入屬性:2250`、`開始/結束:2262/2266`、`執行:2291` | `ThPtInpObjChangeEx` | 自訂屬性、expression、key | 是（物件＋屬性） |
| 列表屬性 0–1 循環 | `toolboxes_6.py:277`；`執行:332` | `ThLoopValueRangeLimit` | 自訂屬性、expression | 是 |
| 骨骼肌肉系統（extrude joint） | `toolboxes_5.py:1210`；`選 joint:1240`、`選 joint 列表:1277`、`執行:1282`、`all/1/2:1299-1307`、`選 mesh:1333`、`執行:1345`、`ctrl:1357`、`創建編輯列表:1399`、`soft to weight:1403`、`paint:1424`、`mirror joint:1428`、`mirror weight:1432`、`reset:1436`、`lock/soft:1512/1517` | `ThExtrudeJoint`、`ThLockJointWeight`、`ThSoftToSkin`、`thMirrorJointF`、`ThReconstructionParent` | joint、ctrl、skinCluster、constraints | 是（joint／mesh） |
| 牽動系統（affect system） | `toolboxes_5.py:1595`；`select<:1634`、`attr<:1638`、`執行:1698`、`開始/結束:1714/1718`、`執行:1749`、`to start/end pose:1785/1789`、`select system:1805`、`delete tool:1814`、`check locator:1818` | `ThAffectSystemList`、`ThAffectSystem` | locator、`affectSystem_data`、自訂屬性、constraint | 是 |
| 平滑動畫曲線 | `toolboxes_5.py:1874`；`選擇動畫曲線:1924`、`filter:1962`、`選擇物件:2024` | `ThSmoothAnimCv`、`ThBackMocapRotate` | animCurve、key tangent、transform | 是 |
| 動作錄製 | `toolboxes_5.py:2056`；`開始/結束:2112`、`設置到時間軸:2128`、`執行:2162` | `ThShootAttrAnim` | 屬性值、animCurve、key；背景執行緒 | 是（物件＋屬性） |
| VL system | `toolboxes_6.py:2424`；`create vl:2445`、`執行:2465`、4 個 constraint 指令 `:2476-2488` | `ThVtxLocator`、`ThVlSysSkinDrivenConstraint` | vl locator、skinCluster、parent/point/orient/scale constraint | 是（列表＋VL） |

### 2.5 動畫模式（`ui/main.py:352` `dynamicModeF`）

| 功能 | UI 入口（檔案:行，按鈕） | 呼叫的 core | 會動到的 Maya 節點／屬性 | 需要選取 |
|---|---|---|---|---|
| 動畫工具集：playblast／solver／HIK／batch key | `toolboxes_5.py:1029`；`get:1071`、`執行:1075`、下拉＋`執行:1096`；指令表 `:1132-1144` | `thPlayBlastF`、`thInteractivePlaybackF`、`thDisconnectHairNucleusF`、`thAssignNSolverF`、`thDeleteNotNucleusF`、`thPrintUseNucleusF`、`ThSetHIKAttr`、`thBatchSetKeyToFrameF`、`thReAnimAttrAppF` | playblast 檔案；nucleus／hairSystem；animLayer；key | 視指令 |
| 對位並 key | `toolboxes_6.py:452`；`往前:518`、`往後:522`、`apply:554` | `thFollowObjAnimF` | transform、key、time | 是 |
| 時間／影格換算 | `toolboxes_6.py:341`；`打印(frame):382`、`打印(time):439` | `thTimeToFrameF`、`ThFrameToTime` | 無（純計算＋print） | 否 |
| solver display | `toolboxes_6.py:581`；nucleus/nCloth/nRigid 各 `on/off/on(all)/off(all):616-678` | `cmds.setAttr`、`thTypeF` | nucleus／nCloth／nRigid 的 display 屬性 | 是或 all |
| 擾亂場 | `toolboxes_5.py:1152`；`選擇模型執行:1200` | `thFieldTurbulenceF` | turbulence field、mesh | 是 |
| dynamics ctrl | `toolboxes_5.py:14`；`執行:63`、`nCloth:80`、`hairSys:84`、`nucleus:88`、`nRigid:92`、`連接:108` | `ThDynamicsCtrl`、`ThConnDynNode` | ctrl、nCloth／hairSystem／nucleus／nRigid、屬性連接 | 是 |
| dynamics outliner | `toolboxes_4.py:2448`；`讀取存檔:2490`、`執行:2510` | `thDynOutlinerF` | dynamics 節點、outliner UI | 是（或全場景） |
| 平滑動畫曲線／mocap 回轉 | 同上 `toolboxes_5.py:1874` | `ThSmoothAnimCv`、`ThBackMocapRotate` | animCurve、transform | 是 |
| 平滑 IK 動畫曲線 | `toolboxes_6.py:1319`；`get:1394`、`執行:1416`、`刪除定位器:1420` | `ThSmoothIkAnim` | ikHandle、locator、animCurve、key | 是 |
| 動作錄製 | 同上 `toolboxes_5.py:2056` | `ThShootAttrAnim` | 屬性、key、animCurve；背景執行緒 | 是 |
| ARKit：定義表情 | `toolboxes_6.py:1445`；`下載 iPhone shapes:1466`、`save mesh:1500`、`save ctrl:1514`、`加載:1519`、`從 frame 建 BS:1531`、`回到關鍵影格:1535`、`刪除 key:1551`、`加載 csv:1558` | `ThArkitCustomFace`、`ThGrpSaveData` | blendShape、ARKit ctrl、`ARKIT_ctrl_grp`、csv | 是 |
| ARKit：LiveLink Face | `toolboxes_6.py:1591`；`DG/serial/parallel:1612-1620`、head `:1667`、`app:1786`、`執行(key):1802`、`烘焙到控制器:1809`、`存檔:1832`、`加載:1837`、`L→R/R→L:1873/1877`、expression 開始/結束 `:1889/1906`、`創建/刷新/默認:1918/1922/1926`、expression `開始/結束/刪除:2053-2066` | `ThLiveLinkFace`、`ThEditArkitAnimation`、`ThArkitCustomFace` | ARKit ctrl names、blendShape weights、UDP socket、animCurve、key | 否（需要裝好的 ARKit 臉）／部分 expression 需要選取 |

### 2.6 功能清單的完整性與待確認點

- 上表覆蓋 `ui/main.py` 四個模式列出的 **77 個面板類別**；按鈕事件約 463 個，已按 handler 合併成可排工的功能列。
- `funcList` 的 112 個指令逐一列在附錄 B；它們是「同一個面板裡的下拉選單」，不是獨立面板，所以不重複列在主表。
- 以下項目我沒有在 Maya 實際點過，標「待確認」：`ThUiToolBoxCommonBox` 的 55 個指令中，少數需要「先選參考物件、後選修改物件」的順序；`ThUiToolBoxSkinWeight.applyOtherToolF` 的實際組合；`ThUiToolBoxFaceRig` 的 `create`／`face`／`eyeild` 順序；`ThUiLiveLinkFace` 的 expression 開始／結束所依賴的目前選取；`ThUiToolBoxAffectSystem` 的 pose 切換。
- 若後續要逐功能排程，建議把本表的每一列當成一張 ticket，但**不要**把同一面板的多個按鈕拆成不同 PR；面板的 UI 骨架與 core 呼叫一起改，才不會出現半套狀態。

---

## 3. 重複與迂迴程式碼清單

### 3.1 `toolboxes_1..6` 之間的複製貼上（函式／區塊等級）

先說結論：**6 個 toolbox 的「面板骨架」幾乎是同一段程式碼抄 77 次**。最常見的固定段落是：

```python
super().__init__(label=..., check=check)
self.topBotton.connShowOtherWinF(self.__class__)
self.topBotton.addDemoF('https://youtu.be/...')
parent.addWidget(self)
grpBox = ThUiFrameGrp()
self.layout.addWidget(grpBox)
layout1 = QtWidgets.QVBoxLayout()
layout1.setContentsMargins(4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize,
                           4 * ThUiConfig.pxSize, 4 * ThUiConfig.pxSize)
layout1.setSpacing(2 * ThUiConfig.pxSize)
grpBox.setLayout(layout1)
```

| 重複區塊 | 位置（代表） | 內容 | 可抽出的共用層 |
|---|---|---|---|
| 面板骨架（groupBox＋margin/spacing＋top button） | `toolboxes_1.py:1209`、`toolboxes_3.py:150`、`toolboxes_5.py:1077`（25 行視窗完全相同） | `ThUiFrameGrp`＋`QVBoxLayout`＋`setContentsMargins(4*pxSize)`＋`setSpacing(2*pxSize)` | `ThUiPanelBase` 或 `buildPanelF(label, demoUrl, sections)` |
| 同上（另一組） | `toolboxes_3.py:991-998` ↔ `toolboxes_6.py:1195-1202` | BS 面板的 groupBox／form layout 起頭 | 同上 |
| `global TH_TOOLS_FILE_PATH`＋icon 路徑 | `toolboxes_3.py:1169-1172`、`1513-1516`；`toolboxes_4.py:20-23`、`429-432`、`484`、`2023` | 每個面板自己讀全域路徑、拼 icon | `ThUiResources.iconF(name)`；移除 `global` |
| 顏色按鈕區塊 | `toolboxes_3.py:1375-1378`、`1708-1711`；`toolboxes_4.py:192-195` | `ThUiAppPushButton`＋`setCtrlColorButtonF` | `ThUiCtrlColorButton` |
| 重定位 locator 區塊 | `toolboxes_3.py:1757-1763` ↔ `toolboxes_4.py:2272-2278` | `rePosApplyF`／locator 大小 | `ThUiVtxLocatorPanel` |
| 清單＋高度滑桿 | `toolboxes_1.py`（SelectSet）、`toolboxes_4.py`（label list）等 | `listWidget`＋`listSlider`＋`valueChanged` | `ThUiListWithSlider`；`test_ui_layout.py` 已鎖「清單在上、滑桿在下」 |
| 面板骨架（函式級 clone） | `toolboxes_4.py:423-469`（DefSoft）↔ `:2398-2439`（FollowOffset）相似度 0.978；↔ `toolboxes_5.py:1153-1201`（Fields）0.946 | 只有 label、說明文字、core 類不同 | 同第一個候選 |
| 同上 | `toolboxes_1.py:2373-2424`（SoftToSkin）↔ `toolboxes_6.py:278-333`（Loop）0.935 | 骨架＋一個按鈕 | 同上 |
| 同上 | `toolboxes_3.py:909-973`（BsToSkinWeight）↔ `toolboxes_4.py:2322-2384`（Wheel）0.925；↔ `toolboxes_6.py:1189-1245` 0.925 | 骨架＋BS 節點選取 | `ThUiBsPanel` |
| 同上 | `toolboxes_4.py:2204-2302`（WeightToCtrl）↔ `toolboxes_5.py:2057-2163`（ShootAttrAnim）0.911 | 骨架＋locator／屬性列 | 同上 |

**方法名稱重複（表示同一種 UI 行為被抄到多個面板）：**

| 方法名 | 出現次數 | 位置（代表） | 共用候選 |
|---|---:|---|---|
| `applyF` | 37 個類別 | `toolboxes_3.py:702`、`toolboxes_4.py:374`、`toolboxes_6.py:249` 等 | 不是每個都適合統一；只抽「讀取表單→呼叫 core→錯誤處理」樣板 |
| `appFuncListOpenF` | 5 | `toolboxes_1.py:224`、`toolboxes_1.py:1324`、`toolboxes_3.py:191`、`toolboxes_5.py:1126`、`toolboxes_6.py:2470` | `ThUiFuncListBox` |
| `appFuncListOpenHelpF` | 5 | 同上對應的 `:213/1314/181/1116/2466` | 同上 |
| `setFuncListF` | 5 | `toolboxes_1.py:268`（136 行）、`toolboxes_1.py:1328`、`toolboxes_3.py:195`、`toolboxes_5.py:1130`、`toolboxes_6.py:2474` | 指令表資料化；把 `eval` 字串換成 callable |
| `playBlastGetF` | 3 | `toolboxes_2.py:981`、`toolboxes_5.py:1104`、`toolboxes_6.py:1428` | `ThUiPlaybackRange` |
| `setCtrlColorButtonF` | 3 | `toolboxes_3.py:1481`、`toolboxes_3.py:1867`、`toolboxes_4.py:418` | `ThUiCtrlColorButton` |
| `mirrorJointF` | 3 | `toolboxes_1.py:1679`、`toolboxes_4.py:1725`、`toolboxes_5.py:1441` | `MirrorJointAction`（core 已有 `thMirrorJointF`，UI 只該有一份參數收集） |
| `exchangeListF`／`exchangeCopyWeightListF`／`toExchangeListF`／`tlExchangeListF` | 4 | `toolboxes_1.py:1891`、`toolboxes_2.py:987/1672/2124`、`toolboxes_4.py:773/785` | `ThUiTwoListModel.exchangeF()` |
| `getSaveDataF` | 2 | `toolboxes_6.py:204`、`toolboxes_6.py:1051` | `ThUiDataStore.loadF()` |

> 注意：`applyF` 雖然重名，但參數來源與副作用差很多；**不要**為了消滅重名而硬套一個大 `applyF(*args)`。只抽「表單讀取＋裝飾器＋例外處理」的共同段。

### 3.2 `core.py` 與 core_* 內部的重複／舊版並存

| 重複／舊版 | 位置 | 問題 | 建議 |
|---|---|---|---|
| `thGetObjAnimRangeF__old` vs `thGetObjAnimRangeF` | `core.py:1062-1086` / `1089-1140` | 兩個版本並存；UI 只用新的？待確認 | 先加測試確認舊版無呼叫者，再標 deprecated；不要直接刪 |
| `ThReconstructionParentOld` vs `ThReconstructionParent` | `core_skin.py:570-650` / `653-744` | UI 的 `rpMode == 'path'` 仍會走舊版（`toolboxes_1.py:1638-1645`） | 兩版都納入回歸；確認 `path` 模式是否仍有使用者 |
| `ThMoveSkinWeightOm2` vs `ThMoveSkinWeight` | `core_naming.py:1283-1355` / `1358-1457` | 兩個 weight 搬移實作；UI 的 `ltlApplyF` 會依情況選一個 | 先比對輸出一致性，再合併成一個有 `useOm2` 參數的實作 |
| `thFindSkinJointF` vs `thGetSkinJointF` | `core.py:1523-1534` / `2618-2628` | 前者處理多 mesh；後者有 `for n in mesh: pass` 且直接假設 skin 存在 | `thGetSkinJointF` 應改成委派 `thFindSkinJointF`；先加空場景／無 skin 測試 |
| `ThCopySkinAndWeight.copyWeightF` 五段分支 | `core_skin.py:901-955` | `uv`／`closestJoint`／`oneToOne`／`name` 各自重複「refSize/objSize」三種情況 | 抽出 `_copyOneF(ref, obj, mode)`；保留 `cmds.copySkinWeights` 參數逐字不變 |
| `ThPrintSetMatrixData` vs `ThPrintSetAttrData` | `core.py:4154-4186` / `4189-4232` | 都是「取 selection→組字串→QApplication clipboard」 | `ThClipboardReport` 共用格式化／剪貼簿 |
| `ThAttrLockManager` vs `ThLockJointWeight` | `core_deform.py:6-51` / `core_skin.py:793-868` | 都是「記錄 attr lock→改→還原」 | `ThAttrLockSnapshot`；先確認 lock 範圍是否相同 |
| `ThDefToBlendShape` vs `thDefToBlendShapeF` | `core.py:3635-3931` / `3934-3936` | 後者只是 wrapper；前者 297 行、15 個私有方法 | 保留 wrapper；把 `ThDefToBlendShape` 內部拆成 `_targetsF`／`_rebuildF` 等已存在的方法即可，不急 |
| `ThEditBlendShape` 21 個 static method | `core_deform.py:446-853` | 同一個類別同時做 base、target、difference、ctrl、rename、reset | 依「讀取／建立／編輯／重置」拆四個合作對象；保留類別 facade |
| `ThAffectSystemList` vs `ThAffectSystem` | `core_deform.py:1585-1725` / `1728-2047` | UI 類與資料類混在同一模組；兩者共用 `affectSystem_data` | 先抽 `AffectSystemStore`（notes 讀寫），再談類別拆分 |
| `ThLiveLinkFaceData` vs `ThLiveLinkFace` | `core_anim.py:111-335` / `338-742` | 資料表（61 個 ARKit 表情）與執行邏輯分開是好的；但 `ThLiveLinkFace` 仍把 `expression`、`doExpression`、`animData` 放在 class 上 | 把可變狀態移到 instance 或 `LiveLinkSession`；資料表保持唯讀 |
| `.notes` + `eval` 的資料保存 | 40+ 處（見 §1.3） | 每個工具自己決定格式；沒有版本欄位；`eval` 直接執行場景內容 | `ThDataStore`：新資料寫 JSON，舊資料先 `ast.literal_eval` 再 fallback；保留舊 reader |
| `thGetSysMessageF` 的 `func.__globals__` 找 UI | `_boot.py:107-125` | 依賴「被裝飾函式所在模組的 globals 剛好有 ThUiMain」 | 改成顯式 `ThUiLogRouter`／注入 logger；短期先保留相容層 |
| `thDoUndoF` 無 `try/finally` | `_boot.py:132-139` | 例外時 undo chunk 不會關閉；巢狀呼叫時更難追 | `try: ... finally: cmds.undoInfo(closeChunk=True)`；加上巢狀計數 |
| `ThUiMain.toolBoxListF()` 呼叫兩次 | `ui/main.py:41-42` | 整個面板被建兩次、signal 連兩次、splitter 多一個 widget | 刪掉重複呼叫；用 UI 樹測試鎖「每個面板只出現一次」 |
| `ThUiMain.closeEvent(self)` 少 event | `ui/main.py:203-207` | Qt 呼叫時可能 `TypeError`；待確認 PySide 版本行為 | 改成 `closeEvent(self, event)` 並 `event.accept()`；先人工驗證 |

### 3.3 可抽成共用層的具體候選（依收益排序）

1. **`ThUiPanelBase`／`buildPanelF`**：吃掉 77 個 `__init__` 的前 15–25 行。只封裝「label、demo、top button、group box、margin/spacing、parent.addWidget」，不封裝各面板的內容。
2. **`ThUiListWithSlider`**：清單＋高度滑桿＋add/remove/select/hide/show；目前起碼 5 個面板各寫一次，且已有 `test_ui_layout.py` 的排序契約。
3. **`ThUiFuncListBox`**：下拉分類＋指令按鈕；目前 5 份 `setFuncListF`／`appFuncListOpenF`，且用 `eval` 執行字串。改成 `[(label, callable, demoUrl)]` 後可測試、可 lint、可避免 `NameError` 到按下按鈕才發現。
4. **`ThUiTwoListModel`**：兩個列表＋交換／加減／套用；`exchangeListF` 家族有 4 份。
5. **`ThUiCtrlColorButton`**：顏色按鈕＋`thSetCtrlColorF`＋目前顏色同步；3 份。
6. **`ThDataStore`**：`.notes` 的讀寫、版本、`literal_eval`／JSON、錯誤訊息；取代 40+ 個 `eval`。這是跨所有工具的高收益項目，但風險也高，應排在試點之後。
7. **`ThUndoScope`**：`try/finally`＋巢狀 chunk＋log；取代 `thDoUndoF` 的實作，不改裝飾器名稱。
8. **`MayaQuery`**：`findSkinNode`／`findBlendShapeNode`／`findSkinJoint`／`type`／selection 正規化；目前 `core.py`、`core_skin.py`、`core_naming.py` 各有一份類似邏輯。
9. **`CtrlFactory`**：`thMyControllerF`＋`thLocatorGrpF`＋顏色／大小／軸向；`ThCtrlToObject`、`ThVtxLocator`、`ThAimCtrl`、`ThWheelRig` 都在重造這個組合。
10. **`NamingRule`**：`_nameF` 的 suffix／replace／index 規則；`ThCtrlToObject._nameF`、`ThVtxLocator`、`ThCreateFaceCtrl` 各有一套。

> 這些共用層**不是**第一批要做的。理由見 §5.0：目前沒有 rig 場景級回歸，先抽大層會把「原本就有的 bug」與「重構引入的 bug」混在一起。

---

## 4. 風險與優先順序

評分方式：風險＝改壞的機率與爆炸半徑；影響＝受影響的功能數；收益＝後續維護／除錯／新增功能的速度。1–5 分，5 最高。

### 4.1 高風險核心（一動就全工具壞）

| 區域 | 位置 | 為什麼是高風險 | 目前保護 |
|---|---|---|---|
| 公開 facade／globals 注入（風險 5→3） | `rig/__init__.py:50-199`、`ui/__init__.py:10-52` | **風險已下調**：DD／REMOVED_TOOL 已移除，只剩 rig 自己用，不再有外部星號消費者；但 394 個公開名、388 個 `__all__` 與注入順序仍在，名字一變仍可能 import 成功但按下按鈕才 `NameError` | `test_contract.py` 鎖名稱數與 12 個簽名；但沒有鎖「每個 UI 按鈕的 handler 都存在」 |
| log／undo 裝飾器 | `_boot.py:79-152` | 219 個 UI 方法使用；吞例外、undo 不關 chunk、重導 stdout；所有工具的錯誤可見度都靠它 | 無直接測試；只有行為測試間接受影響 |
| base 工具函數 | `core.py:2187-2644`（`thTypeF`、`thFindSkinNodeF`、`thFindBlendShapeNodeF`、`thFindSkinJointF`、`thGetSkinJointF`、`thMyControllerF`、`thSetCtrlColorF`、`thLocatorGrpF`） | 幾乎每個面板都間接呼叫；命名／回傳型別一變，很多工具一起壞 | 只有 `test_behaviors.py` 的 8 個純函數；沒有場景測試 |
| UI 基底與主視窗 | `ui/widgets.py:774-1030`、`ui/main.py:13-378` | 77 個面板都繼承 `ThUiToolBox`；主視窗建構錯誤會讓整個工具開不起來 | `test_ui_layout.py` 只鎖清單／滑桿順序；沒有 widget 樹測試 |
| LiveLink | `core_anim.py:338-742` | class 級可變狀態＋socket＋背景執行緒＋`while cls.isApp`；只有 LiveLink 用，但壞掉會卡住 Maya | 無；只能人工用 iPhone 測 |
| 動作錄製執行緒 | `core_deform.py:1136-1195` | 背景執行緒直接呼叫 `cmds.getAttr`；Maya 不保證執行緒安全 | 無 |
| 臉部控制器 | `core_rig.py:22-325`（`ThCreateFaceCtrl`／`ThImportFaceUiCtrl`／`ThFaceRigEyeildFollow`） | 169＋65＋66 行；依賴 joint 命名、ctrl 命名、driven key、UI 設定檔 | 無場景測試；只有少量 UI 契約 |
| IK elasticity／VtxLocator | `core_rig.py:496-888`、`2074-2370` | 393＋297 行；`vl_grp` 硬編碼；ikHandle／curve／cluster／constraint 交錯 | 無 |
| blendShape 編輯 | `core_deform.py:446-983` | `ThEditBlendShape` 408 行、21 個 static method；`ThEditBlendShapeWrap` 128 行 | 無場景測試 |
| 權重複製／鏡像 | `core_skin.py:871-963`、`core_naming.py:347-582`、`629-1457` | 5 段重複分支、舊／新 weight 搬移並存、`maxInfluences` 與 normalize 順序 | 無 |

### 4.2 低風險高收益（適合試點）

| 區域 | 位置 | 為什麼低風險 | 收益 |
|---|---|---|---|
| 重命名／重複名稱 | `toolboxes_2.py:406-684`、`core_naming.py:1478-1529`、`core.py:2359-2386`、`core.py:585-626` | 只動物件名稱；不建 deformer／constraint；undo 可完全還原 | 建立第一個「UI→core→場景斷言→undo」樣板；改善最容易踩到的命名衝突 |
| 時間／影格換算 | `toolboxes_6.py:341-449`、`core.py:1218-1224`、`core_anim.py:1952-1975` | 幾乎純計算；已有行為測試基礎 | 幾乎零風險；可作為 harness 的 warm-up |
| rotate order | `toolboxes_3.py:322-357` | 只改 `.rotateOrder`；可精確斷言 | 低風險，適合驗證「表單→core」 |
| 控制器顏色／help text | `toolboxes_3.py:810-892`、`1121-1157` | 只改 shape 的 overrideColor／text curve | 低風險；可抽 `ThUiCtrlColorButton` |
| texture path switcher | `toolboxes_6.py:2200-2295`、`core_anim.py:12-70` | 只改 `file.fileTextureName`；可掃全場景 | 低風險；可測「掃描＋undo」 |
| 選擇集／列表工具 | `toolboxes_1.py:416-876` | 只動 selection／資料節點；不動 deformer | 中低風險；能驗證資料保存與 UI 列表 |
| 控制器建立（單純模式） | `toolboxes_3.py:1160-1501`、`core.py:4636-4811` | 建立 ctrl／group／constraint；可精確斷言；不動既有 skin | 中風險但高收益；是很多工具的基礎 |

### 4.3 排序表（建議施工順序）

| 順序 | 區域 | 風險 | 影響 | 收益 | 判斷 |
|---:|---|---:|---:|---:|---|
| 0 | 最小回歸 harness＋baseline | 1 | 5 | 5 | **先做**；沒有它，下面全部只能靠人眼（Slice 0 已完成） |
| 1 | 重命名面板（pilot） | 1 | 1 | 3 | **第一個垂直切片**；建立樣板（Slice 0 已先鎖 rename 行為） |
| 2 | 時間／影格＋rotate order 等純工具 | 1 | 1 | 2 | 暖身；順便補純函數測試 |
| 3 | 選擇集／列表工具 | 2 | 2 | 4 | 驗證資料節點與 UI 列表 |
| 4 | 控制器建立／編輯 | 3 | 4 | 5 | 核心基礎；先鎖行為再抽 `CtrlFactory` |
| 5 | 權重複製／權重規範 | 3 | 4 | 4 | 先修 `copySkinF` 的未定義回傳；再加測試 |
| 6 | 鏡像工具 | 3 | 3 | 4 | 與 rename／weight 共用資料節點模式 |
| 7 | blendShape 編輯 | 4 | 4 | 4 | 高風險；一次只改一個 static method |
| 8 | IK spline／VtxLocator | 4 | 4 | 4 | 高風險；先加 `vl_grp` 存在性檢查與測試 |
| 9 | 表情控制器／driven key | 4 | 4 | 4 | 依賴命名與資料節點；切片要含 UI 設定檔 |
| 10 | 動力學／動作錄製 | 4 | 3 | 3 | 執行緒與模擬只能半自動；先隔離 |
| 11 | LiveLink／ARKit | 5 | 3 | 3 | 最後；先做 fake UDP harness |
| 12 | 共用 UI 層（大規模） | 2 | 5 | 5 | 等 1–4 做完、模式確定後再抽 |
| 13 | `.notes`→資料層 | 3 | 5 | 5 | 跨全工具；必須有舊資料 reader 與遷移測試 |
| — | 公開 facade／注入機制 | 3 | 5 | 4 | 只剩 rig 自己用（DD／REMOVED_TOOL 已移除），風險由 5 下調到 3；**只觀察，不在這輪重寫**，任何改動都要先有「按鈕 handler 全存在」測試 |

**一句話結論：** 高風險的是「facade／裝飾器／base 工具函數」；高收益低風險的是「重命名、選擇集、時間換算、控制器建立」。先把高風險區用測試釘住，再從低風險功能開始切。

---

## 5. 切片計畫（15 個垂直切片）

> 「垂直切片」的定義：同一個功能從 UI 入口、core 方法、到 Maya 節點結果走完，包含它的行為契約與驗證。不是「把 core.py 拆檔」這種水平切片。
> 工作量是 rough estimate，含寫測試與人工驗證；不含 review 等待。標「待確認」的地方要先問主人。

### 5.0 先做共用基礎層，還是先做低風險試點？

**建議：先做「Slice 0 最小 harness ＋ Slice 1 重命名試點」，不要先做共用基礎層。**

理由：

1. **目前沒有 rig 場景級回歸。** 先抽 `ThUiPanelBase` 或 `ThDataStore`，等於在沒有安全網的情況下改 77 個面板的基礎；一旦畫面或 signal 順序變了，現有測試只驗清單／滑桿順序，抓不到。
2. **共用層的形狀要靠試點證明。** 面板骨架看起來很像，但每個面板的 top button、demo、help、copy window、form layout 都不完全一樣。先做 2–3 個試點，才能知道哪些是真正 invariant、哪些只是「當下長得像」。
3. **重命名切片風險最低、卻能建立完整樣板。** 它會走過 UI→core→場景改名→undo→錯誤訊息→人工 checklist，正好是可複用的最小垂直路徑。
4. **共用層可以在試點後「增量」插入。** 例如先做 `ThUiListWithSlider`，只改 5 個面板；確認 UI 樹與行為不變後，再推廣。不要一次做「大框架」。

例外：如果主人的目標是「先讓 6 個 toolbox 的行數下降」，可以先做一個**極薄**的 `buildPanelF`（只封裝 top button＋group box＋margin），但仍應在 Slice 1 的 harness 之後，且一個 PR 只改 2–3 個面板。

### 5.1 切片總表

> 驗證方式代號：**S**＝mayapy 腳本可斷言；**U**＝需開 Maya GUI 人工；**V**＝需 viewport／paint／playblast；**N**＝需網路或外部裝置。

| # | 切片 | 目標 | 涉及檔案 | 行為契約（不可改變） | 在 Maya 裡怎麼驗證 | 估時 | 風險 |
|---:|---|---|---|---|---|---|---|
| 0 | 最小回歸 harness＋baseline | 建立可重複的 mayapy 場景 fixture、快照、undo 斷言；把合併 main 後的 295 項固定成 baseline（Slice 0 完成後 301） | `tests/rig_harness.py`（新）、`tests/test_rig_rename.py`（新）、`tests/run_tests.py` | 不改任何產品碼；測試只在 `maya.standalone` 跑；每個 test 自己 `cmds.file(new=True)` | S：`mayapy ThRigTools/tests/run_tests.py` 應維持 295＋新增全綠；故意改壞一個斷言要轉紅 | 4–6h | 低 |
| 1 | 重命名面板（pilot） | 把「找重複／清除重複／改名／前綴／取代／清長度／交換」的行為釘住；順便抽 `NamingRule` | `ui/toolboxes_2.py:406-684`、`core_naming.py:1478-1529`、`core.py:2359-2386`、`core.py:585-626` | 相同輸入選取→相同名稱結果；重複名稱的 `#` 規則不變；namespace 不變；undo 一步還原 | S：建兩個同名 transform，呼叫 `ThRemoveDuplicateNames(objs).doRenameF()`，斷言短名唯一且 `#` 已展開（不寫死 `a1`）；`cmds.undo()` 後名稱還原。U：開面板按「搜尋／重命名」，看列表與 log | 4–6h | 低 |
| 2 | 選擇集／列表工具 | 把 selection set 的資料格式、列表操作、存讀檔與屬性快照固定 | `ui/toolboxes_1.py:416-876`、`core.py:4960-5008`、`ui/widgets.py`（list/slider） | 資料節點仍是 `mySetsSystem_data`；`.notes` 的 repr 格式不變；同一組選取的屬性快照可還原；列表順序維持目前行為（注意 `set()` 會去重且不保序，若目前就是這樣，不要「順便修」） | S：建 cube＋joint，選取後 `ThSaveObjsAttrData` 存／改值／`redoSaveF` 還原；斷言屬性值。U：建立／存檔／讀取／選取清單項目 | 1d | 中低 |
| 3 | 時間／影格＋rotate order（小型純工具） | 先做零場景風險的垂直切片，建立「純函數＋表單」樣板 | `ui/toolboxes_6.py:341-449`、`ui/toolboxes_3.py:322-357`、`core.py:1218-1224`、`core_anim.py:1952-1975` | `thTimeToFrameF` 的輸出字串與 fps 預設不變；`ThFrameToTime` 的格式不變；`.rotateOrder` 的 enum 映射不變 | S：`thTimeToFrameF(1.0,24)` 仍是 `'151200.0'`；`ThFrameToTime` round-trip；建 cube 設 `rotateOrder` 後斷言 `cmds.getAttr('.rotateOrder')`。U：按面板看輸出 | 2–3h | 低 |
| 4 | 控制器建立（ctrl objects） | 把「選物件→建 ctrl→group→constraint／connect」的行為固定；抽 `CtrlFactory` 的第一版 | `ui/toolboxes_3.py:1160-1501`、`core.py:4636-4811`、`core.py:2647-2788`、`core.py:2480-2512` | ctrl 命名仍是 `{name}_ctrl{index}`（或 `ifUseObjName` 規則）；`grpLayout` 的 group 層數不變；`ctrlMethod` 的 `constrain`／`parent`／`connect` 語意不變；不改既有物件的 transform | S：建 3 顆 joint，`ThCtrlToObject(objList=joints, name='arm', ctrlMethod='constrain').createF()`；斷言 3 個 ctrl、group 階層、constraint 節點、ctrl 形狀/顏色；`cmds.undo()` 全清。U：看 ctrl 大小／方向 | 1–1.5d | 中 |
| 5 | 控制器編輯（CV 形狀） | 固定「移動／旋轉／縮放 ctrl CV」與方向、顏色 | `ui/toolboxes_3.py:12-319`、`core_rig.py:1935-1992`、`core.py:2631-2644` | 只改 ctrl shape 的 CV；不改 transform；軸向 `x/y/z` 與 offset 符號不變；undo 還原 CV | S：建 circle ctrl，記 `cmds.xform(cv, q=True, ws=True, t=True)`；`ThEditCvShape([ctrl]).moveF('x', 1)`；斷言 CV x＋1；undo 還原。U：看形狀 | 4–6h | 低 |
| 6 | 鏡像工具 | 固定 locator 系統、左右鏡像、資料節點、key 行為 | `ui/toolboxes_2.py:687-1101`、`core_naming.py:347-582`、`core_naming.py:960-995` | `customCtrlMirror_data` 名稱與 `.notes` 格式不變；左右 transform 的鏡像公式不變；套用時的 key 時間／值不變 | S：建 L/R ctrl，記位置；`ThMirrorScaleData(...).createLocF()`／`applyF()`；斷言 R 的位置/旋轉等於 L 的鏡像；undo 還原。U：看 locator 與控制 | 1d | 中 |
| 7 | 複製權重／權重規範 | 先修 `copySkinF` 的未定義回傳，再固定 copySkinWeights 參數與 weight 結果 | `ui/toolboxes_1.py:1705-1895`、`ui/toolboxes_2.py:1932-2295`、`core_skin.py:871-963`、`core_naming.py:629-957` | skinCluster 建立參數 `mi=5, dr=4.0, tsb=True` 不變；四種 mode 的 `sa/ia` 不變；weight 數值容差內相等；maxInfluences 不變 | S：兩個 cube＋joint chain，建 skin→`ThCopySkinAndWeight([src],[dst]).copySkinF().copyWeightF('closestJoint')`；用 `cmds.skinPercent` 或 API 比較每個 vertex 的 weight；測長度不匹配時的錯誤型別（目前可能是 `UnboundLocalError`，先記錄再修）。U：paint 看權重 | 1–1.5d | 中高 |
| 8 | blendShape 編輯 | 把 base／target／difference／ctrl／reset 的行為逐項固定 | `ui/toolboxes_5.py:326-532`、`core_deform.py:446-983` | blendShape 節點名稱、target 名稱、weight 預設值不變；不改既有 target；undo 還原 | S：建 base＋兩個 target，`ThEditBlendShape.createBlendShapeF([...])`；斷言 `cmds.listAttr(bs + '.w', m=True)` 的 target 數與名稱；`addF`／`differenceF` 各一個測試；undo。U：拉 weight 看變形 | 1.5–2d | 高 |
| 9 | IK spline | 固定 ikHandle、curve、ctrl 階層、stretch 屬性與 hair 模式 | `ui/toolboxes_4.py:13-419`、`core_rig.py:496-888` | 既有 joint 不被刪除或改 orient；新增 ikHandle／curve 的命名與 parent 不變；stretch 參數不變 | S：建 6 節 joint chain，`ThIKElasticity(...).applyF()`；斷言 ikHandle、curve、ctrl 存在與 parent；移動根 joint 後看 tip 位置；undo。U：看 curve 與 ctrl | 1.5–2d | 高 |
| 10 | 表情控制器／eyelid | 固定主臉 ctrl 階層、眼睛 ctrl、eyelid follow、driven key | `ui/toolboxes_4.py:1321-1835`、`core_rig.py:22-325`、`core_ctrl.py:130-387` | 臉部 ctrl 命名／階層不變；`ThCreateFaceCtrlData.data` 的 key 不變；eyelid 的 driven key 目標不變 | S：用 `ThCreateFaceCtrlData` 建最小 face joint 組，跑 `ThCreateFaceCtrl()`；斷言 ctrl 數／名稱／parent；`ThFaceRigEyeildFollow` 後斷言 driven key 節點。U：看臉部控制器與眨眼 | 2–3d | 高 |
| 11 | driven key system | 固定資料節點、notes schema、ctrl/group 列表、key 值 | `ui/toolboxes_3.py:1871-2349`、`ui/main.py:706-862`、`core_ctrl.py:130-387` | `drivenKeySystem_data` 名稱與 `.notes` 格式不變；`getDrivenKeyDataF`／`setDrivenKeyDataF` 可 round-trip；刪除工具只刪自己的資料 | S：建 ctrl＋attr，`ThDrivenKeySystem` 建系統→存→清場景→讀回；比較 notes 與 key 值；undo。U：看面板列表與 Graph Editor | 1–1.5d | 中高 |
| 12 | 動力學 ctrl／outliner | 固定 ctrl 屬性、nucleus/nCloth/hairSystem 連接、display 切換 | `ui/toolboxes_4.py:2448-2551`、`ui/toolboxes_5.py:14-132`、`core_deform.py:1285-1486`、`core.py:1970-2009` | ctrl 自訂屬性名稱／預設值不變；`ThConnDynNode` 的連接對象不變；display 只改指定屬性 | S：建 nCloth／hairSystem／nucleus，跑 `ThDynamicsCtrl`／`ThConnDynNode`；斷言 attr 與 connection；`thDynOutlinerF` 只選節點不改場景。U/N：播放模擬看行為 | 1.5–2d | 中高 |
| 13 | LiveLink／ARKit | 先把 socket／執行緒隔離成可測 session；固定 UDP 協定與 ctrl 映射 | `ui/toolboxes_6.py:1445-2146`、`core_anim.py:111-742`、`core_anim.py:968-1280` | ARKit ctrl 名稱與 61 個表情映射不變；UDP 封包格式不變；沒有 ARKit rig 時只 warning、不改場景 | S：用 fake UDP sender 送一包固定 bytes，斷言 `arkitData`／ctrl 值；沒有 rig 時 `appF` 回 warning。N/U：真 iPhone 連線、存檔／加載、expression | 2–3d | 最高 |
| 14 | 共用 UI 層（大規模） | 把已證明的面板骨架、列表、funcList、顏色按鈕、雙列表抽成共用層 | `ui/widgets.py`、`ui/toolboxes_1..6.py` | 每個面板的 widget 樹、文字、signal、objectName、排列順序不變；公開類別名稱與建構子不變 | S：新增 widget 樹快照測試（`findChildren`、`text()`、`objectName()`）；跑既有 UI layout 測試；U：開每個模式看排版 | 2–3d | 中 |

> 切片 14 的「大規模」是相對的：一次只改 2–3 個面板，PR 不要超過 400–500 行 diff。

### 5.2 每個切片的共同驗收條件

1. `mayapy ThRigTools/tests/run_tests.py`：既有 295 項＋新測試全綠（Slice 0 後為 301 項）。
2. rig 對外公開名單一工具內自我一致即可：`dir(rig)` 非 dunder 為 394、`rig.__all__` 為 388、`EXPECTED_TOP_LEVEL_SYMBOLS` 為 353；這是本次重算後的值（DD／REMOVED_TOOL 移除不影響 `rig/`），變動時要同步更新 `test_contract.py`。
3. 新增的行為測試至少包含：
   - 正常路徑（建 fixture → 執行 → 斷言節點圖／屬性）。
   - 空選取／錯誤型別／缺節點（至少一個）。
   - `cmds.undo()` 後場景快照回到執行前。
4. 人工 checklist（§6.3）中與該切片有關的項目要打勾，並留截圖或 log。
5. 不改 `.notes` 格式、不改公開名稱、不改 UI 文字（除非切片明確要求）。
6. 新程式碼不得新增：裸 `except`、`eval`、硬編碼資料節點名、`global`；若必須，PR 說明理由並加測試。

### 5.3 第一個切片：Slice 1「重命名面板」

**為什麼是它：**

- 只動名稱，不動 deformer／constraint／skin；任何錯誤都能用 undo 回復。
- 已有兩個清楚的 core 入口：`ThRemoveDuplicateNames`（`core_naming.py:1478`）與 `thBatchRenameF`（`core.py:2359`），很適合建立「core 直接呼叫」的測試樣板。
- 會經過 `thDoUndoF`／`thGetSysMessageF`，可順便驗證「例外不會讓 undo chunk 卡住」這個高風險點。
- 失敗時影響面小，不會讓主人不敢再用工具。

**先做什麼：**

1. 在 `tests/rig_harness.py` 建 `newSceneF()`、`polyCubeF()`、`namesF()`、`snapshotNamesF()`（Slice 0 已完成）。
2. 寫 `test_rig_rename.py`（Slice 0 已完成）：
   - `ThRemoveDuplicateNames([a, b]).doRenameF()`：斷言短名唯一、`#` 規則。
   - `thBatchRenameF(objs, 'foo')`：斷言唯一且以 `foo` 開頭（不寫死 `foo1`／`foo2`）。
   - `cmds.undo()`：名稱回到原狀。
3. 在 `ui/toolboxes_2.py` 只抽 `NamingRule`（若需要）與 handler 的參數收集；**不要**改 UI 排版。
4. 跑完整測試＋人工開面板按一輪。

**預期風險：** 低。唯一要小心的是 `cmds.rename` 對 `#` 的編號規則在不同 Maya 版本可能不同；測試用「唯一性＋字首＋# 已展開」，不鎖固定 `a1`。目前只在 Maya 2027.1 實測；2024 的 PySide2 版本待補跑。

---

## 6. 測試現況與最小回歸 harness

### 6.1 現在有什麼

`ThRigTools/tests/` 有 9 個 `test_*.py`＋`run_tests.py`＋`__init__.py`（`data/dd_public_names_461.txt` 已隨 DD 移除）。合併 main `8fd4dd0` 後實跑：

```text
Ran 295 tests in 7.330s
OK
SUMMARY tests=295 ok=295 fail=0 error=0 skip=0 status=PASS
TIMING standalone=2.602s import=0.093s tests=7.343s total=10.274s
```

| 測試檔 | 測試數 | 測什麼 | 對 rig 的意義 |
|---|---:|---|---|
| `test_behaviors.py` | 8 | 純函數：`thListToMelF`、`thFilterNameListF`、`thAverageDataF`、`thScaleValueRangeF`、`thRemoveStrNumF`、`thGetFullNamespaceF`、`_thVlScalePointInTriF`、`thTimeToFrameF` | rig 行為測試原本只有這個檔；不碰場景 |
| `test_contract.py` | 6 | `rig` import、394 個公開名、353 個頂層符號、導覽文件列數、12 個簽名 | 鎖住「搬檔沒搬壞」，不鎖行為 |
| `test_ui_layout.py` | 3 | 清單在上、高度滑桿在下（tentacle／select set／label list；dd export／igs 已移除） | 只比對原始碼插入順序，不開 GUI |
| `test_fk_select.py` | 20 | `fk_select` 的 FK 鏈選取（14 組案例、DAG／constraint／offsetParentMatrix） | 很好的場景測試樣板，但只覆蓋獨立模組 |
| `test_tentacle_spring.py` | 50 | 觸手跟隨模擬（鏈偵測、bake、disable、undo、bake 後狀態） | 場景級行為測試的參考範本 |
| `test_tentacle_spring_ui.py` | 41 | 觸手 UI 契約、安裝器、狀態文字、list slider 位置 | UI 原始碼契約，不開 GUI |
| `test_tentacle_wave.py` | 110 | 觸手波動（表達式、layer、tri、bake、rebuild、remove） | 目前最完整的場景／資料契約 |
| `test_tentacle_wave_ui.py` | 49 | 觸手波動 UI 契約、bake 區、preset、layer | 同上 |
| `test_installers.py` | 8 | 安裝器存在、shelf 去重、reload 順序 | 不測實際 shelf GUI |

> Slice 0 新增 `rig_harness.py`（helper，不是 test_*）與 `test_rig_rename.py`（6 項），總數變 301。dd／removed_tool 契約測試（12＋13 項）已隨 `8fd4dd0` 移除，所以基線由 322 降到 295。

**結論：** 可以在 `mayapy`／`maya.standalone` 跑，且很快；Slice 0 後多了 rename／undo／錯誤路徑的場景樣板，但 **rig 其他本體（77 個面板、6 個 core_* 模組）仍幾乎沒有場景行為測試**。目前的安全網主要是「名字與簽名不變」＋ rename 樣板，不是「每個按鈕按下去結果不變」。

### 6.2 缺什麼

| 缺口 | 具體影響 | 優先補的切片 |
|---|---|---|
| 沒有 rig 場景 fixture | 控制器、skin、BS、IK、driven key 都只能人工點 | **Slice 0 已補**（`rig_harness.py`；其他功能待逐切片加 fixture） |
| 沒有 undo 回歸 | `thDoUndoF` 的 chunk 問題、工具改壞場景後無法回復 | Slice 0 已補 rename／batch rename；其餘切片沿用 `assertUndoRestoresF` |
| 沒有錯誤路徑 | 空選取、缺 skin、錯型別常常只印 warning 或 silent return | Slice 0 已補 rename 空列表／缺物件；其餘見 Slice 1／4／7 |
| 沒有資料節點 round-trip | `.notes`／`eval` 的格式與舊場景相容性沒測 | Slice 2／6／11 |
| 沒有 UI widget 樹 | 面板重複、double `toolBoxListF()`、signal 重連都抓不到 | Slice 14 |
| 沒有 Maya 2024（PySide2）實測 | 目標已是 2024+；本機只在 2027.1（PySide6）跑過，Qt5/Qt6 與內部模組差異未知 | Slice 0 後補一輪 2024 驗證 |
| 沒有 GUI 自動化 | paint、playblast、file dialog、LiveLink、shelf 拖曳只能人工 | 人工 checklist |

### 6.3 最小可行回歸 harness 設計

**目標：** 讓每個切片都能用 `mayapy` 建場景、跑 core、斷言節點圖／屬性、undo，不需要開 GUI。

Slice 0 已實作最小版本；後續切片再往同一支 harness 加 fixture：

```text
ThRigTools/tests/
  rig_harness.py          # 已實作：fixture + snapshot + undo helpers
  test_rig_rename.py      # 已實作：Slice 0/1 的 rename 行為
  test_rig_ctrl.py        # Slice 4/5（待補）
  test_rig_skin.py        # Slice 7（待補）
  test_rig_blendshape.py  # Slice 8（待補）
  test_rig_ik.py          # Slice 9（待補）
  test_rig_data.py        # Slice 2/6/11 的 .notes round-trip（待補）
```

`rig_harness.py` 目前的介面（實際簽名）：

```python
# 每個 test 自己開新場景；不要依賴上一個 test
def newSceneF(startFrame=1, endFrame=40): ...      # file(new=True) + 固定 playback
def polyCubeF(name='pCube', **kwargs): ...         # 回傳 transform
def jointChainF(count=3, spacing=1.0, prefix='j'): ...  # 沿 +X，回傳 joint 清單
def namesF(objs): ...                              # 回傳短名（long name 最後一段）
def snapshotNamesF(objs=None): ...                 # 排序後 long name；None = 全場景 transform
def assertUniqueNamesF(objs, message=''): ...      # 短名存在且唯一
@contextlib.contextmanager
def undoChunkF(): ...                              # 等同 thDoUndoF 的單一 chunk
def assertUndoRestoresF(actionF, objs=None, message=''): ...  # 快照→動作→undo→比對
```

> 尚未實作但後續會用到的 `skinnedMeshF`、`blendShapeF`、`snapshotF(attrs)`、`assertConnectedF`、`assertWeightsCloseF` 留在各切片補，不先寫空殼。

**測試樣板（`test_rig_rename.py` 的實際做法）：**

```python
class _RigSceneTestCase(unittest.TestCase):
    def setUp(self):
        newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)

# 同名 transform 要放在不同 group，短名才會真的碰撞
grpA = cmds.group(empty=True, name='dupGrpA')
a = cmds.polyCube(name='dup')[0]
cmds.parent(a, grpA)
grpB = cmds.group(empty=True, name='dupGrpB')
b = cmds.polyCube(name='dupTmp')[0]
b = cmds.rename(b, 'dup')
cmds.parent(b, grpB)

before = snapshotNamesF([a_long, b_long])
with undoChunkF():
    rig.ThRemoveDuplicateNames([a_long, b_long]).doRenameF()
cmds.undo()
assert snapshotNamesF([a_long, b_long]) == before
```

**斷言原則：**

- 節點圖：`cmds.objExists`、`cmds.nodeType`、`cmds.listRelatives`、`cmds.listConnections`；排序後再比對，避免 `cmds.ls` 順序不穩。
- 屬性：`cmds.getAttr` 加容差；transform 用 `cmds.xform(q=True, ws=True, m=True)` 比矩陣。
- 權重：用 `cmds.skinPercent` 或 `cmds.getAttr(skin + '.weightList[i].weights')`；不要只比 `maxInfluences`。
- undo：每個切片至少一個 `cmds.undo()` 測試；如果工具內部有多個 chunk，測「一次 undo 是否全部還原」。
- 錯誤路徑：`with self.assertRaises(...)` 或檢查 warning 訊息；若目前是 silent return，先記錄成「現狀契約」，不要順便改成 raise（那是行為改變）。
- 每個 test `addCleanup(cmds.file, new=True, force=True)`；不要讓場景跨 test 汙染。

**第一批測試的現況：**

1. ~~`test_rig_smoke.py`~~：Slice 0 把 smoke 併進 `test_rig_rename.py` 的 `TestHarness`（fixture＋snapshot＋undo），沒有另開檔。
2. `test_rig_rename.py`（**已完成**）：`ThRemoveDuplicateNames`、`thBatchRenameF`、錯誤路徑、undo。
3. `test_rig_time.py`（待補）：`thTimeToFrameF`（已有）＋`ThFrameToTime` round-trip。
4. `test_rig_ctrl.py`（待補）：`ThCtrlToObject`／`thMyControllerF`／`ThEditCvShape`。
5. `test_rig_data.py`（待補）：`ThSaveObjsAttrData` 的存／改／還原；`ThGrpSaveData` 的 notes round-trip。

### 6.4 哪些功能天生只能人工驗

| 功能 | 原因 | 人工 checklist |
|---|---|---|
| shelf 安裝／移除／拖曳 | Maya shelf 是 GUI 狀態；`install_*.py` 用 `maya.mel` | 拖 install 檔進 Maya→看 shelf 按鈕→重裝不重複→移除 |
| 主視窗 docking／floating／collapse | `MayaQWidgetDockableMixin` 與 Qt 事件迴圈 | 開／關／停靠左右／浮動／切模式／收合全部面板／copy window |
| 權重 paint | `cmds.artAttrSkinPaintCtx` 需要 viewport 與互動 | 選 mesh→進 paint→筆刷大小／值／鎖定→看 weight |
| playblast | 需要 viewport／movie 輸出 | 設 range→playblast→看檔案與畫面 |
| file dialog／拖放 | `QFileDialog`／OS drag-drop | 匯出／匯入權重、開路徑、批量 reference、載入 csv／ma |
| LiveLink | UDP＋iPhone＋背景執行緒 | 連線→表情→key→bake→斷線→關視窗不卡 |
| 動態模擬播放 | nCloth／hair 需要時間軸播放 | 建 nCloth／hair→播 1–40 格→看 ctrl／display |
| 控制器形狀／顏色／字型 | 視覺外觀；source-level 測不到 | 每個 ctrl style、顏色 0–31、UI 字型／中文翻譯 |
| 進度條／長流程 | `QApplication.processEvents`／sleep | 跑大批次→看進度條更新、關閉不卡 |
| undo 跨互動 | 使用者連續操作與 chunk 邊界 | 每個功能按一次→Ctrl+Z 一次→場景回到原狀 |

### 6.5 在 Maya 2027 GUI 裡跑（2027.1 mayapy 壞掉時的替代）

本機 2027.1 的 mayapy 目前壞在 `from maya import OpenMayaUI`
（`DLL load failed while importing _OpenMayaUI`），所以 `run_tests.py` 在 2027 跑不起來。
替代方案是在主人平常開著的 Maya 2027 GUI 裡，用 `tests/run_in_maya.py` 跑同一套測試。

Script Editor 一行（把 `<repo>` 換成實際路徑）：

```python
p = r"<repo>\ThRigTools\tests\run_in_maya.py"
exec(open(p, encoding="utf-8").read(), {"__file__": p})
```

- 路徑由 `os.path.dirname(os.path.abspath(__file__))` 自己算；exec 沒帶 `__file__` 時會退回從 cwd／`sys.path`／已載入的 `thRigToolsFiles` 找 `ThRigTools/tests/run_in_maya.py`，不必寫死。
- **先清再跑**：移除 `sys.modules` 內所有 `thRigToolsFiles*` 與 tests 目錄下的模組（含 `rig_harness`），再把 tests 與 ThRigTools 插到 `sys.path[0]`。不清會指到 GUI 早先載入的舊包。
- 用 `unittest.discover` 跑，摘要與 `run_tests.py` 相同（`tests=… ok=… fail=… error=… skip=…`），並列出 FAIL／ERROR／skip 清單。
- 可選參數：`--pattern "test_rig_*.py"`（檔名 pattern）、`--include-gui-unfriendly`（GUI 下硬跑已知不適用的測試，除錯用）、`--evidence-dir <dir>`（寫 `stdout.txt`＋簡化 `manifest.json`）。GUI 內可先設 `THRIG_RUN_OPTIONS = {"pattern": "test_rig_*.py"}` 再 exec。
- 同一支檔在 mayapy／batch 也能跑，等同 `run_tests.py` 的路徑。

GUI 下 2 項已知不適用（`test_tentacle_spring.py`）；判斷方式是 `cmds.about(batch=True)` 為 False：

| 測試 | GUI 下不適用的原因 | 處理 |
|---|---|---|
| `test_remove_is_clean` | `cmds.scriptJob(listJobs=True)` 的總數含 GUI 既有 job，對不上（實測 271 vs 276） | GUI 下 `skipTest`，理由寫在訊息；不改斷言 |
| `test_disable_returns_to_rest` | disable 後的彎曲量受 GUI 即時評估／播放狀態影響（實測約 10.4°，batch < 0.1°） | 同上 |

這 2 項在 mayapy／batch 下**不會**被跳過，斷言也沒有放寬。實測：2027 GUI 為
`tests=402 ok=400 fail=0 error=0 skip=2`；2026 mayapy 跑 `run_tests.py` 與
`run_in_maya.py` 都是 `tests=402 ok=402 fail=0 error=0 skip=0`。

### 6.6 人工回歸 checklist（每個切片至少跑相關項）

- [ ] 開 Maya 2024 以上（建議 2027.1；2024 是 PySide2／Qt5 驗證點），開 `ThUiMain`，四個模式都能切換。
- [ ] 每個面板的 `+`／`...`／`?` 按鈕：copy window、help text、demo 連結都正常。
- [ ] 面板收合／展開、一鍵收合、清單高度滑桿。
- [ ] 選取空物件／只選一個／選錯型別：訊息合理，不會讓 undo chunk 卡住。
- [ ] 執行後 Ctrl+Z 一次，場景回到執行前（至少檢查節點數、名稱、transform）。
- [ ] 重開場景／重開 Maya：`.notes` 資料仍可讀，舊場景可開啟。
- [ ] 中／英文切換：文字不溢出、不亂碼。
- [ ] 若是 paint／playblast／LiveLink／dynamics：照 §6.4 的專項步驟。

---

## 7. 建議工作節奏

### 7.1 分支與 PR

- 一個切片一個 branch：`refactor/rig-slice-01-rename`、`refactor/rig-slice-04-ctrl-create`。
- 一個 PR 只做一個切片；diff 盡量 < 400–500 行（含測試）。超過就拆。
- PR 標題：`[rig][slice N] <功能>：<行為契約> 不變`。
- PR 描述固定四段：
  1. 這個切片的使用者行為（按哪裡→做什麼）。
  2. 行為契約（哪些名稱／節點／屬性不變）。
  3. 驗證：`mayapy run_tests.py` 結果、新增測試、人工 checklist。
  4. 風險與回滾方式。
- 不要在同一個 PR 順便改 UI 樣式、翻譯、依賴版本或無關 bug。

### 7.2 舊碼與新碼並存／切換

- **公開 facade 不動**：`rig/__init__.py` 的 394 個名字與 `__all__` 不動；新實作放在新模組或新函數，舊公開名委派給新實作。
- **UI 類別不動**：面板類別名稱、建構子 `(parent, check)`、`ThUiToolBox` 繼承不變；只改內部方法。
- **資料格式雙讀**：`.notes` 先讀舊格式（`ast.literal_eval` 優先，必要時 fallback `eval`），新寫入可先維持舊格式；等下一個版本再切 JSON，並保留舊 reader。
- **逐步替換**：例如 `ThCopySkinAndWeight.copyWeightF` 先抽 `_copyOneF`，原本五段分支改成呼叫它；外部行為不變，測試先綠再刪舊段。
- **不要用「大爆炸」開關**：Maya 工具沒有可靠的 feature flag；用「舊入口→新實作」的 strangler 方式，比環境變數開關容易回滾。
- **保留舊版一到兩個 release**：`ThReconstructionParentOld`、`thGetObjAnimRangeF__old` 這類先標 deprecated，確認沒有 UI／外部呼叫再刪。

### 7.3 每個切片的 Definition of Done

1. 行為契約寫在 PR／測試裡，且測試會因故意改壞而轉紅（mutation 至少一次）。
2. 既有 295 項＋新測試全綠（Slice 0 後 301 項）；`dir(rig)`／`__all__`／頂層符號數不變。
3. 人工 checklist 相關項目完成，附截圖或 log（放 `.smoke-evidence/`，已 gitignore）。
4. 沒有新增裸 `except`、`eval`、硬編碼資料節點、`global`；若必須，PR 說明。
5. 文件更新：`docs/RIG_PY_NAVIGATION.md`（若行號／結構變）、本報告的切片狀態、`docs/WORKFLOW.md`（若驗收流程變）。
6. 回滾方式寫清楚：單一 commit revert 即可；資料格式改動要能降級讀取。

### 7.4 停損與 review

- 估時超過 **1.5 倍**→停下來回報，不硬撐。
- 同一問題改兩次不過→回報，不要第三次硬改。
- 任何切片要動到公開 facade／`_boot`→先問主人，不自行決定。
- Review 時先看「行為契約與測試」，再看 diff；不要只看程式碼風格。
- 每次 merge 後跑一次 `mayapy run_tests.py`；每個月跑一次 L3 smoke／人工 checklist，避免 UI 漂移。

### 7.5 這輪不建議做的事

- 不要一次把 `toolboxes_1..6` 重排或重新命名類別。
- 不要刪除任何「看起來沒用」的類別；它們可能是 `funcList` 的 `eval` 目標（既有文件已提醒）。
- 不要改 `thGetSysMessageF` 的尋找 UI 方式（`func.__globals__`）而不加測試；它是 219 個 UI 方法的日誌路徑。
- 不要為每個按鈕寫一個新 core 函數；先確認舊行為，再抽共用層。
- 不要承諾 Maya 2023 以下（2021–2023）相容；目標已是 2024+，2024 的 PySide2 仍要補實測。






---

## 附錄 A：各檔符號清單（`class`／頂層 `def` 的行號）

> 這份清單用來定位；方法（縮排的 `def`）不列，請用名稱 grep。

### `_boot.py`（155 行）

函數：`thGetResourcePathF`:72、`thGetSysMessageF`:79、`thDoUndoF`:132、`thNoUndoF`:142

### `core.py`（5319 行）

類別：`ThLanguage`:12、`ThUiConfig`:52、`ThEditNormals`:2843、`ThFreeParent`:2864、`ThMatrixSetPose`:2919、`ThDeformEdit`:2963、`ThAttrTypeConverter`:2997、`ThVlSysSkinDrivenConstraint`:3086、`ThSetDeltaMushWeight`:3159、`ThGetObjLayoutVis`:3200、`ThSnapVerticesToNearest`:3330、`ThCopyPointNormal`:3407、`ThSetTestPoseAnim`:3554、`ThCreateInBetweenAttr`:3577、`ThDefToBlendShape`:3635、`ThJointLayoutGrp`:3939、`ThSplitAttrData`:3954、`ThDelNoneConGrp`:4008、`ThSelectIsTypeCtrl`:4036、`ThDuplicateObjConGrpWeight`:4057、`ThSwitchSkinAll`:4079、`ThSetListAttrDataToSelect`:4108、`ThSetHIKAttr`:4130、`ThBatchReference`:4141、`ThPrintSetMatrixData`:4154、`ThPrintSetAttrData`:4189、`ThAimCtrl`:4440、`ThCtrlToObject`:4636、`ThMultipleControl`:4814、`ThAnimKeyChangeType`:4862、`ThSaveObjsAttrData`:4960、`ThDistanceSoftLocator`:5011、`ThCurveCreateJoint`:5205、`ThInitUi`:5284

頂層函數：

- `thUnlockDefaultNodesF`:749、`thSwapPositionsF`:759、`thCopyAndConnectAttributesF`:767、`thGetSoftSelectWeightDataF`:828、`thSortByHierarchyF`:845
- `thGetFullNamespaceF`:882、`thSetRendAttr`:890、`thPrintUserScriptNodesF`:911、`thFlattenModelToUvF`:916、`thClearCgAbBlastPanelOptChangeCallbackF`:953
- `copyCurveShapeF`:963、`thSelectSkinVtxF`:992、`thGetSelectedAnimLayerF`:1025、`thCreateProximityWrapF`:1039、`thInteractivePlaybackF`:1054
- `thGetObjAnimRangeF__old`:1062、`thGetObjAnimRangeF`:1089、`thListToMelF`:1143、`thGetMainChannelBoxF`:1153、`thGetVtxDataF`:1164
- `thAttributeExistsF`:1179、`thAssignNSolverF`:1183、`thSelCreateNonlinearF`:1190、`thReAnimAttrAppF`:1205、`thTimeToFrameF`:1218
- `thBatchSetKeyToFrameF`:1227、`thAdsorptionAndConstrainF`:1240、`thDuplicateWithoutChildrenF`:1254、`thFollowObjAnimF`:1273、`thFaceToCamF`:1310
- `thPivotToWorldF`:1346、`thPrintUseNucleusF`:1352、`thDeleteNotNucleusF`:1367、`thSetPaintWeightFreeF`:1379、`thFilterNameListF`:1386
- `thGetPolyUvPosF`:1400、`thPlayBlastF`:1413、`thFilterTransformMoveF`:1419、`thBatchSetKeyF`:1438、`thAverageDataF`:1450
- `thScaleValueRangeF`:1465、`thFindVtxSameF`:1472、`thFindLayerObjF`:1483、`thFindJointConnectMeshF`:1490、`thFindSkinJointF`:1523
- `thFindSkinNodeF`:1537、`thFindBlendShapeNodeF`:1563、`thKeyTangentModeF`:1599、`thSwitchJointScaleAttrF`:1606、`thResetBindPoseF`:1615
- `thFromPythonPrintSelectF`:1623、`thIntegrationListF`:1653、`thDeleteRepeatMaterialF`:1667、`thSelectAnimLayerF`:1701、`thVertexCreateLocF`:1714
- `thDisconnectHairNucleusF`:1774、`thBatchOffsetF`:1793、`thCopyAndAlignF`:1835、`thEditPivotF`:1847、`thVtxJointF`:1856
- `thCreateTxtF`:1865、`thSetShapeAttrF`:1904、`thDataTransferF`:1920、`thDeleteDrivenKeyF`:1958、`thDynOutlinerF`:1970
- `thFieldTurbulenceF`:2012、`thGrpParentF`:2044、`thCvToFollowLocF`:2075、`thSetNoAniF`:2115、`thDelNamespaceF`:2133
- `thDelUnknownF`:2149、`thRandDataF`:2159、`thSoftToClusterF`:2167、`thTypeF`:2187、`thClearStrF`:2201
- `thJointDrawStyleF`:2214、`thGetMouseCoordinatesF`:2227、`thSelectJointVtxF`:2238、`thGetMaterialF`:2251、`thUseSelMaterialF`:2286
- `thBatchEnableF`:2294、`thOpenPathF`:2344、`thBatchRenameF`:2359、`thSelCreateJointF`:2389、`thMirrorJointF`:2399
- `thWeightToCtrlF`:2433、`thRemoveStrNumF`:2464、`thLocatorGrpF`:2480、`thObjForObjSkinF`:2515、`thDefSineSwirlRigF`:2523
- `thCtrlDefaultPoseF`:2550、`thDeleteConstrainNodeF`:2564、`thReplaceCurveShapeF`:2582、`thReverseConnectF`:2602、`thGetSkinJointF`:2618
- `thSetCtrlColorF`:2631、`thMyControllerF`:2647、`thObjectCurveF`:2791、`thLockHiddenAttrF`:2821、`thDefToBlendShapeF`:3934
- `_thVlScalePointInTriF`:4239、`_thVlScaleLiveShapeF`:4252、`_thVlScaleVtxSetsF`:4261、`_thVlScaleFaceDataF`:4267、`_thVlScaleFollicleListF`:4281
- `_thVlScaleReorderF`:4300、`thCreateVlScaleClusterF`:4323、`thGetParentMainWindowF`:5278

### `core_ctrl.py`（387 行）

類別：`ThBsToSkinWeight`:6、`ThLimitInformation`:117、`ThDrivenKeySystem`:130

### `core_naming.py`（1529 行）

類別：`ThUVComparer`:6、`ThObjectSorter`:64、`ThSelectCustomizeObj`:139、`ThSetToMaterial`:178、`ThOffsetConnect`:249、`ThConversionMatrix`:265、`ThMoveSkinWeightToNewJoint`:320、`ThMirrorScaleData`:347、`ThRenameExchange`:585、`ThRenameClearLen`:619、`ThCopyWeightApi`:629、`ThCtrlMirrorData`:960、`ThTwoListTools`:998、`ThTwoObjWeightBlend`:1112、`ThMoveSkinWeightOm2`:1283、`ThMoveSkinWeight`:1358、`ThSelectPointIndex`:1460、`ThRemoveDuplicateNames`:1478

### `core_skin.py`（963 行）

類別：`ThSimplifyPolyDoSkin`:6、`ThCoordinateCreateMeshLocal`:104、`ThModifyJointQuantity`:158、`ThCoordinateCreateMesh`:239、`ThCreateChPoly`:251、`ThEditSkinWeightSmooth`:305、`ThJointAxialToWorld`:346、`ThTransformDisplay`:379、`ThSelectTypeObject`:399、`ThSoftToSkin`:478、`ThReconstructionParentOld`:570、`ThReconstructionParent`:653、`ThSelectWeightVtx`:747、`ThLockJointWeight`:793、`ThCopySkinAndWeight`:871

### `core_deform.py`（2064 行）

類別：`ThAttrLockManager`:6、`ThBlendShapeCleaner`:54、`ThReSkinAndBs`:171、`ThSmoothAnimCv`:273、`ThBackMocapRotate`:335、`ThPtInpObjChangeEx`:365、`ThEditBlendShape`:446、`ThEditBlendShapeWrap`:856、`ThSplitMeshPlane`:986、`ThShootAttrAnim`:1136、`ThSetMeshPoint`:1198、`ThSkinSplitBlendShape`:1249、`ThDynamicsCtrl`:1285、`ThConnDynNode`:1443、`ThExtrudeJoint`:1489、`ThAffectSystemList`:1585、`ThAffectSystem`:1728、`ThRandSelect`:2050

### `core_anim.py`（2146 行）

類別：`ThTexturePathSwitcher`:12、`ThObjAverager`:73、`ThLiveLinkFaceData`:111、`ThLiveLinkFace`:338、`ThEditArkit`:745、`ThEditArkitAnimation`:790、`ThArkitCustomFace`:968、`ThSmoothIkAnim`:1283、`ThModifyPivotBoundingBox`:1457、`ThResetBlendShape`:1469、`ThGrpSaveData`:1539、`ThEditSelectJointSkinWeight`:1569、`ThLoopValueRangeLimit`:1740、`ThDefToSkin`:1764、`ThClearChShapeNode`:1924、`ThFrameToTime`:1952、`ThDisconnectConnect`:1978、`ThRigCreateCtrl`:2054

### `core_rig.py`（2370 行）

類別：`ThCreateFaceCtrlData`:11、`ThCreateFaceCtrl`:22、`ThImportFaceUiCtrl`:193、`ThFaceRigEyeildFollow`:260、`ThDuplicateWithoutChildrenCon`:328、`ThVertexFollicle`:448、`ThIKElasticity`:496、`ThReelRig`:891、`ThTwoListSequential`:1067、`ThDefSoftCtrl`:1149、`ThAdsorptionObj`:1213、`ThRigMouth`:1278、`ThHair`:1549、`ThObjOffsetObjs`:1676、`ThCreateFollowObjsJoint`:1732、`ThWheelRig`:1769、`ThFindVtxMaxDis`:1879、`ThEditCvShape`:1935、`ThTwoObjCtrl`:1995、`ThVtxLocator`:2074

### `ui/widgets.py`（1033 行）

類別：`ThUiTreeWidget`:13、`ThUiPlainTextEdit`:34、`ThUiSplitter`:55、`ThUiFlowLayout`:61、`ThUiSelectFolders`:126、`ThUiScrollAreaWithAnimation`:186、`ThUiFormLayout`:285、`ThUiLabelAnnotation`:299、`ThUiFieldLabel`:308、`ThCheckButton`:352、`ThUiPushButton`:381、`ThUiAppPushButton`:391、`ThUiFrameGrp`:465、`ThUiSeparationLine`:478、`ThUiFontComboBox`:497、`ThUiListWidget`:507、`ThUiDoubleSpinBox`:535、`ThUiSpinBox`:550、`ThUiComboBox`:564、`ThUiSlider`:601、`ThUiCheckBox`:639、`ThUiRadioButtonBox`:671、`ThUiToolBoxTopBtn`:698、`ThUiToolBox`:774、`ThUiModifyClassData`:821、`ThUiOther`:950

### `ui/main.py`（865 行）

類別：`ThUiMain`:13、`ThUiLogoShow`:381、`ThUiTimeRangeBox`:423、`ThUiCreateFaceCtrlData`:459、`ThUiCtrlStyleListData`:466、`ThUiLineBox`:490、`ThUiLineBoxList`:566、`ThUiLineBoxAttr`:626、`ThUiLineBoxAttrList`:641、`ThUiLineBoxObjAttr`:660、`ThUiToolBoxDeleteDvKey`:706

### `ui/progress.py`（112 行）

類別：`ThUiProgressBar`:11

### `ui/toolboxes_1.py`（2442 行）

類別：`ThUiToolBoxCommonBox`:10、`ThUiToolBoxSelectSet`:416、`ThUiToolBoxSelectType`:879、`ThUiToolBoxCommonSkinTools`:1063、`ThUiToolBoxSkinJoint`:1405、`ThUiToolBoxCopyWeight`:1705、`ThUiToolBoxSkinWeight`:1898、`ThUiToolBoxSmoothWeight`:2307、`ThUiToolBoxSoftToSkinWeight`:2372

### `ui/toolboxes_2.py`（2306 行）

類別：`ThUiToolBoxExportSkinWeight`:11、`ThUiAuthorInformation`:223、`ThUiToolBoxRename`:406、`ThUiToolBoxMirrorTransform`:687、`ThUiToolBoxListTool`:1104、`ThUiToolBoxListToList`:1492、`ThUiToolBoxSelectIndex`:1705、`ThUiToolBoxNamespaceSelect`:1753、`ThUiToolBoxTransferSkinWeight`:1932、`ThUiToolBoxWeightSpecification`:2131、`ThUiEditCtrlColorData`:2298

### `ui/toolboxes_3.py`（2427 行）

類別：`ThUiToolBoxEditCtrl`:12、`ThUiToolBoxRotateOrder`:322、`ThUiToolBoxLimitInformation`:360、`ThUiToolUiCtrl`:729、`ThUiToolBoxHelpTxt`:810、`ThUiBsFunc`:895、`ThUiToolBoxBsToSkinWeight`:908、`ThUiToolBoxCtrlBlendShape`:984、`ThUiCtrlColor`:1121、`ThUiToolBoxCtrlToObject`:1160、`ThUiToolBoxObjToCtrl`:1504、`ThUiToolBoxDrivenKeySys`:1871、`ThUiToolBoxAnimToDrivenKey`:2352

### `ui/toolboxes_4.py`（2554 行）

類別：`ThUiToolBoxIkElasticity`:13、`ThUiToolBoxDefSoft`:422、`ThUiToolBoxAimCtrl`:478、`ThUiToolBoxSequentialStartDual`:606、`ThUiToolBoxSequentialStartSingle`:795、`ThUiToolBoxMouthRig`:1030、`ThUiToolBoxFaceRig`:1321、`ThUiToolBoxReelRig`:1838、`ThUiToolBoxObjectCurve`:1948、`ThUiToolBoxCurveJoint`:2017、`ThUiToolBoxFollowCvLoc`:2148、`ThUiToolBoxWeightToCtrl`:2203、`ThUiToolBoxWheel`:2321、`ThUiToolBoxFollowOffset`:2397、`ThUiToolBoxDynamicsOutliner`:2448

### `ui/toolboxes_5.py`（2335 行）

類別：`ThUiToolBoxDynCtrl`:14、`ThUiToolBoxRand`:135、`ThUiToolBoxEditBlendShape`:326、`ThUiToolBoxWrapBs`:535、`ThUiToolBoxSkinWeightSetBs`:748、`ThUiToolBoxSkinWeightSplitMdl`:814、`ThUiToolBoxDynCommon`:1029、`ThUiToolBoxFields`:1152、`ThUiToolBoxExtrudeJoint`:1210、`ThUiToolBoxAffectSystem`:1595、`ThUiToolBoxSmoothAnimCv`:1874、`ThUiToolBoxShootAttrAnim`:2056、`ThUiToolBoxPtInpObjChangeEx`:2203

### `ui/toolboxes_6.py`（2502 行）

類別：`ThUiToolBoxDefToSkin`:15、`ThUiToolBoxLoopValueRangeLimit`:277、`ThUiToolBoxTimeFrameConvert`:341、`ThUiToolBoxAlignAndKey`:452、`ThUiToolBoxSolverDisplay`:581、`ThUiToolBoxEditSelectJointSkinWeight`:723、`ThUiToolBoxSelRangeNameObj`:1098、`ThUiToolBoxBsScaleWeight`:1188、`ThUiToolBoxModifyPivotBoundingBox`:1263、`ThUiToolBoxSmoothIkAnim`:1319、`ThUiToolBoxArkitCustomFace`:1445、`ThUiLiveLinkFace`:1591、`ThUiObjAverager`:2149、`ThUiToolBoxTexturePathSwitcher`:2200、`ThUiToolBoxEditAdv`:2298、`ThUiToolBoxVlSys`:2424

### 公開契約（合併 main `8fd4dd0` 後重算）

- `dir(rig)` 非 dunder：**394**
- `rig.__all__`：**388**
- `rig/` 頂層符號：**353**（241 class＋112 function）
- `rig/` 總行數：**31,780**
- 測試：**295 項全過**（9 個 test_*.py；mayapy／Maya 2027.1，7.3 秒）；Slice 0 新增 6 項後為 **301 項**
- 註：DD／REMOVED_TOOL／removed_tool 已移除，上述 rig 數字不變；但 dd／removed_tool 的 461／478 個名字與 394 公開名的外部約束已失效。


---

## 附錄 B：`funcList` 下拉選單指令全表

> 這些是面板內「分類→指令」的下拉選單，總共 112 個。`eval()` 執行的是字串；優化時應改成 callable 表，但行為要逐字保留。

### B1. `ui/toolboxes_1.py` `ThUiToolBoxCommonBox`（面板 `:10`）

| 行 | 按鈕文字 | 指令 |
|---:|---|---|
| 272 | 軸心至中 — (選擇物件執行) | `thPivotToWorldF(cmds.ls(sl=True))` |
| 274 | 軸心吸附 — (最後加選參考物件) | `thEditPivotF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])` |
| 277 | 軸心吸附並受約束(parent) — (最後加選參考物件) | `thAdsorptionAndConstrainF(cmds.ls(sl=True), "parent")` |
| 279 | 軸心吸附並受約束(point) — (最後加選參考物件) | `thAdsorptionAndConstrainF(cmds.ls(sl=True), "point")` |
| 281 | 篩選頂點數量, 顏色相同的 curve — (最後加選參考物件) | `ThSelectIsTypeCtrl(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])` |
| 285 | 篩選出相同的 mesh — (最後加選參考物件) | `cmds.select(thFindVtxSameF(cmds.ls(sl=True)),r=True)` |
| 288 | 根據所選對象的數量進行複制 — (最後加選參考物件) | `thCopyAndAlignF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])` |
| 292 | 複製並對齊 — (最後加選參考物件) | `thCopyAndAlignF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1],True)` |
| 295 | 移除命名空間 — (直接執行) | `thDelNamespaceF()` |
| 297 | 刪除未知節點 — (直接執行) | `thDelUnknownF()` |
| 298 | 打印當前選擇物件 — (選擇物件執行) | `thFromPythonPrintSelectF()` |
| 300 | 打印設定物件矩陣數據 — (選擇物件執行) | `ThPrintSetMatrixData()` |
| 302 | 打印設定物件屬性數值 — (選擇物件執行) | `ThPrintSetAttrData(None)` |
| 304 | 打印設定物件屬性數值(移動) — (選擇物件執行) | `ThPrintSetAttrData(["tx","ty","tz"])` |
| 306 | 打印設定物件屬性數值(旋轉) — (選擇物件執行) | `ThPrintSetAttrData(["rx","ry","rz"])` |
| 308 | 反轉選擇順序 — (選擇物件執行) | `cmds.select(cmds.ls(sl=True)[::-1])` |
| 310 | 交換名稱 — (選擇兩個物件執行) | `ThRenameExchange([cmds.ls(sl=True)[0]], [cmds.ls(sl=True)[1]])` |
| 313 | 交換位置 — (選擇兩個物件執行) | `thSwapPositionsF(cmds.ls(sl=True)[0], cmds.ls(sl=True)[1])` |
| 316 | clear "CgAbBlastPanelOptChangeCallback" — (direct apply) | `thClearCgAbBlastPanelOptChangeCallbackF()` |
| 319 | print user script nodes — (direct apply) | `thPrintUserScriptNodesF()` |
| 323 | 打開該檔路徑 | `thOpenPathF("file")` |
| 324 | 打開預設路徑 | `thOpenPathF("default")` |
| 325 | 打開當機時文件保存的路徑 | `thOpenPathF("temp")` |
| 327 | 批量 reference — (選擇檔案執行) | `ThBatchReference()` |
| 329 | 頂點數值傳遞 — (先選擇參考物件，後選擇要修改的物件) | `ThSetMeshPoint().applyF(cmds.ls(sl=True)[0],cmds.ls(sl=True)[1])` |
| 333 | 頂點數值傳遞(規格化 shape) — (先選擇參考物件，後選擇要修改的物件) | `ThSetMeshPoint().applyF(cmds.ls(sl=True)[0],cmds.ls(sl=True)[1], isCorrectionBaseShape=True)` |
| 336 | 頂點數值傳遞(undo) — (直接執行) | `ThSetMeshPoint().resetCoordinateF()` |
| 338 | 關閉所有 blendShape 編輯狀態 — (直接執行) | `ThEditBlendShape.offEditF()` |
| 340 | 根據物件名稱重新命名 BlendShape 與 Skin — (選擇物件執行) | `ThEditBlendShape.reBsNameF(isReSkin=True)` |
| 342 | 選擇面向攝影機的面 — (選擇物件執行) | `thFaceToCamF(cmds.ls(sl=True)[0])` |
| 344 | 刪除多餘 shape — (選擇物件執行) | `ThClearChShapeNode(cmds.ls(sl=True), True)` |
| 346 | 刪除多餘 shape(type=shape) — (直接執行) | `ThClearChShapeNode(isPrint=True)` |
| 348 | reset render stats — (select objects apply) | `thSetRendAttr()` |
| 350 | 重建 mesh "BlendShape" 和 "SkinWeight" — (選擇模型執行) | `ThReSkinAndBs(cmds.ls(sl=True))` |
| 352 | 重建 mesh "BlendShape" 和 "SkinWeight"(複製) — (選擇模型執行) | `ThReSkinAndBs(cmds.ls(sl=True), True)` |
| 354 | 捕捉頂點到最近的 — (選擇要讀取的頂點按下按鈕; 選擇要設置的頂點再次按下按鈕) | `ThSnapVerticesToNearest.stepSnapVerticesToNearestF()` |
| 357 | 設定選定的頂點法線 — (選擇要讀取的頂點按下按鈕; 選擇要設置的頂點再次按下按鈕) | `ThCopyPointNormal.copySelectedVertexInfoF()` |
| 360 | 清除小的混合形狀變化(threshold=0.015) — (選擇模型執行) | `ThBlendShapeCleaner.appSelCleanSmallMorphChangesF(threshold=0.015)` |
| 362 | 將模型展平至 UV — (選擇模型執行) | `thFlattenModelToUvF()` |
| 365 | 開/ 關 visibility 屬性 — (選擇物件執行) | `thSetShapeAttrF(cmds.ls(sl=True), "visibility")` |
| 367 | 開/ 關 template 屬性 — (選擇物件執行) | `thSetShapeAttrF(cmds.ls(sl=True), "template")` |
| 370 | 選擇到材質球 — (選擇物件執行) | `cmds.select(thGetMaterialF(cmds.ls(sl=True)), r=True)` |
| 372 | 套用最後選擇模型之材質 — (最後加選參考物件) | `thUseSelMaterialF(cmds.ls(sl=True))` |
| 374 | 套用 reference 材質後刪除本地材質 — (直接執行) | `thDeleteRepeatMaterialF(print_=True)` |
| 376 | 解鎖相關節點鎖定(無法指定材質問題) — (直接執行) | `thUnlockDefaultNodesF()` |
| 379 | 將 Key 模式設定為 spline — (直接執行) | `thKeyTangentModeF("spline")` |
| 381 | 將 Key 模式設定為 clamped — (直接執行) | `thKeyTangentModeF("clamped")` |
| 383 | 將 Key 模式設定為 linear — (直接執行) | `thKeyTangentModeF("linear")` |
| 386 | set driven key | `cmds.SetDrivenKey()` |
| 388 | 動畫曲線編輯器 | `cmds.GraphEditor()` |
| 390 | 元件編輯器 | `cmds.ComponentEditor()` |
| 392 | blend Shape 編輯器 | `cmds.ShapeEditor()` |
| 394 | 材質編輯器 | `cmds.HypershadeWindow()` |
| 396 | 雕刻筆刷 — (舊) | `mel.eval("artPuttyToolScript 3")` |
| 398 | 命名空間編輯器 | `mel.eval("namespaceEditor")` |

### B2. `ui/toolboxes_1.py` `ThUiToolBoxCommonSkinTools`（面板 `:1063`）

| 行 | 按鈕文字 | 指令 |
|---:|---|---|
| 1329 | 切換開/ 關所有 skin "envelope" 屬性 — (直接執行) | `ThSwitchSkinAll("envelope")` |
| 1331 | 切換開/ 關所有 skin "skinningMethod" 屬性 — (直接執行) | `ThSwitchSkinAll("skinningMethod")` |
| 1333 | 開關 joint "segmentScaleCompensate" 屬性 — (選擇骨骼執行) | `thSwitchJointScaleAttrF(cmds.ls(sl=True))` |
| 1335 | 重新設定 skin bind pose — (選擇 root 骨骼執行) | `thResetBindPoseF()` |
| 1337 | 在選擇的頂點上創建 joint — (選擇 vertex 執行) | `thVtxJointF(cmds.ls(sl=True, fl=True))` |
| 1339 | 顯示/ 隱藏骨骼 — (選擇骨骼執行) | `thJointDrawStyleF(cmds.ls(sl=True))` |
| 1341 | 選擇 skin node — (選擇模型執行) | `cmds.select(thFindSkinNodeF(cmds.ls(sl=True)), r=True)` |
| 1352 | 選擇受選定網格上的指定關節影響的頂點 — (選擇骨骼與模型執行) | `thSelectSkinVtxF()` |
| 1355 | 移動權重到新骨骼 — (選擇骨骼執行) | `ThMoveSkinWeightToNewJoint(cmds.ls(sl=True))` |
| 1357 | 依據子骨骼數量創建歸納群組 — (選擇骨骼列表執行) | `ThJointLayoutGrp()` |
| 1360 | 測試骨架權重動畫 — (選擇物件執行) | `ThSetTestPoseAnim(cmds.ls(sl=True))` |
| 1362 | 取得矩陣資料 — (選擇物件列表執行) | `ThMatrixSetPose.getF(cmds.ls(sl=True))` |
| 1365 | 設置矩陣資料 — (選擇物件列表執行) | `ThMatrixSetPose.setF()` |
| 1368 | 依據軟選擇設定 DeltaMush 權重 — (選擇物件啟用軟選擇後執行) | `ThSetDeltaMushWeight().setWeightF()` |
| 1371 | 依據軟選擇設定 DeltaMush 權重(返回) — (選擇模型列表執行) | `ThSetDeltaMushWeight().backF()` |

### B3. `ui/toolboxes_3.py` `ThUiToolBoxEditCtrl`（面板 `:12`）

| 行 | 按鈕文字 | 指令 |
|---:|---|---|
| 196 | 刪除約束 — (選擇物件執行) | `thDeleteConstrainNodeF(cmds.ls(sl=True))` |
| 198 | 從選擇模型複制混合形狀 — (選擇物件與屬性執行) | `ThEditBlendShape.getSelectAttrF()` |
| 201 | 斷開/ 恢復 物件連接1 — (選擇物件執行) | `ThDisconnectConnect("disconnectAttr_data1").switchF(cmds.ls(sl=True))` |
| 204 | 斷開/ 恢復 物件連接2 — (選擇物件執行) | `ThDisconnectConnect("disconnectAttr_data2").switchF(cmds.ls(sl=True))` |
| 206 | 傳遞屬性值 — (最後加選參考物件) | `ThSetListAttrDataToSelect()` |
| 208 | 傳遞連接 — (最後加選參考物件) | `ThDisconnectConnect().transferF(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1])` |
| 212 | 創建 group — (選擇物件執行) | `cmds.select(thLocatorGrpF(cmds.ls(sl=True)), r=True)` |
| 214 | 清理層級下無作用的 group — (選擇主要父物件執行) | `ThDelNoneConGrp(cmds.ls(sl=True))` |
| 217 | 連接 locator — (選擇 group 執行) | `ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConLocF(False)` |
| 220 | 連接 locator(同步層級關係) — (選擇 group 執行) | `ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConLocF(True)` |
| 223 | 頂點創建毛囊 — (選擇頂點執行) | `ThVertexFollicle(cmds.ls(sl=True,fl=True)).applyF()` |
| 226 | 頂點創建定位器 — (選擇頂點執行) | `thVertexCreateLocF(cmds.ls(sl=True, fl=True))` |
| 228 | 替換控制器造型 — (最後加選參考物件) | `thReplaceCurveShapeF(cmds.ls(sl=True))` |
| 230 | 設置為不能移動 — (選擇物件執行) | `thSetNoAniF(cmds.ls(sl=True))` |
| 232 | 在物件周圍創建 joint (樣式1) — (直接執行) | `ThFindVtxMaxDis(cmds.ls(sl=True,fl=True)).createF("anise")` |
| 235 | 在物件周圍創建 joint (樣式2) — (直接執行) | `ThFindVtxMaxDis(cmds.ls(sl=True,fl=True)).createF()` |
| 238 | 篩選有數值的 transform — (選擇物件執行) | `thFilterTransformMoveF()` |
| 239 | 複製控制器並連接屬性(連接) — (選擇物件執行) | `ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConCtrlF(True,False)` |
| 242 | 複製控制器並連接屬性(連接, 連動) — (選擇物件執行) | `ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConCtrlF(True,True)` |
| 245 | 物件變換屬性添加權重設定 — (選擇物件執行，物件需要有父、子層級) | `ThDuplicateObjConGrpWeight(cmds.ls(sl=True))` |
| 248 | 分割屬性 — (選擇物件與屬性執行) | `ThSplitAttrData(mode="+")` |
| 250 | 分割屬性權重 — (選擇物件與屬性執行) | `ThSplitAttrData(mode="*")` |
| 252 | 創建 in between 屬性(Soft) — (選擇物件與屬性執行) | `ThCreateInBetweenAttr().softF()` |
| 254 | 創建 in between 屬性(EX) — (選擇物件與屬性執行) | `ThCreateInBetweenAttr().exF()` |
| 256 | 根據父層級對物件重新排序 — (選擇物件列表執行) | `thSortByHierarchyF()` |
| 258 | 將來源物件的屬性列表添加到目標物件，並用新增的屬性連接來源屬性 — (先選擇要添加屬性物件，後加選參考物件與屬性列表) | `thCopyAndConnectAttributesF(cmds.ls(sl=True)[-1], thGetMainChannelBoxF(), cmds.ls(sl=True)[0])` |
| 261 | 自定義屬性 float 轉為 int — (選擇物件與數性執行) | `ThAttrTypeConverter.convertAttributesF(cmds.ls(sl=True), thGetMainChannelBoxF(), "int")` |
| 263 | 自定義屬性 int 轉為 float — (選擇物件與數性執行) | `ThAttrTypeConverter.convertAttributesF(cmds.ls(sl=True), thGetMainChannelBoxF(), "float")` |
| 265 | 添加 lattice 對模型影響 — (選擇模型與 lattice 執行) | `ThDeformEdit.selConnFfdGeoF(cmds.ls(sl=True), mode="add")` |
| 267 | 移除 lattice 對模型影響 — (選擇模型與 lattice 執行) | `ThDeformEdit.selConnFfdGeoF(cmds.ls(sl=True), mode="rm")` |

### B4. `ui/toolboxes_5.py` `ThUiToolBoxDynCommon`（面板 `:1029`）

| 行 | 按鈕文字 | 指令 |
|---:|---|---|
| 1132 | 交互式撥放工具 — (直接執行) | `thInteractivePlaybackF()` |
| 1133 | 將選擇的力學節點斷開解算器連接 — (選擇 hairSystem 執行) | `thDisconnectHairNucleusF(cmds.ls(sl=True))` |
| 1136 | 批量創建解算器 — (選擇力學節點執行) | `thAssignNSolverF(cmds.ls(sl=True))` |
| 1138 | 刪除未使用的解算器 — (直接執行) | `thDeleteNotNucleusF()` |
| 1140 | 打印使用的解算器名稱 — (選擇力學節點執行) | `thPrintUseNucleusF()` |
| 1142 | 設置 HIK IK 屬性 — (直接執行) | `ThSetHIKAttr.setArmIkF()` |
| 1143 | 批量 KEY 屬性到 Frame — (選擇物件與屬性執行) | `thBatchSetKeyToFrameF()` |
| 1144 | 指定屬性移出動畫層 — (選擇物件列表與屬性執行) | `thReAnimAttrAppF()` |

### B5. `ui/toolboxes_6.py` `ThUiToolBoxVlSys`（面板 `:2424`）

| 行 | 按鈕文字 | 指令 |
|---:|---|---|
| 2476 | 應用 VL 系統，依據 weight 設定 parent constrain — (選擇物件列表，最後加選 VL 執行) | `ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="parent").applyConstraintsF()` |
| 2480 | 應用 VL 系統，依據 weight 設定 point constrain — (選擇物件列表，最後加選 VL 執行) | `ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="point").applyConstraintsF()` |
| 2484 | 應用 VL 系統，依據 weight 設定 rotate constrain — (選擇物件列表，最後加選 VL 執行) | `ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="rotate").applyConstraintsF()` |
| 2488 | 應用 VL 系統，依據 weight 設定 scale constrain — (選擇物件列表，最後加選 VL 執行) | `ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="scale").applyConstraintsF()` |

