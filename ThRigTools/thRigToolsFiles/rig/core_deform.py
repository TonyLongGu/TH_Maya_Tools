# -*- coding:utf-8 -*-
"""rig deform：ThAttrLockManager／ThBlendShapeCleaner／ThReSkinAndBs／ThSmoothAnimCv／ThBackMocapRotate／ThPtInpObjChangeEx／ThEditBlendShape／ThEditBlendShapeWrap／ThSplitMeshPlane／ThShootAttrAnim／ThSetMeshPoint／ThSkinSplitBlendShape／ThDynamicsCtrl／ThConnDynNode／ThExtrudeJoint／ThAffectSystemList／ThAffectSystem／ThRandSelect（階段 2 批次搬移，原文逐位元搬入）。"""
from .core import *  # noqa: F401,F403

_WRAP_GROUP_NAME = 'ThEditBlendShape_wrapF'


class ThAttrLockManager:
    """解鎖指定物件所有 keyable 屬性，並可還原原始 lock 狀態"""

    def __init__(self, objectList, isUnlockAllAttrs=True):
        self.objectList = objectList
        self.isUnlockAllAttrs = isUnlockAllAttrs
        #
        self.lockState = {}
        #
        self._unlockAllKeyableAttrsF()

    def _unlockAllKeyableAttrsF(self):
        for obj in self.objectList:
            keyableAttrs = cmds.listAttr(obj, keyable=True) or []
            if cmds.nodeType(obj) == 'blendShape':
                keyableAttrs.extend(cmds.listAttr(obj + '.w', m=True) or [])
            #
            for attr in keyableAttrs:
                fullAttr = f"{obj}.{attr}"
                if cmds.objExists(fullAttr):
                    isLocked = cmds.getAttr(fullAttr, lock=True)
                    if isLocked:
                        self.lockState[fullAttr] = cmds.getAttr(fullAttr)
                        if self.isUnlockAllAttrs:
                            cmds.setAttr(fullAttr, lock=False)

    def restoreLocksF(self):
        """還原所有原本被鎖住的屬性狀態"""
        for fullAttr, value in self.lockState.items():
            if cmds.objExists(fullAttr):
                cmds.setAttr(fullAttr, value)
                cmds.setAttr(fullAttr, lock=True)

    @staticmethod
    def transferF(main, objList):
        alm = __class__([main], isUnlockAllAttrs=False)
        for obj in objList:
            for fullAttr, value in alm.lockState.items():
                if cmds.getAttr(fullAttr, lock=True):
                    continue
                #
                attr = fullAttr.split('.')[1]
                objAttr = f"{obj}.{attr}"
                if cmds.objExists(objAttr):
                    cmds.setAttr(objAttr, value)
                    cmds.setAttr(objAttr, lock=True)


class ThBlendShapeCleaner:
    def __init__(self, meshName, blendShapeName):
        self.meshName = meshName
        self.blendShapeName = blendShapeName
        # 斷開連接
        self.dc = ThDisconnectConnect('ThBlendShapeCleaner__init__')
        self.dc.switchF([blendShapeName])

    def roundSmallMorphChangesF(self, round_=2):
        # 獲取基礎網格形狀
        shapes = cmds.listRelatives(self.meshName, shapes=True)
        if not shapes:
            print(f'no shape found for {self.meshName}')
            return
        # 獲取所有 Blend Shape 目標
        targetAttrs = cmds.listAttr(self.blendShapeName + ".w", multi=True)
        if not targetAttrs:
            print(f'no blend shapes found on {self.blendShapeName}')
            return
        # 獲取基礎網格的 MObject
        baseShape = shapes[0]
        sel = om.MSelectionList()
        sel.add(baseShape)
        dagPath = sel.getDagPath(0)
        baseMesh = om.MFnMesh(dagPath)
        # 關閉所有屬性
        for target in targetAttrs: cmds.setAttr(f'{self.blendShapeName}.{target}', 0)
        # 關閉編輯狀態
        cmds.sculptTarget(self.blendShapeName, e=True, target=-1)
        # 循環屬性
        for target in targetAttrs:
            # 設置目標權重為 1.0 以獲取變化後的頂點
            bsAttr = f'{self.blendShapeName}.{target}'
            cmds.setAttr(bsAttr, 1.0)
            targetPoints = baseMesh.getPoints(om.MSpace.kObject)
            newTargetPoints = []
            # 四捨五入
            for _point in targetPoints:
                newTargetPoints.append(
                    om.MPoint(round(_point.x, round_), round(_point.y, round_), round(_point.z, round_), _point.w))
            # 啟用編輯
            targetId = ThEditBlendShape.findIdAttrF(self.blendShapeName, target)
            cmds.sculptTarget(self.blendShapeName, e=True, target=int(targetId[7:-1]))
            # 設置座標
            baseMesh.setPoints(newTargetPoints, om.MSpace.kObject)
            # 關閉編輯
            cmds.sculptTarget(self.blendShapeName, e=True, target=int(targetId[7:-1]))
            #
            cmds.setAttr(bsAttr, 0)
        # 還原連接
        self.dc.switchF()

    def cleanSmallMorphChangesF(self, threshold=0.01):
        # 獲取基礎網格形狀
        shapes = cmds.listRelatives(self.meshName, shapes=True)
        if not shapes:
            print(f'no shape found for {self.meshName}')
            return
        # 獲取所有 Blend Shape 目標
        targetAttrs = cmds.listAttr(self.blendShapeName + ".w", multi=True)
        if not targetAttrs:
            print(f'no blend shapes found on {self.blendShapeName}')
            return
        # 獲取基礎網格的 MObject
        baseShape = shapes[0]
        sel = om.MSelectionList()
        sel.add(baseShape)
        dagPath = sel.getDagPath(0)
        baseMesh = om.MFnMesh(dagPath)
        basePoints = baseMesh.getPoints(om.MSpace.kObject)
        # 關閉所有屬性
        for target in targetAttrs: cmds.setAttr(f'{self.blendShapeName}.{target}', 0)
        # 關閉編輯狀態
        cmds.sculptTarget(self.blendShapeName, e=True, target=-1)
        # 循環屬性
        for target in targetAttrs:
            # 設置目標權重為 1.0 以獲取變化後的頂點
            bsAttr = f'{self.blendShapeName}.{target}'
            cmds.setAttr(bsAttr, 1.0)
            targetPoints = baseMesh.getPoints(om.MSpace.kObject)
            for i in range(len(basePoints)):
                # 修正: 只在變化幅度大於閾值時才保留變形
                if abs(targetPoints[i].x - basePoints[i].x) < threshold:
                    targetPoints[i].x = basePoints[i].x
                if abs(targetPoints[i].y - basePoints[i].y) < threshold:
                    targetPoints[i].y = basePoints[i].y
                if abs(targetPoints[i].z - basePoints[i].z) < threshold:
                    targetPoints[i].z = basePoints[i].z
            # 啟用編輯
            targetId = ThEditBlendShape.findIdAttrF(self.blendShapeName, target)
            targetIndex = int(targetId[7:-1])  # 解析 ID
            cmds.sculptTarget(self.blendShapeName, e=True, target=targetIndex)
            # 設置新頂點數據
            baseMesh.setPoints(targetPoints, om.MSpace.kObject)
            # 關閉編輯
            cmds.sculptTarget(self.blendShapeName, e=True, target=targetIndex)
            #
            cmds.setAttr(bsAttr, 0)
        # 還原連接
        self.dc.switchF()

    @staticmethod
    def appSelCleanSmallMorphChangesF(threshold=0.015):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        typeList = thTypeF(selectList)
        for _sel, _type in zip(selectList, typeList):
            if _type != 'mesh':
                continue
            bsNodeList = thFindBlendShapeNodeF([_sel])
            if not bsNodeList:
                continue
            cleaner = ThBlendShapeCleaner(_sel, bsNodeList[0])
            cleaner.cleanSmallMorphChangesF(threshold=threshold)


class ThReSkinAndBs:
    """重建模型的 BS 與 skin 權重"""

    def __init__(self, meshList, isCopy=False, deleteHisTypeList=['polySmoothFace', 'deleteComponent']):
        self.meshList = meshList
        self.isCopy = isCopy
        self.deleteHisTypeList = deleteHisTypeList
        #
        self.newMeshList = []
        #
        for mesh in self.meshList:
            skinNodeList = thFindSkinNodeF([mesh])
            if not skinNodeList:
                continue
            #
            newMesh = self.reSkinF(mesh)  # 產生新模型與權重
            #
            bsNodeList = thFindBlendShapeNodeF([mesh])
            if bsNodeList:
                self.reBsF(mesh, newMesh, bsNodeList[0])  # 傳遞 BS
            # 傳遞連接
            ThDisconnectConnect().transferF(mesh, [newMesh])
            # 整理
            newSkinNodeList = thFindSkinNodeF([newMesh])
            newBsNodeList = thFindBlendShapeNodeF([newMesh])
            if isCopy:
                # 重命名 skin
                cmds.rename(newSkinNodeList[0], skinNodeList[0] + '#')
                # 重命名 bs
                if newBsNodeList:
                    cmds.rename(newBsNodeList[0], bsNodeList[0] + '#')
                #
                self.deleteComponentF(mesh)
                #
                self.newMeshList.append(newMesh)
            else:
                # 刪除舊模型
                cmds.delete(mesh)
                # 重命名 skin
                cmds.rename(newSkinNodeList[0], skinNodeList[0])
                # 重命名 bs
                if newBsNodeList:
                    cmds.rename(newBsNodeList[0], bsNodeList[0])
                # 重命名新模型
                cmds.rename(newMesh, mesh)
                self.newMeshList.append(mesh)
            # 選擇到新模型
        cmds.select(self.newMeshList, r=True)

    def deleteComponentF(self, mesh):
        if not self.deleteHisTypeList:
            return
        #
        hisList = cmds.listHistory(mesh)
        if not hisList:
            return
        #
        nodeList = []
        for n in hisList:
            for t in self.deleteHisTypeList:
                if cmds.nodeType(n) == t:
                    nodeList.append(n)
        #
        cmds.delete(nodeList)
        return nodeList

    def reBsF(self, mesh, newMesh, bsNode):
        ebsw = ThEditBlendShapeWrap(
            oldObj=mesh,
            newObjList=[newMesh],
            oldObjBs=bsNode,
            mode='blendShape',
            isCorrectionBaseShape=False)
        ebsw.createControlF()
        ebsw.bakeBsF()

    def reSkinF(self, mesh):
        meshParent = cmds.listRelatives(mesh, parent=True)
        jointList = thFindSkinJointF([mesh])
        #
        dts = ThDefToSkin('ThUiToolBoxCommonSkinTools__reSkinF')
        dts.applyF([mesh], jointList, 50, True, False, False, False, 'y')
        # 解除屬性鎖定
        attrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
        for a in attrList:
            cmds.setAttr(f'{dts.newMeshList[0]}.{a}', lock=False)
        # parent
        if meshParent:
            cmds.parent(dts.newMeshList, meshParent[0])
        else:
            cmds.parent(dts.newMeshList, w=True)
        # 鎖定屬性
        for a in attrList:
            cmds.setAttr(f'{dts.newMeshList[0]}.{a}', lock=True)
        #
        cmds.delete(dts.systemName)
        newMesh = cmds.rename(dts.newMeshList[0], f'{mesh}#')
        cmds.hide(mesh)
        #
        return newMesh


