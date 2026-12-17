# -*- coding:utf-8 -*-
"""rig rig：20 個類別（階段 2 第 6 批，原文逐位元搬入，順序照原檔）。

**定義順序有語意，請勿按字母重排**：
  ThCreateFaceCtrlData 必須在 ThCreateFaceCtrl 之前（後者繼承它，import 當下就要解析）。
反向依賴（本模組對 base 的函數／類別）靠檔頭的 `from .core import *`，不是順序。
"""
from .core import *  # noqa: F401,F403


class ThCreateFaceCtrlData:
    """創建表情控制器"""
    global TH_TOOLS_FILE_PATH
    jsonPath = f'{TH_TOOLS_FILE_PATH}/files/json/faceJoint_mj5.json'
    try:
        with open(jsonPath, 'r') as f:
            data = json.load(f)
    except (IOError, OSError):
        data = {}


class ThCreateFaceCtrl(ThCreateFaceCtrlData):
    def __init__(self):
        self.createF()

    def createF(self):
        """依資料建立臉部 ctrl；各部位交給 _create*F，這裡只串流程。"""
        self._validateF()
        self.cto = ThCtrlToObject(
            ifUseObjName=True, replaceStr='_joint', ctrlStyle='hexagon', ctrlAxial='z',
            ctrlColor=22, ifParent=False, ifCreateMainGrp=False)
        mainCtrl, upMainCtrl, dnMainCtrl = self._createMainF()
        self._createEyeF(upMainCtrl)
        self._createCheekF(mainCtrl)
        self._createEyebrowF(upMainCtrl)
        self._createNoseF(mainCtrl, upMainCtrl)
        self._createMouthF(dnMainCtrl)

    def _validateF(self):
        """建立前先檢查必要 joint，避免錯誤發生時留下半套 ctrl。"""
        for key in ('main', 'upMain', 'dnMain'):
            name = self.data.get(key)
            if not name or not cmds.objExists(name):
                raise ValueError(
                    'ThCreateFaceCtrl 找不到必要 joint：{}（{}）'.format(name, key))
        # 以下主 ctrl 只在對應分支被使用；缺了會變成 UnboundLocalError，先明確報錯。
        if (not cmds.objExists(self.data['mainEyebrow']) and
                all(cmds.objExists(x) for x in self.data['eyebrows'])):
            raise ValueError('ThCreateFaceCtrl 找不到 mainEyebrow joint：{}'
                             .format(self.data['mainEyebrow']))
        if cmds.objExists(self.data['mainEye']):
            for upKey, dnKey, listKey in (
                    ('upMainEyeA', 'dnMainEyeA', 'cEyeA'),
                    ('upMainEyeB', 'dnMainEyeB', 'cEyeB')):
                if all(cmds.objExists(x) for x in self.data[listKey]):
                    for mainKey in (upKey, dnKey):
                        if not cmds.objExists(self.data[mainKey]):
                            raise ValueError(
                                'ThCreateFaceCtrl 找不到 {} joint：{}'
                                .format(mainKey, self.data[mainKey]))

    def _createMainF(self):
        """主臉 ctrl 與上下臉 ctrl；回傳三個 createF 結果。"""
        jawCtrl = self.data['jawCtrl']
        if not cmds.objExists(jawCtrl):
            jawCtrl = 'jawOtherCtrlGrp'
            if not cmds.objExists(jawCtrl):
                jawCtrl = cmds.group(em=True, n=jawCtrl)
        self.jawCtrl = jawCtrl
        mainCtrl = self.cto.createF([self.data['main']])
        upMainCtrl = self.cto.createF([self.data['upMain']])
        dnMainCtrl = self.cto.createF([self.data['dnMain']])
        cmds.parent(upMainCtrl[1] + dnMainCtrl[1], mainCtrl[0])
        return mainCtrl, upMainCtrl, dnMainCtrl

    def _createEyeF(self, upMainCtrl):
        """眼睛與上下眼瞼 ctrl（含 eyelid follow）。"""
        if cmds.objExists(self.data['mainEye']):
            mainEyeCtrlList = self._ctrlF(self.data['mainEye'], 13, upMainCtrl[0][0], 'hexagon')
            # upMainEyeA
            if cmds.objExists(self.data['upMainEyeA']):
                upMainEyeACtrlList = self._ctrlF(
                    self.data['upMainEyeA'], 22, mainEyeCtrlList[0][0][0], 'triangle')
            # dnMainEyeA
            if cmds.objExists(self.data['dnMainEyeA']):
                dnMainEyeACtrlList = self._ctrlF(
                    self.data['dnMainEyeA'], 22, mainEyeCtrlList[0][0][0], 'triangle')
            # upMainEyeB
            if cmds.objExists(self.data['upMainEyeB']):
                upMainEyeBCtrlList = self._ctrlF(
                    self.data['upMainEyeB'], 6, mainEyeCtrlList[0][0][0], 'square')
            # dnMainEyeA
            if cmds.objExists(self.data['dnMainEyeB']):
                dnMainEyeBCtrlList = self._ctrlF(
                    self.data['dnMainEyeB'], 6, mainEyeCtrlList[0][0][0], 'square')
            # upEyeA
            if all([cmds.objExists(x) for x in self.data['cEyeA']]):
                self._ctrlF(self.data['upEyeA'][1], 14, upMainEyeACtrlList[0][0][0], 'hexagon')
                for n in [self.data['upEyeA'][0], self.data['upEyeA'][2]]:
                    _ctrlList = self._ctrlF(n, 14, mainEyeCtrlList[0][0][0], 'hexagon')
                    _mainList = [self.data['upMainEyeA']]
                    _mainList.append(
                        self.data['upMainEyeA'].replace(
                            self.data['replaceStr'][0], self.data['replaceStr'][1]))
                    self._ctrlEyeildF(_ctrlList, _mainList)
                # cEyeA
                for n in self.data['cEyeA']:
                    self._ctrlF(n, 14, mainEyeCtrlList[0][0][0], 'hexagon')
                # upEyeA
                self._ctrlF(self.data['dnEyeA'][1], 14, dnMainEyeACtrlList[0][0][0], 'hexagon')
                for n in [self.data['dnEyeA'][0], self.data['dnEyeA'][2]]:
                    _ctrlList = self._ctrlF(n, 14, mainEyeCtrlList[0][0][0], 'hexagon')
                    _mainList = [self.data['dnMainEyeA']]
                    _mainList.append(
                        self.data['dnMainEyeA'].replace(
                            self.data['replaceStr'][0], self.data['replaceStr'][1]))
                    self._ctrlEyeildF(_ctrlList, _mainList)
            # upEyeB
            if all([cmds.objExists(x) for x in self.data['cEyeB']]):
                self.cto.ctrlSize = 1.5
                self._ctrlF(self.data['upEyeB'][1], 18, upMainEyeBCtrlList[0][0][0], 'hexagon')
                for n in [self.data['upEyeB'][0], self.data['upEyeB'][2]]:
                    _ctrlList = self._ctrlF(n, 18, mainEyeCtrlList[0][0][0], 'hexagon')
                    _mainList = [self.data['upMainEyeB']]
                    _mainList.append(
                        self.data['upMainEyeB'].replace(
                            self.data['replaceStr'][0], self.data['replaceStr'][1]))
                    self._ctrlEyeildF(_ctrlList, _mainList)
                # cEyeB
                for n in self.data['cEyeB']:
                    self._ctrlF(n, 18, mainEyeCtrlList[0][0][0], 'hexagon')
                # dnEyeB
                self._ctrlF(self.data['dnEyeB'][1], 18, dnMainEyeBCtrlList[0][0][0], 'hexagon')
                for n in [self.data['dnEyeB'][0], self.data['dnEyeB'][2]]:
                    _ctrlList = self._ctrlF(n, 18, mainEyeCtrlList[0][0][0], 'hexagon')
                    _mainList = [self.data['dnMainEyeB']]
                    _mainList.append(
                        self.data['dnMainEyeB'].replace(
                            self.data['replaceStr'][0], self.data['replaceStr'][1]))
                    self._ctrlEyeildF(_ctrlList, _mainList)

    def _createCheekF(self, mainCtrl):
        """臉頰 ctrl：上臉頰跟主臉，下臉頰跟 jaw。"""
        # mainCheek
        if all([cmds.objExists(x) for x in self.data['mainCheek']]):
            self.cto.ctrlSize = 1
            for n in self.data['mainCheek']:
                self._ctrlF(n, 1, mainCtrl[0][0], 'hexagon')
        # dnMainCheek
        if all([cmds.objExists(x) for x in self.data['dnMainCheek']]):
            for n in self.data['dnMainCheek']:
                self._ctrlF(n, 1, self.jawCtrl, 'hexagon')

    def _createEyebrowF(self, upMainCtrl):
        """眉毛 ctrl。"""
        mainEyebrowCtrlList = None
        # mainEyebrow
        if cmds.objExists(self.data['mainEyebrow']):
            mainEyebrowCtrlList = self._ctrlF(
                self.data['mainEyebrow'], 13, upMainCtrl[0][0], 'square')
        # eyebrows
        if all([cmds.objExists(x) for x in self.data['eyebrows']]):
            if mainEyebrowCtrlList:
                for n in self.data['eyebrows']:
                    self._ctrlF(n, 22, mainEyebrowCtrlList[0][0][0], 'hexagon')
        # cEyebrows
        if all([cmds.objExists(x) for x in self.data['cEyebrows']]):
            for n in self.data['cEyebrows']:
                self._ctrlF(n, 22, upMainCtrl[0][0], 'hexagon')

    def _createNoseF(self, mainCtrl, upMainCtrl):
        """鼻子 ctrl。"""
        # mainNose
        if cmds.objExists(self.data['mainNose']):
            self.cto.ctrlSize = 1.5
            mainNoseCtrlList = self._ctrlF(self.data['mainNose'], 13, mainCtrl[0][0], 'hexagon')
            # noses
            self.cto.ctrlSize = 1
            if mainNoseCtrlList:
                for n in self.data['noses']:
                    self._ctrlF(n, 22, mainNoseCtrlList[0][0][0], 'hexagon')
            # upNoses
            self.cto.ctrlSize = 1
            if mainNoseCtrlList:
                for n in self.data['upNoses']:
                    self._ctrlF(n, 22, upMainCtrl[0][0], 'hexagon')

    def _createMouthF(self, dnMainCtrl):
        """牙齒、口腔與舌頭 ctrl。"""
        # upTeeth
        self.cto.ctrlSize = 4
        self.cto.ctrlAxial = 'y'
        if cmds.objExists(self.data['upTeeth']):
            self._ctrlF(self.data['upTeeth'], 22, dnMainCtrl[0][0], 'hexagon')
        # dnTeeth
        if cmds.objExists(self.data['dnTeeth']):
            self._ctrlF(self.data['dnTeeth'], 22, self.jawCtrl, 'hexagon')
        # upOralCavity
        if all([cmds.objExists(x) for x in self.data['upOralCavity']]):
            self.cto.ctrlSize = .7
            for n in self.data['upOralCavity']:
                self._ctrlF(n, 30, dnMainCtrl[0][0], 'cube')
        # dnOralCavity
        self.cto.ctrlAxial = 'z'
        if all([cmds.objExists(x) for x in self.data['dnOralCavity']]):
            for n in self.data['dnOralCavity']:
                self._ctrlF(n, 30, self.jawCtrl, 'cube')
        # tongues
        if all([cmds.objExists(x) for x in self.data['tongues']]):
            self.cto.ctrlSize = 1
            self.cto.ctrlColor = 18
            self.cto.ctrlStyle = 'cube'
            self.cto.ctrlAxial = 'x'
            self.cto.ifParent = True
            tonguesCtrl = self.cto.createF(self.data['tongues'])
            cmds.parent(tonguesCtrl[1][0], self.jawCtrl)

    def _ctrlEyeildF(self, ctrlLRData, mainLR):
        for ctrlData, main in zip(ctrlLRData, mainLR):
            cmds.addAttr(ctrlData[0][0], k=True, ln='follow', at='double', min=0, max=1, dv=1)
            cmds.parentConstraint([main, ctrlData[1][0]], mo=True, weight=1)
            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']:
                cmds.setDrivenKeyframe(
                    ctrlData[1][0] + '.' + attr,
                    cd=ctrlData[1][0] + '.v',
                    itt='linear', ott='linear')
            cmds.connectAttr(
                ctrlData[0][0] + '.follow',
                ctrlData[1][0] + '.blendParent1')

    def _mirrorStrF(self, name):
        """把 L_ 名稱轉成 R_（沒有 L_ 時原樣回傳）。"""
        return name.replace(self.data['replaceStr'][0], self.data['replaceStr'][1])

    def _objPairF(self, obj):
        """回傳 [左, 右]；沒有左右之分時只回 [obj]。"""
        mirror = self._mirrorStrF(obj)
        return [obj, mirror] if mirror != obj else [obj]

    def _fatherListF(self, father):
        """回傳 father 的 [左, 右]；father 無左右時兩個都是同一個。"""
        if not father:
            return father
        return [father, self._mirrorStrF(father)]

    def _ctrlF(self, obj, color, father=None, ctrlStyle='hexagon'):
        if not cmds.objExists(obj):
            return
        father = father if cmds.objExists(father) else None
        objList = self._objPairF(obj)
        fatherList = self._fatherListF(father)
        dataList = []
        self.cto.ctrlColor = color
        self.cto.ctrlStyle = ctrlStyle
        for i, obj in enumerate(objList):
            data = self.cto.createF([obj])
            dataList.append(data)
            if father:
                cmds.parent(data[1], fatherList[i])
        return dataList


