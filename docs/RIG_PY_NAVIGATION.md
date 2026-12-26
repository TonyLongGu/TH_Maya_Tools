# rig 套件導覽（原 rig.py）

> 由 `docs/tools/th_rig_index.py` 自動產生。行號對應產生當下的檔案內容。
> 手動改動 `rig/` 內的檔案結構後要重跑產生器，否則行號會偏。

## 這是什麼

`ThRigTools/thRigToolsFiles/rig.py` 在 2026-11-09（階段1）已拆成 **`rig/` 套件**，
2026-11-09（階段2）再把 `core.py` 的 92 個 feature 類別拆成 `core_ctrl`／`core_naming`／`core_skin`／
`core_deform`／`core_anim`／`core_rig` 六個模組。第四階段將 UI 設定、訊息和進度呈現分到 UI 一側。
公開入口仍為 `thRigToolsFiles.rig`。指定取用核心名稱時只需核心模組，星號匯入會一併解析既有 UI 匯出。

| 項目 | 拆檔前（單一 rig.py） | 現在 |
|---|---|---|
| 檔案數 | 1 | 26 |
| 總行數 | 31,275 | 32,829 |
| 單檔最大 | 31,275 | 4,675（core.py） |
| 類別 | 240 | 241 |
| 頂層函數 | 112 | 136 |

共用場景函數在 `rig/core.py`（4675 行），六個 feature 模組沿用既有核心相容層。

## 檔案總表

| 檔案 | 行數 | 類別 | 函數 | 用途 |
|---|---|---|---|---|
| `__init__.py` | 170 | 0 | 2 | 入口  核心相容層及延遲 UI 匯出 |
| `__main__.py` | 20 | 0 | 0 | __main__ 套件直接執行入口（原 test 段） |
| `_boot.py` | 92 | 0 | 3 | _boot   Maya 核心匯入、資源路徑、翻譯和 undo |
| `_clipboard.py` | 16 | 0 | 1 | host     依需要使用 Maya 工作階段的文字剪貼簿 |
| `_host_ui.py` | 256 | 3 | 5 | ui       Qt、UI 啟動與訊息轉接 |
| `_progress_api.py` | 35 | 1 | 2 | core    操作範圍的進度介面 |
| `_ui_exports.py` | 170 | 0 | 0 | 入口  舊 UI 名稱的宣告模組 |
| `core.py` | 4675 | 31 | 108 | core    場景函數、共用類別與 VL scale |
| `core_anim.py` | 2228 | 18 | 0 | anim    動畫／ARKit（階段 2 第 5 批，18 類） |
| `core_ctrl.py` | 445 | 3 | 0 | ctrl    控制器（階段 2 第 1 批，3 類） |
| `core_data.py` | 35 | 0 | 2 | data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr） |
| `core_deform.py` | 2201 | 18 | 0 | deform  變形／blendShape（階段 2 第 4 批，18 類） |
| `core_naming.py` | 1865 | 18 | 0 | naming  命名／權重（階段 2 第 2 批，18 類） |
| `core_rig.py` | 2517 | 20 | 0 | rig     骨架／控制器（階段 2 第 6 批，20 類） |
| `core_skin.py` | 961 | 15 | 0 | skin    蒙皮／權重（階段 2 第 3 批，15 類） |
| `ui/__init__.py` | 25 | 0 | 2 | ui      在取用名稱時匯入其宣告模組 |
| `ui/main.py` | 854 | 3 | 0 | ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭） |
| `ui/progress.py` | 147 | 1 | 1 | ui       ThUiProgressBar 與進度呈現轉接 |
| `ui/text_size.py` | 98 | 0 | 6 | ui       即時字級、局部快捷鍵與文字版面 |
| `ui/toolboxes_1.py` | 2519 | 9 | 0 | ui       工具箱分頁 1 |
| `ui/toolboxes_2.py` | 2293 | 11 | 0 | ui       工具箱分頁 2 |
| `ui/toolboxes_3.py` | 2453 | 13 | 0 | ui       工具箱分頁 3 |
| `ui/toolboxes_4.py` | 2549 | 15 | 0 | ui       工具箱分頁 4 |
| `ui/toolboxes_5.py` | 2320 | 13 | 0 | ui       工具箱分頁 5 |
| `ui/toolboxes_6.py` | 2381 | 15 | 0 | ui       工具箱分頁 6 |
| `ui/widgets.py` | 1504 | 34 | 4 | ui       GUI 通用性元件（原「GUI (通用性)」段） |

