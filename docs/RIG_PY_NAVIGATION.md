# rig 套件導覽（原 rig.py）

> 由 `docs/tools/th_rig_index.py` 自動產生。行號對應產生當下的檔案內容。
> 手動改動 `rig/` 內的檔案結構後要重跑產生器，否則行號會偏。

## 這是什麼

`ThRigTools/thRigToolsFiles/rig.py` 在 2026-11-09（階段1）已拆成 **`rig/` 套件**，
2026-11-09（階段2）再把 `core.py` 的 92 個 feature 類別拆成 `core_ctrl`／`core_naming`／`core_skin`／
`core_deform`／`core_anim`／`core_rig` 六個模組，`core.py` 只留 base（108 個 top-level 函數＋
`ThI18n`／`ThUiConfig`）與 24 個孤兒類。
對外入口仍是 `thRigToolsFiles.rig`，`from thRigToolsFiles.rig import *` 的公開名稱與拆檔前完全相同。

| 項目 | 拆檔前（單一 rig.py） | 現在 |
|---|---|---|
| 檔案數 | 1 | 21 |
| 總行數 | 31,275 | 32,038 |
| 單檔最大 | 31,275 | 4,754（core.py） |
| 類別 | 240 | 240 |
| 頂層函數 | 112 | 118 |

**入口是 `rig/core.py`**（base，4754 行），六個 feature 模組與 `rig/ui/` 在其上。

## 檔案總表

| 檔案 | 行數 | 類別 | 函數 | 用途 |
|---|---|---|---|---|
| `__init__.py` | 201 | 0 | 0 | 入口  re-export 全部公開名字＋相容層（UI 名字注入 core） |
| `__main__.py` | 20 | 0 | 0 | __main__ 套件直接執行入口（原 test 段） |
| `_boot.py` | 183 | 0 | 4 | _boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行） |
| `core.py` | 4754 | 33 | 108 | core    base：108 個頂層函數＋ThUiConfig＋孤兒類（i18n 在 thRigToolsFiles/i18n） |
| `core_anim.py` | 2244 | 18 | 0 | anim    動畫／ARKit（階段 2 第 5 批，18 類） |
| `core_ctrl.py` | 445 | 3 | 0 | ctrl    控制器（階段 2 第 1 批，3 類） |
| `core_data.py` | 1 | 0 | 2 | data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr） |
| `core_deform.py` | 2201 | 18 | 0 | deform  變形／blendShape（階段 2 第 4 批，18 類） |
| `core_naming.py` | 1653 | 18 | 0 | naming  命名／權重（階段 2 第 2 批，18 類） |
| `core_rig.py` | 2517 | 20 | 0 | rig     骨架／控制器（階段 2 第 6 批，20 類） |
| `core_skin.py` | 962 | 15 | 0 | skin    蒙皮／權重（階段 2 第 3 批，15 類） |
| `ui/__init__.py` | 52 | 0 | 0 | ui      子套件入口：依基底類別順序載入 widgets → toolboxes → main → progress |
| `ui/main.py` | 692 | 3 | 0 | ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭） |
| `ui/progress.py` | 114 | 1 | 0 | ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain） |
| `ui/toolboxes_1.py` | 2479 | 9 | 0 | ui       工具箱分頁 1 |
| `ui/toolboxes_2.py` | 2284 | 11 | 0 | ui       工具箱分頁 2 |
| `ui/toolboxes_3.py` | 2451 | 13 | 0 | ui       工具箱分頁 3 |
| `ui/toolboxes_4.py` | 2550 | 15 | 0 | ui       工具箱分頁 4 |
| `ui/toolboxes_5.py` | 2322 | 13 | 0 | ui       工具箱分頁 5 |
| `ui/toolboxes_6.py` | 2494 | 16 | 0 | ui       工具箱分頁 6 |
| `ui/widgets.py` | 1419 | 34 | 4 | ui       GUI 通用性元件（原「GUI (通用性)」段） |

