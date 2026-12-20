# -*- coding:utf-8 -*-
"""rig naming：ThUVComparer／ThObjectSorter／ThSelectCustomizeObj／ThSetToMaterial／ThOffsetConnect／ThConversionMatrix／ThMoveSkinWeightToNewJoint／ThMirrorScaleData／ThRenameExchange／ThRenameClearLen／ThCopyWeightApi／ThCtrlMirrorData／ThTwoListTools／ThTwoObjWeightBlend／ThMoveSkinWeightOm2／ThMoveSkinWeight／ThSelectPointIndex／ThRemoveDuplicateNames（階段 2 批次搬移，原文逐位元搬入）。"""
import ast as _ast

from .core import *  # noqa: F401,F403
from ..thSkinWeightFile import (
    expandWeightsToInfluencesF as _expandWeightsToInfluencesF,
    loadWeightFileF as _loadWeightFileF,
    rewriteWeightNamesF as _rewriteWeightNamesF,
    saveWeightFileF as _saveWeightFileF,
    validateSkinWeightDataF as _validateSkinWeightDataF,
    weightsNeedNormalizationF as _weightsNeedNormalizationF,
)


class ThUVComparer:
    def __init__(self, meshNameList):
        """初始化，儲存多個 Mesh 名稱"""
        self.meshNameList = meshNameList

    def getUVsF(self, meshName):
        """取得單一 Mesh 的 UV 資訊（依照面頂點順序）"""
        sel = om2.MSelectionList()
        sel.add(meshName)
        dagPath = sel.getDagPath(0)
        mfnMesh = om2.MFnMesh(dagPath)
        uArray, vArray = mfnMesh.getUVs()
        uvCounts, uvIds = mfnMesh.getAssignedUVs()
        uvPerVertex = []
        # 逐面取得每個頂點對應的 UV
        for faceId in range(mfnMesh.numPolygons):
            verts = mfnMesh.getPolygonVertices(faceId)
            for localVertId in range(len(verts)):
                uvIndex = mfnMesh.getPolygonUVid(faceId, localVertId)
                uv = (round(uArray[uvIndex], 6), round(vArray[uvIndex], 6))
                uvPerVertex.append(uv)
        return uvPerVertex

    def comparePairF(self, meshA, meshB):
        """比較兩個單一 Mesh 的 UV 是否一致"""
        uvsA = self.getUVsF(meshA)
        uvsB = self.getUVsF(meshB)
        if len(uvsA) != len(uvsB):
            print(f"{tr('rig.core_naming.message.uv_count_mismatch')}{meshA} vs {meshB}")
            return False
        for i, (uv1, uv2) in enumerate(zip(uvsA, uvsB)):
            if uv1 != uv2:
                print(f"{tr('rig.core_naming.message.no')}{i}{tr('rig.core_naming.message.uv_mismatch')}{meshA} vs {meshB} → {uv1} vs {uv2}")
                return False
        print(f"{tr('rig.core_naming.message.uv_matches_completely')}{meshA} vs {meshB}")
        return True

    def compareMeshListsF(self, otherMeshList):
        """逐一比較兩個 Mesh 列表的 UV"""
        errorList = []
        if len(self.meshNameList) != len(otherMeshList):
            print(tr('rig.core_naming.message.mesh_list_lengths_do_not_match'))
            return False
        allMatch = True
        for meshA, meshB in zip(self.meshNameList, otherMeshList):
            result = self.comparePairF(meshA, meshB)
            if not result:
                errorList.append(meshB)
                allMatch = False
        if allMatch:
            cmds.select(cl=True)
            print(tr('rig.core_naming.message.all_mesh_uvs_match_completely'))
        else:
            cmds.select(errorList, r=True)
            print(tr('rig.core_naming.message.some_mesh_uvs_do_not_match'))
        return allMatch


class ThObjectSorter:
    """
    一個用於根據參考物件順序來重新排序另一組物件的工具類。
    """

    def __init__(self, referenceList, targetList, tolerance=0.01):
        """
        初始化排序器，並獲取物件座標。
        """
        self.referenceList = referenceList
        self.targetList = targetList
        self.tolerance = tolerance
        # 取得物件的世界座標
        self.referencePositions = {obj: self.getWorldPositionF(obj) for obj in referenceList}
        self.targetPositions = {obj: self.getWorldPositionF(obj) for obj in targetList}

    def getWorldPositionF(self, obj):
        """獲取物件的世界座標"""
        return cmds.xform(obj, query=True, worldSpace=True, rotatePivot=True)

    def calculateDistanceF(self, posA, posB):
        """計算兩個座標點之間的尤拉距離平方（省去開根號提高效能）"""
        return sum((a - b) ** 2 for a, b in zip(posA, posB))

    def findClosestMatchF(self, referencePos, currentTargetPool):
        """在剩餘的目標池中找到距離最近且在誤差範圍內的物件"""
        bestMatch = None
        minDistance = self.tolerance ** 2
        #
        for obj, pos in currentTargetPool.items():
            dist = self.calculateDistanceF(referencePos, pos)
            if dist <= minDistance:
                minDistance = dist
                bestMatch = obj
        #
        return bestMatch

    def sortObjectsF(self):
        """根據 referenceList 的順序來重新排序 targetList"""
        sortedTargetList = []
        # 建立一個動態的目標池複本，避免重複匹配
        tempTargetPool = self.targetPositions.copy()
        #
        for refObj in self.referenceList:
            refPos = self.referencePositions[refObj]
            matchedObj = self.findClosestMatchF(refPos, tempTargetPool)
            #
            if matchedObj:
                sortedTargetList.append(matchedObj)
                # 找到後立即從池中移除，確保一對一對應
                del tempTargetPool[matchedObj]
            else:
                # 若找不到，則放入 None 以保持列表長度一致，並打印詳細警告
                sortedTargetList.append(None)
                print(f"{tr('rig.core_naming.message.warning_cannot_find_matching')}{refObj}{tr('rig.core_naming.message.object_position')}{refPos}")
        #
        return sortedTargetList

    def applySelectionF(self):
        """執行排序並選取排序後的物件"""
        sortedTargetList = self.sortObjectsF()
        # 過濾掉 None 值的物件以便執行選取
        validList = [obj for obj in sortedTargetList if obj is not None]
        #
        if validList:
            cmds.select(validList, replace=True)
        #
        if len(validList) != len(self.referenceList):
            print(f"{tr('rig.core_naming.message.sorting_done_but_count_mismatch_expected')}{len(self.referenceList)}{tr('rig.core_naming.message.actual')}{len(validList)}")
        else:
            print(tr('rig.core_naming.message.sorting_done_object_counts_match_complet'))
        #
        return sortedTargetList


class ThSelectCustomizeObj:

    @staticmethod
    def filterApplyF(list_, str_, yesNo, isSelect=True):
        """篩選"""
        if not str_:
            return
        selectList = list_
        if not selectList:
            return
        newList = thFilterNameListF(selectList, str_, yesNo)
        if isSelect:
            cmds.select(newList, r=True)
        return newList

    @staticmethod
    def modifyStrF(list_, clearStr='', addStartText='', addEndStr='', repList=None, isSelect=True):
        newList = list_
        if clearStr:
            newList = [x.replace(clearStr, '') for x in newList]
        if addStartText or addEndStr:
            newList = [f'{addStartText}{x}{addEndStr}' for x in newList]
        if repList:
            newList = [x.replace(repList[0], repList[1]) for x in newList]
        #
        if isSelect:
            selectList = []
            noList = []
            for n in newList:
                if cmds.objExists(n):
                    selectList.append(n)
                else:
                    noList.append(n)
            cmds.select(selectList, r=True)
            if noList:
                cmds.warning(tr('rig.core_naming.th_select_customize_obj.not_found_format', p0=', '.join(noList)))
        return newList


