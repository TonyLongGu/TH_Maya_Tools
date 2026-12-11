# -*- coding:utf-8 -*-
"""rig skin：ThSimplifyPolyDoSkin／ThCoordinateCreateMeshLocal／ThModifyJointQuantity／ThCoordinateCreateMesh／ThCreateChPoly／ThEditSkinWeightSmooth／ThJointAxialToWorld／ThTransformDisplay／ThSelectTypeObject／ThSoftToSkin／ThReconstructionParentOld／ThReconstructionParent／ThSelectWeightVtx／ThLockJointWeight／ThCopySkinAndWeight（階段 2 批次搬移，原文逐位元搬入）。"""
from .core import *  # noqa: F401,F403


class ThSimplifyPolyDoSkin:
    system = 'ThSimplifyPolyDoSkin_data'

    def __init__(self, select=None):
        self.select = select
        self.newMesh = None
        self.base = None
        self.data = None
        self._getDataF()

    def hiddenF(self, mode='show'):
        if not cmds.objExists(self.system):
            return
        if mode == 'show':
            cmds.showHidden(self.system)
        else:
            cmds.hide(self.system)

    def _setDataF(self):
        """保存數據"""
        if not cmds.objExists(self.system):
            cmds.group(n=self.system, em=True)
            cmds.addAttr(self.system, sn='nts', ln='notes', dt='string')
            self.data = {
                'mesh': self.newMesh,
                'select': self.select,
                'base': self.base}
            cmds.setAttr(self.system + '.notes', str(self.data), type='string')

    def _getDataF(self):
        if cmds.objExists(self.system):
            self.data = eval(cmds.getAttr(self.system + '.notes'))

    def simplifyF(self):
        if cmds.objExists(self.system):
            cmds.warning(ThLanguage.tr('請先刪除 data 再執行!'))
            return
        #
        self.select = cmds.polyListComponentConversion(self.select, tv=True)
        # 複製模型
        self.base = self.select[0].split('.')[0]
        self.newMesh = cmds.duplicate(self.base, rr=True, rc=True)[0]
        # 反轉
        face = cmds.polyListComponentConversion(self.select, tf=True)
        newFace = ['{}.{}'.format(self.newMesh, n.split('.', 1)[1]) for n in face]
        cmds.select(newFace, r=True)
        cmds.select('{}.f[*]'.format(self.newMesh), tgl=True)
        cmds.delete()
        # 複製權重
        csaw = ThCopySkinAndWeight([self.base], [self.newMesh])
        csaw.copySkinF()
        csaw.copyWeightF('closestJoint')
        csaw.setMaxInfluencesF()
        # 保存數據
        self._setDataF()
        #
        cmds.parent(self.newMesh, self.system)
        cmds.select(self.newMesh, r=True)

    def copyWeightF(self):
        if not self.data:
            return
        if not cmds.objExists(self.data['mesh']):
            cmds.warning(ThLanguage.tr('局部模型不存在!'))
            return
        if not cmds.objExists(self.data['base']):
            cmds.warning(ThLanguage.tr('base 模型不存在!'))
            return
        # 複製新模型
        newMesh = cmds.duplicate(self.data['base'], rr=True)[0]
        ThClearChShapeNode(objList=[newMesh])
        # 複製權重
        csaw = ThCopySkinAndWeight([self.data['mesh']], [newMesh])
        csaw.copySkinF()
        csaw.copyWeightF('closestJoint')
        # vtx list
        vtxList = cmds.ls(self.data['select'], fl=True)
        vtxListId = [int(n.split('[')[1][:-1]) for n in vtxList]
        # 獲取權重列表
        cwaBase = ThCopyWeightApi()
        cwaBase.getWeightDataF(self.data['base'])
        cwaNew = ThCopyWeightApi()
        cwaNew.getWeightDataF(newMesh)
        cmds.delete(newMesh)
        # 更新權重
        for joint in cwaBase.data[0]:
            for i in vtxListId:
                cwaBase.dataDict[joint][i] = cwaNew.dataDict[joint][i]
        # 設定權重
        cwaBase.setWeightDataF()
        # 刪除
        cmds.select(self.data['base'], r=True)

    def deleteF(self):
        if cmds.objExists(self.system):
            cmds.delete(self.system)