命名統計：頂層函數 **136** 個，其中嚴格符合 `th*F` 的 **107** 個（例外 29 個：`thSetRendAttr`、`copyCurveShapeF`、`thGetObjAnimRangeF__old`、6 個 `_thVlScale*` 私有函數）；類別 **241** 個（`ThUi*` 114、非 UI 127）。

（舊版文件寫「Class 段 126 個非 UI 類別」是錯的：該段實際 **116** 個，126 是全檔非 UI 總數；該 116 類已於階段 2 拆成六個 `core_*` 模組，其中 92 類搬出、24 類孤兒留在 `core.py`。）

## 關鍵入口

| 符號 | 位置 | 說明 |
|---|---|---|
| `thGetResourcePathF` | _boot.py:61 | 資源路徑（圖示／字型／.ma／語言檔） |
| `thGetSysMessageF` | _host_ui.py:202 | 系統訊息裝飾器，全檔連接數最高（243 邊） |
| `thDoUndoF` | _boot.py:68 | undo chunk 裝飾器（240 邊） |
| `ThUiConfig` | _host_ui.py:47 | QSS 樣式與 UI 設定資料 |
| `ThUiMain` | ui/main.py:12 | 主視窗（MayaQWidgetDockableMixin） |
| `ThUiLogoShow` | ui/main.py:650 | 啟動 logo 視窗，安裝器會一起開 |
| `ThInitUi` | _host_ui.py:138 | UI 初始化，initDataF() 由安裝器呼叫 |
| `ThUiProgressBar` | ui/progress.py:11 | 進度條，Class 段有 6 處呼叫 |

## 常用指令

```powershell
Select-String -LiteralPath <檔案> -Pattern "^\s*def thXxxF"   # 找函數
mayapy docs\tools\th_rig_index.py                         # 重算索引（路徑相對 repo 根）
```

## 各檔符號清單

行號為 `def`／`class` 那行；方法（縮排的 def）不列，用名稱 grep 即可。

### `__init__.py`（170 行）

入口  核心相容層及延遲 UI 匯出

| 符號 | 行號 |
|---|---|
| `_getRigExportF` | 158 |
| `_rigDirF` | 164 |


### `_boot.py`（92 行）

_boot   Maya 核心匯入、資源路徑、翻譯和 undo

| 符號 | 行號 |
|---|---|
| `thGetResourcePathF` | 61 |
| `thDoUndoF` | 68 |
| `thNoUndoF` | 79 |


### `_clipboard.py`（16 行）

host     依需要使用 Maya 工作階段的文字剪貼簿

| 符號 | 行號 |
|---|---|
| `_copyToClipboardF` | 5 |


### `_host_ui.py`（256 行）

ui       Qt、UI 啟動與訊息轉接

| 符號 | 行號 |
|---|---|
| `ThUiConfig` | 47 |
| `thGetParentMainWindowF` | 128 |
| `_UiPreferenceSignals` | 134 |
| `ThInitUi` | 138 |
| `_activeMainClassF` | 182 |
| `_guiProgressPresenterF` | 187 |
| `_withUiProgressF` | 193 |
| `thGetSysMessageF` | 202 |


### `_progress_api.py`（35 行）

core    操作範圍的進度介面

| 符號 | 行號 |
|---|---|
| `_NoProgress` | 7 |
| `_useProgressF` | 20 |
| `_progressOperationF` | 29 |


### `core.py`（4675 行）

core    場景函數、共用類別與 VL scale