class ThSetToMaterial:
    def __init__(self, inpList, outList):
        self.inpList = inpList
        self.outList = outList
        self.data = {}
        # 獲取物件與材質對應數據
        self.getMatDataF()
        cmds.select(cl=True)

    def setF(self):
        errorList = []
        for _inp, _out in zip(self.inpList, self.outList):
            inpFaceCount = cmds.polyEvaluate(_inp, face=True)
            outFaceCount = cmds.polyEvaluate(_out, face=True)
            if inpFaceCount != outFaceCount:
                errorList.append(_out)
                continue
            for _mat, _face in self.data[_inp].items():
                sgNode = self.getShadingEngineF(_mat)
                if sgNode:
                    faceList = [f'{_out}.f{x}' for x in _face]
                    cmds.sets(faceList, e=True, fe=sgNode)
        if errorList:
            cmds.select(errorList, r=True)
            print(f'error objs: {errorList}')

    def getMatDataF(self):
        """獲取物件與材質對應數據"""
        for _inp in self.inpList:
            matList = thGetMaterialF([_inp])
            for _mat in matList:
                objList = self.getFacesByMaterialF(_mat)
                if not objList:
                    continue
                for item in objList:
                    if '.f' in item:
                        self.addFaceToDataF(item, _mat)
                    else:
                        self.addAllFacesToDataF(item, _mat)

    def getShadingEngineF(self, material):
        """獲取材質的 shading engine"""
        connections = cmds.listConnections(material, type='shadingEngine')
        return connections[0] if connections else None

    def getFacesByMaterialF(self, material):
        """獲取材質對應的面"""
        cmds.hyperShade(objects=material)
        return cmds.ls(sl=True)

    def addFaceToDataF(self, faceItem, material):
        """添加單個面的數據"""
        objName, faceRange = faceItem.split('.f')
        if objName in self.inpList:
            if objName not in self.data:
                self.data[objName] = {}
            if material not in self.data[objName]:
                self.data[objName][material] = []
            self.data[objName][material].append(faceRange)

    def addAllFacesToDataF(self, objName, material):
        """添加所有面的數據"""
        transform = cmds.listRelatives(objName, parent=True)[0]
        if transform in self.inpList:
            faceCount = cmds.polyEvaluate(transform, face=True)
            faces = ['[0:{}]'.format(faceCount - 1)]
            if transform not in self.data:
                self.data[transform] = {}
            self.data[transform][material] = faces


class ThOffsetConnect:
    def __init__(self, inpList, outList, attrList=['tx', 'ty', 'tz'], mode='inp'):
        ex = ''
        if mode == 'inp':
            for inp_, out_ in zip(inpList, outList):
                for attr in attrList:
                    value = cmds.getAttr('{}.{}'.format(out_, attr))
                    ex += '{0}.{1} = {2}.{1} + {3};\n'.format(out_, attr, inp_, value)
        else:
            for inp_, out_ in zip(inpList, outList):
                for attr in attrList:
                    value = cmds.getAttr('{}.{}'.format(inp_, attr))
                    ex += '{0}.{1} = {2}.{1} - {3};\n'.format(out_, attr, inp_, value)
        self.exNode = cmds.expression(n='ThOffsetConnect_EX#', s=ex)


class ThConversionMatrix:
    """列表與矩陣轉換"""

    @staticmethod
    def reshapeListToRowsF(list_, len_):
        """
        依固定長度轉為 row 矩陣
        [1,2,3,4,5,6] + len_=3 → [[1,2,3], [4,5,6]]
        """
        list0 = []
        list1 = []
        for i, n in enumerate(list_, 1):
            list1.append(n)
            if i % len_ == 0:
                list0.append(list1)
                list1 = []
        return list0

    @staticmethod
    def reshapeListToColumnsF(list_, horizontal):
        """
        依 column 數轉為 column 矩陣
        list_[i::horizontal]
        """
        rusList_ = []
        for i in range(horizontal):
            rusList_.append(list_[i::horizontal])
        return rusList_

    @staticmethod
    def flattenListF(list_):
        """
        攤平成一維 list
        [[1,2],[3,4]] → [1,2,3,4]
        """
        rusList = [nn for n in list_ for nn in n]
        return rusList

    @staticmethod
    def transposeMatrixF(list_):
        """
        矩陣行列轉置
        [[1,2,3],[4,5,6]] → [[1,4],[2,5],[3,6]]
        """
        rusList0 = []
        vertical = len(list_)
        horizontal = len(list_[0])
        for i in range(horizontal):
            rusList1 = []
            for ii in range(vertical):
                rusList1.append(list_[ii][i])
            rusList0.append(rusList1)
        return rusList0


class ThMoveSkinWeightToNewJoint:
    """移動權重到新骨骼"""

    def __init__(self, jointList):
        self.jointList = jointList
        self.newJointList = []
        #
        for j in self.jointList:
            # 獲取 skin mesh
            skinMeshList = thFindJointConnectMeshF([j])
            if not skinMeshList:
                continue
            # 創建 joint
            cmds.select(cl=True)
            newJoint = cmds.joint(n='in_{}_#'.format(j))
            self.newJointList.append(newJoint)
            # 對位
            ThAdsorptionObj([newJoint], j, 'tr')
            cmds.parent(newJoint, j)
            cmds.makeIdentity(newJoint, apply=True, t=True, r=True, s=True, n=False, pn=True)
            # 轉移權重
            msw = ThMoveSkinWeightOm2(
                objs=skinMeshList, oldJointList=[j], newJointList=[newJoint], opacity=1,
                ifRemoveInfluence=True)
        cmds.select(self.newJointList, r=True)


