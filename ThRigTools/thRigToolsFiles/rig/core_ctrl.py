# -*- coding:utf-8 -*-
"""rig ctrl：ThBsToSkinWeight／ThLimitInformation／ThDrivenKeySystem（階段 2 批次搬移，原文逐位元搬入）。"""
from .core import *  # noqa: F401,F403


class ThBsToSkinWeight:
    """BS 轉 Skin 權重"""

    def __init__(self, mesh, bsAttrList, mainJoint=None, jointName=None, bsNode=None):
        self.mesh = mesh
        self.bsAttrList = bsAttrList
        self.mainJoint = mainJoint
        self.jointName = jointName if jointName else mesh
        self.bsNode = bsNode if bsNode else thFindBlendShapeNodeF(mesh)[0]
        # 獲取數據
        self._getDataF()
        # 創建綁定
        self._createSkinF()
        # 設定權重
        self._setWeightF()
        # 設定骨骼位置
        self._moveJointF()
        cmds.select(cl=True)

    def _moveJointF(self):
        """設定骨骼位置"""
        # 獲取每根骨骼最大值
        scaleAverageMax = 1 / self.averageMax
        dirList = [1, -1] * 3
        maxList = [(max(n) * scaleAverageMax) * dirList[i] for i, n in enumerate(self.xyzData)]
        xyzLabelList = [n for n in self.xyzLabelList for nn in range(2)]
        for i, n in enumerate(self.newJointList):
            cmds.setAttr('{}.t{}'.format(n, xyzLabelList[i]), maxList[i])

    def _setWeightF(self):
        """設定權重"""
        for i, n in enumerate(self.doIdList):
            self.cwa.dataDict[self.mainJoint][n] = self.otherWeightList[i]
            for ii, nn in enumerate(self.newJointList):
                self.cwa.dataDict[nn][n] = self.xyzDataAverage[ii][i]
        self.cwa.setWeightDataF()

    def _createSkinF(self):
        """創建綁定"""
        # 複製模型
        if not cmds.objExists('thBsToSkinMesh_grp'):
            cmds.group(em=True, n='thBsToSkinMesh_grp')
        self.newMesh = ThEditBlendShape.baseShapeF([self.mesh])[0]
        self.newMesh = cmds.rename(self.newMesh, 'jbs_{}_mesh'.format(self.jointName))
        cmds.parent(self.newMesh, 'thBsToSkinMesh_grp')
        # 創建主要權重骨骼
        cmds.select(cl=True)
        if not self.mainJoint:
            self.mainJoint = cmds.joint(n='jbs_{}_main_joint'.format(self.jointName))
        # 創建主要父骨骼
        cmds.select(cl=True)
        fatherJoint = cmds.joint(n='jbs_{}_joint'.format(self.jointName))
        # 創建次要骨骼
        self.newJointList = []
        for n in self.xyzLabelList:
            for ii in range(2):
                cmds.select(cl=True)
                self.newJointList.append(
                    cmds.joint(n='jbs_{}_{}{}_joint'.format(self.jointName, n, ii)))
        # 修改層級關係
        cmds.parent(self.newJointList, fatherJoint)
        ThAdsorptionObj([fatherJoint], self.mainJoint, 't')
        cmds.parent(fatherJoint, self.mainJoint)
        # skin
        self.skinNode = cmds.skinCluster(
            [self.mainJoint] + self.newJointList, self.newMesh, mi=1, dr=4.0, tsb=True)
        # 獲取權重
        self.cwa = ThCopyWeightApi()
        self.cwa.getWeightDataF(self.newMesh)

    def _getDataF(self):
        """獲取數據"""
        # 斷開連接
        dc = ThDisconnectConnect('ThBsToSkinWeight_ThDisconnectConnect_data')
        dc.switchF([self.bsNode], self.bsAttrList)
        # 獲取起始與結束座標
        for bsAttr in self.bsAttrList:
            cmds.setAttr('{}.{}'.format(self.bsNode, bsAttr), 0)
        startData = thGetVtxDataF(mesh=self.mesh, space='world')
        for bsAttr in self.bsAttrList:
            cmds.setAttr('{}.{}'.format(self.bsNode, bsAttr), 1)
        endData = thGetVtxDataF(mesh=self.mesh, space='world')
        # 恢復連接
        dc.switchF()
        # 獲取有變化的 id
        self.xyzLabelList = ['x', 'y', 'z']
        self.doIdList = []
        changeDataList = []
        for i, n in enumerate(startData):
            if n != endData[i]:
                self.doIdList.append(i)
                changeDataList1 = []
                for ii, nn in enumerate(self.xyzLabelList):
                    dataRange = endData[i][ii] - n[ii]
                    changeDataList1.append(dataRange)
                changeDataList.append(changeDataList1)
        # 獲取設定數據
        self.xyzData = [[0] * len(self.doIdList) for i in range(6)]
        for i, n in enumerate(changeDataList):
            for ii, nn in enumerate(self.xyzLabelList):
                if n[ii] != 0:
                    dirId = 0 if n[ii] > 0 else 1
                    self.xyzData[(ii * 2) + dirId][i] = abs(n[ii])
        # 獲取權重設定值
        self.averageMax = 1 / 3.0
        self.xyzDataAverage = [thScaleValueRangeF(i, self.averageMax) if sum(i) > 0 else i for i in
            self.xyzData]  # 平均移動值 1/3
        xyzData = ThConversionMatrix.transposeMatrixF(self.xyzDataAverage)  # 轉換矩陣格式
        self.otherWeightList = [1 - sum(i) for i in xyzData]  # 加總取得剩下的權種值


