# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_4.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox
from .toolboxes_1 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_2 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_3 import *  # noqa: F401,F403  # 前一段的基底類別

class ThUiToolBoxIkElasticity(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='ik spline', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/4hpMlazvdVs')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('骨骼鍊:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.jointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.jointList)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('導入骨骼鍊'))
        button.clicked.connect(self.inpJointsF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel('curve:*')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.curve = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.curve)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(ThLanguage.tr('創建 curve'))
        button.clicked.connect(self.createCurveF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('編輯 curve'))
        button.clicked.connect(cmds.RebuildCurveOptions)
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('主要控制器:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainCtrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mainCtrl)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器大小:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlSize = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlSize)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器數量:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlQuantity = ThUiSpinBox(value_=3)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlQuantity)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器顏色:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.ctrlColor = ThUiSpinBox(value_=4)
        layout3.addWidget(self.ctrlColor, 40)
        #
        self.ctrlColorButton = ThUiAppPushButton(ThLanguage.tr('顏色選擇器'))
        layout3.addWidget(self.ctrlColorButton, 60)
        #
        fIndex += 1
        self.colorWidget = ThUiCtrlColor()
        self.colorWidget.colorIndex.connect(self.ctrlColor.setValue)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.colorWidget)
        self.ctrlColorButton.clicked.connect(self.setCtrlColorButtonF)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifJointLenIsCtrl = QtWidgets.QCheckBox(ThLanguage.tr('控制器數量等於骨骼數量'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifJointLenIsCtrl)
        #
        fIndex += 1
        self.ifConObjs = QtWidgets.QCheckBox('constrain objects')
        self.ifConObjs.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifConObjs)
        #
        fIndex += 1
        self.ifTwistAttr = QtWidgets.QCheckBox('use twist attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifTwistAttr)
        #
        fIndex += 1
        self.ifTwistCtrl = QtWidgets.QCheckBox('create twist ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifTwistCtrl)
        #
        fIndex += 1
        self.ifElasticity = QtWidgets.QCheckBox('create elasticity')
        self.ifElasticity.stateChanged.connect(self.setIfElasticityF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifElasticity)
        #
        fIndex += 1
        self.ifScale = QtWidgets.QCheckBox('create scale')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifScale)
        #
        fIndex += 1
        self.ifIkFk = QtWidgets.QCheckBox('create IK/ FK')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifIkFk)
        #
        fIndex += 1
        self.ifParent = QtWidgets.QCheckBox('parent')
        self.ifParent.setChecked(True)
        self.ifParent.stateChanged.connect(self.setIfParentF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifParent)
        #
        fIndex += 1
        self.ifParentCtrl = QtWidgets.QCheckBox('parent + ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifParentCtrl)
        #
        fIndex += 1
        self.ifHair = QtWidgets.QCheckBox('hair system')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifHair)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        self.setIfElasticityF()
        self.setIfParentF()
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 編輯當前創建內容 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('選擇:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(ThLanguage.tr('骨骼鍊'))
        button.clicked.connect(lambda: cmds.select(self.ike.joints, r=True))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('控制器'))
        button.clicked.connect(lambda: cmds.select(self.ike.ikCtrl, r=True))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('轉換為頂點'))
        button.clicked.connect(lambda: mel.eval('selectCurveCV("all")'))
        layout3.addWidget(button)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('ik joint')
        button.clicked.connect(lambda: cmds.select(self.ike.ikJoint, r=True))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('ik node')
        button.clicked.connect(lambda: cmds.select(self.ike.ikHandle[0], r=True))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('ik curve')
        button.clicked.connect(lambda: cmds.select(self.ike.curve, r=True))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('parent:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.bakeIfParent = QtWidgets.QCheckBox('create ctrl')
        layout3.addWidget(self.bakeIfParent)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.parentCtrlF)
        layout3.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 創建於選擇骨骼列表 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        label = ThUiLabelAnnotation(
            ThLanguage.tr(
                '* 本功能依據以上設定\n但排除"骨骼鍊"、"curve"屬性'))
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('限制層級數:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.layerLen = ThUiSpinBox(value_=0)
        layout3.addWidget(self.layerLen, 30)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇根骨骼列表執行'))
        button.clicked.connect(self.selectHierarchyF)
        layout3.addWidget(button, 70)
        #
        grpBox = QtWidgets.QGroupBox('{ Hair system }')
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel('ik curve:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.hairCurve = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.hairCurve)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyHairF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def selectHierarchyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        for j in selectList:
            # find child
            childList = cmds.listRelatives(j, ad=True)
            childList.append(j)
            childList.reverse()
            #
            layerLen = self.layerLen.value()
            doChildList = childList
            if layerLen > 1:
                doChildList = childList[:layerLen]
            # create ctrl
            self.applyF(doChildList, False, False)

    @thDoUndoF
    @thGetSysMessageF
    def applyHairF(self):
        hair = ThHair(
            cv=self.hairCurve.getDataF(), name=self.addLabel.text())
        hair.appF()

    @thDoUndoF
    @thGetSysMessageF
    def parentCtrlF(self):
        self.ike.ctrlParentF()

    def _ikParamsF(self):
        """收集面板設定成 ThIKElasticity 參數（不含 joints 與 curve）。"""
        return dict(
            name=self.addLabel.text(), mainCtrl=self.mainCtrl.getDataF(),
            size=self.ctrlSize.value(), ctrlQuantity=self.ctrlQuantity.value(),
            color=self.ctrlColor.value(), useTwistAttr=self.ifTwistAttr.isChecked(),
            createTwistCtrl=self.ifTwistCtrl.isChecked(),
            createElasticity=self.ifElasticity.isChecked(),
            createFkIk=self.ifIkFk.isChecked(), createScale=self.ifScale.isChecked(),
            constrainObjects=self.ifConObjs.isChecked(),
            parentCtrl=self.ifParent.isChecked(),
            parentCtrlOther=self.ifParentCtrl.isChecked(),
            hairSystem=self.ifHair.isChecked(),
            jointLenIsCtrl=self.ifJointLenIsCtrl.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self, list_=None, ifCurve=True, ifSetHairCurve=True):
        list_ = list_ if list_ else self.jointList.getDataF()
        curve = self.curve.getDataF() if ifCurve else None
        self.ike = ThIKElasticity(joints=list_, curve=curve, **self._ikParamsF())
        self.ike.createF()
        if ifSetHairCurve:
            # input ik curve name to ui
            self.hairCurve.setDataF(self.ike.curve)

    @thDoUndoF
    @thGetSysMessageF
    def createCurveF(self):
        curve = thObjectCurveF(self.jointList.getDataF())
        self.curve.setDataF(curve)

    def inpJointsF(self):
        cmds.select(hierarchy=True)
        self.jointList.setDataF(cmds.ls(sl=True))

    def setIfParentF(self):
        ifParent = self.ifParent.isChecked()
        if not ifParent:
            self.ifParentCtrl.setChecked(False)
            self.ifParentCtrl.setEnabled(False)
        else:
            self.ifParentCtrl.setEnabled(True)

    def setIfElasticityF(self):
        ifElasticity = self.ifElasticity.isChecked()
        if not ifElasticity:
            self.ifScale.setChecked(False)
            self.ifScale.setEnabled(False)
        else:
            self.ifScale.setEnabled(True)

    def setCtrlColorButtonF(self):
        self.colorWidget.setHidden(not self.colorWidget.isHidden())


class ThUiToolBoxDefSoft(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='soft ctrl', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/hJv3KUlC5iE')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('定位器:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.locator = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.locator)
        #
        fIndex += 1
        self.ifCtrl = QtWidgets.QCheckBox(ThLanguage.tr('創建控制器'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifCtrl)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThDefSoftCtrl(
            cmds.ls(sl=True), self.locator.getDataF(), self.addLabel.text(), self.ifCtrl.isChecked())


class ThUiToolBoxAimCtrl(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('目標控制器'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/x1thU-Woi2A')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('軸向:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.axial = ThUiRadioButtonBox(
            [n[0] for n in self.axialList], 2, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('目標物距離:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.offset = ThUiDoubleSpinBox(value_=5)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.offset)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器大小:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlSize = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlSize)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('父物件:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.father = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.father)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇中心物件執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 合併目標控制器 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addMainLabel = QtWidgets.QLineEdit()
        self.addMainLabel.setText('object_main')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addMainLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('父物件:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainFather = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mainFather)
        self.father.inputButton.clicked.connect(self.mainFather.setDataF)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇控制器執行'))
        button.clicked.connect(self.applyMainF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyMainF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        self.ac.combineCtrlF(
            selectList, self.addMainLabel.text(), self.mainFather.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        self.ac = ThAimCtrl(
            locator=selectList[0], father=self.father.getDataF(), name=self.addLabel.text(),
            ctrlAim=self.axialList[self.axial.isCheckedIdF()][1], ctrlOffset=self.offset.value(),
            ctrlSize=self.ctrlSize.value())
        self.ac.createF()


class ThUiToolBoxSequentialStartDual(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('序列控制器: "雙"'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/mEUgq_7qH1s')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('雙物件控制序列(constrain)'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.toInpList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toInpList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器一:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.toCtrl1 = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toCtrl1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器二:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.toCtrl2 = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toCtrl2)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('交換列表位置'))
        button.clicked.connect(self.toExchangeListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('屬性控制器:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.toCombineCtrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toCombineCtrl)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制模式:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.toCtrlModeList = [['soft', 'soft'], ['connect', 'connect']]
        self.toCtrlMode = ThUiRadioButtonBox([n[0] for n in self.toCtrlModeList], 1, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toCtrlMode)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.toApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('雙列表控制序列(constrain)'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlInpList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlInpList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器列表一:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlOutList1 = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlOutList1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器列表二:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlOutList2 = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlOutList2)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('交換列表位置'))
        button.clicked.connect(self.tlExchangeListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('屬性控制器:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlCombineCtrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlCombineCtrl)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('效果:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlCtrlModeList = [[ThLanguage.tr('拉鍊'), 'zipper'],
            [ThLanguage.tr('氣泡'), 'pipe']]
        self.tlCtrlMode = ThUiRadioButtonBox([n[0] for n in self.tlCtrlModeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlCtrlMode)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制模式:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tlConModeList = [['soft', 'soft'], ['key', 'key']]
        self.tlConMode = ThUiRadioButtonBox([n[0] for n in self.tlConModeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tlConMode)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.tlApplyF)
        layout1.addWidget(button)

    def tlExchangeListF(self):
        list1 = self.tlOutList1.getDataF()
        list2 = self.tlOutList2.getDataF()
        self.tlOutList1.setDataF(list2)
        self.tlOutList2.setDataF(list1)

    def toExchangeListF(self):
        list1 = self.toCtrl1.getDataF()
        list2 = self.toCtrl2.getDataF()
        self.toCtrl1.setDataF(list2)
        self.toCtrl2.setDataF(list1)

    @thDoUndoF
    @thGetSysMessageF
    def toApplyF(self):
        ThTwoObjCtrl(
            obj1=self.toCtrl1.getDataF(), obj2=self.toCtrl2.getDataF(),
            objList=self.toInpList.getDataF(), mainCtrl=self.toCtrl1.getDataF(),
            mode=self.toCtrlModeList[self.toCtrlMode.isCheckedIdF()][1],
            attrCtrl=self.toCombineCtrl.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def tlApplyF(self):
        ThTwoListSequential(
            self.tlInpList.getDataF(), self.tlOutList1.getDataF(), self.tlOutList2.getDataF(),
            self.tlCombineCtrl.getDataF(), self.tlCtrlModeList[self.tlCtrlMode.isCheckedIdF()][1],
            self.tlConModeList[self.tlConMode.isCheckedIdF()][1])


class ThUiToolBoxSequentialStartSingle(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('序列控制器: "單"'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/LDX_yKDZQwY')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('單屬性控制序列(connect/ key)'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器與屬性:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aCtrlAttr = ThUiLineBoxObjAttr()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aCtrlAttr)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aInpAttr = ThUiLineBoxAttr(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aInpAttr)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制模式:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aConModeList = [['connect', 'node'], ['key', 'key']]
        self.aConMode = ThUiRadioButtonBox(
            [n[0] for n in self.aConModeList], 0, 'H')
        self.aConMode.bg.buttonClicked.connect(self.setAConModeF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aConMode)
        #
        self.aConnWidget = ThUiFrameGrp()
        layout1.addWidget(self.aConnWidget)
        #
        layout1_1 = QtWidgets.QVBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.aConnWidget.setLayout(layout1_1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(0, 0, 0, 0)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('權重屬性:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aConnOffsetAttr = ThUiLineBoxObjAttr()
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.aConnOffsetAttr)
        #
        self.aKeyWidget = ThUiFrameGrp()
        layout1.addWidget(self.aKeyWidget)
        #
        layout1_1 = QtWidgets.QHBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.aKeyWidget.setLayout(layout1_1)
        #
        self.aKeyOn = QtWidgets.QCheckBox(ThLanguage.tr('順序開啟'))
        self.aKeyOn.setChecked(True)
        layout1_1.addWidget(self.aKeyOn)
        #
        line = ThUiSeparationLine('V')
        layout1_1.addWidget(line)
        #
        self.aKeyReverse = QtWidgets.QCheckBox(ThLanguage.tr('反轉列表'))
        layout1_1.addWidget(self.aKeyReverse)
        #
        line = ThUiSeparationLine('V')
        layout1_1.addWidget(line)
        #
        self.aKeyClamp10 = QtWidgets.QCheckBox(ThLanguage.tr('clamp 10'))
        self.aKeyClamp10.setChecked(False)
        layout1_1.addWidget(self.aKeyClamp10)
        self.setAConModeF()
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.aApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('單屬性控制序列(deform)'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.softAddLabel = QtWidgets.QLineEdit()
        self.softAddLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.softAddLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.softInpAttr = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.softInpAttr)
        #
        fIndex += 1
        self.softIfSoft = QtWidgets.QCheckBox('create soft')
        self.softIfSoft.setChecked(True)
        self.softIfSoft.stateChanged.connect(self.setSoftWidgetF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.softIfSoft)
        #
        self.softWidget = ThUiFrameGrp()
        layout1.addWidget(self.softWidget)
        #
        layout1_1 = QtWidgets.QHBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.softWidget.setLayout(layout1_1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(0, 0, 0, 0)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('效果:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.softConModeList = [[ThLanguage.tr('拉鍊'), 'zipper'],
            [ThLanguage.tr('氣泡'), 'pipe']]
        self.softConMode = ThUiRadioButtonBox(
            [n[0] for n in self.softConModeList], 0, 'H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.softConMode)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器數量:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.softQuantity = ThUiSpinBox(value_=1)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.softQuantity)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('初始值:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.softDefault = ThUiSpinBox(value_=1)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.softDefault)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.softApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def softApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThDistanceSoftLocator(
            objs=selectList, name=self.softAddLabel.text(), createSoft=self.softIfSoft.isChecked(),
            quantitySoft=self.softQuantity.value(),
            modeSoft=self.softConModeList[self.softConMode.isCheckedIdF()][1],
            default=self.softDefault.value(), connAttr=self.softInpAttr.getDataF(), excludeEnd=False)

    def setSoftWidgetF(self):
        self.softWidget.setHidden(not self.softIfSoft.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def aApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        mode = self.aConModeList[self.aConMode.isCheckedIdF()][1]
        if mode == 'node':
            thBatchEnableF(
                objFollow=self.aCtrlAttr.getDataF(), objOffset=self.aConnOffsetAttr.getDataF(),
                objList=selectList, conAttr=self.aInpAttr.getDataF())
        else:
            thBatchOffsetF(
                objList=selectList, conAttr=self.aInpAttr.getDataF(),
                objFollow=self.aCtrlAttr.getDataF(), onOff=self.aKeyOn.isChecked(),
                reverse=self.aKeyReverse.isChecked(),
                offsetForLen=self.aKeyClamp10.isChecked())
        cmds.select(cl=True)

    def setAConModeF(self):
        mode = self.aConModeList[self.aConMode.isCheckedIdF()][1]
        hidden = True if mode == 'node' else False
        self.aConnWidget.setHidden(not hidden)
        self.aKeyWidget.setHidden(hidden)


class ThUiToolBoxMouthRig(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('拉鍊嘴型'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/2a1jCB-FH1M')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        helpText = ThLanguage.tr(
            '* "嘴角" 是處於中間部位，若無則不用讀入UI\n* 讀入順序是從嘴角選到中間部位\n(若左右公用一個中間，則重複讀入)\n(確保左右數量一致)')
        label = ThUiLabelAnnotation(helpText)
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('左/ 右標籤:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.labelL = QtWidgets.QLineEdit('L_')
        layout3.addWidget(self.labelL)
        #
        self.labelR = QtWidgets.QLineEdit('R_')
        layout3.addWidget(self.labelR)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('左上:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.upLeft = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.upLeft)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('右上:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.upRight = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.upRight)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('左下:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.dnLeft = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.dnLeft)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('右下:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.dnRight = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.dnRight)
        #
        self.upLeft.inputButton.clicked.connect(
            lambda: self._reLRF(self.upLeft, self.upRight, [self.labelL, self.labelR]))
        self.upRight.inputButton.clicked.connect(
            lambda: self._reLRF(self.upRight, self.upLeft, [self.labelR, self.labelL]))
        self.dnLeft.inputButton.clicked.connect(
            lambda: self._reLRF(self.dnLeft, self.dnRight, [self.labelL, self.labelR]))
        self.dnRight.inputButton.clicked.connect(
            lambda: self._reLRF(self.dnRight, self.dnLeft, [self.labelR, self.labelL]))
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        helpText = ThLanguage.tr('* 包含左右')
        label = ThUiLabelAnnotation(helpText)
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('嘴角:*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.corner = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.corner)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('臉頰(上):*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.precludeUpList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.precludeUpList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('臉頰(下):*'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.precludeDnList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.precludeDnList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('下顎:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.jaw = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.jaw)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('下顎父層級:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.head = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.head)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制模式:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.conModeList = [['connect', 'connect'], ['soft', 'soft']]
        self.conMode = ThUiRadioButtonBox([n[0] for n in self.conModeList], 1, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.conMode)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifLocator = QtWidgets.QCheckBox(ThLanguage.tr('創建於父層級'))
        self.ifLocator.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifLocator)
        #
        fIndex += 1
        self.ifCtrl = QtWidgets.QCheckBox(ThLanguage.tr('創建控制器'))
        self.ifCtrl.setChecked(True)
        self.ifCtrl.stateChanged.connect(self.setIfCtrlWidgetF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifCtrl)
        #
        self.ifCtrlWidget1 = ThUiFrameGrp()
        layout1.addWidget(self.ifCtrlWidget1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.ifCtrlWidget1.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrl = ThUiLineBox(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.ctrl)
        #
        self.ifCtrlWidget = ThUiFrameGrp()
        layout1.addWidget(self.ifCtrlWidget)
        self.setIfCtrlWidgetF()
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.ifCtrlWidget.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('替換字符:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.reJoint = QtWidgets.QLineEdit()
        self.reJoint.setText('_joint')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.reJoint)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('嘴唇軸心:*'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.centerRefLoc = ThUiLineBox(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.centerRefLoc)
        #
        fIndex_1 += 1
        helpText = ThLanguage.tr('* 導入左至右序列定位器')
        label = ThUiLabelAnnotation(helpText)
        self.topBotton.addHelpTextF(label)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('群組定位器1:*'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainRotateCtrlList1 = ThUiLineBoxList(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.mainRotateCtrlList1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('群組定位器2(上排):*'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainRotateCtrlList21 = ThUiLineBoxList(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.mainRotateCtrlList21)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('群組定位器2(下排):*'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainRotateCtrlList22 = ThUiLineBoxList(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.mainRotateCtrlList22)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    def _reLRF(self, inp_, out_, reLR):
        outData = out_.getDataF()
        if outData:
            return
        inpData = inp_.getDataF()
        newData = []
        for n in inpData:
            new = n.replace(reLR[0].text(), reLR[1].text())
            if cmds.objExists(new):
                newData.append(new)
        out_.setDataF(newData)

    def setIfCtrlWidgetF(self):
        self.ifCtrlWidget.setHidden(not self.ifCtrl.isChecked())
        self.ifCtrlWidget1.setHidden(self.ifCtrl.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        checkList1 = self.upLeft.getDataF() + self.upRight.getDataF() + self.dnLeft.getDataF() + self.dnRight.getDataF()
        checkList2 = self.precludeUpList.getDataF() + self.precludeDnList.getDataF()
        for n in checkList2:
            if not n in checkList1:
                cmds.warning(
                    ThLanguage.tr(
                        '臉頰(上, 下)物件不存在於定義(左上, 左下...)列表中'))
                return
        #
        rm = ThRigMouth(
            upLeft=self.upLeft.getDataF(),
            upRight=self.upRight.getDataF(),
            downLeft=self.dnLeft.getDataF(),
            downRight=self.dnRight.getDataF(),
            head=self.head.getDataF(),
            jaw=self.jaw.getDataF(),
            jawCtrl=self.ctrl.getDataF(),
            ctrlMode=self.conModeList[self.conMode.isCheckedIdF()][1],
            mouthCorner=self.corner.getDataF(),
            isGrp=self.ifLocator.isChecked(),
            isCtrl=self.ifCtrl.isChecked(),
            ctrlStyle='hexagon',
            ctrlAxial='z',
            centerRefLoc=self.centerRefLoc.getDataF(),
            replaceStr=self.reJoint.text(),
            combineCtrlLocList1=self.mainRotateCtrlList1.getDataF(),
            combineCtrlLocList2_1=self.mainRotateCtrlList21.getDataF(),
            combineCtrlLocList2_2=self.mainRotateCtrlList22.getDataF(),
            precludeUpList=self.precludeUpList.getDataF(),
            precludeDnList=self.precludeDnList.getDataF())


class ThUiToolBoxFaceRig(ThUiToolBox):
    data = None

    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('創建表情控制器'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step1: import joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('joint style:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.jointStyle = ThUiComboBox()
        self.jointStyleList = [
            ['mouth joint = 6', 'faceJoint_mj6'],
            ['mouth joint = 5', 'faceJoint_mj5']]
        for label in self.jointStyleList:
            self.jointStyle.addItem(label[0])
        self.jointStyle.setInputMaxWidthF()
        layout3.addWidget(self.jointStyle, 70)
        #
        button = ThUiAppPushButton('import')
        button.clicked.connect(self.importJointF)
        layout3.addWidget(button, 30)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step2: modify bone position')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('mirror:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('L -> R')
        button.clicked.connect(lambda: self.mirrorJointF(('L_', 'R_')))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('R -> L')
        button.clicked.connect(lambda: self.mirrorJointF(('R_', 'L_')))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('delete:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('R')
        button.clicked.connect(lambda: self.deleteF(('R_', 'L_')))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('L')
        button.clicked.connect(lambda: self.deleteF(('L_', 'R_')))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('select:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.selectJoint = ThUiComboBox()
        layout3.addWidget(self.selectJoint, 50)
        #
        button = ThUiAppPushButton('apply')
        button.clicked.connect(lambda: self.appSelectListF(self.selectJoint, 'joint'))
        layout3.addWidget(button, 50)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step3: edit weight')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('reference:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.refWeight = ThUiComboBox()
        self.refWeightList = [
            'eyebrow', 'eyeild', 'in eyeild', 'nose', 'up cheek', 'dn cheek',
            'up mouth', 'dn mouth', 'up oralCavity', 'dn oralCavity', 'tongue']
        for label in self.refWeightList:
            self.refWeight.addItem(label)
        layout3.addWidget(self.refWeight, 50)
        #
        button = ThUiAppPushButton('create')
        button.clicked.connect(self.refWeightCreateF)
        layout3.addWidget(button, 50)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step4: create ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, layout3)
        #
        button = ThUiAppPushButton('face')
        button.clicked.connect(self.fcApplyF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('eyeild')
        button.clicked.connect(self.fcEyeildApplyF)
        layout3.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('編輯設定檔'))
        button.clicked.connect(self.fcEditDataF)
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step5: modify ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('select:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.selCtrl = ThUiComboBox()
        layout3.addWidget(self.selCtrl, 50)
        #
        button = ThUiAppPushButton('apply')
        button.clicked.connect(lambda: self.appSelectListF(self.selCtrl, 'ctrl'))
        layout3.addWidget(button, 50)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation('* Step6: import ui ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('type:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.uiCtrlType = ThUiComboBox()
        self.uiCtrlTypeList = {
            'faceCtrl_1': 'faceCtrl_1',
            'faceCtrl_2': 'faceCtrl_2'}
        for label in self.uiCtrlTypeList:
            self.uiCtrlType.addItem(label)
        self.uiCtrlType.setInputMaxWidthF()
        layout3.addWidget(self.uiCtrlType, 50)
        #
        button = ThUiAppPushButton('import')
        button.clicked.connect(self.appUiCtrlTypeF)
        layout3.addWidget(button, 50)

    @thDoUndoF
    @thGetSysMessageF
    def fcEyeildApplyF(self):
        if cmds.objExists('face_ctrl'):
            return
        ThFaceRigEyeildFollow()
        #
        result = cmds.confirmDialog(
            title='Create Face UI Driven Key',
            message='Do you want to create UI panel driven key bindings for facial controls?\n\nIf not created, you can use the "driven key system" tool to create it later.',
            button=['Yes', 'No'],
            defaultButton='Yes',
            cancelButton='No',
            dismissString='No')
        if result == 'Yes':
            jsonPath = thGetResourcePathF('files', 'json', 'divenkeySystem_faceUi.json')
            if os.path.exists(jsonPath):
                with open(jsonPath, 'r') as f:
                    data = json.load(f)
                if data:
                    ThDrivenKeySystem.setDrivenKeyDataF(data)

    @thDoUndoF
    @thGetSysMessageF
    def appUiCtrlTypeF(self):
        if cmds.objExists('face_ctrl'):
            return
        label = self.uiCtrlType.currentText()
        ThImportFaceUiCtrl(label)

    def _modifyCtrlStyle(self):
        # eyebrow
        try:
            ecs = ThEditCvShape([x.replace('joint', 'ctrl') for x in self.data['select']['eyebrow']])
            ecs.scaleF(.5)
            ecs.moveF('z', 1)
        except:
            pass
        try:
            ecs = ThEditCvShape(['L_eyebrow_main_ctrl', 'R_eyebrow_main_ctrl'])
            ecs.moveF('z', 5)
        except:
            pass
        # eyeild
        try:
            ecs = ThEditCvShape(
                [x.replace('joint', 'ctrl') for x in self.data['select']['eyeild'] + self.data['select']['in eyeild']])
            ecs.scaleF(.35)
            ecs.moveF('z', .8)
        except:
            pass
        # eyeild main
        try:
            ecs = ThEditCvShape(['L_up_eyeild_main_ctrl', 'R_up_eyeild_main_ctrl'])
            ecs.rotateF([0, 0, 180])
            ecs.moveF('z', 4.5)
            ecs.moveF('y', 1.1)
            ecs = ThEditCvShape(['L_dn_eyeild_main_ctrl', 'R_dn_eyeild_main_ctrl'])
            ecs.moveF('z', 4.5)
            ecs.moveF('y', -1.1)
            ecs = ThEditCvShape(['in_L_up_eyeild_main_ctrl', 'in_R_up_eyeild_main_ctrl'])
            ecs.moveF('z', 4.5)
            ecs.moveF('y', 1.1)
            ecs = ThEditCvShape(['in_L_dn_eyeild_main_ctrl', 'in_R_dn_eyeild_main_ctrl'])
            ecs.moveF('z', 4.5)
            ecs.moveF('y', -1.1)
            ecs = ThEditCvShape(['R_eyeild_main_ctrl', 'L_eyeild_main_ctrl'])
            ecs.moveF('z', 5.5)
        except:
            pass
        # nose
        try:
            ecs = ThEditCvShape([x.replace('joint', 'ctrl') for x in self.data['select']['nose']])
            ecs.scaleF(.35)
            ecs.moveF('z', .8)
            ecs = ThEditCvShape(['nose_main_ctrl'])
            ecs.scaleF(.7)
            ecs.moveF('z', 4.5)
        except:
            pass
        # mouth
        try:
            ecs = ThEditCvShape(
                [x.replace('joint', 'ctrl') for x in self.data['select']['up mouth'] + self.data['select']['dn mouth']])
            ecs.scaleF(.35)
            ecs.moveF('z', .8)
            ecs = ThEditCvShape(['mouth_main_ctrl1'])
            ecs.moveF('z', 7.6)
        except:
            pass
        # jaw_ctrl
        try:
            ecs = ThEditCvShape(['jaw_ctrl'])
            ecs.scaleF(1.5)
            ecs.moveF('z', 11)
            ecs.moveF('y', -5)
        except:
            pass
        # check
        try:
            ecs = ThEditCvShape(
                [x.replace('joint', 'ctrl') for x in self.data['select']['up cheek'] + self.data['select']['dn cheek']])
            ecs.scaleF(.35)
            ecs.moveF('z', .8)
        except:
            pass
        return

    @thDoUndoF
    @thGetSysMessageF
    def refWeightCreateF(self):
        if self.data is None:
            return
        label = self.refWeight.currentText()
        valueData = ThCreateFaceCtrl.data['select'][label]
        if label == 'in eyeild':
            wValueData = [f'W_{x}' for x in ThCreateFaceCtrl.data['select']['eyeild']]
            mesh = 'W_eyeild_mesh'
        else:
            wValueData = [f'W_{x}' for x in valueData]
            mesh = 'W_{}_mesh'.format(label.replace(' ', '_'))
        # 對位
        for value, wValue in zip(valueData, wValueData):
            ThAdsorptionObj([wValue], value)
        # 轉權重
        wMesh = cmds.duplicate(mesh, rr=True, rc=True)[0]
        cmds.skinCluster(valueData, wMesh, mi=5, dr=4.0, tsb=True)
        cmds.copySkinWeights(mesh, wMesh, nm=True, sa='closestPoint', ia='oneToOne')
        cmds.hide(mesh)
        cmds.parent(wMesh, w=True)
        cmds.showHidden(wMesh, a=True)

    @thDoUndoF
    @thGetSysMessageF
    def appSelectListF(self, ui, mode):
        if self.data is None:
            return
        label = ui.currentText()
        if label == 'all':
            list_ = []
            for k, v in self.data['select'].items():
                list_.extend(v)
                list_.extend(
                    [
                        'L_dn_eyeild_main_ctrl', 'jaw_ctrl', 'in_R_dn_eyeild_main_ctrl',
                        'R_eyeild_main_ctrl', 'R_up_eyeild_main_ctrl', 'dn_face_main_ctrl', 'nose_main_ctrl',
                        'up_face_main_ctrl', 'in_L_dn_eyeild_main_ctrl', 'face_main_ctrl',
                        'in_L_up_eyeild_main_ctrl', 'mouth_main_ctrl1', 'L_up_eyeild_main_ctrl',
                        'R_dn_eyeild_main_ctrl',
                        'R_eyebrow_main_ctrl', 'L_eyeild_main_ctrl', 'L_eyebrow_main_ctrl', 'in_R_up_eyeild_main_ctrl'])
        else:
            list_ = self.data['select'][label]
        if mode == 'ctrl':
            list_ = [x.replace('joint', 'ctrl') for x in list_]
        list_ = [x for x in list_ if cmds.objExists(x)]
        cmds.select(list_, add=True)
        return list_

    def setUiListF(self, ui):
        ui.clear()
        ui.addItem('all')
        #
        try:
            for label in ThCreateFaceCtrl.data['select'].keys():
                ui.addItem(label)
            ui.setInputMaxWidthF()
        except:
            pass

    @thDoUndoF
    @thGetSysMessageF
    def deleteF(self, mode):
        if self.data is None:
            return
        modeList = [x.replace(mode[1], mode[0]) for x in ThCreateFaceCtrl.data['mirror']]
        modeList = [x for x in modeList if cmds.objExists(x)]
        if modeList:
            cmds.delete(modeList)

    @thDoUndoF
    @thGetSysMessageF
    def mirrorJointF(self, mode):
        if self.data is None:
            return
        if not cmds.objExists('_hand'):
            return
        # 刪除骨骼
        modeList = [x.replace(mode[1], mode[0]) for x in ThCreateFaceCtrl.data['mirror']]
        modeList = [x for x in modeList if cmds.objExists(x)]
        delList = [x.replace(mode[0], mode[1]) for x in ThCreateFaceCtrl.data['mirror']]
        delList = [x for x in delList if cmds.objExists(x)]
        if delList and modeList:
            cmds.delete(delList)
        # 鏡像
        if modeList:
            thMirrorJointF(joints=modeList, axial='x', renameName=mode, automaticRe=True)
            # 矯正軸向
            allJointList = cmds.listRelatives('_hand', ad=True, f=True, type='joint') or []
            dirList = [x for x in cmds.ls(allJointList) if mode[1] in x]
            ThReconstructionParent(dirList).applyF()
            cmds.rotate(180, 0, 0, dirList)
            ThReconstructionParent().applyF()
            cmds.makeIdentity(dirList, apply=1, t=1, r=1, s=1)
        # 校正眼球骨骼
        eyeJointList = ThCreateFaceCtrl.data['select']['eye']
        cmds.joint(eyeJointList, e=True, oj='xyz', secondaryAxisOrient='yup', ch=True, zso=True)
        ThJointAxialToWorld(eyeJointList)

    @thDoUndoF
    @thGetSysMessageF
    def importJointF(self):
        global TH_TOOLS_FILE_PATH
        jointStyle = self.jointStyleList[self.jointStyle.currentIndex()][1]
        # import
        jsonPath = f'{TH_TOOLS_FILE_PATH}/files/json/{jointStyle}.json'
        with open(jsonPath, 'r') as f:
            self.data = json.load(f)
            ThCreateFaceCtrl.data = copy.deepcopy(self.data)
        # 產生完整左右邊資料
        for n in ['eyeild', 'in eyeild']:
            list_1 = [x.replace('L_', 'R_') for x in ThCreateFaceCtrl.data['select'][n]]
            list_1.extend(ThCreateFaceCtrl.data['select'][n])
            self.data['select'][n] = list_1
        # 刷新 ui
        self.setUiListF(self.selectJoint)
        self.setUiListF(self.selCtrl)
        #
        if cmds.objExists('_hand'):
            return
        filePath = f'{TH_TOOLS_FILE_PATH}/files/ma/{jointStyle}.ma'
        cmds.file(
            filePath, i=True, type="mayaAscii", ignoreVersion=True, ra=True, mergeNamespacesOnClash=False,
            namespace=":", options="v=0;", pr=True)

    @thDoUndoF
    @thGetSysMessageF
    def fcApplyF(self):
        if self.data is None:
            return
        checkObjs = ['face_main_ctrl', 'face_main_ctrl_grp1', 'mouth_main_ctrl1', 'dn_face_main_ctrl']
        if any(cmds.objExists(x) for x in checkObjs):
            return
        # 刪除 _faceTest_cv_grp 物件
        if cmds.objExists('_faceTest_cv_grp'):
            cmds.delete('_faceTest_cv_grp')
        # 對 _hand 執行凍結變換（已綁 skin 時 Maya 會拒絕，略過即可）
        if cmds.objExists('_hand'):
            try:
                cmds.makeIdentity('_hand', apply=True, t=1, r=1, s=1)
            except RuntimeError:
                pass
        # 檢查並自動鏡像缺少的左/右邊骨骼
        if ThCreateFaceCtrl.data and 'mirror' in ThCreateFaceCtrl.data:
            mirrorList = ThCreateFaceCtrl.data['mirror']
            lExist = [x for x in mirrorList if cmds.objExists(x)]
            rExist = [x.replace('L_', 'R_') for x in mirrorList if cmds.objExists(x.replace('L_', 'R_'))]
            if lExist and len(rExist) < len(lExist):
                self.mirrorJointF(('L_', 'R_'))
            elif rExist and len(lExist) < len(rExist):
                self.mirrorJointF(('R_', 'L_'))
        # 創建拉鍊嘴型
        rm = ThRigMouth(
            upLeft=ThCreateFaceCtrl.data['zipper']['lUp'],
            upRight=ThCreateFaceCtrl.data['zipper']['rUp'],
            downLeft=ThCreateFaceCtrl.data['zipper']['lDn'],
            downRight=ThCreateFaceCtrl.data['zipper']['rDn'],
            head=ThCreateFaceCtrl.data['zipper']['jawFather'],
            jaw=ThCreateFaceCtrl.data['zipper']['jaw'],
            jawCtrl=None,
            ctrlMode='soft',
            mouthCorner='',
            isGrp=True,
            isCtrl=True,
            ctrlStyle='hexagon',
            ctrlAxial='z',
            centerRefLoc=ThCreateFaceCtrl.data['zipper']['mouthCenter'],
            replaceStr='_joint',
            combineCtrlLocList1=None,
            combineCtrlLocList2_1=None,
            combineCtrlLocList2_2=None,
            precludeUpList=ThCreateFaceCtrl.data['zipper']['upCheek'],
            precludeDnList=ThCreateFaceCtrl.data['zipper']['dnCheek'])
        # 創建次要控制器
        ThCreateFaceCtrl()
        #
        cmds.parent(rm.sysGrp, 'dn_face_main_ctrl')
        # 調整控制器大小
        self._modifyCtrlStyle()

    def fcEditDataF(self):
        self.otherWin = ThUiOther(ThUiCreateFaceCtrlData, ifSpacerItem=False, parent=self)
        self.otherWin.show()


class ThUiToolBoxReelRig(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('卷軸'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/BZ-E-otP3Wk')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.objList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.objList)
        #
        fIndex += 1
        helpText = ThLanguage.tr(
            '* "主軸" 是指關節朝向下一個骨骼的軸向方向')
        label = ThUiLabelAnnotation(helpText)
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('主軸:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axisList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.primaryAxis = ThUiRadioButtonBox([n[0] for n in self.axisList], 0, 'H')
        self.primaryAxis.bg.buttonClicked.connect(lambda: self.setAxisUiF(self.primaryAxis))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.primaryAxis)
        #
        fIndex += 1
        helpText = ThLanguage.tr(
            '* "方向" 是指要設置捲曲的軸向')
        label = ThUiLabelAnnotation(helpText)
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('方向:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axial = ThUiRadioButtonBox([n[0] for n in self.axisList], 2, 'H')
        self.axial.bg.buttonClicked.connect(lambda: self.setAxisUiF(self.axial))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('模式:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.modeList = [[ThLanguage.tr('單向'), 'one'], [ThLanguage.tr('雙向'), 'two']]
        self.mode = ThUiRadioButtonBox([n[0] for n in self.modeList], 1, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mode)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('連接到控制器(加選控制器執行)'))
        button.clicked.connect(self.connectCtrlApplyF)
        layout1.addWidget(button)

    def setAxisUiF(self, ui):
        uiList = [self.primaryAxis, self.axial] if ui is self.primaryAxis else [self.axial, self.primaryAxis]
        main = self.axisList[uiList[0].isCheckedIdF()][1]
        other = self.axisList[uiList[1].isCheckedIdF()][1]
        axisList = [x[1] for x in self.axisList]
        if main == other:
            index = (axisList.index(main) + 1) % 3
            uiList[1].setCheckedF(index)

    @thDoUndoF
    @thGetSysMessageF
    def connectCtrlApplyF(self):
        selelctList = cmds.ls(sl=True)
        if not selelctList:
            return
        ThReelRig().conCtrlF(selelctList[0], selelctList[1])

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThReelRig().appF(
            self.objList.getDataF(),
            self.axisList[self.axial.isCheckedIdF()][1],
            self.modeList[self.mode.isCheckedIdF()][1],
            self.axisList[self.primaryAxis.isCheckedIdF()][1])


class ThUiToolBoxObjectCurve(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('依據選擇物件創建 curve'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/0k8RU7nAe54')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        layout2 = QtWidgets.QVBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.ifRebuild = QtWidgets.QCheckBox(ThLanguage.tr('重建曲線'))
        self.ifRebuild.setChecked(True)
        self.ifRebuild.stateChanged.connect(lambda n: self.ifCoordinate.setHidden(not n))
        layout2.addWidget(self.ifRebuild)
        #
        self.ifCoordinate = QtWidgets.QCheckBox(ThLanguage.tr('捕捉頂點'))
        self.ifCoordinate.setChecked(True)
        layout2.addWidget(self.ifCoordinate)
        #
        self.ifDelete = QtWidgets.QCheckBox(ThLanguage.tr('刪除定位器'))
        self.ifDelete.setChecked(False)
        layout2.addWidget(self.ifDelete)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 附屬功能 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton('rebuild curve options')
        button.clicked.connect(cmds.RebuildCurveOptions)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True, fl=True)
        if not selectList:
            return
        thObjectCurveF(
            selectList, self.ifRebuild.isChecked(), self.ifDelete.isChecked(),
            self.ifCoordinate.isChecked())


class ThUiToolBoxCurveJoint(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('依據選擇 curve 創建 joint'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/2YPrdFNHq6o')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('數量:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.quantity = ThUiSpinBox(value_=5)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.quantity)
        #
        fIndex += 1
        self.ifParent = QtWidgets.QCheckBox(ThLanguage.tr('建立 parent'))
        self.ifParent.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifParent)
        #
        fIndex += 1
        self.ifAdsorption = QtWidgets.QCheckBox(ThLanguage.tr('對齊法線'))
        self.ifAdsorption.setChecked(True)
        self.ifAdsorption.stateChanged.connect(self.setIfAdsorptionWidgetsF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifAdsorption)
        #
        self.ifAdsorptionWidgets = ThUiFrameGrp()
        layout1.addWidget(self.ifAdsorptionWidgets)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.ifAdsorptionWidgets.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('軸向:'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axialList = [['yup', 'yup'], ['zup', 'zup']]
        self.axial = ThUiRadioButtonBox(
            [n[0] for n in self.axialList], 1, 'H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 附屬功能 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton('polygon edges to curve')
        button.clicked.connect(self.polygonEdgesToCurveF)
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('reverse curve')
        button.clicked.connect(self.reverseCurveF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def reverseCurveF(self):
        sel = cmds.ls(sl=True)
        for n in sel:
            cmds.reverseCurve(n, rpo=1)
        cmds.select(sel, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def polygonEdgesToCurveF(self):
        cmds.polyToCurve(form=2, degree=3)
        cmds.CenterPivot()
        cmds.delete(ch=True)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        axial = [0, 1, 0]
        if self.axialList[self.axial.isCheckedIdF()][1] == 'zup':
            axial = [0, 0, 1]
        ThCurveCreateJoint(
            curve=selectList, quantity=self.quantity.value(), name=self.addLabel.text(),
            isAdsorption=self.ifAdsorption.isChecked(), isParent=self.ifParent.isChecked(),
            tangentAim=axial)

    def setIfAdsorptionWidgetsF(self):
        self.ifAdsorptionWidgets.setHidden(not self.ifAdsorption.isChecked())


class ThUiToolBoxFollowCvLoc(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('創建跟隨 curve 的 locator'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/RuNZmXFKq5c')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLebal = QtWidgets.QLineEdit()
        self.addLebal.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLebal)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('數量:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.locQuantity = ThUiSpinBox(value_=5)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.locQuantity)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        thCvToFollowLocF(
            selectList, self.locQuantity.value(), self.addLebal.text())


class ThUiToolBoxWeightToCtrl(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('少數控制多數'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/cb_uc1zsKhs')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸入列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.outList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.outList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器大小:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.vlSize = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.vlSize)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('測試定位器大小'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThVtxLocator().testCreateVlF())))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 統一權重 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇定位器列表執行'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThVtxLocator().uniteWightF(cmds.ls(sl=True)))))
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 重新設定 UV 座標 }'))
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel('follicle list:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.rePosFollicleList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.rePosFollicleList)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇三角定位器執行'))
        button.clicked.connect(self.rePosApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def rePosApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThVtxLocator().resetUvPosF(
            self.rePosFollicleList.getDataF(), selectList[0])

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        thWeightToCtrlF(
            mainObj=self.outList.getDataF(), obj=self.inpList.getDataF(),
            vlSize=self.vlSize.value())


class ThUiToolBoxWheel(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('輪子控制器'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/0JwI3NR357A?t=326')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('命名:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('wheel')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('模型列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.meshList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('定位器:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.locatorList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.locatorList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('軸向:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axialList = [['x', 'x'], ['z', 'z']]
        self.axial = ThUiRadioButtonBox([n[0] for n in self.axialList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        fIndex += 1
        self.ifCon = QtWidgets.QCheckBox(ThLanguage.tr('控制定位器'))
        self.ifCon.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifCon)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThWheelRig(
            meshList=self.meshList.getDataF(),
            name=self.addLabel.text(),
            axial=self.axialList[self.axial.isCheckedIdF()][1],
            axisObjList=self.locatorList.getDataF(),
            ifConAxisObjList=self.ifCon.isChecked())


class ThUiToolBoxFollowOffset(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('物件跟隨序列並偏移'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/1Xu3yZM4RpM')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸入物件:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputObj = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputObj)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.outList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.outList)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThObjOffsetObjs(
            self.outList.getDataF(), self.inputObj.getDataF()).appF()


class ThUiToolBoxDynamicsOutliner(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='dynamics outliner', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        # 列表工具
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('標籤列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.labelList = ThUiListWidget()
        self.labelList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.labelList.itemClicked.connect(self.getLabelF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.labelList)
        #
        fIndex += 1
        # 列表高度滑桿：統一放在清單下方（2026-11-13 使用者定案）
        self.labelListSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.labelListSlider.setDpiHeightF()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.labelListSlider)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('讀取存檔'))
        button.clicked.connect(self.getSystemF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('新標籤:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLebel = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLebel)
        #
        fIndex += 1
        self.ifRename = QtWidgets.QCheckBox(ThLanguage.tr('重命名選擇物件'))
        self.ifRename.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifRename)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        QtCore.QTimer.singleShot(0, self._initF)

    def getLabelF(self):
        # 找目前選擇的對象
        selectItemList = self.labelList.selectedItems()
        if not selectItemList:
            return
        # 找對象的 text
        selectItemText = selectItemList[0].text()
        label = selectItemText.replace('_dyn_grp', '')
        self.addLebel.setText(label)

    def getSystemF(self):
        if cmds.objExists('dyn'):
            self.labelList.clear()
            grps = cmds.listRelatives('dyn', c=True)
            for grp in grps:
                self.labelList.addItem(grp)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        thDynOutlinerF(
            objs=selectList, main=self.addLebel.text(), rename=self.ifRename.isChecked())
        # 刷新列表
        self.getSystemF()

    def _initF(self):
        self.labelListSlider.blockSignals(True)
        self.labelListSlider.setMinimum(50)
        self.labelListSlider.setMaximum(600)
        defaultHeight = 150
        self.labelListSlider.setValue(defaultHeight)
        self.labelList.setHeightFromSliderF(defaultHeight)
        self.labelListSlider.blockSignals(False)
        self.labelListSlider.valueChanged.connect(self.labelList.setHeightFromSliderF)



