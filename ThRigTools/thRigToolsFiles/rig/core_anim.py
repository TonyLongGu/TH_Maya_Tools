# -*- coding:utf-8 -*-
"""rig anim：18 個類別（階段 2 第 5 批，原文逐位元搬入，順序照原檔）。

**定義順序有語意，請勿按字母重排**（這三處在 import 當下就會解析）：
  ThLiveLinkFaceData 必須在 ThLiveLinkFace 之前（後者的 class body 取用它的 expression）；
  ThEditArkit 必須在 ThEditArkitAnimation／ThArkitCustomFace 之前（後兩者繼承它）。
順序被破壞會在 import 時直接拋 NameError，不是執行到才出錯。
"""
from .core import *  # noqa: F401,F403
from ._progress_api import _progressOperationF


class ThTexturePathSwitcher:
    def __init__(self, sysName='ThTexturePathSwitcher_data'):
        self.sysName = sysName
        #
        self.oldPrefix = None
        self.newPrefix = None
        self.data = {}  # {fileNode: originalFullPath}

    def switchF(self, oldPrefix, newPrefix, fileNodes=None):
        if cmds.objExists(self.sysName):
            cmds.select(self.sysName, r=True)
            print('object exists, skipped execution.')
            return
        #
        self.oldPrefix = os.path.normpath(oldPrefix)
        self.newPrefix = os.path.normpath(newPrefix)
        #
        fileNodes = fileNodes if fileNodes else cmds.ls(type='file')
        #
        for fileNode in fileNodes:
            attr = f"{fileNode}.fileTextureName"
            texturePath = cmds.getAttr(attr)
            if not texturePath:
                continue
            #
            normalizedPath = os.path.normpath(texturePath)
            if normalizedPath.startswith(self.oldPrefix):
                # 替換
                newPath = normalizedPath.replace(oldPrefix, newPrefix, 1)
                if not os.path.exists(newPath):
                    continue
                # 儲存歷史以便還原
                self.data[fileNode] = {'old': normalizedPath, 'new': newPath}
                #
                cmds.setAttr(attr, newPath, type="string")
                print(f"{fileNode} → {newPath}")
        #
        if self.data:
            gsd = ThGrpSaveData(self.sysName)
            gsd.setF(self.data)

    @staticmethod
    def undoF(sysNameList, mode='old'):
        """還原原本貼圖路徑"""
        for sysName in sysNameList:
            if not cmds.objExists(sysName):
                return
            #
            data = ThGrpSaveData(sysName).getF()
            #
            for fileNode, originalPathData in data.items():
                attr = f"{fileNode}.fileTextureName"
                if cmds.objExists(attr):
                    texturePath = cmds.getAttr(attr)
                    if texturePath == originalPathData[mode]:
                        continue
                    #
                    cmds.setAttr(attr, originalPathData[mode], type="string")
                    print(f"{fileNode} ← {originalPathData[mode]}")


class ThObjAverager:
    def __init__(self, objList, axisList=['x', 'y', 'z']):
        self.objList = objList
        self.axisList = axisList

    def averageF(self):
        if not self.objList:
            return
        self.objListLen = len(self.objList)
        if self.objListLen < 3:
            return
        data = self.getPositionF()
        newData = self.updateF(data)
        for _o, _d in zip(self.objList, newData):
            cmds.xform(_o, ws=True, t=_d)

    def getPositionF(self):
        """取得世界位置"""
        positionList = []
        for _obj in self.objList:
            pos = cmds.xform(_obj, q=True, ws=True, t=True)
            positionList.append(pos)
        return positionList

    def updateF(self, data):
        newData = copy.deepcopy(data)
        axisDict = {'x': 0, 'y': 1, 'z': 2}
        for _axis in self.axisList:
            axisIdx = axisDict[_axis]
            startPos = data[0][axisIdx]
            endPos = data[-1][axisIdx]
            totalDistance = endPos - startPos
            average = totalDistance / (self.objListLen - 1)
            for i in range(1, self.objListLen - 1):
                newData[i][axisIdx] = startPos + average * i
        return newData


class ThLiveLinkFaceData:
    expression = [
        {
            "annotation": "\"I\" mouth shape",
            "start": {
                "browDownLeft": 0.21457873284816742,
                "browDownRight": 0.23230095207691193,
                "browInnerUp": 0.05295718088746071,
                "browOuterUpLeft": 0.0,
                "browOuterUpRight": 0.0,
                "cheekPuff": 0.0066912416368722916,
                "cheekSquintLeft": 0.2608496844768524,
                "cheekSquintRight": 0.27977636456489563,
                "eyeBlinkLeft": 0.0,
                "eyeBlinkRight": 0.0,
                "eyeLookDownLeft": 0.0016685306327417493,
                "eyeLookDownRight": 0.0016609177691861987,
                "eyeLookInLeft": 0.10153510421514511,
                "eyeLookInRight": 0.017170583829283714,
                "eyeLookOutLeft": 0.0,
                "eyeLookOutRight": 0.0,
                "eyeLookUpLeft": 0.0,
                "eyeLookUpRight": 0.0,
                "eyeSquintLeft": 0.256565660238266,
                "eyeSquintRight": 0.25645753741264343,
                "eyeWideLeft": 0.10162687301635742,
                "eyeWideRight": 0.10143657773733139,
                "jawForward": 0.1505133956670761,
                "jawLeft": 0.0,
                "jawOpen": 0.21475030481815338,
                "jawRight": 0.05763634294271469,
                "mouthClose": 0.01642419397830963,
                "mouthDimpleLeft": 0.1205829381942749,
                "mouthDimpleRight": 0.1273447871208191,
                "mouthFrownLeft": 0.0,
                "mouthFrownRight": 0.0,
                "mouthFunnel": 0.018479956313967705,
                "mouthLeft": 0.0,
                "mouthLowerDownLeft": 0.8146460056304932,
                "mouthLowerDownRight": 0.8071060180664062,
                "mouthPressLeft": 0.06628096848726273,
                "mouthPressRight": 0.07037640362977982,
                "mouthPucker": 0.010404864326119423,
                "mouthRight": 0.007196040358394384,
                "mouthRollLower": 0.028484391048550606,
                "mouthRollUpper": 0.02724633365869522,
                "mouthShrugLower": 0.050868649035692215,
                "mouthShrugUpper": 0.04664071649312973,
                "mouthSmileLeft": 0.7793222069740295,
                "mouthSmileRight": 0.7893615365028381,
                "mouthStretchLeft": 0.26686811447143555,
                "mouthStretchRight": 0.2676262855529785,
                "mouthUpperUpLeft": 0.26058655977249146,
                "mouthUpperUpRight": 0.2750937044620514,
                "noseSneerLeft": 0.14042846858501434,
                "noseSneerRight": 0.160561203956604,
                "tongueOut": 0
            },
            "end": {
                "browDownLeft": 0.21457873284816742,
                "browDownRight": 0.23230095207691193,
                "browInnerUp": 0.05295718088746071,
                "browOuterUpLeft": 0.0,
                "browOuterUpRight": 0.0,
                "cheekPuff": 0.0066912416368722916,
                "cheekSquintLeft": 0.2608496844768524,
                "cheekSquintRight": 0.27977636456489563,
                "eyeBlinkLeft": 0.0,
                "eyeBlinkRight": 0.0,
                "eyeLookDownLeft": 0.0016685306327417493,
                "eyeLookDownRight": 0.0016609177691861987,
                "eyeLookInLeft": 0.10153510421514511,
                "eyeLookInRight": 0.017170583829283714,
                "eyeLookOutLeft": 0.0,
                "eyeLookOutRight": 0.0,
                "eyeLookUpLeft": 0.0,
                "eyeLookUpRight": 0.0,
                "eyeSquintLeft": 0.256565660238266,
                "eyeSquintRight": 0.25645753741264343,
                "eyeWideLeft": 0.10162687301635742,
                "eyeWideRight": 0.10143657773733139,
                "jawForward": 0.1505133956670761,
                "jawLeft": 0.0,
                "jawOpen": 0.0,
                "jawRight": 0.05763634294271469,
                "mouthClose": 0.01642419397830963,
                "mouthDimpleLeft": 0.1205829381942749,
                "mouthDimpleRight": 0.1273447871208191,
                "mouthFrownLeft": 0.0,
                "mouthFrownRight": 0.0,
                "mouthFunnel": 0.018479956313967705,
                "mouthLeft": 0.0,
                "mouthLowerDownLeft": 0.8146460056304932,
                "mouthLowerDownRight": 0.8071060180664062,
                "mouthPressLeft": 0.06628096848726273,
                "mouthPressRight": 0.07037640362977982,
                "mouthPucker": 0.010404864326119423,
                "mouthRight": 0.007196040358394384,
                "mouthRollLower": 0.028484391048550606,
                "mouthRollUpper": 0.02724633365869522,
                "mouthShrugLower": 0.050868649035692215,
                "mouthShrugUpper": 0.04664071649312973,
                "mouthSmileLeft": 0.7793222069740295,
                "mouthSmileRight": 0.7893615365028381,
                "mouthStretchLeft": 0.26686811447143555,
                "mouthStretchRight": 0.2676262855529785,
                "mouthUpperUpLeft": 0.26058655977249146,
                "mouthUpperUpRight": 0.2750937044620514,
                "noseSneerLeft": 0.14042846858501434,
                "noseSneerRight": 0.160561203956604,
                "tongueOut": 0
            }
        },
        {
            "annotation": "\"U\" mouth shape",
            "start": {
                "browDownLeft": 0.21457873284816742,
                "browDownRight": 0.11193771660327911,
                "browInnerUp": 0.051340892910957336,
                "browOuterUpLeft": 0.0,
                "browOuterUpRight": 0.0,
                "cheekPuff": 0.008144411258399487,
                "cheekSquintLeft": 0.11160002648830414,
                "cheekSquintRight": 0.12785258889198303,
                "eyeBlinkLeft": 8.482643170282245e-05,
                "eyeBlinkRight": 8.493602217640728e-05,
                "eyeLookDownLeft": 0.006168790627270937,
                "eyeLookDownRight": 0.00620268052443862,
                "eyeLookInLeft": 0.16034747660160065,
                "eyeLookInRight": 0.0,
                "eyeLookOutLeft": 0.0,
                "eyeLookOutRight": 0.0401802584528923,
                "eyeLookUpLeft": 0.0,
                "eyeLookUpRight": 0.0,
                "eyeSquintLeft": 0.12061461061239243,
                "eyeSquintRight": 0.1206151619553566,
                "eyeWideLeft": 0.10135731846094131,
                "eyeWideRight": 0.1013398990035057,
                "jawForward": 0.05686916410923004,
                "jawLeft": 0.0,
                "jawOpen": 0.15247348327271826,
                "jawRight": 0.05328601971268654,
                "mouthClose": 0.04159453138709068,
                "mouthDimpleLeft": 0.02176586166024208,
                "mouthDimpleRight": 0.021044228225946426,
                "mouthFrownLeft": 0.0967324823141098,
                "mouthFrownRight": 0.07573578506708145,
                "mouthFunnel": 0.6446589231491089,
                "mouthLeft": 0.011155674234032631,
                "mouthLowerDownLeft": 0.45365315675735474,
                "mouthLowerDownRight": 0.42358943819999695,
                "mouthPressLeft": 0.047413311898708344,
                "mouthPressRight": 0.0470755361020565,
                "mouthPucker": 0.11150006204843521,
                "mouthRight": 0.0,
                "mouthRollLower": 0.020790230482816696,
                "mouthRollUpper": 0.012950856238603592,
                "mouthShrugLower": 0.12470729649066925,
                "mouthShrugUpper": 0.1561959832906723,
                "mouthSmileLeft": 0.0,
                "mouthSmileRight": 0.0,
                "mouthStretchLeft": 0.14142034947872162,
                "mouthStretchRight": 0.13426846265792847,
                "mouthUpperUpLeft": 0.34551048278808594,
                "mouthUpperUpRight": 0.34695878624916077,
                "noseSneerLeft": 0.09087587147951126,
                "noseSneerRight": 0.10915215313434601,
                "tongueOut": 0
            },
            "end": {
                "browDownLeft": 0.21457873284816742,
                "browDownRight": 0.11193771660327911,
                "browInnerUp": 0.051340892910957336,
                "browOuterUpLeft": 0.0,
                "browOuterUpRight": 0.0,
                "cheekPuff": 0.008144411258399487,
                "cheekSquintLeft": 0.11160002648830414,
                "cheekSquintRight": 0.12785258889198303,
                "eyeBlinkLeft": 8.482643170282245e-05,
                "eyeBlinkRight": 8.493602217640728e-05,
                "eyeLookDownLeft": 0.006168790627270937,
                "eyeLookDownRight": 0.00620268052443862,
                "eyeLookInLeft": 0.16034747660160065,
                "eyeLookInRight": 0.0,
                "eyeLookOutLeft": 0.0,
                "eyeLookOutRight": 0.0401802584528923,
                "eyeLookUpLeft": 0.0,
                "eyeLookUpRight": 0.0,
                "eyeSquintLeft": 0.12061461061239243,
                "eyeSquintRight": 0.1206151619553566,
                "eyeWideLeft": 0.10135731846094131,
                "eyeWideRight": 0.1013398990035057,
                "jawForward": 0.05686916410923004,
                "jawLeft": 0.0,
                "jawOpen": 0.0,
                "jawRight": 0.05328601971268654,
                "mouthClose": 0.04159453138709068,
                "mouthDimpleLeft": 0.02176586166024208,
                "mouthDimpleRight": 0.021044228225946426,
                "mouthFrownLeft": 0.0967324823141098,
                "mouthFrownRight": 0.07573578506708145,
                "mouthFunnel": 0.6446589231491089,
                "mouthLeft": 0.011155674234032631,
                "mouthLowerDownLeft": 0.45365315675735474,
                "mouthLowerDownRight": 0.42358943819999695,
                "mouthPressLeft": 0.047413311898708344,
                "mouthPressRight": 0.0470755361020565,
                "mouthPucker": 0.11150006204843521,
                "mouthRight": 0.0,
                "mouthRollLower": 0.020790230482816696,
                "mouthRollUpper": 0.012950856238603592,
                "mouthShrugLower": 0.12470729649066925,
                "mouthShrugUpper": 0.1561959832906723,
                "mouthSmileLeft": 0.0,
                "mouthSmileRight": 0.0,
                "mouthStretchLeft": 0.14142034947872162,
                "mouthStretchRight": 0.13426846265792847,
                "mouthUpperUpLeft": 0.34551048278808594,
                "mouthUpperUpRight": 0.34695878624916077,
                "noseSneerLeft": 0.09087587147951126,
                "noseSneerRight": 0.10915215313434601,
                "tongueOut": 0
            }
        }
    ]


