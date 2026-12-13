# rig 套件導覽（原 rig.py）

> 由 `docs/tools/th_rig_index.py` 自動產生。行號對應產生當下的檔案內容。
> 手動改動 `rig/` 內的檔案結構後要重跑產生器，否則行號會偏。

## 這是什麼

`ThRigTools/thRigToolsFiles/rig.py` 在 2026-11-09（階段1）已拆成 **`rig/` 套件**，
2026-11-09（階段2）再把 `core.py` 的 92 個 feature 類別拆成 `core_ctrl`／`core_naming`／`core_skin`／
`core_deform`／`core_anim`／`core_rig` 六個模組，`core.py` 只留 base（108 個 top-level 函數＋
`ThLanguage`／`ThUiConfig`）與 24 個孤兒類。
對外入口仍是 `thRigToolsFiles.rig`，`from thRigToolsFiles.rig import *` 的公開名稱與拆檔前完全相同。

| 項目 | 拆檔前（單一 rig.py） | 現在 |
|---|---|---|
| 檔案數 | 1 | 21 |
| 總行數 | 31,275 | 31,861 |
| 單檔最大 | 31,275 | 4,772（core.py） |
| 類別 | 240 | 241 |
| 頂層函數 | 112 | 118 |

**入口是 `rig/core.py`**（base，4772 行），六個 feature 模組與 `rig/ui/` 在其上。

## 檔案總表

| 檔案 | 行數 | 類別 | 函數 | 用途 |
|---|---|---|---|---|
| `__init__.py` | 201 | 0 | 0 | 入口  re-export 全部公開名字＋相容層（UI 名字注入 core） |
| `__main__.py` | 20 | 0 | 0 | __main__ 套件直接執行入口（原 test 段） |
| `_boot.py` | 155 | 0 | 4 | _boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行） |
| `core.py` | 4772 | 34 | 108 | core    base：108 個頂層函數＋ThLanguage／ThUiConfig＋孤兒類 |
| `core_anim.py` | 2250 | 18 | 0 | anim    動畫／ARKit（階段 2 第 5 批，18 類） |
| `core_ctrl.py` | 445 | 3 | 0 | ctrl    控制器（階段 2 第 1 批，3 類） |
| `core_data.py` | 59 | 0 | 2 | data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr） |
| `core_deform.py` | 2202 | 18 | 0 | deform  變形／blendShape（階段 2 第 4 批，18 類） |
| `core_naming.py` | 1654 | 18 | 0 | naming  命名／權重（階段 2 第 2 批，18 類） |
| `core_rig.py` | 2518 | 20 | 0 | rig     骨架／控制器（階段 2 第 6 批，20 類） |
| `core_skin.py` | 962 | 15 | 0 | skin    蒙皮／權重（階段 2 第 3 批，15 類） |
| `ui/__init__.py` | 52 | 0 | 0 | ui      子套件入口：依基底類別順序載入 widgets → toolboxes → main → progress |
| `ui/main.py` | 868 | 11 | 0 | ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭） |
| `ui/progress.py` | 112 | 1 | 0 | ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain） |
| `ui/toolboxes_1.py` | 2354 | 9 | 0 | ui       工具箱分頁 1 |
| `ui/toolboxes_2.py` | 2306 | 11 | 0 | ui       工具箱分頁 2 |
| `ui/toolboxes_3.py` | 2458 | 13 | 0 | ui       工具箱分頁 3 |
| `ui/toolboxes_4.py` | 2560 | 15 | 0 | ui       工具箱分頁 4 |
| `ui/toolboxes_5.py` | 2330 | 13 | 0 | ui       工具箱分頁 5 |
| `ui/toolboxes_6.py` | 2503 | 16 | 0 | ui       工具箱分頁 6 |
| `ui/widgets.py` | 1080 | 26 | 4 | ui       GUI 通用性元件（原「GUI (通用性)」段） |

