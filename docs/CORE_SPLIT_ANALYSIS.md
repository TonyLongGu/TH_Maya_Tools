# core.py 分群量測（任務 A）

> 2026-12-12：dd／removed_tool 已從 repo 移除；本文提到它們的呼叫端保留為當時量測紀錄，
> 需要舊版請 checkout tag `archive/pre-free-cleanup-20261212`。
>
> 由 `docs/tools/core_split_analysis.py` 產生；唯讀，未改任何 `.py`。
> 重跑：`python docs/tools/core_split_analysis.py --out docs/CORE_SPLIT_ANALYSIS.md`（mayapy 或任何 Python 3 皆可，只用標準庫）

## 0. 結論

- core.py **14697 行、234 個頂層符號**（class 126／頂層函數 108），其中 Class 段（2788–13612）**116 類、跨距 10585 行**。
- 被 toolbox 直接引用的只有 **116／234（50%）**；其餘 **118** 個（3802 行）在 toolbox 裡完全不出現。
- 假設檢定：「耦合跟著工具箱走」**部分成立**。被 toolbox 用到的符號中 **101／116（87%）** 集中度 ≥60%（單一 toolbox 主導）；但這只覆蓋半個檔案，另一半靠 core 內部依賴決定。
- 純按 toolbox 主導分群（方案 A）會留下 **15 個 shared／48 個 internal／70 個 orphan** 符號，並產生 **15 對雙向依賴**。
- 收斂版（方案 B：把無主導的類別按依賴併入 6 個 feature 模組，函數層留 base）剩 **6 對** feature 級循環；搬 **92 類／9246 行**（另 24 類留在原位），估 **3.3 人日**（±30%）。
- 建議採方案 B。階段 2 只切 Class 段，頂層函數與 `ThLanguage`／`ThUiConfig` 留在 `core_base`。

## 1. 口徑核對（ROADMAP：126 class／108 頂層函數）

| 項目 | 實測 | 說明 |
|---|---|---|
| 頂層 class | 126 | AST `ClassDef`；裝飾器 0、`_` 私有 0 |
| 頂層函數 | 108 | `FunctionDef`／`AsyncFunctionDef`；裝飾器 0、`_` 私有 6 |
| 合計 | 234 | 名稱唯一，無 class／func 撞名 |
| 類別內成員 | 562 | 方法與嵌套定義，不計入頂層 |

**與 ROADMAP 完全吻合（126／108）。** 對不上的可能來源都已排除：

1. 只數頂層：類別內 562 個方法／嵌套定義不計，否則數字會暴增。
2. 私有照算：頂層 6 個 `_` 開頭函數（多為 `_thVlScale*`）有計入。
3. 裝飾器不影響：頂層 class／def 都無裝飾器（`@thDoUndoF` 等只掛在類別內方法）。

分段（AST span 與 banner 實測）：

| 行號 | 行數 | 段 |
|---|---|---|
| 1–8 | 8 | 檔頭 |
| 9–48 | 40 | global（ThLanguage 在 12） |
| 49–693 | 645 | QSS（ThUiConfig 在 52） |
| 694–2787 | 2094 | Function（頂層 th*F） |
| 2788–13612 | 10825 | Class |
| 13613–14652 | 1040 | VL scale cluster |
| 14653–14697 | 45 | main |

Class 段 2,788–13,612＝**10,825 行**，含 116 個類別（類別 span 合計 10585 行，差額是 banner 與空行）。

## 2. 對應表：每個 toolbox 用到哪些 core 符號

口徑：AST 掃 `Name.Load`（呼叫／實例化）＋`Attribute.attr`；同一符號出現幾次記幾次，只列 >0。

### `toolboxes_1.py` → `core_skin`（2441 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThLanguage` | class | 12–46 | 221 |
| `ThUiConfig` | class | 52–691 | 183 |
| `thTypeF` | func | 2135–2146 | 6 |
| `ThSimplifyPolyDoSkin` | class | 7297–7392 | 5 |
| `ThCopySkinAndWeight` | class | 13068–13160 | 4 |
| `ThLockJointWeight` | class | 11183–11258 | 3 |
| `ThTransformDisplay` | class | 8940–8957 | 3 |
| `ThCopyWeightApi` | class | 9119–9447 | 2 |
| `ThReconstructionParent` | class | 9701–9792 | 2 |
| `ThReconstructionParentOld` | class | 9618–9698 | 2 |
| `ThSaveObjsAttrData` | class | 14338–14386 | 2 |
| `ThSoftToSkin` | class | 9526–9615 | 2 |
| `thCtrlDefaultPoseF` | func | 2498–2509 | 2 |
| `thFindSkinJointF` | func | 1471–1482 | 2 |
| `ThAdsorptionObj` | class | 11023–11085 | 1 |
| `ThCoordinateCreateMesh` | class | 8800–8809 | 1 |
| `ThCoordinateCreateMeshLocal` | class | 8459–8510 | 1 |
| `ThCreateChPoly` | class | 8812–8863 | 1 |
| `ThDefToSkin` | class | 6119–6276 | 1 |
| `ThEditSkinWeightSmooth` | class | 8866–8904 | 1 |
| `ThJointAxialToWorld` | class | 8907–8937 | 1 |
| `ThModifyJointQuantity` | class | 8513–8591 | 1 |
| `ThSelectTypeObject` | class | 9040–9116 | 1 |
| `ThSelectWeightVtx` | class | 10863–10906 | 1 |
| `thFindJointConnectMeshF` | func | 1438–1468 | 1 |
| `thGrpParentF` | func | 1992–2020 | 1 |
| `thMirrorJointF` | func | 2347–2378 | 1 |
| `thSelCreateJointF` | func | 2337–2344 | 1 |
| `thSelectJointVtxF` | func | 2186–2196 | 1 |
| `thSetPaintWeightFreeF` | func | 1327–1331 | 1 |