class ThMirrorScaleData:
    _allAttrList = ["tx", "ty", "tz", "rx", "ry", "rz", "sx", "sy", "sz"]
    _axes = ("x", "y", "z")

    def __init__(
        self,
        list1=None,
        list2=None,
        axial="x",
        setAttrList=("tx", "ty", "tz", "rx", "ry", "rz"),
        transferData=True,
        systemName="ThMirrorData__data",
    ):
        """鏡橡數值"""
        self.list1 = list1 or []
        self.list2 = list2 or []
        self.axial = axial
        self.setAttrList = setAttrList
        self.transferData = transferData
        self.systemName = systemName
        #
        self.data = {}
        self.getLocList = {False: [], True: []}
        self.setLocList = {False: [], True: []}
        self.commonList = []
        #
        if cmds.objExists(self.systemName):
            self.data = self.loadNotesF(self.systemName)
            if self.data:
                self._syncFromDataF()
        else:
            if self.list1 or self.list2:
                self._checkListF()
                self.commonList = list(set(self.list2) & set(self.list1))  # 篩選相同物件
                ThGrpSaveData(self.systemName)  # 創建群組
                self._syncToDataF()
                self._createLocF(False)  # 創建定位器
                self._createLocF(True)  # 創建定位器
                self.saveNotesF(self.systemName, self.data)  # 存檔

    def _checkListF(self):
        """建立前檢查數量／物件／軸向；不合格丟 ValueError。"""
        if not self.list1 or not self.list2 or len(self.list1) != len(self.list2):
            raise ValueError('列表一與列表二要有相同數量的物件：{} vs {}'
                             .format(len(self.list1), len(self.list2)))
        missing = [n for n in self.list1 + self.list2 if not cmds.objExists(n)]
        if missing:
            raise ValueError('找不到物件：{}'.format(missing))
        self.axisIndexF(self.axial)

    @classmethod
    def axisIndexF(cls, axial):
        """'x'／'y'／'z' → 0／1／2；其他值丟 ValueError（純函式）。"""
        if axial not in cls._axes:
            raise ValueError('軸向只能是 x／y／z，收到 {!r}'.format(axial))
        return cls._axes.index(axial)

    @staticmethod
    def mirrorTransformF(translate, rotate, scale, axial="x"):
        """純函式：回傳軸向鏡像後的 (translate, rotate, scale)。

        位置只把軸向分量取負、旋轉把另外兩個分量取負、scale 不變；這是 locator
        系統在「初始 pose 左右對稱」時算出的值（實測三種軸向皆同）。
        """
        index = ThMirrorScaleData.axisIndexF(axial)
        outT = list(translate)
        outT[index] = -outT[index]
        outR = list(rotate)
        for i in range(len(outR)):
            if i != index:
                outR[i] = -outR[i]
        return outT, outR, list(scale)

    @staticmethod
    def parseNotesF(notes):
        """把 .notes 字串解析成 dict；只接受純 literal，空或壞掉回 {}。"""
        if not notes:
            return {}
        try:
            data = _ast.literal_eval(notes.strip())
        except (ValueError, SyntaxError):
            return {}
        return data if isinstance(data, dict) else {}

    @classmethod
    def loadNotesF(cls, system):
        """讀取 system.notes → dict；節點不存在／格式壞掉都回 {}。"""
        data = readNotesF(system)
        return data if isinstance(data, dict) else {}

    @classmethod
    def saveNotesF(cls, system, data):
        """寫回 system.notes；字串格式與舊版一致（str(dict)）。"""
        writeNotesF(system, data)

    def _syncFromDataF(self):
        """將 self.data 的內容同步回 instance 屬性"""
        self.list1 = self.data.get("list1", [])
        self.list2 = self.data.get("list2", [])
        self.axial = self.data.get("axial", "x")
        self.setAttrList = self.data.get("setAttrList", ())
        self.transferData = self.data.get("transferData", True)
        self.getLocList = self.data.get("getLocList") or {False: [], True: []}
        self.setLocList = self.data.get("setLocList") or {False: [], True: []}
        self.commonList = self.data.get("commonList", [])

    def _syncToDataF(self):
        """將 instance 屬性同步回 self.data"""
        self.data["list1"] = self.list1
        self.data["list2"] = self.list2
        self.data["axial"] = self.axial
        self.data["setAttrList"] = self.setAttrList
        self.data["transferData"] = self.transferData
        self.data["getLocList"] = self.getLocList
        self.data["setLocList"] = self.setLocList
        self.data["commonList"] = self.commonList

    def mirrorF(self, isSwitch=False):
        """執行 mirror"""
        if not self.data:
            return
        # 讀取屬性值
        data = self._getDataF(False)
        if isSwitch:
            data.update(self._getDataF(True))
        # 設置屬性值
        for key, value in data.items():
            try:
                cmds.setAttr(key, value)
            except:
                pass
        # 是否傳遞自訂屬性數據
        if self.transferData:
            self._transferF()

    def _getDataF(self, isSwitch):
        """回傳 {物件.屬性: 值}；有 locator 時以 locator（Maya 約束算出的值）為準。"""
        data = {}
        targets = self.list1 if isSwitch else self.list2
        sources = self.list2 if isSwitch else self.list1
        locList = self.setLocList.get(isSwitch) or []
        for index, obj in enumerate(targets):
            if isSwitch and obj in self.commonList:
                continue
            loc = locList[index] if index < len(locList) else None
            if loc and cmds.objExists(loc):
                for attr in self.setAttrList:
                    data[f"{obj}.{attr}"] = cmds.getAttr(f"{loc}.{attr}")
                continue
            source = sources[index] if index < len(sources) else None
            if not source or not cmds.objExists(source):
                continue
            values = self.mirrorTransformF(
                cmds.getAttr(f"{source}.t")[0],
                cmds.getAttr(f"{source}.r")[0],
                cmds.getAttr(f"{source}.s")[0], self.axial)
            for attr, value in zip(self._allAttrList,
                                   values[0] + values[1] + values[2]):
                if attr in self.setAttrList:
                    data[f"{obj}.{attr}"] = value
        return data

    def _createLocF(self, isSwitch=False):
        """創建左右定位器並建立鏡像連結"""
        if isSwitch:
            list1 = self.list2
            list2 = self.list1
        else:
            list1 = self.list1
            list2 = self.list2
        # 逐一建立每個物件的鏡像定位器與對應關係
        for getObj, setObj in zip(list1, list2):
            # --- 處理參考側 (Reference) 定位器 ---
            getLoc = cmds.duplicate(getObj, n="thMirror_refLoc#", to=True, po=True)[0]
            getLocGrp1 = cmds.group(getLoc, n="thMirror_refLoc_grp#")
            getLocGrp2 = cmds.group(n="thMirror_refLoc_grp#", em=True)
            cmds.parent(getLocGrp1, getLocGrp2)
            cmds.parent(getLocGrp2, self.systemName)
            self.getLocList[isSwitch].append(getLoc)
            # --- 處理目標側 (Object) 定位器 ---
            setLoc = cmds.duplicate(setObj, n="thMirror_obj#", to=True, po=True)[0]
            setLocGrp1 = cmds.group(setLoc, n="thMirror_obj_grp#")
            cmds.parent(setLocGrp1, self.systemName)
            self.setLocList[isSwitch].append(setLoc)
            #
            self._unLockAttrF()
            # --- 執行鏡像翻轉 ---
            if getObj in self.commonList:
                cmds.setAttr(f'{getLocGrp2}.s{self.axial}', 1 if isSwitch else -1)
            else:
                cmds.setAttr(f'{getLocGrp2}.s{self.axial}', -1)
            # --- 建立約束與屬性連接 ---
            # 讓目標側的定位器 (objLoc) 追隨參考側定位器 (refLoc) 的位移與旋轉
            cmds.pointConstraint([getLoc, setLoc], mo=True, w=1)
            cmds.parentConstraint([getLoc, setLoc], mo=True, w=1, st=["x", "y", "z"])
            # 將參考物件的縮放直接連給目標定位器
            cmds.connectAttr(f"{getObj}.s", f"{setLoc}.s")
            # 將參考物件的位移與旋轉直接連給參考定位器 (作為驅動鏡像系統的輸入來源)
            cmds.connectAttr(f"{getObj}.t", f"{getLoc}.t")
            cmds.connectAttr(f"{getObj}.r", f"{getLoc}.r")

    def _unLockAttrF(self):
        allLocList = self.getLocList[False] + self.getLocList[True] + self.setLocList[False] + self.setLocList[True]
        for loc in allLocList:
            for attr in self._allAttrList:
                cmds.setAttr(f'{loc}.{attr}', lock=False, keyable=True, channelBox=True)

    @staticmethod
    def deleteSystemF(systemName="ThMirrorData__data"):
        if cmds.objExists(systemName):
            cmds.delete(systemName)

    def _transferF(self):
        """傳遞自訂屬性的數據"""
        for getObj, setObj in zip(self.list1, self.list2):
            # 讀取自訂屬性
            attrs = cmds.listAttr(getObj, ud=True)
            #
            if not attrs:
                continue
            #
            for attr in attrs:
                try:
                    cmds.setAttr(f"{setObj}.{attr}", cmds.getAttr(f"{getObj}.{attr}"))
                except:
                    pass

    @staticmethod
    def directSwapAttrF(
        leftList,
        rightList,
        attrList=("tx", "ty", "tz", "rx", "ry", "rz"),
        transferData=True,
    ):
        """直接交換兩組控制器的屬性數值（不使用定位器）。
        先將兩邊數值全部讀取完畢後，再統一交換寫入，
        避免先寫入一邊後影響另一邊的讀取結果。

        :param leftList:      list  左側物件名稱列表
        :param rightList:     list  右側物件名稱列表（順序須與 leftList 對應）
        :param attrList:      tuple/list  要交換的屬性列表
        :param transferData:  bool  是否同時交換 user-defined 自訂屬性
        """
        # ── Step 1：先讀取兩邊所有數值 ──────────────────────────────────
        leftData = {}
        rightData = {}
        for leftObj, rightObj in zip(leftList, rightList):
            leftData[leftObj] = {}
            rightData[rightObj] = {}
            for attr in attrList:
                try:
                    leftData[leftObj][attr] = cmds.getAttr(f"{leftObj}.{attr}")
                except:
                    leftData[leftObj][attr] = None
                try:
                    rightData[rightObj][attr] = cmds.getAttr(f"{rightObj}.{attr}")
                except:
                    rightData[rightObj][attr] = None
        # ── Step 2：統一交換寫入 ────────────────────────────────────────
        for leftObj, rightObj in zip(leftList, rightList):
            for attr in attrList:
                if rightData[rightObj][attr] is not None:
                    try:
                        cmds.setAttr(f"{leftObj}.{attr}", rightData[rightObj][attr])
                    except:
                        pass
                if leftData[leftObj][attr] is not None:
                    try:
                        cmds.setAttr(f"{rightObj}.{attr}", leftData[leftObj][attr])
                    except:
                        pass
        # ── Step 3：交換 user-defined 自訂屬性 ─────────────────────────
        if transferData:
            for leftObj, rightObj in zip(leftList, rightList):
                leftUdAttrs = cmds.listAttr(leftObj, ud=True) or []
                rightUdAttrs = cmds.listAttr(rightObj, ud=True) or []
                # 收集
                leftUdData = {}
                rightUdData = {}
                for attr in leftUdAttrs:
                    try:
                        leftUdData[attr] = cmds.getAttr(f"{leftObj}.{attr}")
                    except:
                        pass
                for attr in rightUdAttrs:
                    try:
                        rightUdData[attr] = cmds.getAttr(f"{rightObj}.{attr}")
                    except:
                        pass
                # 寫入
                for attr, value in rightUdData.items():
                    try:
                        cmds.setAttr(f"{leftObj}.{attr}", value)
                    except:
                        pass
                for attr, value in leftUdData.items():
                    try:
                        cmds.setAttr(f"{rightObj}.{attr}", value)
                    except:
                        pass


class ThRenameExchange:
    """交換名稱"""

    def __init__(self, listA, listB):
        """
        將兩個物件清單的名稱交換，若 listB 中某元素為 None 則跳過該項
        :param listA: 第一組物件清單
        :param listB: 第二組物件清單（允許包含 None）
        """
        if len(listA) != len(listB):
            cmds.error(tr('rig.core_naming.message.the_two_object_groups_have_different_cou'))

        tempNames = []

        # 步驟 1：listA 中物件先改暫名（若對應 B 為 None 則不處理）
        for i, (objA, objB) in enumerate(zip(listA, listB)):
            if objB is None:
                tempNames.append(None)
                continue
            tempName = f"__temp_swap_{i}__"
            newTemp = cmds.rename(objA, tempName)
            tempNames.append(newTemp)
        # 步驟 2：將 listB 改成原本 listA 的名稱（跳過 None）
        for objB, oldNameA in zip(listB, listA):
            if objB is None:
                continue
            cmds.rename(
                objB, ThRemoveDuplicateNames.leafNameF(oldNameA))
        # 步驟 3：將暫名改為 listB 的原名（跳過 None）
        for temp, oldNameB in zip(tempNames, listB):
            if temp is None or oldNameB is None:
                continue
            cmds.rename(
                temp, ThRemoveDuplicateNames.leafNameF(oldNameB))