class ThImportFaceUiCtrl:
    def __init__(self, label='faceCtrl_1'):
        global TH_TOOLS_FILE_PATH
        #
        if cmds.objExists('face_ctrl'):
            return
        #
        filePath = f'{TH_TOOLS_FILE_PATH}/files/ma/{label}.ma'
        cmds.file(
            filePath, i=True, type="mayaAscii", ignoreVersion=True, ra=True, mergeNamespacesOnClash=False,
            namespace=":", options="v=0;", pr=True)
        # 設定拉鍊嘴 dr key
        attrList = ['up_down', 'L_follow', 'R_follow', 'L_offset', 'R_offset']
        for attr in attrList:
            fullAttr = f"jaw_ctrl.{attr}"
            cmds.cutKey(fullAttr, time=(), option="keys")
        #
        def _setDvkF(inp_, out_, inpMin, inpMax, outMin, outMax):
            cmds.setAttr(inp_, inpMin)
            cmds.setAttr(out_, outMin)
            cmds.setDrivenKeyframe(out_, cd=inp_, itt='linear', ott='linear')
            cmds.setAttr(inp_, inpMax)
            cmds.setAttr(out_, outMax)
            cmds.setDrivenKeyframe(out_, cd=inp_, itt='linear', ott='linear')
            cmds.setAttr(inp_, inpMin)
        # jaw
        _setDvkF('ui_mouthUpDn_ctrl.ty', 'jaw_ctrl.up_down', 1, -1, 0, 1)
        _setDvkF('ui_mouthFollow_ctrl.tx', 'jaw_ctrl.L_follow', 0, 2, 0, 10)
        _setDvkF('ui_mouthFollow_ctrl.tx', 'jaw_ctrl.R_follow', 0, 2, 0, 10)
        _setDvkF('ui_mouthOffset_ctrl.tx', 'jaw_ctrl.L_offset', 0, 2, 0, 10)
        _setDvkF('ui_mouthOffset_ctrl.tx', 'jaw_ctrl.R_offset', 0, 2, 0, 10)
        # 控制瞳孔縮放
        for lr in ['L', 'R']:
            ctrl = f'ui_{lr}_pupil_ctrl'
            if cmds.objExists(ctrl):
                eyeJoint = f'{lr}_eye_joint1'
                if cmds.objExists(eyeJoint):
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sx', 0, 1, 1, 2.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sy', 0, 1, 1, 1.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sz', 0, 1, 1, 1.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sx', 0, -1, 1, 0)
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sy', 0, -1, 1, 0.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeJoint}.sz', 0, -1, 1, 0.5)
                #
                eyeEnd = f'EyeEnd_{lr}'
                if cmds.objExists(eyeEnd):
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sx', 0, 1, 1, 2.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sy', 0, 1, 1, 1.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sz', 0, 1, 1, 1.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sx', 0, -1, 1, 0)
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sy', 0, -1, 1, 0.5)
                    _setDvkF(f'{ctrl}.ty', f'{eyeEnd}.sz', 0, -1, 1, 0.5)
        #
        for attr in attrList:
            fullAttr = f"jaw_ctrl.{attr}"
            cmds.setAttr(fullAttr, lock=True)
        # 控制眼球主要 group
        for lr in ['L', 'R']:
            grp = f'FKOffsetEye_{lr}'
            grp1 = f'FKOffsetEye_{lr}1'
            if cmds.objExists(grp) and not cmds.objExists(grp1):
                cmds.group(grp, n=grp1)
                joint = f'{lr}_eyeild_main_joint'
                if cmds.objExists(joint):
                    thAdsorptionAndConstrainF([grp1, joint], "parent")


class ThFaceRigEyeildFollow:
    def __init__(self):
        if not cmds.objExists('face_ctrl'):
            ThImportFaceUiCtrl('faceCtrl_1')
        # 新增權重屬性
        lUp = 'L_up_eyeild_follow'
        rUp = 'R_up_eyeild_follow'
        lDn = 'L_dn_eyeild_follow'
        rDn = 'R_dn_eyeild_follow'
        targetObj = 'AimEye_M' if cmds.objExists('AimEye_M') else '_hand'
        lEye = 'Eye_L' if cmds.objExists('Eye_L') else 'L_eye_joint'
        rEye = 'Eye_R' if cmds.objExists('Eye_R') else 'R_eye_joint'
        lSign = '-' if lEye == 'L_eye_joint' else ''
        rSign = '-' if rEye == 'R_eye_joint' else ''
        cmds.addAttr(targetObj, k=True, ln=lUp, at='double', min=0, max=1, dv=.5)
        cmds.addAttr(targetObj, k=True, ln=rUp, at='double', min=0, max=1, dv=.5)
        cmds.addAttr(targetObj, k=True, ln=lDn, at='double', min=0, max=1, dv=.2)
        cmds.addAttr(targetObj, k=True, ln=rDn, at='double', min=0, max=1, dv=.2)
        # 創建新父群組
        lGrpList = thLocatorGrpF(['L_up_eyeild_main_ctrl', 'L_dn_eyeild_main_ctrl'])
        rGrpList = thLocatorGrpF(['R_up_eyeild_main_ctrl', 'R_dn_eyeild_main_ctrl'])
        # 創建 ex
        lUiList = ['ui_L_up_eyeild_ctrl', 'ui_L_eyeMain_ctrl1']
        rUiList = ['ui_R_up_eyeild_ctrl', 'ui_R_eyeMain_ctrl1']
        ex = f'''
// L
if ({lEye}.rz > 0){{
    {lGrpList[0]}.rx = {lSign}(({lEye}.rz * {targetObj}.{lUp}) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty)));
    {lGrpList[1]}.rx = {lSign}(((({lEye}.rz * {targetObj}.{lDn}) * .5) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty))));
}} else {{
    {lGrpList[0]}.rx = {lSign}(((({lEye}.rz * {targetObj}.{lUp}) * .5) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty))));
    {lGrpList[1]}.rx = {lSign}((({lEye}.rz * {targetObj}.{lDn}) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty))));
}}
// R
if ({rEye}.rz > 0){{
    {rGrpList[0]}.rx = {rSign}(({rEye}.rz * {targetObj}.{rUp}) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty)));
    {rGrpList[1]}.rx = {rSign}(((({rEye}.rz * {targetObj}.{rDn}) * .5) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty))));
}} else {{
    {rGrpList[0]}.rx = {rSign}(((({rEye}.rz * {targetObj}.{rUp}) * .5) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty))));
    {rGrpList[1]}.rx = {rSign}((({rEye}.rz * {targetObj}.{rDn}) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty))));
}}'''
        cmds.expression(n='eyeildFollow_EX#', s=ex)
        # 創建新父群組
        lGrpList = thLocatorGrpF(['L_up_eyeild_main_ctrl', 'L_dn_eyeild_main_ctrl'])
        rGrpList = thLocatorGrpF(['R_up_eyeild_main_ctrl', 'R_dn_eyeild_main_ctrl'])
        # 創建 ex
        lUiList = ['ui_L_up_eyeild_ctrl', 'ui_L_eyeMain_ctrl1']
        rUiList = ['ui_R_up_eyeild_ctrl', 'ui_R_eyeMain_ctrl1']
        ex = f'''
// L
if ({lEye}.ry > 0){{
    {lGrpList[0]}.rz = ((({lEye}.ry * {targetObj}.{lUp}) * -.2) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty)));
    {lGrpList[1]}.rz = ((({lEye}.ry * {targetObj}.{lDn}) * .1) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty)));
}} else {{
    {lGrpList[0]}.rz = ((({lEye}.ry * {targetObj}.{lUp}) * -.2) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty)));
    {lGrpList[1]}.rz = ((({lEye}.ry * {targetObj}.{lDn}) * .1) * (1 - clamp(0, 1, -{lUiList[0]}.ty)) * (1 - clamp(0, 1, -{lUiList[1]}.ty)));
}}
// R
if ({rEye}.ry > 0){{
    {rGrpList[0]}.rz = ((({rEye}.ry * {targetObj}.{rUp}) * -.2) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty)));
    {rGrpList[1]}.rz = ((({rEye}.ry * {targetObj}.{rDn}) * .1) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty)));
}} else {{
    {rGrpList[0]}.rz = ((({rEye}.ry * {targetObj}.{rUp}) * -.2) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty)));
    {rGrpList[1]}.rz = ((({rEye}.ry * {targetObj}.{rDn}) * .1) * (1 - clamp(0, 1, -{rUiList[0]}.ty)) * (1 - clamp(0, 1, -{rUiList[1]}.ty)));
}}'''
        cmds.expression(n='eyeildFollow_EX#', s=ex)


class ThDuplicateWithoutChildrenCon:
    """複製控制器並連接屬性"""

    def __init__(self, objList):
        self.objList = objList
        self.parentData = []

    def createConCtrlF(self, ifCon=True, ifAffectGrp=True):
        # 複製控制器
        self.newObjList = thDuplicateWithoutChildrenF(self.objList, 'con_')
        self.newObjGrpList1 = thLocatorGrpF(self.newObjList)
        self.newObjGrpList2 = thLocatorGrpF(self.newObjGrpList1)
        # parent
        grp = self._parentF(
            'duplicateWithoutChildrenCon', self.newObjList, self.newObjGrpList2, not ifAffectGrp)
        # 創建控制器
        cto = ThCtrlToObject(
            objList=[grp], name='duplicateWithoutChildren', ctrlStyle='hexagon',
            ctrlMethod='parent', ctrlSize=2, ctrlColor=12, ctrlAxial='z', grpLayout=2,
            ifCreateMainGrp=False)
        newMainCtrlGrp = cto.createF()[1][0]
        # connect
        if ifCon:
            self._connectF()
        # 增加連動
        if ifAffectGrp:
            self._affectGrpF()
        cmds.select(newMainCtrlGrp, r=True)

    def _affectGrpF(self):
        """增加連動"""
        self.newLocList = []
        for i, obj in enumerate(self.objList):
            newLoc = cmds.duplicate(obj, po=True, n='loc_{}'.format(obj))[0]
            self.newLocList.append(newLoc)
            father = cmds.listRelatives(obj, ap=True)[0]
            cmds.parentConstraint([father, newLoc], mo=True, weight=1)
            cmds.scaleConstraint([father, newLoc], offset=[1, 1, 1], weight=1)
            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']:
                cmds.connectAttr(
                    '{}.{}'.format(newLoc, attr), '{}.{}'.format(self.newObjGrpList1[i], attr))
        self.newLocGrpList = thLocatorGrpF(self.newLocList)
        self._parentF('duplicateWithoutChildrenLoc', self.newLocList, self.newLocGrpList, False)

    def _connectF(self):
        """connect"""
        for i, obj in enumerate(self.objList):
            listAttr = cmds.listAttr(
                obj, m=True, k=True, r=True, se=True, v=True, w=True, c=True, u=True)
            for attr in listAttr:
                try:
                    cmds.connectAttr(
                        '{}.{}'.format(self.newObjList[i], attr), '{}.{}'.format(obj, attr))
                except:
                    pass

    def _getFatherF(self):
        """獲取父層級 ID"""
        if not self.parentData:
            for obj in self.objList:
                lnObjList = cmds.ls(obj, l=True)
                spLnObjList = str(lnObjList).split('|')[-2:0:-1]
                for spLnObj in spLnObjList:
                    if spLnObj in self.objList:
                        self.parentData.append(self.objList.index(spLnObj))
                        break
                else:
                    self.parentData.append(None)

    def _parentF(self, mainGrp, ctrlList, ctrlGrpList, ifParentFather=True):
        """parent"""
        grp = cmds.group(em=True, n=mainGrp + '#')
        if ifParentFather:
            self._getFatherF()
            for i, ctrlGrp in enumerate(ctrlGrpList):
                if self.parentData[i] is None:
                    cmds.parent(ctrlGrp, grp)
                else:
                    cmds.parent(ctrlGrp, ctrlList[self.parentData[i]])
        else:
            cmds.parent(ctrlGrpList, grp)
        cmds.xform(grp, cp=True)
        return grp

    def createConLocF(self, ifParent=False, ifParentFather=True):
        """創建連接 grp 的 loc"""
        # 產生名稱列表
        newList = []
        for n in self.objList:
            strList = n.split('_')
            newStrList = []
            len_ = len(strList)
            len_ = 1 if len_ <= 2 else len_ - 2
            for i in range(len_):
                newStrList.append(strList[i])
            newList.append('_'.join(newStrList))
        #
        newLocList = []
        newLocGrpList = []
        for i, n in enumerate(newList):
            # 創建 loc
            lo = cmds.spaceLocator(n=n + '_loc#')[0]
            newLocList.append(lo)
            grp = cmds.group(lo, n=lo + '_grp#')
            newLocGrpList.append(grp)
            # 對位
            ThAdsorptionObj([grp], self.objList[i], 'tr')
            # conn
            attrs = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
            for attr in attrs:
                cmds.connectAttr(lo + '.' + attr, self.objList[i] + '.' + attr)
        # parent
        return_ = [newLocList, newLocGrpList]
        if ifParent:
            grp = self._parentF('connectLocatorSys', newLocList, newLocGrpList, ifParentFather)
            return_ += [grp]
        cmds.select(newLocList, r=True)
        return return_


class ThVertexFollicle:
    """在選擇的 vertexList 上創建 follicle.
    :type vertexList: list
    """

    def __init__(self, vertexList=None, name='obj', rotateObj=None):
        self.vertexList = vertexList
        self.name = name
        self.rotateObj = rotateObj

    def applyF(self):
        follicleNew = []
        # 創建 group
        if not cmds.objExists('def'):
            cmds.group(em=True, n='def')
        if not cmds.objExists('follicle_grp'):
            cmds.group(em=True, n='follicle_grp')
            cmds.parent('follicle_grp', 'def')
        self.mainGrp = cmds.group(em=True, n=self.name + '_follicle_grp#')
        cmds.parent(self.mainGrp, 'follicle_grp')
        # 獲取 uv 座標
        uvPosList = thGetPolyUvPosF(self.vertexList)[1]
        # 模型名稱
        mesh = self.vertexList[0].split('.', 1)[0]
        meshShape = cmds.listRelatives(mesh, c=True, f=True, type='shape')[0]
        for uvPos in uvPosList:
            # 創建 follicle
            follicleShape = cmds.createNode('follicle')
            follicle = cmds.listRelatives(follicleShape, p=True)[0]
            # 屬性連接
            cmds.connectAttr(meshShape + '.outMesh', follicleShape + '.inputMesh', f=True)
            cmds.connectAttr(
                meshShape + '.worldMatrix', follicleShape + '.inputWorldMatrix', f=True)
            cmds.connectAttr(follicleShape + '.outTranslate', follicle + '.translate', f=True)
            if self.rotateObj:
                cmds.orientConstraint([self.rotateObj, follicle], mo=True, weight=1)
            else:
                cmds.connectAttr(follicleShape + '.outRotate', follicle + '.rotate', f=True)
            # 讀取並設置 uv 座標
            cmds.setAttr(follicleShape + '.parameterU', uvPos[0])
            cmds.setAttr(follicleShape + '.parameterV', uvPos[1])
            # parent
            cmds.parent(follicle, self.mainGrp)
            follicleNew.append(cmds.rename(follicle, self.name + '_follicle#'))
        cmds.select(follicleNew, r=True)
        return follicleNew