class ThCoordinateCreateMeshLocal:
    """依照物件本地軸向，創建偏移 polygon mesh"""

    def __init__(self, objList, offset=0.1, axis='z', maxInfluences=5, loop=True):
        self.objList = objList
        self.offset = offset
        self.axis = axis.lower()
        self.maxInfluences = maxInfluences
        self.loop = loop
        self.newMesh = None
        # 連接首尾
        self.fullList = self.objList + [self.objList[0]] if self.loop else self.objList
        # 軸向對應字典
        axisIndexDict = {'x': 0, 'y': 1, 'z': 2}
        axisIdx = axisIndexDict.get(self.axis, 2)
        #
        newMeshList = []
        for i in range(len(self.fullList) - 1):
            objA = self.fullList[i]
            objB = self.fullList[i + 1]
            # 取 joint 的世界座標位置
            posA = om2.MVector(*cmds.xform(objA, q=True, ws=True, rp=True))
            posB = om2.MVector(*cmds.xform(objB, q=True, ws=True, rp=True))
            # 計算每個 joint 的 local offset 向量（從其 worldMatrix 中取得方向軸向）
            worldMatrixA = cmds.xform(objA, q=True, ws=True, m=True)
            worldMatrixB = cmds.xform(objB, q=True, ws=True, m=True)
            # 每個 transform 的 local 軸方向
            vecA = om2.MVector(
                worldMatrixA[axisIdx * 4], worldMatrixA[axisIdx * 4 + 1],
                worldMatrixA[axisIdx * 4 + 2]).normalize() * self.offset
            vecB = om2.MVector(
                worldMatrixB[axisIdx * 4], worldMatrixB[axisIdx * 4 + 1],
                worldMatrixB[axisIdx * 4 + 2]).normalize() * self.offset
            # 計算 4 個點：正偏移線段 + 負偏移線段
            p1 = posA + vecA
            p2 = posB + vecB
            p3 = posB - vecB
            p4 = posA - vecA
            #
            coordList = [p1, p2, p3, p4]
            coordList = [(p.x, p.y, p.z) for p in coordList]
            poly = cmds.polyCreateFacet(tx=1, s=1, ch=False, p=coordList)[0]
            newMeshList.append(poly)
        # 合併所有 poly
        if len(newMeshList) == 1:
            self.newMesh = newMeshList[0]
        else:
            self.newMesh = cmds.polyUnite(newMeshList, ch=False, mergeUVSets=True, centerPivot=True)[0]
            cmds.polyMergeVertex(self.newMesh, d=0.0001, am=True, ch=False)
        # skin 綁定
        cmds.skinCluster(self.objList, self.newMesh, mi=self.maxInfluences, dr=4.0, tsb=True)
        cmds.select(self.newMesh, r=True)


class ThModifyJointQuantity:
    """調整骨骼鍊段數"""

    def __init__(self, jointList, quantity):
        self.jointList = jointList
        self.quantity = quantity
        # 若數量少於2，不進行處理
        if self.quantity < 2:
            return
        # 兩點鍊段處理
        if len(self.jointList) == 2:
            self.twoF()
        else:
            self.orderF()

    def orderF(self):
        startLength = len(self.jointList)
        # 依照骨骼產生曲線
        curve = thObjectCurveF(objs=self.jointList)
        # 重建曲線，增加細節
        cmds.rebuildCurve(
            curve, ch=False, rpo=True, rt=False, end=True,
            kr=False, kcp=False, kep=True, kt=False,
            s=len(self.jointList), d=3, tol=0.01
        )
        # 依曲線產生骨骼
        curveToJoint = ThCurveCreateJoint([curve], startLength)
        newJointList = curveToJoint.jointListAll
        # 將原本骨骼對齊到新骨骼位置
        endData = cmds.xform(self.jointList[-1], q=True, ws=True, m=True)
        for originalJoint, newJoint in zip(self.jointList[1:-1], newJointList[1:-1]):
            rotateValue = cmds.getAttr(f'{originalJoint}.rotate')[0]
            cmds.xform(originalJoint, ws=True, m=cmds.xform(newJoint, q=True, ws=True, m=True))
            cmds.setAttr(f'{originalJoint}.rotate', *rotateValue)
        cmds.xform(self.jointList[-1], ws=True, m=endData)
        # 刪除暫時產生的曲線與新骨骼
        cmds.delete(curve)
        cmds.delete(newJointList)
        # 選取原骨骼
        cmds.select(self.jointList, r=True)

    def twoF(self):
        # 解除尾端骨骼的父層關係
        cmds.parent(self.jointList[-1], w=True)
        # 取得頭骨骼以下所有 joint
        internalJointList = cmds.listRelatives(self.jointList[0], ad=True, type='joint') or []
        combinedJointList = [self.jointList[-1]] + internalJointList + [self.jointList[0]]
        startLength = len(combinedJointList)
        #
        if self.quantity == 2:
            # 若目標為2段，直接重新父子關係
            cmds.parent(self.jointList[-1], self.jointList[0])
        else:
            # 依照骨骼產生曲線
            curve = thObjectCurveF(objs=combinedJointList)
            # 重建曲線
            cmds.rebuildCurve(
                curve, ch=False, rpo=True, rt=False, end=True,
                kr=False, kcp=False, kep=True, kt=False,
                s=len(combinedJointList) * 10, d=1, tol=0.01
            )
            # 建立新骨骼
            curveToJoint = ThCurveCreateJoint([curve], self.quantity)
            newJointList = curveToJoint.jointListAll
            # 設定新骨骼的父子關係
            cmds.parent(newJointList[-2], self.jointList[0])
            cmds.parent(self.jointList[-1], newJointList[1])
            # 刪除多餘骨骼與曲線
            cmds.delete(curve)
            cmds.delete([newJointList[0], newJointList[-1]])
        # 刪除原有內部骨骼
        if internalJointList:
            cmds.delete(internalJointList)
        # 若數量一致，則重新命名骨骼
        if startLength == self.quantity:
            for originalJoint, newJoint in zip(internalJointList, newJointList[1:-1]):
                cmds.rename(newJoint, originalJoint)
        # 選取起始與結尾骨骼
        cmds.select([self.jointList[0], self.jointList[-1]], r=True)