### `toolboxes_2.py` → `core_naming`（2306 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThUiConfig` | class | 52–691 | 228 |
| `ThLanguage` | class | 12–46 | 173 |
| `ThCopyWeightApi` | class | 9119–9447 | 6 |
| `ThSelectCustomizeObj` | class | 3675–3711 | 5 |
| `ThMirrorScaleData` | class | 7996–8231 | 3 |
| `ThRemoveDuplicateNames` | class | 13260–13311 | 3 |
| `ThMoveSkinWeightOm2` | class | 12428–12500 | 2 |
| `ThCtrlMirrorData` | class | 9795–9830 | 1 |
| `ThMoveSkinWeight` | class | 12503–12602 | 1 |
| `ThRenameClearLen` | class | 8994–9001 | 1 |
| `ThRenameExchange` | class | 8960–8991 | 1 |
| `ThSelectPointIndex` | class | 13163–13178 | 1 |
| `ThTwoListTools` | class | 10909–11020 | 1 |
| `ThTwoObjWeightBlend` | class | 11532–11700 | 1 |
| `thBatchRenameF` | func | 2307–2334 | 1 |
| `thBatchSetKeyF` | func | 1386–1395 | 1 |
| `thBatchSetKeyToFrameF` | func | 1175–1185 | 1 |
| `thClearStrF` | func | 2149–2159 | 1 |
| `thFindJointConnectMeshF` | func | 1438–1468 | 1 |
| `thFindSkinJointF` | func | 1471–1482 | 1 |
| `thOpenPathF` | func | 2292–2304 | 1 |
| `thSelCreateNonlinearF` | func | 1138–1150 | 1 |

### `toolboxes_3.py` → `core_ctrl`（2427 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThLanguage` | class | 12–46 | 181 |
| `ThUiConfig` | class | 52–691 | 167 |
| `ThDrivenKeySystem` | class | 11846–12103 | 6 |
| `ThVtxLocator` | class | 13314–13610 | 4 |
| `ThEditCvShape` | class | 12991–13048 | 3 |
| `ThCtrlToObject` | class | 14014–14189 | 2 |
| `ThEditBlendShape` | class | 7456–7863 | 2 |
| `thDataTransferF` | func | 1868–1903 | 2 |
| `ThAnimKeyChangeType` | class | 14240–14335 | 1 |
| `ThBsToSkinWeight` | class | 5508–5616 | 1 |
| `ThLimitInformation` | class | 10690–10700 | 1 |
| `ThRigCreateCtrl` | class | 11088–11180 | 1 |
| `ThTransformDisplay` | class | 8940–8957 | 1 |
| `thCreateTxtF` | func | 1813–1849 | 1 |
| `thCreateVlScaleClusterF` | func | 13701–13815 | 1 |
| `thCtrlDefaultPoseF` | func | 2498–2509 | 1 |
| `thFindBlendShapeNodeF` | func | 1511–1544 | 1 |
| `thMyControllerF` | func | 2595–2736 | 1 |
| `thSetCtrlColorF` | func | 2579–2592 | 1 |

### `toolboxes_4.py` → `core_rig`（2553 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThUiConfig` | class | 52–691 | 194 |
| `ThLanguage` | class | 12–46 | 159 |
| `ThCreateFaceCtrl` | class | 6739–6907 | 23 |
| `ThEditCvShape` | class | 12991–13048 | 14 |
| `ThVtxLocator` | class | 13314–13610 | 3 |
| `ThReconstructionParent` | class | 9701–9792 | 2 |
| `ThReelRig` | class | 10432–10605 | 2 |
| `ThRigMouth` | class | 11261–11529 | 2 |
| `thObjectCurveF` | func | 2739–2766 | 2 |
| `ThAdsorptionObj` | class | 11023–11085 | 1 |
| `ThAimCtrl` | class | 13818–14011 | 1 |
| `ThCurveCreateJoint` | class | 14583–14649 | 1 |
| `ThDefSoftCtrl` | class | 10703–10764 | 1 |
| `ThDistanceSoftLocator` | class | 14389–14580 | 1 |
| `ThDrivenKeySystem` | class | 11846–12103 | 1 |
| `ThFaceRigEyeildFollow` | class | 6977–7042 | 1 |
| `ThHair` | class | 12605–12729 | 1 |
| `ThIKElasticity` | class | 10037–10429 | 1 |
| `ThImportFaceUiCtrl` | class | 6910–6974 | 1 |
| `ThJointAxialToWorld` | class | 8907–8937 | 1 |
| `ThObjOffsetObjs` | class | 12732–12785 | 1 |
| `ThTwoListSequential` | class | 10608–10687 | 1 |
| `ThTwoObjCtrl` | class | 13181–13257 | 1 |
| `ThWheelRig` | class | 12825–12932 | 1 |
| `thBatchEnableF` | func | 2242–2289 | 1 |
| `thBatchOffsetF` | func | 1741–1780 | 1 |
| `thCvToFollowLocF` | func | 2023–2060 | 1 |
| `thDynOutlinerF` | func | 1918–1957 | 1 |
| `thMirrorJointF` | func | 2347–2378 | 1 |
| `thWeightToCtrlF` | func | 2381–2409 | 1 |

### `toolboxes_5.py` → `core_deform`（2335 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThUiConfig` | class | 52–691 | 250 |
| `ThLanguage` | class | 12–46 | 185 |
| `ThEditBlendShape` | class | 7456–7863 | 7 |
| `ThEditBlendShapeWrap` | class | 7866–7993 | 4 |
| `ThAffectSystem` | class | 12106–12425 | 3 |
| `ThSkinSplitBlendShape` | class | 9004–9037 | 3 |
| `ThExtrudeJoint` | class | 10767–10860 | 2 |
| `ThLockJointWeight` | class | 11183–11258 | 2 |
| `ThReconstructionParent` | class | 9701–9792 | 2 |
| `ThSmoothAnimCv` | class | 5948–6007 | 2 |
| `ThSoftToSkin` | class | 9526–9615 | 2 |
| `thGetMainChannelBoxF` | func | 1101–1109 | 2 |
| `ThAffectSystemList` | class | 11703–11843 | 1 |
| `ThBackMocapRotate` | class | 6010–6037 | 1 |
| `ThConnDynNode` | class | 9991–10034 | 1 |
| `ThCopySkinAndWeight` | class | 13068–13160 | 1 |
| `ThDynamicsCtrl` | class | 9833–9988 | 1 |
| `ThEditSkinWeightSmooth` | class | 8866–8904 | 1 |
| `ThGrpSaveData` | class | 5747–5774 | 1 |
| `ThPtInpObjChangeEx` | class | 7216–7294 | 1 |
| `ThRandSelect` | class | 13051–13065 | 1 |
| `ThShootAttrAnim` | class | 8397–8456 | 1 |
| `ThSplitMeshPlane` | class | 8247–8394 | 1 |
| `thDeleteConstrainNodeF` | func | 2512–2527 | 1 |
| `thFieldTurbulenceF` | func | 1960–1989 | 1 |
| `thIntegrationListF` | func | 1601–1612 | 1 |
| `thMirrorJointF` | func | 2347–2378 | 1 |
| `thPlayBlastF` | func | 1361–1364 | 1 |
| `thRandDataF` | func | 2107–2112 | 1 |