class ThIKElasticity:
    def __init__(
        self, joints, name='obj', curve=None, mainCtrl=None, size=1.0, ctrlQuantity=3,
        color=13, useTwistAttr=True, createTwistCtrl=False, createElasticity=True,
        createFkIk=False, createScale=False, constrainObjects=True, parentCtrl=False,
        parentCtrlOther=False, hairSystem=False, jointLenIsCtrl=False):
        """Ik spline 拉伸 RIG"""
        self.joints = joints
        self.name = name
        self.curve = curve
        self.mainCtrl = mainCtrl
        self.size = size
        self.ctrlQuantity = ctrlQuantity
        self.color = color
        self.useTwistAttr = useTwistAttr
        self.createTwistCtrl = createTwistCtrl
        self.createElasticity = createElasticity
        self.createFkIk = createFkIk
        self.createScale = createScale
        self.constrainObjects = constrainObjects
        self.parentCtrl = parentCtrl
        self.parentCtrlOther = parentCtrlOther
        self.hairSystem = hairSystem
        self.jointLenIsCtrl = jointLenIsCtrl
        # add
        self.mainDefGrp = None  # 主要變形器 grp
        self.mainCtrlGrp = None  # 主要控制器 grp
        self.ikJoint = []  # IK joint
        self.ikHandle = None  # IK handle node
        self.skinCvJoint = []  # skin curve joint
        self.ikCtrl = []  # IK 控制器
        self.ikCtrlGrp = []  # IK 控制器 grp
        self.ikMainGrp = None  # IK 控制器主要 grp 名稱
        self.constrainNode = []  # constrain node list
        self.ikFk = None  # IK FK 切換控制器
        self.fkCtrl = []  # FK 控制器名稱
        self.fkMainGrp = None  # FK 控制器主要 grp 名稱
        self.iKAloneCtrl = []  # 單獨的 ik 控制器
        self.iKAloneCtrlGrp = []  # 單獨的 ik 控制器 grp

    def createF(self):
        # 先驗證，避免輸入錯誤時留下半套節點
        self._validateJointsF()
        # 創建用於 ik 的 joint
        self._createJointF()
        # 創建 ik spline system 與 ctrl
        self._createCtrlF()
        # 是否創建 parent ctrl
        if self.parentCtrl:
            self.ctrlParentF()
        # 最後一個控制器約束最後一個骨骼
        endIkCtrl = self.iKAloneCtrl[-1] if self.parentCtrlOther else self.ikCtrl[-1]
        cmds.orientConstraint([endIkCtrl, self.ikJoint[-1]], offset=[0, 0, 0], weight=1)
        # 設置 ik twist
        self._setIkAttrTwistF()
        self._setIkCtrlTwistModeF()
        # 是否創建 elasticity ik 系統
        if self.createElasticity:
            self._createElasticityIkSysF()
        # 是否創建 scale 系統
        if self.createScale:
            self._createScaleJointSysF()
        # 控制基礎物件
        if self.constrainObjects:
            self._controlObjF()
        # 是否創建 FK system
        if self.createFkIk:
            self._createFkF()
        # 是否創建 hair system
        if self.hairSystem:
            hr = ThHair(cv=self.curve, name=self.name)
            hr.appF()
        #
        cmds.select(cl=True)

    def _validateJointsF(self):
        """檢查輸入；必須在任何場景變更之前呼叫。"""
        joints = self.joints or []
        if len(joints) < 2:
            raise ValueError(
                'ThIKElasticity 需要至少 2 根 joint，收到 {} 根'.format(len(joints)))
        for joint in joints:
            if not cmds.objExists(joint):
                raise ValueError('ThIKElasticity 找不到物件：{}'.format(joint))
            if cmds.nodeType(joint) != 'joint':
                raise ValueError('ThIKElasticity 只接受 joint，收到 {}（{}）'
                                 .format(joint, cmds.nodeType(joint)))
        if self.curve and not cmds.objExists(self.curve):
            raise ValueError('ThIKElasticity 找不到 curve：{}'.format(self.curve))

    def _createJointF(self):
        """創建 IK 用的 joint"""
        self._createMainGrpF()
        self._createIkCurveF()
        self._createIkJointF()
        self._createSkinCvJointF()

    def _createMainGrpF(self):
        """產生主要 group"""
        if not cmds.objExists('def'):
            cmds.group(em=True, n='def')
        if not cmds.objExists('IK_def_grp'):
            cmds.group(em=True, n='IK_def_grp')
            cmds.parent('IK_def_grp', 'def')
        if not cmds.objExists('IK_ctrl_grp'):
            cmds.group(em=True, n='IK_ctrl_grp')
        self.mainDefGrp = cmds.group(em=True, n=self.name + '_def_grp#')
        cmds.parent(self.mainDefGrp, 'IK_def_grp')
        self.mainCtrlGrp = cmds.group(em=True, n=self.name + '_ctrl_grp#')
        cmds.parent(self.mainCtrlGrp, 'IK_ctrl_grp')

    def _createIkCurveF(self):
        """建立（或沿用）IK 用的 curve"""
        # 如果 curve 為空就創建
        if not self.curve:
            self.curve = thObjectCurveF(self.joints)
        # freeze curve transform
        cmds.makeIdentity(self.curve, apply=True, t=True, r=True, s=True, n=False, pn=True)
        self.curve = cmds.rename(self.curve, self.name + '_IK_curve#')
        cmds.parent(self.curve, self.mainDefGrp)
        cmds.hide(self.curve)

    def _createIkJointF(self):
        """創建 IK 用的 joint"""
        # create ik joint
        for j in self.joints:
            cmds.select(cl=True)
            nJ = cmds.joint(n=self.name + '_IK_joint#')
            self.ikJoint.append(nJ)
            ThAdsorptionObj([nJ], j, 'tr')
        thGrpParentF(self.ikJoint, True)
        cmds.makeIdentity(self.ikJoint, apply=True, t=True, r=True, s=True, n=False, pn=True)
        ikJointMainGrp = cmds.group(self.ikJoint[0], n=self.name + '_IK_joint_main_grp#')
        cmds.parent(ikJointMainGrp, self.mainCtrlGrp)
        cmds.hide(self.ikJoint[0])
        # 調整軸向(最後一根)
        cmds.joint(self.ikJoint[-1], e=True, oj='none', ch=False, zso=True)

    def _createSkinCvJointF(self):
        """創建控制器用 joint（curve 的 skin joint）"""
        doCtrlQuantity = len(self.ikJoint) if self.jointLenIsCtrl else self.ctrlQuantity
        cfoj = ThCreateFollowObjsJoint(self.ikJoint, doCtrlQuantity)
        cfoj.appF()
        self.skinCvJoint = thBatchRenameF(
            objs=cfoj.newJoints, name=self.name + '_skin_joint')
        cmds.hide(self.skinCvJoint)
        # 最後一根骨骼對位
        ThAdsorptionObj([self.skinCvJoint[-1]], self.joints[-1], 'tr', ifFreeze=True)

    def _createCtrlF(self):
        """創建 IK spline system 與 ctrl"""
        self._createIkHandleF()
        self._createIkCtrlF()
        self._skinIkCurveF()

    def _createIkHandleF(self):
        """創建 ikHandle"""
        self.ikHandle = cmds.ikHandle(
            sol='ikSplineSolver', n=self.name + '_ikHandle#', ccv=False, scv=False, pcv=False,
            sj=self.ikJoint[0], ee=self.ikJoint[-1], c=self.curve)
        cmds.hide(self.ikHandle)
        cmds.parent(self.ikHandle[0], self.mainDefGrp)

    def _createIkCtrlF(self):
        """skin cv joint 創建控制器"""
        cto = ThCtrlToObject(
            objList=self.skinCvJoint, name=self.name + '_IK', ctrlStyle='circle',
            ctrlMethod='parent', ctrlSize=self.size, ctrlColor=self.color, ctrlAxial='x')
        cto.createF()
        # 保存控制器名稱
        self.ikCtrl = cto.newCtrlList
        self.ikCtrlGrp = cto.newCtrlGrpList
        self.ikMainGrp = cto.mainGrp
        cmds.parent(cto.mainGrp, self.mainCtrlGrp)

    def _skinIkCurveF(self):
        """把 curve skin 到控制器 joint 上"""
        ccme = ThCoordinateCreateMeshLocal(
            objList=self.skinCvJoint, maxInfluences=1, axis='z', offset=.01, loop=False)
        cmds.polySmooth(
            ccme.newMesh,
            mth=0, sdt=2, ovb=1, ofb=3, ofc=0, ost=0, ocr=1, dv=3, bnr=1,
            c=1, kb=1, ksb=1, khe=0, kt=1, kmb=1, suv=1, peh=0, sl=1,
            dpe=1, ps=0.1, ro=1, ch=1)
        dts = ThDefToSkin('ThDefToSkin_ThIKElasticity__createCtrlF')
        dts.applyF([ccme.newMesh], self.skinCvJoint, 50, True, False, False, False, 'y')
        csaw = ThCopySkinAndWeight([dts.newMeshList[0]], [self.curve])
        csaw.copySkinF()
        csaw.copyWeightF()
        cmds.delete('ThDefToSkin_ThIKElasticity__createCtrlF', ccme.newMesh)

    def _setIkAttrTwistF(self):
        """設置 IK twist"""
        # connect ik twist attr
        cmds.addAttr(self.ikCtrl[0], k=True, ln='IK_spline_attr', at='enum', en='------:------:')
        cmds.setAttr(self.ikCtrl[0] + '.IK_spline_attr', e=True, channelBox=True)
        cmds.addAttr(self.ikCtrl[0], ln='twist', at='double', dv=0, k=True)
        # 關聯 IK
        cmds.connectAttr(self.ikCtrl[0] + '.twist', self.ikHandle[0] + '.twist')

    def _setIkCtrlTwistModeF(self):
        """創建 twist ctrl mode"""
        cmds.addAttr(
            self.ikCtrl[0], ln='if_ctrl_twist', at='bool', min=0, max=1, dv=self.useTwistAttr,
            k=True)
        cmds.connectAttr(
            self.ikCtrl[0] + '.if_ctrl_twist', self.ikHandle[0] + '.dTwistControlEnable')
        # 控制模式
        if not self.createTwistCtrl:
            self._setIkCtrlTwist1F()
        else:
            self._setIkCtrlTwist2F()

    def _setIkCtrlTwist1F(self):
        """創建 twist ctrl mode1"""
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpType', 4)
        # connect
        if self.parentCtrlOther:
            ikCtrl1, ikCtrl2 = (self.iKAloneCtrl[0], self.iKAloneCtrl[-1])
        else:
            ikCtrl1, ikCtrl2 = (self.ikCtrl[0], self.ikCtrl[-1])
        cmds.connectAttr(ikCtrl1 + '.worldMatrix[0]', self.ikHandle[0] + '.dWorldUpMatrix')
        cmds.connectAttr(ikCtrl2 + '.worldMatrix[0]', self.ikHandle[0] + '.dWorldUpMatrixEnd')
        # 設置向量控制 ik vector
        cmds.addAttr(self.ikCtrl[0], ln='IK_vector', at='enum', en='Y:Z:', k=True)
        #
        ikVectoryAttr = [
            'dWorldUpAxis', 'dWorldUpVectorY', 'dWorldUpVectorZ',
            'dWorldUpVectorEndY', 'dWorldUpVectorEndZ']
        ikVectoryAttr = [self.ikHandle[0] + '.' + n for n in ikVectoryAttr]
        cmds.setDrivenKeyframe(
            ikVectoryAttr, cd=self.ikCtrl[0] + '.IK_vector', itt='linear', ott='linear')
        #
        cmds.setAttr(self.ikCtrl[0] + '.IK_vector', 1)
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpAxis', 3)
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpVectorY', 0)
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpVectorZ', 1)
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpVectorEndY', 0)
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpVectorEndZ', 1)
        cmds.setDrivenKeyframe(
            ikVectoryAttr, cd=self.ikCtrl[0] + '.IK_vector', itt='linear', ott='linear')

    def _setIkCtrlTwist2F(self):
        """創建 twist ctrl mode2"""
        # 用於循環創建起始與結束的控制器
        twistJointList = [self.ikCtrl[0], self.ikCtrl[-1]]
        # 用於循環創建起始與結束的新創物件命名
        newName = ['start', 'end']
        # 保存控制起始與結束的兩個物件
        controlTwistJoint = []
        # 用於歸納循環中創建的參考線
        twistTestGrp = cmds.group(em=True, n=self.name + '_twist_text_cv#')
        cmds.parent(twistTestGrp, self.mainDefGrp)
        #
        for i, n in enumerate(twistJointList):
            # create joint
            cmds.select(cl=True)
            twistJoint1 = cmds.joint(n=self.name + '_twist_joint1_' + newName[i] + '#')
            cmds.select(cl=True)
            twistJoint2 = cmds.joint(n=self.name + '_twist_joint2_' + newName[i] + '#')
            controlTwistJoint.append(twistJoint2)
            # 對位
            ThAdsorptionObj([twistJoint1, twistJoint2], n, 'tr', True)
            # create ctrl
            cto = ThCtrlToObject(
                objList=[twistJoint2], name=self.name + '_twist_' + newName[i],
                ctrlStyle='ball', ctrlMethod='parent', ctrlSize=self.size * .7, ctrlColor=4,
                grpLayout=2)
            cto.createF()
            # 設定 grp offset
            cmds.move(0, 10, 0, cto.grpLayoutList[0][1], cs=True)
            # 歸納 joint 與 控制器
            twistJointGrp = cmds.group(
                em=True, n=self.name + '_twist_joint_' + newName[i] + '_grp#')
            cmds.parent(twistJointGrp, n)
            cmds.parent([twistJoint1, cto.mainGrp], twistJointGrp)
            # 創建參考線
            testCv = thObjectCurveF([twistJoint1, twistJoint2], False)
            testCv = cmds.rename(testCv, self.name + '_twist_test_cv_' + newName[i] + '#')
            cmds.parent(testCv, twistTestGrp)
            # skin
            cmds.skinCluster([twistJoint1, twistJoint2, testCv], mi=5, dr=4.0, tsb=True)
            cmds.setAttr(testCv + '.template', 1)
        #
        cmds.setAttr(self.ikHandle[0] + '.dWorldUpType', 2)
        cmds.connectAttr(
            controlTwistJoint[0] + '.worldMatrix[0]', self.ikHandle[0] + '.dWorldUpMatrix')
        cmds.connectAttr(
            controlTwistJoint[1] + '.worldMatrix[0]', self.ikHandle[0] + '.dWorldUpMatrixEnd')

    def _createElasticityIkSysF(self):
        """創建 elasticity IK 系統"""
        elasticitySysGrp = self._createElasticityControlF()
        elasticityCvList = self._createElasticityCurveInfoF(elasticitySysGrp)
        self._wireElasticityCurveF(elasticityCvList)

    def _createElasticityControlF(self):
        """elasticity 屬性、整體縮放器與群組"""
        # add attr
        cmds.addAttr(self.ikCtrl[0], ln='elasticity', at='double', min=0, max=1, dv=1, k=True)
        # 整體縮放器
        self.mainElasticityControl = cmds.group(
            n=self.name + '_main_elasticity_control#', em=True)
        cmds.scaleConstraint(
            [self.mainCtrlGrp, self.mainElasticityControl], offset=[1, 1, 1], weight=1)
        cmds.parent(self.mainElasticityControl, self.mainDefGrp)
        #
        elasticitySysGrp = cmds.group(n=self.name + '_IK_elasticity_curve_grp#', em=True)
        cmds.hide(elasticitySysGrp)
        cmds.parent(elasticitySysGrp, self.mainDefGrp)
        return elasticitySysGrp

    def _createElasticityCurveInfoF(self, elasticitySysGrp):
        """每段 joint 的測量 curve、curveInfo 與 expression"""
        # 創建用於測量各 joint 距離之 curve
        elasticityCvList = []
        self.conditionNodes = []
        for i, n in enumerate(self.joints[:-1], 1):
            elasticityCv = thObjectCurveF([n, self.joints[i]], False, False)
            elasticityCv = cmds.rename(elasticityCv, self.name + '_IK_elasticity_curve#')
            cmds.parent(elasticityCv, elasticitySysGrp)
            elasticityCvList.append(elasticityCv)
            # 創建測量結點
            curveInfoNode = cmds.createNode('curveInfo', n=self.name + '_curve_info#')
            # 連接 curve
            self.elasticityCvShape = cmds.listRelatives(elasticityCv, s=True)[0]
            cmds.connectAttr(
                self.elasticityCvShape + '.worldSpace[0]', curveInfoNode + '.inputCurve')
            # 縮放設定
            leg_ = cmds.getAttr('{}.arcLength'.format(curveInfoNode))
            ex = '''\
if ({ctrl}.elasticity == 1){{
    {joint}.tx = {info}.arcLength * (1 / {scale}.sx);
}} else {{
    {joint}.tx = {leg_};
}}'''
            ex = ex.format(
                joint=self.ikJoint[i], info=curveInfoNode, leg_=leg_,
                scale=self.mainElasticityControl, ctrl=self.ikCtrl[0])
            cmds.expression(n='{}_ikeElasticity_EX#'.format(self.ikJoint[i]), s=ex)
        return elasticityCvList

    def _wireElasticityCurveF(self, elasticityCvList):
        """把測量 curve 接到 IK curve 的 wire"""
        wireNode = cmds.wire(
            elasticityCvList, gw=False, en=1.0, ce=0.0, li=0.0, n=self.name + '_wire_node#',
            w=self.curve)
        cmds.setAttr(wireNode[0] + '.dropoffDistance[0]', 5)

    def _createScaleJointSysF(self):
        """創建 scale joint 系統"""
        # 創建 distance soft locator system
        dsl = ThDistanceSoftLocator(
            objs=self.ikJoint, name=self.name, default=1, modeSoft='pipe', quantitySoft=2)
        # 連接 joint
        for i, n in enumerate(dsl.locatorList):
            cmds.connectAttr(n + '.ty', self.ikJoint[i] + '.sy')
            cmds.connectAttr(n + '.ty', self.ikJoint[i] + '.sz')
        self._addScaleAttrsF(dsl)
        self._createScaleExpressionF(dsl)

    def _addScaleAttrsF(self, dsl):
        """scale 系統的自訂屬性與連接"""
        # add attr
        cmds.addAttr(self.ikCtrl[0], k=True, ln='soft_scale', at='enum', en='------:------:')
        cmds.setAttr(self.ikCtrl[0] + '.soft_scale', e=True, channelBox=True)
        cmds.addAttr(self.ikCtrl[0], ln='follow', at='double', min=0, max=10, dv=0, k=True)
        cmds.addAttr(self.ikCtrl[0], ln='offset', at='double', min=0, max=10, dv=0, k=True)
        cmds.addAttr(self.ikCtrl[0], ln='weight', at='double', dv=1, k=True)
        cmds.connectAttr(self.ikCtrl[0] + '.follow', dsl.softNode[0][1] + '.follow')
        cmds.connectAttr(self.ikCtrl[0] + '.offset', dsl.softNode[0][1] + '.offset1')
        cmds.connectAttr(self.ikCtrl[0] + '.offset', dsl.softNode[0][1] + '.offset2')
        cmds.connectAttr(self.ikCtrl[0] + '.weight', dsl.softNode[0][1] + '.ty')

    def _createScaleExpressionF(self, dsl):
        """創建自動縮放"""
        cvInfoNode = cmds.createNode('curveInfo', n=self.name + '_curveInfoScale#')
        curveShape = cmds.listRelatives(self.curve, s=True)[0]
        cmds.connectAttr(curveShape + '.worldSpace[0]', cvInfoNode + '.inputCurve')
        cmds.setAttr(dsl.softNode[1][1] + '.follow', 4.7)
        len_ = cmds.getAttr(cvInfoNode + '.arcLength')
        cmds.addAttr(self.ikCtrl[0], ln='len_scale_w', at='double', dv=.1, k=True)
        ex = '''
if (({len_} * {scale}) > {cLen}){{
    {con} = ((({len_} * {scale}) - {cLen}) / {scale}) * {weight} * 1.5;}}
else {{
    {con} = ((({len_} * {scale}) - {cLen}) / {scale}) * {weight};}}
'''
        ex = ex.format(
            cLen=cvInfoNode + '.arcLength', scale=self.mainElasticityControl + '.sx',
            len_=len_, con=dsl.softNode[1][1] + '.ty', weight=self.ikCtrl[0] + '.len_scale_w')
        cmds.expression(n='{}_ikeScale_EX#'.format(self.name), s=ex)

    def _controlObjF(self):
        """控制基礎物件"""
        if self.mainCtrl:
            cmds.parentConstraint([self.mainCtrl, self.mainCtrlGrp], mo=True, weight=1)
        for i, n in enumerate(self.ikJoint):
            self.constrainNode.append(
                cmds.parentConstraint([n, self.joints[i]], mo=True, weight=1)[0])
            cmds.connectAttr(n + '.s', self.joints[i] + '.s', f=True)

    def _createFkF(self):
        """創建 FK 系統"""
        cto = ThCtrlToObject(
            objList=self.joints, name=self.name + '_FK', ctrlStyle='circle',
            ctrlMethod='constrain', ctrlSize=self.size, ctrlColor=18, grpLayout=2,
            rigTRS=[1, 1, 0], ctrlAxial='x')
        cto.createF()
        cto.ctrlParentF()
        cmds.parent(cto.mainGrp, self.mainCtrlGrp)
        # 保存控制器名稱
        self.fkCtrl = cto.newCtrlList
        self.fkMainGrp = cto.mainGrp
        # IK FK 切換控器
        self.ikFk = thMyControllerF(
            name=self.name + '_IKFK', style='angle3', axial='x', color=6,
            lockHideAttr=[1, 1, 1, 1])
        ikFkGrp1 = cmds.group(self.ikFk, n=self.ikFk + '_grp#')
        cmds.parent(ikFkGrp1, self.mainCtrlGrp)
        # 控制器對位
        ThAdsorptionObj([ikFkGrp1], self.ikCtrl[0], 't')
        cmds.move(0, 5, 0, ikFkGrp1, cs=True, r=True)
        # 連接控制器
        cmds.addAttr(self.ikFk, ln='IKFK', at='double', min=0, max=1, dv=1, k=True)
        for i, n in enumerate(self.constrainNode):
            cmds.connectAttr(self.ikFk + '.IKFK', n + '.' + self.ikJoint[i] + 'W0')
            thReverseConnectF([n], [self.ikFk, 'IKFK'], self.fkCtrl[i] + 'W1')
        # 連接 ctrl vis
        cmds.connectAttr(self.ikFk + '.IKFK', self.ikMainGrp + '.v')
        thReverseConnectF([self.fkMainGrp], [self.ikFk, 'IKFK'], 'v')

    def ctrlParentF(self):
        """控制器 parent"""
        newCtrlList = copy.copy(self.ikCtrl)
        newCtrlGrpList = copy.copy(self.ikCtrlGrp)
        newCtrlList.reverse()
        newCtrlGrpList.reverse()
        for i, n in enumerate(newCtrlGrpList[:-1], 1):
            cmds.parent(n, newCtrlList[i])
        # 是否創建獨立控制器
        if self.parentCtrlOther:
            cto = ThCtrlToObject(
                objList=self.skinCvJoint, name=self.name + '_IK_alone', ctrlAxial='x',
                ctrlStyle='circle', ctrlMethod='parent', ctrlSize=self.size + 2, ctrlColor=21,
                ifCreateMainGrp=False)
            cto.createF()
            # 保存控制器名稱
            self.iKAloneCtrl = cto.newCtrlList
            self.iKAloneCtrlGrp = cto.newCtrlGrpList
            for i, n in enumerate(self.iKAloneCtrlGrp):
                cmds.parent(n, self.ikCtrl[i])
        cmds.select(self.ikCtrl, r=True)