class ThSmoothAnimCv:
    def __init__(self, timeSlider=None):
        self.timeSlider = timeSlider
        # 獲取曲線屬性列表
        self._getCvF()

    def _getCvF(self):
        """獲取曲線屬性列表"""
        self.selCvList = cmds.keyframe(q=True, name=True, sl=True)
        if self.selCvList == None:
            cmds.warning(tr('rig.core_deform.th_smooth_anim_cv.please_select_animation_curve_before_apply'))
            return
        # 範圍
        if self.timeSlider == 'play':
            self.staet = int(cmds.playbackOptions(q=True, min=True))
            self.end = int(cmds.playbackOptions(q=True, max=True))
        else:
            cvData = cmds.keyframe(self.selCvList[0], q=True, timeChange=True, sl=True)
            self.staet = cvData[0]
            self.end = cvData[-1]

    def smoothF(self, strongValue=1, keepValue=1):
        """
        :type strongValue: int 循環次數
        :type keepValue: float 設定值乘數
        """
        for cv in self.selCvList:
            for k in range(int(strongValue)):
                # 時間滑塊中鍵的值
                cvValueList = cmds.keyframe(
                    cv, q=True, time=(self.staet, self.end), valueChange=True)
                # 時間滑塊中鍵的時間值
                cvTimeList = cmds.keyframe(cv, q=True, time=(self.staet, self.end), timeChange=True)
                # 排除開頭及結尾
                newCvValueList = [cvValueList[0]]
                # 循還值
                for i in range(1, len(cvValueList) - 1):
                    now = cvValueList[i]
                    past = cvValueList[i - 1]
                    future = cvValueList[i + 1]
                    # 計算新值
                    average = (now + past + future) / 3
                    deviation = average - now
                    newValue = now + (deviation * keepValue)
                    newCvValueList.append(newValue)
                newCvValueList.append(cvValueList[-1])
                # 設定 key
                for i in range(len(newCvValueList) - 1):
                    try:
                        cmds.keyframe(
                            cv, e=True, time=(cvTimeList[i],), valueChange=newCvValueList[i])
                    except:
                        pass

    def filterCurveF(self, timeTolerance=.06):
        selectList = cmds.ls(sl=True)
        for cv in self.selCvList:
            cmds.filterCurve(cv, s=self.staet, e=self.end, filter='simplify', tto=timeTolerance)
            cmds.bakeResults(cv, sb=1, osr=1, t=(self.staet, self.end), pok=1, sac=0)
        cmds.select(selectList, r=True)


class ThBackMocapRotate:
    def __init__(self, objectList, timeRange=None):
        # 讀取時間範圍
        if timeRange is None:
            timeRange = thGetObjAnimRangeF(objectList)
            if timeRange is None:
                sys.stdout.write('not find key node!')
                return
        # 控制器移出動畫層
        animLayerList = cmds.ls(type='animLayer')
        mel.eval(
            'layerEditorRemoveObjectsAnimLayer({}, {})'.format(
                thListToMelF(objectList), thListToMelF(animLayerList)))
        #
        range_ = (timeRange[1] - timeRange[0])
        cmds.currentTime(timeRange[0])
        data = {}
        for i in range(range_ + 1):
            time = timeRange[0] + i
            data[time] = {x: cmds.xform(x, q=True, ws=True, m=True) for x in objectList}
            cmds.currentTime(time)
        # 關閉自動 key
        cmds.autoKeyframe(state=0)
        for time, d in data.items():
            for obj, value in d.items():
                cmds.xform(obj, ws=True, m=value)
            cmds.setKeyframe(objectList, t=time)
        cmds.select(objectList, r=True)


class ThPtInpObjChangeEx:
    """列表屬性驅動 0 到 1 屬性值"""

    def __init__(self, inpObjList, attrList=None):
        self.inpObjList = inpObjList
        self.attrList = attrList
        # 獲取物件與屬性
        self.inpObjAttrList = []
        self.startData = {}
        self.endData = {}
        #
        self.inpAttrListF(self.attrList)

    def inpAttrListF(self, attrList=None):
        self.inpObjAttrList = []
        self.attrList = attrList
        #
        for n in self.inpObjList:
            if attrList:
                list_ = attrList
            else:
                list_ = cmds.listAttr(
                    n, m=True, k=True, r=True, se=True, v=True, w=True, c=True, u=True)
            #
            objList = [f'{n}.{nn}' for nn in list_ if not '.' in nn]
            self.inpObjAttrList.extend(objList)

    def getDataF(self, mode):
        doDict = {'start': self.startData, 'end': self.endData}
        for n in self.inpObjAttrList:
            doDict[mode][n] = round(cmds.getAttr(n), 3)

    def printF(self, objAttr, ifEx=True, mode='multipli', isPrint=False):
        # 去除不變數據
        doDict = {}
        for k, v in self.startData.items():
            if v == self.endData[k]:
                continue
            doDict[k] = v
        # 算試
        exList = []
        reNameList = []
        for k, v in doDict.items():
            oldValue = k
            oldMin = self.startData[k]
            oldMax = self.endData[k]
            oldRange = oldMax - oldMin
            exList.append('clamp(0,1,({}-({}))/{})'.format(oldValue, oldMin, oldRange))
            #
            spName = oldValue.split('.')
            reName = '{}_{}_{}{}'.format(
                spName[0],
                spName[1],
                'n' if oldRange < 0 else '',
                str(abs(oldRange)).replace('.', '_'))
            reNameList.append(reName)
        #
        if mode == 'multipli':
            ex = '{} = ({});'.format(objAttr, '*'.join(exList))
        else:
            ex = '{} = ({})/{};'.format(objAttr, '+'.join(exList), len(doDict))
        #
        newName = '{}'.format('__'.join(reNameList))
        # 是否打印
        if isPrint:
            sys.stdout.write(ex + '\n')
            sys.stdout.write(newName)
            #
            cb = QtWidgets.QApplication.clipboard()
            cb.setText(newName)
        # ex
        if ifEx:
            cmds.expression(s=ex)
            # 如果是 bs 直接修改屬姓名
            spObjAttr = objAttr.split('.')
            if (cmds.nodeType(spObjAttr[0]) == 'blendShape' and
                    not cmds.attributeQuery(newName, node=spObjAttr[0], exists=True)):
                id_ = ThEditBlendShape.findIdAttrF(spObjAttr[0], spObjAttr[1])
                cmds.aliasAttr(newName, '{}.{}'.format(spObjAttr[0], id_))


