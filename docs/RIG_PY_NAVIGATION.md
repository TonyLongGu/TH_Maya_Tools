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
| 檔案數 | 1 | 20 |
| 總行數 | 31,275 | 31,780 |
| 單檔最大 | 31,275 | 5,319（core.py） |
| 類別 | 240 | 241 |
| 頂層函數 | 112 | 112 |

**入口是 `rig/core.py`**（base，5319 行），六個 feature 模組與 `rig/ui/` 在其上。

## 檔案總表

| 檔案 | 行數 | 類別 | 函數 | 用途 |
|---|---|---|---|---|
| `__init__.py` | 199 | 0 | 0 | 入口  re-export 全部公開名字＋相容層（UI 名字注入 core） |
| `__main__.py` | 20 | 0 | 0 | __main__ 套件直接執行入口（原 test 段） |
| `_boot.py` | 155 | 0 | 4 | _boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行） |
| `core.py` | 5319 | 34 | 108 | core    base：108 個頂層函數＋ThLanguage／ThUiConfig＋孤兒類 |
| `core_anim.py` | 2146 | 18 | 0 | anim    動畫／ARKit（階段 2 第 5 批，18 類） |
| `core_ctrl.py` | 387 | 3 | 0 | ctrl    控制器（階段 2 第 1 批，3 類） |
| `core_deform.py` | 2064 | 18 | 0 | deform  變形／blendShape（階段 2 第 4 批，18 類） |
| `core_naming.py` | 1529 | 18 | 0 | naming  命名／權重（階段 2 第 2 批，18 類） |
| `core_rig.py` | 2370 | 20 | 0 | rig     骨架／控制器（階段 2 第 6 批，20 類） |
| `core_skin.py` | 963 | 15 | 0 | skin    蒙皮／權重（階段 2 第 3 批，15 類） |
| `ui/__init__.py` | 52 | 0 | 0 | ui      子套件入口：依基底類別順序載入 widgets → toolboxes → main → progress |
| `ui/main.py` | 865 | 11 | 0 | ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭） |
| `ui/progress.py` | 112 | 1 | 0 | ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain） |
| `ui/toolboxes_1.py` | 2354 | 9 | 0 | ui       工具箱分頁 1 |
| `ui/toolboxes_2.py` | 2306 | 11 | 0 | ui       工具箱分頁 2 |
| `ui/toolboxes_3.py` | 2427 | 13 | 0 | ui       工具箱分頁 3 |
| `ui/toolboxes_4.py` | 2554 | 15 | 0 | ui       工具箱分頁 4 |
| `ui/toolboxes_5.py` | 2335 | 13 | 0 | ui       工具箱分頁 5 |
| `ui/toolboxes_6.py` | 2502 | 16 | 0 | ui       工具箱分頁 6 |
| `ui/widgets.py` | 1081 | 26 | 4 | ui       GUI 通用性元件（原「GUI (通用性)」段） |

命名統計：頂層函數 **112** 個，其中嚴格符合 `th*F` 的 **103** 個（例外 9 個：`thSetRendAttr`、`copyCurveShapeF`、`thGetObjAnimRangeF__old`、6 個 `_thVlScale*` 私有函數）；類別 **241** 個（`ThUi*` 115、非 UI 126）。

（舊版文件寫「Class 段 126 個非 UI 類別」是錯的：該段實際 **116** 個，126 是全檔非 UI 總數；該 116 類已於階段 2 拆成六個 `core_*` 模組，其中 92 類搬出、24 類孤兒留在 `core.py`。）

## 關鍵入口

| 符號 | 位置 | 說明 |
|---|---|---|
| `thGetResourcePathF` | _boot.py:72 | 資源路徑（圖示／字型／.ma／語言檔） |
| `thGetSysMessageF` | _boot.py:79 | 系統訊息裝飾器，全檔連接數最高（243 邊） |
| `thDoUndoF` | _boot.py:132 | undo chunk 裝飾器（240 邊） |
| `ThLanguage` | core.py:12 | 多語系單例，setLanguageF 切換語言 |
| `ThUiConfig` | core.py:52 | QSS 樣式與 UI 設定資料 |
| `ThUiMain` | ui/main.py:13 | 主視窗（MayaQWidgetDockableMixin） |
| `ThUiLogoShow` | ui/main.py:381 | 啟動 logo 視窗，安裝器會一起開 |
| `ThInitUi` | core.py:5284 | UI 初始化，initDataF() 由安裝器呼叫 |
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