命名統計：頂層函數 **118** 個，其中嚴格符合 `th*F` 的 **107** 個（例外 11 個：`thSetRendAttr`、`copyCurveShapeF`、`thGetObjAnimRangeF__old`、6 個 `_thVlScale*` 私有函數）；類別 **241** 個（`ThUi*` 115、非 UI 126）。

（舊版文件寫「Class 段 126 個非 UI 類別」是錯的：該段實際 **116** 個，126 是全檔非 UI 總數；該 116 類已於階段 2 拆成六個 `core_*` 模組，其中 92 類搬出、24 類孤兒留在 `core.py`。）

## 關鍵入口

| 符號 | 位置 | 說明 |
|---|---|---|
| `thGetResourcePathF` | _boot.py:72 | 資源路徑（圖示／字型／.ma／語言檔） |
| `thGetSysMessageF` | _boot.py:79 | 系統訊息裝飾器，全檔連接數最高（243 邊） |
| `thDoUndoF` | _boot.py:132 | undo chunk 裝飾器（240 邊） |
| `ThLanguage` | core.py:14 | 多語系單例，setLanguageF 切換語言 |
| `ThUiConfig` | core.py:54 | QSS 樣式與 UI 設定資料 |
| `ThUiMain` | ui/main.py:13 | 主視窗（MayaQWidgetDockableMixin） |
| `ThUiLogoShow` | ui/main.py:384 | 啟動 logo 視窗，安裝器會一起開 |
| `ThInitUi` | core.py:4746 | UI 初始化，initDataF() 由安裝器呼叫 |
| `ThUiProgressBar` | ui/progress.py:11 | 進度條，Class 段有 6 處呼叫 |

## 常用指令

```powershell
Select-String -LiteralPath <檔案> -Pattern "^\s*def thXxxF"   # 找函數
mayapy docs\tools\th_rig_index.py                         # 重算索引（路徑相對 repo 根）
```

## 各檔符號清單

行號為 `def`／`class` 那行；方法（縮排的 def）不列，用名稱 grep 即可。

### `_boot.py`（155 行）

_boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行）

| 符號 | 行號 |
|---|---|
| `thGetResourcePathF` | 72 |
| `thGetSysMessageF` | 79 |
| `thDoUndoF` | 132 |
| `thNoUndoF` | 142 |


### `core.py`（4772 行）

core    base：108 個頂層函數＋ThLanguage／ThUiConfig＋孤兒類