class ThEditBlendShape:
    @staticmethod
    def _weightAttrListF(node):
        """回傳 blendShape 所有 target 的顯示名（w 的 alias 清單）。"""
        return cmds.listAttr('{}.w'.format(node), m=True) or []

    @staticmethod
    def _findBlendShapeNodeF(mesh):
        """找 mesh 歷史上的第一個 blendShape 節點；沒有時回傳 None。"""
        nodeList = thFindBlendShapeNodeF([mesh])
        return nodeList[0] if nodeList else None

    @staticmethod
    def _targetIndexF(node, attr):
        """找 attr 對應的 target 索引（int）；找不到回傳 None。"""
        id_ = __class__.findIdAttrF(node, attr)
        return int(id_[7:-1]) if id_ else None

    @staticmethod
    def _duplicateMeshF(mesh):
        """複製模型（全工具統一的 duplicate 參數）。"""
        return cmds.duplicate(mesh, rr=True, rc=True)[0]

    @staticmethod
    def delAttrF(node, attr):
        """刪除屬性"""
        index = __class__._targetIndexF(node, attr)
        if index is not None:
            mel.eval('blendShapeDeleteTargetGroup("{}", "{}")'.format(node, index))

    @staticmethod
    def scaleWeightF(mesh, bsNode, scale, attrList):
        """縮放權重"""
        # 斷開 bs 連接
        dcSys = 'ThEditBlendShape_scaleWeightF_ThDisconnectConnect'
        dc = ThDisconnectConnect(dcSys)
        dc.switchF([bsNode], attrList)
        # 關閉 bs 編輯狀態
        __class__.offEditF([bsNode])
        for attr in attrList:
            # 設定值
            nodeAttr = '{}.{}'.format(bsNode, attr)
            value = cmds.getAttr(nodeAttr)
            cmds.setAttr(nodeAttr, scale)
            # 複製模型
            newMesh = __class__._duplicateMeshF(mesh)
            # 設定值
            cmds.setAttr(nodeAttr, 1)
            # 開啟編輯
            bsAttrId = __class__._targetIndexF(bsNode, attr)
            cmds.sculptTarget(bsNode, e=True, target=bsAttrId)
            # 頂點數值傳遞
            ThSetMeshPoint().applyF(newMesh, mesh)
            # 關閉編輯
            cmds.sculptTarget(bsNode, e=True, target=bsAttrId)
            # 回復原數據
            cmds.setAttr(nodeAttr, value)
            # 刪除複製模型
            cmds.delete(newMesh)
        # 還原連接
        dc.switchF()
        cmds.select(cl=True)

    @staticmethod
    def isSkinWeightCreateJointF(node, mesh):
        """依據 skin 權重設定 blend(創建 joint)"""
        attrList = __class__._weightAttrListF(node)
        moveTy = 0
        jointList = []
        for attr in attrList:
            joint = thSelCreateJointF(mesh)
            sysName = 'SW_{}'.format(attr)
            if cmds.objExists(sysName):
                cmds.delete(joint)  # 清掉剛建的 joint，不留殘骸
                cmds.warning(
                    tr('rig.core_deform.th_edit_blend_shape.there_is_a_name_of_this_specification_in_the_sce'))
                return
            joint = cmds.rename(joint, sysName)
            jointList.append(joint)
            cmds.move(0, moveTy, 0, joint, r=True)
            moveTy += 1
        cmds.skinCluster(jointList + [mesh], mi=5, dr=4.0, tsb=True)

    @staticmethod
    def isSkinWeightF(node, mesh):
        """依據 skin 權重設定 blend 權重(設定權重)"""
        cwa = ThCopyWeightApi()
        cwa.getWeightDataF(mesh, True)
        for joint, weightList in cwa.dataDict.items():
            joint = joint.replace('SW_', '')
            bsId = __class__._targetIndexF(node, joint)
            for vtx, weight in enumerate(weightList):
                cmds.setAttr(
                    '{}.inputTarget[0].inputTargetGroup[{}].targetWeights[{}]'.format(
                        node, bsId, vtx), weight)

    @staticmethod
    def createBlendShapeF(objects=None, delHis=False, editShape=False, data=1):
        """創建 blend shape node"""
        selectList = objects if objects else cmds.ls(sl=True)
        if not selectList:
            return
        #
        if delHis:
            bsNodeList = thFindBlendShapeNodeF([selectList[-1]])
            if bsNodeList:
                cmds.delete(bsNodeList)
        #
        node = cmds.blendShape(selectList, automatic=True)[0]
        #
        for i in range(len(selectList) - 1):
            cmds.setAttr('{}.w[{}]'.format(node, i), data)
        #
        if editShape:
            cmds.sculptTarget(node, e=True, target=0)
        return node

    @staticmethod
    def baseShapeF(meshList, isClearChShapeNode=True):
        """獲取 base mesh"""
        newMeshList = []
        for mesh in meshList:
            his = cmds.listHistory(mesh)
            typeList = ['blendShape', 'skinCluster']
            defList = cmds.ls(his, type=typeList)
            for n in defList:
                cmds.setAttr(n + '.envelope', 0)
            newMesh = __class__._duplicateMeshF(mesh)
            newMeshList.append(newMesh)
            for n in defList:
                cmds.setAttr(n + '.envelope', 1)
            # unlock
            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
                cmds.setAttr('{}.{}'.format(newMesh, attr), lock=False, keyable=True)
        # 刪除多餘 shape
        if isClearChShapeNode:
            ThClearChShapeNode(newMeshList)
        return newMeshList

    @staticmethod
    def differenceSkinF(skinMesh, baseMesh, changeMesh):
        """獲取差異"""
        skinNode = thFindSkinNodeF([skinMesh])
        if not skinNode:
            cmds.warning(tr('rig.core_deform.th_edit_blend_shape.requires_skin_node'))
        # 創建 blend
        shapeNode = __class__.createBlendShapeF(objects=[baseMesh, skinMesh], editShape=True)
        # 數值傳遞
        ThSetMeshPoint().applyF(changeMesh, skinMesh)
        # 複製
        newShape = __class__._duplicateMeshF(baseMesh)
        # 刪除
        cmds.delete(shapeNode)
        return newShape

    @staticmethod
    def differenceF(baseMesh, stratMesh, endMesh, ifCopy=True):
        """減去"""
        node = cmds.blendShape([endMesh, stratMesh, baseMesh], automatic=True)[0]
        cmds.setAttr(node + '.w[0]', 1)
        cmds.setAttr(node + '.w[1]', -1)
        new = None
        if ifCopy:
            new = __class__._duplicateMeshF(baseMesh)
            cmds.delete(node)
        else:
            new = baseMesh
            cmds.delete(baseMesh, ch=True)
        return new

    @staticmethod
    def findIdF(node):
        """找可用 ID"""
        attrList = cmds.aliasAttr(node, q=True)
        attrList = attrList[1::2] if attrList else None
        idList = [int(n.strip('weight')[1:-1]) for n in attrList] if attrList else []
        #
        index = 0
        for i in idList:
            if not index in idList:
                break
            index += 1
        return index

    @staticmethod
    def findIdAttrF(node, attr):
        """找屬性的 ID.
        :return: str 'weight[...]'
        """
        attrIdList = cmds.aliasAttr(node, q=True)
        if not attrIdList:
            return
        attrList = attrIdList[0::2]
        idList = attrIdList[1::2]
        if not attr in attrList:
            return
        #
        index = attrList.index(attr)
        return idList[index]

    @staticmethod
    def ctrlF(node, base, target, ctrl, mode='up', ctrlMode='addAndCtrl'):
        """連接控制器.
        :type mode: str
            'up' | 'dn' | 'left' | 'right'
            'upLeft' | 'upRight' | 'dnLeft' | 'dnRight'
        :type ctrlMode: str 'addAndCtrl' | 'ctrl'
        """
        # 判斷要用 add 還是從 node 的 attr 控制
        newName = '{}_{}'.format(ctrl, mode)
        if ctrlMode == 'addShape':
            # rename
            newName = cmds.rename(target, newName)
            # add
            __class__.addF(node, base, [newName])
        elif ctrlMode == 'fromAttr':
            if not cmds.attributeQuery(newName, node=node, exists=True):
                id_ = __class__.findIdAttrF(node, target)
                cmds.aliasAttr(newName, '{}.{}'.format(node, id_))
        # ex
        ex = None
        if mode in ['up', 'dn', 'left', 'right']:
            axial = {'up': ['', 'ty'], 'dn': ['-', 'ty'], 'left': ['-', 'tx'], 'right': ['', 'tx']}
            ex = '{}.{} = clamp(0,1,{}{}.{});'
            ex = ex.format(node, newName, axial[mode][0], ctrl, axial[mode][1])
        else:
            axial = {
                'upLeft': ['', '-'], 'upRight': ['', ''], 'dnLeft': ['-', '-'],
                'dnRight': ['-', '']}
            ex = '{0}.{1} = clamp(0,1,{2}{3}.ty) * clamp(0,1,{4}{3}.tx);'
            ex = ex.format(node, newName, axial[mode][0], ctrl, axial[mode][1])
        cmds.expression(n=newName + '_EX#', s=ex)
        cmds.select(ctrl, r=True)

    @staticmethod
    def findSelectListIdF():
        sel = cmds.optionVar(q='blendShapeEditorTreeViewSelection')
        # 沒開過 blendShape 編輯器時 optionVar 回 0，空選取回 ''
        if not isinstance(sel, (list, tuple)) or not sel:
            return []
        sel = list(set(sel))
        while '' in sel:
            sel.remove('')
        while '0' in sel:
            sel.remove('0')
        if not sel:
            return []
        sel = sel[0].split('/')
        while '' in sel:
            sel.remove('')
        return sel

    @staticmethod
    def findSelectListIdAttrOneF():
        selList = __class__.findSelectListIdF()
        if not selList:
            return
        sel = selList[0]
        node, id_ = sel.split('.')
        attrID = 'weight[{}]'.format(id_)
        #
        attrIdList = cmds.aliasAttr(node, q=True)
        attrList = attrIdList[0::2]
        idList = attrIdList[1::2]
        index = idList.index(attrID)
        return attrList[index]

    @staticmethod
    def offEditF(bsNodeList=None):
        """關閉編輯狀態"""
        nodeList = bsNodeList if bsNodeList else cmds.ls(type='blendShape')
        for n in nodeList:
            try:
                cmds.sculptTarget(n, e=True, target=-1)
            except:
                pass

    @staticmethod
    def addF(node, base, inpMeshList, data=0, edit=False, nameList=None):
        """添加 shape"""
        indexList = []
        for i, n in enumerate(inpMeshList):
            index = __class__.findIdF(node)
            indexList.append(index)
            cmds.blendShape(node, e=True, t=[base, index, n, 1], w=[index, data])
            if edit:
                cmds.sculptTarget(node, e=True, target=index)
            if nameList:
                if not nameList[i] == n:
                    cmds.aliasAttr(nameList[i], '{}.w[{}]'.format(node, index))
        return indexList

    @staticmethod
    def addShapeF(nodeList, editOn=0, resetWeight=1, name=None):
        for node in nodeList:
            id_ = mel.eval(
                'doBlendShapeAddTarget("{}", 1, 1, "", {}, {}, {{}});'.format(
                    node, editOn, resetWeight))[0]
            if name:
                mel.eval('blendShapeRenameTargetAlias("{}", {}, "{}");'.format(node, id_, name))
        return id_

    @staticmethod
    def getSelectAttrF(mesh=None, bsNode=None, attrs=None):
        """複製出 shape"""
        if mesh is None:
            selects = cmds.ls(sl=True)
            if len(selects) != 2:
                return
            doMesh = selects[1]
        else:
            doMesh = mesh
        doBsNode = bsNode if bsNode else __class__._findBlendShapeNodeF(doMesh)
        if not doBsNode:
            return
        doAttrs = attrs if attrs else thGetMainChannelBoxF()
        # 斷開屬性連接
        dc = ThDisconnectConnect('ThDisconnectConnectData_getSelectAttrF')
        dc.switchF([doBsNode])
        # 關閉所有 attr
        for attr in doAttrs:
            cmds.setAttr('{}.{}'.format(doBsNode, attr), 0)
        # Copy
        newBsMeshList = []
        for i, attr in enumerate(doAttrs):
            if i:
                cmds.setAttr('{}.{}'.format(doBsNode, doAttrs[i - 1]), 0)
            cmds.setAttr('{}.{}'.format(doBsNode, attr), 1)
            # 複製模型
            copyMesh = __class__._duplicateMeshF(doMesh)
            newBsMeshList.append(cmds.rename(copyMesh, attr))
        else:
            cmds.setAttr('{}.{}'.format(doBsNode, attr), 0)
        # 恢復連接
        dc.switchF()
        #
        cmds.select(newBsMeshList, r=True)

    @staticmethod
    def replaceF(mesh, node, target, attr, mode='connect'):
        """替換造型"""
        if not cmds.attributeQuery(attr, node=node, exists=True):
            return
        id_ = __class__._targetIndexF(node, attr)
        if id_ is None:
            return
        shape = cmds.listRelatives(target, f=True, s=True)[0]
        if mode == 'connect':
            cmds.connectAttr(
                f'{shape}.worldMesh[0]',
                f'{node}.inputTarget[0].inputTargetGroup[{id_}].inputTargetItem[6000].inputGeomTarget',
                force=True)
        else:
            cmds.blendShape(node, e=True, t=[mesh, id_, target, 1])  # 屬姓名會被改變，暫時不使用

    @staticmethod
    def resetBlendShapeF(mesh, bsNode=None, deleteNode=True, newObj=None, attrList=None):
        """重建 BS"""
        # 獲取模型 BS 節點
        doBsNode = bsNode if bsNode else __class__._findBlendShapeNodeF(mesh)
        if not doBsNode:
            return
        # 斷開屬性連接
        dc = ThDisconnectConnect('ThDisconnectConnectData_resetBlendShapeF')
        dc.switchF([doBsNode])
        # 解開 lock
        alm = ThAttrLockManager([doBsNode])
        # 關閉所有 attr
        doAttrList = attrList if attrList else __class__._weightAttrListF(doBsNode)
        # 如果要傳給新物件，跳過值不為 0 的 shapes(因應 wrap 工具)
        if newObj:
            doAttrList = [x for x in doAttrList if round(cmds.getAttr(f'{doBsNode}.{x}'), 3) == 0]
        #
        for attr in doAttrList:
            cmds.setAttr(f'{doBsNode}.{attr}', 0)
        # 複製 shapes
        newBsMeshList = []
        for i, attr in enumerate(doAttrList):
            cmds.setAttr(f'{doBsNode}.{attr}', 1)
            newBsMeshList.append(__class__._duplicateMeshF(mesh))  # 複製模型
            cmds.setAttr(f'{doBsNode}.{attr}', 0)
        # 是否刪除 BS node
        doNewObj = newObj if newObj else mesh
        if deleteNode:
            cmds.delete(doBsNode)
            newBsNode = cmds.blendShape(doNewObj, automatic=True, n=doBsNode)[0]  # 創建 BS 節點
            isCreateBsNode = True
        else:
            newBsNode = __class__._findBlendShapeNodeF(doNewObj)  # 找 BS 節點
            if not newBsNode:
                newBsNode = cmds.blendShape(doNewObj, automatic=True)[0]  # 創建 BS 節點
                isCreateBsNode = True
            else:
                isCreateBsNode = False
        #
        if isCreateBsNode:  # 是否是新創建的 BS
            # 添加 BS Atte
            __class__.addF(
                node=newBsNode, base=doNewObj, inpMeshList=newBsMeshList,
                nameList=doAttrList)
        else:
            for i, n in enumerate(doAttrList):
                if cmds.attributeQuery(n, node=newBsNode, exists=True):  # 如果屬性存在就替換 BS
                    __class__.replaceF(doNewObj, newBsNode, newBsMeshList[i], n)
                else:  # 否則添加
                    __class__.addF(
                        node=newBsNode, base=doNewObj, inpMeshList=[newBsMeshList[i]],
                        nameList=[n])
        # 恢復連接
        dc.switchF()
        # 恢復 lock
        alm.restoreLocksF()
        # 傳遞連接
        if doBsNode != newBsNode:
            dc.transferF(doBsNode, [newBsNode])
        cmds.delete(newBsMeshList)

    @staticmethod
    def reBsNameF(setObjList=None, isReSkin=True, isSelect=True):
        objList = setObjList if setObjList else cmds.ls(sl=True)
        if not objList:
            cmds.warning('please select object!')
            return
        for obj in objList:
            objBsList = thFindBlendShapeNodeF([obj])
            for bs in objBsList:
                name = cmds.rename(bs, f'{obj}_bs#')
        # 是否重命名 skin node
        if isReSkin:
            for obj in objList:
                objSkinList = thFindSkinNodeF([obj])
                for objSkin in objSkinList:
                    name = cmds.rename(objSkin, f'{obj}_skin#')
        #
        if isSelect:
            cmds.select(objList, r=True)