class ThCoordinateCreateMesh:
    """座標創建 mesh"""

    def __init__(self, list_):
        self.list_ = list_
        # 獲取座標列表
        coordinateList = []
        for n in list_:
            coordinateList.append(cmds.xform(n, q=True, ws=True, rp=True))
        self.newMesh = cmds.polyCreateFacet(tx=1, s=1, ch=False, p=coordinateList)[0]


class ThCreateChPoly:
    """依據骨骼鍊列表創建 mesh"""

    def __init__(self, list_, bake=False, skin=True, inf=5):
        if len(list_) <= 1:
            return
        self.list_ = list_ + [list_[0]] if bake else list_  # 是否成為循環
        newMeshList = []  # 新模型列表
        #
        for i in range(len(self.list_) - 1):
            # 回傳座標列表
            positionList1 = self._getPositionF(self.list_[i])
            positionList2 = self._getPositionF(self.list_[i + 1])
            # 獲取列表長度
            lenList1 = len(positionList1)
            lenList2 = len(positionList2)
            # 判斷最大長度
            maxLen = max([lenList1, lenList2])
            #
            for ii in range(maxLen - 1):
                # 獲取四個座標
                id1 = lenList1 - 1 if ii >= lenList1 else ii
                id2 = lenList2 - 1 if ii >= lenList2 else ii
                id3 = id2 if ii + 1 >= lenList2 else ii + 1
                id4 = id1 if ii + 1 >= lenList1 else ii + 1
                doPosition1 = positionList1[id1]
                doPosition2 = positionList2[id2]
                doPosition3 = positionList2[id3]
                doPosition4 = positionList1[id4]
                # 創建 poly
                newMeshList.append(
                    cmds.polyCreateFacet(
                        tx=1, s=1, ch=False,
                        p=[doPosition1, doPosition2, doPosition3, doPosition4])[0])
        # combine
        newMesh = cmds.polyUnite(newMeshList, ch=False, mergeUVSets=True, centerPivot=True)[0]
        cmds.polyMergeVertex(newMesh, d=0.01, am=True, ch=False)
        # skin
        if skin:
            skinJointList = cmds.listRelatives(list_, ad=True, type='joint')
            skinJointList.extend(list_)
            cmds.skinCluster(skinJointList, newMesh, mi=inf, dr=4.0, tsb=True)
        cmds.select(newMesh, r=True)

    def _getPositionF(self, obj):
        """回傳座標列表"""
        # 獲取層級
        objList = cmds.listRelatives(obj, ad=True, type='joint')
        objList.append(obj)
        # 獲取座標列表
        positionList = [cmds.xform(x, q=True, ws=True, rp=True) for x in objList][::-1]
        return positionList