| 符號 | 行號 |
|---|---|
| `thUnlockDefaultNodesF` | 13 |
| `thSwapPositionsF` | 23 |
| `thCopyAndConnectAttributesF` | 31 |
| `thGetSoftSelectWeightDataF` | 92 |
| `thSortByHierarchyF` | 109 |
| `thGetFullNamespaceF` | 146 |
| `thSetRendAttr` | 154 |
| `thPrintUserScriptNodesF` | 175 |
| `thFlattenModelToUvF` | 180 |
| `thClearCgAbBlastPanelOptChangeCallbackF` | 217 |
| `copyCurveShapeF` | 227 |
| `thSelectSkinVtxF` | 256 |
| `thGetSelectedAnimLayerF` | 289 |
| `thCreateProximityWrapF` | 303 |
| `thInteractivePlaybackF` | 318 |
| `thGetObjAnimRangeF__old` | 326 |
| `thGetObjAnimRangeF` | 353 |
| `thListToMelF` | 407 |
| `thGetMainChannelBoxF` | 417 |
| `thGetVtxDataF` | 428 |
| `thAttributeExistsF` | 443 |
| `thAssignNSolverF` | 447 |
| `thSelCreateNonlinearF` | 454 |
| `thReAnimAttrAppF` | 469 |
| `thTimeToFrameF` | 482 |
| `thBatchSetKeyToFrameF` | 489 |
| `thAdsorptionAndConstrainF` | 502 |
| `thDuplicateWithoutChildrenF` | 516 |
| `thFollowObjAnimF` | 535 |
| `thFaceToCamF` | 572 |
| `thPivotToWorldF` | 608 |
| `thPrintUseNucleusF` | 614 |
| `thDeleteNotNucleusF` | 629 |
| `thSetPaintWeightFreeF` | 641 |
| `thFilterNameListF` | 648 |
| `thGetPolyUvPosF` | 662 |
| `thPlayBlastF` | 675 |
| `thFilterTransformMoveF` | 681 |
| `thBatchSetKeyF` | 700 |
| `thAverageDataF` | 712 |
| `thScaleValueRangeF` | 727 |
| `thFindVtxSameF` | 734 |
| `thFindLayerObjF` | 745 |
| `thFindJointConnectMeshF` | 752 |
| `thFindSkinJointF` | 785 |
| `thFindSkinNodeF` | 799 |
| `thFindBlendShapeNodeF` | 825 |
| `thKeyTangentModeF` | 861 |
| `thSwitchJointScaleAttrF` | 868 |
| `thResetBindPoseF` | 877 |
| `thFromPythonPrintSelectF` | 885 |
| `thIntegrationListF` | 914 |
| `thDeleteRepeatMaterialF` | 928 |
| `thSelectAnimLayerF` | 962 |
| `thVertexCreateLocF` | 975 |
| `thDisconnectHairNucleusF` | 1035 |
| `thBatchOffsetF` | 1054 |
| `thCopyAndAlignF` | 1096 |
| `thEditPivotF` | 1108 |
| `thVtxJointF` | 1117 |
| `thCreateTxtF` | 1126 |
| `thSetShapeAttrF` | 1165 |
| `thDataTransferF` | 1181 |
| `thDeleteDrivenKeyF` | 1219 |
| `thDynOutlinerF` | 1231 |
| `thFieldTurbulenceF` | 1285 |
| `thGrpParentF` | 1317 |
| `thCvToFollowLocF` | 1348 |
| `thSetNoAniF` | 1388 |
| `thDelNamespaceF` | 1406 |
| `thDelUnknownF` | 1422 |
| `thRandDataF` | 1432 |
| `thSoftToClusterF` | 1440 |
| `thTypeF` | 1460 |
| `thClearStrF` | 1474 |
| `thJointDrawStyleF` | 1490 |
| `thGetMouseCoordinatesF` | 1503 |
| `thSelectJointVtxF` | 1514 |
| `thGetMaterialF` | 1527 |
| `thUseSelMaterialF` | 1562 |
| `thBatchEnableF` | 1570 |
| `thOpenPathF` | 1620 |
| `thBatchRenameF` | 1635 |
| `thSelCreateJointF` | 1669 |
| `thMirrorJointF` | 1679 |
| `thWeightToCtrlF` | 1713 |
| `thRemoveStrNumF` | 1744 |
| `thLocatorGrpF` | 1760 |
| `thObjForObjSkinF` | 1795 |
| `thDefSineSwirlRigF` | 1803 |
| `thCtrlDefaultPoseF` | 1830 |
| `thDeleteConstrainNodeF` | 1844 |
| `thReplaceCurveShapeF` | 1862 |
| `thReverseConnectF` | 1882 |
| `thGetSkinJointF` | 1898 |
| `thSetCtrlColorF` | 1911 |
| `thMyControllerF` | 1927 |
| `thObjectCurveF` | 2071 |
| `thLockHiddenAttrF` | 2101 |
| `ThEditNormals` | 2123 |
| `ThFreeParent` | 2144 |
| `ThMatrixSetPose` | 2199 |
| `ThDeformEdit` | 2243 |
| `ThAttrTypeConverter` | 2277 |
| `ThVlSysSkinDrivenConstraint` | 2366 |
| `ThSetDeltaMushWeight` | 2439 |
| `ThGetObjLayoutVis` | 2480 |
| `ThSnapVerticesToNearest` | 2610 |
| `ThCopyPointNormal` | 2687 |
| `ThSetTestPoseAnim` | 2834 |
| `ThCreateInBetweenAttr` | 2857 |
| `ThDefToBlendShape` | 2915 |
| `thDefToBlendShapeF` | 3216 |
| `ThJointLayoutGrp` | 3221 |
| `ThSplitAttrData` | 3236 |
| `ThDelNoneConGrp` | 3290 |
| `ThSelectIsTypeCtrl` | 3318 |
| `ThDuplicateObjConGrpWeight` | 3339 |
| `ThSwitchSkinAll` | 3361 |
| `ThSetListAttrDataToSelect` | 3389 |
| `ThSetHIKAttr` | 3411 |
| `ThBatchReference` | 3422 |
| `ThPrintSetMatrixData` | 3435 |
| `ThPrintSetAttrData` | 3469 |
| `_thVlScalePointInTriF` | 3518 |
| `_thVlScaleLiveShapeF` | 3531 |
| `_thVlScaleVtxSetsF` | 3540 |
| `_thVlScaleFaceDataF` | 3546 |
| `_thVlScaleFollicleListF` | 3560 |
| `_thVlScaleReorderF` | 3579 |
| `thCreateVlScaleClusterF` | 3602 |
| `ThAimCtrl` | 3719 |
| `ThCtrlToObject` | 3915 |
| `ThMultipleControl` | 4131 |
| `ThAnimKeyChangeType` | 4179 |
| `ThSaveObjsAttrData` | 4277 |
| `ThDistanceSoftLocator` | 4404 |
| `ThCurveCreateJoint` | 4598 |
| `_getLegacyCoreExportF` | 4668 |