命名統計：頂層函數 **118** 個，其中嚴格符合 `th*F` 的 **107** 個（例外 11 個：`thSetRendAttr`、`copyCurveShapeF`、`thGetObjAnimRangeF__old`、6 個 `_thVlScale*` 私有函數）；類別 **240** 個（`ThUi*` 115、非 UI 125）。

（舊版文件寫「Class 段 126 個非 UI 類別」是錯的：該段實際 **116** 個，126 是全檔非 UI 總數；該 116 類已於階段 2 拆成六個 `core_*` 模組，其中 92 類搬出、24 類孤兒留在 `core.py`。）

## 關鍵入口

| 符號 | 位置 | 說明 |
|---|---|---|
| `thGetResourcePathF` | _boot.py:100 | 資源路徑（圖示／字型／.ma／語言檔） |
| `thGetSysMessageF` | _boot.py:107 | 系統訊息裝飾器，全檔連接數最高（243 邊） |
| `thDoUndoF` | _boot.py:160 | undo chunk 裝飾器（240 邊） |
| `ThUiConfig` | core.py:17 | QSS 樣式與 UI 設定資料 |
| `ThUiMain` | ui/main.py:13 | 主視窗（MayaQWidgetDockableMixin） |
| `ThUiLogoShow` | ui/main.py:488 | 啟動 logo 視窗，安裝器會一起開 |
| `ThInitUi` | core.py:4728 | UI 初始化，initDataF() 由安裝器呼叫 |
| `ThUiProgressBar` | ui/progress.py:11 | 進度條，Class 段有 6 處呼叫 |

## 常用指令

```powershell
Select-String -LiteralPath <檔案> -Pattern "^\s*def thXxxF"   # 找函數
mayapy docs\tools\th_rig_index.py                         # 重算索引（路徑相對 repo 根）
```

## 各檔符號清單

行號為 `def`／`class` 那行；方法（縮排的 def）不列，用名稱 grep 即可。

### `_boot.py`（183 行）

_boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行）

| 符號 | 行號 |
|---|---|
| `thGetResourcePathF` | 100 |
| `thGetSysMessageF` | 107 |
| `thDoUndoF` | 160 |
| `thNoUndoF` | 170 |


### `core.py`（4754 行）

core    base：108 個頂層函數＋ThUiConfig＋孤兒類（i18n 在 thRigToolsFiles/i18n）