class ThEditSkinWeightSmooth:
    def __init__(self, list_, quantity=1, jointList=None, value=1, ifRange=False):
        self.list_ = list_
        self.quantity = quantity
        self.jointList = jointList
        self.value = value
        self.ifRange = ifRange
        # 判斷是否 '.' in list_
        if '.' in self.list_[0]:
            mesh = self.list_[0].split('.')[0]
            # 轉換 vtx
            cmds.select(cmds.polyListComponentConversion(self.list_, tv=True), r=True)
            self.doApplyF(mesh)
        else:
            for mesh in self.list_:
                cmds.select(mesh, r=True)
                self.doApplyF(mesh)
        cmds.select(self.list_, r=True)

    def doApplyF(self, mesh):
        # 找 skin node
        nodeList = thFindSkinNodeF([mesh])
        if nodeList:
            # 設定 post 模式
            cmds.skinCluster(nodeList[0], e=True, fnw=True, normalizeWeights=2)
            # 啟動筆刷
            cmds.ArtPaintSkinWeightsToolOptions()
            # 切換到 smooth 模式
            mel.eval('artAttrPaintOperation artAttrSkinPaintCtx Smooth')
            # 設定數值
            mel.eval('artAttrSkinPaintCtx -e -opacity {} `currentCtx`'.format(self.value))
            # 循環骨骼
            jointList = self.jointList if self.jointList else thFindSkinJointF([mesh])
            for joint in jointList:
                mel.eval('setSmoothSkinInfluence {}'.format(joint))
                if self.ifRange:
                    cmds.skinCluster(nodeList[0], e=True, siv=joint)
                for i in range(self.quantity):
                    mel.eval('FloodSurfaces')


class ThJointAxialToWorld:
    """調整末端骨骼軸向到世界"""

    def __init__(self, jointList=None):
        if not jointList:
            jointList = cmds.ls(typ='joint')
        else:
            list_ = cmds.listRelatives(jointList, ad=True, f=True, type='joint') or []
            list_.extend(jointList)
            jointList = list_
        # 找根部 joint
        applyList = []
        for joint in jointList:
            # 判斷有無子物件
            child = cmds.listRelatives(joint, c=True)
            if not child:
                applyList.append(joint)
        # 設定軸向
        len_ = 0
        for joint in applyList:
            # 判斷是否連接 skin node
            ifConSkin = True
            conList = cmds.listConnections(joint) or []
            for n in conList:
                if cmds.nodeType(n) == 'skinCluster':
                    ifConSkin = False
                    break
            if ifConSkin:
                len_ += 1
                cmds.joint(joint, e=True, oj='none', ch=True, zso=True)
        sys.stdout.write('modify joint quantity: {}'.format(len_))


class ThTransformDisplay:
    """變換顯示工具"""

    def __init__(self, selectList, attr='axes', parent=False, type=None):
        applyAttrDict = {'axes': '.displayLocalAxis', 'handles': '.displayHandle'}
        #
        if parent:
            applyFunc = 'cmds.listRelatives(selectList, ad=True, f=True)'
            if type:
                applyFunc = 'cmds.listRelatives(selectList, ad=True, f=True, type=type)'
            parentList = eval(applyFunc) or []
            parentList.extend(selectList)
            selectList = parentList
        #
        applyValue = cmds.getAttr(selectList[0] + applyAttrDict[attr])
        applyValue = False if applyValue else True
        for n in selectList:
            cmds.setAttr(n + applyAttrDict[attr], applyValue)


class ThSelectTypeObject:
    """選擇列別物件"""

    def __init__(self, objs=None, mode='scenes', type='mesh', transform=False):
        self.objs = objs
        self.mode = mode
        self.type = type
        self.transform = transform
        self.result = None
        #
        appDict = {
            'father': self.fatherF, 'select': self.selectF, 'scenes': self.scenesF,
            'history': self.historyF, 'connect': self.connectF}
        self.result = appDict[mode]()
        if not self.result:
            return
        if transform:
            if self.ifFatherF():
                self.result = list(set(cmds.listRelatives(self.result, ap=True, f=True)))

    def connectF(self):
        result = []
        for obj in self.objs:
            hisList = cmds.listConnections(obj)
            for his in hisList:
                if cmds.nodeType(his) == self.type:
                    result.append(his)
                    break
        return result

    def historyF(self):
        result = []
        for obj in self.objs:
            hisList = cmds.listHistory(obj)
            for his in hisList:
                if cmds.nodeType(his) == self.type:
                    result.append(his)
                    break
        return result

    def selectObjsF(self):
        cmds.select(self.result, r=True)

    def ifFatherF(self):
        father = cmds.listRelatives(self.result[0], ap=True, f=True)
        if father:
            child = cmds.listRelatives(father[0], s=True, f=True)
            if child:
                if cmds.nodeType(child[0]) == self.type:
                    return True
                else:
                    return False
            else:
                return False
        else:
            return False

    def scenesF(self):
        return cmds.ls(type=self.type)

    def fatherF(self):
        objList = []
        for obj in self.objs:
            if cmds.nodeType(obj) == self.type:
                objList.append(obj)
            list_ = cmds.listRelatives(obj, ad=True, typ=self.type, f=True)
            if list_:
                objList.extend(list_[::-1])
        return objList

    def selectF(self):
        typeList = thTypeF(self.objs)
        objList = []
        for i, obj in enumerate(self.objs):
            if typeList[i] == self.type:
                objList.append(obj)
        return objList