### `core.py`（5319 行）

core    base：108 個頂層函數＋ThLanguage／ThUiConfig＋孤兒類

| 符號 | 行號 |
|---|---|
| `ThLanguage` | 12 |
| `ThUiConfig` | 52 |
| `thUnlockDefaultNodesF` | 749 |
| `thSwapPositionsF` | 759 |
| `thCopyAndConnectAttributesF` | 767 |
| `thGetSoftSelectWeightDataF` | 828 |
| `thSortByHierarchyF` | 845 |
| `thGetFullNamespaceF` | 882 |
| `thSetRendAttr` | 890 |
| `thPrintUserScriptNodesF` | 911 |
| `thFlattenModelToUvF` | 916 |
| `thClearCgAbBlastPanelOptChangeCallbackF` | 953 |
| `copyCurveShapeF` | 963 |
| `thSelectSkinVtxF` | 992 |
| `thGetSelectedAnimLayerF` | 1025 |
| `thCreateProximityWrapF` | 1039 |
| `thInteractivePlaybackF` | 1054 |
| `thGetObjAnimRangeF__old` | 1062 |
| `thGetObjAnimRangeF` | 1089 |
| `thListToMelF` | 1143 |
| `thGetMainChannelBoxF` | 1153 |
| `thGetVtxDataF` | 1164 |
| `thAttributeExistsF` | 1179 |
| `thAssignNSolverF` | 1183 |
| `thSelCreateNonlinearF` | 1190 |
| `thReAnimAttrAppF` | 1205 |
| `thTimeToFrameF` | 1218 |
| `thBatchSetKeyToFrameF` | 1227 |
| `thAdsorptionAndConstrainF` | 1240 |
| `thDuplicateWithoutChildrenF` | 1254 |
| `thFollowObjAnimF` | 1273 |
| `thFaceToCamF` | 1310 |
| `thPivotToWorldF` | 1346 |
| `thPrintUseNucleusF` | 1352 |
| `thDeleteNotNucleusF` | 1367 |
| `thSetPaintWeightFreeF` | 1379 |
| `thFilterNameListF` | 1386 |
| `thGetPolyUvPosF` | 1400 |
| `thPlayBlastF` | 1413 |
| `thFilterTransformMoveF` | 1419 |
| `thBatchSetKeyF` | 1438 |
| `thAverageDataF` | 1450 |
| `thScaleValueRangeF` | 1465 |
| `thFindVtxSameF` | 1472 |
| `thFindLayerObjF` | 1483 |
| `thFindJointConnectMeshF` | 1490 |
| `thFindSkinJointF` | 1523 |
| `thFindSkinNodeF` | 1537 |
| `thFindBlendShapeNodeF` | 1563 |
| `thKeyTangentModeF` | 1599 |
| `thSwitchJointScaleAttrF` | 1606 |
| `thResetBindPoseF` | 1615 |
| `thFromPythonPrintSelectF` | 1623 |
| `thIntegrationListF` | 1653 |
| `thDeleteRepeatMaterialF` | 1667 |
| `thSelectAnimLayerF` | 1701 |
| `thVertexCreateLocF` | 1714 |
| `thDisconnectHairNucleusF` | 1774 |
| `thBatchOffsetF` | 1793 |
| `thCopyAndAlignF` | 1835 |
| `thEditPivotF` | 1847 |
| `thVtxJointF` | 1856 |
| `thCreateTxtF` | 1865 |
| `thSetShapeAttrF` | 1904 |
| `thDataTransferF` | 1920 |
| `thDeleteDrivenKeyF` | 1958 |
| `thDynOutlinerF` | 1970 |
| `thFieldTurbulenceF` | 2012 |
| `thGrpParentF` | 2044 |
| `thCvToFollowLocF` | 2075 |
| `thSetNoAniF` | 2115 |
| `thDelNamespaceF` | 2133 |
| `thDelUnknownF` | 2149 |
| `thRandDataF` | 2159 |
| `thSoftToClusterF` | 2167 |
| `thTypeF` | 2187 |
| `thClearStrF` | 2201 |
| `thJointDrawStyleF` | 2214 |
| `thGetMouseCoordinatesF` | 2227 |
| `thSelectJointVtxF` | 2238 |
| `thGetMaterialF` | 2251 |
| `thUseSelMaterialF` | 2286 |
| `thBatchEnableF` | 2294 |
| `thOpenPathF` | 2344 |
| `thBatchRenameF` | 2359 |
| `thSelCreateJointF` | 2389 |
| `thMirrorJointF` | 2399 |
| `thWeightToCtrlF` | 2433 |
| `thRemoveStrNumF` | 2464 |
| `thLocatorGrpF` | 2480 |
| `thObjForObjSkinF` | 2515 |
| `thDefSineSwirlRigF` | 2523 |
| `thCtrlDefaultPoseF` | 2550 |
| `thDeleteConstrainNodeF` | 2564 |
| `thReplaceCurveShapeF` | 2582 |
| `thReverseConnectF` | 2602 |
| `thGetSkinJointF` | 2618 |
| `thSetCtrlColorF` | 2631 |
| `thMyControllerF` | 2647 |
| `thObjectCurveF` | 2791 |
| `thLockHiddenAttrF` | 2821 |
| `ThEditNormals` | 2843 |
| `ThFreeParent` | 2864 |
| `ThMatrixSetPose` | 2919 |
| `ThDeformEdit` | 2963 |
| `ThAttrTypeConverter` | 2997 |
| `ThVlSysSkinDrivenConstraint` | 3086 |
| `ThSetDeltaMushWeight` | 3159 |
| `ThGetObjLayoutVis` | 3200 |
| `ThSnapVerticesToNearest` | 3330 |
| `ThCopyPointNormal` | 3407 |
| `ThSetTestPoseAnim` | 3554 |
| `ThCreateInBetweenAttr` | 3577 |
| `ThDefToBlendShape` | 3635 |
| `thDefToBlendShapeF` | 3934 |
| `ThJointLayoutGrp` | 3939 |
| `ThSplitAttrData` | 3954 |
| `ThDelNoneConGrp` | 4008 |
| `ThSelectIsTypeCtrl` | 4036 |
| `ThDuplicateObjConGrpWeight` | 4057 |
| `ThSwitchSkinAll` | 4079 |
| `ThSetListAttrDataToSelect` | 4108 |
| `ThSetHIKAttr` | 4130 |
| `ThBatchReference` | 4141 |
| `ThPrintSetMatrixData` | 4154 |
| `ThPrintSetAttrData` | 4189 |
| `_thVlScalePointInTriF` | 4239 |
| `_thVlScaleLiveShapeF` | 4252 |
| `_thVlScaleVtxSetsF` | 4261 |
| `_thVlScaleFaceDataF` | 4267 |
| `_thVlScaleFollicleListF` | 4281 |
| `_thVlScaleReorderF` | 4300 |
| `thCreateVlScaleClusterF` | 4323 |
| `ThAimCtrl` | 4440 |
| `ThCtrlToObject` | 4636 |
| `ThMultipleControl` | 4814 |
| `ThAnimKeyChangeType` | 4862 |
| `ThSaveObjsAttrData` | 4960 |
| `ThDistanceSoftLocator` | 5011 |
| `ThCurveCreateJoint` | 5205 |
| `thGetParentMainWindowF` | 5278 |
| `ThInitUi` | 5284 |