### `core_anim.py`（2228 行）

anim    動畫／ARKit（階段 2 第 5 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThTexturePathSwitcher` | 13 |
| `ThObjAverager` | 74 |
| `ThLiveLinkFaceData` | 112 |
| `ThLiveLinkFace` | 339 |
| `ThEditArkit` | 835 |
| `ThEditArkitAnimation` | 880 |
| `ThArkitCustomFace` | 1058 |
| `ThSmoothIkAnim` | 1365 |
| `ThModifyPivotBoundingBox` | 1539 |
| `ThResetBlendShape` | 1551 |
| `ThGrpSaveData` | 1622 |
| `ThEditSelectJointSkinWeight` | 1648 |
| `ThLoopValueRangeLimit` | 1817 |
| `ThDefToSkin` | 1841 |
| `ThClearChShapeNode` | 2001 |
| `ThFrameToTime` | 2029 |
| `ThDisconnectConnect` | 2060 |
| `ThRigCreateCtrl` | 2136 |


### `core_ctrl.py`（445 行）

ctrl    控制器（階段 2 第 1 批，3 類）

| 符號 | 行號 |
|---|---|
| `ThBsToSkinWeight` | 6 |
| `ThLimitInformation` | 117 |
| `ThDrivenKeySystem` | 130 |


### `core_data.py`（35 行）

data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）

| 符號 | 行號 |
|---|---|
| `readNotesF` | 21 |
| `writeNotesF` | 30 |


### `core_deform.py`（2201 行）

deform  變形／blendShape（階段 2 第 4 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThAttrLockManager` | 9 |
| `ThBlendShapeCleaner` | 57 |
| `ThReSkinAndBs` | 174 |
| `ThSmoothAnimCv` | 276 |
| `ThBackMocapRotate` | 338 |
| `ThPtInpObjChangeEx` | 368 |
| `ThEditBlendShape` | 448 |
| `ThEditBlendShapeWrap` | 886 |
| `ThSplitMeshPlane` | 1048 |
| `ThShootAttrAnim` | 1198 |
| `ThSetMeshPoint` | 1260 |
| `ThSkinSplitBlendShape` | 1311 |
| `ThDynamicsCtrl` | 1347 |
| `ThConnDynNode` | 1525 |
| `ThExtrudeJoint` | 1617 |
| `ThAffectSystemList` | 1717 |
| `ThAffectSystem` | 1861 |
| `ThRandSelect` | 2187 |