class ThReelRig:
    def __init__(self):
        """卷軸綁定"""
        # add
        self.bend = []

    def appF(self, list_, axial='z', mode='two', primaryAxis='x'):
        self.list_ = list_
        self.axial = axial
        self.mode = mode
        self.primaryAxis = primaryAxis
        # add
        self.reverse = True
        # 創建主要控制器
        self.reelSys = cmds.group(em=True, n='reel_sys#')
        # 創建主要骨骼
        self.jointList = []
        for n in self.list_:
            cmds.select(cl=True)
            joint = cmds.joint(n='reel_joint#')
            self.jointList.append(joint)
            ThAdsorptionObj([joint], n, 'tr')
        thGrpParentF(self.jointList, True, 0, False)
        cmds.makeIdentity(self.jointList, apply=True, t=True, r=True, s=True, n=False, pn=True)
        cmds.parent(self.jointList[0], self.reelSys)
        # 創建骨骼 及 loc
        self._locF()
        self._cvLocF()
        self.locList1 = self.loc
        if self.mode == 'two':
            self.reverse = False
            self._locF()
            self._cvLocF()
            self.locList2 = self.loc
            # 約束列表
            ThTwoListSequential(
                list_=self.list_, conListA=self.locList2, conListB=self.locList1,
                mainCtrl=self.reelSys, ctrlMethod='key')
            cmds.connectAttr(self.reelSys + '.reverse_bend', self.reelSys + '.follow')
            cmds.setAttr(self.reelSys + '.follow', lock=True, keyable=False, channelBox=False)
        else:
            for i, n in enumerate(self.locList1):
                cmds.parentConstraint([n, self.list_[i]], mo=True, weight=1, dr=True)
        # 打開 bend
        for n in self.bend:
            cmds.setAttr(n + '.envelope', 1)
        #
        cmds.select(self.reelSys, r=True)

    def _locF(self):
        self.loc = []
        self.locGrp1 = []
        self.locGrp2 = []
        self.prefix = 'positive' if self.reverse else 'reverse'
        # create grp
        self.mainGrp = cmds.group(em=True, n=self.prefix + '_reel_grp#')
        cmds.parent(self.mainGrp, self.reelSys)
        # create loc
        for j in self.jointList:
            loc = cmds.spaceLocator(n=self.prefix + '_reel_locator#')[0]
            grp1 = cmds.group(loc, n=loc + '_grp#')
            grp2 = cmds.group(grp1, n=loc + '_grp#')
            cmds.hide(grp2)
            self.loc.append(loc)
            self.locGrp1.append(grp1)
            self.locGrp2.append(grp2)
            ThAdsorptionObj([grp2], j)
            cmds.parent(grp2, self.mainGrp)
        thGrpParentF(self.loc, self.reverse, 2, False)
        # constrain
        for i, j in enumerate(self.jointList):
            cmds.parentConstraint([j, self.locGrp2[i]], mo=True, weight=1, dr=True)
        # driven key
        doList = self.locGrp2[1:] if self.reverse else self.locGrp2[:-1]
        for grp in doList:
            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']:
                cmds.setDrivenKeyframe(
                    grp + '.' + attr, cd=self.locGrp2[0] + '.v', itt='linear', ott='linear')
        # 設置批量啟動
        cmds.addAttr(self.reelSys, k=True, ln=self.prefix, at='enum', en='------:------:')
        cmds.setAttr(self.reelSys + '.' + self.prefix, e=True, channelBox=True)
        cmds.addAttr(
            self.reelSys, ln=self.prefix + '_bend', at='double', min=0, max=10, dv=0, k=True)
        thBatchOffsetF(
            doList, 'blendParent1', '{}.{}_bend'.format(self.reelSys, self.prefix), False,
            self.reverse)
        # create connect loc
        self.conLoc = ThDuplicateWithoutChildrenCon(self.locGrp1).createConLocF()[0]
        father = thGrpParentF(self.conLoc, self.reverse, 1, False, True)
        cmds.parent(father, self.mainGrp)
        cmds.hide(father)

    def _cvLocF(self):
        vl = ThVtxLocator(
            objs=self.list_, name=self.prefix + '_reelCv', ifVl=True, vlAim='y', vlSize=1,
            controlVlMode=None, controlObj=None, rotateObj=None, ctrlStyle=None,
            ctrlAxial='y', ctrlSize=1.0, ctrlMode='not', ctrlColor=13, ctrlGrpLayer=3,
            lockNormals=False)
        vl.createVlAndFollicleF()
        # bend
        bend = cmds.nonLinear(vl.vl, type='bend', lowBound=-1, highBound=1, curvature=0)
        bend[0] = cmds.rename(bend[0], self.prefix + '_reel_bend#')
        bend[1] = cmds.rename(bend[1], self.prefix + '_reel_bendHandle#')
        self.bend.append(bend[0])
        bendGrp = thLocatorGrpF([bend[1]])[0]
        bendGrp1 = thLocatorGrpF([bendGrp])[0]
        obj = self.jointList[-1] if self.reverse else self.jointList[0]
        ThAdsorptionObj([bendGrp1], obj, 'tr', ifFreeze=False)
        cmds.parent(bendGrp1, self.mainGrp)
        cmds.hide(bendGrp1)
        setData = {
            'x': {'y': [0, 90, 90], 'z': [0, 0, 90]},
            'y': {'x': [0, 90, 180], 'z': [0, 0, 180]},
            'z': {'x': [-90, 0, 90], 'y': [-90, 0, 90]}}
        cmds.setAttr(bendGrp + '.r', *setData[self.primaryAxis][self.axial])
        lowBound = -10 if self.reverse else 0
        highBound = 0 if self.reverse else 10
        cmds.setAttr(bend[0] + '.lowBound', lowBound)
        cmds.setAttr(bend[0] + '.highBound', highBound)
        cmds.setAttr(bend[0] + '.envelope', 0)
        # 控制 blend
        cmds.addAttr(
            self.reelSys, ln=self.prefix + '_curvature', at='double', min=-180, max=180, dv=180,
            k=True)
        cmds.connectAttr(self.reelSys + '.' + self.prefix + '_curvature', bend[0] + '.curvature')
        cmds.addAttr(
            self.reelSys, ln=self.prefix + '_rotate', at='double', min=-10, max=10, dv=0, k=True)
        cmds.connectAttr(self.reelSys + '.' + self.prefix + '_rotate', bend[1] + '.rz')
        cmds.addAttr(self.reelSys, ln=self.prefix + '_scale', at='double', min=0, dv=1, k=True)
        cmds.connectAttr(self.reelSys + '.' + self.prefix + '_scale', bend[1] + '.sx')
        cmds.connectAttr(self.reelSys + '.' + self.prefix + '_scale', bend[1] + '.sy')
        cmds.connectAttr(self.reelSys + '.' + self.prefix + '_scale', bend[1] + '.sz')
        # driven key
        obj = self.jointList[0] if self.reverse else self.jointList[-1]
        xyz = cmds.xform(obj, q=True, ws=True, t=True)
        cmds.setAttr('{}.{}_bend'.format(self.reelSys, self.prefix), 0)
        key = [bendGrp + '.' + attr for attr in ['tx', 'ty', 'tz']]
        cmds.setDrivenKeyframe(
            key, cd='{}.{}_bend'.format(self.reelSys, self.prefix), itt='linear', ott='linear')
        cmds.setAttr('{}.{}_bend'.format(self.reelSys, self.prefix), 10)
        cmds.xform(bendGrp, ws=True, t=xyz)
        cmds.setDrivenKeyframe(
            key, cd='{}.{}_bend'.format(self.reelSys, self.prefix), itt='linear', ott='linear')
        cmds.setAttr('{}.{}_bend'.format(self.reelSys, self.prefix), 0)
        # constrain connect loc
        for i, l in enumerate(vl.follicleList):
            cmds.parentConstraint([l, self.conLoc[i]], mo=True, weight=1, dr=True)

    def conCtrlF(self, sys, ctrl):
        cmds.addAttr(ctrl, k=True, ln='positive', at='enum', en='------:------:')
        cmds.setAttr(ctrl + '.positive', e=True, channelBox=True)
        #
        cmds.addAttr(ctrl, ln='positive_bend', at='double', min=0, max=10, dv=0, k=True)
        cmds.connectAttr(ctrl + '.positive_bend', sys + '.positive_bend')
        cmds.addAttr(ctrl, ln='positive_curvature', at='double', min=-180, max=180, dv=180, k=True)
        cmds.connectAttr(ctrl + '.positive_curvature', sys + '.positive_curvature')
        cmds.addAttr(ctrl, ln='positive_rotate', at='double', min=-10, max=10, dv=0, k=True)
        cmds.connectAttr(ctrl + '.positive_rotate', sys + '.positive_rotate')
        cmds.addAttr(ctrl, ln='positive_scale', at='double', min=0, dv=1, k=True)
        cmds.connectAttr(ctrl + '.positive_scale', sys + '.positive_scale')
        if cmds.listAttr(sys, m=True, st='reverse'):
            cmds.addAttr(ctrl, k=True, ln='reverse', at='enum', en='------:------:')
            cmds.setAttr(ctrl + '.positive', e=True, channelBox=True)
            #
            cmds.addAttr(ctrl, ln='reverse_bend', at='double', min=0, max=10, dv=0, k=True)
            cmds.connectAttr(ctrl + '.reverse_bend', sys + '.reverse_bend')
            cmds.addAttr(
                ctrl, ln='reverse_curvature', at='double', min=-180, max=180, dv=180, k=True)
            cmds.connectAttr(ctrl + '.reverse_curvature', sys + '.reverse_curvature')
            cmds.addAttr(ctrl, ln='reverse_rotate', at='double', min=-10, max=10, dv=0, k=True)
            cmds.connectAttr(ctrl + '.reverse_rotate', sys + '.reverse_rotate')
            cmds.addAttr(ctrl, ln='reverse_scale', at='double', min=0, dv=1, k=True)
            cmds.connectAttr(ctrl + '.reverse_scale', sys + '.reverse_scale')
        cmds.select(ctrl, r=True)