### `core_anim.py`（2146 行）

anim    動畫／ARKit（階段 2 第 5 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThTexturePathSwitcher` | 12 |
| `ThObjAverager` | 73 |
| `ThLiveLinkFaceData` | 111 |
| `ThLiveLinkFace` | 338 |
| `ThEditArkit` | 745 |
| `ThEditArkitAnimation` | 790 |
| `ThArkitCustomFace` | 968 |
| `ThSmoothIkAnim` | 1283 |
| `ThModifyPivotBoundingBox` | 1457 |
| `ThResetBlendShape` | 1469 |
| `ThGrpSaveData` | 1539 |
| `ThEditSelectJointSkinWeight` | 1569 |
| `ThLoopValueRangeLimit` | 1740 |
| `ThDefToSkin` | 1764 |
| `ThClearChShapeNode` | 1924 |
| `ThFrameToTime` | 1952 |
| `ThDisconnectConnect` | 1978 |
| `ThRigCreateCtrl` | 2054 |


### `core_ctrl.py`（387 行）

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


### `core_deform.py`（2064 行）

deform  變形／blendShape（階段 2 第 4 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThAttrLockManager` | 6 |
| `ThBlendShapeCleaner` | 54 |
| `ThReSkinAndBs` | 171 |
| `ThSmoothAnimCv` | 273 |
| `ThBackMocapRotate` | 335 |
| `ThPtInpObjChangeEx` | 365 |
| `ThEditBlendShape` | 446 |
| `ThEditBlendShapeWrap` | 856 |
| `ThSplitMeshPlane` | 986 |
| `ThShootAttrAnim` | 1136 |
| `ThSetMeshPoint` | 1198 |
| `ThSkinSplitBlendShape` | 1249 |
| `ThDynamicsCtrl` | 1285 |
| `ThConnDynNode` | 1443 |
| `ThExtrudeJoint` | 1489 |
| `ThAffectSystemList` | 1585 |
| `ThAffectSystem` | 1728 |
| `ThRandSelect` | 2050 |