class ThEditBlendShapeWrap:
    def __init__(
        self,
        oldObj=None, newObjList=None, oldObjBs=None, attrList=None, mode='wrap',
        isCorrectionBaseShape=True):
        """匹配目標並連接屬性"""
        self.oldObj = oldObj
        self.newObjList = newObjList
        self.oldObjBs = oldObjBs
        self.attrList = attrList
        self.mode = mode
        self.isCorrectionBaseShape = isCorrectionBaseShape  # 統一 oldObj shape

    @staticmethod
    def _readDataF(defData=None):
        """讀取 wrap 資料；defData 有值時沿用原本「先建 group」的行為。"""
        if defData is None:
            return ThGrpSaveData(_WRAP_GROUP_NAME).getF()
        return ThGrpSaveData(_WRAP_GROUP_NAME, defData=defData).getF()

    @staticmethod
    def _saveDataF(data):
        ThGrpSaveData(_WRAP_GROUP_NAME).setF(data)

    @staticmethod
    def _duplicateF(obj):
        return cmds.duplicate(obj, rr=True, rc=True)[0]

    @staticmethod
    def _parentF(objs):
        cmds.parent(objs, _WRAP_GROUP_NAME)

    @staticmethod
    def _setVisibleF(objs, isVisible):
        thSetShapeAttrF(objs, 'visibility', 1 if isVisible else 0)

    @staticmethod
    def _copyPointsF(sourceMesh, targetMesh):
        """把 sourceMesh 的頂點寫到 targetMesh（工具既有方向）。"""
        ThSetMeshPoint().applyF(sourceMesh, targetMesh)

    @staticmethod
    def _targetPairsF(data):
        """逐筆回傳 (copyNewObj, newObj)，保持 copy 的順序。"""
        return ((n, data['newObjList'][i])
                for i, n in enumerate(data['copyNewObjList']))

    def proximityWrapF(self):
        """創建 wrap 形狀修正"""
        if not self.oldObj or not self.newObjList or not self.oldObjBs:
            return
        data = __class__._readDataF({})
        data['oldObj'] = self.oldObj
        data['oldObjBs'] = self.oldObjBs
        data['newObjList'] = self.newObjList
        data['attrList'] = self.attrList
        if 'isAppProximityWrap' in data or 'isAppCreateControl' in data:
            return
        # 複製 oldObjBs
        copyOldObj = __class__._duplicateF(self.oldObj)
        __class__._parentF(copyOldObj)
        data['copyOldObj'] = copyOldObj
        # 複製 newObjList
        copyNewObjList = [__class__._duplicateF(x) for x in data['newObjList']]
        __class__._parentF(copyNewObjList)
        data['copyNewObjList'] = copyNewObjList
        # 保存
        data['isAppProximityWrap'] = True
        __class__._saveDataF(data)
        __class__._setVisibleF(data['newObjList'] + [data['oldObj']], False)  # 影藏

    def createControlF(self):
        """創建控制"""
        # 讀取 data
        data = __class__._readDataF({})
        # 如果執行過 wrap 就停止
        if 'isAppCreateControl' in data:
            return
        # 如果沒有創建 wrap 形狀修正
        if not 'isAppProximityWrap' in data:
            # 如果沒有輸入參數
            if not self.oldObj or not self.newObjList or not self.oldObjBs:
                return
            #
            data['oldObj'] = self.oldObj
            data['oldObjBs'] = self.oldObjBs
            data['newObjList'] = self.newObjList
            data['attrList'] = self.attrList
        #
        ThEditBlendShape.offEditF([data['oldObjBs']])  # 關閉 BS 編輯狀態
        # 複製 newObjList
        if not 'isAppProximityWrap' in data:
            copyNewObjList = ThEditBlendShape.baseShapeF(data['newObjList'])
            data['copyNewObjList'] = copyNewObjList
            __class__._parentF(copyNewObjList)
        # wrap 方法
        if self.mode == 'wrap':
            cmds.select(data['copyNewObjList'] + [data['oldObj']], r=True)
            mel.eval('doWrapArgList "7" {"1","0","1","2","0","1","0"}')
        elif self.mode == 'proximityWrap':
            # 統一 oldObj shape
            if self.isCorrectionBaseShape:
                ThSetMeshPoint().applyF(inMesh=data['oldObj'], isCorrectionBaseShape=self.isCorrectionBaseShape)
            #
            if 'isAppProximityWrap' in data:
                vtxData = ThSetMeshPoint().getCoordinateF(data['copyOldObj'])  # 保存造型
                __class__._setVisibleF([data['oldObj']], True)  # 顯示
                ThEditBlendShape.createBlendShapeF([data['oldObj'], data['copyOldObj']])  # 創建 BS
                __class__._setVisibleF([data['oldObj']], False)  # 影藏
                ThSetMeshPoint().setCoordinateF(data['copyOldObj'], vtxData)  # 恢復造型
                thCreateProximityWrapF([data['copyOldObj']], data['copyNewObjList'])  # wrap
            else:
                thCreateProximityWrapF([data['oldObj']], data['copyNewObjList'])  # wrap
        elif self.mode == 'blendShape':
            for i, n in enumerate(data['copyNewObjList']):
                # 創建 BS
                bsNode = cmds.blendShape([data['oldObj'], n], automatic=True)[0]
                cmds.setAttr(f'{bsNode}.w[0]', 1)
                #
                ThEditBlendShape.addShapeF([bsNode], 1, 0, n)  # 創建一個新的並開啟編輯狀態
                __class__._copyPointsF(data['newObjList'][i], n)  # 頂點數值傳遞
            ThEditBlendShape.offEditF()  # 關閉編輯狀態
        # 保存
        data['isAppCreateControl'] = True
        __class__._saveDataF(data)
        __class__._setVisibleF(data['newObjList'], False)  # 影藏

    def cancelF(self):
        """撤銷"""
        if not cmds.objExists(_WRAP_GROUP_NAME):
            return
        data = __class__._readDataF()
        cmds.delete(_WRAP_GROUP_NAME)  # 刪除
        if data:
            __class__._setVisibleF(data['newObjList'] + [data['oldObj']], True)  # 顯示

    def bakeBsF(self):
        """烘焙"""
        # 讀取檔案
        if not cmds.objExists(_WRAP_GROUP_NAME):
            return
        #
        data = __class__._readDataF()
        # 如果還沒建立 wrap 就停止執行
        if not 'isAppCreateControl' in data:
            return
        __class__._setVisibleF(data['newObjList'] + [data['oldObj']], True)  # 顯示
        # 重建 BS
        for n, newObj in __class__._targetPairsF(data):
            if 'isAppProximityWrap' in data:
                vtxData = ThSetMeshPoint().getCoordinateF(newObj)  # 保存造型
                __class__._copyPointsF(n, newObj)  # 改變造型
            # 重建 BS
            ThEditBlendShape.resetBlendShapeF(
                mesh=n, bsNode=data['oldObjBs'], deleteNode=False,
                newObj=newObj, attrList=data['attrList'])
            # 恢復造型
            if 'isAppProximityWrap' in data:
                ThSetMeshPoint().setCoordinateF(newObj, vtxData)
        cmds.delete(_WRAP_GROUP_NAME)  # 刪除


class ThSplitMeshPlane:
    """拆分模型平面"""

    def __init__(self, defMesh, quantity=4):
        self.defMesh = defMesh
        self.quantity = quantity

    def createPlaneF(self):
        # 創建 grp
        self.mainGrp = cmds.group(em=True, n='splitMeshToBs_grp#')
        self.mainJointGrp = cmds.group(em=True, n='splitMeshToBsJoint_grp#')
        cmds.parent(self.mainJointGrp, self.mainGrp)
        # 創建 plane
        sy = {2: 1, 4: 3, 6: 5}[self.quantity]
        self.plane = cmds.polyPlane(
            w=1, h=1, sx=3, sy=sy, ax=[0, 0, 1], cuv=2, ch=0, n='splitMeshToBs_plane#')
        cmds.parent(self.plane[0], self.mainGrp)
        # 創建 lattice
        lattice = cmds.lattice(
            self.plane[0], divisions=[2, 2, 2], objectCentered=True, ldv=[2, 2, 2],
            n='splitMeshToBs_lattice#')
        cmds.parent([lattice[1], lattice[2]], self.mainGrp)
        cmds.hide(lattice)
        # 設置大小
        self.size = cmds.xform(self.defMesh, q=True, bb=True)  # xmin ymin zmin xmax ymax zmax
        cmds.move(self.size[0], [f'{lattice[1]}.pt[0][0:1][0]', f'{lattice[1]}.pt[0][0:1][1]'], x=True)
        cmds.move(self.size[3], [f'{lattice[1]}.pt[1][0:1][0]', f'{lattice[1]}.pt[1][0:1][1]'], x=True)
        cmds.move(self.size[1], [f'{lattice[1]}.pt[0:1][0][0]', f'{lattice[1]}.pt[0:1][0][1]'], y=True)
        cmds.move(self.size[4], [f'{lattice[1]}.pt[0:1][1][0]', f'{lattice[1]}.pt[0:1][1][1]'], y=True)
        # cluster/ skin
        self.clusterList = []
        self.jointList = []
        if self.quantity == 2:
            cluster = cmds.cluster(
                [f'{self.plane[0]}.vtx[1:2]', f'{self.plane[0]}.vtx[5:6]'],
                rel=True, n='splitMeshToBs_row_cluster#')
            self.clusterList = [cluster[1]]
            #
            jointL = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[2]'), 'splitMeshToBs_L_joint#')
            self.jointList.append(jointL)
            jointR = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[0]'), 'splitMeshToBs_R_joint#')
            self.jointList.append(jointR)
            cmds.skinCluster(self.jointList, self.plane[0], mi=1, dr=4.0, tsb=True)
            cwa = ThCopyWeightApi()
            cwa.getWeightDataF(self.plane[0])
            cwa.editWeightDataF(idList=[2, 3, 6, 7], idListData=[1] * 4, joint=jointL)
            cwa.editWeightDataF(idList=[0, 1, 4, 5], idListData=[1] * 4, joint=jointR)
            cwa.setWeightDataF()
        #
        elif self.quantity == 4:
            cluster = cmds.cluster(
                [
                    f'{self.plane[0]}.vtx[1:2]', f'{self.plane[0]}.vtx[5:6]',
                    f'{self.plane[0]}.vtx[9:10]', f'{self.plane[0]}.vtx[13:14]'],
                rel=True, n='splitMeshToBs_row_cluster#')
            cluster2 = cmds.cluster([f'{self.plane[0]}.vtx[4:11]'], rel=True, n='splitMeshToBs_column_cluster#')
            self.clusterList = [cluster[1], cluster2[1]]
            #
            jointLUp = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[8]'), 'splitMeshToBs_LUp_joint#')
            self.jointList.append(jointLUp)
            jointRUp = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[6]'), 'splitMeshToBs_RUp_joint#')
            self.jointList.append(jointRUp)
            jointLDn = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[2]'), 'splitMeshToBs_LDn_joint#')
            self.jointList.append(jointLDn)
            jointRDn = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[0]'), 'splitMeshToBs_RDn_joint#')
            self.jointList.append(jointRDn)
            cmds.skinCluster(self.jointList, self.plane[0], mi=1, dr=4.0, tsb=True)
            cwa = ThCopyWeightApi()
            cwa.getWeightDataF(self.plane[0])
            cwa.editWeightDataF(idList=[10, 11, 14, 15], idListData=[1] * 4, joint=jointLUp)
            cwa.editWeightDataF(idList=[8, 9, 12, 13], idListData=[1] * 4, joint=jointRUp)
            cwa.editWeightDataF(idList=[2, 3, 6, 7], idListData=[1] * 4, joint=jointLDn)
            cwa.editWeightDataF(idList=[0, 1, 4, 5], idListData=[1] * 4, joint=jointRDn)
            cwa.setWeightDataF()
        #
        elif self.quantity == 6:
            cluster = cmds.cluster(
                [
                    f'{self.plane[0]}.vtx[1:2]', f'{self.plane[0]}.vtx[5:6]',
                    f'{self.plane[0]}.vtx[9:10]', f'{self.plane[0]}.vtx[13:14]',
                    f'{self.plane[0]}.vtx[17:18]', f'{self.plane[0]}.vtx[21:22]'],
                rel=True,
                n='splitMeshToBs_row_cluster#')
            cluster2 = cmds.cluster([f'{self.plane[0]}.vtx[12:19]'], rel=True, n='splitMeshToBs_row_cluster#')
            cluster3 = cmds.cluster([f'{self.plane[0]}.vtx[4:11]'], rel=True, n='splitMeshToBs_row_cluster#')
            self.clusterList = [cluster[1], cluster2[1], cluster3[1]]
            #
            jointLUp = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[14]'), 'splitMeshToBs_LUp_joint#')
            self.jointList.append(jointLUp)
            jointRUp = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[12]'), 'splitMeshToBs_RUp_joint#')
            self.jointList.append(jointRUp)
            jointLDn = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[8]'), 'splitMeshToBs_LDn_joint#')
            self.jointList.append(jointLDn)
            jointRDn = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[6]'), 'splitMeshToBs_RDn_joint#')
            self.jointList.append(jointRDn)
            jointLDn1 = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[2]'), 'splitMeshToBs_LDn_joint#')
            self.jointList.append(jointLDn1)
            jointRDn1 = cmds.rename(thSelCreateJointF(f'{self.plane[0]}.f[0]'), 'splitMeshToBs_RDn_joint#')
            self.jointList.append(jointRDn1)
            cmds.skinCluster(self.jointList, self.plane[0], mi=1, dr=4.0, tsb=True)
            cwa = ThCopyWeightApi()
            cwa.getWeightDataF(self.plane[0])
            cwa.editWeightDataF(idList=[18, 19, 22, 23], idListData=[1] * 4, joint=jointLUp)
            cwa.editWeightDataF(idList=[16, 17, 20, 21], idListData=[1] * 4, joint=jointRUp)
            cwa.editWeightDataF(idList=[10, 11, 14, 15], idListData=[1] * 4, joint=jointLDn)
            cwa.editWeightDataF(idList=[8, 9, 12, 13], idListData=[1] * 4, joint=jointRDn)
            cwa.editWeightDataF(idList=[2, 3, 6, 7], idListData=[1] * 4, joint=jointLDn1)
            cwa.editWeightDataF(idList=[0, 1, 4, 5], idListData=[1] * 4, joint=jointRDn1)
            cwa.setWeightDataF()
        cmds.xform(self.plane[0], cp=True)
        thEditPivotF([self.mainJointGrp], self.plane[0])
        cmds.parent(self.clusterList, self.mainGrp)
        cmds.parent(self.jointList, self.mainJointGrp)
        cmds.hide(self.clusterList)
        cmds.hide(self.jointList)
        # 創建主要控制器
        ctrlSize = ((self.size[3] - self.size[0]) + (self.size[5] - self.size[2])) / 2
        self.cto = ThCtrlToObject(
            objList=[self.mainJointGrp], name='splitMeshToBs', ctrlStyle='cube',
            ctrlMethod='parent', grpLayout=1, ctrlColor=13, ctrlSize=ctrlSize)
        self.cto.createF()
        cmds.parent(self.cto.mainGrp, self.mainGrp)
        # 縮放控制器
        if self.quantity == 2:
            self._ctrlF([6, 2, 1, 5], 'row', ctrlSize / 2, self.clusterList[0])
        elif self.quantity == 4:
            self._ctrlF([14, 2, 1, 13], 'row', ctrlSize / 2, self.clusterList[0])
            self._ctrlF([11, 7, 4, 8], 'column', ctrlSize / 2, self.clusterList[1])
        elif self.quantity == 6:
            self._ctrlF([1, 2, 22, 21], 'row', ctrlSize / 2, self.clusterList[0])
            self._ctrlF([16, 19, 15, 12], 'column1', ctrlSize / 2, self.clusterList[1])
            self._ctrlF([11, 7, 4, 8], 'column2', ctrlSize / 2, self.clusterList[2])
        cmds.select(self.cto.newCtrlList[0], r=True)

    def _ctrlF(self, idList, label, size, cluster):
        """縮放控制器"""
        xyzList = []
        for point in ['{}.vtx[{}]'.format(self.plane[0], n) for n in idList]:
            xyzList.append(cmds.xform(point, q=True, ws=True, t=True))
        xyzList.append(xyzList[0])
        xyzList = [[n[0], n[1], size] for n in xyzList]
        scaleRowCtrl = cmds.curve(d=1, p=xyzList, n='splitMeshToBs_{}_ctrl#'.format(label))
        thSetCtrlColorF(scaleRowCtrl, 22)
        scaleRowCtrlGrp = cmds.group(scaleRowCtrl, n=f'{scaleRowCtrl}_grp#')
        cmds.parent(scaleRowCtrlGrp, self.cto.newCtrlList[0])
        cmds.xform(scaleRowCtrl, cp=True)
        for attr in ['t', 'r', 's']:
            cmds.connectAttr(f'{scaleRowCtrl}.{attr}', f'{cluster}.{attr}')