### `toolboxes_6.py` → `core_anim`（2502 行）

| core 符號 | 類型 | core 行 | 次數 |
|---|---|---|---|
| `ThUiConfig` | class | 52–691 | 203 |
| `ThLanguage` | class | 12–46 | 151 |
| `ThLiveLinkFace` | class | 4354–4758 | 31 |
| `ThGrpSaveData` | class | 5747–5774 | 9 |
| `ThArkitCustomFace` | class | 5007–5319 | 6 |
| `ThEditSelectJointSkinWeight` | class | 5777–5945 | 5 |
| `ThCopySkinAndWeight` | class | 13068–13160 | 4 |
| `ThDefToSkin` | class | 6119–6276 | 4 |
| `ThSmoothIkAnim` | class | 5322–5493 | 2 |
| `ThTexturePathSwitcher` | class | 2867–2925 | 2 |
| `ThCopyWeightApi` | class | 9119–9447 | 1 |
| `ThEditArkit` | class | 4784–4826 | 1 |
| `ThEditArkitAnimation` | class | 4829–5004 | 1 |
| `ThEditBlendShape` | class | 7456–7863 | 1 |
| `ThFrameToTime` | class | 8594–8617 | 1 |
| `ThLoopValueRangeLimit` | class | 6040–6061 | 1 |
| `ThModifyPivotBoundingBox` | class | 5496–5505 | 1 |
| `ThObjAverager` | class | 3387–3422 | 1 |
| `ThRigCreateCtrl` | class | 11088–11180 | 1 |
| `ThVtxLocator` | class | 13314–13610 | 1 |
| `thCreateTxtF` | func | 1813–1849 | 1 |
| `thFindBlendShapeNodeF` | func | 1511–1544 | 1 |
| `thFindSkinJointF` | func | 1471–1482 | 1 |
| `thFollowObjAnimF` | func | 1221–1255 | 1 |
| `thTimeToFrameF` | func | 1166–1172 | 1 |
| `thTypeF` | func | 2135–2146 | 1 |

## 3. 總表：234 個頂層符號 × toolbox 次數

`主要`＝集中度 ≥60% 時的主導 toolbox；`A 群`＝方案 A 分群；`B 群`＝方案 B 分群（`core_base`＝留在原檔的函數／Language／Config）。