class ThRenameClearLen:
    """清除長度"""

    def __init__(self, list_, dir):
        for n in list_:
            cmds.rename(
                n, ThRenameClearLen.clearLenNameF(n, dir))

    @staticmethod
    def clearLenNameF(name, length):
        """依長度裁切短名：正數去頭、負數去尾（維持原本 eval 切片語意）。"""
        leaf = ThRemoveDuplicateNames.leafNameF(name)
        if length > 0:
            return leaf[length:]
        return leaf[:length]


class ThCopyWeightApi:
    skinNode = None
    mesh = None
    data = None
    dataDict = None

    def copyNameWeightF(self, refMesh, mesh, doRound=10):
        """仿 copy weight name 模式.
        mesh 的 skin 必須包含 refMesh skin 有的 joint"""
        # 獲取權重
        self.getWeightDataF(refMesh)
        refData = copy.deepcopy(self.data)
        refDataDict = copy.deepcopy(self.dataDict)
        self.getWeightDataF(mesh)
        for n in self.data[0]:
            if not n in refData[0]:
                cmds.error(
                    tr('rig.core_naming.th_copy_weight_api.the_skin_of_the_mesh_must_contain_joints_that_th'))
                return -1
        # 獲取座標
        refVtxData = thGetVtxDataF(refMesh, doRound)
        vtxData = thGetVtxDataF(mesh, doRound)
        # 獲取相對ID
        vtxIdData = []
        try:
            for n in vtxData:
                vtxIdData.append(refVtxData.index(n))
        except:
            cmds.error(tr('rig.core_naming.th_copy_weight_api.the_corresponding_coordinates_could_not_be_found'))
            return -1
        # 轉換權重
        reIdF = lambda x: [x[i] for i in vtxIdData]
        self.dataDict = {k: reIdF(refDataDict[k]) for k in list(self.dataDict.keys())}
        # 轉為列表
        self._toListF()
        # 權重值轉換0至1區間
        self.reWeightF()
        # 設定權重
        self.setWeightDataF(False)

    def clearMinF(self, meshList, value=.000001):
        """清理權重最小值"""
        for mesh in meshList:
            self.getWeightDataF(mesh)
            weightList = [0 if w < value else w for w in self.data[1]]
            self.data[1] = weightList
            # 重整權重並寫回同一顆 mesh（多選時每顆都要處理）
            self.reWeightF()
            self.setWeightDataF(False)

    def reWeightF(self, toLlist=False):
        """權重值轉換0至1區間"""
        # 轉為列表
        if toLlist:
            self._toListF()
        #
        weightList = ThConversionMatrix.reshapeListToColumnsF(self.data[1], len(self.data[0]))
        weightList = ThConversionMatrix.transposeMatrixF(weightList)
        newWeightList = []
        for n in weightList:
            newWeightList.append(thAverageDataF(n))
        self.data[1] = ThConversionMatrix.flattenListF(newWeightList)

    def copyWeightF(self, inMesh, outMesh):
        """複製權重（依 joint 名稱映射；目標既有 skinCluster 可相容時重用）"""
        self.getWeightDataF(inMesh, False)
        if not self.data:
            return
        sourceJoints = list(self.data[0])
        skinNodeList = thFindSkinNodeF([outMesh])
        if skinNodeList:
            try:
                _, targetJoints = self._getSkinInfluencesF(skinNodeList[0])
            except Exception:
                targetJoints = []
            if all(joint in targetJoints for joint in sourceJoints):
                self.setWeightDataF(False, outMesh)
                return
            # 舊行為相容：目標 skinCluster 不含來源 joint 時重建
            cmds.delete(skinNodeList)
        self.setWeightDataF(False, outMesh)

    def findMinF(self, mesh):
        # 讀取權重
        self.getWeightDataF(mesh)
        sortedData = list(sorted(set(self.data[1])))
        return sortedData

    def editWeightDataF(
        self, idList, idListData, joint, otherJointList=None, findUnLockJoint=False):
        """
        需要 self.data 與 self.dataDict
        idList = 要更動的頂點
        idListData = 更動的數值
        joint = 更動的骨骼
        otherJointList = 其他設置骨骼
        findUnLockJoint = 篩選沒鎖定骨骼
        """
        if not self.data and not self.dataDict:
            return
        # 獲取其他設置骨骼
        if otherJointList is None:
            otherJointList = copy.copy(self.data[0])
            otherJointList.remove(joint)
            # 篩選沒鎖定骨骼
            if findUnLockJoint:
                otherJointList = [j for j in otherJointList if cmds.getAttr(j + '.liw') == 0]
        #
        if not otherJointList:
            return
        #
        for i in range(len(idList)):
            # 獲取權重值
            otherJointWeightList = []
            for j in otherJointList:
                otherJointWeightList.append(self.dataDict[j][idList[i]])
            jointWeight = self.dataDict[joint][idList[i]]
            # 判斷可操作最大值
            sum_ = sum(otherJointWeightList + [jointWeight])
            # 獲取其他設置值
            difference = 0 if idListData[i] > sum_ else sum_ - idListData[i]
            otherJointWeightList = thAverageDataF(otherJointWeightList, difference)
            # 設置主要權重
            mainWeight = sum_ if idListData[i] > sum_ else idListData[i]
            self.dataDict[joint][idList[i]] = mainWeight
            # 設定其他值
            for ii, j in enumerate(otherJointList):
                self.dataDict[j][idList[i]] = otherJointWeightList[ii]

    def setWeightDataF(self, toLlist=True, mesh=None):
        """使用 self.data 設置權重（joint 依名稱映射到目標 influence 順序）"""
        self.mesh = mesh if mesh else self.mesh
        if not self.mesh or not self.data:
            return
        # 轉為列表
        if toLlist:
            self._toListF()
        sourceJoints = list(self.data[0])
        weights = list(self.data[1])
        skinNodeList = thFindSkinNodeF([self.mesh])
        existingNode = skinNodeList[0] if skinNodeList else None
        skinNode, _, _ = self._applyWeightDataToSkinF(
            self.mesh, sourceJoints, weights, skinNode=existingNode,
            createIfMissing=True, createSettings={})
        self.skinNode = skinNode

    def _meshVertexCountF(self, mesh):
        try:
            count = cmds.polyEvaluate(mesh, vertex=True)
        except (RuntimeError, ValueError):
            count = None
        if isinstance(count, bool):
            count = None
        if count is not None:
            try:
                count = int(count)
            except (TypeError, ValueError):
                count = None
            if count is not None and count >= 0:
                return count
        try:
            shapes = cmds.listRelatives(mesh, shapes=True, fullPath=True) or []
            if shapes:
                shapeList = om2.MSelectionList()
                shapeList.add(shapes[0])
                return int(om2.MFnMesh(shapeList.getDagPath(0)).numVertices)
            meshList = om2.MSelectionList()
            meshList.add(mesh)
            return int(om2.MFnMesh(meshList.getDagPath(0)).numVertices)
        except Exception:
            return None

    def _getSkinInfluencesF(self, skinNode):
        skinList = om2.MSelectionList()
        skinList.add(skinNode)
        skinFn = omAnim2.MFnSkinCluster(skinList.getDependNode(0))
        return skinFn, [dag.partialPathName() for dag in skinFn.influenceObjects()]

    def _getSkinSettingsFromNodeF(self, skinNode):
        settings = {}
        if not skinNode or not cmds.objExists(skinNode):
            return settings
        reads = (
            ('maxInfluences', int),
            ('dropoffRate', float),
            ('maintainMaxInfluences', bool),
            ('normalizeWeights', int),
            ('skinningMethod', int),
        )
        for attrName, cast in reads:
            try:
                settings[attrName] = cast(cmds.getAttr('%s.%s' % (skinNode, attrName)))
            except Exception:
                pass
        return settings

    def _applySkinSettingsF(self, skinNode, settings):
        if not skinNode or not settings:
            return
        writes = (
            ('maxInfluences', int),
            ('dropoffRate', float),
            ('maintainMaxInfluences', lambda value: 1 if value else 0),
            ('normalizeWeights', int),
            ('skinningMethod', int),
        )
        for attrName, cast in writes:
            if attrName not in settings:
                continue
            try:
                cmds.setAttr('%s.%s' % (skinNode, attrName), cast(settings[attrName]))
            except Exception:
                pass

    def _applyWeightDataToSkinF(
            self, mesh, sourceJoints, weights, skinNode=None,
            createIfMissing=False, createSettings=None):
        sourceJoints = list(sourceJoints)
        weights = list(weights)
        createdNode = None
        if not skinNode:
            if not createIfMissing:
                raise RuntimeError('skinCluster not found for %s' % mesh)
            settings = createSettings or {}
            maxInfluences = int(settings.get('maxInfluences', 5))
            dropoffRate = float(settings.get('dropoffRate', 4.0))
            skinNodeList = cmds.skinCluster(
                sourceJoints, mesh, mi=maxInfluences, omi=5, dr=dropoffRate, tsb=True)
            if not skinNodeList:
                raise RuntimeError('failed to create skinCluster for %s' % mesh)
            skinNode = skinNodeList[0]
            createdNode = skinNode
            self._applySkinSettingsF(skinNode, settings)
        try:
            skinFn, targetJoints = self._getSkinInfluencesF(skinNode)
            expandedWeights = _expandWeightsToInfluencesF(
                sourceJoints, weights, targetJoints)
            # 獲得變形
            meshList = om2.MSelectionList()
            meshList.add(mesh)
            meshPath = meshList.getDagPath(0)
            # 得到頂點
            vertexComp = om2.MFnSingleIndexedComponent().create(om2.MFn.kMeshVertComponent)
            # 創建影響 IntArray 以使用 setWeights() 指定
            infIndexes = om2.MIntArray(range(len(targetJoints)))
            # 還原 MDoubleArray
            weightData = om2.MDoubleArray(expandedWeights)
            # 設置權重
            skinFn.setWeights(meshPath, vertexComp, infIndexes, weightData)
            # 只在資料總和偏離 1 時才做額外的全量正規化
            if _weightsNeedNormalizationF(len(sourceJoints), weights):
                cmds.skinCluster(skinNode, e=True, fnw=True)
        except BaseException:
            if createdNode and cmds.objExists(createdNode):
                try:
                    cmds.delete(createdNode)
                except Exception:
                    pass
            raise
        return skinNode, targetJoints, expandedWeights

    def getWeightDataF(self, mesh, toDict=True):
        """讀取權重；找不到 skinCluster 或失敗時清空殘留狀態並回傳 None"""
        self.mesh = mesh
        self.skinNode = None
        self.data = None
        self.dataDict = None
        if not mesh or not cmds.objExists(mesh):
            return None
        skinNodeList = thFindSkinNodeF([mesh])
        if not skinNodeList:
            return None
        self.skinNode = skinNodeList[0]
        try:
            meshList = om2.MSelectionList()
            meshList.add(mesh)
            meshPath = meshList.getDagPath(0)
            # 獲得皮膚簇
            skinList = om2.MSelectionList()
            skinList.add(self.skinNode)
            skinNode = skinList.getDependNode(0)
            skinFn = omAnim2.MFnSkinCluster(skinNode)
            # 得到影響的骨頭
            infDags = skinFn.influenceObjects()
            jointList = [n.partialPathName() for n in infDags]
            # 得到頂點
            vertexComp = om2.MFnSingleIndexedComponent().create(om2.MFn.kMeshVertComponent)
            # 獲取所有重量值
            weightData = skinFn.getWeights(meshPath, vertexComp)[0]
            # 轉為列表
            weightDataList = list(weightData)
        except BaseException:
            self.skinNode = None
            self.data = None
            self.dataDict = None
            raise
        self.data = [jointList, weightDataList]
        # 轉為字典
        if toDict:
            self._toDictF()
        return self.data

    def _defaultSceneDirectoryF(self):
        sceneFile = cmds.file(q=True, sn=True) or ''
        startDir = os.path.dirname(sceneFile) if sceneFile else 'D:/'
        return (startDir or 'D:/').replace('\\', '/')

    def exportWeightFileF(self, meshList, path=None):
        """輸出權重檔（新版格式；略過無 skinCluster／失敗的 mesh 並回報）"""
        # 找路徑
        if not meshList:
            cmds.error(tr('rig.core_naming.message.please_select_a_model_first'))
            return None
        if path is None:
            # 自動產生帶時間戳的預設檔名，格式: skinWeight_20260617-130047
            timeStamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            defaultName = 'skinWeight_{}.json'.format(timeStamp)
            startDir = self._defaultSceneDirectoryF()
            fileList = cmds.fileDialog2(
                startingDirectory=startDir,
                fileName=defaultName,
                fileFilter='Maya skin weight (*.json);;All Files (*.*)',
                dialogStyle=2)
            if not fileList:
                return None
            path = fileList[0]
        # get weight
        records = {}
        skipped = {}
        for mesh in meshList:
            self.data = None
            self.dataDict = None
            self.skinNode = None
            try:
                data = self.getWeightDataF(mesh, False)
                if not data:
                    skipped[mesh] = 'no skinCluster'
                    continue
                settings = self._getSkinSettingsFromNodeF(self.skinNode)
                record = _validateSkinWeightDataF(
                    mesh, data[0], data[1], skinSettings=settings)
                records[mesh] = record
            except Exception as exc:
                self.data = None
                self.dataDict = None
                self.skinNode = None
                skipped[mesh] = '%s: %s' % (type(exc).__name__, exc)
        result = {'path': path, 'exported': list(records), 'skipped': skipped}
        if skipped:
            details = '; '.join(
                '%s: %s' % (mesh, reason) for mesh, reason in skipped.items())
            cmds.warning('%s %s' % (
                tr('rig.core_naming.th_copy_weight_api.some_objects_cannot_export_weights'),
                details))
        if not records:
            return result
        _saveWeightFileF(path, records)
        return result

    def _validateImportRecordF(self, mesh, record):
        if not cmds.objExists(mesh):
            raise ValueError('mesh does not exist')
        missingJoints = [joint for joint in record.joints if not cmds.objExists(joint)]
        if missingJoints:
            raise ValueError('missing joints: %s' % ', '.join(missingJoints))
        targetVertexCount = self._meshVertexCountF(mesh)
        if targetVertexCount is None:
            raise ValueError('not a polygon mesh')
        if targetVertexCount != record.vertexCount:
            raise ValueError(
                'vertex count mismatch: file=%d target=%d'
                % (record.vertexCount, targetVertexCount))
        skinNodeList = thFindSkinNodeF([mesh])
        if skinNodeList:
            _, targetJoints = self._getSkinInfluencesF(skinNodeList[0])
            missingTargetJoints = [
                joint for joint in record.joints if joint not in targetJoints]
            if missingTargetJoints:
                raise ValueError(
                    'target skinCluster is missing joints: %s'
                    % ', '.join(missingTargetJoints))
            return skinNodeList[0]
        return None

    def _applyImportRecordF(self, mesh, record, skinNode):
        self.mesh = mesh
        if not skinNode:
            skinNodeList = thFindSkinNodeF([mesh])
            skinNode = skinNodeList[0] if skinNodeList else None
        skinNode, _, _ = self._applyWeightDataToSkinF(
            mesh, record.joints, record.weights, skinNode=skinNode,
            createIfMissing=True, createSettings=record.skinSettings)
        self.skinNode = skinNode
        self.data = [list(record.joints), list(record.weights)]
        self.dataDict = None
        return skinNode

    def importWeightFileF(
        self,
        isModifyImportData=False,
        mdlStartAdd=None, mdlEndAdd=None, mdlInpReplace=None, mdlOutReplace=None,
        jointStartAdd=None, jointEndAdd=None, jointInpReplace=None, jointOutReplace=None,
        path=None):
        """輸入權重檔（先完整驗證；優先重用既有 skinCluster，不先刪除）"""
        if path is None:
            startDir = self._defaultSceneDirectoryF()
            fileList = cmds.fileDialog2(
                startingDirectory=startDir,
                fileFilter='Maya skin weight (*.json);;All Files (*.*)',
                fm=1)
            if not fileList:
                return None
            path = fileList[0]
        result = {'path': path, 'imported': [], 'failed': {}}
        try:
            records = _loadWeightFileF(path)
            if isModifyImportData:
                records = _rewriteWeightNamesF(
                    records,
                    mdlStartAdd=mdlStartAdd, mdlEndAdd=mdlEndAdd,
                    mdlInpReplace=mdlInpReplace, mdlOutReplace=mdlOutReplace,
                    jointStartAdd=jointStartAdd, jointEndAdd=jointEndAdd,
                    jointInpReplace=jointInpReplace, jointOutReplace=jointOutReplace)
        except Exception as exc:
            result['failed']['<file>'] = '%s: %s' % (type(exc).__name__, exc)
            cmds.warning('%s %s' % (
                tr('rig.core_naming.th_copy_weight_api.some_objects_cannot_import_weights'),
                '<file>: %s' % result['failed']['<file>']))
            return result
        validation = []
        for mesh, record in records.items():
            try:
                skinNode = self._validateImportRecordF(mesh, record)
                validation.append((mesh, record, skinNode))
            except Exception as exc:
                result['failed'][mesh] = '%s: %s' % (type(exc).__name__, exc)
        for mesh, record, skinNode in validation:
            try:
                self._applyImportRecordF(mesh, record, skinNode)
                result['imported'].append(mesh)
            except Exception as exc:
                self.data = None
                self.dataDict = None
                self.skinNode = None
                result['failed'][mesh] = '%s: %s' % (type(exc).__name__, exc)
        if result['failed']:
            existingFailed = [
                mesh for mesh in result['failed'] if cmds.objExists(mesh)]
            if existingFailed:
                cmds.select(existingFailed, r=True)
            details = '; '.join(
                '%s: %s' % (mesh, reason) for mesh, reason in result['failed'].items())
            cmds.warning('%s %s' % (
                tr('rig.core_naming.th_copy_weight_api.some_objects_cannot_import_weights'),
                details))
        return result

    def _toDictF(self):
        """轉換為字典"""
        self.dataDict = {}
        len_ = len(self.data[0])
        for i, n in enumerate(self.data[0]):
            self.dataDict[n] = self.data[1][i::len_]

    def _toListF(self):
        """轉換為列表"""
        weightList = []
        for i in range(len(self.dataDict[self.data[0][0]])):
            for n in self.data[0]:
                weightList.append(self.dataDict[n][i])
        self.data[1] = weightList

    def roundWeightF(self, meshList, round_=3):
        """權重值四捨五入"""
        # 獲取權重
        for m in meshList:
            self.getWeightDataF(m, False)
            weightList = ThConversionMatrix.reshapeListToColumnsF(self.data[1], len(self.data[0]))
            weightList = ThConversionMatrix.transposeMatrixF(weightList)
            newWeightList = []
            for w in weightList:
                # 四捨五入
                newWeights = [Decimal(str(round(x, round_))) for x in w]
                # 操作最大值
                maxId = newWeights.index(max(newWeights))
                diffVal = Decimal('1.0') - sum(newWeights)
                newWeights[maxId] += diffVal
                #
                newWeightList.append([float(x) for x in newWeights])
            self.data[1] = ThConversionMatrix.flattenListF(newWeightList)
            self.setWeightDataF(False)

    def setMaxInfluencesF(self, meshList, value):
        """自動設定最大 influences"""
        # 獲取權重
        for m in meshList:
            self.getWeightDataF(m, False)
            weightList = ThConversionMatrix.reshapeListToColumnsF(self.data[1], len(self.data[0]))
            weightList = ThConversionMatrix.transposeMatrixF(weightList)
            newWeightList = []
            # 是否操作列表
            for w in weightList:
                if len([x for x in w if x > 0]) > value:
                    wDict = {i: x for i, x in enumerate(w)}  # 轉為字典
                    # 排序並切割出指定長度
                    sorted_ = sorted(wDict.items(), reverse=True, key=lambda item: item[1])[:value]
                    # 獲取大於指定長度的 KEY
                    sortedId = [x[0] for x in sorted_]
                    # 獲取新列表數據
                    nW = [x if i in sortedId else 0 for i, x in enumerate(w)]
                    # 計算加總為 0
                    averageData = thAverageDataF(nW)
                    newWeightList.append(averageData)
                else:
                    newWeightList.append(w)
            self.data[1] = ThConversionMatrix.flattenListF(newWeightList)
            self.setWeightDataF(False)

    def getMaxInfluencesF(self, meshList, value):
        """獲取最大 influences"""
        # 獲取權重
        rusData = {}
        for m in meshList:
            self.getWeightDataF(m, False)
            weightList = ThConversionMatrix.reshapeListToColumnsF(self.data[1], len(self.data[0]))
            weightList = ThConversionMatrix.transposeMatrixF(weightList)
            # 是否操作列表
            infData = {}
            for i, w in enumerate(weightList):
                validCount = sum(1 for x in w if x > 0)
                if validCount > value:
                    infData.setdefault(validCount, []).append(i)
            # 排序
            rusData[m] = sorted(
                infData.items(),
                reverse=False,
                key=lambda item: item[0])
        return rusData