class ThLiveLinkFace:
    _bsDict = {
        'browDownLeft': 41,
        'browDownRight': 42,
        'browInnerUp': 43,
        'browOuterUpLeft': 44,
        'browOuterUpRight': 45,
        'cheekPuff': 46,
        'cheekSquintLeft': 47,
        'cheekSquintRight': 48,
        'eyeBlinkLeft': 0,
        'eyeBlinkRight': 7,
        'eyeLookDownLeft': 1,
        'eyeLookDownRight': 8,
        'eyeLookInLeft': 2,
        'eyeLookInRight': 9,
        'eyeLookOutLeft': 3,
        'eyeLookOutRight': 10,
        'eyeLookUpLeft': 4,
        'eyeLookUpRight': 11,
        'eyeSquintLeft': 5,
        'eyeSquintRight': 12,
        'eyeWideLeft': 6,
        'eyeWideRight': 13,
        'headPitch': 53,
        'headRoll': 54,
        'headYaw': 52,
        'jawForward': 14,
        'jawLeft': 15,
        'jawOpen': 17,
        'jawRight': 16,
        'leftEyePitch': 56,
        'leftEyeRoll': 57,
        'leftEyeYaw': 55,
        'mouthClose': 18,
        'mouthDimpleLeft': 27,
        'mouthDimpleRight': 28,
        'mouthFrownLeft': 25,
        'mouthFrownRight': 26,
        'mouthFunnel': 19,
        'mouthLeft': 21,
        'mouthLowerDownLeft': 37,
        'mouthLowerDownRight': 38,
        'mouthPressLeft': 35,
        'mouthPressRight': 36,
        'mouthPucker': 20,
        'mouthRight': 22,
        'mouthRollLower': 31,
        'mouthRollUpper': 32,
        'mouthShrugLower': 33,
        'mouthShrugUpper': 34,
        'mouthSmileLeft': 23,
        'mouthSmileRight': 24,
        'mouthStretchLeft': 29,
        'mouthStretchRight': 30,
        'mouthUpperUpLeft': 39,
        'mouthUpperUpRight': 40,
        'noseSneerLeft': 49,
        'noseSneerRight': 50,
        'rightEyePitch': 59,
        'rightEyeRoll': 60,
        'rightEyeYaw': 58,
        'tongueOut': 51}
    namespace = ''
    isApp = False
    port = 22222
    th = None
    serverSocket = None
    callbackId = None
    #
    _pollSec = 0.5  # 收包輪詢間隔；只影響 stop 的反應速度，不改封包格式
    _idleWarnSec = 5.0  # 連續多久沒收到包就 warning（原本是 socket 的 5 秒 timeout）
    _joinTimeoutSec = 2.0  # stop 等執行緒收尾的上限
    #
    ignoreExpressionValue = .05
    startExpression = None
    endExpression = None
    arkitData = [0.0] * 61
    expression = copy.copy(ThLiveLinkFaceData.expression)  # 修改動作(前/ 後)數據
    doExpression = []  # 編譯後的表達式數據
    animData = {}  # 保存動畫時間與修改後數據
    #
    ctrlHead = None
    headPitchAxis = 'x'
    headYawAxis = 'y'
    headRollAxis = 'z'
    headPitchDir = -45
    headYawDir = -45
    headRollDir = -45
    headScale = 1.2
    #
    isTongue = False
    appAttrList = []

    @classmethod
    def delExpressionF(cls, index):
        cls.expression.pop(index)

    @classmethod
    def defExpressionF(cls):
        cls.expression = copy.copy(ThLiveLinkFaceData.expression)

    @classmethod
    def doExpressionF(cls):
        """產生表達式資料"""
        cls.doExpression = []
        eye = ThEditArkit.eyeAttrList
        mouth = ThEditArkit.mouthAttrList + ['tongueOut']
        for n in cls.expression:  # 循環表達式
            # 獲取主要設定值(將改變的值提取出來)
            mainList = []
            for nn in ThEditArkit.attrTongueList:
                if n['start'][nn] != n['end'][nn]:
                    value = n['end'][nn] - n['start'][nn]
                    mainList.append([nn, value])
            # 獲取驅動值列表(將大於指定值的屬性提取出來)
            eyeList = [[x, n['start'][x]] for x in eye if n['start'][x] > cls.ignoreExpressionValue]
            mouthList = [[x, n['start'][x]] for x in mouth if n['start'][x] > cls.ignoreExpressionValue]
            for nn in mainList:
                otherList = eyeList if nn[0] in eye else mouthList  # 判斷要使用的列表
                otherList = [x for x in otherList if x[0] != nn[0]]  # 排除自己
                # 如果沒有資料就跳過
                if not otherList:
                    continue
                # 獲取權重(屬性, 當值到達, 影響的權重)
                averageList = [x[1] for x in otherList]
                averageList = thAverageDataF(averageList)
                otherList = [[x[0], x[1], averageList[i]] for i, x in enumerate(otherList)]
                # 整合資料(當 otherList 到達這些值後 nn[0] 要加上 nn[1])
                cls.doExpression.append([nn, otherList])

    @classmethod
    def addExpressionF(cls, annotation='', ignoreValue=.05):
        cls.ignoreExpressionValue = ignoreValue
        cls.doExpression = []
        if cls.startExpression != cls.endExpression:
            cls.expression.append(
                {'annotation': annotation, 'start': cls.startExpression, 'end': cls.endExpression})

    @classmethod
    def toExpressionListF(cls, mode, index):
        if not cls.expression:
            return
        for k, v in cls.expression[index][mode].items():
            cmds.setAttr(f'{cls.namespace}{k}_ARKIT_ctrl.tx', v)

    @classmethod
    def toExpressionF(cls, mode):
        doData = cls.startExpression if mode == 'start' else cls.endExpression
        if doData:
            for k, v in doData.items():
                cmds.setAttr(f'{cls.namespace}{k}_ARKIT_ctrl.tx', v)

    @classmethod
    def getExpressionF(cls, mode, namespace=None):
        cls.namespace = namespace if namespace else cls.namespace
        #
        if not cmds.objExists(f'{cls.namespace}ARKIT_ctrl_grp'):
            cmds.warning(
                tr('rig.core_anim.th_live_link_face.controller_not_found_in_the_scene_please_make_su'))
            return
        #
        if not cmds.play(q=True, st=True):
            cmds.play(st=False)
        #
        data = {x: cmds.getAttr(f'{cls.namespace}{x}_ARKIT_ctrl.tx') for x in ThEditArkit.attrTongueList}
        if mode == 'start':
            cls.startExpression = data
        else:
            cls.endExpression = data

    @classmethod
    def appExpressionF(cls, bsData):
        for funcData in cls.doExpression:
            mainName = funcData[0][0]  # 要操作的 bs
            mainValue = bsData[mainName]  # 獲取 bs 值
            # clamp(當前值 / 定義值) * 加權最大值
            weight = sum(cls.clampF(bsData[x[0]] / x[1]) * x[2] for x in funcData[1])
            mainValue = mainValue + (funcData[0][1] * weight)  # 獲取設定值
            mainValue = cls.clampF(mainValue)  # 限制最大最小值
            bsData[mainName] = mainValue
        return bsData

    @classmethod
    def modifyValueF(cls, bsData, isScaleEyeBlink=0):
        """優化 BS 值"""
        eyeBlinkRange = cmds.getAttr(f'{cls.namespace}ARKIT_ctrl.eyeBlinkRange')
        if eyeBlinkRange:
            for n in lr:
                mainName = f'eyeBlink{n}'
                mainValue = bsData[mainName]
                mainValue = cls._getRangeValueF(mainValue, isScaleEyeBlink, eyeBlinkRange)
                mainValue = cls.clampF(mainValue)
                bsData[mainName] = mainValue
        return bsData

    @classmethod
    def appF(cls, port=None, namespace=None, startFrame=1, isTongue=True):
        """開始接收 iPhone LiveLink 資料；回傳是否成功啟動。"""
        cls.isTongue = isTongue
        cls.port = port if port else cls.port
        cls.namespace = namespace if namespace else cls.namespace
        cls.animData = {}  # 初始化保存數據
        cls.doExpressionF()  # 產生表達式資料
        cls.appAttrList = ThEditArkit.attrTongueList if cls.isTongue else ThEditArkit.attrList  # 設置動畫要使用哪個列表
        #
        if not cmds.objExists(f'{cls.namespace}ARKIT_ctrl_grp'):
            cmds.warning(
                tr('rig.core_anim.th_live_link_face.controller_not_found_in_the_scene_please_make_su'))
            return False
        # 重入安全：先收掉既有連線，不留第二條執行緒
        cls._stopThreadF()
        # 使用 DG 評估模式
        if cmds.evaluationManager(q=True, mode=True)[0] != 'off':
            cmds.evaluationManager(mode='off')
        cls.endF()  # 結束
        cls._disconnectAnimF()  # 斷開控制, 頭部控制, 表情控制器動畫
        # 連線（socket 綁不起來時 _openSocketF 已 warning）
        if not cls._startThreadF():
            return False
        # 創建一個時間軸改變的回調
        cls.addEventCallbackF()
        #
        cmds.currentTime(startFrame)
        if not cmds.play(q=True, st=True):
            cmds.play(st=True)
        return True

    @classmethod
    def _disconnectAnimF(cls):
        """斷開控制, 頭部控制, 表情控制器動畫"""
        # 斷開控制器動畫
        ctrlList = [f'{cls.namespace}{x}_ARKIT_ctrl' for x in ThEditArkit.attrTongueList]
        ThDisconnectConnect('ThLiveLinkFace_data').switchF(ctrlList, ['tx'])
        # 斷開頭部控制器動畫
        if cls.ctrlHead:
            ThDisconnectConnect('ThLiveLinkFaceHead_data').switchF(ctrlList, ['rx', 'ry', 'rz'])
        # 斷開表情控制器動畫
        ThArkitCustomFace(cls.namespace).disconnectAnimCtrlF('disconnect')

    @classmethod
    def _openSocketF(cls):
        """建立 UDP socket；port 綁不起來時 warning 並回傳 False。"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            sock.bind(('', cls.port))
            sock.settimeout(cls._pollSec)
        except OSError as error:
            sock.close()
            cmds.warning(tr('rig.core_anim.th_live_link_face.cannot_bind_port_format', p0=cls.port, p1=error))
            return False
        cls.serverSocket = sock
        return True

    @classmethod
    def _closeSocketF(cls):
        """關閉目前 socket；可重入。"""
        sock, cls.serverSocket = cls.serverSocket, None
        if sock is None:
            return
        try:
            sock.close()
        except OSError:
            pass

    @classmethod
    def _stopThreadF(cls):
        """停止讀包執行緒並關 socket；可重入，沒有連線時什麼都不做。"""
        cls.isApp = False
        cls._closeSocketF()
        thread, cls.th = cls.th, None
        if thread is None:
            return
        if thread.is_alive():
            thread.join(cls._joinTimeoutSec)
            if thread.is_alive():
                cmds.warning(tr('rig.core_anim.th_live_link_face.livelink_thread_did_not_finish_within_seconds_format', p0=cls._joinTimeoutSec))

    @classmethod
    def _startThreadF(cls):
        """啟動讀包執行緒；已在跑就先停掉，保證同時只有一條。"""
        cls._stopThreadF()
        if not cls._openSocketF():
            return False
        cls.isApp = True
        cls.th = threading.Thread(target=cls.connectF, name=cls.__name__, daemon=True)
        cls.th.start()
        return True

    @classmethod
    def parsePacketF(cls, payload):
        """把一包 LiveLink Face UDP payload 解成 61 個 float。

        封包格式與改動前一致：41 bytes 標頭、4 bytes big-endian 名稱長度、名稱、
        17 bytes、61 個 big-endian float。長度不足或名稱長度不合法時回傳 None。
        """
        if len(payload) < 45:
            return None
        nameLength = struct.unpack('!i', payload[41:45])[0]
        if nameLength < 0:
            return None
        dataStart = 45 + nameLength + 17
        if len(payload) < dataStart + 244:  # 61 * 4
            return None
        return struct.unpack('!61f', payload[dataStart:dataStart + 244])

    @classmethod
    def connectF(cls):
        """讀包迴圈（薄層）：只收包、解包，不改場景。"""
        sock = cls.serverSocket
        lastDataTime = time.time()
        warned = False
        try:
            while cls.isApp:
                try:
                    payload = sock.recvfrom(1024)[0]
                except socket.timeout:
                    if not warned and time.time() - lastDataTime >= cls._idleWarnSec:
                        cmds.warning(tr('rig.core_anim.th_live_link_face.no_data_received_within_the_timeout'))
                        warned = True
                    continue
                except OSError as error:
                    if cls.isApp:  # stop 時主動關 socket 不算錯誤
                        cmds.warning(tr('rig.core_anim.th_live_link_face.failed_to_read_livelink_data_format', p0=error))
                    break
                arkitData = cls.parsePacketF(payload)
                if arkitData is None:  # 壞包直接丟掉，連線繼續
                    continue
                cls.arkitData = arkitData
                lastDataTime = time.time()
                warned = False
        finally:
            try:
                sock.close()
            except OSError:
                pass

    @classmethod
    def applyArkitDataF(cls, arkitData):
        """把 61 個通道值套到 ARKIT 控制器（不含時間軸記錄）。

        回傳 (表情 ctrl 值 dict, 頭部 ctrl 旋轉 dict)；沒有 ctrlHead 時後者為 {}。
        """
        # 表情動畫
        bsDataDict = {x: arkitData[cls._bsDict[x]] for x in cls._bsDict.keys()}  # 轉為 dict
        bsDataDict = cls.appExpressionF(bsDataDict)  # 表達式
        for n in cls.appAttrList:
            cmds.setAttr(f'{cls.namespace}{n}_ARKIT_ctrl.tx', bsDataDict[n])
        # 頭部動畫
        headData = {}
        if cls.ctrlHead:
            headData = {
                f'{cls.ctrlHead}.r{cls.headPitchAxis}':
                    arkitData[cls._bsDict['headPitch']] * (cls.headPitchDir * cls.headScale),
                f'{cls.ctrlHead}.r{cls.headYawAxis}':
                    arkitData[cls._bsDict['headYaw']] * (cls.headYawDir * cls.headScale),
                f'{cls.ctrlHead}.r{cls.headRollAxis}':
                    arkitData[cls._bsDict['headRoll']] * (cls.headRollDir * cls.headScale)}
            for k, v in headData.items():
                cmds.setAttr(k, v)
        return bsDataDict, headData

    @classmethod
    def setAnimF(cls):
        """設置控制器"""
        if not cls.arkitData:
            return
        bsDataDict, headData = cls.applyArkitDataF(cls.arkitData)
        animData = {'face': bsDataDict}
        if headData:
            animData['head'] = headData
        cls.animData[cmds.currentTime(q=True)] = animData

    @classmethod
    def keyF(cls, namespace):
        """設置 KEY"""
        cls.namespace = namespace
        if not cmds.objExists(f'{cls.namespace}ARKIT_ctrl_grp'):
            cmds.warning(
                tr('rig.core_anim.th_live_link_face.controller_not_found_in_the_scene_please_make_su'))
            return
        if not cls.animData:
            return
        # key iphone ctrl
        for k, v in cls.animData.items():
            for attr in ThEditArkit.attrTongueList:
                cmds.setKeyframe(
                    f'{cls.namespace}{attr}_ARKIT_ctrl',
                    time=k, at='tx', value=v['face'][attr])
            if 'head' in v:
                for kk, vv in v['head'].items():
                    ctrl, ctrlAttr = kk.split('.')
                    cmds.setKeyframe(ctrl, time=k, at=ctrlAttr, value=vv)

    @classmethod
    def bakeToCtrlKeyF(cls, namespace):
        """烘焙到控制器"""
        cls.namespace = namespace
        if not cmds.objExists(f'{cls.namespace}ARKIT_ctrl_grp'):
            cmds.warning(
                tr('rig.core_anim.th_live_link_face.controller_not_found_in_the_scene_please_make_su'))
            return
        gsd = ThGrpSaveData(f'{cls.namespace}ARKIT_ctrl_grp')
        data = gsd.getF()
        if not data:
            return
        if not 'exFormat' in data:
            return
        timeMin = int(cmds.playbackOptions(q=True, min=True))
        timeMax = int(cmds.playbackOptions(q=True, max=True))
        acf = ThArkitCustomFace(cls.namespace)
        acf.disconnectAnimCtrlF('disconnect')  # 斷開表情控制器動畫
        acf.modifyConnectModeExF('on')  # 創建 EX
        # 獲取有建立 EX 的 ctrl.attr 列表
        ctrlAttrList = data['exFormat'].split('\n')
        ctrlAttrList = [x.split(' = ')[0] for x in ctrlAttrList if x]
        ctrlAttrList = [x.format(cls.namespace) for x in ctrlAttrList]
        # 獲取動畫數據
        animData = {}
        for i in range(timeMax - timeMin):
            time = timeMin + i
            cmds.currentTime(time)
            animData1 = {}
            for nn in ctrlAttrList:
                animData1[nn] = cmds.getAttr(nn)
            animData[time] = animData1
        acf.modifyConnectModeExF('off')  # 刪除 EX
        ThDisconnectConnect('ThLiveLinkFaceCtrl_data').switchF()  # 連接表情控制器動畫
        # 刪除 iphone 控制器動畫並回到預設值
        ipCtrlList = [f'{cls.namespace}{x}_ARKIT_ctrl' for x in ThEditArkit.attrTongueList]
        cmds.delete(ipCtrlList, channels=True, unitlessAnimationCurves=False, hierarchy=0, controlPoints=0, shape=0)
        for n in ipCtrlList:
            cmds.setAttr(f'{n}.tx', 0)
        # KEY
        cmds.setKeyframe(
            [f'{cls.namespace}{x}' for x in data['ctrlAttr'].keys()],
            time=timeMin, breakdown=0, preserveCurveShape=0, hierarchy='none', controlPoints=0, shape=0)
        for k, v in animData.items():  # time, {ctrlAttr: value}
            for kk, vv in v.items():
                ctrl, attr = kk.split('.')
                cmds.setKeyframe(ctrl, time=k, at=attr, value=vv)

    @classmethod
    def timeChangedCallbackF(cls, *args, **kwargs):
        """註冊回調函數"""
        cls.setAnimF()

    @classmethod
    def addEventCallbackF(cls):
        """創建一個時間軸改變的回調（重複呼叫不會疊加）。"""
        if cls.callbackId:
            om2.MMessage.removeCallback(cls.callbackId)
        cls.callbackId = om2.MEventMessage.addEventCallback('timeChanged', cls.timeChangedCallbackF)

    @classmethod
    def endF(cls):
        """結束連線；可重入，控制器不存在時仍會停止執行緒。"""
        # 先收掉背景資源，場景狀態不該讓執行緒留著
        if cls.callbackId:
            try:
                om2.MMessage.removeCallback(cls.callbackId)
            except Exception as error:  # noqa: BLE001 回調可能已被 Maya 清掉
                cmds.warning(tr('rig.core_anim.th_live_link_face.failed_to_remove_livelink_callback_format', p0=error))
            cls.callbackId = None
        cls._stopThreadF()
        #
        if cmds.play(q=True, st=True):
            cmds.play(st=False)
        if not cmds.objExists(f'{cls.namespace}ARKIT_ctrl_grp'):
            cmds.warning(
                tr('rig.core_anim.th_live_link_face.controller_not_found_in_the_scene_please_make_su'))
            return
        # 恢復連線
        ThDisconnectConnect('ThLiveLinkFace_data').switchF()
        ThDisconnectConnect('ThLiveLinkFaceHead_data').switchF()
        ThArkitCustomFace(cls.namespace).disconnectAnimCtrlF('connect')  # 連接表情控制器動畫
        # 保存表達式起始姿勢
        cls.getExpressionF('start')

    @classmethod
    def _getRangeValueF(cls, value, minus, scale=1.0):
        """減慢啟動時間"""
        return (value - minus) * (1 / (1 - (minus * scale)))

    @classmethod
    def _getCurveBendF(cls, value, valueRange=1.0, scale=1.0):
        """形成曲線"""
        return ((math.sin((value / valueRange) * 3.14159) * scale) + 1) * value

    @classmethod
    def clampF(cls, value, minValue=0, maxValue=1):
        """限制值區間"""
        return max(min(value, maxValue), minValue)


class ThEditArkit:
    attrList = ['browDownLeft', 'browDownRight', 'browInnerUp', 'browOuterUpLeft',
        'browOuterUpRight', 'cheekPuff', 'cheekSquintLeft', 'cheekSquintRight', 'eyeBlinkLeft',
        'eyeBlinkRight', 'eyeLookDownLeft', 'eyeLookDownRight', 'eyeLookInLeft',
        'eyeLookInRight', 'eyeLookOutLeft', 'eyeLookOutRight', 'eyeLookUpLeft',
        'eyeLookUpRight', 'eyeSquintLeft', 'eyeSquintRight', 'eyeWideLeft', 'eyeWideRight',
        'jawForward', 'jawLeft', 'jawOpen', 'jawRight', 'mouthClose', 'mouthDimpleLeft',
        'mouthDimpleRight', 'mouthFrownLeft', 'mouthFrownRight', 'mouthFunnel', 'mouthLeft',
        'mouthLowerDownLeft', 'mouthLowerDownRight', 'mouthPressLeft', 'mouthPressRight',
        'mouthPucker', 'mouthRight', 'mouthRollLower', 'mouthRollUpper', 'mouthShrugLower',
        'mouthShrugUpper', 'mouthSmileLeft', 'mouthSmileRight', 'mouthStretchLeft',
        'mouthStretchRight', 'mouthUpperUpLeft', 'mouthUpperUpRight', 'noseSneerLeft',
        'noseSneerRight']
    attrTongueList = attrList + ['tongueOut']
    # Edit face shape(關鍵部位的 shape)
    eyeSphereBs = ['eyeLookOutLeft', 'eyeLookOutRight', 'eyeLookInLeft', 'eyeLookInRight',
        'eyeLookDownRight', 'eyeLookDownLeft', 'eyeBlinkLeft', 'eyeBlinkRight',
        'eyeSquintRight', 'eyeLookUpLeft', 'eyeLookUpRight', 'eyeSquintLeft']
    teethBs = ['mouthClose', 'jawRight', 'jawForward', 'jawLeft', 'jawOpen']
    # Edit ARKIT add shape(分為眼睛與嘴巴兩部分)
    eyeAttrList = ['browDownLeft', 'browDownRight', 'browInnerUp', 'browOuterUpLeft',
        'browOuterUpRight', 'cheekSquintLeft', 'cheekSquintRight', 'eyeBlinkLeft',
        'eyeBlinkRight', 'eyeLookDownLeft', 'eyeLookDownRight', 'eyeLookInLeft',
        'eyeLookInRight', 'eyeLookOutLeft', 'eyeLookOutRight', 'eyeLookUpLeft',
        'eyeLookUpRight', 'eyeSquintLeft', 'eyeSquintRight', 'eyeWideLeft', 'eyeWideRight']
    mouthAttrList = ['jawForward', 'jawLeft', 'cheekPuff', 'jawOpen', 'jawRight',
        'mouthClose', 'mouthDimpleLeft', 'mouthDimpleRight', 'mouthFrownLeft',
        'mouthFrownRight', 'mouthFunnel', 'mouthLeft', 'mouthLowerDownLeft',
        'mouthLowerDownRight', 'mouthPressLeft', 'mouthPressRight', 'mouthPucker',
        'mouthRight', 'mouthRollLower', 'mouthRollUpper', 'mouthShrugLower', 'mouthShrugUpper',
        'mouthSmileLeft', 'mouthSmileRight', 'mouthStretchLeft', 'mouthStretchRight',
        'mouthUpperUpLeft', 'mouthUpperUpRight', 'noseSneerLeft', 'noseSneerRight']
    l = [x for x in attrList if 'Left' in x]
    r = [x.replace('Left', 'Right') for x in l]
    # Edit ARKIT split shape
    eyeLR = [x for x in eyeAttrList if 'Left' in x or 'Right' in x]
    mouthLR = [x for x in mouthAttrList if 'Left' in x or 'Right' in x]
    eye = list(set(eyeAttrList) - set(eyeLR))
    mouth = list(set(mouthAttrList) - set(mouthLR))
    eyeLList = [x for x in eyeLR if 'Left' in x]
    eyeRList = [x for x in eyeLR if 'Right' in x]
    mouthLList = [x for x in mouthLR if 'Left' in x]
    mouthRList = [x for x in mouthLR if 'Right' in x]


class ThEditArkitAnimation(ThEditArkit):
    mainCtrl = None
    ctrlList = []

    def mirrorAttrF(self, direction, namespace=''):
        """鏡像屬性"""
        # 統一左右數值
        setDict = {'left': [self.r, self.l], 'right': [self.l, self.r]}
        for i in range(len(self.l)):
            data = cmds.getAttr(f'{namespace}{setDict[direction][0][i]}_ARKIT_ctrl.translateX')
            cmds.setAttr(f'{namespace}{setDict[direction][1][i]}_ARKIT_ctrl.translateX', data)

    def connectShapeF(self, useSelectList=None):
        """關聯 blend shape"""
        blendShapeList = []
        if useSelectList:
            blendShapeList = useSelectList
        else:
            blendShapeList = cmds.ls(type='blendShape')
        if not blendShapeList:
            return
        # 刪除 key
        cmds.delete(blendShapeList, sc=True, c=True, uac=False)
        # 連接 shape
        for blendShape in blendShapeList:
            for attr in self.attrTongueList:
                if not cmds.attributeQuery(attr, node=blendShape, exists=True):
                    continue
                '''
                if cmds.listConnections(f'{blendShape}.{attr}'):
                    continue
                '''
                try:
                    cmds.connectAttr(f'{attr}_ARKIT_ctrl.export_data', f'{blendShape}.{attr}', f=True)
                except:
                    pass

    def ctrlF(self, font='Noto Sans TC', isCreateDetailAttr=False):
        """創建控制器"""
        if cmds.objExists('ARKIT_ctrl_grp'):
            return
        if not cmds.objExists('face_ctrl_main_grp'):
            cmds.group(em=True, n='face_ctrl_main_grp')
        cmds.group(em=True, n='ARKIT_ctrl_grp')
        cmds.parent('ARKIT_ctrl_grp', 'face_ctrl_main_grp')
        # 創建主要控制器
        self.mainCtrl = cmds.curve(
            n='ARKIT_ctrl',
            d=1, p=[(-1, 1, 0), (18, 1, 0), (18, -30, 0), (-1, -30, 0), (-1, 1, 0)], k=[0, 1, 2, 3, 4])
        for n in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v']:
            cmds.setAttr(f'{self.mainCtrl}.{n}', e=True, channelBox=True)
        txtList = thCreateTxtF('ARKIT', [self.mainCtrl], 1, font=font)
        cmds.move(-0.9, 1.2, 0, r=True)
        cmds.parent(self.mainCtrl, 'ARKIT_ctrl_grp')
        # 創建屬性控制器
        add = 1
        moveY = 0
        moveX = 0
        for n in self.attrTongueList:
            if n == 'jawForward':
                moveY = 0
                moveX = 8
            rccCls = ThRigCreateCtrl(n + '_ARKIT', 'right', scale=1)
            grp = rccCls.mainGrp
            cmds.parent(grp, self.mainCtrl)
            cmds.move(moveX, moveY, 0, grp)
            txtList = thCreateTxtF(n, [grp], .7, font)
            cmds.move(1.456396, -0.150942, 0, txtList, r=True)
            #
            ctrl = rccCls.ctrlName
            self.ctrlList.append(ctrl)
            cmds.addAttr(ctrl, ln='scale_data', at='double', dv=1, k=True)
            cmds.addAttr(ctrl, ln='export_data', at='double', k=True)
            moveY -= add
            #
            cmds.setAttr(ctrl + '.scale_data', keyable=False, channelBox=True)
        # 創建 EX
        self.generallyExF()
        # 關聯 blend shape
        self.connectShapeF()
        # 創建細節控制屬性
        if isCreateDetailAttr:
            self._createDetailAttrF()
        cmds.select('ARKIT_ctrl_grp', r=True)

    def _createDetailAttrF(self):
        """創建細節控制屬性"""
        # 添加屬性
        cmds.addAttr(self.mainCtrl, ln='eyeBlinkLeft_in', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='eyeBlinkRight_in', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='browDown_eyeBlink_left', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='browDown_eyeBlink_right', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='cheekSquint_eyeBlink_left', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='cheekSquint_eyeBlink_right', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='eyeSquint_eyeBlink_left', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='eyeSquint_eyeBlink_right', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='mTeethJawOpenValue', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='mTeethJawOpen', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='mTeethBackValue', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='mTeethBack', at='double', dv=0, k=True)
        cmds.addAttr(self.mainCtrl, ln='mTeethUpDn', at='double', dv=0, k=True)
        # 創建公式
        ex = ''
        ex += f'{self.mainCtrl}.eyeBlinkLeft_in = sin(eyeBlinkLeft_ARKIT_ctrl.export_data * 3.14);\n'
        ex += f'{self.mainCtrl}.eyeBlinkRight_in = sin(eyeBlinkRight_ARKIT_ctrl.export_data * 3.14);\n'
        ex += f'{self.mainCtrl}.browDown_eyeBlink_left = browDownLeft_ARKIT_ctrl.export_data * eyeBlinkLeft_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.browDown_eyeBlink_right = browDownRight_ARKIT_ctrl.export_data * eyeBlinkRight_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.cheekSquint_eyeBlink_left = cheekSquintLeft_ARKIT_ctrl.export_data * eyeBlinkLeft_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.cheekSquint_eyeBlink_right = cheekSquintRight_ARKIT_ctrl.export_data * eyeBlinkRight_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.eyeSquint_eyeBlink_left = eyeSquintLeft_ARKIT_ctrl.export_data * eyeBlinkLeft_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.eyeSquint_eyeBlink_right = eyeSquintRight_ARKIT_ctrl.export_data * eyeBlinkRight_ARKIT_ctrl.export_data;\n'
        ex += f'{self.mainCtrl}.mTeethJawOpen = jawOpen_ARKIT_ctrl.export_data * {self.mainCtrl}.mTeethJawOpenValue;\n'
        ex += f'{self.mainCtrl}.mTeethBack = ((mouthSmileLeft_ARKIT_ctrl.export_data + mouthSmileRight_ARKIT_ctrl.export_data) / 2) * {self.mainCtrl}.mTeethBackValue;\n'
        self.exNode = cmds.expression(n=f'{self.mainCtrl}_detailAttr_EX#', s=ex)

    def _doLockF(self, objList, mode):
        """lock"""
        for obj in objList:
            cmds.setAttr('{}_ARKIT_ctrl.export_data'.format(obj), lock=mode)

    def generallyExF(self):
        """創建 EX"""
        self._doLockF(self.attrTongueList, False)  # unlock
        if cmds.objExists('ARKIT_ATTR_CTRL_EX'):
            cmds.delete('ARKIT_ATTR_CTRL_EX')
        ctrlList = [attr + '_ARKIT_ctrl' for attr in self.attrTongueList]
        ex = ''
        for i, attr in enumerate(self.attrTongueList):
            ex += '{0}.export_data = {0}.translateX * {0}.scale_data;\n'.format(ctrlList[i])
        cmds.expression(n='ARKIT_ATTR_CTRL_EX', s=ex)
        self._doLockF(self.attrTongueList, True)  # lock

    def ctrlConnectF(self, refAttrObj='Base', ctrlNamespase=''):
        for attr in self.attrList:
            cmds.connectAttr(f'{refAttrObj}.{attr}', f'{ctrlNamespase}{attr}_ARKIT_ctrl.tx', f=True)

    def styleCtrlConnectF(self, refAttrObj='Base', ctrlNamespase=''):
        ex = '''\
{ctrl}L_eye_ctrl.translateX = {base}.eyeLookOutLeft - {base}.eyeLookInLeft;
{ctrl}L_eye_ctrl.translateY = {base}.eyeLookUpLeft - {base}.eyeLookDownLeft;
{ctrl}R_eye_ctrl.translateX = {base}.eyeLookInRight - {base}.eyeLookOutRight;
{ctrl}R_eye_ctrl.translateY = {base}.eyeLookUpRight - {base}.eyeLookDownRight;
{ctrl}mouth_ctrl.translateY = (({base}.mouthShrugLower + {base}.mouthShrugUpper) / 2) - {base}.jawOpen;
{ctrl}mouth_ctrl.translateX = {base}.mouthLeft - {base}.mouthRight;
{ctrl}cheekPuff_ctrl.translateY = {base}.cheekPuff;
{ctrl}mouthRollUpper_ctrl.translateX = {base}.mouthRollUpper - {base}.mouthPucker;
{ctrl}mouthRollUpper_ctrl.translateY = {base}.mouthFunnel - {base}.mouthRollLower;
{ctrl}mouthClose_ctrl.translateX = clamp(0,{base}.jawOpen,{base}.mouthClose);
{ctrl}L_mouth_ctrl.translateX = {base}.mouthDimpleLeft;
{ctrl}L_mouth_ctrl.translateY = {base}.mouthSmileLeft - {base}.mouthFrownLeft;
{ctrl}R_mouth_ctrl.translateX = - {base}.mouthDimpleRight;
{ctrl}R_mouth_ctrl.translateY = {base}.mouthSmileRight - {base}.mouthFrownRight;
{ctrl}L_mouth_mouthPress_ctrl.translateY = {base}.mouthPressLeft - {base}.mouthStretchLeft;
{ctrl}R_mouth_mouthPress_ctrl.translateY = {base}.mouthPressRight - {base}.mouthStretchRight;
{ctrl}mouthLowerDown_ctrl.translateY = - max({base}.mouthLowerDownLeft, {base}.mouthLowerDownRight);
{ctrl}mouthLowerDown_ctrl.translateX = {base}.mouthLowerDownLeft - {base}.mouthLowerDownRight;
{ctrl}mouthUpperUp_ctrl.translateY = max({base}.mouthUpperUpLeft, {base}.mouthUpperUpRight);
{ctrl}mouthUpperUp_ctrl.translateX = {base}.mouthUpperUpLeft - {base}.mouthUpperUpRight;
{ctrl}noseSneer_ctrl.translateY = max({base}.noseSneerLeft, {base}.noseSneerRight);
{ctrl}noseSneer_ctrl.translateX = {base}.noseSneerLeft - {base}.noseSneerRight;
{ctrl}mouth1_ctrl.translateY = {base}.jawForward;
{ctrl}mouth1_ctrl.translateX = {base}.jawLeft - {base}.jawRight;
{ctrl}L_eyeBlink_ctrl.translateX = {base}.eyeWideLeft - {base}.cheekSquintLeft;
{ctrl}L_eyeBlink_ctrl.translateY = {base}.eyeSquintLeft - {base}.eyeBlinkLeft;
{ctrl}R_eyeBlink_ctrl.translateX = {base}.eyeWideRight - {base}.cheekSquintRight;
{ctrl}R_eyeBlink_ctrl.translateY = {base}.eyeSquintRight - {base}.eyeBlinkRight;
{ctrl}browInnerUp_ctrl.translateY = {base}.browInnerUp;
{ctrl}browDown_ctrl.translateY = - max({base}.browDownLeft, {base}.browDownRight);
{ctrl}browDown_ctrl.translateX = {base}.browDownLeft - {base}.browDownRight;
{ctrl}browOuterUp_ctrl.translateY = max({base}.browOuterUpLeft, {base}.browOuterUpRight);
{ctrl}browOuterUp_ctrl.translateX = {base}.browOuterUpLeft - {base}.browOuterUpRight;
'''
        ex = ex.format(ctrl=ctrlNamespase, base=refAttrObj)
        if cmds.objExists('ARKIT_ANIM_CONNECT_CTRL_EX'):
            cmds.delete('ARKIT_ANIM_CONNECT_CTRL_EX')
        cmds.expression(n='ARKIT_ANIM_CONNECT_CTRL_EX', s=ex)


class ThArkitCustomFace(ThEditArkit):
    iphoneSys = 'ARKIT_ctrl_grp'

    def __init__(self, namespace=''):
        """
        data = {
            'ctrlAttr': {控制器: [屬性,]},
            'mesh': [模型,],
            'exFormat': EX f'{命名空間}公式',
            'exNode: EX 節點,
            'face': 動畫,
        """
        self.namespace = namespace
        #
        ThEditArkitAnimation().ctrlF()  # 創建控制器
        self.gsd = ThGrpSaveData(f'{self.namespace}{self.iphoneSys}', defData={})
        self.data = self.gsd.getF()

    def saveMeshF(self, meshList):
        """保存模型數據"""
        # 創建 or 讀取資料
        self.data['mesh'] = meshList
        self.gsd.setF(self.data)

    def saveCtrlF(self, ctrlList=None):
        """保存控制器數據"""
        if not cmds.objExists(f'{self.namespace}{self.iphoneSys}'):
            cmds.warning(
                tr('rig.core_anim.th_arkit_custom_face.1_the_controller_cannot_be_found_in_the_scene_2'))
            return
        # 調整時間軸
        cmds.currentUnit(time='ntsc')
        cmds.currentTime(0)
        cmds.playbackOptions(min=0)
        cmds.playbackOptions(max=52)
        self.modifyConnectModeBsF('off')  # 斷開 BS
        # 如果已存在 data 判斷是否表情 ctrl 回到 frame
        if 'exFormat' in self.data:
            # key to ctrl
            for i, n in enumerate(['base'] + self.attrTongueList):  # 時間
                for kk, vv in self.data['ctrlAttr'].items():  # 控制器
                    for iii, nnn in enumerate(vv):  # 屬性
                        try:
                            cmds.setKeyframe(f'{kk}.{nnn}', time=i, value=self.data['face'][n][kk][iii], breakdown=0)
                        except:
                            pass
            # 刪除 EX 公式
            self.data.pop('exFormat')
            self.gsd.setF(self.data)
        # 如果有輸入新控制器
        if ctrlList:
            # 連接 iphone shapes
            bsList = cmds.ls(type='blendShape')
            if 'mesh' in self.data:
                if self.data['mesh']:
                    bsList = list(set(bsList) - set(thFindBlendShapeNodeF(self.data['mesh'])))
            if bsList:
                ThEditArkitAnimation().connectShapeF(bsList)
            #
            cmds.bakeResults(
                ctrlList,
                sm=True, t=(0, 52), sb=1, osr=1, dic=True, pok=True, sac=False,
                ral=False, rba=False, bol=False, mr=True, cp=False, s=True)
            # 獲取 attr list
            attrDict = {}
            for n in ctrlList:
                attrList = cmds.listAttr(n, m=True, k=True, r=True, se=True, v=True, w=True, c=True, u=True)
                if attrList:
                    attrDict[n] = attrList
            # save
            self.data['ctrlAttr'] = attrDict
            self.gsd.setF(self.data)
        # KEY ip ctrl
        for n in ThEditArkit.attrTongueList:  # 第 0 格設置 key
            cmds.setKeyframe(f'{n}_ARKIT_ctrl', time=0, at='tx', value=0)
        thBatchSetKeyF([f'{x}_ARKIT_ctrl' for x in ThEditArkit.attrTongueList], 'tx', 1, 1, 0)  # 逐步啟動
        cmds.select(f'{self.namespace}{self.iphoneSys}', r=True)

    def frameToCtrlF(self):
        """表情 frame 到 ctrl"""
        if not cmds.objExists(f'{self.namespace}{self.iphoneSys}'):
            cmds.warning(
                tr('rig.core_anim.th_arkit_custom_face.1_the_controller_cannot_be_found_in_the_scene_2'))
            return
        self.modifyConnectModeBsF('off')  # 斷開 BS
        # 使用 DG 評估模式
        if cmds.evaluationManager(q=True, mode=True)[0] != 'off':
            cmds.evaluationManager(mode='off')
        # 如果已經創建連接就不執行
        if 'exFormat' in self.data:
            return
        # 定義 base 並初始化數據
        cmds.currentTime(0)
        baseData = {k: [cmds.getAttr(f'{k}.{x}') for x in v] for k, v in self.data['ctrlAttr'].items()}
        self.data['face'] = {'base': baseData}
        # 獲取動畫表情數據
        for i, nn in enumerate(self.attrTongueList):
            cmds.currentTime(i + 1)
            data = {}
            for k, v in self.data['ctrlAttr'].items():
                data[k] = [cmds.getAttr(f'{k}.{x}') for x in v]
            self.data['face'][nn] = data
        # 刪除控制器 key
        cmds.currentTime(0)
        cmds.delete(
            list(self.data['ctrlAttr'].keys()), channels=True, unitlessAnimationCurves=False,
            hierarchy=0, controlPoints=0, shape=0)
        # 創建 BS
        if 'mesh' in self.data:
            if self.data['mesh']:
                ThEditBlendShape.offEditF()  # 關閉編輯狀態
                # 使用進度條
                with _progressOperationF(2) as progress:
                    progress.start(0, 'Face', len(ThEditArkit.attrTongueList))
                    for n in ThEditArkit.attrTongueList:  # 循環表情
                        progress.step(0)
                        # 設定 pose
                        for kk, vv in self.data['face'][n].items():  # 控制器, 屬性值列表
                            for iii, vvv in enumerate(vv):  # id, 屬性值
                                cmds.setAttr(f"{kk}.{self.data['ctrlAttr'][kk][iii]}", vvv)
                        # 複製模型
                        copyMeshList = [cmds.duplicate(x, rr=True)[0] for x in self.data['mesh']]
                        # 設定 pose 回預設
                        for kk, vv in self.data['face']['base'].items():  # 控制器, 屬性值列表
                            for iii, vvv in enumerate(vv):  # id, 屬性值
                                cmds.setAttr(f"{kk}.{self.data['ctrlAttr'][kk][iii]}", vvv)
                        progress.start(1, 'Mesh', len(self.data['mesh']))
                        # 創建或修改 BS
                        for ii, nn in enumerate(self.data['mesh']):
                            progress.step(1)
                            bsNodeList = thFindBlendShapeNodeF(nn)  # 找 BS 節點
                            if bsNodeList:
                                bsNode = bsNodeList[0]
                            else:
                                bsNode = cmds.blendShape(nn, n=f'{nn}BsNode#', automatic=True)[0]  # 創建 BS 節點
                            #
                            if cmds.attributeQuery(n, node=bsNode, exists=True):  # 如果屬性已存在
                                cmds.setAttr(f'{bsNode}.{n}', 1)  # 開啟設定值
                                bsAttrId = ThEditBlendShape.findIdAttrF(bsNode, n)  # 找屬性對應 ID
                                cmds.sculptTarget(bsNode, e=True, target=int(bsAttrId[7:-1]))  # 開啟編輯狀態
                                ThSetMeshPoint().applyF(copyMeshList[ii], nn)  # 頂點數值傳遞
                                cmds.setAttr(f'{bsNode}.{n}', 0)  # 關閉設定值
                            else:
                                ThEditBlendShape.addShapeF([bsNode], 1, 0, n)  # 創建一個新的並開啟編輯狀態
                                ThSetMeshPoint().applyF(copyMeshList[ii], nn)  # 頂點數值傳遞
                                cmds.setAttr(f'{bsNode}.{n}', 0)  # 關閉設定值
                        cmds.delete(copyMeshList)
                    ThEditBlendShape.offEditF()  # 關閉編輯狀態
        # 獲取 EX 公式
        exFormat = ''
        for k, v in self.data['ctrlAttr'].items():  # 控制器, [屬性列表]
            ex = ''
            for ii, nn in enumerate(v):
                valueList = [self.data['face'][nnn][k][ii] - self.data['face']['base'][k][ii] for
                    nnn in self.attrTongueList]
                exList = [f'({valueList[i]} * {{0}}{x}_ARKIT_ctrl.export_data)' for i, x in
                    enumerate(self.attrTongueList) if valueList[i] != 0]
                if exList:
                    ex1 = ' + '.join(exList)
                    ex1 = f"{{0}}{k}.{nn} = ({ex1}) + {self.data['face']['base'][k][ii]};\n"
                    ex += ex1
            if ex:
                exFormat += ex
        self.data['exFormat'] = exFormat  # 保存 EX 公式
        self.modifyConnectModeBsF('on')  # 連接 BS
        self.gsd.setF(self.data)  # 存檔

    def deleteCtrlKeyF(self):
        """刪除 key"""
        if not cmds.objExists(f'{self.namespace}{self.iphoneSys}'):
            cmds.warning(
                tr('rig.core_anim.th_arkit_custom_face.1_the_controller_cannot_be_found_in_the_scene_2'))
            return
        if not self.data:
            return
        # 如果沒有 EX 就創建
        if not 'exFormat' in self.data:
            self.frameToCtrlF()
        # 刪除控制器 key
        cmds.currentTime(0)
        faceCtrlList = list(self.data['ctrlAttr'].keys())
        iphoneCtrlList = [f'{x}_ARKIT_ctrl' for x in ThEditArkit.attrTongueList]
        cmds.delete(
            faceCtrlList + iphoneCtrlList,
            channels=True, unitlessAnimationCurves=False, hierarchy=0, controlPoints=0, shape=0)
        # iphone ctrl 回到預設值
        for n in iphoneCtrlList:
            cmds.setAttr(f'{n}.tx', 0)
        # 連接 BS
        self.modifyConnectModeBsF('on')

    def modifyConnectModeExDefF(self):
        """表情控制器回到預設值"""
        for k, v in self.data['ctrlAttr'].items():
            for ii, nn in enumerate(v):
                cmds.setAttr(f'{self.namespace}{k}.{nn}', self.data['face']['base'][k][ii])

    def disconnectAnimCtrlF(self, mode='disconnect'):
        """斷開表情控制器動畫"""
        if not self.data:
            return
        # 斷開動畫連接
        if mode == 'disconnect':
            if not 'ctrlAttr' in self.data:
                return
            ThDisconnectConnect('ThArkitCustomFace_disconnectAnimCtrlF_data').switchF(
                doList=[f'{self.namespace}{x}' for x in self.data['ctrlAttr'].keys()],
                typeList=[
                    'animBlendNodeAdditiveRotation',
                    'animBlendNodeAdditiveDL',
                    'animBlendNodeAdditiveScale',
                    'animBlendNodeBoolean',
                    'animCurveTL', 'animCurveTA', 'animCurveTU'])
            self.modifyConnectModeExDefF()  # 表情控制器回到預設值
        elif mode == 'connect':
            ThDisconnectConnect('ThArkitCustomFace_disconnectAnimCtrlF_data').switchF()

    def modifyConnectModeExF(self, mode):
        """創建或刪除 EX"""
        # 修改 EX
        if not 'exFormat' in self.data:
            return
        if mode == 'on':
            # 創建
            if 'exNode' in self.data:
                return
            self.modifyConnectModeExDefF()  # 表情控制器回到預設值
            exNode = cmds.expression(
                n=f'ThArkitCustomFace_modifyConnectModeF_EX#', s=self.data['exFormat'].format(self.namespace))
            self.data['exNode'] = exNode  # 保存數據
            self.modifyConnectModeBsF('off')  # 斷開 BS
        elif mode == 'off':
            # 刪除 EX
            if not 'exNode' in self.data:
                return
            cmds.delete(self.data['exNode'])
            self.data.pop('exNode')  # 刪除數據
            self.modifyConnectModeBsF('on')  # 連接 BS
            self.modifyConnectModeExDefF()  # 表情控制器回到預設值
        self.gsd.setF(self.data)

    def modifyConnectModeBsF(self, mode):
        """斷開或連接 BS"""
        if not 'mesh' in self.data:
            return
        for n in [f'{self.namespace}{x}' for x in self.data['mesh']]:
            bsNodeList = thFindBlendShapeNodeF(n)  # 找 BS 節點
            if not bsNodeList:
                continue
            for nn in ThEditArkit.attrTongueList:
                if not cmds.attributeQuery(nn, node=bsNodeList[0], exists=True):  # 如果屬性不存在就跳過
                    continue
                connectNode = cmds.listConnections(f'{bsNodeList[0]}.{nn}')
                if mode == 'on':
                    if connectNode:  # 如果已經連接就跳過
                        continue
                    cmds.connectAttr(f'{self.namespace}{nn}_ARKIT_ctrl.export_data', f'{bsNodeList[0]}.{nn}')
                elif mode == 'off':
                    if not connectNode:  # 如果沒有連接就跳過
                        continue
                    cmds.disconnectAttr(f'{self.namespace}{nn}_ARKIT_ctrl.export_data', f'{bsNodeList[0]}.{nn}')
                    cmds.setAttr(f'{bsNodeList[0]}.{nn}', 0)

    def openArkitFileF(self):
        if not cmds.objExists(f'{self.namespace}{self.iphoneSys}'):
            cmds.warning(
                tr('rig.core_anim.th_arkit_custom_face.1_the_controller_cannot_be_found_in_the_scene_2'))
            return
        # 開啟 CSV 檔案
        path = cmds.file(q=True, sn=True) or 'D:/'
        fileList = cmds.fileDialog2(
            startingDirectory=path, fileFilter=('ARKIT File (*.csv)'), fm=1)
        if not fileList:
            return
        with open(fileList[0]) as csvfile:
            # 讀取 CSV 檔案內容
            data = csv.reader(csvfile)
            dataList = list(data)
            # 獲取 frame list
            time = [float(x[0][9:-4]) / 2.0 for x in dataList[1:]]  # 取出格數
            time = [(x - time[0]) % 30 for x in time]  # 初始化起始值
            # 獲取疊加值
            start = 0
            add = 0
            addList = []
            for n in time:
                if n < start:
                    add += 30
                addList.append(add)
                start = n
            # 加上疊加值
            time = [x + addList[i] for i, x in enumerate(time)]
            # 獲取屬性對應 id
            arkitIdDict = {x: dataList[0].index('{}{}'.format(x[0].upper(), x[1:])) for x in
                self.attrTongueList}
            # 使用進度條
            with _progressOperationF(1) as progress:
                progress.start(0, tr('rig.core.message.progress_time'), len(time[::2]))
                for i, n in enumerate(time[::2]):  # 時間
                    progress.step(0)
                    for nn in self.attrTongueList:
                        attr = '{}_ARKIT_ctrl.translateX'.format(nn)
                        cmds.setKeyframe(
                            attr, time=n, value=float(dataList[1:][i * 2][arkitIdDict[nn]]),
                            breakdown=0)


class ThSmoothIkAnim:
    def __init__(self):
        self.clsName = type(self).__name__
        self.sysName = self.clsName + '_data'

    def _keyFrameF(self):
        """key"""
        for i, animValueList in enumerate(self.data['animValueList']):
            for ii, animValues in enumerate(animValueList):
                cmds.setKeyframe(
                    self.data['locJointList'][ii] + '.tx', t=self.timeRange[0] + i, v=animValues)
        # 創建動畫層
        animLayerName = self.clsName + '_animLayer'
        if cmds.objExists(animLayerName):
            cmds.delete(animLayerName)
        cmds.animLayer(animLayerName)
        cmds.select(self.mainCtrl, r=True)
        cmds.animLayer(animLayerName, e=True, addSelectedObjects=True)
        # key to ctrl
        valueList = []
        for time in range(self.timeRange[0], self.timeRange[1] + 1):
            cmds.currentTime(time)
            valueList1 = []
            for attr in ['tx', 'ty', 'tz']:
                valueList1.append(cmds.getAttr('{}.{}'.format(self.data['mainCtrlLoc'], attr)))
            valueList.append(valueList1)
        for i, time in enumerate(range(self.timeRange[0], self.timeRange[1] + 1)):
            for ii, attr in enumerate(['tx', 'ty', 'tz']):
                cmds.setKeyframe(
                    '{}.{}'.format(self.mainCtrl, attr), bd=0, hi='none', cp=0, s=0,
                    al=animLayerName, t=time, itt='spline', ott='spline', v=valueList[i][ii])

    def _smoothAnimF(self):
        """smooth"""
        matrix = ThConversionMatrix.transposeMatrixF(self.data['animValueList'])
        for i in range(self.smoothLoop):
            newMatrix = []
            for ii, m in enumerate(matrix):
                newMatrix1 = [m[0]]  # 加上開頭
                for iii in range(1, len(m) - 1):  # 去掉頭尾
                    now = m[iii]
                    if now != self.data['sumDisValueList'][ii] or self.ifSmoothMaxValue:
                        past = m[iii - 1]
                        future = m[iii + 1]
                        # 計算新值
                        average = (now + past + future) / 3
                        deviation = average - now
                        newValue = now + (deviation * 1)
                        newMatrix1.append(newValue)
                    else:
                        newMatrix1.append(now)
                newMatrix1.append(m[-1])  # 加上結尾
                newMatrix.append(newMatrix1)
            matrix = newMatrix
        self.data['animValueList'] = ThConversionMatrix.transposeMatrixF(matrix)
        self.gsd.setF(self.data)

    def _disF(self, objs):
        disLocGrp = cmds.group(em=True, n=self.clsName + '_disLoc_grp#')
        disLoc1 = cmds.group(em=True, n=self.clsName + '_disLoc1_#')
        disLoc2 = cmds.group(em=True, n=self.clsName + '_disLoc2_#')
        dis = cmds.createNode('distanceBetween', n=self.clsName + '_dis#')
        cmds.connectAttr(disLoc1 + '.worldMatrix', dis + '.inMatrix1', f=True)
        cmds.connectAttr(disLoc2 + '.worldMatrix', dis + '.inMatrix2', f=True)
        cmds.pointConstraint([objs[0], disLoc1], offset=[0, 0, 0], w=1)
        cmds.pointConstraint([objs[1], disLoc2], offset=[0, 0, 0], w=1)
        cmds.parent(disLoc1, disLoc2, disLocGrp)
        cmds.parent(disLocGrp, self.disLocGrp)
        self.data['deleteList'].append(dis)
        return dis

    def _createLocF(self):
        # 創建 sys
        self.gsd = ThGrpSaveData(self.sysName)
        self.data = {}
        self.data['refList'] = self.refList
        self.data['timeRange'] = self.timeRange
        self.data['deleteList'] = [self.sysName]
        self.data['sumDisValueScale'] = self.sumDisValueScale
        # 分析列表
        doRefList = ThConversionMatrix.reshapeListToRowsF(self.refList, 4)
        # 創建 loc
        self.disLocGrp = cmds.group(em=True, n=self.clsName + '_main_disLoc_grp')
        cmds.parent(self.disLocGrp, self.sysName)
        locJointList = []
        locJointGrpList = []
        disNodeList = []
        sumDisValueList = []
        for doRef in doRefList:
            # loc
            cmds.select(cl=True)
            joint1 = cmds.joint(n=self.clsName + '_locJoint1_#')
            cmds.select(cl=True)
            joint2 = cmds.joint(n=self.clsName + '_locJoint2_#')
            ThAdsorptionObj([joint1], doRef[3], 't', ifFreeze=True)
            ThAdsorptionObj([joint2], doRef[0], 't', ifFreeze=True)
            cmds.parent(joint2, joint1)
            cmds.joint(joint1, e=True, oj='xyz', secondaryAxisOrient='zup', ch=True, zso=True)
            cmds.joint(joint2, e=True, oj='none', ch=True, zso=True)
            jointGrp = thLocatorGrpF([joint1])[0]
            cmds.parent(jointGrp, self.sysName)
            locJointList.append(joint2)
            locJointGrpList.append(jointGrp)
            # 約束
            cmds.pointConstraint([doRef[3], jointGrp], offset=[0, 0, 0], w=1)
            cmds.aimConstraint(
                [doRef[0], jointGrp], o=[0, 0, 0], w=1, aim=[1, 0, 0], u=[0, 1, 0], wut='vector',
                wu=[0, 1, 0])
            # 測量距離
            disNodeList1 = [self._disF([x, doRef[i % 3]]) for i, x in enumerate(doRef[:3], 1)]
            disNodeList.append(disNodeList1)
            sumDisValueList.append(
                sum([cmds.getAttr(x + '.distance') for x in disNodeList1[:2]]) * self.sumDisValueScale)
        cmds.hide(locJointGrpList)
        # 複製主控制器
        mainCtrlLoc = cmds.duplicate(self.mainCtrl, rr=True, po=True, rc=True)[0]
        thLockHiddenAttrF([mainCtrlLoc], lock=False)
        cmds.pointConstraint(locJointList + [mainCtrlLoc], mo=True, w=1)
        # 產生動畫曲線數據
        animValueList = []
        for time in range(self.timeRange[0], self.timeRange[1] + 1):
            animValueList1 = []
            for ii, doRef in enumerate(doRefList):
                cmds.currentTime(time)
                disValue = cmds.getAttr(disNodeList[ii][2] + '.distance')
                animValue = sumDisValueList[ii] if disValue > sumDisValueList[ii] else disValue
                animValueList1.append(animValue)
            animValueList.append(animValueList1)
        # 保存資料
        self.data['locJointList'] = locJointList
        self.data['animValueList'] = animValueList
        self.data['sumDisValueList'] = sumDisValueList
        self.data['mainCtrlLoc'] = mainCtrlLoc
        self.data['deleteList'].append(mainCtrlLoc)
        self.gsd.setF(self.data)

    def deleteF(self):
        if cmds.objExists(self.sysName):
            self.gsd = ThGrpSaveData(self.sysName)
            self.data = self.gsd.getF()
            cmds.delete(self.data['deleteList'])

    def applyF(
        self, refList, mainCtrl, timeRange, ifSmoothMaxValue=True, smoothLoop=1,
        sumDisValueScale=1):
        self.refList = refList
        self.mainCtrl = mainCtrl
        self.timeRange = timeRange
        self.ifSmoothMaxValue = ifSmoothMaxValue
        self.smoothLoop = smoothLoop
        self.sumDisValueScale = sumDisValueScale
        if len(self.refList) % 4 != 0:
            cmds.warning(tr('rig.core_anim.th_smooth_ik_anim.select_objects_quantity_wrong'))
            return
        #
        if cmds.objExists(self.sysName):
            self.gsd = ThGrpSaveData(self.sysName)
            self.data = self.gsd.getF()
            if (self.data['timeRange'] != self.timeRange or
                    self.data['refList'] != self.refList or
                    self.data['sumDisValueScale'] != self.sumDisValueScale):
                #
                cmds.delete(self.data['deleteList'])
                if cmds.objExists('ThSmoothIkAnim_animLayer'):
                    cmds.delete('ThSmoothIkAnim_animLayer')
                self._createLocF()
            self._smoothAnimF()
            self._keyFrameF()
        else:
            self._createLocF()
            self._smoothAnimF()
            self._keyFrameF()


class ThModifyPivotBoundingBox:
    def __init__(self, objList, dir='-x'):
        """軸心移動到邊界"""
        dirDict = {'-x': [0, 0], 'x': [3, 0], '-y': [1, 1], 'y': [4, 1], '-z': [2, 2], 'z': [5, 2]}
        for obj in objList:
            boundingBox = cmds.xform(obj, q=True, bb=True, ws=True)
            pivot = cmds.xform(obj, q=True, ws=True, rp=True)
            pivot[dirDict[dir][1]] = boundingBox[dirDict[dir][0]]
            cmds.xform(obj, ws=True, a=True, rp=pivot)
            cmds.xform(obj, ws=True, a=True, sp=pivot)


class ThResetBlendShape:
    """匯出與匯入 blend shape"""

    def resetF(self, meshList):
        # 匯出失敗（空選取、重複名稱、未存檔）就不要匯入，避免吃舊資料
        if not self.exportF(meshList):
            return
        # 匯入 BS
        self.importF()

    def importF(self):
        """匯入 BS"""
        if not cmds.objExists('ThResetBlendShape'):
            return
        # 讀取資料
        rbs = ThGrpSaveData('ThResetBlendShape')
        nodeDict = rbs.getF()
        # 匯入
        for data in nodeDict['data']:
            # 刪除
            if cmds.objExists(data[1]):
                cmds.delete(data[1])
            # 創建
            cmds.blendShape(data[0], automatic=True, n=data[1])
            cmds.blendShape(data[1], e=True, ip=data[2])
        ThDisconnectConnect('ThResetBlendShape_ThDisconnectConnect_data').switchF()
        # 刪除資料夾
        shutil.rmtree(nodeDict['path'])
        # 刪除保存數據
        cmds.delete('ThResetBlendShape')

    def exportF(self, meshList):
        """匯出 BS；成功回傳 True，提前結束回傳 False。"""
        if not meshList:
            return False
        # debug
        for n in meshList:
            if '|' in n:
                cmds.warning(
                    tr('rig.core_anim.th_reset_blend_shape.the_select_object_has_the_same_name_please_renam'))
                return False
        if cmds.objExists('ThResetBlendShape'):
            cmds.delete('ThResetBlendShape')
        # 創建資料夾
        self.path = cmds.file(q=True, sn=True)
        if not self.path:
            cmds.warning(tr('rig.core_anim.th_reset_blend_shape.please_save_the_current_file_first'))
            return False
        nodeDict = {}
        nodeDictData = []
        self.nameSp = os.path.splitext(self.path)
        nodeDict['path'] = self.nameSp[0] + 'BsFolder'
        if not os.path.isdir(nodeDict['path']):
            os.mkdir(nodeDict['path'])
        # 匯出
        for mesh in meshList:
            nodeList = thFindBlendShapeNodeF(mesh)
            for node in nodeList:
                filePath = '{}/{}.shp'.format(nodeDict['path'], node)
                nodeDictData.append([mesh, node, filePath])
                cmds.blendShape(node, e=True, ep=filePath)
        nodeDict['data'] = nodeDictData
        # 保存資料
        ThDisconnectConnect('ThResetBlendShape_ThDisconnectConnect_data').switchF(
            [n[1] for n in nodeDict['data']])
        rbs = ThGrpSaveData('ThResetBlendShape')
        rbs.setF(nodeDict)
        cmds.select(meshList, r=True)
        return True


class ThGrpSaveData:
    """保存數據"""
    system = 'ThGrpSaveData_data'

    def __init__(self, system=None, data=None, defData='""'):
        self.system = system if system else self.system
        #
        sysNote = f'{self.system}.notes'
        if not cmds.objExists(self.system):
            cmds.group(em=True, n=self.system)
        if not cmds.attributeQuery('nts', node=self.system, exists=True):
            cmds.addAttr(self.system, sn='nts', ln='notes', dt='string')
            cmds.setAttr(sysNote, defData, type='string')
        if not data is None:
            cmds.setAttr(sysNote, data, type='string')

    def setF(self, data):
        self.data = data
        writeNotesF(self.system, self.data)

    def getF(self):
        if cmds.objExists(self.system):
            self.data = readNotesF(self.system)
            return self.data


class ThEditSelectJointSkinWeight:
    """編輯指定骨骼權重"""

    def editF(self, mesh, jointList, copyWeightMode='copy'):
        if cmds.objExists('ThEditSelectJointSkinWeight_data'):
            return
        # 使用進度條
        with _progressOperationF(1) as progress:
            progress.start(0, '', 5)
            #
            self.mesh = mesh
            self.jointList = [j for j in jointList if cmds.nodeType(j) == 'joint']
            self.copyWeightMode = copyWeightMode
            self.skinNode = thFindSkinNodeF([self.mesh])[0]
            # 添加骨骼列表
            progress.step(0, tr('rig.core_anim.th_edit_select_joint_skin_weight.add_joints'))
            self._reJointListF(self.mesh, self.jointList)
            # 獲取 vtx list
            progress.step(0, tr('rig.core_anim.th_edit_select_joint_skin_weight.get_vtx_list'))
            self._getSkinVtxF()
            # 複製權重模型
            progress.step(0, tr('rig.core_anim.th_edit_select_joint_skin_weight.copy_weight_mdl'))
            self._copySkinMeshF()
            # 複製編輯權重模型
            progress.step(0, tr('rig.core_anim.th_edit_select_joint_skin_weight.copy_edit_weight_mdl'))
            self._copyEditSkinMeshF()
            # hidden
            try:
                cmds.hide(self.mesh)
                cmds.hide(self.newMesh)
                cmds.showHidden(self.newEditMesh)
            except:
                pass
            # 影藏其他骨骼
            scJointList = [x for x in cmds.ls(type='joint') if cmds.getAttr(f'{x}.drawStyle') == 0]
            scJointDrawStyleData = {x: cmds.getAttr(f'{x}.drawStyle') for x in scJointList}
            doScJointList = list(set(scJointList) - set(self.jointList))
            for j in doScJointList:
                cmds.setAttr(f'{j}.drawStyle', 2)
            # maya 2022 沒辦法設定
            try:
                for j in self.jointList:
                    cmds.setAttr(f'{j}.drawStyle', 3)
            except:
                pass
            # save
            progress.step(0, 'Save')
            data = {
                'mesh': self.mesh,
                'jointList': self.jointList,
                'newMesh': self.newMesh,
                'newEditMesh': self.newEditMesh,
                'doScJointList': doScJointList,
                'scJointDrawStyleData': scJointDrawStyleData}
            gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
            gsd.setF(data)
            # parent
            cmds.parent(self.newMesh, self.newEditMesh, 'ThEditSelectJointSkinWeight_data')
            # select
            cmds.select(self.newEditMesh, r=True)
            #

    @staticmethod
    def backF():
        # 讀取數據
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        #
        try:
            cmds.showHidden(data['mesh'])
        except:
            pass
        # 顯示其他骨骼
        for j, v in data['scJointDrawStyleData'].items():
            cmds.setAttr(f'{j}.drawStyle', v)
        #
        cmds.delete('ThEditSelectJointSkinWeight_data')

    def copyWeightF(self, ifOm2=False):
        # 讀取數據
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        # 導回權重
        if not ifOm2:
            csaw = ThCopySkinAndWeight([data['newMesh']], [data['mesh']])
            csaw.copySkinF()
            csaw.copyWeightF()
        else:
            ThCopyWeightApi().copyWeightF(data['newMesh'], data['mesh'])
        #
        __class__.backF()
        #
        cmds.select(data['mesh'], r=True)

    def modifyF(self):
        # 讀取數據
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        # 轉移權重
        ThMoveSkinWeightOm2(
            objs=[data['newMesh']], oldJointList=data['jointList'][:-1],
            newJointList=[data['jointList'][-1]])
        # 添加骨骼列表
        self._reJointListF(data['newEditMesh'], data['jointList'])
        # 拆分權重
        ThTwoObjWeightBlend(
            refObj=data['newEditMesh'], mainObjList=[data['newMesh']],
            refJointList=data['jointList'], mainJointList=[data['jointList'][-1]], om2=True,
            doPruneWeightsArgList=True)
        try:
            cmds.showHidden(data['newMesh'])
            cmds.hide(data['newEditMesh'])
        except:
            pass

    def _reJointListF(self, mesh, jointList):
        """添加骨骼列表"""
        skinJointList = thFindSkinJointF([mesh])
        for j in jointList:
            if not j in skinJointList:
                cmds.skinCluster(self.skinNode, e=True, ai=j, wt=0)

    def _copyEditSkinMeshF(self):
        """複製編輯權重模型"""
        self.newEditMesh = cmds.duplicate(self.newMesh, rr=True)[0]
        self.newEditMesh = cmds.rename(self.newEditMesh, 'ThEditSelectJointSkinWeight_newEditMesh#')
        newEditMeshVtxList = ['{}.{}'.format(self.newEditMesh, n) for n in self.skinVtxList]
        newEditMeshFaceList = cmds.polyListComponentConversion(newEditMeshVtxList, tf=True)
        cmds.select(newEditMeshFaceList, r=True)
        # mel.eval('PolySelectTraverse 2;')  # 減少選擇範圍
        cmds.select('{}.f[*]'.format(self.newEditMesh), tgl=True)
        if cmds.ls(sl=True):
            cmds.delete()
        # 複製權重
        skinObjList = self.jointList + [self.newEditMesh]
        if self.copyWeightMode == 'myFunc':
            cmds.skinCluster(skinObjList, tsb=True, obeyMaxInfluences=False)
            ThCopyWeightApi().copyNameWeightF(self.mesh, self.newEditMesh)
        elif self.copyWeightMode == 'name':
            cmds.skinCluster(skinObjList, tsb=True, obeyMaxInfluences=False)
            ThCopySkinAndWeight([self.mesh], [self.newEditMesh]).copyWeightF('name')
        elif self.copyWeightMode == 'skin':
            cmds.skinCluster(skinObjList, mi=1, dr=4, tsb=True)
        # 解鎖變換
        for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
            cmds.setAttr('{}.{}'.format(self.newEditMesh, attr), lock=False, keyable=True)

    def _copySkinMeshF(self):
        """複製權重模型"""
        self.newMesh = cmds.duplicate(self.mesh, rr=True)[0]
        self.newMesh = cmds.rename(self.newMesh, 'ThEditSelectJointSkinWeight_newMesh')
        ThClearChShapeNode([self.newMesh])
        ThCopyWeightApi().copyWeightF(self.mesh, self.newMesh)
        # 解鎖變換
        for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
            cmds.setAttr('{}.{}'.format(self.newMesh, attr), lock=False, keyable=True)

    def _getSkinVtxF(self):
        """獲取 vtx list"""
        self.skinVtxList = []
        for joint in self.jointList:
            cmds.select(cl=True)
            cmds.skinCluster(self.skinNode, siv=joint, e=True)
            selVtx = cmds.ls(sl=True, fl=True)
            if '.' in selVtx[0]:
                self.skinVtxList.extend([n.split('.')[1] for n in selVtx])
        self.skinVtxList = list(set(self.skinVtxList))


class ThLoopValueRangeLimit:
    """列表屬性值 0 到 1 循環"""

    def __init__(self, list_, ctrlAttr, attr, range_=1, speed=.1):
        self.list_ = list_
        self.ctrlAttr = ctrlAttr
        self.attr = attr
        self.range_ = range_
        self.speed = speed
        self.system = 'ThLoopValueRangeLimit_EX#'
        #
        exStart = 'if ({} < 0)'.format(ctrlAttr)
        ex1 = ''
        ex2 = ''
        for n in self.list_:
            value = cmds.getAttr('{}.{}'.format(n, self.attr))
            ex1 += '    {}.{} = 1 - (((abs({}) * {}) + (1 - {})) % {});\n'.format(
                n, self.attr, ctrlAttr, self.speed, value, self.range_)
            ex2 += '    {}.{} = (({} * {}) + {}) % {};\n'.format(
                n, self.attr, ctrlAttr, self.speed, value, self.range_)
        ex = exStart + '{\n' + ex1 + '} else {\n' + ex2 + '}'
        cmds.expression(n=self.system, s=ex)


class ThDefToSkin:
    """變形器轉換蒙皮權重"""

    def __init__(self, systemName='ThDefToSkin_data'):
        self.systemName = systemName

    def applyF(
        self, meshList, jointList, offset=1, ifNewMesh=False, ifDelLattice=False,
        ifDelDeltaMush=False, ifDelTension=False, dir='y',
        scaleValueJointList=None, scaleValue=2):
        #
        self.meshList = meshList
        self.jointList = jointList
        self.offset = offset
        self.ifNewMesh = ifNewMesh
        self.ifDelLattice = ifDelLattice
        self.ifDelDeltaMush = ifDelDeltaMush
        self.ifDelTension = ifDelTension
        self.dir = dir
        self.dirId = {'x': 0, 'y': 1, 'z': 2}[self.dir]
        self.scaleValueJointList = scaleValueJointList
        self.scaleValue = scaleValue
        #
        self.dc = None
        self.rp = None
        #
        if cmds.objExists(self.systemName):
            return
        # 斷開連接
        attrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
        self.dc = ThDisconnectConnect('ThDefToSkin_ThDisconnectConnect_data')
        self.dc.switchF(self.jointList, attrList + ['t', 'r', 'x'])
        # 解除父子關係
        self.rp = ThReconstructionParent(
            list_=self.jointList, system='ThDefToSkin_ThReconstructionParent_data')
        self.rp.applyF()
        #
        rpJointList = self.rp.getJointListF()
        #
        self.newMeshList = []
        for mesh in meshList:
            skinData = self._getWeightF(mesh)  # 獲取權重數據
            newMesh = self._copySkinMeshF(mesh)  # 複製新模型
            self.newMeshList.append(newMesh)
            # skin
            cwa = ThCopyWeightApi()
            cwa.mesh = newMesh
            cwa.data = [rpJointList, skinData]
            cwa.setWeightDataF(False)
        #
        if self.ifNewMesh and hasattr(self, 'gsd'):
            self.gsd.setF(
                {
                    'meshList': self.meshList,
                    'jointList': rpJointList,
                    'newMeshList': self.newMeshList
                })
        #
        self.rp.applyF()  # 恢復父子關係
        self.dc.switchF()  # 恢復連接
        #
        self.delDefF(self.meshList, self.ifDelLattice, self.ifDelDeltaMush, self.ifDelTension)
        #
        if self.newMeshList:
            cmds.select(self.newMeshList, r=True)

    def delDefF(self, meshList, ifDelLattice=True, ifDelDeltaMush=True, ifDelTension=True):
        """刪除指定的變形器及其相關節點"""
        defTypeList = []
        if ifDelLattice:
            # lattice 通常包含 ffd 節點與 lattice 造型節點
            defTypeList += ["ffd", "lattice", "baseLattice"]
        #
        if ifDelDeltaMush:
            defTypeList += ["deltaMush"]
        #
        if ifDelTension:
            defTypeList += ["tension"]
        #
        delList = []
        for meshName in meshList:
            historyNodes = cmds.listHistory(meshName) or []
            for nodeName in historyNodes:
                nodeType = cmds.nodeType(nodeName)
                if nodeType in defTypeList:
                    # 檢查該節點是否為 shape，如果是則抓取其父層 transform
                    if nodeType in ["lattice", "baseLattice"]:
                        parentNodes = cmds.listRelatives(nodeName, parent=True, fullPath=True)
                        if parentNodes:
                            delList.append(parentNodes[0])
                    # 將節點本身加入刪除清單
                    delList.append(nodeName)
        #
        if delList:
            # 使用 set 去除重複節點，避免重複刪除報錯
            finalDelList = list(set(delList))
            cmds.delete(finalDelList)

    def _copySkinMeshF(self, mesh):
        """複製新模型"""
        newMesh = mesh
        if self.ifNewMesh:
            newMesh = cmds.duplicate(mesh, rr=True)[0]
            newMesh = cmds.rename(newMesh, f'ThDefToSkin_{mesh}#')
            thLockHiddenAttrF([newMesh], [1, 1, 1, 1], False)
            # 呼叫清除形狀節點函式
            ThClearChShapeNode(objList=[newMesh])
            #
            if not cmds.objExists(self.systemName):
                self.gsd = ThGrpSaveData(self.systemName)
            #
            cmds.parent(newMesh, self.systemName)
        else:
            skinNode = thFindSkinNodeF([mesh])
            if skinNode:
                cmds.delete(skinNode)
        return newMesh

    def _getWeightF(self, mesh):
        """獲取權重數據"""
        defVtxData = self._getVtxDataF(mesh)  # 獲取初始頂點位置
        skWeightList = []
        #
        for joint in self.rp.getJointListF():
            tData = cmds.getAttr(f'{joint}.t')[0]
            offsetValue = self.offset
            #
            if self.scaleValueJointList:
                if joint in self.scaleValueJointList:
                    offsetValue *= self.scaleValue
                else:
                    offsetValue /= self.scaleValue
            #
            jointMove = [0, 0, 0]
            jointMove[self.dirId] = offsetValue
            #
            cmds.move(*jointMove, joint, ws=True, r=True)
            vtxData = self._getVtxDataF(mesh)
            #
            weightList = [abs(b - a) for a, b in zip(defVtxData, vtxData)]
            skWeightList.extend(weightList)
            #
            cmds.setAttr(f'{joint}.t', *tData)
        # 權重矩陣處理
        skWeightMatrix = ThConversionMatrix.reshapeListToColumnsF(skWeightList, len(defVtxData))
        #
        averageSkWeightMatrix = [thAverageDataF(row) for row in skWeightMatrix]
        skWeightList = ThConversionMatrix.flattenListF(averageSkWeightMatrix)
        return skWeightList

    def _getVtxDataF(self, mesh):
        """獲取頂點位置"""
        sel = om2.MSelectionList()
        sel.add(mesh)
        meshDagPath = sel.getDagPath(0)
        fnMesh = om2.MFnMesh(meshDagPath)
        pointList = fnMesh.getPoints(om2.MSpace.kWorld)
        return [p[self.dirId] for p in pointList]


class ThClearChShapeNode:
    """刪除多餘 shape"""

    def __init__(self, objList=None, isPrint=False):
        self.objList = objList
        self.isPrint = isPrint
        #
        objShapeList = None
        if not self.objList is None:
            objShapeList = cmds.listRelatives(self.objList, f=True, s=True)
        else:
            objShapeList = cmds.ls(type='shape')
        #
        if not objShapeList:
            return
        delList = []
        for objShape in objShapeList:
            value = cmds.getAttr('{}.intermediateObject'.format(objShape))
            if value:
                con = cmds.listConnections(objShape, c=True)
                if not con:
                    delList.append(objShape)
        if delList:
            cmds.delete(delList)
            if self.isPrint:
                sys.stdout.write(tr('rig.core_anim.th_clear_ch_shape_node.remove_redundant_shapes_format', p0=delList))


class ThFrameToTime:
    """時間／影格換算 facade；實際算式在 thRigToolsFiles/thTimeFrameConvert.py。"""

    @staticmethod
    def timeToFrameF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0):
        """時／分／秒／格換算成影格（純計算，不輸出）。"""
        from thRigToolsFiles.thTimeFrameConvert import _timeToFrameValueF
        return _timeToFrameValueF(hour, minute, second, frame, fps, addFrame)

    @staticmethod
    def frameToPartsF(frame, fps=30):
        """影格換算成 [時, 分, 秒, 餘格]（純計算，不輸出）。"""
        from thRigToolsFiles.thTimeFrameConvert import _framePartsValueF
        return _framePartsValueF(frame, fps)

    @staticmethod
    def formatFrameTimeF(frame, fps=30):
        """影格換算成「時:分:秒:餘格」字串（不含換行）。"""
        from thRigToolsFiles.thTimeFrameConvert import _formatFrameTimeValueF
        return _formatFrameTimeValueF(frame, fps)

    def toTimeF(self, frame, fps=30):
        """影格換算時間（相容 facade：維持 stdout + 換行、回傳 None）"""
        from thRigToolsFiles.thTimeFrameConvert import _formatFrameTimeValueF
        sys.stdout.write(_formatFrameTimeValueF(frame, fps) + '\n')

    def toFrameF(self, Time, fps=30):
        """時間換算影格"""
        pass


class ThDisconnectConnect:
    def __init__(self, system='disconnectAttr_data'):
        self.system = system

    def getDataF(self, objList, disconnectAttr=False, attrList=None, typeList=None):
        conDict0 = {}
        for obj in objList:
            conDict1 = {}
            # 讀取列表
            doAttrList = attrList if attrList else cmds.listAttr(
                obj, lf=True, m=True, r=True, se=True, v=True, w=True, c=True)
            # 獲取、保存、斷開連接
            for attr in doAttrList:
                conList = None
                # 獲取連接對象
                try:  # 有些屬性無法獲取連接，若獲取失敗就跳過
                    conList = cmds.listConnections(
                        f'{obj}.{attr}', source=True, destination=False, plugs=True)
                except:
                    continue
                # 如果對象為空就跳過
                if not conList:
                    continue
                # 如果連接對象符合類別才繼續
                if typeList:
                    if not cmds.nodeType(conList[0]) in typeList:
                        continue
                # 是否斷開連接
                if disconnectAttr:
                    try:
                        cmds.disconnectAttr(conList[0], f'{obj}.{attr}')
                    except:
                        continue
                conDict1[attr] = conList[0]
            if conDict1:
                conDict0[obj] = conDict1
        return conDict0

    def transferF(self, main, objList):
        """傳遞連接"""
        data = self.getDataF([main])
        for node, conData in data.items():
            for attr, conObj in conData.items():
                for obj in objList:
                    try:
                        cmds.connectAttr(conObj, f'{obj}.{attr}')
                    except:
                        pass
        # 傳遞 lock
        ThAttrLockManager.transferF(main, objList)

    def connectF(self, data):
        """回復連接"""
        for node, conData in data.items():
            for attr, conObj in conData.items():
                try:
                    cmds.connectAttr(conObj, f'{node}.{attr}')
                except:
                    pass

    def switchF(self, doList=None, attrList=None, typeList=None):
        """斷開與回復連接"""
        if cmds.objExists(self.system):
            data = ThGrpSaveData(self.system).getF()
            self.connectF(data)
            cmds.delete(self.system)
            cmds.select([_ for _ in data.keys() if cmds.objExists(_)], r=True)
        else:
            if not doList:
                return
            data = self.getDataF(doList, True, attrList, typeList)
            gsd = ThGrpSaveData(self.system, {})
            gsd.setF(data)
            cmds.select(doList, r=True)


class ThRigCreateCtrl:
    modeAttr1 = ['tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v']
    modeAttr2 = ['tx', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v']
    modeAttr3 = ['ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz', 'v']
    #
    modeDict = {
        'nine': ['''curve -d 1 -p 0 1 0 -p 1 1 0 -p 1 -1 0 -p -1 -1 0 
                -p -1 1 0 -p 0 1 0 -p 0 -1 0 -p -1 -1 0 
                -p -1 0 0 -p 1 0 0 -k 0 -k 1 -k 2 -k 3 
                -k 4 -k 5 -k 6 -k 7 -k 8 -k 9''', modeAttr1, [(-1, 1), (-1, 1)]], 'six up': ['''curve -d 1 -p 0 1 0 -p -1 1 0 -p -1 0 0 -p 0 0 0 
                -p 0 1 0 -p 1 1 0 -p 1 0 0 -p 0 0 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7''', modeAttr1, [(-1, 1), (0, 1)]],
        'six dn': ['''curve -d 1 -p 0 0 0 -p -1 0 0 -p -1 -1 0 -p 0 -1 0 
                -p 0 0 0 -p 1 0 0 -p 1 -1 0 -p 0 -1 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7''', modeAttr1, [(-1, 1), (-1, 0)]],
        'six left': ['''curve -d 1 -p 0 0 0 -p 0 1 0 -p -1 1 0 -p -1 0 0 
                -p 0 0 0 -p 0 -1 0 -p -1 -1 0 -p -1 0 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7''', modeAttr1, [(-1, 0), (-1, 1)]],
        'six right': ['''curve -d 1 -p 0 0 0 -p 0 1 0 -p 1 1 0 -p 1 0 0 
                -p 0 0 0 -p 0 -1 0 -p 1 -1 0 -p 1 0 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7''', modeAttr1, [(0, 1), (-1, 1)]],
        'up dn': ['''curve -d 1 -p -0.200587 1 0 -p 0.200587 1 0 
                -p 0.200587 0 0 -p -0.200587 0 0 -p 0.200587 0 0 
                -p 0.200587 -1 0 -p -0.200587 -1 0 
                -p -0.200587 1 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7
            ''', modeAttr2, [(0, 0), (-1, 1)]], 'left right': ['''curve -d 1 -p -1 0.200587 0 -p -1 -0.200587 0 
                -p 0 -0.200587 0 -p 0 0.200587 0 -p 0 -0.200587 0 
                -p 1 -0.200587 0 -p 1 0.200587 0 -p -1 0.200587 0 
                -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7 ;
            ''', modeAttr3, [(-1, 1), (0, 0)]], 'up': ['''curve -d 1 -p -0.200587 1 0 -p -0.200587 0 0 
                -p 0.200587 0 0 -p 0.200587 1 0 -p -0.200587 1 0 
                -k 0 -k 1 -k 2 -k 3 -k 4''', modeAttr2, [(0, 0), (0, 1)]], 'dn': ['''curve -d 1 -p -0.200587 0 0 -p -0.200587 -1 0 
                -p 0.200587 -1 0 -p 0.200587 0 0 -p -0.200587 0 0 
                -k 0 -k 1 -k 2 -k 3 -k 4''', modeAttr2, [(0, 0), (-1, 0)]], 'left': ['''curve -d 1 -p 0 0.200587 0 -p -1 0.200587 0 
                -p -1 -0.200587 0 -p 0 -0.200587 0 -p 0 0.200587 0 
                -k 0 -k 1 -k 2 -k 3 -k 4''', modeAttr3, [(-1, 0), (0, 0)]], 'right': ['''curve -d 1 -p 0 0.200587 0 -p 1 0.200587 0 
                -p 1 -0.200587 0 -p 0 -0.200587 0 -p 0 0.200587 0 
                -k 0 -k 1 -k 2 -k 3 -k 4''', modeAttr3, [(0, 1), (0, 0)]]}
    #
    mainGrp = None
    txtGrp = None
    ctrlName = None
    ctrlNameGrp = None

    def __init__(self, name, mode, rotateList=(0, 0, 0), scale=2):
        """創建拉霸控制器.
        :type mode: str
            'nine' |
            'six_up' | 'six_dn' | 'six_left' | 'six_right' |
            'up_dn' | 'left_right' |
            'up' | 'dn' | 'left' | 'right'
        """
        self.name = name
        self.mode = mode
        self.rotateList = rotateList
        self.scale = scale
        # app
        self.appF()

    def appF(self):
        # 是否增加數字序列號
        addNum = '#' if cmds.objExists(f'{self.name}_ctrl_main_grp') else ''
        # create group
        self.mainGrp = cmds.group(em=True, n=f'{self.name}_ctrl_main_grp{addNum}')
        self.txtGrp = cmds.group(em=True, n=f'{self.name}_ctrl_txt_grp{addNum}')
        cmds.setAttr(f'{self.txtGrp}.template', 1)
        cmds.parent(self.txtGrp, self.mainGrp)
        # create ctrl
        self.ctrlName = cmds.circle(
            n=f'{self.name}_ctrl{addNum}',
            c=(0, 0, 0), nr=(0, 0, 1), sw=360, r=0.2, d=3, ut=False, tol=0.01, s=8, ch=False)[0]
        self.ctrlNameGrp = cmds.group(self.ctrlName, n=f'{self.ctrlName}_grp{addNum}')
        cmds.parent(self.ctrlNameGrp, self.mainGrp)
        # color
        thSetCtrlColorF([self.ctrlName], 22)
        # 鎖定屬性
        for attr in self.modeDict[self.mode][1]:
            cmds.setAttr(f'{self.ctrlName}.{attr}', lock=True)
            cmds.setAttr(f'{self.ctrlName}.{attr}', keyable=True)
            cmds.setAttr(f'{self.ctrlName}.{attr}', keyable=False, channelBox=False)
        # 限制
        cmds.transformLimits(
            self.ctrlName, tx=self.modeDict[self.mode][2][0], ty=self.modeDict[self.mode][2][1])
        cmds.transformLimits(self.ctrlName, etx=(True, True), ety=(True, True))
        # 參考現
        tx1Name = mel.eval(self.modeDict[self.mode][0])
        tx1Name = cmds.rename(tx1Name, f'{self.name}_txt{addNum}')
        cmds.parent(tx1Name, self.txtGrp)
        #
        cmds.rotate(self.rotateList[0], self.rotateList[1], self.rotateList[2], self.mainGrp)
        cmds.scale(self.scale, self.scale, self.scale, self.mainGrp)
        cmds.select(self.mainGrp, r=True)