class ThShootAttrAnim:
    """動作錄製"""

    def __init__(self):
        self.ifApp = False

    def createCvF(self, degree=2):
        """創建 curve"""
        cv = cmds.curve(d=degree, p=self.data)

    def keyF(self, startFrame=1):
        """key"""
        for i, dataList in enumerate(self.data, 0):
            for ii, data in enumerate(dataList):
                cmds.setKeyframe(self.obj, time=i + startFrame, at=self.attr[ii], value=float(data))

    def endF(self, ifClearData=True):
        """結束"""
        self.ifClearData = ifClearData
        self.ifApp = False
        # clear
        if self.ifClearData:
            self.data = self._reDataF(self.data)

    def startF(self, obj, attr=('tx', 'ty', 'tz'), fps=24):
        """開始"""
        self.obj = obj
        self.attr = attr
        self.fps = fps
        #
        self.data = []
        self.ifApp = True
        #
        th = threading.Thread(target=self._saveF)
        th.start()

    def _saveF(self):
        """紀錄動作"""
        sleep = 1.0 / self.fps
        while self.ifApp:
            time.sleep(sleep)
            data = []
            for n in self.attr:
                data.append(cmds.getAttr('{}.{}'.format(self.obj, n)))
            self.data.append(data)

    def _reDataF(self, data):
        """清理起始與結束多餘數據"""
        start = None
        end = None
        for i, n in enumerate(data):
            if n != data[0]:
                start = i
                break
        for i, n in enumerate(data[::-1]):
            if n != data[-1]:
                end = i
                break
        newData = [data[0]] + data[start:(end * -1)] + [data[-1]]
        return newData


class ThSetMeshPoint:
    appSpace = {'object': om2.MSpace.kObject, 'world': om2.MSpace.kWorld}
    inPointList = None
    inMesh = None

    def applyF(self, outMesh=None, inMesh=None, space='object', isCorrectionBaseShape=False):
        """頂點數值傳遞(如果未輸入 outMesh 可統一 inMesh shape)"""
        self.outMesh = outMesh if outMesh else inMesh
        self.inMesh = inMesh
        self.space = space
        # 讀取座標
        self.inPointList = self.getCoordinateF(self.inMesh, self.space)
        self.outPointList = self.getCoordinateF(self.outMesh, self.space)
        # 是否規格化
        if isCorrectionBaseShape:
            # 獲取 shape 列表
            inMeshShapeList = cmds.listRelatives(self.inMesh, f=True, s=True)
            # 設置座標
            for n in inMeshShapeList[::-1]:
                self.setCoordinateF(n, self.outPointList)
        else:
            # 設置座標
            self.setCoordinateF(self.inMesh, self.outPointList)
        # 保存數據
        __class__.inPointList = self.inPointList
        __class__.inMesh = self.inMesh

    @classmethod
    def getCoordinateF(cls, mesh, space='object'):
        """讀取座標"""
        meshList = om2.MSelectionList().add(mesh)
        meshDagPath = meshList.getDagPath(0)
        fnMesh = om2.MFnMesh(meshDagPath)
        cls.inPointList = fnMesh.getPoints(cls.appSpace[space])
        cls.inMesh = mesh
        return fnMesh.getPoints(cls.appSpace[space])

    def setCoordinateF(self, mesh=None, data=None):
        """設置座標"""
        doMesh = mesh if mesh else self.inMesh
        doData = data if data else self.inPointList
        meshList = om2.MSelectionList().add(doMesh)
        meshDagPath = meshList.getDagPath(0)
        fnMesh = om2.MFnMesh(meshDagPath)
        fnMesh.setPoints(doData)

    def resetCoordinateF(self):
        if self.inPointList:
            self.setCoordinateF(self.inMesh, self.inPointList)


class ThSkinSplitBlendShape:
    def __init__(self, mesh, blendNode, attrName=None):
        self.mesh = mesh
        self.blendNode = blendNode
        self.attrName = attrName
        #
        cwa = ThCopyWeightApi()
        cwa.getWeightDataF(mesh)
        self.data = cwa.data
        self.weightList = []
        self.layerLen = len(self.data[0])
        for i in range(self.layerLen):
            self.weightList.append(self.data[1][i::self.layerLen])

    def reWeightF(self):
        for i in range(len(self.weightList[0])):
            cmds.setAttr('{}.inputTarget[0].baseWeights[{}]'.format(self.blendNode, i), 1)

    def setWeightF(self, index):
        for i, weight in enumerate(self.weightList[index], 0):
            cmds.setAttr('{}.inputTarget[0].baseWeights[{}]'.format(self.blendNode, i), weight)

    def splitCopyF(self):
        newMeshList = []
        label = self.attrName if self.attrName else self.mesh
        for i in range(self.layerLen):
            self.setWeightF(i)
            newName = '{}_{}'.format(self.data[0][i], label)
            newName = cmds.duplicate(self.mesh, rr=True, n=newName)[0]
            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
                cmds.setAttr('{}.{}'.format(newName, attr), lock=False, keyable=True)
            newMeshList.append(newName)
        cmds.select(newMeshList, r=True)
        return newMeshList