class ThSoftToSkin:
    def __init__(self, joint, sel, useOm2=False, scaleRange=1):
        self.joint = joint
        self.sel = sel
        self.useOm2 = useOm2
        self.scaleRange = scaleRange
        #
        self.mesh = sel[0].split('.')[0]

    def applyF(self):
        if self.useOm2:
            self.cwa = ThCopyWeightApi()
            self.cwa.getWeightDataF(self.mesh)
            try:
                self._setOm2F(self.joint)
                self.cwa.setWeightDataF()
            except RuntimeError:
                cmds.warning(ThLanguage.tr('對象與此方法不兼容!'))
        else:
            self._setF(self.joint)
        cmds.select(self.joint, r=True)

    def batchApplyF(self):
        # 找子骨骼
        jointList = cmds.listRelatives(self.joint, ad=True, type='joint')[::-1]
        # 獲取要設定的骨骼
        useJointList = [self.joint] + jointList[:-1]
        # 每根骨骼的距離
        disList = []
        for n in jointList:
            disList.append(cmds.getAttr(n + '.tx'))
        jointDisList = []
        for i, n in enumerate(useJointList):
            jointDisList.append(sum(disList[i:]))
        # 開啟 soft
        cmds.softSelect(e=True, softSelectEnabled=True)
        cmds.softSelect(e=True, softSelectCurve='0,1,0,1,0,1,0,1,1')
        # 執行
        if self.useOm2:
            self.cwa = ThCopyWeightApi()
            self.cwa.getWeightDataF(self.mesh)
            for i, n in enumerate(useJointList):
                cmds.softSelect(e=True, softSelectDistance=jointDisList[i] * self.scaleRange)
                cmds.select(self.sel, r=True)
                self._setOm2F(n)
            self.cwa.setWeightDataF()
        else:
            for i, n in enumerate(useJointList):
                cmds.softSelect(e=True, softSelectDistance=jointDisList[i] * self.scaleRange)
                cmds.select(self.sel, r=True)
                self._setF(n)
        cmds.select(self.joint, r=True)

    def _setF(self, joint):
        skinNode = thFindSkinNodeF([self.mesh])[0]
        richSel = om2.MGlobal.getRichSelection()
        richSelList = richSel.getSelection()
        path, component = richSelList.getComponent(0)
        componentFn = om2.MFnSingleIndexedComponent(component)
        # 使用進度條
        size = componentFn.getCompleteData()
        progressBar = ThUiProgressBar(1)
        progressBar.show()
        progressBar.setStratF(0, 'Vertex', size)
        # 設置權重
        for i in range(0, size):
            progressBar.setFrameF(0)
            weight = componentFn.weight(i)
            v = componentFn.element(i)
            w = weight.influence
            #
            vtx = '{}.vtx[{}]'.format(self.mesh, v)
            cmds.skinPercent(skinNode, vtx, tv=[joint, w])
        progressBar.close()

    def _setOm2F(self, joint):
        richSel = om2.MGlobal.getRichSelection()
        richSelList = richSel.getSelection()
        path, component = richSelList.getComponent(0)
        componentFn = om2.MFnSingleIndexedComponent(component)
        # 獲取值
        idList = []
        idListData = []
        size = componentFn.getCompleteData()
        for i in range(0, size):
            weight = componentFn.weight(i)
            idList.append(componentFn.element(i))
            idListData.append(weight.influence)
        # 設定權重
        self.cwa.editWeightDataF(idList, idListData, joint, findUnLockJoint=True)