### `core_naming.py`（1529 行）

naming  命名／權重（階段 2 第 2 批，18 類）

| 符號 | 行號 |
|---|---|
| `ThUVComparer` | 6 |
| `ThObjectSorter` | 64 |
| `ThSelectCustomizeObj` | 139 |
| `ThSetToMaterial` | 178 |
| `ThOffsetConnect` | 249 |
| `ThConversionMatrix` | 265 |
| `ThMoveSkinWeightToNewJoint` | 320 |
| `ThMirrorScaleData` | 347 |
| `ThRenameExchange` | 585 |
| `ThRenameClearLen` | 619 |
| `ThCopyWeightApi` | 629 |
| `ThCtrlMirrorData` | 960 |
| `ThTwoListTools` | 998 |
| `ThTwoObjWeightBlend` | 1112 |
| `ThMoveSkinWeightOm2` | 1283 |
| `ThMoveSkinWeight` | 1358 |
| `ThSelectPointIndex` | 1460 |
| `ThRemoveDuplicateNames` | 1478 |


### `core_rig.py`（2370 行）

rig     骨架／控制器（階段 2 第 6 批，20 類）

| 符號 | 行號 |
|---|---|
| `ThCreateFaceCtrlData` | 11 |
| `ThCreateFaceCtrl` | 22 |
| `ThImportFaceUiCtrl` | 193 |
| `ThFaceRigEyeildFollow` | 260 |
| `ThDuplicateWithoutChildrenCon` | 328 |
| `ThVertexFollicle` | 448 |
| `ThIKElasticity` | 496 |
| `ThReelRig` | 891 |
| `ThTwoListSequential` | 1067 |
| `ThDefSoftCtrl` | 1149 |
| `ThAdsorptionObj` | 1213 |
| `ThRigMouth` | 1278 |
| `ThHair` | 1549 |
| `ThObjOffsetObjs` | 1676 |
| `ThCreateFollowObjsJoint` | 1732 |
| `ThWheelRig` | 1769 |
| `ThFindVtxMaxDis` | 1879 |
| `ThEditCvShape` | 1935 |
| `ThTwoObjCtrl` | 1995 |
| `ThVtxLocator` | 2074 |


### `core_skin.py`（963 行）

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


### `ui/main.py`（865 行）

ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）

| 符號 | 行號 |
|---|---|
| `ThUiMain` | 13 |
| `ThUiLogoShow` | 381 |
| `ThUiTimeRangeBox` | 423 |
| `ThUiCreateFaceCtrlData` | 459 |
| `ThUiCtrlStyleListData` | 466 |
| `ThUiLineBox` | 490 |
| `ThUiLineBoxList` | 566 |
| `ThUiLineBoxAttr` | 626 |
| `ThUiLineBoxAttrList` | 641 |
| `ThUiLineBoxObjAttr` | 660 |
| `ThUiToolBoxDeleteDvKey` | 706 |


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
| `ThUiToolBoxMirrorTransform` | 687 |
| `ThUiToolBoxListTool` | 1104 |
| `ThUiToolBoxListToList` | 1492 |
| `ThUiToolBoxSelectIndex` | 1705 |
| `ThUiToolBoxNamespaceSelect` | 1753 |
| `ThUiToolBoxTransferSkinWeight` | 1932 |
| `ThUiToolBoxWeightSpecification` | 2131 |
| `ThUiEditCtrlColorData` | 2298 |


### `ui/toolboxes_3.py`（2427 行）