| 符號 | 行號 |
|---|---|
| `ThLanguage` | 14 |
| `ThUiConfig` | 54 |
| `thUnlockDefaultNodesF` | 81 |
| `thSwapPositionsF` | 91 |
| `thCopyAndConnectAttributesF` | 99 |
| `thGetSoftSelectWeightDataF` | 160 |
| `thSortByHierarchyF` | 177 |
| `thGetFullNamespaceF` | 214 |
| `thSetRendAttr` | 222 |
| `thPrintUserScriptNodesF` | 243 |
| `thFlattenModelToUvF` | 248 |
| `thClearCgAbBlastPanelOptChangeCallbackF` | 285 |
| `copyCurveShapeF` | 295 |
| `thSelectSkinVtxF` | 324 |
| `thGetSelectedAnimLayerF` | 357 |
| `thCreateProximityWrapF` | 371 |
| `thInteractivePlaybackF` | 386 |
| `thGetObjAnimRangeF__old` | 394 |
| `thGetObjAnimRangeF` | 421 |
| `thListToMelF` | 475 |
| `thGetMainChannelBoxF` | 485 |
| `thGetVtxDataF` | 496 |
| `thAttributeExistsF` | 511 |
| `thAssignNSolverF` | 515 |
| `thSelCreateNonlinearF` | 522 |
| `thReAnimAttrAppF` | 537 |
| `thTimeToFrameF` | 550 |
| `thBatchSetKeyToFrameF` | 557 |
| `thAdsorptionAndConstrainF` | 570 |
| `thDuplicateWithoutChildrenF` | 584 |
| `thFollowObjAnimF` | 603 |
| `thFaceToCamF` | 640 |
| `thPivotToWorldF` | 676 |
| `thPrintUseNucleusF` | 682 |
| `thDeleteNotNucleusF` | 697 |
| `thSetPaintWeightFreeF` | 709 |
| `thFilterNameListF` | 716 |
| `thGetPolyUvPosF` | 730 |
| `thPlayBlastF` | 743 |
| `thFilterTransformMoveF` | 749 |
| `thBatchSetKeyF` | 768 |
| `thAverageDataF` | 780 |
| `thScaleValueRangeF` | 795 |
| `thFindVtxSameF` | 802 |
| `thFindLayerObjF` | 813 |
| `thFindJointConnectMeshF` | 820 |
| `thFindSkinJointF` | 853 |
| `thFindSkinNodeF` | 867 |
| `thFindBlendShapeNodeF` | 893 |
| `thKeyTangentModeF` | 929 |
| `thSwitchJointScaleAttrF` | 936 |
| `thResetBindPoseF` | 945 |
| `thFromPythonPrintSelectF` | 953 |
| `thIntegrationListF` | 983 |
| `thDeleteRepeatMaterialF` | 997 |
| `thSelectAnimLayerF` | 1031 |
| `thVertexCreateLocF` | 1044 |
| `thDisconnectHairNucleusF` | 1104 |
| `thBatchOffsetF` | 1123 |
| `thCopyAndAlignF` | 1165 |
| `thEditPivotF` | 1177 |
| `thVtxJointF` | 1186 |
| `thCreateTxtF` | 1195 |
| `thSetShapeAttrF` | 1234 |
| `thDataTransferF` | 1250 |
| `thDeleteDrivenKeyF` | 1288 |
| `thDynOutlinerF` | 1300 |
| `thFieldTurbulenceF` | 1354 |
| `thGrpParentF` | 1386 |
| `thCvToFollowLocF` | 1417 |
| `thSetNoAniF` | 1457 |
| `thDelNamespaceF` | 1475 |
| `thDelUnknownF` | 1491 |
| `thRandDataF` | 1501 |
| `thSoftToClusterF` | 1509 |
| `thTypeF` | 1529 |
| `thClearStrF` | 1543 |
| `thJointDrawStyleF` | 1559 |
| `thGetMouseCoordinatesF` | 1572 |
| `thSelectJointVtxF` | 1583 |
| `thGetMaterialF` | 1596 |
| `thUseSelMaterialF` | 1631 |
| `thBatchEnableF` | 1639 |
| `thOpenPathF` | 1689 |
| `thBatchRenameF` | 1704 |
| `thSelCreateJointF` | 1738 |
| `thMirrorJointF` | 1748 |
| `thWeightToCtrlF` | 1782 |
| `thRemoveStrNumF` | 1813 |
| `thLocatorGrpF` | 1829 |
| `thObjForObjSkinF` | 1864 |
| `thDefSineSwirlRigF` | 1872 |
| `thCtrlDefaultPoseF` | 1899 |
| `thDeleteConstrainNodeF` | 1913 |
| `thReplaceCurveShapeF` | 1931 |
| `thReverseConnectF` | 1951 |
| `thGetSkinJointF` | 1967 |
| `thSetCtrlColorF` | 1980 |
| `thMyControllerF` | 1996 |
| `thObjectCurveF` | 2140 |
| `thLockHiddenAttrF` | 2170 |
| `ThEditNormals` | 2192 |
| `ThFreeParent` | 2213 |
| `ThMatrixSetPose` | 2268 |
| `ThDeformEdit` | 2312 |
| `ThAttrTypeConverter` | 2346 |
| `ThVlSysSkinDrivenConstraint` | 2435 |
| `ThSetDeltaMushWeight` | 2508 |
| `ThGetObjLayoutVis` | 2549 |
| `ThSnapVerticesToNearest` | 2679 |
| `ThCopyPointNormal` | 2756 |
| `ThSetTestPoseAnim` | 2903 |
| `ThCreateInBetweenAttr` | 2926 |
| `ThDefToBlendShape` | 2984 |
| `thDefToBlendShapeF` | 3283 |
| `ThJointLayoutGrp` | 3288 |
| `ThSplitAttrData` | 3303 |
| `ThDelNoneConGrp` | 3357 |
| `ThSelectIsTypeCtrl` | 3385 |
| `ThDuplicateObjConGrpWeight` | 3406 |
| `ThSwitchSkinAll` | 3428 |
| `ThSetListAttrDataToSelect` | 3457 |
| `ThSetHIKAttr` | 3479 |
| `ThBatchReference` | 3490 |
| `ThPrintSetMatrixData` | 3503 |
| `ThPrintSetAttrData` | 3538 |
| `_thVlScalePointInTriF` | 3588 |
| `_thVlScaleLiveShapeF` | 3601 |
| `_thVlScaleVtxSetsF` | 3610 |
| `_thVlScaleFaceDataF` | 3616 |
| `_thVlScaleFollicleListF` | 3630 |
| `_thVlScaleReorderF` | 3649 |
| `thCreateVlScaleClusterF` | 3672 |
| `ThAimCtrl` | 3789 |
| `ThCtrlToObject` | 3985 |
| `ThMultipleControl` | 4201 |
| `ThAnimKeyChangeType` | 4249 |
| `ThSaveObjsAttrData` | 4347 |
| `ThDistanceSoftLocator` | 4473 |
| `ThCurveCreateJoint` | 4667 |
| `thGetParentMainWindowF` | 4740 |
| `ThInitUi` | 4746 |