class ThReconstructionParentOld:
    def __init__(self, list_=None, system='ThReconstructionParentOld_data', isSaveAttr=False):
        """重做 parent"""
        self.list_ = list_
        self.system = system
        self.isSaveAttr = isSaveAttr
        #
        self.data = {'layout': [], 'pose': []}

    def getParentF(self):
        """獲取數據"""
        if not self.list_:
            return
        # 判斷有無重複名稱
        repeatList = []
        for n in self.list_:
            if '|' in n:
                repeatList.append(n)
        if repeatList:
            cmds.select(repeatList, r=True)
            cmds.warning(
                ThLanguage.tr('程序未執行，選擇物件中包含重複名稱!'))
            return
        # 獲取 list_ 父物件
        dataList = []
        for n in self.list_:
            father = cmds.listRelatives(n, p=True, f=True)
            if father:
                dataList.append([n, father[0]])
            else:
                dataList.append([n, None])
        #
        self.data['layout'] = dataList
        #
        return dataList

    def setParentF(self, data):
        """設定數據"""
        for k, v in data:
            if v is None:
                continue
            try:
                cmds.parent(k, v)
            except:
                pass

    def applyF(self):
        # 創建數據保存
        if not cmds.objExists(self.system):
            # 獲取數據
            self.getParentF()
            # 保存當前姿勢
            if self.isSaveAttr:
                attrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
                soad = ThSaveObjsAttrData(objs=self.list_, attrList=attrList)
                soad.saveF()
                self.data['pose'] = soad.data
            # 保存
            gsd = ThGrpSaveData(self.system)
            gsd.setF(self.data)
            # 解除父子關係
            for k, v in self.data['layout']:
                if v:
                    cmds.parent(k, w=True)
            cmds.select(self.list_, r=True)
        else:
            self.data = ThGrpSaveData(self.system).getF()
            # 設定數據
            self.setParentF(self.data['layout'])
            # 回到保存姿勢
            if self.isSaveAttr:
                soad = ThSaveObjsAttrData(data=self.data['pose'])
                soad.redoSaveF()
            #
            cmds.delete(self.system)
            cmds.select([n[0] for n in self.data['layout']], r=True)

    def selectF(self):
        if cmds.objExists(self.system):
            self.data = ThGrpSaveData(self.system).getF()
            cmds.select([n[0] for n in self.data['layout']], r=True)


class ThReconstructionParent:
    def __init__(self, list_=None, system='ThReconstructionParent_data', isSaveAttr=False):
        """重做 parent"""
        self.list_ = list_
        self.system = system
        self.isSaveAttr = isSaveAttr
        #
        self.data = {'layout': [], 'pose': []}
        self.sysSets = self.system + '_sets'

    def getParentF(self):
        """獲取數據"""
        if not self.list_:
            return
        # 獲取 list_ 父物件
        dataList = []
        for n in self.list_:
            father = cmds.listRelatives(n, p=True, f=True)
            doSets = cmds.sets(n)
            if father:
                parentSets = cmds.sets(father)
                cmds.sets([doSets, parentSets], add=self.sysSets)
                dataList.append([doSets, parentSets])
            else:
                dataList.append([doSets, None])
        #
        self.data['layout'] = dataList
        #
        return dataList

    def setParentF(self):
        """設定數據"""
        for k, v in self.data['layout']:
            if v is None:
                continue
            #
            father = cmds.listRelatives(cmds.sets(k, q=True), p=True)  # 骨骼若做縮放會生成 grp 要刪除
            #
            cmds.parent(cmds.sets(k, q=True), cmds.sets(v, q=True)[0])
            #
            if father:
                cmds.delete(father)

    def applyF(self):
        # 創建數據保存
        if not cmds.objExists(self.system):
            #
            cmds.select(cl=True)
            self.sysSets = cmds.sets(n=self.sysSets)
            # 獲取數據
            self.getParentF()
            # 保存當前姿勢
            if self.isSaveAttr:
                attrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
                soad = ThSaveObjsAttrData(objs=self.list_, attrList=attrList)
                soad.saveF()
                self.data['pose'] = soad.data
            # 保存
            gsd = ThGrpSaveData(self.system)
            gsd.setF(self.data)
            # 解除父子關係
            for k, v in self.data['layout']:
                if v:
                    cmds.parent(cmds.sets(k, q=True), w=True)
            #
            cmds.select([cmds.sets(n[0], q=True)[0] for n in self.data['layout']], r=True)
        else:
            self.data = ThGrpSaveData(self.system).getF()
            # 設定數據
            self.setParentF()
            # 回到保存姿勢
            if self.isSaveAttr:
                soad = ThSaveObjsAttrData(data=self.data['pose'])
                soad.redoSaveF()
            #
            cmds.delete(self.system)
            cmds.select([cmds.sets(n[0], q=True)[0] for n in self.data['layout']], r=True)
            #
            cmds.delete(xx for x in self.data['layout'] for xx in x)
            if cmds.objExists(self.sysSets):
                cmds.delete(self.sysSets)

    def selectF(self):
        cmds.select(self.getJointListF(), r=True)

    def getJointListF(self):
        if cmds.objExists(self.system):
            self.data = ThGrpSaveData(self.system).getF()
            jointList = [cmds.sets(n[0], q=True)[0] for n in self.data['layout']]
            return jointList
        else:
            return []