class ThTwoListSequential:
    def __init__(
        self, list_, conListA, conListB, mainCtrl=None, modeSoft='zipper',
        ctrlMethod='soft'):
        """拉鍊"""
        self.list_ = list_
        self.conListA = conListA
        self.conListB = conListB
        self.mainCtrl = mainCtrl
        self.modeSoft = modeSoft
        self.ctrlMethod = ctrlMethod
        # app
        self.appF()

    def appF(self):
        if self.ctrlMethod == 'soft':
            self._softF()
        else:
            self._keyF()

    def _keyF(self):
        # add attr
        if not cmds.listAttr(self.mainCtrl, m=True, st='follow'):
            cmds.addAttr(self.mainCtrl, ln='follow', at='double', min=0, max=10, dv=0, k=True)
        # 約束
        self.conNode = []
        for i, n in enumerate(self.list_):
            node = cmds.parentConstraint(
                [self.conListA[i], self.conListB[i], n], mo=True, weight=1)[0]
            self.conNode.append(node)
        # key
        keyList = []
        for i, con in enumerate(self.conNode):
            keyList.append(f'{con}.{self.conListA[i]}W0')
            keyList.append(f'{con}.{self.conListB[i]}W1')
            #
            cmds.setAttr(f'{con}.{self.conListA[i]}W0', 0)
            cmds.setAttr(f'{con}.{self.conListB[i]}W1', 1)
            cmds.setDrivenKeyframe(
                [f'{con}.{self.conListA[i]}W0', f'{con}.{self.conListB[i]}W1'],
                cd=self.mainCtrl + '.follow', itt='linear', ott='linear')
        offset = 10.0 / len(self.conNode)
        index = 0
        for i, con in enumerate(self.conNode):
            if i < len(self.conNode) - 1:
                index += offset
            else:
                index = 10
            cmds.setAttr(self.mainCtrl + '.follow', index)
            cmds.setAttr(f'{con}.{self.conListA[i]}W0', 1)
            cmds.setAttr(f'{con}.{self.conListB[i]}W1', 0)
            cmds.setDrivenKeyframe(
                keyList, cd=self.mainCtrl + '.follow', itt='linear', ott='linear')

    def _softF(self):
        # 約束
        self.conNode = []
        formula = ''
        for i, n in enumerate(self.list_):
            node = cmds.parentConstraint(
                [self.conListA[i], self.conListB[i], n], mo=True, weight=1)[0]
            self.conNode.append(node)
            formula += '{0}.{1}W1 = 1 - {0}.{2}W0;\n'.format(
                node, self.conListB[i], self.conListA[i])
        cmds.expression(n='TwoListSequential_EX#', s=formula)
        # 創建 soft 控制器
        self.dsl = ThDistanceSoftLocator(
            objs=self.list_, name='TwoListSequential', modeSoft=self.modeSoft)
        for i, con in enumerate(self.conNode):
            cmds.connectAttr(
                self.dsl.locatorList[i] + '.ty', con + '.' + self.conListA[i] + 'W0')
        # 控制 soft
        if self.mainCtrl:
            if not cmds.listAttr(self.mainCtrl, m=True, st='follow'):
                cmds.addAttr(self.mainCtrl, ln='follow', at='double', min=0, max=10, dv=0, k=True)
            if not cmds.listAttr(self.mainCtrl, m=True, st='offset'):
                cmds.addAttr(self.mainCtrl, ln='offset', at='double', min=0, max=10, dv=0, k=True)
            cmds.connectAttr(self.mainCtrl + '.follow', self.dsl.softNode[0][1] + '.follow')
            cmds.connectAttr(self.mainCtrl + '.offset', self.dsl.softNode[0][1] + '.offset1')
            cmds.connectAttr(self.mainCtrl + '.offset', self.dsl.softNode[0][1] + '.offset2')


class ThDefSoftCtrl:
    def __init__(self, objects, loc, name='obj', rig=True):
        """soft 變形器控制器"""
        self.objects = objects
        self.loc = loc
        self.name = name
        self.rig = rig
        # app
        self._softF()
        self._rigF()

    def _softF(self):
        self.xyz = cmds.xform(self.loc, q=True, ws=True, t=True)
        #
        self.softNode = cmds.softMod(
            self.objects, n='soft#')
        # 設定 soft 軸心
        cmds.setAttr(
            self.softNode[1] + '.scalePivot', *self.xyz)
        cmds.setAttr(
            self.softNode[1] + '.rotatePivot', *self.xyz)
        # 設定權重軸心
        cmds.setAttr(
            self.softNode[0] + '.falloffCenter', *self.xyz)
        # 設定顯示軸心
        cmds.setAttr(
            self.softNode[1] + 'Shape.origin', *self.xyz)

    def _rigF(self):
        if self.rig:
            cto = ThCtrlToObject(
                objList=[self.softNode[1]], name=self.name + '_move', ctrlStyle='cube',
                ctrlMethod='not', ctrlSize=.7, ctrlColor=15, grpLayout=1,
                ifCreateMainGrp=False, adsorptionMode='t')
            cto.createF()
            moveCtrl = cto.newCtrlList[0]
            #
            cto = ThCtrlToObject(
                objList=[self.softNode[1]], name=self.name, ctrlStyle='ball',
                ctrlMethod='connect', ctrlSize=.5, ctrlColor=12, grpLayout=1,
                ifCreateMainGrp=False, adsorptionMode='t')
            cto.createF()
            ctrl = cto.newCtrlList[0]
            #
            cmds.parent(cto.newCtrlGrpList[-1], moveCtrl)
            #
            cmds.addAttr(ctrl, ln='falloffRadius', at='double', min=0, dv=5, k=True)
            cmds.addAttr(ctrl, ln='falloffMode', at='enum', en='volume:surface:', k=True)
            cmds.connectAttr(ctrl + '.falloffRadius', self.softNode[0] + '.falloffRadius')
            cmds.connectAttr(ctrl + '.falloffMode', self.softNode[0] + '.falloffMode')
            #
            ex = ''
            ex += '{}.falloffCenterX = {} + {}.tx;\n'.format(
                self.softNode[0], self.xyz[0], moveCtrl)
            ex += '{}.falloffCenterY = {} + {}.ty;\n'.format(
                self.softNode[0], self.xyz[1], moveCtrl)
            ex += '{}.falloffCenterZ = {} + {}.tz;'.format(
                self.softNode[0], self.xyz[2], moveCtrl)
            cmds.expression(n='{}_dynSoft_EX#'.format(self.name), s=ex)
            #
            cmds.hide(self.softNode[1])
            cmds.select(ctrl, r=True)


class ThAdsorptionObj:
    def __init__(
        self, objs, main, mode='tr', ifFreeze=False, tangentAim=(0, 1, 0), useActing=False):
        """吸附物件"""
        self.objs = objs
        self.main = main
        self.mode = mode
        self.ifFreeze = ifFreeze
        self.tangentAim = tangentAim
        self.useActing = useActing
        # app
        if useActing:
            grp = cmds.group(em=True)
            self.applyF([grp], main)
            self.applyF(objs, grp)
            cmds.delete(grp)
        else:
            self.applyF(objs, main)

    def applyF(self, objs, main):
        modeDict = {
            't': self._tF, 'r': self._rF, 'tr': self._trF, 'tangent': self._tangentF,
            'vertex': self._vertexF}
        #
        for obj in objs:
            modeDict[self.mode](obj, main)
            cmds.delete(self.node)
        if self.ifFreeze:
            cmds.makeIdentity(objs, apply=True, t=True, r=True, s=True, n=False, pn=True)
        cmds.select(objs)

    def _tF(self, obj, main):
        self.node = cmds.pointConstraint([main, obj], weight=1)

    def _rF(self, obj, main):
        self.node = cmds.orientConstraint([main, obj], weight=1)

    def _trF(self, obj, main):
        self.node = cmds.parentConstraint([main, obj], weight=1)

    def _tangentF(self, obj, main):
        self.node = cmds.tangentConstraint(
            [main, obj], weight=1, worldUpType='vector', aimVector=[1, 0, 0],
            upVector=self.tangentAim, worldUpVector=self.tangentAim)

    def _vertexF(self, obj, main):
        cmds.select([main, obj], r=True)
        self.node = cmds.pointOnPolyConstraint(offset=[0, 0, 0], weight=1)

    def _vertexGF(self, objs, main):
        # 獲取座標
        xyz = cmds.xform(main, q=True, ws=True, t=True)
        # 獲取法線
        faceData = cmds.polyInfo(main, vf=True)[0].split(' ')
        faceData = [n for n in faceData if n]
        normal = cmds.polyInfo('{}.f[{}]'.format(main.split('.')[0], faceData[2]), fn=True)[0][
            :-1].split(' ')
        normal = [n for n in normal if n][2:]
        normal = [float(n) for n in normal]
        # 設置
        for n in objs:
            cmds.xform(n, ws=True, t=xyz)
            cmds.xform(n, ro=normal)