### `core_anim.py`（2250 行）

anim    動畫／ARKit（階段 2 第 5 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThTexturePathSwitcher` | 12 |
| `ThObjAverager` | 73 |
| `ThLiveLinkFaceData` | 111 |
| `ThLiveLinkFace` | 338 |
| `ThEditArkit` | 835 |
| `ThEditArkitAnimation` | 880 |
| `ThArkitCustomFace` | 1058 |
| `ThSmoothIkAnim` | 1373 |
| `ThModifyPivotBoundingBox` | 1547 |
| `ThResetBlendShape` | 1559 |
| `ThGrpSaveData` | 1631 |
| `ThEditSelectJointSkinWeight` | 1657 |
| `ThLoopValueRangeLimit` | 1828 |
| `ThDefToSkin` | 1852 |
| `ThClearChShapeNode` | 2012 |
| `ThFrameToTime` | 2040 |
| `ThDisconnectConnect` | 2082 |
| `ThRigCreateCtrl` | 2158 |


### `core_ctrl.py`（445 行）

ctrl    控制器（階段 2 第 1 批，3 類）

| 符號 | 行號 |
|---|---|
| `ThBsToSkinWeight` | 6 |
| `ThLimitInformation` | 117 |
| `ThDrivenKeySystem` | 130 |


### `core_data.py`（59 行）

data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）

| 符號 | 行號 |
|---|---|
| `readNotesF` | 19 |
| `writeNotesF` | 46 |


### `core_deform.py`（2202 行）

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
| `ThEditBlendShapeWrap` | 887 |
| `ThSplitMeshPlane` | 1049 |
| `ThShootAttrAnim` | 1199 |
| `ThSetMeshPoint` | 1261 |
| `ThSkinSplitBlendShape` | 1312 |
| `ThDynamicsCtrl` | 1348 |
| `ThConnDynNode` | 1526 |
| `ThExtrudeJoint` | 1618 |
| `ThAffectSystemList` | 1718 |
| `ThAffectSystem` | 1862 |
| `ThRandSelect` | 2188 |


### `core_naming.py`（1654 行）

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
| `ThCtrlMirrorData` | 1035 |
| `ThTwoListTools` | 1088 |
| `ThTwoObjWeightBlend` | 1202 |
| `ThMoveSkinWeightOm2` | 1373 |
| `ThMoveSkinWeight` | 1448 |
| `ThSelectPointIndex` | 1550 |
| `ThRemoveDuplicateNames` | 1568 |


### `core_rig.py`（2518 行）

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


### `ui/main.py`（868 行）

ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）

| 符號 | 行號 |
|---|---|
| `ThUiMain` | 13 |
| `ThUiLogoShow` | 384 |
| `ThUiTimeRangeBox` | 426 |
| `ThUiCreateFaceCtrlData` | 462 |
| `ThUiCtrlStyleListData` | 469 |
| `ThUiLineBox` | 493 |
| `ThUiLineBoxList` | 569 |
| `ThUiLineBoxAttr` | 629 |
| `ThUiLineBoxAttrList` | 644 |
| `ThUiLineBoxObjAttr` | 663 |
| `ThUiToolBoxDeleteDvKey` | 709 |


### `ui/progress.py`（112 行）

ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain）

| 符號 | 行號 |
|---|---|
| `ThUiProgressBar` | 11 |


### `ui/toolboxes_1.py`（2354 行）

ui       工具箱分頁 1

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxCommonBox` | 10 |
| `ThUiToolBoxSelectSet` | 416 |
| `ThUiToolBoxSelectType` | 886 |
| `ThUiToolBoxCommonSkinTools` | 1042 |
| `ThUiToolBoxSkinJoint` | 1384 |
| `ThUiToolBoxCopyWeight` | 1684 |
| `ThUiToolBoxSkinWeight` | 1834 |
| `ThUiToolBoxSmoothWeight` | 2243 |
| `ThUiToolBoxSoftToSkinWeight` | 2296 |