class ThLimitInformation:
    def __init__(self, objects, attr='tx', data=(-1, 1), en=(0, 0)):
        """限制屬性值工具"""
        self.objects = objects
        self.attr = attr
        self.data = data
        self.en = en
        # app
        appStr = 'cmds.transformLimits("{0}", {1}=self.data, e{1}=self.en)'
        for obj in self.objects:
            eval(appStr.format(obj, self.attr))


class ThDrivenKeySystem:
    sys = 'drivenKeySystem_data'

    def __init__(self, ctrlAttr=None, objects=None, attrList=None, isGrp=True, isPrefix=True):
        """Driven key system"""
        self.ctrlAttr = ctrlAttr
        self.objects = objects
        self.attrList = attrList
        self.isGrp = isGrp
        self.isPrefix = isPrefix
        self.prefix = ''

    def appF(self):
        self._checkF()
        # 創建紀錄用 grp
        self._sysF()
        # 創建 group
        self._grpF()
        # 設置 key
        self._keyF()
        # select
        cmds.select(self.selectObj, r=True)

    def _checkF(self):
        """檢查必要參數；UI 傳空值時給明確錯誤，不要讓前綴組裝炸 AttributeError。"""
        if not self.ctrlAttr or '.' not in self.ctrlAttr:
            raise ValueError('ctrlAttr 需要「物件.屬性」：{!r}'.format(self.ctrlAttr))

    @staticmethod
    def loadSysDataF():
        """讀取資料節點的 notes；節點不存在、空字串或不是純 literal 時回傳 {}。

        notes 內容只用 str／list／float 等 literal（舊版即為 str(dict)），
        所以用 ast.literal_eval；讀壞資料時回空字典，不讓 UI 因 eval 崩潰。
        """
        if not cmds.objExists(ThDrivenKeySystem.sys):
            return {}
        note = cmds.getAttr(ThDrivenKeySystem.sys + '.notes')
        if not note:
            return {}
        import ast  # 區域 import：避免多一個公開名稱進 rig namespace
        try:
            data = ast.literal_eval(note)
        except (ValueError, SyntaxError):
            return {}
        return data if isinstance(data, dict) else {}

    @staticmethod
    def saveSysDataF(data):
        """把系統資料寫回 notes；格式與舊版 str(dict) 相同。"""
        cmds.setAttr(ThDrivenKeySystem.sys + '.notes', str(data), type='string')

    @staticmethod
    def getDrivenKeyGrpF(data, ctrlAttr, obj):
        """從系統資料找 obj 對應的 grp；找不到回傳 None。"""
        ctrlData = (data or {}).get(ctrlAttr) or {}
        objList = ctrlData.get('obj') or []
        grpList = ctrlData.get('grp') or []
        if obj not in objList:
            return None
        index = objList.index(obj)
        return grpList[index] if index < len(grpList) else None

    def reDataF(self):
        """刷新數據"""
        if not cmds.objExists(self.sys):
            return
        data = self.loadSysDataF()
        for k, v in data.items():
            # 移除失效 grp
            objList = copy.copy(v.get('obj') or [])
            grpList = copy.copy(v.get('grp') or [])
            for g in list(grpList):
                if not cmds.objExists(g):
                    index = grpList.index(g)
                    grpList.remove(g)
                    if index < len(objList):
                        objList.pop(index)
            data[k]['obj'] = objList
            data[k]['grp'] = grpList
        self.saveSysDataF(data)
        sys.stdout.write(ThLanguage.tr('更新完成!'))

    def _sysF(self):
        """創建紀錄用 grp"""
        if not cmds.objExists(self.sys):
            cmds.group(em=True, n=self.sys)
            cmds.addAttr(self.sys, sn='nts', ln='notes', dt='string')
            cmds.setAttr(self.sys + '.notes', '{}', type='string')
        self.sysDict = self.loadSysDataF()

    def _grpF(self):
        """創建 group"""
        newObj = self.objects  # 未執行的 物件
        newGrp = self.objects  # 未執行的 grp
        sysObj = []  # 已執行的 物件
        sysGrp = []  # 已執行的 grp
        # 如果標籤存在字典，就從執行物件中，篩選出未執行過的物件
        ctrlData = self.sysDict.get(self.ctrlAttr) or {}
        if ctrlData:
            newObj = []
            newGrp = []
            # 系統紀錄的 objs
            sysObj = ctrlData.get('obj') or []
            sysGrp = ctrlData.get('grp') or []
            for obj in self.objects:
                if not obj in sysObj:
                    newObj.append(obj)
                    newGrp.append(obj)
        # 判斷是否增加 grp 與 是否增加前綴
        if self.isPrefix and self.ctrlAttr:
            self.prefix = '{}__'.format(self.ctrlAttr.replace('.', '_'))
        if self.isGrp:
            newGrp = thLocatorGrpF(newGrp)
            # 判斷是否增加前綴
            if self.isPrefix:
                newGrp = [cmds.rename(n, self.prefix + n) for n in newGrp]
        # 保存物件列表
        if ctrlData:
            ctrlData['obj'] = sysObj + newObj
            ctrlData['grp'] = sysGrp + newGrp
            self.sysDict[self.ctrlAttr] = ctrlData
        else:
            self.sysDict[self.ctrlAttr] = {'obj': sysObj + newObj, 'grp': sysGrp + newGrp}
        self.saveSysDataF(self.sysDict)

    def _keyF(self):
        """設置 key"""
        self.selectObj = []
        for obj in self.objects:
            grp = self.getDrivenKeyGrpF(self.sysDict, self.ctrlAttr, obj)
            if not grp:
                continue
            self.selectObj.append(grp)
            for attr in self.attrList:
                try:
                    cmds.setDrivenKeyframe(
                        grp + '.' + attr, cd=self.ctrlAttr, itt='linear', ott='linear')
                except:
                    pass
        # 保存物件列表
        valueList = self.sysDict[self.ctrlAttr].get('value') or []
        keyValue = cmds.getAttr(self.ctrlAttr)
        if not keyValue in valueList:
            valueList.append(keyValue)
            self.sysDict[self.ctrlAttr]['value'] = valueList
            self.saveSysDataF(self.sysDict)

    def deleteF(self, ctrlAttrs, objs=None):
        # 沒有資料節點就沒有東西可刪，也不要順手建一個
        if not cmds.objExists(self.sys):
            return
        # 讀取系統資料
        self._sysF()
        if objs:
            # 移除字典
            for ctrlAttr in ctrlAttrs:
                if ctrlAttr not in self.sysDict:
                    continue
                for obj in objs:
                    if obj in self.sysDict[ctrlAttr]['obj']:
                        # 找 index
                        index = self.sysDict[ctrlAttr]['obj'].index(obj)
                        # 刪除 grp
                        grp = self.sysDict[ctrlAttr]['grp'][index]
                        try:
                            cmds.ungroup(grp)
                        except Exception:
                            try:
                                thDeleteDrivenKeyF([grp])
                            except Exception:
                                pass
                        # 移出列表
                        self.sysDict[ctrlAttr]['obj'].pop(index)
                        self.sysDict[ctrlAttr]['grp'].pop(index)
                # 如果標籤字典為空 就刪除字典
                if not self.sysDict[ctrlAttr]['obj']:
                    del (self.sysDict[ctrlAttr])
        else:
            for ctrlAttr in ctrlAttrs:
                if ctrlAttr not in self.sysDict:
                    continue
                # 如果刪除 grp 沒報出錯誤
                try:
                    cmds.ungroup(self.sysDict[ctrlAttr]['grp'])
                # 否則刪除 driven key
                except Exception:
                    thDeleteDrivenKeyF(self.sysDict[ctrlAttr]['grp'])
                # 刪除字典
                del (self.sysDict[ctrlAttr])
        # 如果字典為空 就刪除 system data
        if not self.sysDict:
            cmds.delete(self.sys)
        # 否則寫入資料
        else:
            self.saveSysDataF(self.sysDict)

    def delNotKeyF(self):
        if not cmds.objExists(self.sys):
            return
        groupList = []
        data = self.loadSysDataF()
        valueList = data.values()
        for objGrp in valueList:
            groupList.extend(objGrp['grp'])
        cmds.delete(groupList, sc=True, uac=True)

    @staticmethod
    def getDrivenKeyAttributesF(obj):
        """
        獲取給定物件上所有有 driven key 設置的屬性
        :param obj: 物件名稱 (str)
        """
        drivenKeyData = {}
        # 獲取物件所有的 keyframe 動畫曲線
        connections = cmds.listConnections(obj, type='animCurve', source=True, destination=False) or []
        #
        for animCurve in connections:
            # 檢查動畫曲線是否是 driven key（即是否通過 setDrivenKeyframe 創建）
            if cmds.attributeQuery('input', node=animCurve, exists=True):
                # 獲取控制的屬性 (驅動值)
                driverAttr = cmds.listConnections(animCurve + '.input', source=True, destination=False, plugs=True)
                if not driverAttr:
                    continue
                driverAttr = driverAttr[0]  # 取第一個
                # 獲取動畫曲線的輸出屬性（被驅動的屬性）
                drivenAttrs = cmds.listConnections(
                    animCurve + '.output', source=False, destination=True, plugs=True) or []
                if not drivenAttrs:
                    continue
                drivenAttrName = drivenAttrs[0].split('.')[-1]
                # 獲取設置的值
                keyTimes = cmds.keyframe(animCurve, query=True, floatChange=True) or []
                keyValues = cmds.keyframe(animCurve, query=True, valueChange=True) or []
                #
                if not keyTimes:
                    continue
                #
                for time, value in zip(keyTimes, keyValues):
                    if not drivenAttrName in drivenKeyData:
                        drivenKeyData[drivenAttrName] = {}
                    drivenKeyData[drivenAttrName][time] = value
        #
        return drivenKeyData

    @staticmethod
    def getDrivenKeyDataF():
        if not cmds.objExists(ThDrivenKeySystem.sys):
            return
        #
        sysDict = ThDrivenKeySystem.loadSysDataF()
        #
        data = {}
        for ctrlAttr, _data in sysDict.items():
            data1 = {}
            for _obj, _grp in zip(_data.get('obj') or [], _data.get('grp') or []):
                grpData = ThDrivenKeySystem.getDrivenKeyAttributesF(_grp)
                data1[_obj] = grpData
            #
            data[ctrlAttr] = data1
        #
        return data

    @staticmethod
    def setDrivenKeyDataF(data):
        upData = {}
        otherData = {}
        #
        for _k, _v in data.items():
            if '.tx' in _k:
                upData[_k] = _v
            else:
                otherData[_k] = _v
        #
        ThDrivenKeySystem._setDrivenKeyDataF(upData)
        ThDrivenKeySystem._setDrivenKeyDataF(otherData)

    @staticmethod
    def _setDrivenKeyDataF(data):
        for ctrlAttr, objData in data.items():
            ctrl = ctrlAttr.split('.')[0]
            if not cmds.objExists(ctrl):
                print(f'not found ctrl: {ctrl}')
                continue
            #
            try:
                ctrlAttrValue = cmds.getAttr(ctrlAttr)
            except Exception:
                print(f'unable set: {ctrlAttr}')
                continue
            #
            for obj, attrData in objData.items():
                if not cmds.objExists(obj):
                    print(f'not found obj: {obj}')
                    continue
                #
                for attr, valueData in attrData.items():
                    cls = ThDrivenKeySystem(ctrlAttr=ctrlAttr, objects=[obj], attrList=[attr], isGrp=True, isPrefix=True)
                    # 創建紀錄用 grp
                    cls._sysF()
                    # 創建 group
                    cls._grpF()
                    #
                    for time, value in valueData.items():
                        try:
                            cmds.setAttr(ctrlAttr, float(time))
                        except Exception:
                            print(f'unable set: {ctrlAttr} = {time}')
                            continue
                        #
                        grp = cls.getDrivenKeyGrpF(cls.sysDict, ctrlAttr, obj)
                        if not grp:
                            continue
                        try:
                            cmds.setAttr(grp + '.' + attr, value)
                        except Exception:
                            print(f'not found attr: {grp}.{attr}')
                            continue
                        # 設置 key
                        cls._keyF()
            #
            try:
                cmds.setAttr(ctrlAttr, ctrlAttrValue)
            except Exception:
                pass