### `core_naming.py`（1865 行）

naming  命名／權重（階段 2 第 2 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThUVComparer` | 17 |
| `ThObjectSorter` | 75 |
| `ThSelectCustomizeObj` | 150 |
| `ThSetToMaterial` | 189 |
| `ThOffsetConnect` | 260 |
| `ThConversionMatrix` | 276 |
| `ThMoveSkinWeightToNewJoint` | 331 |
| `ThMirrorScaleData` | 358 |
| `ThRenameExchange` | 660 |
| `ThRenameClearLen` | 696 |
| `ThCopyWeightApi` | 713 |
| `ThCtrlMirrorData` | 1250 |
| `ThTwoListTools` | 1303 |
| `ThTwoObjWeightBlend` | 1417 |
| `ThMoveSkinWeightOm2` | 1586 |
| `ThMoveSkinWeight` | 1661 |
| `ThSelectPointIndex` | 1761 |
| `ThRemoveDuplicateNames` | 1779 |


### `core_rig.py`（2517 行）

rig     骨架／控制器（階段 2 第 6 批，20 類）

| 符號 | 行號 |
|---|---|
| `ThCreateFaceCtrlData` | 11 |
| `ThCreateFaceCtrl` | 22 |
| `ThImportFaceUiCtrl` | 263 |
| `ThFaceRigEyeildFollow` | 330 |
| `ThDuplicateWithoutChildrenCon` | 398 |
| `ThVertexFollicle` | 518 |
| `ThIKElasticity` | 566 |
| `ThReelRig` | 1021 |
| `ThTwoListSequential` | 1197 |
| `ThDefSoftCtrl` | 1279 |
| `ThAdsorptionObj` | 1343 |
| `ThRigMouth` | 1408 |
| `ThHair` | 1679 |
| `ThObjOffsetObjs` | 1806 |
| `ThCreateFollowObjsJoint` | 1862 |
| `ThWheelRig` | 1899 |
| `ThFindVtxMaxDis` | 2009 |
| `ThEditCvShape` | 2065 |
| `ThTwoObjCtrl` | 2125 |
| `ThVtxLocator` | 2204 |


### `core_skin.py`（961 行）

skin    蒙皮／權重（階段 2 第 3 批，15 類）

| 符號 | 行號 |
|---|---|
| `ThSimplifyPolyDoSkin` | 7 |
| `ThCoordinateCreateMeshLocal` | 105 |
| `ThModifyJointQuantity` | 159 |
| `ThCoordinateCreateMesh` | 240 |
| `ThCreateChPoly` | 252 |
| `ThEditSkinWeightSmooth` | 306 |
| `ThJointAxialToWorld` | 347 |
| `ThTransformDisplay` | 380 |
| `ThSelectTypeObject` | 400 |
| `ThSoftToSkin` | 479 |
| `ThReconstructionParentOld` | 569 |
| `ThReconstructionParent` | 652 |
| `ThSelectWeightVtx` | 746 |
| `ThLockJointWeight` | 792 |
| `ThCopySkinAndWeight` | 870 |


### `ui/__init__.py`（25 行）

ui      在取用名稱時匯入其宣告模組

| 符號 | 行號 |
|---|---|
| `_getUiExportF` | 12 |
| `_uiDirF` | 20 |


### `ui/main.py`（854 行）

ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）

| 符號 | 行號 |
|---|---|
| `ThUiMain` | 12 |
| `ThUiLogoShow` | 650 |
| `ThUiToolBoxDeleteDvKey` | 694 |


### `ui/progress.py`（147 行）

ui       ThUiProgressBar 與進度呈現轉接

| 符號 | 行號 |
|---|---|
| `ThUiProgressBar` | 11 |
| `_presentProgressF` | 134 |


### `ui/text_size.py`（98 行）

ui       即時字級、局部快捷鍵與文字版面

| 符號 | 行號 |
|---|---|
| `ownedWidgetsF` | 17 |
| `changeSizeF` | 25 |
| `_activateShortcutF` | 33 |
| `registerWindowF` | 39 |
| `refreshGeometryF` | 56 |
| `refreshWindowsF` | 79 |


### `ui/toolboxes_1.py`（2519 行）

ui       工具箱分頁 1

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxCommonBox` | 11 |
| `ThUiToolBoxSelectSet` | 450 |
| `ThUiToolBoxSelectType` | 1068 |
| `ThUiToolBoxCommonSkinTools` | 1220 |
| `ThUiToolBoxSkinJoint` | 1556 |
| `ThUiToolBoxCopyWeight` | 1854 |
| `ThUiToolBoxSkinWeight` | 2000 |
| `ThUiToolBoxSmoothWeight` | 2408 |
| `ThUiToolBoxSoftToSkinWeight` | 2461 |