class ThCtrlMirrorData:
    system = 'customCtrlMirror_data'

    @classmethod
    def loadDataF(cls):
        """讀取 .notes → {label: {'L': [...], 'R': [...]}}；空或壞掉回 {}。"""
        return ThMirrorScaleData.loadNotesF(cls.system)

    @classmethod
    def saveDataF(cls, data):
        """寫回 .notes（格式與舊版相同）。"""
        ThMirrorScaleData.saveNotesF(cls.system, data)

    def __init__(self, label):
        self.label = label
        # 創建數據保存
        if not cmds.objExists(self.system):
            cmds.group(n=self.system, em=True)
            cmds.addAttr(self.system, sn='nts', ln='notes', dt='string')
            writeNotesF(self.system, {})
        # 添加名稱
        dataDict = self.loadDataF()
        if self.label not in dataDict:
            dataDict[self.label] = {'L': [], 'R': []}
            self.saveDataF(dataDict)

    def addListF(self, sel, direction='L'):
        dataDict = self.loadDataF()
        if self.label not in dataDict:
            dataDict[self.label] = {'L': [], 'R': []}
        bucket = dataDict[self.label].setdefault(direction, [])
        for n in sel:
            if n not in bucket:
                bucket.append(n)
        self.saveDataF(dataDict)
        return len(bucket)

    def clearListF(self):
        dataDict = self.loadDataF()
        dataDict[self.label] = {'L': [], 'R': []}
        self.saveDataF(dataDict)

    def clearLabelF(self):
        dataDict = self.loadDataF()
        if self.label not in dataDict:
            return
        del (dataDict[self.label])
        if dataDict:
            self.saveDataF(dataDict)
        else:
            cmds.delete(self.system)