class ThRigMouth:
    """拉鍊嘴型"""

    def __init__(
        self, upLeft, upRight, downLeft, downRight, head, jaw, jawCtrl, ctrlMode,
        mouthCorner=None, isGrp=True, isCtrl=True, ctrlStyle='hexagon', ctrlAxial='z',
        centerRefLoc=None, replaceStr='_joint', combineCtrlLocList1=None,
        combineCtrlLocList2_1=None, combineCtrlLocList2_2=None, precludeUpList=None,
        precludeDnList=None):
        self.mouthCorner = mouthCorner
        self.upLeft = upLeft
        self.upRight = upRight
        self.downLeft = downLeft
        self.downRight = downRight
        self.head = head
        self.jaw = jaw
        self.jawCtrl = jawCtrl
        self.ctrlMode = ctrlMode
        self.isGrp = isGrp
        self.isCtrl = isCtrl
        self.ctrlStyle = ctrlStyle
        self.ctrlAxial = ctrlAxial
        self.centerRefLoc = centerRefLoc
        self.replaceStr = replaceStr
        self.combineCtrlLocList1 = combineCtrlLocList1
        self.combineCtrlLocList2_1 = combineCtrlLocList2_1
        self.combineCtrlLocList2_2 = combineCtrlLocList2_2
        self.precludeUpList = precludeUpList
        self.precludeDnList = precludeDnList
        # 獲取執行列表
        self.doUpRight = self.upRight
        self.doUpLeft = self._getDoLeftListF(self.upLeft, self.upRight)
        self.doDnRight = self.downRight
        self.doDnLeft = self._getDoLeftListF(self.downLeft, self.downRight)
        self.doList = self.doUpLeft[0] + self.doUpRight + self.doDnLeft[0] + self.doDnRight
        self.precludeAllUpId = []
        self.precludeAllDnId = []
        # 獲取排除物件 id
        self.precludeAllUpId = [i for i, n in enumerate(self.doList) if n in self.precludeUpList]
        self.precludeAllDnId = [i for i, n in enumerate(self.doList) if n in self.precludeDnList]
        self.precludeUpId = \
            [i for i, n in enumerate(self.doUpLeft[0] + self.doUpRight) if n in self.precludeUpList]
        self.precludeDnId = \
            [i for i, n in enumerate(self.doDnLeft[0] + self.doDnRight) if n in self.precludeDnList]
        # apply
        self.applyF()

    def applyF(self):
        # 創建主要 locator
        self._inLocF()
        # 創建控制器
        if self.isCtrl:
            self._ctrlF()
        # 創建層級 locator
        if self.isGrp:
            self._locGrpF()
        # 創建控制器
        self._rigF()
        # 創建權重控制器1
        if self.combineCtrlLocList1:
            self._mainCtrlF(
                list_=self.combineCtrlLocList1, doCtrlList=self.doCtrlList,
                precludeId=self.precludeAllUpId + self.precludeAllDnId, p2=self.sysGrp)
        # 創建權重控制器2
        if self.combineCtrlLocList2_1:
            self._mainCtrlF(
                self.combineCtrlLocList2_1, self.doUpCtrlList, self.precludeUpId,
                'triangle', 6, self.sysGrp)
        if self.combineCtrlLocList2_2:
            self._mainCtrlF(
                self.combineCtrlLocList2_2, self.doDnCtrlList, self.precludeDnId,
                'triangle', 6, self.jawCtrl)
        cmds.select(self.jawCtrl, r=True)

    def _mainCtrlF(
        self, list_, doCtrlList, precludeId, ctrlStyle='hexagon', ctrlColor=22, p2=None):
        if doCtrlList:
            # 創建控制器
            self.cto = ThCtrlToObject(
                objList=list_, ctrlColor=ctrlColor, ctrlMethod='None', ifUseObjName=True,
                replaceStr=self.replaceStr, ctrlAxial=self.ctrlAxial, ifParent=False,
                ifCreateMainGrp=False, ctrlStyle=ctrlStyle)
            self.cto.createF()
            newCtrlList = self.cto.newCtrlList
            newCtrlGrpList = self.cto.newCtrlGrpList
            ctrlGrp = cmds.group(newCtrlGrpList, n='main_mouth_ctrl_grp#')
            # 少數控制多數
            doCtrlList = [n for i, n in enumerate(doCtrlList) if i not in precludeId]
            locList = ThDuplicateWithoutChildrenCon(thLocatorGrpF(doCtrlList)).createConLocF()
            locGrp = cmds.group(locList[1], n='mouth_main_loc_grp#')
            cmds.hide(locGrp)
            jointList = thWeightToCtrlF(newCtrlList, locList[0])
            # parent
            mainGrp = cmds.group(em=True, n='main_mouth_sys_grp#')
            cmds.parent(mainGrp, p2)
            cmds.parent([ctrlGrp, locGrp], mainGrp)
            # 創建 lo poly
            ThCoordinateCreateMeshLocal(objList=jointList, axis='y', offset=.1, loop=False)

    def _getDoLeftListF(self, lList, rList):
        """回傳左邊列表"""
        if rList[-1] in lList:
            isSplit = True
            doLeftList = lList[:-1]
        else:
            isSplit = False
            doLeftList = lList
        return [doLeftList, isSplit]

    def _inLocF(self):
        # 創建 locator
        lo = cmds.spaceLocator(n='in_jaw_locator#')[0]
        loGrp = cmds.group(lo, n='in_jaw_locator_grp#')
        head = cmds.spaceLocator(n='head_locator#')[0]
        headGrp = cmds.group(head, n='head_locator_grp#')
        jaw = cmds.spaceLocator(n='jaw_locator#')[0]
        jawGrp = cmds.group(jaw, n='jaw_locator_grp#')
        self.locMainGrp = cmds.group([loGrp, headGrp, jawGrp], n='mouthZipperLocator_grp#')
        cmds.hide(self.locMainGrp)
        # 對位
        ThAdsorptionObj([loGrp], self.jaw, 't')
        ThAdsorptionObj([headGrp], self.head, 't')
        ThAdsorptionObj([jawGrp], self.jaw, 't')
        # constrain
        cmds.parentConstraint([self.jaw, lo], mo=True, weight=1)
        cmds.parentConstraint([self.head, head], mo=True, weight=1)
        cmds.parentConstraint([self.jaw, jaw], mo=True, weight=1)
        # key
        keyAttr = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
        jawKeyAttr = [lo + '.' + n for n in keyAttr]
        cmds.setDrivenKeyframe(jawKeyAttr, cd=lo + '.v', itt='linear', ott='linear')
        # set attr
        cmds.setAttr(lo + '.blendParent1', .5)
        self.inJaw = [lo, head, jaw]

    def _doCtrlF(self, color, list_):
        # 先操作右邊
        self.cto.objList = list_
        self.cto.ctrlColor = color
        self.cto.createF()
        ctrl = self.cto.newCtrlList
        ctrlGrp = self.cto.newCtrlGrpList
        return [ctrl, ctrlGrp]

    def _ctrlF(self):
        # 實例化控制器模組
        self.cto = ThCtrlToObject(
            objList=[], ifUseObjName=True, replaceStr=self.replaceStr,
            ctrlStyle=self.ctrlStyle, ctrlAxial=self.ctrlAxial, ifParent=False,
            ifCreateMainGrp=False)
        # 創建控制器
        self.doUpLeft[0], doUpLeftGrp = self._doCtrlF(14, self.doUpLeft[0])
        self.doUpRight, doUpRightGrp = self._doCtrlF(14, self.doUpRight)
        self.doDnLeft[0], doDnLeftGrp = self._doCtrlF(14, self.doDnLeft[0])
        self.doDnRight, doDnRightGrp = self._doCtrlF(14, self.doDnRight)
        self.doUpCtrlList = self.doUpLeft[0] + self.doUpRight
        self.doDnCtrlList = self.doDnLeft[0] + self.doDnRight
        self.doCtrlList = self.doUpLeft[0] + self.doUpRight + self.doDnLeft[
            0] + self.doDnRight
        self.doCtrlListGrp = doUpLeftGrp + doUpRightGrp + doDnLeftGrp + doDnRightGrp
        # 主要控制器群組列表
        ctrlMainGrp = doUpRightGrp + doUpLeftGrp + doDnRightGrp + doDnLeftGrp
        # 創建嘴角控制器
        if self.mouthCorner:
            self.cto.objList = self.mouthCorner
            self.cto.ctrlColor = 6
            self.cto.createF()
            self.mouthCorner = self.cto.newCtrlList
            ctrlMainGrp.extend(self.cto.newCtrlGrpList)
        # 創建次要控制器群組
        self.ctrlMainGrp = cmds.group(ctrlMainGrp, n='mouthZipperCtrl_grp#')
        cmds.xform(self.ctrlMainGrp, cp=True)
        # 創建主要控制器
        self.cto = ThCtrlToObject(
            objList=[self.centerRefLoc if self.centerRefLoc else self.ctrlMainGrp],
            ifUseObjName=False, name='mouth_main', ctrlStyle='hexagon',
            ctrlAxial=self.ctrlAxial, ifParent=False, ifCreateMainGrp=False, ctrlColor=13,
            ctrlMethod='constrain' if self.centerRefLoc else 'not')
        self.cto.createF()
        self.mainRotateCtrl = self.cto.newCtrlList[0]
        self.mainRotateCtrlGrp = self.cto.newCtrlGrpList[0]
        # 與子控制器建立 parent
        cmds.parent(self.ctrlMainGrp, self.mainRotateCtrl)
        # 創建下顎控制器
        self.cto = ThCtrlToObject(
            objList=[self.jaw], ifUseObjName=True, replaceStr=self.replaceStr, ctrlColor=13,
            ctrlStyle='triangle', ctrlAxial=self.ctrlAxial, ifParent=False,
            ifCreateMainGrp=False)
        self.cto.createF()
        self.jawCtrl = self.cto.newCtrlList[0]
        self.jawCtrlGrp = self.cto.newCtrlGrpList[0]
        # 創建主要群組
        self.sysGrp = cmds.group(
            [self.locMainGrp, self.mainRotateCtrlGrp, self.jawCtrlGrp],
            n='mouthZipperSystem_grp#')
        # 設定主要嘴唇控制排除臉頰控制器
        if self.precludeUpList and self.precludeDnList:
            grp = cmds.group(em=True, n='cheek_main_ctrl_grp#')
            cmds.parent(grp, self.mainRotateCtrlGrp)
            pUpCtrlGrp = \
                [n for i, n in enumerate(self.doCtrlListGrp) if i in self.precludeAllUpId]
            pDnCtrlGrp = \
                [n for i, n in enumerate(self.doCtrlListGrp) if i in self.precludeAllDnId]
            cmds.parent(pUpCtrlGrp + pDnCtrlGrp, grp)

    def _locGrpF(self):
        self.doUpLeft[0], upLeftLocGrp = ThDuplicateWithoutChildrenCon(
            thLocatorGrpF(self.doUpLeft[0])).createConLocF()
        self.doUpRight, upRightLocGrp = ThDuplicateWithoutChildrenCon(
            thLocatorGrpF(self.doUpRight)).createConLocF()
        self.doDnLeft[0], downLeftLocGrp = ThDuplicateWithoutChildrenCon(
            thLocatorGrpF(self.doDnLeft[0])).createConLocF()
        self.doDnRight, downRightLocGrp = ThDuplicateWithoutChildrenCon(
            thLocatorGrpF(self.doDnRight)).createConLocF()
        # 創建 grp
        locGrpList = upLeftLocGrp + upRightLocGrp + downLeftLocGrp + downRightLocGrp
        locMainGrp = cmds.group(locGrpList, n='mouthConZipperLocator_grp#')
        cmds.parent(locMainGrp, self.locMainGrp)
        cmds.hide(locMainGrp)
        # 設定排除
        if self.precludeUpList and self.precludeDnList:
            grp = cmds.group(em=True, n='cheek_main_loc_grp#')
            cmds.parent(grp, self.mainRotateCtrlGrp)
            cmds.hide(grp)
            pUpLocGrp = [n for i, n in enumerate(locGrpList) if i in self.precludeAllUpId]
            pDnLocGrp = [n for i, n in enumerate(locGrpList) if i in self.precludeAllDnId]
            cmds.parent(pUpLocGrp + pDnLocGrp, grp)

    def _rigF(self):
        # 控制中間物件
        if not cmds.listAttr(self.jawCtrl, m=True, st='up_down'):
            cmds.addAttr(self.jawCtrl, ln='up_down', at='double', min=0, max=1, dv=.5, k=True)
        cmds.connectAttr(self.jawCtrl + '.up_down', self.inJaw[0] + '.blendParent1')
        # 約束嘴角
        if self.mouthCorner:
            for corner in self.mouthCorner:
                cmds.parentConstraint([self.inJaw[0], corner], mo=True, w=1)
        # up left
        ThTwoObjCtrl(
            self.inJaw[0], self.inJaw[1],
            self.doUpLeft[0] + [self.doUpRight[-1]] if self.doUpLeft[1] else self.doUpLeft[0],
            self.jawCtrl, self.ctrlMode, self.doUpLeft[1], 'L_follow', 'L_offset')
        # up right
        ThTwoObjCtrl(
            self.inJaw[0], self.inJaw[1], self.doUpRight, self.jawCtrl, self.ctrlMode, False,
            'R_follow', 'R_offset')
        # down left
        ThTwoObjCtrl(
            self.inJaw[0], self.inJaw[2],
            self.doDnLeft[0] + [self.doDnRight[-1]] if self.doDnLeft[1] else self.doDnLeft[0],
            self.jawCtrl, self.ctrlMode, self.doDnLeft[1], 'L_follow', 'L_offset')
        # down left
        ThTwoObjCtrl(
            self.inJaw[0], self.inJaw[2], self.doDnRight, self.jawCtrl, self.ctrlMode, False,
            'R_follow', 'R_offset')
        # 設定排除
        if self.precludeUpList and self.precludeDnList:
            locList = self.doUpLeft[0] + self.doUpRight + self.doDnLeft[0] + self.doDnRight
            pUpLoc = [n for i, n in enumerate(locList) if i in self.precludeAllUpId]
            pDnLoc = [n for i, n in enumerate(locList) if i in self.precludeAllDnId]
            pAllLoc = pUpLoc + pDnLoc
            keyList = [f'{n}.{nn}' for n in pAllLoc for nn in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']]
            cmds.setDrivenKeyframe(
                keyList, cd='{}.v'.format(self.sysGrp), itt='linear', ott='linear')
            # add attr
            cmds.addAttr(self.jawCtrl, ln='cheek_weight', at='double', min=0, max=1, dv=1, k=True)
            for n in pAllLoc:
                cmds.connectAttr(
                    '{}.cheek_weight'.format(self.jawCtrl), '{}.blendParent1'.format(n))


class ThHair:
    def __init__(self, cv, name, solver=None, follicleMode='base', createMode='ik'):
        """create hair rig
        :type follicleMode: str
            'base' | 'tip' | 'both ends'
        """
        self.cv = cv
        self.name = name
        self.follicleMode = follicleMode
        self.createMode = createMode
        # add
        self.hair = None
        self.hairShape = None
        self.nucleus = None
        self.follicle = None
        self.follicleShape = None
        self.startCv = None
        self.startCvGrp = None
        self.dynCv = None
        self.dynCvShape = None
        self.dynCvGrp = None

    def appF(self):
        # 是否創建
        isApp = True
        #
        if isApp:
            # create hair system
            self._createF()
            # rename
            self._renameF()
            # 整理 outliner
            self._outlinerF()
            # rig ik spline
            self._rigIkF()
            # hide
            cmds.hide([self.startCvGrp, self.dynCvGrp])

    def _createF(self):
        """create hair system"""
        # 要創建為 hain 的 curve
        self.startCv = self.cv
        # 如果是 ik 模式就複製一條 cv
        if self.createMode == 'ik':
            self.startCv = cmds.duplicate(self.cv, rr=True, rc=True)[0]
        # 檢查 cv 是否為頂級物件
        if cmds.listRelatives(self.startCv, p=True):
            cmds.parent(self.startCv, w=True)
        # 創建 hair system
        cmds.select(self.startCv, r=True)
        stratTopNodes = cmds.ls(assemblies=True, long=False)
        mel.eval('makeCurvesDynamic 2 {"1","0","1","1","0"}')  # 創建後場景頂級物件
        endTopNodes = cmds.ls(assemblies=True, long=False)
        addObjList = set(endTopNodes) - set(stratTopNodes)
        #
        self.hair = [x for x in addObjList if thTypeF([x])[0] == 'hairSystem'][0]
        self.follicleGrp = [x for x in addObjList if 'Follicles' in x][0]
        self.curvesGrp = [x for x in addObjList if 'OutputCurves' in x][0]
        self.nucleus = [x for x in addObjList if 'nucleus' in x]

    def _renameF(self):
        """rename"""
        self.hair = cmds.rename(self.hair, f'{self.name}_hairSystem#')
        self.hairShape = cmds.listRelatives(self.hair, s=True)[0]
        #
        self.follicle = cmds.listRelatives(self.follicleGrp, c=True)[0]
        self.follicle = cmds.rename(self.follicle, f'{self.name}_follicle#')
        self.follicleShape = cmds.listRelatives(self.follicle, s=True)[0]
        #
        self.startCv = cmds.rename(self.startCv, f'{self.name}_hairCv#')
        self.startCvGrp = cmds.rename(self.follicleGrp, f'{self.name}_hairSystem1Follicles#')
        #
        self.dynCv = cmds.listRelatives(self.curvesGrp, c=True)[0]
        self.dynCv = cmds.rename(self.dynCv, f'{self.name}_hairDynCv#')
        self.dynCvShape = cmds.listRelatives(self.dynCv, s=True)[0]
        self.dynCvGrp = cmds.rename(self.curvesGrp, f'{self.name}_hairSystem1OutputCurves#')
        #
        if self.nucleus:
            self.nucleus = cmds.rename(self.nucleus[0], f'{self.name}_nucleus#')

    def _outlinerF(self):
        """整理 outliner"""
        if not cmds.objExists('dyn'):
            cmds.group(em=True, n='dyn')
        if not cmds.objExists(self.name + '_dyn_grp'):
            cmds.group(em=True, n=self.name + '_dyn_grp')
            cmds.parent(self.name + '_dyn_grp', 'dyn')
        cmds.parent(self.hair, self.name + '_dyn_grp')
        if self.nucleus:
            if not cmds.objExists(self.name + '_dyn_nucleus_grp'):
                cmds.group(em=True, n=self.name + '_dyn_nucleus_grp')
                cmds.parent(self.name + '_dyn_nucleus_grp', self.name + '_dyn_grp')
            cmds.parent(self.nucleus, self.name + '_dyn_nucleus_grp')
        cmds.parent(self.startCvGrp, self.name + '_dyn_grp')
        cmds.parent(self.dynCvGrp, self.name + '_dyn_grp')

    def _rigIkF(self):
        """rig ik spline"""
        # 設定 follicle
        folliclePointLock = {'base': 1, 'tip': 2, 'both ends': 3}
        cmds.setAttr(self.follicleShape + '.pointLock', folliclePointLock[self.follicleMode])
        # 力學曲線 blend to ik cv
        blend = cmds.blendShape(
            [self.dynCv, self.cv], n=self.name + '_hairSystem_blend_node#', frontOfChain=True)[0]
        cmds.setAttr(blend + '.w[0]', 1)
        # skin
        skinObjs = thFindSkinJointF([self.cv])
        skinObjs.append(self.startCv)
        cmds.skinCluster(skinObjs, n=self.name + '_hairSystem_skin_node#', mi=5, dr=4.0, tsb=True)
        # 設置 blend 開關
        skin = thFindSkinNodeF([self.cv])[0]
        cmds.expression(
            n=self.name + '_hairSystem_blend_EX#',
            s='{}.envelope = 1 - {}.envelope;'.format(blend, skin))
        # 設置 hairSystem 開關
        cmds.setAttr(self.hairShape + '.simulationMethod', 0)
        cmds.setAttr(skin + '.envelope', 1)
        cmds.setDrivenKeyframe(
            skin + '.envelope', cd=self.hairShape + '.simulationMethod', itt='linear',
            ott='linear')
        cmds.setAttr(self.hairShape + '.simulationMethod', 3)
        cmds.setAttr(skin + '.envelope', 0)
        cmds.setDrivenKeyframe(
            skin + '.envelope', cd=self.hairShape + '.simulationMethod', itt='linear',
            ott='linear')


class ThObjOffsetObjs:
    def __init__(self, list_, obj):
        """物件座標在物件列表上偏移
        :type list_: list
        :type obj: str
        """
        self.list_ = list_
        self.obj = obj
        # add
        self.conNode = None
        self.sys = None

    def appF(self):
        # 約束
        self._constrainF()
        # 控制器
        self._ctrlF()
        # key 批次啟動
        self._keyF()

    def _constrainF(self):
        """約束"""
        con = self.list_ + [self.obj]
        self.conNode = cmds.parentConstraint(con, weight=1)[0]

    def _ctrlF(self):
        """創建控制器"""
        self.sys = cmds.group(em=True, n='objOffsetSystem')
        cmds.addAttr(self.sys, ln='offset', at='double', min=0, max=10, dv=0, k=True)

    def _keyF(self):
        """key 批次啟動"""
        # 產生 key attr list
        keyList = []
        for i, n in enumerate(self.list_):
            keyList.append('{}.{}W{}'.format(self.conNode, n, i))
        # key
        set_ = 0
        add = 10.0 / (len(keyList) - 1)
        for i, n in enumerate(keyList):
            cmds.setAttr(self.sys + '.offset', set_)
            for nn in keyList:
                cmds.setAttr(nn, 0)
            cmds.setAttr(n, 1)
            cmds.setDrivenKeyframe(keyList, cd=self.sys + '.offset', itt='linear', ott='linear')
            #
            if i < len(keyList) - 1:
                set_ += add
                if set_ > 10:
                    set_ = 10

    def deleteF(self):
        cmds.delete(self.conNode)
        cmds.delete(self.sys)


class ThCreateFollowObjsJoint:
    def __init__(self, list_, quantity):
        """創建跟隨物件"""
        self.list_ = list_
        self.quantity = quantity
        # add
        self.joint = None
        self.newJoints = []

    def appF(self):
        # create joint
        cmds.select(cl=True)
        self.joint = cmds.joint()
        # create offset system
        ooo = ThObjOffsetObjs(self.list_, self.joint)
        ooo.appF()
        # create new joint
        set_ = 0
        add = 10.0 / (self.quantity - 1)
        for i in range(self.quantity):
            cmds.setAttr(ooo.sys + '.offset', set_)
            cmds.select(cl=True)
            joint = cmds.joint()
            ThAdsorptionObj([joint], self.joint, 'tr')
            self.newJoints.append(joint)
            #
            if i < self.quantity - 1:
                set_ += add
                if set_ > 10:
                    set_ = 10
        # freeze
        cmds.makeIdentity(self.newJoints, apply=True, t=True, r=True, s=True, n=False, pn=True)
        # delete
        ooo.deleteF()
        cmds.delete(self.joint)


class ThWheelRig:
    def __init__(self, meshList, name='wheel', axial='x', axisObjList=None, ifConAxisObjList=True):
        """輪子 RIG"""
        self.meshList = meshList
        self.name = name
        self.axial = axial
        self.axisObjList = axisObjList or []
        self.ifConAxisObjList = ifConAxisObjList
        # add
        self.mainGrp = None  # 主要的 grp
        self.axisList = []  # 軸心物件z
        self.ctrlList = []  # 控制器
        #
        if len(self.meshList) != len(self.axisObjList):
            self.axisObjList = self.meshList
        # 創建 grp
        if not cmds.objExists('def_wheel_main_grp'):
            cmds.group(em=True, n='def_wheel_main_grp')
        if not cmds.objExists('rig_wheel_main_grp'):
            cmds.group(em=True, n='rig_wheel_main_grp')
        self.mainGrp = cmds.group(em=True, n='{}_wheel_main_grp'.format(self.name))
        cmds.parent([self.mainGrp, 'def_wheel_main_grp'])
        cmds.hide(self.mainGrp)
        for i, mesh in enumerate(self.meshList):
            self.newName = '{}{}'.format(self.name, i + 1)
            # 輪子大小測量
            self._disF(mesh)
            # 創建控制器
            ctrlRus = self._ctrlF(self.axisObjList[i] if self.axisObjList else None)
            # ex
            self._exF()
            # 約束
            if self.ifConAxisObjList:
                cmds.parentConstraint([self.axis, self.axisObjList[i]], mo=True, weight=1)
        cmds.select(self.ctrlList, r=True)

    def _disF(self, mesh):
        """輪子大小測量"""
        # 測量輪子大小
        self.tfvmd = ThFindVtxMaxDis([mesh])
        # 創建 loc
        self.loc1 = cmds.spaceLocator(n='{}_wheel_loc1'.format(self.newName))[0]
        cmds.move(
            self.tfvmd.hexagon[2][0], self.tfvmd.hexagon[2][1], self.tfvmd.hexagon[2][2], self.loc1)
        self.loc2 = cmds.spaceLocator(n='{}_wheel_loc2'.format(self.newName))[0]
        cmds.move(
            self.tfvmd.hexagon[3][0], self.tfvmd.hexagon[3][1], self.tfvmd.hexagon[3][2], self.loc2)
        self.locGrp = cmds.group(em=True, n='{}_wheel_loc_grp'.format(self.newName))
        cmds.parent([self.loc1, self.loc2, self.locGrp])
        cmds.parent([self.locGrp, self.mainGrp])
        # 創建 distanceBetween
        self.dis = cmds.createNode('distanceBetween', n='{}_wheel_loc_dis'.format(self.newName))
        cmds.connectAttr(self.loc1 + '.t', self.dis + '.point1')
        cmds.connectAttr(self.loc2 + '.t', self.dis + '.point2')

    def _ctrlF(self, axisObj):
        """創建控制器"""
        # 創建中心物件
        self.axis = cmds.spaceLocator(n='{}_wheel_axis'.format(self.newName))[0]
        self.axisList.append(self.axis)
        if axisObj:
            ThAdsorptionObj([self.axis], axisObj, 'tr')
        else:
            cmds.move(self.tfvmd.center[0], self.tfvmd.center[1], self.tfvmd.center[2], self.axis)
        # 創建中心物件控制器
        thcto = ThCtrlToObject(
            [self.axis], name='{}_wheel'.format(self.newName), ctrlStyle='hexagon',
            ctrlAxial=self.axial, ctrlMethod='parent', ctrlColor=18, grpLayout=2,
            ifCreateMainGrp=False, ctrlSize=2)
        thcto.createF()
        self.ctrlList.append(thcto.newCtrlList[0])
        # 保存名稱
        self.ctrl = thcto.newCtrlList[0]
        ctrlGrpEnd = thcto.newCtrlGrpList[-1]
        # 添加屬性
        cmds.addAttr(self.ctrl, ln='auto', at='bool', k=True, dv=1)
        # constrain 輪子大小測量
        cmds.parentConstraint([self.ctrl, self.loc1], mo=True, skipRotate=['x', 'y', 'z'], weight=1)
        cmds.parentConstraint([self.ctrl, self.loc2], mo=True, skipRotate=['x', 'y', 'z'], weight=1)
        # p
        cmds.parent([ctrlGrpEnd, 'rig_wheel_main_grp'])

    def _exF(self):
        """expression"""
        app = {'x': 'z', 'z': 'x'}
        #
        moveLoc = cmds.spaceLocator(n='{}_wheel_move_loc'.format(self.newName))[0]
        moveLocGrp = cmds.group(moveLoc, n='{}_wheel_move_loc_grp'.format(self.newName))
        # constrain
        cmds.pointConstraint([self.ctrl, moveLoc], mo=True, weight=1)
        cmds.orientConstraint([self.ctrl, moveLocGrp], mo=True, weight=1)
        # add attt
        cmds.addAttr(self.ctrl, ln='anim', at='double', dv=0, k=True)
        # ex
        ex = '''
if ({ctrl}.auto == 1){{
    {axis}.rx = (({moveLoc}.t{axial} + {ctrlAttr}) * 360) / ({dis}.distance * 3.14159);
}} else {{
    {axis}.rx = ({ctrlAttr} * 360) / ({dis}.distance * 3.14159);
}}
'''
        ctrlAttr = '{}.anim'.format(self.ctrl)
        ex = ex.format(
            ctrl=self.ctrl, axis=self.axis, moveLoc=moveLoc, axial=app[self.axial],
            ctrlAttr=ctrlAttr, dis=self.dis)
        cmds.expression(n='{}_wheel_EX'.format(self.newName), s=ex)
        # p
        cmds.parent([moveLocGrp, self.mainGrp])


class ThFindVtxMaxDis:
    def __init__(self, list_):
        """判斷頂點最大最小距離"""
        self.list_ = list_
        # add
        self.xyzList = []
        self.vtxList = []
        self.hexagon = []  # 六角座標
        self.anise = []  # 八角座標
        self.center = []  # 中心座標
        # 分析列表
        if '.' in list_[0]:
            self.vtxList = list_
        else:
            for n in list_:
                # 頂點數量
                size = cmds.polyEvaluate(n, v=True)
                for i in range(size):
                    self.vtxList.append('{}.vtx[{}]'.format(n, i))
        # app
        # 讀取當前 vertex 座標
        for n in self.vtxList:
            self.xyzList.append(cmds.xform(n, q=True, ws=True, t=True))
        # 邊界
        xDir = sorted([i[0] for i in self.xyzList])
        yDir = sorted([i[1] for i in self.xyzList])
        zDir = sorted([i[2] for i in self.xyzList])
        # 邊界(xyz 大中小排序)
        xList = [xDir[0], ((xDir[0] - xDir[-1]) / 2) + xDir[-1], xDir[-1]]
        yList = [yDir[0], ((yDir[0] - yDir[-1]) / 2) + yDir[-1], yDir[-1]]
        zList = [zDir[0], ((zDir[0] - zDir[-1]) / 2) + zDir[-1], zDir[-1]]
        # 六角座標
        self.hexagon = [[xList[0], yList[1], zList[1]], [xList[2], yList[1], zList[1]],
            [xList[1], yList[0], zList[1]], [xList[1], yList[2], zList[1]],
            [xList[1], yList[1], zList[0]], [xList[1], yList[1], zList[2]]]
        # 八角座標
        self.anise = [[xList[0], yList[0], zList[2]], [xList[0], yList[0], zList[0]],
            [xList[0], yList[2], zList[2]], [xList[0], yList[2], zList[0]],
            [xList[2], yList[0], zList[2]], [xList[2], yList[0], zList[0]],
            [xList[2], yList[2], zList[2]], [xList[2], yList[2], zList[0]]]
        # 中心座標
        self.center = [xList[1], yList[1], zList[1]]

    def createF(self, mode='hexagon'):
        """
        :type mode: str
            'anise' | 'hexagon'
        """
        app = {'hexagon': self.hexagon, 'anise': self.anise}
        new = []
        for i in app[mode]:
            cmds.select(cl=True)
            new.append(cmds.joint(p=i))
        cmds.select(new, r=True)


class ThEditCvShape:
    def __init__(self, ctrl):
        """控制器移動, 旋轉, 縮放"""
        self.ctrl = ctrl
        # add
        self.cvList = []
        # app
        if '.' in ctrl[0]:
            set_ = set([n.split('.')[0] for n in ctrl])
            self.ctrl = list(set_)
        # find cv list
        for n in self.ctrl:
            shape = cmds.listRelatives(n, f=True, s=True)[0]
            # 回傳控制器 cv list
            cvSize = int(cmds.getAttr(shape + '.maxValue'))
            # 判斷 smooth
            cvDegree = int(cmds.getAttr(shape + '.degree'))
            # 判斷是否為閉合曲線
            open = cmds.getAttr(shape + '.form')
            # 如果是封閉曲線，頂點數量 -1
            if open:
                cvSize -= 1
            else:
                if cvDegree == 2:
                    cvSize += 1
                elif cvDegree == 3:
                    cvSize += 2
            self.cvList.append(
                '{}.cv[{}:{}]'.format(n, 0, cvSize))

    def moveF(self, axial, offset):
        """旋轉控制器造型.
        :type axial: str
            'x' | 'y' | 'z'
        :rotate offset: float
        """
        xData, yData, zData = 0, 0, 0
        if axial == 'x':
            xData, yData, zData = offset, 0, 0
        elif axial == 'y':
            xData, yData, zData = 0, offset, 0
        elif axial == 'z':
            xData, yData, zData = 0, 0, offset
        #
        cmds.move(xData, yData, zData, self.cvList, r=True, os=True, wd=True)

    def rotateF(self, rotate):
        """旋轉控制器造型.
        :rotate size: list
            [int, int, int]
        """
        cmds.rotate(rotate[0], rotate[1], rotate[2], self.cvList, r=True)

    def scaleF(self, size):
        """縮放控制器造型大小.
        :type size: float
        """
        cmds.scale(size, size, size, self.cvList, r=True)


class ThTwoObjCtrl:
    def __init__(
        self, obj1, obj2, objList, mainCtrl, mode, excludeEnd=False,
        addFollowName='follow', addOffsetName='offset', attrCtrl=None):
        """兩個物件約束批量物件並創建批次啟動控制器.
        :type obj2: str
        :type obj1: str
        :type objList: list
        :type mainCtrl: str
        :type mode: str ('connect', 'soft')
        :type excludeEnd: bool 是否排除列表最後一個物件
        :rtype: list
        """
        self.obj1 = obj1
        self.obj2 = obj2
        self.objList = objList
        self.mainCtrl = mainCtrl
        self.mode = mode
        self.excludeEnd = excludeEnd
        self.addFollowName = addFollowName
        self.addOffsetName = addOffsetName
        self.attrCtrl = attrCtrl
        # add
        self.constrainList = []  # save constrain name
        # app
        self.createF()

    def createF(self):
        # constrain
        conList = self.objList[:-1] if self.excludeEnd else self.objList
        for i, n in enumerate(conList):
            self.constrainList.append(
                cmds.parentConstraint([self.obj2, self.obj1, n], mo=True, w=1)[0])
        # add attr
        self.doAttrCtrl = self.attrCtrl if self.attrCtrl else self.mainCtrl
        if not cmds.listAttr(self.doAttrCtrl, m=True, st=self.addFollowName):
            cmds.addAttr(
                self.doAttrCtrl, ln=self.addFollowName, at='double', min=0, max=10, dv=0,
                k=True)
        if not cmds.listAttr(self.doAttrCtrl, m=True, st=self.addOffsetName):
            cmds.addAttr(
                self.doAttrCtrl, ln=self.addOffsetName, at='double', min=0, max=10, dv=0,
                k=True)
        # 控制模式
        appDict = {'connect': self._modeConnectF, 'soft': self._modeSoftF}
        appDict[self.mode]()
        cmds.select(self.doAttrCtrl)

    def _modeConnectF(self):
        """connect 控制模式"""
        # 創建控制器連接
        for n in self.constrainList:
            # constrain 第一個屬性 = 1 - constrain 第二個屬性
            thReverseConnectF([n], [n, self.obj1 + 'W1'], self.obj2 + 'W0')
        # 設置批量啟動
        thBatchEnableF(
            f'{self.doAttrCtrl}.{self.addFollowName}',
            f'{self.doAttrCtrl}.{self.addOffsetName}',
            self.constrainList,
            self.obj1 + 'W1',
            len(self.objList))

    def _modeSoftF(self):
        """soft 控制模式"""
        # 創建 DSL system
        dsl = ThDistanceSoftLocator(objs=self.objList, excludeEnd=self.excludeEnd)
        # 連接 constrain node
        for i, con in enumerate(self.constrainList):
            thReverseConnectF([con], [con, self.obj1 + 'W1'], self.obj2 + 'W0')
            cmds.connectAttr(f'{dsl.locatorList[i]}.ty', f'{con}.{self.obj1}W1')
        # 連接控制器
        cmds.connectAttr(
            f'{self.doAttrCtrl}.{self.addFollowName}', f'{dsl.softNode[0][1]}.follow')
        cmds.connectAttr(
            f'{self.doAttrCtrl}.{self.addOffsetName}', f'{dsl.softNode[0][1]}.offset1')
        cmds.connectAttr(
            f'{self.doAttrCtrl}.{self.addOffsetName}', f'{dsl.softNode[0][1]}.offset2')


class ThVtxLocator:
    """依據選擇物件創建 follow ctrl"""

    def __init__(
        self, objs=None, name='obj', ifVl=False, vlAim='y', vlSize=1, controlVlMode=None,
        controlObj=None, rotateObj=None, ctrlStyle=None, ctrlAxial='y', ctrlSize=1.0,
        ctrlMode='not', ctrlColor=13, ctrlGrpLayer=3, lockNormals=False, isScaleCluster=True):
        self.objs = objs
        self.name = name
        self.ifVl = ifVl
        self.vlAim = vlAim
        self.vlSize = vlSize
        self.controlVlMode = controlVlMode
        self.controlObj = controlObj
        self.rotateObj = rotateObj
        self.ctrlStyle = ctrlStyle
        self.ctrlAxial = ctrlAxial
        self.ctrlSize = ctrlSize
        self.ctrlMode = ctrlMode
        self.ctrlColor = ctrlColor
        self.ctrlGrpLayer = ctrlGrpLayer
        self.lockNormals = lockNormals
        self.isScaleCluster = isScaleCluster
        #
        self.vl = None  # 定位器名稱
        self.vlVtxList = []  # 使用的頂點名稱
        self.follicleList = []  # follicle 列表
        self.follicleListGrp = ''  # follicle grp
        self.newCtrlList = []  # 新控制器列表

    def _vlScaleClusterF(self, meshName, vertexList):
        """
        在模型指定頂點 ID 上創建 cluster
        :type meshName: str
        :type vertexList: list[list[str], ...]
        """
        clusterList = []
        # 獲取模型目前的變形器歷史，用於後續排序
        allDeformers = cmds.listHistory(meshName, pruneDagObjects=True, interestLevel=1) or []
        # 遍歷頂點 ID 列表
        for ids in vertexList:
            # 將整數 ID 轉換為完整的頂點路徑字串清單
            vtxPaths = [f"{meshName}.vtx[{i}]" for i in ids]
            # 創建 cluster 並取得其名稱 (cmds.cluster 回傳 [node, handle])
            res = cmds.cluster(vtxPaths, n=f"{meshName}_vlCluster")
            clusterNode = res[1]
            # 將生成的 cluster 加入結果清單
            clusterList.append(clusterNode)
            # 如果模型已有其他變形器，將新 cluster 移至最底層
            if allDeformers:
                # 使用 reorderDeformers 將其置於變形鏈的最前端 (靠近原始 Shape)
                cmds.reorderDeformers(allDeformers[-1], clusterNode, meshName)
            #
        return clusterList

    def doVlScaleClusterF(self, vl, follicleList):
        vlVtxSetsIdList = self._returnVeryexSetsIdListF(vl)
        clusterList = self._vlScaleClusterF(vl, vlVtxSetsIdList)
        scaleClusterGrp = cmds.group(clusterList, n=f'{vl}_scaleCluster_grp')
        cmds.parent(scaleClusterGrp, 'vl_grp')
        # 編輯軸心
        for f, c in zip(follicleList, clusterList):
            thEditPivotF([c], f)
        # scale
        cmds.addAttr(scaleClusterGrp, k=True, ln='scaleCluster', at='double', dv=100)
        for c in clusterList:
            for a in ['sx', 'sy', 'sz']:
                cmds.connectAttr(f'{scaleClusterGrp}.scaleCluster', f'{c}.{a}', f=True)

    def _ensureVlGroupF(self):
        """建立硬編碼的 def／vl_grp；已存在就重用（名稱是對外契約）。"""
        if not cmds.objExists('def'):
            cmds.group(em=True, n='def')
        if not cmds.objExists('vl_grp'):
            cmds.group(em=True, n='vl_grp')
            cmds.parent('vl_grp', 'def')

    def _createVlMeshF(self):
        """建立 vl 三角模型，回傳稍後要刪除的 polySmooth 節點。

        polySmooth 先把三角面撐開，最後幾個頂點的 UV 才對得到原始 vertex；
        取完 UV 後必須刪除，讓 vl 留在三角面狀態。
        """
        self._vlForSelF()
        smoothNode = cmds.polySmooth(self.vl)[0]
        smoothVtxSize = cmds.polyEvaluate(self.vl, v=True)
        self.vlVtxList = ['{}.vtx[{}]'.format(self.vl, i) for i in
                          range(smoothVtxSize - len(self.objs), smoothVtxSize)]
        return smoothNode

    def _createFolliclesF(self):
        """依 vlVtxList 建立 follicle；輸入不是 vertex 時直接沿用輸入物件。"""
        if '.' not in self.vlVtxList[0]:
            self.follicleList = self.vlVtxList
            return
        vf = ThVertexFollicle(self.vlVtxList, self.name, self.rotateObj)
        self.follicleList = vf.applyF()
        self.follicleListGrp = vf.mainGrp

    def createVlAndFollicleF(self):
        if not self.objs:
            return
        # 是否創建 vl
        smoothNode = None
        if self.ifVl:
            smoothNode = self._createVlMeshF()
        else:
            # 作用頂點名稱等於選擇頂點名稱
            self.vlVtxList = self.objs
        # 如果作用物件是 vtx 就創建 follicle
        self._createFolliclesF()
        # 創建控制器 模式
        if self.ctrlMode == 'ctrl' or self.ctrlMode == 'ctrl follow':
            self._ctrlModeF()
            cmds.select(self.newCtrlList, r=True)
        #
        if smoothNode:
            cmds.delete(smoothNode)
            # 是否受控制
            self._controlVtxF()
            cmds.select(self.follicleList, r=True)
        # 創建 scale cluster（ifVl=False 時沒有 vl 可 cluster，跳過）
        if self.isScaleCluster and self.vl:
            self.doVlScaleClusterF(self.vl, self.follicleList)

    def createVlF(self):
        """創建定位用 polygons 三角形定位器"""
        # 創建三角平面
        poly = cmds.polyCreateFacet(
            ch=False, tx=1, s=1, n=self.name + '_vl#',
            p=[[0, 0.037021, 0.111063], [0, 0.037021, -0.111063], [0, -0.074042, 0]])[0]
        # 拆解 UV
        cmds.polyProjection(poly, ch=False, type='Planar', ibd=True, kir=True, md='y')
        # 選轉
        polyVtx = f'{poly}.vtx[0:2]'
        if self.vlAim == 'x':
            cmds.rotate(90, -90, 0, polyVtx, r=True)
        elif self.vlAim == 'z':
            cmds.rotate(90, 0, 0, polyVtx, r=True)
        # scale
        if self.vlSize != 1:
            cmds.scale(self.vlSize, self.vlSize, self.vlSize, polyVtx, r=True)
        # 是否鎖定法線
        if self.lockNormals:
            cmds.polyNormalPerVertex(poly, fn=True)
        #
        return poly

    def testCreateVlF(self):
        vlSysName = 'thTestVlScale'
        #
        if cmds.objExists(vlSysName):
            sData = cmds.getAttr(f'{vlSysName}.sx')
            cmds.delete(vlSysName)
            return sData
        else:
            selectList = cmds.ls(sl=True)
            #
            vl = self.createVlF()
            vlSysName = cmds.rename(vl, vlSysName)
            #
            if selectList:
                ThAdsorptionObj([vlSysName], selectList[0], 'tr')

    def _vlForSelF(self):
        """依據物件創建 vl"""
        # 創建 group
        self._ensureVlGroupF()
        # 判斷物件類型用於選擇對位功能
        adsorptionType = None
        if '.' in self.objs[0]:
            adsorptionType = 'vertex'
        else:
            adsorptionType = 'tr'
        #
        vlList = []
        for n in self.objs:
            # 創建
            vl = self.createVlF()
            vlList.append(vl)
            # 對位
            ThAdsorptionObj([vl], n, adsorptionType)
        # 如果 vtx locator 數量 > 1 才執行模型合併
        if len(self.objs) > 1:
            # 合併模型
            self.vl = cmds.polyUnite(vlList, ch=False, mergeUVSets=1)
            # 重命名
            self.vl = cmds.rename(self.vl, self.name + '_vl#')
            # 排佈 UV
            cmds.polyMultiLayoutUV(
                self.vl, lm=1, sc=1, rbf=1, fr=1, ps=1, l=2, psc=0, su=1, sv=1, ou=0, ov=0)
            if self.lockNormals:
                cmds.polyNormalPerVertex(self.vl, fn=True)
        else:
            self.vl = vl
        #
        cmds.parent(self.vl, 'vl_grp')

    def _returnVeryexSetsIdListF(self, vl):
        """
        回傳頂點集 id 列表
        :type vl: str
        """
        vertexSize = cmds.polyEvaluate(vl, v=True)
        # 保存分組
        vlVtxSetsIdList = []
        list_ = []
        for i in range(vertexSize):
            list_.append(i)
            if len(list_) == 3:
                vlVtxSetsIdList.append(list_)
                list_ = []
        #
        return vlVtxSetsIdList

    def _returnVeryexSetsListF(self, vl):
        """
        回傳頂點集列表
        :type vl: str
        """
        vertexSize = cmds.polyEvaluate(vl, v=True)
        # 保存分組
        vlVtxSetsList = []
        list_ = []
        for i in range(vertexSize):
            list_.append('{}.vtx[{}]'.format(vl, i))
            if len(list_) == 3:
                vlVtxSetsList.append(list_)
                list_ = []
        #
        return vlVtxSetsList

    def _returnVeryexListF(self, vl):
        """
        回傳頂點列表
        :type vl: str
        """
        vertexSize = cmds.polyEvaluate(vl, v=True)
        # 保存作用頂點
        list_ = []
        for i in range(2, vertexSize, 3):
            list_.append('{}.vtx[{}]'.format(vl, i))
        #
        return list_

    def _controlVtxF(self):
        """控制 vtx locator"""
        if not self.controlObj:
            return
        if self.controlVlMode == 'skin':
            # skin
            thObjForObjSkinF(self.controlObj, self.vl)
            # copy weight
            cmds.copySkinWeights(
                self.controlObj, self.vl, nm=True, sa='closestPoint', ia='closestJoint')
            # 統一權重
            self.uniteWightF([self.vl])
        elif self.controlVlMode == 'wrap':
            cmds.select([self.vl, self.controlObj], r=True)
            mel.eval('doWrapArgList "7" {"1","0","1","2","0","1","0"}')
        elif self.controlVlMode == 'proximityWrap':
            thCreateProximityWrapF([self.controlObj], [self.vl])

    def uniteWightF(self, vlList):
        """統一權重.
        :type vl: str
        """
        # 取得作用頂點集名稱
        for vl in vlList:
            vlVtxSetsList = self._returnVeryexSetsListF(vl)
            for n in vlVtxSetsList:
                cmds.select(n[2], r=True)
                mel.eval('artAttrSkinWeightCopy')
                cmds.GrowPolygonSelectionRegion()
                mel.eval('artAttrSkinWeightPaste')
        cmds.select(cl=True)

    def _ctrlModeF(self):
        """創建控制器 模式"""
        locatorList = self.follicleList if '.' in self.objs[0] else self.objs
        cto = ThCtrlToObject(
            objList=locatorList, name=self.name + '_follow', ctrlStyle=self.ctrlStyle,
            ctrlAxial=self.ctrlAxial, ctrlMethod='not', lockHideAttr=[0, 0, 0, 1],
            ctrlSize=self.ctrlSize, ctrlColor=self.ctrlColor, grpLayout=self.ctrlGrpLayer,
            ifCreateMainGrp=True)
        cto.createF()
        self.newCtrlList = cto.newCtrlList
        # 獲取要約束的物件
        conObjList = \
            self.newCtrlList if self.ctrlGrpLayer == 0 else [n[0] for n in cto.grpLayoutList]
        self._constrainCtrlsF(conObjList)
        if self.ctrlMode == 'ctrl follow':
            for i, follicle in enumerate(self.follicleList):
                md = cmds.createNode('multiplyDivide', n=self.name + '_follow_MD#')
                cmds.connectAttr(self.newCtrlList[i] + '.t', md + '.input1')
                cmds.setAttr(md + '.input2', -1, -1, -1)
                cmds.connectAttr(md + '.output', cto.grpLayoutList[i][2] + '.t')

    def _constrainCtrlsF(self, ctrlList):
        """把每個 follicle 約束到對應的控制器（維持平移／旋轉跟隨）。"""
        for i, follicle in enumerate(self.follicleList):
            cmds.parentConstraint([follicle, ctrlList[i]], mo=True, weight=1)

    def resetUvPosF(self, follicleList, vl):
        vertexList = self._returnVeryexListF(vl)
        uvPosList = thGetPolyUvPosF(vertexList)[1]
        if len(vertexList) != len(follicleList):
            cmds.warning(
                tr('rig.core_rig.th_vtx_locator.program_not_executed_the_number_of_vertices_and'))
            return
        for i, follicle in enumerate(follicleList):
            follicleShape = cmds.listRelatives(follicle, f=True, s=True)[0]
            cmds.setAttr(follicleShape + '.parameterU', uvPosList[i][0])
            cmds.setAttr(follicleShape + '.parameterV', uvPosList[i][1])