| 符號 | 行號 |
|---|---|
| `ThUiConfig` | 17 |
| `thUnlockDefaultNodesF` | 61 |
| `thSwapPositionsF` | 71 |
| `thCopyAndConnectAttributesF` | 79 |
| `thGetSoftSelectWeightDataF` | 140 |
| `thSortByHierarchyF` | 157 |
| `thGetFullNamespaceF` | 194 |
| `thSetRendAttr` | 202 |
| `thPrintUserScriptNodesF` | 223 |
| `thFlattenModelToUvF` | 228 |
| `thClearCgAbBlastPanelOptChangeCallbackF` | 265 |
| `copyCurveShapeF` | 275 |
| `thSelectSkinVtxF` | 304 |
| `thGetSelectedAnimLayerF` | 337 |
| `thCreateProximityWrapF` | 351 |
| `thInteractivePlaybackF` | 366 |
| `thGetObjAnimRangeF__old` | 374 |
| `thGetObjAnimRangeF` | 401 |
| `thListToMelF` | 455 |
| `thGetMainChannelBoxF` | 465 |
| `thGetVtxDataF` | 476 |
| `thAttributeExistsF` | 491 |
| `thAssignNSolverF` | 495 |
| `thSelCreateNonlinearF` | 502 |
| `thReAnimAttrAppF` | 517 |
| `thTimeToFrameF` | 530 |
| `thBatchSetKeyToFrameF` | 537 |
| `thAdsorptionAndConstrainF` | 550 |
| `thDuplicateWithoutChildrenF` | 564 |
| `thFollowObjAnimF` | 583 |
| `thFaceToCamF` | 620 |
| `thPivotToWorldF` | 656 |
| `thPrintUseNucleusF` | 662 |
| `thDeleteNotNucleusF` | 677 |
| `thSetPaintWeightFreeF` | 689 |
| `thFilterNameListF` | 696 |
| `thGetPolyUvPosF` | 710 |
| `thPlayBlastF` | 723 |
| `thFilterTransformMoveF` | 729 |
| `thBatchSetKeyF` | 748 |
| `thAverageDataF` | 760 |
| `thScaleValueRangeF` | 775 |
| `thFindVtxSameF` | 782 |
| `thFindLayerObjF` | 793 |
| `thFindJointConnectMeshF` | 800 |
| `thFindSkinJointF` | 833 |
| `thFindSkinNodeF` | 847 |
| `thFindBlendShapeNodeF` | 873 |
| `thKeyTangentModeF` | 909 |
| `thSwitchJointScaleAttrF` | 916 |
| `thResetBindPoseF` | 925 |
| `thFromPythonPrintSelectF` | 933 |
| `thIntegrationListF` | 963 |
| `thDeleteRepeatMaterialF` | 977 |
| `thSelectAnimLayerF` | 1011 |
| `thVertexCreateLocF` | 1024 |
| `thDisconnectHairNucleusF` | 1084 |
| `thBatchOffsetF` | 1103 |
| `thCopyAndAlignF` | 1145 |
| `thEditPivotF` | 1157 |
| `thVtxJointF` | 1166 |
| `thCreateTxtF` | 1175 |
| `thSetShapeAttrF` | 1214 |
| `thDataTransferF` | 1230 |
| `thDeleteDrivenKeyF` | 1268 |
| `thDynOutlinerF` | 1280 |
| `thFieldTurbulenceF` | 1334 |
| `thGrpParentF` | 1366 |
| `thCvToFollowLocF` | 1397 |
| `thSetNoAniF` | 1437 |
| `thDelNamespaceF` | 1455 |
| `thDelUnknownF` | 1471 |
| `thRandDataF` | 1481 |
| `thSoftToClusterF` | 1489 |
| `thTypeF` | 1509 |
| `thClearStrF` | 1523 |
| `thJointDrawStyleF` | 1539 |
| `thGetMouseCoordinatesF` | 1552 |
| `thSelectJointVtxF` | 1563 |
| `thGetMaterialF` | 1576 |
| `thUseSelMaterialF` | 1611 |
| `thBatchEnableF` | 1619 |
| `thOpenPathF` | 1669 |
| `thBatchRenameF` | 1684 |
| `thSelCreateJointF` | 1718 |
| `thMirrorJointF` | 1728 |
| `thWeightToCtrlF` | 1762 |
| `thRemoveStrNumF` | 1793 |
| `thLocatorGrpF` | 1809 |
| `thObjForObjSkinF` | 1844 |
| `thDefSineSwirlRigF` | 1852 |
| `thCtrlDefaultPoseF` | 1879 |
| `thDeleteConstrainNodeF` | 1893 |
| `thReplaceCurveShapeF` | 1911 |
| `thReverseConnectF` | 1931 |
| `thGetSkinJointF` | 1947 |
| `thSetCtrlColorF` | 1960 |
| `thMyControllerF` | 1976 |
| `thObjectCurveF` | 2120 |
| `thLockHiddenAttrF` | 2150 |
| `ThEditNormals` | 2172 |
| `ThFreeParent` | 2193 |
| `ThMatrixSetPose` | 2248 |
| `ThDeformEdit` | 2292 |
| `ThAttrTypeConverter` | 2326 |
| `ThVlSysSkinDrivenConstraint` | 2415 |
| `ThSetDeltaMushWeight` | 2488 |
| `ThGetObjLayoutVis` | 2529 |
| `ThSnapVerticesToNearest` | 2659 |
| `ThCopyPointNormal` | 2736 |
| `ThSetTestPoseAnim` | 2883 |
| `ThCreateInBetweenAttr` | 2906 |
| `ThDefToBlendShape` | 2964 |
| `thDefToBlendShapeF` | 3265 |
| `ThJointLayoutGrp` | 3270 |
| `ThSplitAttrData` | 3285 |
| `ThDelNoneConGrp` | 3339 |
| `ThSelectIsTypeCtrl` | 3367 |
| `ThDuplicateObjConGrpWeight` | 3388 |
| `ThSwitchSkinAll` | 3410 |
| `ThSetListAttrDataToSelect` | 3438 |
| `ThSetHIKAttr` | 3460 |
| `ThBatchReference` | 3471 |
| `ThPrintSetMatrixData` | 3484 |
| `ThPrintSetAttrData` | 3519 |
| `_thVlScalePointInTriF` | 3569 |
| `_thVlScaleLiveShapeF` | 3582 |
| `_thVlScaleVtxSetsF` | 3591 |
| `_thVlScaleFaceDataF` | 3597 |
| `_thVlScaleFollicleListF` | 3611 |
| `_thVlScaleReorderF` | 3630 |
| `thCreateVlScaleClusterF` | 3653 |
| `ThAimCtrl` | 3770 |
| `ThCtrlToObject` | 3966 |
| `ThMultipleControl` | 4182 |
| `ThAnimKeyChangeType` | 4230 |
| `ThSaveObjsAttrData` | 4328 |
| `ThDistanceSoftLocator` | 4455 |
| `ThCurveCreateJoint` | 4649 |
| `thGetParentMainWindowF` | 4722 |
| `ThInitUi` | 4728 |