### `ui/toolboxes_2.py`（2293 行）

ui       工具箱分頁 2

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxExportSkinWeight` | 11 |
| `ThUiAuthorInformation` | 223 |
| `ThUiToolBoxRename` | 416 |
| `ThUiToolBoxMirrorTransform` | 689 |
| `ThUiToolBoxListTool` | 1093 |
| `ThUiToolBoxListToList` | 1480 |
| `ThUiToolBoxSelectIndex` | 1692 |
| `ThUiToolBoxNamespaceSelect` | 1740 |
| `ThUiToolBoxTransferSkinWeight` | 1919 |
| `ThUiToolBoxWeightSpecification` | 2118 |
| `ThUiEditCtrlColorData` | 2285 |


### `ui/toolboxes_3.py`（2453 行）

ui       工具箱分頁 3

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxEditCtrl` | 12 |
| `ThUiToolBoxRotateOrder` | 314 |
| `ThUiToolBoxLimitInformation` | 383 |
| `ThUiToolUiCtrl` | 752 |
| `ThUiToolBoxHelpTxt` | 833 |
| `ThUiBsFunc` | 918 |
| `ThUiToolBoxBsToSkinWeight` | 931 |
| `ThUiToolBoxCtrlBlendShape` | 1007 |
| `ThUiCtrlColor` | 1144 |
| `ThUiToolBoxCtrlToObject` | 1183 |
| `ThUiToolBoxObjToCtrl` | 1527 |
| `ThUiToolBoxDrivenKeySys` | 1898 |
| `ThUiToolBoxAnimToDrivenKey` | 2378 |


### `ui/toolboxes_4.py`（2549 行）

ui       工具箱分頁 4

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxIkElasticity` | 12 |
| `ThUiToolBoxDefSoft` | 426 |
| `ThUiToolBoxAimCtrl` | 482 |
| `ThUiToolBoxSequentialStartDual` | 610 |
| `ThUiToolBoxSequentialStartSingle` | 799 |
| `ThUiToolBoxMouthRig` | 1034 |
| `ThUiToolBoxFaceRig` | 1320 |
| `ThUiToolBoxReelRig` | 1837 |
| `ThUiToolBoxObjectCurve` | 1943 |
| `ThUiToolBoxCurveJoint` | 2012 |
| `ThUiToolBoxFollowCvLoc` | 2143 |
| `ThUiToolBoxWeightToCtrl` | 2198 |
| `ThUiToolBoxWheel` | 2316 |
| `ThUiToolBoxFollowOffset` | 2392 |
| `ThUiToolBoxDynamicsOutliner` | 2443 |


### `ui/toolboxes_5.py`（2320 行）

ui       工具箱分頁 5

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDynCtrl` | 12 |
| `ThUiToolBoxRand` | 127 |
| `ThUiToolBoxEditBlendShape` | 318 |
| `ThUiToolBoxWrapBs` | 527 |
| `ThUiToolBoxSkinWeightSetBs` | 735 |
| `ThUiToolBoxSkinWeightSplitMdl` | 801 |
| `ThUiToolBoxDynCommon` | 1016 |
| `ThUiToolBoxFields` | 1137 |
| `ThUiToolBoxExtrudeJoint` | 1195 |
| `ThUiToolBoxAffectSystem` | 1580 |
| `ThUiToolBoxSmoothAnimCv` | 1859 |
| `ThUiToolBoxShootAttrAnim` | 2041 |
| `ThUiToolBoxPtInpObjChangeEx` | 2188 |