ui       工具箱分頁 3

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxEditCtrl` | 12 |
| `ThUiToolBoxRotateOrder` | 322 |
| `ThUiToolBoxLimitInformation` | 360 |
| `ThUiToolUiCtrl` | 729 |
| `ThUiToolBoxHelpTxt` | 810 |
| `ThUiBsFunc` | 895 |
| `ThUiToolBoxBsToSkinWeight` | 908 |
| `ThUiToolBoxCtrlBlendShape` | 984 |
| `ThUiCtrlColor` | 1121 |
| `ThUiToolBoxCtrlToObject` | 1160 |
| `ThUiToolBoxObjToCtrl` | 1504 |
| `ThUiToolBoxDrivenKeySys` | 1871 |
| `ThUiToolBoxAnimToDrivenKey` | 2352 |


### `ui/toolboxes_4.py`（2554 行）

ui       工具箱分頁 4

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxIkElasticity` | 13 |
| `ThUiToolBoxDefSoft` | 422 |
| `ThUiToolBoxAimCtrl` | 478 |
| `ThUiToolBoxSequentialStartDual` | 606 |
| `ThUiToolBoxSequentialStartSingle` | 795 |
| `ThUiToolBoxMouthRig` | 1030 |
| `ThUiToolBoxFaceRig` | 1321 |
| `ThUiToolBoxReelRig` | 1838 |
| `ThUiToolBoxObjectCurve` | 1948 |
| `ThUiToolBoxCurveJoint` | 2017 |
| `ThUiToolBoxFollowCvLoc` | 2148 |
| `ThUiToolBoxWeightToCtrl` | 2203 |
| `ThUiToolBoxWheel` | 2321 |
| `ThUiToolBoxFollowOffset` | 2397 |
| `ThUiToolBoxDynamicsOutliner` | 2448 |


### `ui/toolboxes_5.py`（2335 行）

ui       工具箱分頁 5

| 符號 | 行號 |
|---|---|
| `ThUiToolBoxDynCtrl` | 14 |
| `ThUiToolBoxRand` | 135 |
| `ThUiToolBoxEditBlendShape` | 326 |
| `ThUiToolBoxWrapBs` | 535 |
| `ThUiToolBoxSkinWeightSetBs` | 748 |
| `ThUiToolBoxSkinWeightSplitMdl` | 814 |
| `ThUiToolBoxDynCommon` | 1029 |
| `ThUiToolBoxFields` | 1152 |
| `ThUiToolBoxExtrudeJoint` | 1210 |
| `ThUiToolBoxAffectSystem` | 1595 |
| `ThUiToolBoxSmoothAnimCv` | 1874 |
| `ThUiToolBoxShootAttrAnim` | 2056 |
| `ThUiToolBoxPtInpObjChangeEx` | 2203 |


### `ui/toolboxes_6.py`（2502 行）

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
| `ThUiObjAverager` | 2149 |
| `ThUiToolBoxTexturePathSwitcher` | 2200 |
| `ThUiToolBoxEditAdv` | 2298 |
| `ThUiToolBoxVlSys` | 2424 |


### `ui/widgets.py`（1081 行）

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
| `ThUiFrameGrp` | 465 |
| `ThUiSeparationLine` | 478 |
| `thUiSectionF` | 500 |
| `thUiRowF` | 516 |
| `thUiButtonF` | 526 |
| `thUiButtonRowF` | 538 |
| `ThUiFontComboBox` | 545 |
| `ThUiListWidget` | 555 |
| `ThUiDoubleSpinBox` | 583 |
| `ThUiSpinBox` | 598 |
| `ThUiComboBox` | 612 |
| `ThUiSlider` | 649 |
| `ThUiCheckBox` | 687 |
| `ThUiRadioButtonBox` | 719 |
| `ThUiToolBoxTopBtn` | 746 |
| `ThUiToolBox` | 822 |
| `ThUiModifyClassData` | 869 |
| `ThUiOther` | 998 |

## 產生器

`docs/tools/th_rig_index.py`：只讀 AST、不 import maya。執行後會
①重寫 `rig/__init__.py` 的索引區塊（`# === INDEX BEGIN/END ===` 之間）②重寫本文件。

```powershell
& "<Maya 安裝路徑>\bin\mayapy.exe" docs\tools\th_rig_index.py   # 或 python docs\tools\th_rig_index.py
```