class ThTwoListTools:
    def __init__(self, mainList, operationList, mode):
        """兩列表交互操作工具"""
        self.mainList = mainList
        self.operationList = operationList
        self.mode = mode
        #
        self.appDict = {
            'parent': self._parentF,
            'skin': self._skinF,
            'skin select': self._skinSelectF,
            'blendShape': self._blendF,
            'add blendShape': self._addBlendF,
            'wire': self._wireF,
            'adsorption': self._adsorptionF,
            'data transfer': self._dataTransferF,
            'data transfer not': self._dataTransferNotF,
            'vtx transfer': self._vtxTransferF,
            'wrap': self._wrapF,
            'axis adsorption': self._axisAdsorptionF,
            'offsetConnect(inp)': self._offsetConnectInpF,
            'offsetConnect(out)': self._offsetConnectOutF,
            'setToMaterial': self._setToMaterialF,
            'copyCurveShape': self._copyCurveShapeF,
            'xform': self._xformF,
            'objectSorter': self._objectSorterF,
            'checkUVMatch': self._checkUVMatchF,
            'transferConnection': self._transferConnectionF
        }
        #
        if self.mode in self.appDict:
            self.appDict[self.mode]()

    def _transferConnectionF(self):
        for main, operation in zip(self.mainList, self.operationList):
            ThDisconnectConnect().transferF(main, [operation])

    def _checkUVMatchF(self):
        uvc = ThUVComparer(self.mainList)
        uvc.compareMeshListsF(self.operationList)

    def _objectSorterF(self):
        sorter = ThObjectSorter(self.mainList, self.operationList)
        # 執行排序並選取結果
        sorter.applySelection()

    def _xformF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.xform(operation, m=cmds.xform(main, q=True, m=True, ws=True), ws=True)

    def _copyCurveShapeF(self):
        for main, operation in zip(self.mainList, self.operationList):
            copyCurveShapeF(main, operation)

    def _setToMaterialF(self):
        ThSetToMaterial(self.mainList, self.operationList).setF()

    def _offsetConnectOutF(self):
        ThOffsetConnect(self.mainList, self.operationList, mode='out')

    def _offsetConnectInpF(self):
        ThOffsetConnect(self.mainList, self.operationList, mode='inp')

    def _addBlendF(self):
        for main, operation in zip(self.mainList, self.operationList):
            blendShape = thFindBlendShapeNodeF(main)
            if blendShape:
                ThEditBlendShape.addF(blendShape[0], main, [operation])

    def _vtxTransferF(self):
        for main, operation in zip(self.mainList, self.operationList):
            ThSetMeshPoint().applyF(main, operation)

    def _axisAdsorptionF(self):
        for main, operation in zip(self.mainList, self.operationList):
            thEditPivotF([main], operation)

    def _wrapF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.select([operation, main], r=True)
            mel.eval('doWrapArgList "7" {"1","0","1","2","0","1","0"}')

    def _parentF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.parent(operation, main)

    def _blendF(self):
        for main, operation in zip(self.mainList, self.operationList):
            blendNode = cmds.blendShape(main, operation, automatic=True)[0]
            cmds.setAttr(f"{blendNode}.w[0]", 1)

    def _wireF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.wire(operation, gw=False, en=1, ce=0, li=0, w=main)

    def _adsorptionF(self):
        for main, operation in zip(self.mainList, self.operationList):
            ThAdsorptionObj([operation], main, 'tr')

    def _dataTransferF(self):
        thDataTransferF(self.mainList, self.operationList)

    def _dataTransferNotF(self):
        thDataTransferF(self.mainList, self.operationList, False)

    def _skinSelectF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.skinCluster(operation, main, mi=5, dr=4.0, tsb=True)

    def _skinF(self):
        for main, operation in zip(self.mainList, self.operationList):
            cmds.skinCluster(operation, main, mi=5, dr=4.0)