class ThDynamicsCtrl:
    def __init__(self, type, font=None):
        self.type = type
        self.font = font
        # add
        self.mainCtrl = 'dyn_{}_main_ctrl'.format(self.type)

    def createF(self, quantity):
        """建立主 ctrl 與指定數量的子 ctrl；UI 只呼叫這一個入口。"""
        self.ctrlF()
        self.childrenCtrlF(quantity)
        return self

    @staticmethod
    def selectTypeF(type):
        """選取目前選擇層級下指定型別的所有節點，不改場景。"""
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        list_ = cmds.listRelatives(selectList, ad=True, typ=type, f=True)
        cmds.select(list_, r=True)

    def ctrlF(self):
        if not cmds.objExists(self.mainCtrl):
            # 創建控制器
            cv = mel.eval(
                'curve -d 1 -p -1 0 -1.063394 -p 1 0 -1.063394 -p 1 0 '
                '-0.936606 -p -1 0 -0.936606 -p -1 0 -1.063394 -k 0 -k 1 -k 2 -k 3 -k 4')
            cmds.rename(cv, self.mainCtrl)
            grp = cmds.group(self.mainCtrl, n='dyn_{}_mainCtrl_grp'.format(self.type))
            # 隱藏並鎖定屬性
            thLockHiddenAttrF([self.mainCtrl], [1, 1, 1, 1])
            # 創建文字
            node = cmds.textCurves(t=self.type, ch=False, f=self.font)
            txGrp = cmds.rename(node[0], 'dyn_{}_mainCtrl_tx_grp'.format(self.type))
            children = cmds.listRelatives(txGrp, c=True, typ='transform')
            cmds.ungroup(children)
            children = cmds.listRelatives(txGrp, c=True, typ='transform')
            for c in children:
                cmds.rename(c, 'dyn_{}_mainCtrl_tx#'.format(self.type))
            cmds.move(-1, 0.08, -1, txGrp, rpr=True)
            cmds.setAttr(txGrp + '.overrideEnabled', 1)
            cmds.setAttr(txGrp + '.overrideDisplayType', 2)
            cmds.parent(txGrp, self.mainCtrl)

    def childrenCtrlF(self, quantity):
        moveData = 0
        for i in range(quantity):
            ctrl = 'dyn_{}_ch_ctrl{}'.format(self.type, i + 1)
            if not cmds.objExists(ctrl):
                cv = mel.eval(
                    'curve -d 1 -p -0.794243 0 -0.529496 '
                    '-p 0.794243 0 -0.529496 -p 0.794243 0 0.529496 '
                    '-p -0.794243 0 0.529496 -p -0.794243 0 -0.529496 '
                    '-k 0 -k 1 -k 2 -k 3 -k 4')
                cmds.rename(cv, ctrl)
                thLockHiddenAttrF([ctrl], [1, 1, 1, 1])
                grp = cmds.group(ctrl, n=ctrl + '_grp')
                cmds.parent(grp, self.mainCtrl)
                cmds.setAttr(grp + '.t', *[0, 0, moveData])
                cmds.setAttr(grp + '.r', *[0, 0, 0])
                cmds.setAttr(grp + '.s', *[1, 1, 1])
                self._addAttrF(ctrl)
            moveData += 1.2
        cmds.select('dyn_{}_mainCtrl_grp'.format(self.type), r=True)

    def _addAttrF(self, obj):
        self.addAttrF(obj, self.type)

    @classmethod
    def addAttrF(cls, obj, type):
        """建立 ctrl 自訂屬性（名稱／型別／預設值／範圍不變）。"""
        if type == 'cloth':
            cmds.addAttr(obj, k=True, ln='isDynamic', at='long', min=0, max=1, dv=0)
            cmds.setAttr(obj + '.isDynamic', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='collisions_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.collisions_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='collide', at='long', min=0, max=1, dv=1)
            cmds.addAttr(obj, k=True, ln='selfCollide', at='long', min=0, max=1, dv=1)
            cmds.addAttr(obj, k=True, ln='thickness', at='double', min=0, dv=0.03)
            cmds.addAttr(obj, k=True, ln='selfCollideWidthScale', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='bounce', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='friction', at='double', min=0, dv=0.1)
            cmds.addAttr(obj, k=True, ln='stickiness', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='dynamic_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.dynamic_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='stretchResistance', at='double', min=0, dv=150)
            cmds.addAttr(obj, k=True, ln='compressionResistance', at='double', min=0, dv=10)
            cmds.addAttr(obj, k=True, ln='bendResistance', at='double', min=0, dv=0.1)
            cmds.addAttr(obj, k=True, ln='bendAngleDropoff', at='double', min=0, dv=.298)
            cmds.addAttr(obj, k=True, ln='shearResistance', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='restitutionAngle', at='double', min=0, dv=720)
            cmds.addAttr(obj, k=True, ln='restitutionTension', at='double', min=0, dv=1000)
            cmds.addAttr(obj, k=True, ln='rigidity', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='deformResistance', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='inputMeshAttract', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='inputAttractMethod', at='long', min=0, max=1, dv=0)
            cmds.addAttr(obj, k=True, ln='inputAttractDamp', at='double', min=0, dv=0.5)
            cmds.addAttr(obj, k=True, ln='inputMotionDrag', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='restLengthScale', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='bendAngleScale', at='double', dv=1)
            cmds.addAttr(obj, k=True, ln='pointMass', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='lift', at='double', min=0, dv=0.05)
            cmds.addAttr(obj, k=True, ln='drag', at='double', min=0, dv=0.05)
            cmds.addAttr(obj, k=True, ln='tangentialDrag', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='damp', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='stretchDamp', at='double', min=0, dv=5)
            cmds.addAttr(obj, k=True, ln='scalingRelation', at='long', min=0, max=2, dv=1)
        elif type == 'collider':
            cmds.addAttr(obj, k=True, ln='collisions_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.collisions_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='isDynamic', at='long', min=0, max=1, dv=0)
            cmds.addAttr(obj, k=True, ln='collide', at='long', min=0, max=1, dv=1)
            cmds.addAttr(obj, k=True, ln='thickness', at='double', min=0, dv=0.03)
            cmds.addAttr(obj, k=True, ln='bounce', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='friction', at='double', min=0, dv=0.1)
            cmds.addAttr(obj, k=True, ln='stickiness', at='double', min=0, dv=0)
        elif type == 'hair':
            cmds.addAttr(obj, k=True, ln='enable', at='long', min=0, max=1, dv=1)
            cmds.setAttr(obj + '.enable', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='collisions_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.collisions_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='collide', at='long', min=0, max=1, dv=1)
            cmds.addAttr(obj, k=True, ln='selfCollide', at='long', min=0, max=1, dv=0)
            cmds.addAttr(obj, k=True, ln='collideWidthOffset', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='selfCollideWidthScale', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='bounce', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='friction', at='double', min=0, dv=0.5)
            cmds.addAttr(obj, k=True, ln='stickiness', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='staticCling', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='dynamic_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.dynamic_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='stretchResistance', at='double', min=0, dv=200)
            cmds.addAttr(obj, k=True, ln='compressionResistance', at='double', min=0, dv=10)
            cmds.addAttr(obj, k=True, ln='bendResistance', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='twistResistance', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='startCurveAttract_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.startCurveAttract_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='startCurveAttract', at='double', min=0, dv=0.2)
            cmds.addAttr(obj, k=True, ln='attractionDamp', at='double', min=0, dv=1.5)
            cmds.addAttr(obj, k=True, ln='forces_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.forces_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='mass', at='double', min=0, dv=1)
            cmds.addAttr(obj, k=True, ln='drag', at='double', min=0, dv=0.05)
            cmds.addAttr(obj, k=True, ln='tangentialDrag', at='double', min=0, dv=0.1)
            cmds.addAttr(obj, k=True, ln='motionDrag', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='damp', at='double', min=0, dv=0.5)
            cmds.addAttr(obj, k=True, ln='stretchDamp', at='double', min=0, dv=5)
            cmds.addAttr(obj, k=True, ln='dynamicsWeight', at='double', min=0, max=1, dv=1)
            cmds.addAttr(obj, k=True, ln='turbulence_', at='enum', en='------:------:')
            cmds.setAttr(obj + '.turbulence_', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='turbulenceStrength', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='turbulenceFrequency', at='double', min=0, dv=0)
            cmds.addAttr(obj, k=True, ln='turbulenceSpeed', at='double', min=0, dv=0)
        elif type == 'nucleus':
            cmds.addAttr(obj, k=True, ln='time_attributes', at='enum', en='------:------:')
            cmds.setAttr(obj + '.time_attributes', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='startFrame', at='double', dv=0)
            cmds.setAttr(obj + '.startFrame', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='scale_attributes', at='enum', en='------:------:')
            cmds.setAttr(obj + '.scale_attributes', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='timeScale', at='double', dv=1)
            cmds.addAttr(obj, k=True, ln='spaceScale', at='double', dv=0.5)
            cmds.addAttr(obj, k=True, ln='gravity_and_wind', at='enum', en='------:------:')
            cmds.setAttr(obj + '.gravity_and_wind', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='gravity', at='double', dv=9.8)
            cmds.addAttr(obj, k=True, ln='airDensity', at='double', dv=1)
            cmds.addAttr(obj, k=True, ln='windSpeed', at='double', dv=0)
            cmds.addAttr(obj, k=True, ln='windDirectionX', at='double', dv=1)
            cmds.addAttr(obj, k=True, ln='windDirectionY', at='double', dv=0)
            cmds.addAttr(obj, k=True, ln='windDirectionZ', at='double', dv=0)
            cmds.addAttr(obj, k=True, ln='windNoise', at='double', dv=0)
            cmds.addAttr(obj, k=True, ln='solver_attributes', at='enum', en='------:------:')
            cmds.setAttr(obj + '.solver_attributes', e=True, channelBox=True)
            cmds.addAttr(obj, k=True, ln='subSteps', at='long', dv=3)
            cmds.addAttr(obj, k=True, ln='maxCollisionIterations', at='long', dv=4)


class ThConnDynNode:
    attrList = {
        'nCloth': [
            ['isDynamic', 'collide', 'selfCollide', 'thickness', 'selfCollideWidthScale', 'bounce',
                'friction', 'stickiness', 'stretchResistance', 'compressionResistance',
                'bendResistance', 'bendAngleDropoff', 'shearResistance', 'restitutionAngle',
                'restitutionTension', 'rigidity', 'deformResistance', 'inputMeshAttract',
                'inputAttractMethod', 'inputAttractDamp', 'inputMotionDrag', 'restLengthScale',
                'bendAngleScale', 'pointMass', 'lift', 'drag', 'tangentialDrag', 'damp',
                'stretchDamp', 'scalingRelation'], 15], 'hairSystem': [
            ['collide', 'selfCollide', 'collideWidthOffset', 'selfCollideWidthScale', 'bounce',
                'friction', 'stickiness', 'staticCling', 'stretchResistance',
                'compressionResistance', 'bendResistance', 'twistResistance', 'startCurveAttract',
                'attractionDamp', 'mass', 'drag', 'tangentialDrag', 'motionDrag', 'damp',
                'stretchDamp', 'dynamicsWeight', 'turbulenceStrength', 'turbulenceFrequency',
                'turbulenceSpeed'], 10], 'nucleus': [
            ['startFrame', 'timeScale', 'spaceScale', 'gravity', 'airDensity', 'windSpeed',
                'windDirectionX', 'windDirectionY', 'windDirectionZ', 'windNoise', 'subSteps',
                'maxCollisionIterations'], 23],
        'collider': [['isDynamic', 'collide', 'thickness', 'bounce', 'friction', 'stickiness']]}

    @classmethod
    def findDynNodeF(cls, obj):
        """回傳 (動力學型別或 None, 實際要連接的 shape／節點)。

        outliner 常選到 transform；這裡把它換成底下同型別的 shape，
        避免把 ctrl 屬性接到 transform 而失敗。
        """
        type_ = thTypeF([obj])[0]
        if type_ not in cls.attrList:
            return None, obj
        for shape in cmds.listRelatives(obj, s=True, f=True) or []:
            if cmds.nodeType(shape) == type_:
                return type_, shape
        return type_, obj

    @classmethod
    def splitObjsF(cls, objs):
        """把選擇分成 (型別, 動力學節點 list, 控制器)；順序不影響結果。"""
        typeMap = {}
        ctrl = None
        for obj in objs or []:
            if not isinstance(obj, str) or not cmds.objExists(obj):
                raise ValueError('物件不存在：{!r}'.format(obj))
            type_, node = cls.findDynNodeF(obj)
            if type_ is None:
                if ctrl is not None:
                    raise ValueError(
                        '一次只能指定一個控制器：{} / {}'.format(ctrl, obj))
                ctrl = obj
                continue
            typeMap.setdefault(type_, []).append(node)
        if not typeMap:
            raise ValueError(
                '沒有可連接的動力學節點（nCloth／hairSystem／nucleus／nRigid）')
        if len(typeMap) > 1:
            raise ValueError(
                '一次只能連接一種動力學節點：{}'.format('、'.join(sorted(typeMap))))
        if ctrl is None:
            raise ValueError('缺少控制器；請把控制器一起選取')
        type_ = list(typeMap)[0]
        return type_, typeMap[type_], ctrl

    def __init__(self, objs):
        self.objs = objs
        self.type, self.objList, self.ctrl = self.splitObjsF(objs)
        self.connectF()

    def connectF(self):
        """先清掉目標節點原有 channels，再逐屬性接到 ctrl。"""
        cmds.delete(self.objList, channels=True, hierarchy='none', controlPoints=0, shape=1)
        for obj in self.objList:
            for attr in self.attrList[self.type][0]:
                cmds.connectAttr(
                    self.ctrl + '.' + attr, obj + '.' + attr, f=True)
            if self.type == 'hairSystem':
                self._hairSwitchF(obj)
        thSetCtrlColorF([self.ctrl], self.attrList[self.type][1])
        cmds.select(self.ctrl, r=True)

    def _hairSwitchF(self, obj):
        """hairSystem 的 simulationMethod 由 ctrl.enable 驅動（0→0、1→3）。"""
        cmds.setAttr(self.ctrl + '.enable', 0)
        cmds.setAttr(obj + '.simulationMethod', 0)
        cmds.setDrivenKeyframe(
            obj + '.simulationMethod', cd=self.ctrl + '.enable', itt='linear', ott='linear')
        cmds.setAttr(self.ctrl + '.enable', 1)
        cmds.setAttr(obj + '.simulationMethod', 3)
        cmds.setDrivenKeyframe(
            obj + '.simulationMethod', cd=self.ctrl + '.enable', itt='linear', ott='linear')


class ThExtrudeJoint:
    def __init__(self, joint=None, quantity=2, newJoint=None, parentToFather=False):
        """創建擠壓 joint"""
        self.joint = joint
        self.quantity = quantity
        self.newJoint = newJoint or []
        self.parentToFather = parentToFather
        # add
        self.mainJoints = [self.joint]
        self.ctrlList = []

    def _noteInitF(self):
        """初始化"""
        # 創建主要 grp
        if not cmds.objExists('extrude_data'):
            cmds.group(em=True, n='extrude_data')
            # add
            cmds.addAttr('extrude_data', sn='nts', ln='notes', dt='string')
            # set
            writeNotesF('extrude_data', {})
        # 如果有讀入 newJoint quantity 依據 newJoint
        if self.newJoint:
            self.quantity = len(self.newJoint)
        # 找父骨骼
        father = cmds.listRelatives(self.joint, p=True)[0]
        if self.quantity == 2:
            self.mainJoints.append(father)
        else:
            if self.parentToFather:
                self.mainJoints[0] = father

    def createJointF(self):
        """創建 joint"""
        self._noteInitF()
        #
        if not self.newJoint:
            for i in range(self.quantity):
                cmds.select(cl=True)
                self.newJoint.append(cmds.joint(n=self.joint + '_muscle_joint#'))
                # 對位
                ThAdsorptionObj([self.newJoint[i]], self.mainJoints[i], 'tr')
            # freeze
            cmds.makeIdentity(self.newJoint, apply=True, t=True, r=True, s=True, n=False, pn=True)
            #
            cmds.select(self.newJoint, r=True)
        # in data
        dict_ = readNotesF('extrude_data')
        if not isinstance(dict_, dict):
            return
        for i, n in enumerate(self.newJoint):
            dict_[n] = self.mainJoints[i]
        writeNotesF('extrude_data', dict_)

    def rigF(self, ctrlSize, meshList):
        """創建控制器"""
        # parent joint
        for i, n in enumerate(self.newJoint):
            cmds.parent(n, self.mainJoints[i])
        # ctrl
        cto = ThCtrlToObject(
            objList=self.newJoint, name=self.joint + '_muscle', ctrlStyle='ball',
            ctrlMethod='constrain', ctrlColor=31, grpLayout=2, ifUseConstrainScale=True,
            ifCreateMainGrp=False, lockHideAttr=[0, 0, 0, 1], ctrlSize=ctrlSize)
        cto.createF()
        self.ctrlList = cto.newCtrlList
        #
        for i, n in enumerate(self.mainJoints):
            # 創建主要權組
            main = n + '_muscle_grp'
            if not cmds.objExists(main):
                cmds.group(em=True, n=main)
                # 對位
                ThAdsorptionObj([main], n, 'tr')
                # constrain ctrl
                cmds.parentConstraint([n, main], mo=True, weight=1)
                cmds.scaleConstraint([n, main], mo=True, weight=1)
                cmds.parent(main, 'extrude_data')
            # parent 到群組
            cmds.parent(cto.newCtrlGrpList[i], main)
            # 找 skin node
            nodeList = thFindSkinNodeF(meshList)
            # add skin
            for node in nodeList:
                cmds.skinCluster(node, e=True, ai=self.newJoint[i], wt=0)
        cmds.select(cl=True)

    def resetSysDataF(self):
        dict_ = readNotesF('extrude_data')
        if not isinstance(dict_, dict):
            return
        joints = list(dict_.keys())
        for j in joints:
            if not cmds.objExists(j):
                dict_.pop(j)
        if dict_:
            writeNotesF('extrude_data', dict_)
        else:
            cmds.delete('extrude_data')


class ThAffectSystemList:
    ui = 'th_affectSystemList_{}_ui'

    def __init__(self):
        # add
        self.sysDict = None
        # app
        self.createF()

    def createF(self):
        if cmds.objExists('affectSystem_data'):
            if cmds.window(self.ui.format('main'), ex=True):
                cmds.deleteUI(self.ui.format('main'))
            cmds.window(self.ui.format('main'), title='list')
            cmds.formLayout(self.ui.format('form'), w=400)
            cmds.textScrollList(
                self.ui.format('list'), h=150, ams=True, sc=lambda *args: self._selectListObjF(),
                dcc=lambda *args: self._labelToUiF())
            cmds.button(self.ui.format('del'), h=20, l='delete', c=lambda *args: self._delF())
            cmds.button(
                self.ui.format('start'), h=20, l='to start pose',
                c=lambda *args: self._toPoseF('start'))
            cmds.button(
                self.ui.format('end'), h=20, l='to end pose', c=lambda *args: self._toPoseF('end'))
            cmds.textScrollList(
                self.ui.format('objs'), h=150, ams=True,
                sc=lambda *args: self._selectListObj2F('objs'))
            cmds.textScrollList(
                self.ui.format('ctrl'), h=150, ams=True,
                sc=lambda *args: self._selectListObj2F('ctrl'))
            # show ui
            cmds.showWindow(self.ui.format('main'))
            # edit form layout
            self._setMainFormEuiF()
            # 寫入列表
            self._inputF()

    def _setMainFormEuiF(self):
        ac_ = []
        an_ = []
        af_ = []
        ap_ = []
        #
        af_.append([self.ui.format('list'), 'top', 2])
        ac_.append([self.ui.format('list'), 'bottom', 5, self.ui.format('del')])
        af_.append([self.ui.format('list'), 'left', 2])
        ap_.append([self.ui.format('list'), 'right', 2, 40])
        #
        an_.append([self.ui.format('del'), 'top'])
        ac_.append([self.ui.format('del'), 'bottom', 5, self.ui.format('start')])
        af_.append([self.ui.format('del'), 'left', 2])
        ap_.append([self.ui.format('del'), 'right', 2, 40])
        #
        an_.append([self.ui.format('start'), 'top'])
        af_.append([self.ui.format('start'), 'bottom', 2])
        af_.append([self.ui.format('start'), 'left', 2])
        ap_.append([self.ui.format('start'), 'right', 2, 20])
        #
        an_.append([self.ui.format('end'), 'top'])
        af_.append([self.ui.format('end'), 'bottom', 2])
        ap_.append([self.ui.format('end'), 'left', 2, 20])
        ap_.append([self.ui.format('end'), 'right', 2, 40])
        #
        af_.append([self.ui.format('objs'), 'top', 2])
        ap_.append([self.ui.format('objs'), 'bottom', 2, 50])
        ap_.append([self.ui.format('objs'), 'left', 2, 40])
        af_.append([self.ui.format('objs'), 'right', 2])
        #
        ap_.append([self.ui.format('ctrl'), 'top', 2, 50])
        af_.append([self.ui.format('ctrl'), 'bottom', 2])
        ap_.append([self.ui.format('ctrl'), 'left', 2, 40])
        af_.append([self.ui.format('ctrl'), 'right', 2])
        #
        cmds.formLayout(self.ui.format('form'), e=True, af=af_, ac=ac_, an=an_, ap=ap_)

    def _inputF(self):
        """寫入列表"""
        # get system
        if cmds.objExists('affectSystem_data'):
            self.sysDict = readNotesF('affectSystem_data')
            if not isinstance(self.sysDict, dict):
                return
            #
            cmds.textScrollList(self.ui.format('list'), e=True, ra=True)
            cmds.textScrollList(self.ui.format('objs'), e=True, ra=True)
            cmds.textScrollList(self.ui.format('ctrl'), e=True, ra=True)
            #
            label = list(self.sysDict['label'].keys())
            label.sort()
            for n in label:
                cmds.textScrollList(self.ui.format('list'), e=True, a=n)
        else:
            cmds.deleteUI(self.ui.format('main'))

    def _selectListObjF(self):
        """選擇列表物件"""
        # 選擇的列表
        labelList = cmds.textScrollList(
            self.ui.format('list'), q=True, si=True)
        label = labelList[0]
        # 選擇到 ctrl
        ctrlList = []
        for n in labelList:
            ctrlList.extend(self.sysDict['label'][n]['ctrl'])
        ctrlList = list(set(ctrlList))
        cmds.select(ctrlList, r=True)
        # 資料寫入 list2
        cmds.textScrollList(self.ui.format('objs'), e=True, ra=True)
        for n in self.sysDict['label'][label]['objs']:
            cmds.textScrollList(self.ui.format('objs'), e=True, a=n)
        # 資料寫入 list2 grp
        cmds.textScrollList(self.ui.format('ctrl'), e=True, ra=True)
        for n in self.sysDict['label'][label]['ctrl']:
            cmds.textScrollList(self.ui.format('ctrl'), e=True, a=n)

    def _selectListObj2F(self, ui):
        """選擇列表物件"""
        # 選擇的列表
        selList = cmds.textScrollList(
            self.ui.format(ui), q=True, si=True)
        cmds.select(selList, r=True)

    def _delF(self):
        """刪除指定物件"""
        # 選擇的列表
        label = cmds.textScrollList(
            self.ui.format('list'), q=True, si=True)
        ThAffectSystem().deleteAttrF(label)
        # 刷新列表
        self._inputF()

    def _toPoseF(self, mode):
        # 選擇的列表
        label = cmds.textScrollList(
            self.ui.format('list'), q=True, si=True)
        ThAffectSystem().setCtrlF(mode, label)

    def _labelToUiF(self):
        label = cmds.textScrollList(
            self.ui.format('list'), q=True, si=True)[0]
        ui = 'th_rig_affectSystem_{}_ui'
        cmds.textField(ui.format('labelName'), e=True, tx=label)


class ThAffectSystem:
    typeList = ['X', 'Y', 'Z']
    typeAttr = ['tx', 'ty', 'tz']
    ctrlAttr = ['rx', 'ry', 'rz']

    def __init__(self, objs=None, name=None, aim='x', rotate_='object', offset=1, ctrl=None):
        """牽動系統.
        關於名稱
        - 把主要的 obj 名稱作為 dict 包存於 note
        - 再依據 obj 名稱產生其他分之名稱
        """
        self.objs = objs
        self.name = name
        self.aim = aim
        self.rotate_ = rotate_
        self.offset = offset
        self.ctrl = ctrl if ctrl else objs  # 控制器列表
        #
        self.objSrNode = []  # 依據物件產生結點列表名稱，用於創建與編輯模式
        self.locator = []  # 用於 save to note
        self.allNode = []  # 用於 delete data
        self.startData = []  # 當前位置數據 [obj[data],...]
        self.endData = []  # 結束位置數據 [obj[data],...]
        self.ctrlStartData = []  # ctrl 開始位置數據 [obj[data],...]
        self.ctrlEndData = []  # ctrl 結束位置數據 [obj[data],...]
        # 是否以編輯模式進行(預設為創建模式，True 為編輯模式)
        self.isEdit = False

    def createF(self):
        # 創建 sys
        self._noteInitF()
        # 讀取系統
        self._getSysDataF()
        # 創建控制器
        self._locatorF()
        # 創建節點
        self._createNodeF()
        # 保存節點到 notes
        self._noteSaveF()
        cmds.select('affectSystem_data', r=True)

    def _noteInitF(self):
        """初始化"""
        # 創建主要 grp
        if not cmds.objExists('affectSystem_data'):
            cmds.group(em=True, n='affectSystem_data')
            # 鎖定並隱藏屬性
            thLockHiddenAttrF(['affectSystem_data'], [1, 1, 1, 1], 1)
            # add
            cmds.addAttr('affectSystem_data', sn='nts', ln='notes', dt='string')
            # set
            writeNotesF('affectSystem_data', {'label': {}, 'locator': {}})

    def _getSysDataF(self):
        """讀取系統"""
        # 以標籤存在與否，判斷是否採用編輯模式
        if cmds.listAttr('affectSystem_data', m=True, st=self.name):
            dict_ = readNotesF('affectSystem_data')
            if not isinstance(dict_, dict):
                return
            # 回復物件列表數據
            self.objs = dict_['label'][self.name]['objs']
            self.ctrl = dict_['label'][self.name]['ctrl']
            # 回復開始與結束數據
            try:
                self.startData = dict_['label'][self.name]['pose']['start']
                self.endData = dict_['label'][self.name]['pose']['end']
                self.ctrlStartData = dict_['label'][self.name]['ctrl pose']['start']
                self.ctrlEndData = dict_['label'][self.name]['ctrl pose']['end']
            except:
                pass
            #
            self.isEdit = True
        else:
            self.isEdit = False

    def _locatorF(self):
        """創建定位器"""
        # 創建模式才執行
        if not self.isEdit:
            # 循環物件
            for obj in self.objs:
                # 命名
                offset = '1' if self.offset > 0 else '0'
                name = '{}_{}{}_affectSystem_'.format(
                    obj, self.rotate_, offset)
                # 如果場景中沒有該系統就創建
                if not cmds.objExists(name + 'LO'):
                    # 創建定義旋轉控制的 grp
                    grp1 = cmds.group(em=True, n=name + 'RO_grp1')
                    grp2 = cmds.group(grp1, n=name + 'RO_grp2')
                    grp = cmds.group(grp2, n=name + 'LO_main_grp')
                    cmds.parent(grp, 'affectSystem_data')
                    # 創建 locator
                    lo = cmds.spaceLocator(n=name + 'LO')[0]
                    cmds.hide(lo)
                    loGrp = cmds.group(lo, n=name + 'LO_grp')
                    cmds.parent(loGrp, grp)
                    # 對位
                    ro = 't' if self.rotate_ == 'world' else 'tr'
                    ThAdsorptionObj([grp], obj, ro)
                    # move
                    cmds.setAttr('{}.t{}'.format(grp1, self.aim), self.offset)
                    cmds.setAttr('{}.t{}'.format(loGrp, self.aim), self.offset)
                    # constrain main
                    cmds.orientConstraint([obj, grp2], mo=True, weight=1)
                    cmds.pointConstraint([grp1, lo], mo=True, weight=1)
                    father = cmds.listRelatives(obj, p=True)
                    if father:
                        cmds.parentConstraint([father[0], grp], mo=True, weight=1)
        # 產生 LO 名稱列表
        offset = '1' if self.offset > 0 else '0'
        for obj in self.objs:
            self.locator.append('{}_{}{}_affectSystem_LO'.format(obj, self.rotate_, offset))

    def _createNodeF(self):
        """創建節點"""
        # 創建模式才執行
        if not self.isEdit:
            # 添加控制屬性
            cmds.addAttr('affectSystem_data', ln=self.name, at='double', k=True)
            cmds.addAttr(
                'affectSystem_data', ln=self.name + '_switch', at='double', min=0, max=1, dv=1,
                k=True)
            # 每個數據一個節點
            allSrNode = []
            for i, obj in enumerate(self.objs):
                node = cmds.createNode('setRange', n='{}_{}_affectSystem_SR'.format(self.name, obj))
                # 連接屬性
                cmds.connectAttr(self.locator[i] + '.t', node + '.value')
                # 保存節點名稱
                allSrNode.append(node)
                self.allNode.append(node)
            # 數據相乘
            formula = ''
            index = 1
            for n in allSrNode:
                for type in self.typeList:
                    formula += '{}.outValue{} * '.format(n, type)
            formula += 'affectSystem_data.{};'.format(self.name + '_switch')
            formula = 'affectSystem_data.{} = {}'.format(self.name, formula)
            #
            self.allNode.append(
                cmds.expression(n='{}_affectSystem_EX'.format(self.name), s=formula))
        # 產生 SR 節點名稱列表
        for obj in self.objs:
            self.objSrNode.append('{}_{}_affectSystem_SR'.format(self.name, obj))

    def _noteSaveF(self):
        """保存數據 to notes"""
        dict_ = readNotesF('affectSystem_data')
        if not isinstance(dict_, dict):
            return
        # 如果是創建模式就寫入數據
        if not self.isEdit:
            dict_['label'][self.name] = {}
            dict_['label'][self.name]['objs'] = self.objs
            dict_['label'][self.name]['ctrl'] = self.ctrl
            dict_['label'][self.name]['del'] = self.allNode
            # locator 與 name 對應
            for lo in self.locator:
                dict_['locator'].setdefault(lo, [])
                if not self.name in dict_['locator'][lo]:
                    dict_['locator'][lo].append(self.name)
            #
            writeNotesF('affectSystem_data', dict_)

    def savePoseF(self, mode):
        """保存位置.
        :type mode: str
            'start' | 'end'
        """
        # 保存模式與清空保存數據
        saveData0 = None
        ctrlSaveData0 = None
        if mode == 'start':
            saveData0 = self.startData = []
            ctrlSaveData0 = self.ctrlStartData = []
        elif mode == 'end':
            saveData0 = self.endData = []
            ctrlSaveData0 = self.ctrlEndData = []
        # 讀取數據
        for i, obj in enumerate(self.objs):
            saveData1 = []
            ctrlSaveData1 = []
            for ii, type in enumerate(self.typeList):
                data = cmds.getAttr('{}.{}'.format(self.locator[i], self.typeAttr[ii]))
                ctrlData = cmds.getAttr('{}.{}'.format(self.ctrl[i], self.ctrlAttr[ii]))
                # 四捨五入，確保數值不要太小
                saveData1.append(round(data, 3))
                ctrlSaveData1.append(ctrlData)
            saveData0.append(saveData1)
            ctrlSaveData0.append(ctrlSaveData1)

    def setDataF(self, useValue=1):
        """設定數據"""
        # 格式化數據
        rawDict0 = {}  # 原始數據 {obj: {XYZ: {attr: data}}}
        appDict0 = {}  # 格式化數據 {obj: {XYZ: {attr: data}}}
        maxDict0 = {}  # 每個屬性最大值 {obj: {XYZ: data}}
        #
        for i, obj in enumerate(self.objs):
            rawDict1 = {}
            appDict1 = {}
            maxDict1 = {}
            for ii, type in enumerate(self.typeList):
                min_ = max_ = oldMin = oldMax = None
                # 起始數值與結束數值相等 就保持輸出數值為 1
                if self.startData[i][ii] != self.endData[i][ii]:
                    # 判斷設定屬性的最大最小值如何正確輸入
                    min_, max_ = 0, 1
                    oldMin, oldMax = self.startData[i][ii], self.endData[i][ii]
                    if oldMin > oldMax:
                        min_, max_ = 1, 0
                        oldMin, oldMax = oldMax, oldMin
                else:
                    min_ = max_ = oldMax = 1
                    oldMin = 0
                # 保存用於判斷屬性最大值
                # abs(oldMin - oldMax) - (min_ * max_)
                maxDict1[type] = abs(oldMin - oldMax) - (min_ * max_)
                # 保存最終數據
                attrList = ['min', 'max', 'oldMin', 'oldMax']
                rawDataList = [1, 1, 0, 1]
                appDataList = [min_, max_, oldMin, oldMax]
                #
                rawDict2 = {}
                appDict2 = {}
                for iii, attr in enumerate(attrList):
                    rawDict2[attr] = rawDataList[iii]
                    appDict2[attr] = appDataList[iii]
                rawDict1[type] = rawDict2
                appDict1[type] = appDict2
            rawDict0[self.objSrNode[i]] = rawDict1
            appDict0[self.objSrNode[i]] = appDict1
            maxDict0[self.objSrNode[i]] = maxDict1
        # 是否排除小數據
        if useValue != 3:
            for node in maxDict0:
                # 由大到小排序字典
                sort = sorted(maxDict0[node].items(), reverse=True, key=lambda item: item[1])
                # 修改原始數據
                for type in sort[:useValue]:
                    rawDict0[node][type[0]] = appDict0[node][type[0]]
            appDict0 = rawDict0
        # 設置數據
        for node in appDict0:
            for type in appDict0[node]:
                for attr in appDict0[node][type]:
                    cmds.setAttr(node + '.' + attr + type, appDict0[node][type][attr])
        # 保存起始與結束數據到 nots
        self._noteSavePoseF()

    def _noteSavePoseF(self):
        """保存起始與結束位置"""
        dict_ = readNotesF('affectSystem_data')
        if not isinstance(dict_, dict):
            return
        # locator
        dict_['label'][self.name]['pose'] = {'start': self.startData, 'end': self.endData}
        # ctrl
        dict_['label'][self.name]['ctrl pose'] = {
            'start': self.ctrlStartData, 'end': self.ctrlEndData}
        writeNotesF('affectSystem_data', dict_)

    def setCtrlF(self, mode, nameList):
        """設定控制器起始與結束位置.
        :type mode: str
            'start' | 'end'
        """
        # 讀取系統
        dict_ = readNotesF('affectSystem_data')
        if not isinstance(dict_, dict):
            return
        #
        for name in nameList:
            pose = dict_['label'][name]['ctrl pose'][mode]
            #
            for i, n in enumerate(dict_['label'][name]['ctrl']):
                for ii, attr in enumerate(['rx', 'ry', 'rz']):
                    cmds.setAttr(n + '.' + attr, pose[i][ii])

    def checkLocRrotateF(self):
        """確認 locator 座標與軸向"""
        dict_ = readNotesF('affectSystem_data')
        if not isinstance(dict_, dict):
            return
        transform = list(dict_['locator'].keys())
        if not cmds.getAttr(transform[0] + '.v'):
            cmds.showHidden(transform)
            for lo in transform:
                cmds.setAttr(lo + '.displayLocalAxis', 1)
        else:
            cmds.hide(transform)
            for lo in transform:
                cmds.setAttr(lo + '.displayLocalAxis', 0)

    def deleteAttrF(self, attrList):
        """刪除屬性, EX, SR"""
        dict_ = readNotesF('affectSystem_data')
        if not isinstance(dict_, dict):
            return
        for attr in attrList:
            # 刪除節點
            cmds.delete(dict_['label'][attr]['del'])
            # 刪除屬性
            cmds.deleteAttr('affectSystem_data', at=attr + '_switch')
            cmds.deleteAttr('affectSystem_data', at=attr)
            # 清理字典
            del (dict_['label'][attr])
            # 清理無作用 loc
            loList = copy.copy(dict_['locator'])
            for lo in loList:
                if attr in dict_['locator'][lo]:
                    dict_['locator'][lo].remove(attr)
                # 如果 LO 字典等於空 就刪除場景中 loc grp 並清除字典
                if not dict_['locator'][lo]:
                    cmds.delete(lo + '_main_grp')
                    del (dict_['locator'][lo])
            # 清除無作用 system
            if not dict_['locator']:
                cmds.delete('affectSystem_data')
            else:
                writeNotesF('affectSystem_data', dict_)


class ThRandSelect:
    def __init__(self, objs, quantity):
        """隨機選擇"""
        listLen = len(objs)
        if listLen < quantity:
            return
        # add
        self.newList = copy.copy(objs)
        self.oldList = []
        #
        range_ = listLen - quantity
        for i in range(range_):
            index = random.randint(0, listLen - (i + 1))
            self.oldList.append(self.newList.pop(index))
        cmds.select(self.newList, r=True)