### `core_anim.py`（2244 行）

anim    動畫／ARKit（階段 2 第 5 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThTexturePathSwitcher` | 12 |
| `ThObjAverager` | 73 |
| `ThLiveLinkFaceData` | 111 |
| `ThLiveLinkFace` | 338 |
| `ThEditArkit` | 834 |
| `ThEditArkitAnimation` | 879 |
| `ThArkitCustomFace` | 1057 |
| `ThSmoothIkAnim` | 1368 |
| `ThModifyPivotBoundingBox` | 1542 |
| `ThResetBlendShape` | 1554 |
| `ThGrpSaveData` | 1625 |
| `ThEditSelectJointSkinWeight` | 1651 |
| `ThLoopValueRangeLimit` | 1822 |
| `ThDefToSkin` | 1846 |
| `ThClearChShapeNode` | 2006 |
| `ThFrameToTime` | 2034 |
| `ThDisconnectConnect` | 2076 |
| `ThRigCreateCtrl` | 2152 |


### `core_ctrl.py`（445 行）

ctrl    控制器（階段 2 第 1 批，3 類）

| 符號 | 行號 |
|---|---|
| `ThBsToSkinWeight` | 6 |
| `ThLimitInformation` | 117 |
| `ThDrivenKeySystem` | 130 |


### `core_data.py`（1 行）

data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）

| 符號 | 行號 |
|---|---|
| `readNotesF` | 21 |
| `writeNotesF` | 30 |


### `core_deform.py`（2201 行）

deform  變形／blendShape（階段 2 第 4 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThAttrLockManager` | 8 |
| `ThBlendShapeCleaner` | 56 |
| `ThReSkinAndBs` | 173 |
| `ThSmoothAnimCv` | 275 |
| `ThBackMocapRotate` | 337 |
| `ThPtInpObjChangeEx` | 367 |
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


### `core_naming.py`（1653 行）