### `ui/toolboxes_2.py`（2306 行）

ui       工具箱分頁 2

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxExportSkinWeight` | 11 |
| `ThUiAuthorInformation` | 223 |
| `ThUiToolBoxRename` | 406 |
| `ThUiToolBoxMirrorTransform` | 684 |
| `ThUiToolBoxListTool` | 1104 |
| `ThUiToolBoxListToList` | 1492 |
| `ThUiToolBoxSelectIndex` | 1705 |
| `ThUiToolBoxNamespaceSelect` | 1753 |
| `ThUiToolBoxTransferSkinWeight` | 1932 |
| `ThUiToolBoxWeightSpecification` | 2131 |
| `ThUiEditCtrlColorData` | 2298 |


### `ui/toolboxes_3.py`（2458 行）

ui       工具箱分頁 3

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxEditCtrl` | 12 |
| `ThUiToolBoxRotateOrder` | 322 |
| `ThUiToolBoxLimitInformation` | 390 |
| `ThUiToolUiCtrl` | 759 |
| `ThUiToolBoxHelpTxt` | 840 |
| `ThUiBsFunc` | 925 |
| `ThUiToolBoxBsToSkinWeight` | 938 |
| `ThUiToolBoxCtrlBlendShape` | 1014 |
| `ThUiCtrlColor` | 1151 |
| `ThUiToolBoxCtrlToObject` | 1190 |
| `ThUiToolBoxObjToCtrl` | 1534 |
| `ThUiToolBoxDrivenKeySys` | 1905 |
| `ThUiToolBoxAnimToDrivenKey` | 2383 |


### `ui/toolboxes_4.py`（2560 行）