class ThSelectWeightVtx:
    def __init__(self):
        """回傳 weight 不為 1 的頂點"""
        # add
        self.sel = cmds.ls(sl=True, fl=True)
        self.joint = []
        self.mesh = []
        self.vtxList = []
        # app
        self._analysisF()
        self._setF()

    def _analysisF(self):
        # 排除名稱有 '.'
        for i, s in enumerate(self.sel):
            if '.' in s:
                self.vtxList.append(s)
            else:
                type = cmds.nodeType(s)
                if type == 'joint':
                    self.joint.append(s)
                else:
                    self.mesh.append(s)
        # 尋找 skin node
        mesh = None
        if self.vtxList:
            mesh = self.vtxList[0].split('.')[0]
        else:
            mesh = self.mesh[0]
            # 判斷 mesh vertex 數量
            vertexNum = cmds.polyEvaluate(mesh, v=True)
            for i in range(vertexNum):
                self.vtxList.append('{}.vtx[{}]'.format(mesh, i))
        self.skinNode = thFindSkinNodeF([mesh])[0]

    def _setF(self):
        newVtx = []
        for vtx in self.vtxList:
            # 讀取 vetex weight
            weight = cmds.skinPercent(self.skinNode, vtx, t=self.joint[0], q=True, v=True)
            # 如果 weight 小於 1 就保存
            if 0 < weight < 1:
                newVtx.append(vtx)
        cmds.select(newVtx, r=True)


class ThLockJointWeight:
    def __init__(self, objects, mode):
        """鎖定骨骼權重編輯.
        :type mode: str
            'lock' | 'nulock'
        """
        self.objects = objects
        self.mode = mode
        #
        self._analysisF()
        self._addJointF()
        self._setF()
        # 選擇物件中，有 vtx 就選擇
        if self.ifVtx:
            cmds.select(objects, r=True)
        else:
            cmds.select(self.meshList, r=True)

    def _analysisF(self):
        """分析選擇物件"""
        self.meshList = []
        self.jointList = []
        # 如果選擇的物件中有 vtx
        # 就只採用前中一個 mesh
        mesh = None
        self.ifVtx = False  # 選擇物件中，有無 vtx
        for obj in self.objects:
            if '.' in obj:
                mesh = obj.split('.')[0]
                self.ifVtx = True
                break
        if mesh:
            self.meshList.append(mesh)
        else:
            typeList = thTypeF(self.objects)
            for i, type in enumerate(typeList):
                if type == 'mesh':
                    self.meshList.append(self.objects[i])
                elif type == 'joint':
                    self.jointList.append(self.objects[i])

    def _addJointF(self):
        self.skinJoints = []
        for m in self.meshList:
            # 找 joints
            skinJoints = thFindSkinJointF([m])
            self.skinJoints.extend(skinJoints)
            # 如果 joint 不在列表 就添加
            for j in self.jointList:
                if not j in skinJoints:
                    cmds.skinCluster(m, e=True, wt=0, ai=j)
                    self.skinJoints.append(j)

    def _setF(self):
        # 找 skin node
        skinList = thFindSkinNodeF(self.meshList)
        # 規格化權重
        for j in self.skinJoints:
            cmds.setAttr(j + '.liw', 0)
        for i, skin in enumerate(skinList):
            if cmds.getAttr(skin + '.normalizeWeights') != 1:
                cmds.setAttr(skin + '.normalizeWeights', 1)
                cmds.skinPercent(skin, self.meshList[i], normalize=True)
        # 產生設定資料
        app = True if self.mode == 'lock' else False
        appDict = {}
        for j in self.skinJoints:
            appDict[j] = app
        for j in self.jointList:
            appDict[j] = False if appDict[j] else True
        # set
        for j in self.skinJoints:
            try:
                cmds.setAttr(j + '.liw', appDict[j])
            except RuntimeError:
                pass