naming  命名／權重（階段 2 第 2 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThUVComparer` | 8 |
| `ThObjectSorter` | 66 |
| `ThSelectCustomizeObj` | 141 |
| `ThSetToMaterial` | 180 |
| `ThOffsetConnect` | 251 |
| `ThConversionMatrix` | 267 |
| `ThMoveSkinWeightToNewJoint` | 322 |
| `ThMirrorScaleData` | 349 |
| `ThRenameExchange` | 651 |
| `ThRenameClearLen` | 687 |
| `ThCopyWeightApi` | 704 |
| `ThCtrlMirrorData` | 1034 |
| `ThTwoListTools` | 1087 |
| `ThTwoObjWeightBlend` | 1201 |
| `ThMoveSkinWeightOm2` | 1372 |
| `ThMoveSkinWeight` | 1447 |
| `ThSelectPointIndex` | 1549 |
| `ThRemoveDuplicateNames` | 1567 |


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


### `core_skin.py`（962 行）

skin    蒙皮／權重（階段 2 第 3 批，15 類）

| 符號 | 行號 |
|---|---|
| `ThSimplifyPolyDoSkin` | 6 |
| `ThCoordinateCreateMeshLocal` | 104 |
| `ThModifyJointQuantity` | 158 |
| `ThCoordinateCreateMesh` | 239 |
| `ThCreateChPoly` | 251 |
| `ThEditSkinWeightSmooth` | 305 |
| `ThJointAxialToWorld` | 346 |
| `ThTransformDisplay` | 379 |
| `ThSelectTypeObject` | 399 |
| `ThSoftToSkin` | 478 |
| `ThReconstructionParentOld` | 570 |
| `ThReconstructionParent` | 653 |
| `ThSelectWeightVtx` | 747 |
| `ThLockJointWeight` | 793 |
| `ThCopySkinAndWeight` | 871 |


### `ui/main.py`（692 行）

ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）

| 符號 | 行號 |
|---|---|
| `ThUiMain` | 13 |
| `ThUiLogoShow` | 488 |
| `ThUiToolBoxDeleteDvKey` | 532 |


### `ui/progress.py`（114 行）

ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain）

| 符號 | 行號 |
|---|---|
| `ThUiProgressBar` | 11 |


### `ui/toolboxes_1.py`（2479 行）

ui       工具箱分頁 1

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxCommonBox` | 10 |
| `ThUiToolBoxSelectSet` | 410 |
| `ThUiToolBoxSelectType` | 1028 |
| `ThUiToolBoxCommonSkinTools` | 1180 |
| `ThUiToolBoxSkinJoint` | 1516 |
| `ThUiToolBoxCopyWeight` | 1814 |
| `ThUiToolBoxSkinWeight` | 1960 |
| `ThUiToolBoxSmoothWeight` | 2368 |
| `ThUiToolBoxSoftToSkinWeight` | 2421 |


### `ui/toolboxes_2.py`（2284 行）

ui       工具箱分頁 2

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxExportSkinWeight` | 11 |
| `ThUiAuthorInformation` | 223 |
| `ThUiToolBoxRename` | 407 |
| `ThUiToolBoxMirrorTransform` | 680 |
| `ThUiToolBoxListTool` | 1084 |
| `ThUiToolBoxListToList` | 1471 |
| `ThUiToolBoxSelectIndex` | 1683 |
| `ThUiToolBoxNamespaceSelect` | 1731 |
| `ThUiToolBoxTransferSkinWeight` | 1910 |
| `ThUiToolBoxWeightSpecification` | 2109 |
| `ThUiEditCtrlColorData` | 2276 |


### `ui/toolboxes_3.py`（2451 行）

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
| `ThUiToolBoxAnimToDrivenKey` | 2376 |


### `ui/toolboxes_4.py`（2550 行）

ui       工具箱分頁 4

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxIkElasticity` | 13 |
| `ThUiToolBoxDefSoft` | 427 |
| `ThUiToolBoxAimCtrl` | 483 |
| `ThUiToolBoxSequentialStartDual` | 611 |
| `ThUiToolBoxSequentialStartSingle` | 800 |
| `ThUiToolBoxMouthRig` | 1035 |
| `ThUiToolBoxFaceRig` | 1321 |
| `ThUiToolBoxReelRig` | 1838 |
| `ThUiToolBoxObjectCurve` | 1944 |
| `ThUiToolBoxCurveJoint` | 2013 |
| `ThUiToolBoxFollowCvLoc` | 2144 |
| `ThUiToolBoxWeightToCtrl` | 2199 |
| `ThUiToolBoxWheel` | 2317 |
| `ThUiToolBoxFollowOffset` | 2393 |
| `ThUiToolBoxDynamicsOutliner` | 2444 |


### `ui/toolboxes_5.py`（2322 行）