| 符號 | 類型 | 行 | 行數 | t1 | t2 | t3 | t4 | t5 | t6 | 合計 | 集中度 | A 群 | B 群 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `ThUiConfig` | class | 52 | 640 | 183 | 228 | 167 | 194 | 250 | 203 | 1225 | 20% | shared | core_base |
| `ThLanguage` | class | 12 | 35 | 221 | 173 | 181 | 159 | 185 | 151 | 1070 | 21% | shared | core_base |
| `ThLiveLinkFace` | class | 4354 | 405 | 0 | 0 | 0 | 0 | 0 | 31 | 31 | 100% | core_anim | core_anim |
| `ThCreateFaceCtrl` | class | 6739 | 169 | 0 | 0 | 0 | 23 | 0 | 0 | 23 | 100% | core_rig | core_rig |
| `ThEditCvShape` | class | 12991 | 58 | 0 | 0 | 3 | 14 | 0 | 0 | 17 | 82% | core_rig | core_rig |
| `ThGrpSaveData` | class | 5747 | 28 | 0 | 0 | 0 | 0 | 1 | 9 | 10 | 90% | core_anim | core_anim |
| `ThEditBlendShape` | class | 7456 | 408 | 0 | 0 | 2 | 0 | 7 | 1 | 10 | 70% | core_deform | core_deform |
| `ThCopyWeightApi` | class | 9119 | 329 | 2 | 6 | 0 | 0 | 0 | 1 | 9 | 67% | core_naming | core_naming |
| `ThCopySkinAndWeight` | class | 13068 | 93 | 4 | 0 | 0 | 0 | 1 | 4 | 9 | 44% | shared | core_skin |
| `ThVtxLocator` | class | 13314 | 297 | 0 | 0 | 4 | 3 | 0 | 1 | 8 | 50% | shared | core_rig |
| `thTypeF` | func | 2135 | 12 | 6 | 0 | 0 | 0 | 0 | 1 | 7 | 86% | core_skin | core_base |
| `ThDrivenKeySystem` | class | 11846 | 258 | 0 | 0 | 6 | 1 | 0 | 0 | 7 | 86% | core_ctrl | core_ctrl |
| `ThArkitCustomFace` | class | 5007 | 313 | 0 | 0 | 0 | 0 | 0 | 6 | 6 | 100% | core_anim | core_anim |
| `ThReconstructionParent` | class | 9701 | 92 | 2 | 0 | 0 | 2 | 2 | 0 | 6 | 33% | shared | core_skin |
| `ThSelectCustomizeObj` | class | 3675 | 37 | 0 | 5 | 0 | 0 | 0 | 0 | 5 | 100% | core_naming | core_naming |
| `ThEditSelectJointSkinWeight` | class | 5777 | 169 | 0 | 0 | 0 | 0 | 0 | 5 | 5 | 100% | core_anim | core_anim |
| `ThDefToSkin` | class | 6119 | 158 | 1 | 0 | 0 | 0 | 0 | 4 | 5 | 80% | core_anim | core_anim |
| `ThSimplifyPolyDoSkin` | class | 7297 | 96 | 5 | 0 | 0 | 0 | 0 | 0 | 5 | 100% | core_skin | core_skin |
| `ThLockJointWeight` | class | 11183 | 76 | 3 | 0 | 0 | 0 | 2 | 0 | 5 | 60% | core_skin | core_skin |
| `thFindSkinJointF` | func | 1471 | 12 | 2 | 1 | 0 | 0 | 0 | 1 | 4 | 50% | shared | core_base |
| `ThEditBlendShapeWrap` | class | 7866 | 128 | 0 | 0 | 0 | 0 | 4 | 0 | 4 | 100% | core_deform | core_deform |
| `ThTransformDisplay` | class | 8940 | 18 | 3 | 0 | 1 | 0 | 0 | 0 | 4 | 75% | core_skin | core_skin |
| `ThSoftToSkin` | class | 9526 | 90 | 2 | 0 | 0 | 0 | 2 | 0 | 4 | 50% | shared | core_skin |
| `thMirrorJointF` | func | 2347 | 32 | 1 | 0 | 0 | 1 | 1 | 0 | 3 | 33% | shared | core_base |
| `thCtrlDefaultPoseF` | func | 2498 | 12 | 2 | 0 | 1 | 0 | 0 | 0 | 3 | 67% | core_skin | core_base |
| `ThMirrorScaleData` | class | 7996 | 236 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 100% | core_naming | core_naming |
| `ThSkinSplitBlendShape` | class | 9004 | 34 | 0 | 0 | 0 | 0 | 3 | 0 | 3 | 100% | core_deform | core_deform |
| `ThAffectSystem` | class | 12106 | 320 | 0 | 0 | 0 | 0 | 3 | 0 | 3 | 100% | core_deform | core_deform |
| `ThRemoveDuplicateNames` | class | 13260 | 52 | 0 | 3 | 0 | 0 | 0 | 0 | 3 | 100% | core_naming | core_naming |
| `thGetMainChannelBoxF` | func | 1101 | 9 | 0 | 0 | 0 | 0 | 2 | 0 | 2 | 100% | core_deform | core_base |
| `thFindJointConnectMeshF` | func | 1438 | 31 | 1 | 1 | 0 | 0 | 0 | 0 | 2 | 50% | shared | core_base |
| `thFindBlendShapeNodeF` | func | 1511 | 34 | 0 | 0 | 1 | 0 | 0 | 1 | 2 | 50% | shared | core_base |
| `thCreateTxtF` | func | 1813 | 37 | 0 | 0 | 1 | 0 | 0 | 1 | 2 | 50% | shared | core_base |
| `thDataTransferF` | func | 1868 | 36 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | 100% | core_ctrl | core_base |
| `thObjectCurveF` | func | 2739 | 28 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 100% | core_rig | core_base |
| `ThTexturePathSwitcher` | class | 2867 | 59 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 100% | core_anim | core_anim |
| `ThSmoothIkAnim` | class | 5322 | 172 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 100% | core_anim | core_anim |
| `ThSmoothAnimCv` | class | 5948 | 60 | 0 | 0 | 0 | 0 | 2 | 0 | 2 | 100% | core_deform | core_deform |
| `ThEditSkinWeightSmooth` | class | 8866 | 39 | 1 | 0 | 0 | 0 | 1 | 0 | 2 | 50% | shared | core_skin |
| `ThJointAxialToWorld` | class | 8907 | 31 | 1 | 0 | 0 | 1 | 0 | 0 | 2 | 50% | shared | core_skin |
| `ThReconstructionParentOld` | class | 9618 | 81 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 100% | core_skin | core_skin |
| `ThReelRig` | class | 10432 | 174 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 100% | core_rig | core_rig |
| `ThExtrudeJoint` | class | 10767 | 94 | 0 | 0 | 0 | 0 | 2 | 0 | 2 | 100% | core_deform | core_deform |
| `ThAdsorptionObj` | class | 11023 | 63 | 1 | 0 | 0 | 1 | 0 | 0 | 2 | 50% | shared | core_rig |
| `ThRigCreateCtrl` | class | 11088 | 93 | 0 | 0 | 1 | 0 | 0 | 1 | 2 | 50% | shared | core_anim |
| `ThRigMouth` | class | 11261 | 269 | 0 | 0 | 0 | 2 | 0 | 0 | 2 | 100% | core_rig | core_rig |
| `ThMoveSkinWeightOm2` | class | 12428 | 73 | 0 | 2 | 0 | 0 | 0 | 0 | 2 | 100% | core_naming | core_naming |
| `ThCtrlToObject` | class | 14014 | 176 | 0 | 0 | 2 | 0 | 0 | 0 | 2 | 100% | core_ctrl | core_base |
| `ThSaveObjsAttrData` | class | 14338 | 49 | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 100% | core_skin | core_base |
| `thSelCreateNonlinearF` | func | 1138 | 13 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thTimeToFrameF` | func | 1166 | 7 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_base |
| `thBatchSetKeyToFrameF` | func | 1175 | 11 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thFollowObjAnimF` | func | 1221 | 35 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_base |
| `thSetPaintWeightFreeF` | func | 1327 | 5 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_base |
| `thPlayBlastF` | func | 1361 | 4 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_base |
| `thBatchSetKeyF` | func | 1386 | 10 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thIntegrationListF` | func | 1601 | 12 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_base |
| `thBatchOffsetF` | func | 1741 | 40 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thDynOutlinerF` | func | 1918 | 40 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thFieldTurbulenceF` | func | 1960 | 30 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_base |
| `thGrpParentF` | func | 1992 | 29 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_base |
| `thCvToFollowLocF` | func | 2023 | 38 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thRandDataF` | func | 2107 | 6 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_base |
| `thClearStrF` | func | 2149 | 11 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thSelectJointVtxF` | func | 2186 | 11 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_base |
| `thBatchEnableF` | func | 2242 | 48 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thOpenPathF` | func | 2292 | 13 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thBatchRenameF` | func | 2307 | 28 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_base |
| `thSelCreateJointF` | func | 2337 | 8 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_base |
| `thWeightToCtrlF` | func | 2381 | 29 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thDeleteConstrainNodeF` | func | 2512 | 16 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_base |
| `thSetCtrlColorF` | func | 2579 | 14 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_base |
| `thMyControllerF` | func | 2595 | 142 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_base |
| `ThObjAverager` | class | 3387 | 36 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThEditArkit` | class | 4784 | 43 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThEditArkitAnimation` | class | 4829 | 176 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThModifyPivotBoundingBox` | class | 5496 | 10 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThBsToSkinWeight` | class | 5508 | 109 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_ctrl |
| `ThBackMocapRotate` | class | 6010 | 28 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThLoopValueRangeLimit` | class | 6040 | 22 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThImportFaceUiCtrl` | class | 6910 | 65 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThFaceRigEyeildFollow` | class | 6977 | 66 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThPtInpObjChangeEx` | class | 7216 | 79 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThSplitMeshPlane` | class | 8247 | 148 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThShootAttrAnim` | class | 8397 | 60 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThCoordinateCreateMeshLocal` | class | 8459 | 52 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThModifyJointQuantity` | class | 8513 | 79 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThFrameToTime` | class | 8594 | 24 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 100% | core_anim | core_anim |
| `ThCoordinateCreateMesh` | class | 8800 | 10 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThCreateChPoly` | class | 8812 | 52 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThRenameExchange` | class | 8960 | 32 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThRenameClearLen` | class | 8994 | 8 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThSelectTypeObject` | class | 9040 | 77 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThCtrlMirrorData` | class | 9795 | 36 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThDynamicsCtrl` | class | 9833 | 156 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThConnDynNode` | class | 9991 | 44 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThIKElasticity` | class | 10037 | 393 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThTwoListSequential` | class | 10608 | 80 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThLimitInformation` | class | 10690 | 11 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_ctrl |
| `ThDefSoftCtrl` | class | 10703 | 62 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThSelectWeightVtx` | class | 10863 | 44 | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 100% | core_skin | core_skin |
| `ThTwoListTools` | class | 10909 | 112 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThTwoObjWeightBlend` | class | 11532 | 169 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThAffectSystemList` | class | 11703 | 141 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThMoveSkinWeight` | class | 12503 | 100 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThHair` | class | 12605 | 125 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThObjOffsetObjs` | class | 12732 | 54 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThWheelRig` | class | 12825 | 108 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `ThRandSelect` | class | 13051 | 15 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 100% | core_deform | core_deform |
| `ThSelectPointIndex` | class | 13163 | 16 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 100% | core_naming | core_naming |
| `ThTwoObjCtrl` | class | 13181 | 77 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_rig |
| `thCreateVlScaleClusterF` | func | 13701 | 115 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_base |
| `ThAimCtrl` | class | 13818 | 194 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `ThAnimKeyChangeType` | class | 14240 | 96 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 100% | core_ctrl | core_base |
| `ThDistanceSoftLocator` | class | 14389 | 192 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `ThCurveCreateJoint` | class | 14583 | 67 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 100% | core_rig | core_base |
| `thUnlockDefaultNodesF` | func | 697 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSwapPositionsF` | func | 707 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thCopyAndConnectAttributesF` | func | 715 | 59 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetSoftSelectWeightDataF` | func | 776 | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thSortByHierarchyF` | func | 793 | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thGetFullNamespaceF` | func | 830 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSetRendAttr` | func | 838 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thPrintUserScriptNodesF` | func | 859 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thFlattenModelToUvF` | func | 864 | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thClearCgAbBlastPanelOptChangeCallbackF` | func | 901 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `copyCurveShapeF` | func | 911 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thSelectSkinVtxF` | func | 940 | 31 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetSelectedAnimLayerF` | func | 973 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thCreateProximityWrapF` | func | 987 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thInteractivePlaybackF` | func | 1002 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetObjAnimRangeF__old` | func | 1010 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetObjAnimRangeF` | func | 1037 | 52 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thListToMelF` | func | 1091 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thGetVtxDataF` | func | 1112 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thAttributeExistsF` | func | 1127 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thAssignNSolverF` | func | 1131 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thReAnimAttrAppF` | func | 1153 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thAdsorptionAndConstrainF` | func | 1188 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thDuplicateWithoutChildrenF` | func | 1202 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thFaceToCamF` | func | 1258 | 34 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thPivotToWorldF` | func | 1294 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thPrintUseNucleusF` | func | 1300 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thDeleteNotNucleusF` | func | 1315 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thFilterNameListF` | func | 1334 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thGetPolyUvPosF` | func | 1348 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thFilterTransformMoveF` | func | 1367 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thAverageDataF` | func | 1398 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thScaleValueRangeF` | func | 1413 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thFindVtxSameF` | func | 1420 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thFindLayerObjF` | func | 1431 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thFindSkinNodeF` | func | 1485 | 24 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thKeyTangentModeF` | func | 1547 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSwitchJointScaleAttrF` | func | 1554 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thResetBindPoseF` | func | 1563 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thFromPythonPrintSelectF` | func | 1571 | 28 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thDeleteRepeatMaterialF` | func | 1615 | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSelectAnimLayerF` | func | 1649 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thVertexCreateLocF` | func | 1662 | 58 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thDisconnectHairNucleusF` | func | 1722 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thCopyAndAlignF` | func | 1783 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thEditPivotF` | func | 1795 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thVtxJointF` | func | 1804 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSetShapeAttrF` | func | 1852 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thDeleteDrivenKeyF` | func | 1906 | 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thSetNoAniF` | func | 2063 | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thDelNamespaceF` | func | 2081 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thDelUnknownF` | func | 2097 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thSoftToClusterF` | func | 2115 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thJointDrawStyleF` | func | 2162 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetMouseCoordinatesF` | func | 2175 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thGetMaterialF` | func | 2199 | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thUseSelMaterialF` | func | 2234 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thRemoveStrNumF` | func | 2412 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thLocatorGrpF` | func | 2428 | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thObjForObjSkinF` | func | 2463 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thDefSineSwirlRigF` | func | 2471 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thReplaceCurveShapeF` | func | 2530 | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `thReverseConnectF` | func | 2550 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thGetSkinJointF` | func | 2566 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thLockHiddenAttrF` | func | 2769 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `ThEditNormals` | class | 2791 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThFreeParent` | class | 2812 | 53 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_orphan |
| `ThMatrixSetPose` | class | 2928 | 42 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThDeformEdit` | class | 2972 | 32 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThAttrTypeConverter` | class | 3006 | 87 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThVlSysSkinDrivenConstraint` | class | 3095 | 71 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThAttrLockManager` | class | 3168 | 46 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_deform |
| `ThSetDeltaMushWeight` | class | 3216 | 39 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThGetObjLayoutVis` | class | 3257 | 128 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThUVComparer` | class | 3425 | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_naming |
| `ThObjectSorter` | class | 3483 | 73 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_naming |
| `ThBlendShapeCleaner` | class | 3558 | 115 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_deform |
| `ThSetToMaterial` | class | 3714 | 69 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_naming |
| `ThSnapVerticesToNearest` | class | 3785 | 75 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThCopyPointNormal` | class | 3862 | 145 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThOffsetConnect` | class | 4009 | 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_naming |
| `ThReSkinAndBs` | class | 4025 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_deform |
| `ThLiveLinkFaceData` | class | 4127 | 225 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_anim |
| `ThSetTestPoseAnim` | class | 4761 | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThResetBlendShape` | class | 5619 | 68 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_anim |
| `ThCreateInBetweenAttr` | class | 5689 | 56 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThConversionMatrix` | class | 6064 | 53 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_naming |
| `ThDefToBlendShape` | class | 6279 | 297 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_orphan |
| `thDefToBlendShapeF` | func | 6578 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `ThJointLayoutGrp` | class | 6583 | 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThMoveSkinWeightToNewJoint` | class | 6598 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_naming |
| `ThSplitAttrData` | class | 6625 | 52 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThDelNoneConGrp` | class | 6679 | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThSelectIsTypeCtrl` | class | 6707 | 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThCreateFaceCtrlData` | class | 6728 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_rig |
| `ThDuplicateObjConGrpWeight` | class | 7045 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThDuplicateWithoutChildrenCon` | class | 7067 | 118 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_rig |
| `ThSwitchSkinAll` | class | 7187 | 27 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThSetListAttrDataToSelect` | class | 7395 | 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThClearChShapeNode` | class | 7417 | 26 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_anim |
| `ThSetHIKAttr` | class | 7445 | 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThBatchReference` | class | 8234 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThSetMeshPoint` | class | 8620 | 49 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_deform |
| `ThPrintSetMatrixData` | class | 8671 | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThPrintSetAttrData` | class | 8706 | 44 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_orphan |
| `ThVertexFollicle` | class | 8752 | 46 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_rig |
| `ThDisconnectConnect` | class | 9450 | 74 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_anim |
| `ThCreateFollowObjsJoint` | class | 12788 | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_rig |
| `ThFindVtxMaxDis` | class | 12935 | 54 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_rig |
| `_thVlScalePointInTriF` | func | 13617 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `_thVlScaleLiveShapeF` | func | 13630 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `_thVlScaleVtxSetsF` | func | 13639 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `_thVlScaleFaceDataF` | func | 13645 | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `_thVlScaleFollicleListF` | func | 13659 | 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `_thVlScaleReorderF` | func | 13678 | 21 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `ThMultipleControl` | class | 14192 | 46 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | internal | core_base |
| `thGetParentMainWindowF` | func | 14656 | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |
| `ThInitUi` | class | 14662 | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | orphan | core_base |

## 4. 假設檢定：耦合是否跟著工具箱走

| 集中度區間 | 符號數 | 佔比 |
|---|---|---|
| <50% | 5 | 4% |
| 50–60% | 10 | 9% |
| 60–80% | 5 | 4% |
| 80–99% | 5 | 4% |
| 100%（只被一個 toolbox 用） | 91 | 78% |

| 分類（方案 A） | 符號數 | 行數 | 定義 |
|---|---|---|---|
| core_skin | 17 | 711 | 選擇集／蒙皮關節／複製權重／平滑權重 |
| core_naming | 18 | 1286 | 改名／鏡射／清單／namespace／權重匯出匯入 |
| core_ctrl | 9 | 957 | 控制器編輯／rotate order／limit／blendShape 控制器／driven key |
| core_rig | 22 | 2376 | IK 彈性／soft、def／aim／序列控制器／臉部嘴型／曲線關節 |
| core_deform | 20 | 1792 | 動態控制器／隨機／blendShape 編輯／wrap／動力學／欄位 |
| core_anim | 15 | 1657 | def→skin／值域限制／時間轉換／對齊 key／ARKIT、LiveLink |
| shared | 15 | 1619 | 被 ≥2 個 toolbox 用但無單一主導（集中度 <60%） |
| internal | 48 | 1831 | toolbox 不用，但被其他 core 符號引用（內部共用） |
| orphan | 70 | 1971 | toolbox 與 core 都沒引用（疑似死碼，只記錄不動） |

判讀：

- **支持的部分**：有引用的 116 個符號裡有 101 個（87%）由單一 toolbox 主導，且 t1–t6 各自的「專屬類別」界線清楚（例：`ThLiveLinkFace` 只被 t6 用 31 次、`ThCreateFaceCtrl` 只被 t4 用 23 次）。
- **推翻的部分**：全部 234 個符號只有 116 個被 toolbox 用到；118 個（50%）在 toolbox 看不到，只能靠 core 內部引用決定，其中 70 個連 core 都沒人引用（死碼候選）。所以「照 toolbox 切」只解得了一半，另一半必須用依賴圖收拾。

## 5. 建議切法

共同原則：

1. **只切 Class 段**（116 類、跨距 10585 行）；頂層函數（108 個）與 `ThLanguage`／`ThUiConfig` 留 `core_base`，依賴方向固定為 feature → base，盡量單向。
2. 每個 feature 模組表頭 `from .core_base import *`；`core/__init__.py` 照現行 re-export，外部 `from rig import *` 與 `dir(rig)` 不變。
3. orphan 不搬不刪，留在原檔並在本文件列出，日後另開單。

### 方案 A：純 toolbox 主導（基線，用來顯示風險）

| 模組 | 符號 | 行 |
|---|---|---|
| `core_skin` | 17 | 711 |
| `core_naming` | 18 | 1286 |
| `core_ctrl` | 9 | 957 |
| `core_rig` | 22 | 2376 |
| `core_deform` | 20 | 1792 |
| `core_anim` | 15 | 1657 |
| `shared` | 15 | 1619 |
| `internal` | 48 | 1831 |
| `orphan` | 70 | 1971 |

雙向依賴 **15 對**：`core_anim`↔`core_deform`、`core_anim`↔`core_naming`、`core_anim`↔`internal`、`core_anim`↔`shared`、`core_ctrl`↔`core_deform`、`core_ctrl`↔`core_naming`、`core_ctrl`↔`internal`、`core_ctrl`↔`shared`、`core_deform`↔`core_naming`、`core_naming`↔`core_skin`、`core_naming`↔`shared`、`core_rig`↔`core_skin`、`core_rig`↔`internal`、`core_skin`↔`shared`、`internal`↔`shared`

### 方案 B：依賴收斂（建議）

做法：先取集中度 ≥60% 的類別定案；其餘 Class 段類別按 `2×toolbox 次數＋對該模組的雙向 core 引用` 迭代歸屬 4 輪；仍無關係者留原位（`core_orphan`）。

| 模組 | 符號（含函數） | 行（含函數） | Class 段類別 | Class 段行 |
|---|---|---|---|---|
| `core_skin` | 15 | 930 | 15 | 930 |
| `core_naming` | 18 | 1490 | 18 | 1490 |
| `core_ctrl` | 3 | 378 | 3 | 378 |
| `core_rig` | 20 | 2322 | 20 | 2322 |
| `core_deform` | 18 | 2025 | 18 | 2025 |
| `core_anim` | 18 | 2101 | 18 | 2101 |
| `core_base` | 118 | 3615 | 0 | 0 |
| `core_orphan` | 24 | 1339 | 24 | 1339 |

Class 段歸屬清單（`core_orphan` 者留在 core 不動）：

**`core_skin`**（15 類、930 行）：`ThSimplifyPolyDoSkin`、`ThCoordinateCreateMeshLocal`、`ThModifyJointQuantity`、`ThCoordinateCreateMesh`、`ThCreateChPoly`、`ThEditSkinWeightSmooth`、`ThJointAxialToWorld`、`ThTransformDisplay`、`ThSelectTypeObject`、`ThSoftToSkin`、`ThReconstructionParentOld`、`ThReconstructionParent`、`ThSelectWeightVtx`、`ThLockJointWeight`、`ThCopySkinAndWeight`

**`core_naming`**（18 類、1490 行）：`ThUVComparer`、`ThObjectSorter`、`ThSelectCustomizeObj`、`ThSetToMaterial`、`ThOffsetConnect`、`ThConversionMatrix`、`ThMoveSkinWeightToNewJoint`、`ThMirrorScaleData`、`ThRenameExchange`、`ThRenameClearLen`、`ThCopyWeightApi`、`ThCtrlMirrorData`、`ThTwoListTools`、`ThTwoObjWeightBlend`、`ThMoveSkinWeightOm2`、`ThMoveSkinWeight`、`ThSelectPointIndex`、`ThRemoveDuplicateNames`

**`core_ctrl`**（3 類、378 行）：`ThBsToSkinWeight`、`ThLimitInformation`、`ThDrivenKeySystem`

**`core_rig`**（20 類、2322 行）：`ThCreateFaceCtrlData`、`ThCreateFaceCtrl`、`ThImportFaceUiCtrl`、`ThFaceRigEyeildFollow`、`ThDuplicateWithoutChildrenCon`、`ThVertexFollicle`、`ThIKElasticity`、`ThReelRig`、`ThTwoListSequential`、`ThDefSoftCtrl`、`ThAdsorptionObj`、`ThRigMouth`、`ThHair`、`ThObjOffsetObjs`、`ThCreateFollowObjsJoint`、`ThWheelRig`、`ThFindVtxMaxDis`、`ThEditCvShape`、`ThTwoObjCtrl`、`ThVtxLocator`

**`core_deform`**（18 類、2025 行）：`ThAttrLockManager`、`ThBlendShapeCleaner`、`ThReSkinAndBs`、`ThSmoothAnimCv`、`ThBackMocapRotate`、`ThPtInpObjChangeEx`、`ThEditBlendShape`、`ThEditBlendShapeWrap`、`ThSplitMeshPlane`、`ThShootAttrAnim`、`ThSetMeshPoint`、`ThSkinSplitBlendShape`、`ThDynamicsCtrl`、`ThConnDynNode`、`ThExtrudeJoint`、`ThAffectSystemList`、`ThAffectSystem`、`ThRandSelect`

**`core_anim`**（18 類、2101 行）：`ThTexturePathSwitcher`、`ThObjAverager`、`ThLiveLinkFaceData`、`ThLiveLinkFace`、`ThEditArkit`、`ThEditArkitAnimation`、`ThArkitCustomFace`、`ThSmoothIkAnim`、`ThModifyPivotBoundingBox`、`ThResetBlendShape`、`ThGrpSaveData`、`ThEditSelectJointSkinWeight`、`ThLoopValueRangeLimit`、`ThDefToSkin`、`ThClearChShapeNode`、`ThFrameToTime`、`ThDisconnectConnect`、`ThRigCreateCtrl`

**`core_orphan`**（24 類、1339 行）：`ThEditNormals`、`ThFreeParent`、`ThMatrixSetPose`、`ThDeformEdit`、`ThAttrTypeConverter`、`ThVlSysSkinDrivenConstraint`、`ThSetDeltaMushWeight`、`ThGetObjLayoutVis`、`ThSnapVerticesToNearest`、`ThCopyPointNormal`、`ThSetTestPoseAnim`、`ThCreateInBetweenAttr`、`ThDefToBlendShape`、`ThJointLayoutGrp`、`ThSplitAttrData`、`ThDelNoneConGrp`、`ThSelectIsTypeCtrl`、`ThDuplicateObjConGrpWeight`、`ThSwitchSkinAll`、`ThSetListAttrDataToSelect`、`ThSetHIKAttr`、`ThBatchReference`、`ThPrintSetMatrixData`、`ThPrintSetAttrData`

> **2026-11-09 更正（祕書實測）**：本節的「孤兒」只代表**沒有任何 toolbox 元件直接引用**（模組層 `Name`／`Attribute` 引用為 0），**不代表死碼**。
> 這 24 類（含 `ThEditNormals`、`ThFreeParent`、`ThGetObjLayoutVis`、`ThDefToBlendShape` 這 4 個在 `core.py` 內仍有 1–4 次模組層引用者）是透過 **UI 選單的指令字串**呼叫的：`rig/ui/toolboxes_1.py:206-211` 逐一為 `funcList` 的項目建立按鈕，點擊時 `eval(button[1])`，指令字串就寫著 `ThBatchReference()`、`ThSwitchSkinAll("envelope")`、`ThMatrixSetPose.setF()` 等。
> 逐類對應（檔案:行）：`ThMatrixSetPose` toolboxes_1:1363/1366、`ThDeformEdit` toolboxes_3:266/268、`ThAttrTypeConverter` toolboxes_3:262/264、`ThVlSysSkinDrivenConstraint` toolboxes_6:2478–2490、`ThSetDeltaMushWeight` toolboxes_1:1369/1372、`ThSnapVerticesToNearest` toolboxes_1:356、`ThCopyPointNormal` toolboxes_1:359、`ThSetTestPoseAnim` toolboxes_1:1360、`ThCreateInBetweenAttr` toolboxes_3:253/255、`ThJointLayoutGrp` toolboxes_1:1358、`ThSplitAttrData` toolboxes_3:249/251、`ThDelNoneConGrp` toolboxes_3:216、`ThSelectIsTypeCtrl` toolboxes_1:283、`ThDuplicateObjConGrpWeight` toolboxes_3:247、`ThSwitchSkinAll` toolboxes_1:1329/1331、`ThSetListAttrDataToSelect` toolboxes_3:208、`ThSetHIKAttr` toolboxes_5:1142、`ThBatchReference` toolboxes_1:327、`ThPrintSetMatrixData` toolboxes_1:301、`ThPrintSetAttrData` toolboxes_1:303–307。
> 另外 4 個（`ThEditNormals`、`ThFreeParent`、`ThGetObjLayoutVis`、`ThDefToBlendShape`）由 `removed_tool.py`／`dd.py`／`core.py` 的模組層程式碼直接呼叫（19＋53＋128＋297＝497 行）。合計 842＋497＝**1,339 行**，與本節數字一致。
> **結論：不得以「孤兒」為由批次刪除；刪任何一類都會移除對應的 UI 按鈕或匯出功能。**

函數層的代價（誠實揭露）：有 **9 個頂層函數**引用 Class 段的類別，共 10 次；這些函數留在 `core_base`，會形成 base→feature 的單向邊，需要在函式內 import 或把少數函數跟著類別搬。

## 6. 跨模組循環依賴

判定方式：符號按方案 B 分群後，掃 core 內部 `Name.Load` 建 group→group 邊；A→B 與 B→A 同時存在即算循環。

共 **9 對**（其中 feature 之間 6 對、涉及 `core_base` 3 對）：

| 模組 A | 模組 B | A→B | B→A | 樣本邊（A→B） | 樣本邊（B→A） |
|---|---|---|---|---|---|
| core_anim | core_deform | 7 | 11 | `ThArkitCustomFace->ThEditBlendShape`, `ThArkitCustomFace->ThSetMeshPoint` | `ThBlendShapeCleaner->ThDisconnectConnect`, `ThReSkinAndBs->ThDefToSkin` |
| core_anim | core_naming | 11 | 4 | `ThSmoothIkAnim->ThConversionMatrix`, `ThEditSelectJointSkinWeight->ThMoveSkinWeightOm2` | `ThMirrorScaleData->ThGrpSaveData`, `ThCopyWeightApi->ThClearChShapeNode` |
| core_anim | core_rig | 2 | 1 | `ThSmoothIkAnim->ThAdsorptionObj` | `ThIKElasticity->ThDefToSkin` |
| core_anim | core_skin | 3 | 7 | `ThEditSelectJointSkinWeight->ThCopySkinAndWeight`, `ThDefToSkin->ThReconstructionParent` | `ThSimplifyPolyDoSkin->ThClearChShapeNode`, `ThReconstructionParentOld->ThGrpSaveData` |
| core_base | core_naming | 1 | 33 | `thClearStrF->ThRemoveDuplicateNames` | `ThSelectCustomizeObj->thFilterNameListF`, `ThSelectCustomizeObj->ThLanguage` |
| core_base | core_orphan | 2 | 11 | `thGrpParentF->ThFreeParent`, `thDefToBlendShapeF->ThDefToBlendShape` | `ThMatrixSetPose->thSortByHierarchyF`, `ThDeformEdit->thTypeF` |
| core_base | core_rig | 13 | 58 | `thVertexCreateLocF->ThAdsorptionObj`, `thCopyAndAlignF->ThAdsorptionObj` | `ThCreateFaceCtrl->ThCtrlToObject`, `ThImportFaceUiCtrl->thAdsorptionAndConstrainF` |
| core_deform | core_naming | 5 | 2 | `ThEditBlendShape->ThCopyWeightApi`, `ThSplitMeshPlane->ThCopyWeightApi` | `ThTwoListTools->ThEditBlendShape`, `ThTwoListTools->ThSetMeshPoint` |
| core_naming | core_skin | 2 | 4 | `ThTwoObjWeightBlend->ThLockJointWeight`, `ThTwoObjWeightBlend->ThCopySkinAndWeight` | `ThSimplifyPolyDoSkin->ThCopyWeightApi`, `ThSoftToSkin->ThCopyWeightApi` |

單向依賴 11 條（切檔時的 import 順序依據）：

| 來源 | 目標 | 次數 |
|---|---|---|
| core_deform | core_base | 52 |
| core_anim | core_base | 34 |
| core_skin | core_base | 28 |
| core_ctrl | core_base | 8 |
| core_rig | core_skin | 3 |
| core_deform | core_rig | 3 |
| core_ctrl | core_naming | 2 |
| core_naming | core_rig | 2 |
| core_ctrl | core_rig | 1 |
| core_ctrl | core_anim | 1 |
| core_ctrl | core_deform | 1 |

## 7. 階段 2 估時（實測修正）

| 工作項 | 依據 | 人日 |
|---|---|---|
| 搬移 92 類／9246 行（AST 逐字驗證、py_compile） | 階段 1 同流程，假設 7,000 行／人日 | 1.32 |
| 解 feature 級循環 6 對（改歸屬或函式內 import，每對重跑驗證） | §6 實測 | 1.50 |
| C 級驗收（dir() 零差異、AST 逐字、L3 12 張截圖人眼核） | 階段 1 同一門檻 | 0.50 |
| **合計** |  | **3.32 人日＝26.6 人時** |

**±30%：18.6–34.5 人時（2.32–4.32 人日）。** 對照 ROADMAP 原估「2–3 天」：偏高，主因是 6 對 feature 循環與 92 類搬移。

假設（估時必要，已含在 ±30% 內）：

- 搬移速度比照階段 1：逐字搬、AST 比對、py_compile，9246 行約 1.3 人日。
- 每對 feature 循環 2 人時（改歸屬或函式內 import＋重跑驗證）。
- C 級驗收 4 人時（12 張 L3 截圖＋人眼核）。
- 留原位的 24 類（1339 行）不在本估時內，等 C 級行為測試判死活後另議。