### `ui/toolboxes_6.py`（2381 行）

ui       工具箱分頁 6

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDefToSkin` | 13 |
| `ThUiToolBoxLoopValueRangeLimit` | 274 |
| `ThUiToolBoxAlignAndKey` | 338 |
| `ThUiToolBoxSolverDisplay` | 467 |
| `ThUiToolBoxEditSelectJointSkinWeight` | 609 |
| `ThUiToolBoxSelRangeNameObj` | 984 |
| `ThUiToolBoxBsScaleWeight` | 1073 |
| `ThUiToolBoxModifyPivotBoundingBox` | 1148 |
| `ThUiToolBoxSmoothIkAnim` | 1204 |
| `ThUiToolBoxArkitCustomFace` | 1329 |
| `ThUiLiveLinkFace` | 1474 |
| `ThUiObjAverager` | 2032 |
| `ThUiToolBoxTexturePathSwitcher` | 2083 |
| `ThUiToolBoxEditAdv` | 2181 |
| `ThUiToolBoxVlSys` | 2307 |


### `ui/widgets.py`（1504 行）

ui       GUI 通用性元件（原「GUI (通用性)」段）

| 符號 | 行號 |
|---|---|
| `ThUiTreeWidget` | 14 |
| `ThUiPlainTextEdit` | 35 |
| `ThUiSplitter` | 56 |
| `ThUiFlowLayout` | 62 |
| `ThUiSelectFolders` | 127 |
| `ThUiScrollAreaWithAnimation` | 187 |
| `ThUiFormLayout` | 286 |
| `ThUiLabelAnnotation` | 313 |
| `ThUiFieldLabel` | 335 |
| `ThCheckButton` | 394 |
| `ThUiPushButton` | 423 |
| `ThUiAppPushButton` | 438 |
| `ThUiFrameGrp` | 513 |
| `ThUiSeparationLine` | 526 |
| `thUiSectionF` | 548 |
| `thUiRowF` | 570 |
| `thUiButtonF` | 583 |
| `thUiButtonRowF` | 602 |
| `ThUiFontComboBox` | 614 |
| `ThUiListWidget` | 624 |
| `ThUiDoubleSpinBox` | 660 |
| `ThUiSpinBox` | 675 |
| `ThUiComboBox` | 689 |
| `ThUiSlider` | 731 |
| `ThUiCheckBox` | 769 |
| `ThUiRadioButtonBox` | 801 |
| `ThUiToolBoxTopBtn` | 832 |
| `ThUiToolBox` | 921 |
| `ThUiModifyClassData` | 973 |
| `ThUiOther` | 1102 |
| `ThUiTimeRangeBox` | 1225 |
| `ThUiCreateFaceCtrlData` | 1261 |
| `ThUiCtrlStyleListData` | 1268 |
| `ThUiLineBox` | 1292 |
| `ThUiLineBoxList` | 1368 |
| `ThUiLineBoxAttr` | 1428 |
| `ThUiLineBoxAttrList` | 1443 |
| `ThUiLineBoxObjAttr` | 1462 |

## 產生器

`docs/tools/th_rig_index.py`：只讀 AST、不 import maya。執行後會
①重寫 `rig/__init__.py` 的索引區塊（`# === INDEX BEGIN/END ===` 之間）②重寫本文件。

```powershell
& "<Maya 安裝路徑>\bin\mayapy.exe" docs\tools\th_rig_index.py   # 或 python docs\tools\th_rig_index.py
```