ui       工具箱分頁 5

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDynCtrl` | 14 |
| `ThUiToolBoxRand` | 129 |
| `ThUiToolBoxEditBlendShape` | 320 |
| `ThUiToolBoxWrapBs` | 529 |
| `ThUiToolBoxSkinWeightSetBs` | 737 |
| `ThUiToolBoxSkinWeightSplitMdl` | 803 |
| `ThUiToolBoxDynCommon` | 1018 |
| `ThUiToolBoxFields` | 1139 |
| `ThUiToolBoxExtrudeJoint` | 1197 |
| `ThUiToolBoxAffectSystem` | 1582 |
| `ThUiToolBoxSmoothAnimCv` | 1861 |
| `ThUiToolBoxShootAttrAnim` | 2043 |
| `ThUiToolBoxPtInpObjChangeEx` | 2190 |


### `ui/toolboxes_6.py`（2494 行）

ui       工具箱分頁 6

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDefToSkin` | 15 |
| `ThUiToolBoxLoopValueRangeLimit` | 276 |
| `ThUiToolBoxTimeFrameConvert` | 340 |
| `ThUiToolBoxAlignAndKey` | 451 |
| `ThUiToolBoxSolverDisplay` | 580 |
| `ThUiToolBoxEditSelectJointSkinWeight` | 722 |
| `ThUiToolBoxSelRangeNameObj` | 1097 |
| `ThUiToolBoxBsScaleWeight` | 1186 |
| `ThUiToolBoxModifyPivotBoundingBox` | 1261 |
| `ThUiToolBoxSmoothIkAnim` | 1317 |
| `ThUiToolBoxArkitCustomFace` | 1442 |
| `ThUiLiveLinkFace` | 1587 |
| `ThUiObjAverager` | 2145 |
| `ThUiToolBoxTexturePathSwitcher` | 2196 |
| `ThUiToolBoxEditAdv` | 2294 |
| `ThUiToolBoxVlSys` | 2420 |


### `ui/widgets.py`（1419 行）

ui       GUI 通用性元件（原「GUI (通用性)」段）

| 符號 | 行號 |
|---|---|
| `ThUiTreeWidget` | 13 |
| `ThUiPlainTextEdit` | 34 |
| `ThUiSplitter` | 55 |
| `ThUiFlowLayout` | 61 |
| `ThUiSelectFolders` | 126 |
| `ThUiScrollAreaWithAnimation` | 186 |
| `ThUiFormLayout` | 285 |
| `ThUiLabelAnnotation` | 299 |
| `ThUiFieldLabel` | 313 |
| `ThCheckButton` | 359 |
| `ThUiPushButton` | 388 |
| `ThUiAppPushButton` | 403 |
| `ThUiFrameGrp` | 478 |
| `ThUiSeparationLine` | 491 |
| `thUiSectionF` | 513 |
| `thUiRowF` | 535 |
| `thUiButtonF` | 545 |
| `thUiButtonRowF` | 564 |
| `ThUiFontComboBox` | 576 |
| `ThUiListWidget` | 586 |
| `ThUiDoubleSpinBox` | 622 |
| `ThUiSpinBox` | 637 |
| `ThUiComboBox` | 651 |
| `ThUiSlider` | 688 |
| `ThUiCheckBox` | 726 |
| `ThUiRadioButtonBox` | 758 |
| `ThUiToolBoxTopBtn` | 789 |
| `ThUiToolBox` | 865 |
| `ThUiModifyClassData` | 917 |
| `ThUiOther` | 1046 |
| `ThUiTimeRangeBox` | 1140 |
| `ThUiCreateFaceCtrlData` | 1176 |
| `ThUiCtrlStyleListData` | 1183 |
| `ThUiLineBox` | 1207 |
| `ThUiLineBoxList` | 1283 |
| `ThUiLineBoxAttr` | 1343 |
| `ThUiLineBoxAttrList` | 1358 |
| `ThUiLineBoxObjAttr` | 1377 |

## 產生器

`docs/tools/th_rig_index.py`：只讀 AST、不 import maya。執行後會
①重寫 `rig/__init__.py` 的索引區塊（`# === INDEX BEGIN/END ===` 之間）②重寫本文件。

```powershell
& "<Maya 安裝路徑>\bin\mayapy.exe" docs\tools\th_rig_index.py   # 或 python docs\tools\th_rig_index.py
```