class ThCopySkinAndWeight:
    def __init__(self, refList, objList):
        """複製 skin 與 weight"""
        self.refList = refList
        self.objList = objList
        #
        self.refSize = len(self.refList)
        self.objSize = len(self.objList)

    def copySkinF(self):
        """複製 skin"""
        # 如果不是兩個列表要做對應的話
        # 直接找 refList 的 joints skin objList
        if self.refSize > 1 and self.objSize == 1 or self.refSize == 1 and self.objSize > 1:
            # 找 ref 的 joint
            joints = thFindSkinJointF(self.refList)
            for i, obj in enumerate(self.objList):
                # 找 obj 的 skin node
                skinNode = thFindSkinNodeF([obj])
                if joints and not skinNode:
                    # skin obj
                    skinNode = cmds.skinCluster(joints, obj, mi=5, dr=4.0, tsb=True)
        elif self.refSize == self.objSize:
            for i, ref in enumerate(self.refList):
                joints = thFindSkinJointF([ref])
                skinNode = thFindSkinNodeF([self.objList[i]])
                if joints and not skinNode:
                    skinNode = cmds.skinCluster(joints, self.objList[i], mi=5, dr=4.0, tsb=True)
        return skinNode[0]

    def copyWeightF(self, mode='closestJoint'):
        """複製 weight"""
        # 如果使用 uv 模式
        if mode == 'uv':
            refUv = cmds.polyUVSet(self.refList, q=True, cuv=True)
            objUv = cmds.polyUVSet(self.objList, q=True, cuv=True)
            if self.refSize > 1 and self.objSize == 1:
                sys.stdout.write(ThLanguage.tr('無法使用此模式!'))
                return
            elif self.refSize == self.objSize:
                for i, obj in enumerate(self.objList):
                    cmds.copySkinWeights(
                        self.refList[i], obj, uv=[refUv[i], objUv[i]], nm=True,
                        sa='closestPoint', ia='closestJoint')
            elif self.refSize == 1 and self.objSize > 1:
                for i, obj in enumerate(self.objList):
                    cmds.copySkinWeights(
                        self.refList[0], obj, uv=[refUv[0], objUv[i]], nm=True,
                        sa='closestPoint', ia='closestJoint')
        elif mode == 'closestJoint':
            if self.refSize > 1 and self.objSize == 1:
                cmds.copySkinWeights(
                    self.refList, self.objList[0], nm=True, sa='closestPoint', ia='closestJoint')
            elif self.refSize == self.objSize:
                for i, obj in enumerate(self.objList):
                    cmds.copySkinWeights(
                        self.refList[i], obj, nm=True, sa='closestPoint', ia='closestJoint')
            elif self.refSize == 1 and self.objSize > 1:
                for obj in self.objList:
                    cmds.copySkinWeights(
                        self.refList[0], obj, nm=True, sa='closestPoint', ia='closestJoint')
        elif mode == 'oneToOne':
            if self.refSize > 1 and self.objSize == 1:
                cmds.copySkinWeights(
                    self.refList, self.objList[0], nm=True, sa='closestPoint', ia='oneToOne')
            elif self.refSize == self.objSize:
                for i, obj in enumerate(self.objList):
                    cmds.copySkinWeights(
                        self.refList[i], obj, nm=True, sa='closestPoint', ia='oneToOne')
            elif self.refSize == 1 and self.objSize > 1:
                for obj in self.objList:
                    cmds.copySkinWeights(
                        self.refList[0], obj, nm=True, sa='closestPoint', ia='oneToOne')
        elif mode == 'name':
            if self.refSize > 1 and self.objSize == 1:
                cmds.copySkinWeights(
                    self.refList, self.objList[0], nm=True, sa='closestPoint', ia='name')
            elif self.refSize == self.objSize:
                for i, obj in enumerate(self.objList):
                    cmds.copySkinWeights(
                        self.refList[i], obj, nm=True, sa='closestPoint', ia='name')
            elif self.refSize == 1 and self.objSize > 1:
                for obj in self.objList:
                    cmds.copySkinWeights(
                        self.refList[0], obj, nm=True, sa='closestPoint', ia='name')

    def setMaxInfluencesF(self):
        # set ref max influences
        skinNode = thFindSkinNodeF([self.refList[0]])[0]
        inf = cmds.getAttr(skinNode + '.maxInfluences')
        for obj in self.objList:
            objSkinNode = thFindSkinNodeF([obj])[0]
            cmds.setAttr(objSkinNode + '.maxInfluences', inf)