class ThTwoObjWeightBlend:
    def __init__(
        self, mainObjList, refObj, mainJointList, refJointList=None, om2=False,
        doPruneWeightsArgList=False):
        """拆分權重值"""
        self.refObj = refObj
        self.mainObjList = mainObjList
        self.refJointList = refJointList if refJointList else thFindSkinJointF([refObj])
        self.mainJointList = mainJointList
        self.om2 = om2
        self.doPruneWeightsArgList = doPruneWeightsArgList
        # app
        self.applyF()

    def applyF(self):
        # 使用進度條
        progressBar = ThUiProgressBar(1)
        progressBar.show()
        progressBar.setStratF(0, '', len(self.mainObjList))
        #
        for mainObj in self.mainObjList:
            progressBar.setFrameF(0, mainObj)
            # 讀取 skin node
            self.mainSkin = thFindSkinNodeF([mainObj])[0]
            # 歸一化
            cmds.skinCluster(self.mainSkin, e=True, fnw=True, normalizeWeights=1)
            cmds.setAttr(self.mainSkin + '.maintainMaxInfluences', 0)
            # 添加 joint
            self._addJointF(mainObj)
            # 解開 joint lock
            ThLockJointWeight([mainObj], 'nulock')
            # 設定權重
            self._copyRefF(mainObj)
            if self.om2:
                self._setWeightOm2F(mainObj)
            else:
                self._setWeightMelF()
            cmds.delete(self.refObjCopy)
        cmds.select(self.mainObjList, r=True)
        # 減去最小權重
        if self.doPruneWeightsArgList:
            ThCopyWeightApi().clearMinF(self.mainObjList)
        progressBar.close()

    def _setWeightMelF(self):
        for mainJoint in self.mainJointList:
            self._getF(mainJoint)
            self._setF(mainJoint)

    def _setWeightOm2F(self, mainObj):
        # 獲取主要型權重
        mainCwa = ThCopyWeightApi()
        mainCwa.getWeightDataF(mainObj)
        # 獲取新模型權重
        refCwa = ThCopyWeightApi()
        refCwa.getWeightDataF(self.refObjCopy)
        # 循環主要骨骼
        for mainJoint in self.mainJointList:
            # 主要 joint 的 weight 範圍
            cmds.select(cl=True)
            cmds.skinCluster(self.mainSkin, e=True, siv=mainJoint)
            self.mainVtxList = cmds.ls(sl=True, fl=True)
            if not '.' in ''.join(self.mainVtxList):
                continue
            # 取得編輯頂點序列號
            idList = [int(n.split('.')[1][4:-1]) for n in self.mainVtxList]
            # 拷貝數據避免被修改
            baseDataDict = copy.deepcopy(mainCwa.dataDict)
            # 是否轉移剩下權重
            refJointList = []
            ifMoveFinallyWeight = None
            if mainJoint in self.refJointList:
                refJointList = [n for n in self.refJointList if n != mainJoint]
                ifMoveFinallyWeight = False
            else:
                refJointList = self.refJointList[:-1]
                ifMoveFinallyWeight = True
            # 循環 ref 骨骼
            for refJoint in refJointList:
                # 循環頂點
                idListData = []
                for id in idList:
                    # 取得骨骼權重值
                    idListData.append(refCwa.dataDict[refJoint][id] * baseDataDict[mainJoint][id])
                # 轉移權重
                mainCwa.editWeightDataF(
                    idList=idList, idListData=idListData, joint=refJoint,
                    otherJointList=[mainJoint])
            if ifMoveFinallyWeight:
                # 轉移剩下的權重
                mainCwa.editWeightDataF(
                    idList=idList, idListData=[0] * len(idList), joint=mainJoint,
                    otherJointList=[self.refJointList[-1]])
            # 設定權重
            mainCwa.setWeightDataF()

    def _addJointF(self, mainObj):
        """添加 joint"""
        mainJointList = thFindSkinJointF([mainObj])
        for joint in self.refJointList:
            if not joint in mainJointList:
                cmds.skinCluster(self.mainSkin, e=True, lw=True, wt=0, ai=joint)

    def _copyRefF(self, mainObj):
        """複製新權重模型"""
        self.refObjCopy = cmds.duplicate(mainObj, rr=True, rc=True)[0]
        # copy weight
        refObjSize = cmds.polyEvaluate(self.refObj, v=True)
        refObjCopySize = cmds.polyEvaluate(self.refObjCopy, v=True)
        if self.om2 and refObjSize == refObjCopySize:
            ThCopyWeightApi().copyWeightF(self.refObj, self.refObjCopy)
        else:
            tcsaw = ThCopySkinAndWeight([self.refObj], [self.refObjCopy])
            tcsaw.copySkinF()
            tcsaw.copyWeightF()
            tcsaw.setMaxInfluencesF()
        # 讀取 skin node
        self.copyMainSkin = thFindSkinNodeF([self.refObjCopy])[0]

    def _getF(self, mainJoint):
        # 主要 joint 的 weight 範圍
        cmds.select(cl=True)
        cmds.skinCluster(self.mainSkin, e=True, siv=mainJoint)
        self.mainVtxList = cmds.ls(sl=True, fl=True)
        # get main weighr
        self.mainWeightList = []
        for i, vtx in enumerate(self.mainVtxList):
            self.mainWeightList.append(
                cmds.skinPercent(self.mainSkin, vtx, t=mainJoint, q=True, v=True))

    def _setF(self, mainJoint):
        # 產生新頂點列表數據
        refVtxList = []
        for n in self.mainVtxList:
            refVtxList.append('{}.{}'.format(self.refObjCopy, n.split('.')[1]))
        # 讀取 ref weight，確認循環次數, 到達最後 1 次, 直接轉移剩下 weight
        refList0 = []  # [vtx[joint,weight]]
        for vtx in refVtxList:
            refList1 = []
            for joint in self.refJointList:
                # 讀取 ref weight 多少
                refWeight = cmds.skinPercent(self.copyMainSkin, vtx, t=joint, q=True, v=True)
                # 排除權重為 0 的 joint
                if refWeight:
                    refList1.append([joint, refWeight])
            refList0.append(refList1)
        # 轉移 weight
        # 使用進度條
        for i, vtx in enumerate(refVtxList):
            for ii, jointWeight in enumerate(refList0[i], 1):
                # 讀取現在 weight 剩多少
                mainWeight = cmds.skinPercent(
                    self.mainSkin, self.mainVtxList[i], t=mainJoint, q=True, v=True)
                mainWeightR = cmds.skinPercent(
                    self.mainSkin, self.mainVtxList[i], t=jointWeight[0], q=True, v=True)
                # 到達最後 1 次, 直接轉移剩下 weight
                jointData = None
                mainJointData = None
                if len(refList0[i]) != ii:
                    jointData = self.mainWeightList[i] * jointWeight[1]
                    mainJointData = mainWeight - jointData
                    jointData += mainWeightR
                else:
                    jointData = mainWeight + mainWeightR
                    mainJointData = 0
                #
                cmds.skinPercent(
                    self.mainSkin, self.mainVtxList[i],
                    tv=[(jointWeight[0], jointData), (mainJoint, mainJointData)])


class ThMoveSkinWeightOm2:
    def __init__(self, objs, oldJointList, newJointList, opacity=1, ifRemoveInfluence=False):
        """移動 skin weight"""
        self.objs = objs
        self.oldJointList = oldJointList
        self.newJointList = newJointList
        self.opacity = 1 - opacity
        self.ifRemoveInfluence = ifRemoveInfluence
        #
        self.idList = []
        # 判斷添加 joint
        self._addJointF()
        # 移動 weight
        try:
            self._moveF()
        except RuntimeError:
            sys.stdout.write(tr('rig.core_naming.th_move_skin_weight_om2.object_is_not_compatible_with_this_method'))

    def _addJointF(self):
        """判斷添加 joint"""
        self.meshs = self.objs
        if '.' in self.objs[0]:
            # 轉為頂點
            self.objs = cmds.polyListComponentConversion(self.objs, tv=True)
            # 排序
            self.objs = cmds.ls(self.objs, fl=True)
            # 擷取出 mesh name
            self.meshs = [self.objs[0].split('.')[0]]
        addJointList = self.oldJointList + self.newJointList
        for m in self.meshs:
            # 找 joints
            skinJointList = thFindSkinJointF([m]) or []
            # 如果 joint 不在列表 就添加
            for j in addJointList:
                if not j in skinJointList:
                    cmds.skinCluster(m, e=True, wt=0, ai=j)

    def _moveF(self):
        """移動 weight"""
        # 如果數量不是成對的
        # 判定為很多舊 joint weight 要移動到 1 個新的 joint 上的情況
        if len(self.newJointList) < len(self.oldJointList):
            # 新的 joint list 數量與 old joint list 批配
            appJointList = [self.newJointList[0]] * len(self.oldJointList)
        else:
            appJointList = self.newJointList
        #
        for m in self.meshs:
            cwa = ThCopyWeightApi()
            cwa.getWeightDataF(m)
            skinNode = thFindSkinNodeF([m])[0]
            for i, oldJoint in enumerate(self.oldJointList):
                # 如果 self.objs[0] 是包含頂點
                # 表示 mesh 只循環一次
                # 且不用自動搜尋 vtx
                if '.' in self.objs[0]:
                    self.idList = [int(n.split('.')[1][4:-1]) for n in self.objs]
                else:
                    cmds.select(cl=True)
                    cmds.skinCluster(skinNode, e=True, siv=oldJoint)
                    vtxList = cmds.ls(sl=True, fl=True)
                    if not '.' in vtxList[0]:
                        continue
                    self.idList = [int(n.split('.')[1][4:-1]) for n in vtxList]
                # 設定權重
                cwa.editWeightDataF(
                    idList=self.idList,
                    idListData=[cwa.dataDict[oldJoint][x] * self.opacity for x in self.idList],
                    joint=oldJoint, otherJointList=[appJointList[i]])
            cwa.setWeightDataF()
            # 移除骨骼
            if self.ifRemoveInfluence:
                cmds.skinCluster(skinNode, e=True, ri=oldJoint)