ui       工具箱分頁 4

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxIkElasticity` | 13 |
| `ThUiToolBoxDefSoft` | 428 |
| `ThUiToolBoxAimCtrl` | 484 |
| `ThUiToolBoxSequentialStartDual` | 612 |
| `ThUiToolBoxSequentialStartSingle` | 801 |
| `ThUiToolBoxMouthRig` | 1036 |
| `ThUiToolBoxFaceRig` | 1327 |
| `ThUiToolBoxReelRig` | 1844 |
| `ThUiToolBoxObjectCurve` | 1954 |
| `ThUiToolBoxCurveJoint` | 2023 |
| `ThUiToolBoxFollowCvLoc` | 2154 |
| `ThUiToolBoxWeightToCtrl` | 2209 |
| `ThUiToolBoxWheel` | 2327 |
| `ThUiToolBoxFollowOffset` | 2403 |
| `ThUiToolBoxDynamicsOutliner` | 2454 |


### `ui/toolboxes_5.py`（2330 行）

ui       工具箱分頁 5

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDynCtrl` | 14 |
| `ThUiToolBoxRand` | 130 |
| `ThUiToolBoxEditBlendShape` | 321 |
| `ThUiToolBoxWrapBs` | 530 |
| `ThUiToolBoxSkinWeightSetBs` | 743 |
| `ThUiToolBoxSkinWeightSplitMdl` | 809 |
| `ThUiToolBoxDynCommon` | 1024 |
| `ThUiToolBoxFields` | 1147 |
| `ThUiToolBoxExtrudeJoint` | 1205 |
| `ThUiToolBoxAffectSystem` | 1590 |
| `ThUiToolBoxSmoothAnimCv` | 1869 |
| `ThUiToolBoxShootAttrAnim` | 2051 |
| `ThUiToolBoxPtInpObjChangeEx` | 2198 |


### `ui/toolboxes_6.py`（2503 行）

ui       工具箱分頁 6

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDefToSkin` | 15 |
| `ThUiToolBoxLoopValueRangeLimit` | 277 |
| `ThUiToolBoxTimeFrameConvert` | 341 |
| `ThUiToolBoxAlignAndKey` | 452 |
| `ThUiToolBoxSolverDisplay` | 581 |
| `ThUiToolBoxEditSelectJointSkinWeight` | 723 |
| `ThUiToolBoxSelRangeNameObj` | 1098 |
| `ThUiToolBoxBsScaleWeight` | 1188 |
| `ThUiToolBoxModifyPivotBoundingBox` | 1263 |
| `ThUiToolBoxSmoothIkAnim` | 1319 |
| `ThUiToolBoxArkitCustomFace` | 1445 |
| `ThUiLiveLinkFace` | 1591 |
| `ThUiObjAverager` | 2150 |
| `ThUiToolBoxTexturePathSwitcher` | 2201 |
| `ThUiToolBoxEditAdv` | 2299 |
| `ThUiToolBoxVlSys` | 2425 |


### `ui/widgets.py`（1080 行）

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
| `ThUiFieldLabel` | 308 |
| `ThCheckButton` | 352 |
| `ThUiPushButton` | 381 |
| `ThUiAppPushButton` | 391 |
| `ThUiFrameGrp` | 464 |
| `ThUiSeparationLine` | 477 |
| `thUiSectionF` | 499 |
| `thUiRowF` | 515 |
| `thUiButtonF` | 525 |
| `thUiButtonRowF` | 537 |
| `ThUiFontComboBox` | 544 |
| `ThUiListWidget` | 554 |
| `ThUiDoubleSpinBox` | 582 |
| `ThUiSpinBox` | 597 |
| `ThUiComboBox` | 611 |
| `ThUiSlider` | 648 |
| `ThUiCheckBox` | 686 |
| `ThUiRadioButtonBox` | 718 |
| `ThUiToolBoxTopBtn` | 745 |
| `ThUiToolBox` | 821 |
| `ThUiModifyClassData` | 868 |
| `ThUiOther` | 997 |

## 產生器

`docs/tools/th_rig_index.py`：只讀 AST、不 import maya。執行後會
①重寫 `rig/__init__.py` 的索引區塊（`# === INDEX BEGIN/END ===` 之間）②重寫本文件。

```powershell
& "<Maya 安裝路徑>\bin\mayapy.exe" docs\tools\th_rig_index.py   # 或 python docs\tools\th_rig_index.py
```