class ThMoveSkinWeight:
    def __init__(self, objs, oldJointList, newJointList, opacity=1):
        """移動 skin weight"""
        self.objs = objs
        self.oldJointList = oldJointList
        self.newJointList = newJointList
        self.opacity = opacity
        # add
        self.skinNodes = []
        self.isRange = True  # 是否自動尋找 vertex 範圍
        self.appF()

    def appF(self):
        # 找 skin node
        self._findSkinF()
        # 　歸一化 並 關閉 maintainMaxInfluences
        for n in self.skinNodes:
            cmds.skinCluster(n, e=True, fnw=True, normalizeWeights=1)
            cmds.setAttr(n + '.maintainMaxInfluences', 0)
        # 判斷添加 joint
        self._addJointF()
        # 移動 weight
        self._moveF()

    def _findSkinF(self):
        """判斷是否為 vtx 與 find skin node"""
        meshs = self.objs
        # 如果選擇的物件是 vertex
        if '.' in self.objs[0]:
            # 轉為頂點
            self.objs = cmds.polyListComponentConversion(self.objs, tv=True)
            # 擷取出 mesh name
            meshs = [n.split('.')[0] for n in self.objs]
            meshs = list(set(meshs))
            #
            self.isRange = False
        # 找 skin node
        self.skinNodes = thFindSkinNodeF(meshs)

    def _addJointF(self):
        """判斷添加 joint"""
        jointList = self.oldJointList + self.newJointList
        for m in self.objs:
            # 找 joints
            skinJoints = thFindSkinJointF([m])
            # 如果 joint 不在列表 就添加
            for j in jointList:
                if not j in skinJoints:
                    cmds.skinCluster(m, e=True, wt=0, ai=j)

    def _moveF(self):
        """移動 weight"""
        # 鎖定 joint lock
        mesh = self.objs[0].split('.')[0] if self.isRange else self.objs[0]
        jointList = thFindSkinJointF([mesh])
        for j in jointList:
            cmds.setAttr(j + '.liw', 1)
        # 如果數量不是成對的
        # 判定為很多舊 joint weight 要移動到 1 個新的 joint 上的情況
        appList = self.newJointList
        if len(self.newJointList) < len(self.oldJointList):
            # 新的 joint list 數量與 old joint list 批配
            appList = [self.newJointList[0]] * len(self.oldJointList)
        # 使用進度條
        progressBar = ThUiProgressBar(3)
        progressBar.show()
        progressBar.setStratF(0, 'Joint', len(self.oldJointList))
        #
        vtxList = self.objs
        for i, j in enumerate(self.oldJointList):
            progressBar.setFrameF(0)
            if not self.skinNodes:
                continue
            # 解開要編輯的 joint
            cmds.setAttr(appList[i] + '.liw', 0)
            progressBar.setStratF(1, 'Skin node', len(self.skinNodes))
            for s in self.skinNodes:
                progressBar.setFrameF(1)
                # 如果 ref joint 有 skin node 連接就執行
                inJoints = cmds.skinCluster(s, q=True, wi=True)
                if j in inJoints:
                    # 是否自動尋找 weight vertex
                    if self.isRange:
                        cmds.select(cl=True)
                        cmds.skinCluster(s, e=True, siv=j)
                        vtxList = cmds.ls(sl=True, fl=True)
                else:
                    continue
                # 設定權重
                progressBar.setStratF(2, 'Vertex', len(vtxList))
                for vtx in vtxList:
                    progressBar.setFrameF(2)
                    # 讀取舊頂點權重值
                    oldWeight = cmds.skinPercent(s, vtx, t=j, q=True)
                    if oldWeight > 0:
                        setWeight = oldWeight * self.opacity  # 獲取要傳遞的值
                        cmds.skinPercent(s, vtx, tv=[j, oldWeight - setWeight])
            # 鎖定 joint
            cmds.setAttr(appList[i] + '.liw', 1)
        progressBar.close()


class ThSelectPointIndex:
    def __init__(self, list_):
        """保存與選擇 index"""
        self.list_ = list_
        #
        self.index = []

    def saveF(self):
        for i in self.list_:
            self.index.append(i.split('.')[1])

    def doSelectF(self, objs):
        objsList = []
        for obj in objs:
            objsList.extend([obj + '.' + i for i in self.index])
        cmds.select(objsList, r=True)


class ThRemoveDuplicateNames:
    def __init__(self, objs=None, findShape=True):
        """重命名重複名稱物件"""
        self.objs = objs if objs else cmds.ls(typ='transform')
        self.findShape = findShape
        #
        self.newObjs = []
        self.newObjsShape = []

    @staticmethod
    def leafNameF(name):
        """回傳節點短名（去掉 `|` 相對／完整路徑）。namespace 前綴保留。"""
        return str(name).rsplit('|', 1)[-1]

    @staticmethod
    def makeUniqueShortNameF(name):
        """算「去尾數字 + `#`」的候選名；`#` 交給 Maya 展開成可用編號。"""
        leaf = ThRemoveDuplicateNames.leafNameF(name)
        return '{}#'.format(thRemoveStrNumF(leaf, False)[0])

    @staticmethod
    def combineAffixF(name, affix, mode='front'):
        """把前綴／後綴接到短名上；不把 `|` 路徑帶進新名稱。"""
        leaf = ThRemoveDuplicateNames.leafNameF(name)
        if mode == 'back':
            return '{}{}'.format(leaf, affix)
        return '{}{}'.format(affix, leaf)

    @staticmethod
    def applyAffixF(objs, affix, mode='front'):
        """對物件套用前綴／後綴；撞名時補 `#` 讓 Maya 編號。"""
        newNames = []
        for obj in objs:
            newName = ThRemoveDuplicateNames.combineAffixF(obj, affix, mode)
            leaf = ThRemoveDuplicateNames.leafNameF(obj)
            if newName != leaf and cmds.objExists(newName):
                newName += '#'
            newNames.append(cmds.rename(obj, newName))
        return newNames

    def findShapeF(self, objs=None):
        doObjs = objs if objs else self.objs
        shapeList = []
        if self.findShape:
            # listRelatives 遇到 shape／已改名節點會拋錯，先濾掉非 transform。
            transformList = [obj for obj in doObjs
                             if obj and cmds.objExists(obj)
                             and cmds.objectType(obj, isAType='transform')]
            if transformList:
                shapeList = cmds.listRelatives(transformList, f=True, s=True) or []
                shapeList = cmds.ls(shapeList)
        return shapeList

    def doRenameF(self):
        self.newObjs = self.renameF(self.objs)
        shapeList = self.findShapeF(self.newObjs)
        if shapeList:
            self.newObjsShape = self.renameF(shapeList)

    def renameF(self, objs=None):
        doObjs = objs if objs else self.objs
        if not doObjs:
            return
        objsLen = len(doObjs)
        longName = cmds.ls(doObjs, l=True)  # 長名稱
        longNameDict = {i: x for i, x in enumerate(longName)}  # 轉為字典標註順序
        sort = sorted(longNameDict.items(), reverse=True, key=lambda item: len(item[1]))
        longNameDict = {}
        for i, n in sort:
            obj = cmds.ls(n[1:], l=False)[0]
            if '|' in obj:
                longNameDict[i] = cmds.rename(
                    n, ThRemoveDuplicateNames.makeUniqueShortNameF(obj))
            else:
                longNameDict[i] = obj
        newObjs = [longNameDict[i] for i in range(objsLen)]  # 還原列表
        return newObjs

    def printMenuF(self, select=True):
        """打印與選擇重複名稱物件"""
        # 重複名稱的物件
        shapeList = self.findShapeF()
        reObjs = [x for x in self.objs + shapeList if '|' in x]
        if select:
            cmds.select(reObjs, r=True)
        sys.stdout.write(
            tr('rig.core_naming.th_remove_duplicate_names.objects_with_duplicate_names_total_format', p0=len(reObjs)))
