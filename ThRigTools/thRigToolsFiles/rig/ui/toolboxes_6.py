# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_6.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox
from .toolboxes_1 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_2 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_3 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_4 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_5 import *  # noqa: F401,F403  # 前一段的基底類別

class ThUiToolBoxDefToSkin(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.def_to_skin.deformer_transforms_skin_weights', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/h1VQygjGJm8?si=fQqBoCaUOs8Z6ree&t=136')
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
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.meshList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.jointList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.jointList)
        #
        self.meshList.inputButton.clicked.connect(lambda: self.inpJointListF(self.jointList))
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.def_to_skin.read_data')
        button.clicked.connect(self.getSaveDataF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.scale_joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scaleValueJointList = ThUiLineBoxList()
        self.scaleValueJointList.inputButton.clicked.connect(self.setScaleJointWidgetShow)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scaleValueJointList)
        #
        fIndex += 1
        self.scaleValueJointListWidget = ThUiFrameGrp()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scaleValueJointListWidget)
        #
        fIndex1_1 = -1
        layout1_1 = ThUiFormLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.scaleValueJointListWidget.setLayout(layout1_1)
        #
        fIndex1_1 += 1
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.value')
        layout1_1.setWidget(fIndex1_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scaleValue = ThUiDoubleSpinBox(value_=2)
        layout1_1.setWidget(fIndex1_1, QtWidgets.QFormLayout.FieldRole, self.scaleValue)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_6.def_to_skin.this_function_is_to_move_each_joint_a_certain_di')
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.direction')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.dirList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.dir = ThUiRadioButtonBox([n[0] for n in self.dirList], 1, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.dir)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.def_to_skin.distance')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.offset = ThUiSpinBox(value_=50)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.offset)
        #
        fIndex += 1
        self.ifNewMesh = thTrCheckBoxF('ui.toolboxes_6.def_to_skin.copy_new_model_undo')
        self.ifNewMesh.setChecked(True)
        self.ifNewMesh.stateChanged.connect(self.setIfNewMeshF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifNewMesh)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifDelLattice = thTrCheckBoxF('ui.toolboxes_6.def_to_skin.delete_lattice')
        self.ifDelLattice.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifDelLattice)
        #
        fIndex += 1
        self.ifDelDeltaMush = thTrCheckBoxF('ui.toolboxes_6.def_to_skin.delete_deltamush')
        self.ifDelDeltaMush.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifDelDeltaMush)
        #
        fIndex += 1
        self.ifDelTension = thTrCheckBoxF('ui.toolboxes_6.def_to_skin.delete_tension')
        self.ifDelTension.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifDelTension)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.def_to_skin.apply')
        button.clicked.connect(self.applyF)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.def_to_skin.back_to_edit_spe')
        button.clicked.connect(self.applyBackF)
        layout2.addWidget(button)
        #
        self.copyWeightWidget = ThUiFrameGrp()
        layout1.addWidget(self.copyWeightWidget)
        #
        layout1A = QtWidgets.QHBoxLayout()
        layout1A.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1A.setSpacing(2 * ThUiConfig.pxSize)
        self.copyWeightWidget.setLayout(layout1A)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.def_to_skin.import_weight')
        button.clicked.connect(self.copyWeightApp1F)
        layout1A.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.def_to_skin.import_weight_undo')
        button.clicked.connect(self.copyWeightApp2F)
        layout1A.addWidget(button)
        # def ui
        self.setScaleJointWidgetShow()

    def inpJointListF(self, widget):
        selectList = cmds.ls(sl=True)
        #
        if selectList:
            jointList = thFindSkinJointF(selectList) or []
            widget.setDataF(jointList)
        else:
            widget.setDataF([])

    def setScaleJointWidgetShow(self):
        joints = self.scaleValueJointList.getDataF()
        self.scaleValueJointListWidget.setHidden(False if joints else True)

    @thDoUndoF
    @thGetSysMessageF
    def applyBackF(self):
        if cmds.objExists('ThDefToSkin_data'):
            cmds.delete('ThDefToSkin_data')
            cmds.showHidden(self.meshList.getDataF())

    def getSaveDataF(self):
        if cmds.objExists('ThDefToSkin_data'):
            gsd = ThGrpSaveData('ThDefToSkin_data')
            data = gsd.getF()
            self.meshList.setDataF(data['meshList'])
            self.jointList.setDataF(data['jointList'])

    def setIfNewMeshF(self):
        self.copyWeightWidget.setHidden(not self.ifNewMesh.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def copyWeightApp2F(self):
        if not cmds.objExists('ThDefToSkin_data'):
            return
        gsd = ThGrpSaveData('ThDefToSkin_data')
        data = gsd.getF()
        ThDefToSkin().delDefF(data['meshList'], True, True, True)
        for i, mesh in enumerate(data['meshList']):
            ThCopyWeightApi().copyWeightF(data['newMeshList'][i], mesh)
        cmds.delete('ThDefToSkin_data')
        try:
            cmds.showHidden(self.meshList.getDataF())
        except:
            pass

    @thDoUndoF
    @thGetSysMessageF
    def copyWeightApp1F(self):
        if not cmds.objExists('ThDefToSkin_data'):
            return
        gsd = ThGrpSaveData('ThDefToSkin_data')
        data = gsd.getF()
        ThDefToSkin().delDefF(data['meshList'], True, True, True)
        csaw = ThCopySkinAndWeight(data['newMeshList'], data['meshList'])
        csaw.copySkinF()
        csaw.copyWeightF()
        cmds.delete('ThDefToSkin_data')
        try:
            cmds.showHidden(self.meshList.getDataF())
        except:
            pass

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        meshList = self.meshList.getDataF()
        jointList = self.jointList.getDataF()
        for _ in meshList + jointList:
            if not cmds.objExists(_):
                return
        #
        self.dts = ThDefToSkin()
        self.dts.applyF(
            meshList=meshList,
            jointList=jointList,
            offset=self.offset.value(),
            ifNewMesh=self.ifNewMesh.isChecked(),
            ifDelLattice=self.ifDelLattice.isChecked(),
            ifDelDeltaMush=self.ifDelDeltaMush.isChecked(),
            ifDelTension=self.ifDelTension.isChecked(),
            dir=self.dirList[self.dir.isCheckedIdF()][1],
            scaleValueJointList=self.scaleValueJointList.getDataF(),
            scaleValue=self.scaleValue.value()
        )
        #
        if self.ifNewMesh.isChecked():
            try:
                cmds.hide(self.meshList.getDataF())
            except:
                pass


class ThUiToolBoxLoopValueRangeLimit(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.loop_value_range_limit.list_attr_value_0_to_1_loop', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/0JwI3NR357A?t=81')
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
        label = thTrLabelF('ui.toolboxes_6.loop_value_range_limit.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list_ = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list_)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.loop_value_range_limit.out_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attr = ThUiLineBoxAttr(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attr)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.loop_value_range_limit.ctrl_and_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAttr = ThUiLineBoxObjAttr(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAttr)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.loop_value_range_limit.speed')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sleep = ThUiDoubleSpinBox(value_=.1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sleep)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.loop_value_range_limit.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    def applyF(self):
        ThLoopValueRangeLimit(
            list_=self.list_.getDataF(), ctrlAttr=self.ctrlAttr.getDataF(), attr=self.attr.getDataF(),
            speed=self.sleep.value())


class ThUiToolBoxTimeFrameConvert(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.time_frame_convert.time_frame_conversion', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.time_frame_convert.frame_time')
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
        label = thTrLabelF('ui.toolboxes_6.time_frame_convert.frames_fps')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.ffFrame = ThUiSpinBox(value_=0)
        layout3.addWidget(self.ffFrame, 40)
        #
        self.ffFps = ThUiSpinBox(value_=30)
        layout3.addWidget(self.ffFps, 25)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.time_frame_convert.print')
        button.clicked.connect(self.ffApplyF)
        layout3.addWidget(button, 35)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.time_frame_convert.time_frame')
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
        label = thTrLabelF('ui.toolboxes_6.time_frame_convert.hour_minute')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.tfHour = ThUiSpinBox(value_=0)
        layout3.addWidget(self.tfHour)
        #
        self.tfMinute = ThUiSpinBox(value_=0)
        layout3.addWidget(self.tfMinute)
        #
        self.tfSecond = ThUiSpinBox(value_=0)
        layout3.addWidget(self.tfSecond)
        #
        self.tfFrame = ThUiSpinBox(value_=0)
        layout3.addWidget(self.tfFrame)
        #
        fIndex += 1
        label = QtWidgets.QLabel('fps:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.tfFps = ThUiSpinBox(value_=30)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.tfFps)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.time_frame_convert.add_frame')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addFrame = ThUiSpinBox(value_=0)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addFrame)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.time_frame_convert.print')
        button.clicked.connect(self.tfApplyF)
        layout1.addWidget(button)

    def tfApplyF(self):
        thTimeToFrameF(
            self.tfHour.value(), self.tfMinute.value(), self.tfSecond.value(), self.tfFrame.value(),
            self.tfFps.value(), self.addFrame.value())

    def ffApplyF(self):
        ThFrameToTime().toTimeF(
            self.ffFrame.value(), self.ffFps.value())


class ThUiToolBoxAlignAndKey(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.align_and_key.align_and_key', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/oJBAc7gUz3E')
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
        label = thTrLabelF('ui.toolboxes_6.align_and_key.attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.foT = QtWidgets.QCheckBox('translate')
        self.foT.setChecked(True)
        layout3.addWidget(self.foT)
        #
        self.foR = QtWidgets.QCheckBox('rotate')
        self.foR.setChecked(True)
        layout3.addWidget(self.foR)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.align_and_key.mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.foSetModeList = [['ui.toolboxes_6.align_and_key.frame_by_frame', 'frame'],
            ['ui.toolboxes_6.align_and_key.custom_range', 'range']]
        self.foSetMode = ThUiRadioButtonBox([n[0] for n in self.foSetModeList], 0, 'H', tr_keys=True)
        self.foSetMode.bg.buttonClicked.connect(self.foSetModeF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.foSetMode)
        #
        self.foFrameW = ThUiFrameGrp()
        layout1.addWidget(self.foFrameW)
        #
        layout1_1 = QtWidgets.QHBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.foFrameW.setLayout(layout1_1)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.align_and_key.forward')
        button.clicked.connect(lambda: self.foApplyF(-1))
        layout1_1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.align_and_key.later')
        button.clicked.connect(lambda: self.foApplyF(1))
        layout1_1.addWidget(button)
        #
        self.foRangeW = ThUiFrameGrp()
        layout1.addWidget(self.foRangeW)
        #
        fIndex_1 = -1
        layout1_1 = ThUiFormLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.foRangeW.setLayout(layout1_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_6.align_and_key.start_end')
        layout1_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout1_2 = QtWidgets.QHBoxLayout()
        layout1_2.setContentsMargins(0, 0, 0, 0)
        layout1_2.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout1_2)
        #
        self.foStart = ThUiSpinBox(value_=0)
        layout1_2.addWidget(self.foStart)
        #
        self.foEnd = ThUiSpinBox(value_=10)
        layout1_2.addWidget(self.foEnd)
        #
        button = ThUiAppPushButton('apply')
        button.clicked.connect(lambda: self.foApplyF('next'))
        layout1_2.addWidget(button)
        #
        self.foSetModeF()

    def foSetModeF(self):
        data = self.foSetModeList[self.foSetMode.isCheckedIdF()][1]
        setData = True if data == 'frame' else False
        self.foFrameW.setHidden(not setData)
        self.foRangeW.setHidden(setData)

    @thDoUndoF
    @thGetSysMessageF
    def foApplyF(self, mode):
        selectList = cmds.ls(sl=True)
        if len(selectList) < 2:
            return
        start = None
        end = None
        if self.foSetModeList[self.foSetMode.isCheckedIdF()][1] == 'range':
            start = self.foStart.value()
            end = self.foEnd.value()
        thFollowObjAnimF(
            selectList[:-1], selectList[-1], mode, self.foT.isChecked(), self.foR.isChecked(),
            start, end)


class ThUiToolBoxSolverDisplay(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='solver display', check=check)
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
        label = QtWidgets.QLabel('cloth:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('on')
        button.clicked.connect(lambda: self.solverDisplayApplyF('nCloth', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off')
        button.clicked.connect(lambda: self.solverDisplayApplyF('nCloth', 0))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('on(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('nCloth', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('nCloth', 0))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('hair:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('on')
        button.clicked.connect(lambda: self.solverDisplayApplyF('hairSystem', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off')
        button.clicked.connect(lambda: self.solverDisplayApplyF('hairSystem', 0))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('on(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('hairSystem', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('hairSystem', 0))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('rigid:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('on')
        button.clicked.connect(lambda: self.solverDisplayApplyF('nRigid', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off')
        button.clicked.connect(lambda: self.solverDisplayApplyF('nRigid', 0))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('on(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('nRigid', 1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('off(all)')
        button.clicked.connect(lambda: self.solverDisplayApplyAllF('nRigid', 0))
        layout3.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def solverDisplayApplyAllF(self, isType, envelope):
        selectList = cmds.ls(type=isType)
        if not selectList:
            return
        for n in selectList:
            cmds.setAttr(n + '.solverDisplay', envelope)
            if envelope and isType == 'nRigid':
                cmds.setAttr(n + '.displayColor', 1, 0, 0, type='double3')
        hidden = {1: 'cmds.showHidden({}, a=True)', 0: 'cmds.hide({})'}
        eval(hidden[envelope].format(selectList))

    @thDoUndoF
    @thGetSysMessageF
    def solverDisplayApplyF(self, isType, envelope):
        # 判斷選擇的類別
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        typeList = thTypeF(selectList)
        # 篩選物件
        fatherList = [selectList[i] for i, n in enumerate(typeList) if n == 'transform']
        meshList = [selectList[i] for i, n in enumerate(typeList) if n == 'mesh']
        isTypeList = [selectList[i] for i, n in enumerate(typeList) if n == isType]
        if fatherList:
            fatherList = cmds.listRelatives(fatherList, ad=True, typ=isType, f=True) or []
        if meshList:
            meshList = [cmds.listConnections(n + '.worldMesh', s=False, type=isType) for n in
                meshList]
            meshList = [n[0] for n in meshList if not n is None]
        doList = fatherList + meshList + isTypeList
        # 執行
        for n in doList:
            cmds.setAttr(n + '.solverDisplay', envelope)
            if envelope and isType == 'nRigid':
                cmds.setAttr(n + '.displayColor', 1, 0, 0, type='double3')
        hidden = {1: 'cmds.showHidden({}, a=True)', 0: 'cmds.hide({})'}
        eval(hidden[envelope].format(doList))
        cmds.select(selectList, r=True)


class ThUiToolBoxEditSelectJointSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.edit_select_joint_skin_weight.edit_specified_joint_weights', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/h1VQygjGJm8')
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
        label = thTrLabelF('ui.toolboxes_6.edit_select_joint_skin_weight.model')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mesh = ThUiLineBox()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.edit_select_joint_skin_weight.joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.jointList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.jointList)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.read_data')
        button.clicked.connect(self.getSaveDataF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.edit_select_joint_skin_weight.weight_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.weightModeList = [['ui.toolboxes_6.edit_select_joint_skin_weight.copy_original_my', 'myFunc'],
            ['ui.toolboxes_6.edit_select_joint_skin_weight.copy_original_maya', 'name'], ['ui.toolboxes_6.edit_select_joint_skin_weight.re_skin', 'skin']]
        self.weightMode = ThUiRadioButtonBox([n[0] for n in self.weightModeList], 1, 'V', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.weightMode)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.start_editing')
        button.clicked.connect(self.editF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.import_weight_test')
        button.clicked.connect(self.modifyF)
        layout2.addWidget(button)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.import_the_weights_into_the_original_model')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.import_weight')
        button.clicked.connect(lambda: self.copyWeightAppF(False))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.import_weight_undo')
        button.clicked.connect(lambda: self.copyWeightAppF(True))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.undo')
        button.clicked.connect(self.undoF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.edit_select_joint_skin_weight.create_deltamush')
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
        label = ThUiLabelAnnotation('* create')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.createDeltaMushF(1))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('4')
        button.clicked.connect(lambda: self.createDeltaMushF(4))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('10')
        button.clicked.connect(lambda: self.createDeltaMushF(10))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('20')
        button.clicked.connect(lambda: self.createDeltaMushF(20))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.del')
        button.clicked.connect(self.deleteF)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        label = ThUiLabelAnnotation('* set smooth')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(str(0.5))
        button.clicked.connect(partial(self.setSmoothAttrF, 0.5))
        layout2.addWidget(button, 20)
        #
        button = ThUiAppPushButton(str(1))
        button.clicked.connect(partial(self.setSmoothAttrF, 1))
        layout2.addWidget(button, 20)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.undo')
        button.clicked.connect(self.unSetSmoothAttrF)
        layout2.addWidget(button, 20)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_select_joint_skin_weight.copy_weight')
        button.clicked.connect(self.copySmoothWeightF)
        layout2.addWidget(button, 40)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        label = ThUiLabelAnnotation('* set smoothingStep')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.addValue = ThUiDoubleSpinBox(value_=.01)
        layout2.addWidget(self.addValue)
        #
        button = ThUiAppPushButton('-')
        button.clicked.connect(lambda: self.setAddDeltaMushF('-'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('+')
        button.clicked.connect(lambda: self.setAddDeltaMushF('+'))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton('0.05')
        button.clicked.connect(lambda: self.setDeltaMushF(.05))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('0.1')
        button.clicked.connect(lambda: self.setDeltaMushF(.1))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('0.5')
        button.clicked.connect(lambda: self.setDeltaMushF(.5))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.setDeltaMushF(1))
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def setAddDeltaMushF(self, mode):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        addValue = self.addValue.value()
        history = cmds.listHistory(selectList[0])
        deltaMushNodes = cmds.ls(history, type='deltaMush')
        #
        if not deltaMushNodes:
            return
        #
        baseValue = cmds.getAttr(f'{deltaMushNodes[0]}.smoothingStep')
        multiplier = 1 if mode == '+' else -1
        newValue = baseValue + (addValue * multiplier)
        #
        if newValue > 0:
            for node in deltaMushNodes:
                cmds.setAttr(f'{node}.smoothingStep', newValue)

    @thDoUndoF
    @thGetSysMessageF
    def setSmoothAttrF(self, value):
        if not cmds.objExists('ThEditSelectJointSkinWeight_data'):
            return
        #
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        #
        smoothMesh = cmds.duplicate(data['newEditMesh'], rr=True)[0]
        data['smoothMesh'] = smoothMesh
        gsd.setF(data)
        #
        deltaMushNodeList = []
        for _q in range(4):
            deltaMushNode = cmds.deltaMush(smoothMesh)[0]
            cmds.setAttr(f'{deltaMushNode}.inwardConstraint', 1)
            cmds.setAttr(f'{deltaMushNode}.outwardConstraint', 1)
            cmds.setAttr(f'{deltaMushNode}.displacement', 0)
            cmds.setAttr(f'{deltaMushNode}.smoothingStep', value)
            deltaMushNodeList.append(deltaMushNode)
        #
        cmds.delete(smoothMesh, ch=True)
        #
        csaw = ThCopySkinAndWeight([data['newEditMesh']], [smoothMesh])
        csaw.copySkinF()
        csaw.copyWeightF()
        csaw.setMaxInfluencesF()
        #
        cmds.hide(data['newEditMesh'])
        #
        cmds.select(smoothMesh, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def unSetSmoothAttrF(self):
        if not cmds.objExists('ThEditSelectJointSkinWeight_data'):
            return
        #
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        #
        if data.get('smoothMesh', None) and cmds.objExists(data['smoothMesh']):
            cmds.delete(data['smoothMesh'])
            cmds.showHidden(data['newEditMesh'])
        #
        cmds.select(data['newEditMesh'], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def copySmoothWeightF(self):
        if not cmds.objExists('ThEditSelectJointSkinWeight_data'):
            return
        #
        gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
        data = gsd.getF()
        #
        csaw = ThCopySkinAndWeight([data['smoothMesh']], [data['newEditMesh']])
        csaw.copyWeightF()
        #
        cmds.hide(data['smoothMesh'])
        cmds.showHidden(data['newEditMesh'])
        #
        cmds.select(data['newEditMesh'], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def deleteF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        selHisList = cmds.listHistory(selectList) or []
        deltaMushList = [_ for _ in selHisList if cmds.nodeType(_) == 'deltaMush']
        #
        if deltaMushList:
            cmds.delete(deltaMushList)

    @thDoUndoF
    @thGetSysMessageF
    def createDeltaMushF(self, quantity):
        selectList = cmds.ls(sl=True)
        if not selectList:
            print('select mesh apply!')
        #
        for _q in range(quantity):
            deltaMushNode = cmds.deltaMush(selectList[0])
        cmds.select(selectList[0], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def setDeltaMushF(self, value):
        selectList = cmds.ls(sl=True)
        if selectList:
            history = cmds.listHistory(selectList[0])
            deltaMushNodes = cmds.ls(history, type='deltaMush')
            for n in deltaMushNodes:
                cmds.setAttr(f'{n}.smoothingStep', value)

    @thDoUndoF
    @thGetSysMessageF
    def undoF(self):
        if cmds.objExists('ThEditSelectJointSkinWeight_data'):
            ThEditSelectJointSkinWeight.backF()

    def getSaveDataF(self):
        if cmds.objExists('ThEditSelectJointSkinWeight_data'):
            gsd = ThGrpSaveData('ThEditSelectJointSkinWeight_data')
            data = gsd.getF()
            self.mesh.setDataF(data['mesh'])
            self.jointList.setDataF(data['jointList'])

    @thDoUndoF
    @thGetSysMessageF
    def copyWeightAppF(self, ifOm2):
        if cmds.objExists('ThDefToSkin_data'):
            gsd = ThGrpSaveData('ThDefToSkin_data')
            data = gsd.getF()
            ThDefToSkin().delDefF(data['meshList'], True, True, True)
            csaw = ThCopySkinAndWeight(data['newMeshList'], data['meshList'])
            csaw.copySkinF()
            csaw.copyWeightF()
            cmds.delete('ThDefToSkin_data')
            try:
                cmds.showHidden(self.meshList.getDataF())
            except:
                pass
        #
        if cmds.objExists('ThEditSelectJointSkinWeight_data'):
            ThEditSelectJointSkinWeight().modifyF()
            ThEditSelectJointSkinWeight().copyWeightF(ifOm2)

    @thDoUndoF
    @thGetSysMessageF
    def modifyF(self):
        ThEditSelectJointSkinWeight().modifyF()

    @thDoUndoF
    @thGetSysMessageF
    def editF(self):
        mesh = self.mesh.getDataF()
        jointList = self.jointList.getDataF()
        for _ in [mesh] + jointList:
            if not cmds.objExists(_):
                return
        #
        ThEditSelectJointSkinWeight().editF(
            mesh,
            jointList,
            self.weightModeList[self.weightMode.isCheckedIdF()][1])


class ThUiToolBoxSelRangeNameObj(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.sel_range_name_obj.select_sequence_object', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/VdAR3zq885s')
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
        label = thTrLabelF('ui.toolboxes_6.sel_range_name_obj.interval')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rangeStart = ThUiSpinBox(1)
        layout3.addWidget(self.rangeStart)
        #
        self.rangeEnd = ThUiSpinBox(5)
        layout3.addWidget(self.rangeEnd)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_6.sel_range_name_obj.symbol_represents_the_position_where_the_sequenc')
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.sel_range_name_obj.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.name = QtWidgets.QLineEdit()
        self.name.setText('obj_{}_joint')
        self.name.setPlaceholderText('obj_{}_joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.name)
        #
        fIndex += 1
        self.ifReverse = thTrCheckBoxF('ui.toolboxes_6.sel_range_name_obj.reverse_selection_order')
        self.ifReverse.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifReverse)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.sel_range_name_obj.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        name = self.name.text()
        start = self.rangeStart.value()
        end = self.rangeEnd.value()
        objList = []
        # 產生名稱列表
        for i in range(start, end + 1):
            objList.append(name.format(i))
        # 判斷場景中是否存在該物件
        errorName = []
        for obj in objList:
            if not cmds.objExists(obj):
                errorName.append(obj)
        if errorName:
            cmds.warning(tr('ui.toolboxes_6.sel_range_name_obj.not_found_format', p0=errorName))
        else:
            cmds.select(objList, r=True)
        # 是否反轉選擇順序
        if self.ifReverse.isChecked():
            cmds.select(objList[::-1])


class ThUiToolBoxBsScaleWeight(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.bs_scale_weight.bs_scaling_weight_value', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/4gUle8loWVc')
        parenr.addWidget(self)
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
        label = thTrLabelF('ui.toolboxes_6.bs_scale_weight.out_mesh')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.bs_scale_weight.out_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputNode)
        self.inputMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.inputNode, True))
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.bs_scale_weight.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.bs_scale_weight.offset')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scale = ThUiDoubleSpinBox(ecimals=4, value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scale)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.bs_scale_weight.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        mesh = self.inputMesh.getDataF()
        if not mesh:
            return
        nodeList = thFindBlendShapeNodeF(mesh)
        if not nodeList:
            return
        attrList = self.attrList.getDataF()
        if not attrList:
            return
        ThEditBlendShape.scaleWeightF(
            mesh=mesh, bsNode=nodeList[0], scale=self.scale.value(), attrList=attrList)


class ThUiToolBoxModifyPivotBoundingBox(ThUiToolBox):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.modify_pivot_bounding_box.pivot_to_border', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/vC9ce3gIN6U')
        parenr.addWidget(self)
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
        layout1.addLayout(layout2, 40)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.modify_pivot_bounding_box.direction')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.mode = ThUiComboBox()
        self.modeList = [['-x', '-x'], ['x', 'x'], ['-y', '-y'], ['y', 'y'], ['-z', '-z'],
            ['z', 'z']]
        for label in self.modeList:
            self.mode.addItem(label[0])
        self.mode.setInputMaxWidthF()
        layout3.addWidget(self.mode)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.modify_pivot_bounding_box.select_obj_apply')
        button.clicked.connect(self.applyF)
        layout3.addWidget(button, 60)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThModifyPivotBoundingBox(selectList, self.modeList[self.mode.currentIndex()][1])


class ThUiToolBoxSmoothIkAnim(ThUiToolBox):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.smooth_ik_anim.smooth_ik_animation_curve', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/dmgXa03CSm4')
        parenr.addWidget(self)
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
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_6.smooth_ik_anim.select_the_following_object_import_source_list_i')
        layout1.addWidget(label)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.smooth_ik_anim.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.refList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.refList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.smooth_ik_anim.root_ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainCtrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mainCtrl)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.smooth_ik_anim.smooth_loop')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.smoothLoop = ThUiSpinBox(value_=2)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.smoothLoop)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.smooth_ik_anim.max_len_decay')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sumDisValueScale = ThUiDoubleSpinBox(ecimals=4, value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sumDisValueScale)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.smooth_ik_anim.start_end')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.playStart = ThUiSpinBox(value_=0)
        layout3.addWidget(self.playStart, 35)
        #
        self.playEnd = ThUiSpinBox(value_=80)
        layout3.addWidget(self.playEnd, 35)
        #
        button = ThUiAppPushButton('get')
        button.clicked.connect(self.playBlastGetF)
        layout3.addWidget(button, 30)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifSmoothMaxValue = QtWidgets.QCheckBox('modify max value')
        self.ifSmoothMaxValue.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifSmoothMaxValue)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.smooth_ik_anim.apply')
        button.clicked.connect(self.applyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.smooth_ik_anim.delete_loc')
        button.clicked.connect(self.deleteF)
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def deleteF(self):
        ThSmoothIkAnim().deleteF()

    def playBlastGetF(self):
        staet = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        self.playStart.setValue(staet)
        self.playEnd.setValue(end)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        sia = ThSmoothIkAnim()
        sia.applyF(
            refList=self.refList.getDataF(), mainCtrl=self.mainCtrl.getDataF(),
            timeRange=[self.playStart.value(), self.playEnd.value()],
            ifSmoothMaxValue=self.ifSmoothMaxValue.isChecked(), smoothLoop=self.smoothLoop.value(),
            sumDisValueScale=self.sumDisValueScale.value())


class ThUiToolBoxArkitCustomFace(ThUiToolBox):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.arkit_custom_face.arkit_define_face_shapes', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/gGL4C1DQ0N4?si=Dgq1tAGpK_Y74en_')
        parenr.addWidget(self)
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.download_iphone_shapes')
        button.clicked.connect(
            lambda: webbrowser.open(
                'https://drive.google.com/file/d/10CaKpguKYK7nHrb3pKoX6ZKYDuiN-4Ab/view?usp=sharing'))
        layout1.addWidget(button)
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
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_6.arkit_custom_face.after_execution_controllers_will_be_created')
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.arkit_custom_face.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshList = ThUiLineBoxList()
        self.meshList.inputButton.clicked.connect(self.saveMeshF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.meshList)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_6.arkit_custom_face.after_execution_the_51_facial_animations_will_be')
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.arkit_custom_face.ctrl_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlList = ThUiLineBoxList()
        self.ctrlList.inputButton.clicked.connect(self.saveCtrlF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlList)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.load')
        button.clicked.connect(self.loadF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.from_frame_create_bs')
        button.clicked.connect(self.bakeAnimF)
        layout2.addWidget(button, 60)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.back_to_key')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThArkitCustomFace().saveCtrlF())))
        layout2.addWidget(button, 40)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.arkit_custom_face.other_tool')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.delete_key')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThArkitCustomFace().deleteCtrlKeyF())))
        layout1.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.arkit_custom_face.load_animation_file_csv')
        button.clicked.connect(lambda: ThArkitCustomFace().openArkitFileF())
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def bakeAnimF(self):
        ThArkitCustomFace().frameToCtrlF()  # connect ctrl

    def loadF(self):
        if not cmds.objExists(f'ARKIT_ctrl_grp'):
            cmds.warning(
                tr('ui.toolboxes_6.arkit_custom_face.1_the_controller_cannot_be_found_in_the_scene_2'))
            return
        gsd = ThGrpSaveData('ARKIT_ctrl_grp')
        data = gsd.getF()
        #
        if 'mesh' in data:
            self.meshList.setDataF(data['mesh'])
        if 'ctrlAttr' in data:
            self.ctrlList.setDataF(list(data['ctrlAttr'].keys()))

    @thDoUndoF
    @thGetSysMessageF
    def saveMeshF(self):
        ThArkitCustomFace().saveMeshF(meshList=self.meshList.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def saveCtrlF(self):
        ThArkitCustomFace().saveCtrlF(ctrlList=cmds.ls(sl=True))


class ThUiLiveLinkFace(ThUiToolBox):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label='ARKIT: live link face', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/gGL4C1DQ0N4?si=Dgq1tAGpK_Y74en_')
        parenr.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.live_link_face.evaluation_mode')
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton('DG')
        button.clicked.connect(lambda: self.evaluationModeF('off'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('serial')
        button.clicked.connect(lambda: self.evaluationModeF('serial'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('parallel')
        button.clicked.connect(lambda: self.evaluationModeF('parallel'))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.live_link_face.connect_iphone')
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
        label = thTrLabelF('ui.toolboxes_6.live_link_face.port')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.port = ThUiSpinBox(value_=22222)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.port)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.start_frame')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.startFrame = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.startFrame)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.namespace')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.namespace = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.namespace)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.ctrl_head')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.headCtrl = ThUiLineBox(False)
        self.headCtrl.inputButton.clicked.connect(self.setHeadF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.headCtrl)
        #
        fIndex += 1
        self.headCtrlWidget = ThUiFrameGrp()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.headCtrlWidget)
        self.setHeadF()
        #
        layout1_1 = QtWidgets.QVBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.headCtrlWidget.setLayout(layout1_1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(0, 0, 0, 0)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout2_1)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel('pitch:')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.axisList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.headPitchAxis = ThUiRadioButtonBox([n[0] for n in self.axisList], 1, 'H')
        self.headPitchAxis.bg.buttonClicked.connect(lambda: self.setHeadAxisF(self.headPitchAxis))
        layout3_1.addWidget(self.headPitchAxis, 60)
        #
        line = ThUiSeparationLine('V')
        layout3_1.addWidget(line)
        #
        self.dirList = [['+', 90], ['-', -90]]
        self.headPitchDir = ThUiRadioButtonBox([n[0] for n in self.dirList], 0, 'H')
        self.headPitchDir.bg.buttonClicked.connect(lambda: self.setHeadDirF(self.headPitchDir))
        layout3_1.addWidget(self.headPitchDir, 40)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel('yaw:')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.headYawAxis = ThUiRadioButtonBox([n[0] for n in self.axisList], 0, 'H')
        self.headYawAxis.bg.buttonClicked.connect(lambda: self.setHeadAxisF(self.headYawAxis))
        layout3_1.addWidget(self.headYawAxis, 60)
        #
        line = ThUiSeparationLine('V')
        layout3_1.addWidget(line)
        #
        self.headYawDir = ThUiRadioButtonBox([n[0] for n in self.dirList], 1, 'H')
        self.headYawDir.bg.buttonClicked.connect(lambda: self.setHeadDirF(self.headYawDir))
        layout3_1.addWidget(self.headYawDir, 40)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel('roll:')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.headRollAxis = ThUiRadioButtonBox([n[0] for n in self.axisList], 2, 'H')
        self.headRollAxis.bg.buttonClicked.connect(lambda: self.setHeadAxisF(self.headRollAxis))
        layout3_1.addWidget(self.headRollAxis, 60)
        #
        line = ThUiSeparationLine('V')
        layout3_1.addWidget(line)
        #
        self.headRollDir = ThUiRadioButtonBox([n[0] for n in self.dirList], 1, 'H')
        self.headRollDir.bg.buttonClicked.connect(lambda: self.setHeadDirF(self.headRollDir))
        layout3_1.addWidget(self.headRollDir, 40)
        #
        fIndex_1 += 1
        line = ThUiSeparationLine('H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel('scale:')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.headScale = ThUiDoubleSpinBox(ecimals=1, value_=.8)
        self.headScale.editingFinished.connect(self.setHeadScaleF)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.headScale)
        #
        self.uiAxisDict = {
            self.headPitchAxis: 'headPitchAxis',
            self.headYawAxis: 'headYawAxis',
            self.headRollAxis: 'headRollAxis'}
        self.uiDirDict = {
            self.headPitchDir: 'headPitchDir',
            self.headYawDir: 'headYawDir',
            self.headRollDir: 'headRollDir'}
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.isTongue = thTrCheckBoxF('ui.toolboxes_6.live_link_face.control_tongue')
        self.isTongue.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isTongue)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        self.appBtn = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.connect')
        self.appBtn.clicked.connect(self.appF)
        layout1.addWidget(self.appBtn)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.live_link_face.key_to_key_frame')
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.apply')
        button.clicked.connect(self.keyF)
        layout1.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.bake_to_controller')
        button.clicked.connect(self.bakeToCtrlKeyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.live_link_face.create_expression')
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
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        layout2.addStretch(1)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.save')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.saveF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.load')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.loadF)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.annotation')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.annotation = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.annotation)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.ignore_value')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ignoreValue = ThUiDoubleSpinBox(ecimals=2, value_=.05)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ignoreValue)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_6.live_link_face.mirror_controller')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.l_r')
        button.clicked.connect(lambda: self.mirrorAttrF('right'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.r_l')
        button.clicked.connect(lambda: self.mirrorAttrF('left'))
        layout3.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.start')
        button.clicked.connect(lambda: ThLiveLinkFace.getExpressionF('start'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.to')
        button.setObjectName('sizeBtn_20')
        button.clicked.connect(lambda: ThLiveLinkFace.toExpressionF('start'))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.to')
        button.setObjectName('sizeBtn_20')
        button.clicked.connect(lambda: ThLiveLinkFace.toExpressionF('end'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.end')
        button.clicked.connect(lambda: ThLiveLinkFace.getExpressionF('end'))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.create')
        button.clicked.connect(self.addExWidgetF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.refresh')
        button.clicked.connect(self.createExWidgetF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.default')
        button.clicked.connect(self.defExWidgetF)
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        self.exLayout = QtWidgets.QVBoxLayout()
        self.exLayout.setContentsMargins(0, 0, 0, 0)
        self.exLayout.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(self.exLayout)
        #
        self.exWidgetList = []  # 表達式 UI 列表
        self.createExWidgetF()  # 創建表達式 UI
        self.setClassAttrDataF()  # 設定 class 參數

    @thDoUndoF
    @thGetSysMessageF
    def mirrorAttrF(self, dir):
        namespace = self.namespace.text().strip()
        ThEditArkitAnimation().mirrorAttrF(dir, namespace)
        ThLiveLinkFace.getExpressionF('start')  # 保存表達式起始姿勢

    def setClassAttrDataF(self):
        """設定 class axis, dir, scale 參數"""
        for k, v in self.uiAxisDict.items():
            setattr(ThLiveLinkFace, v, self.axisList[k.isCheckedIdF()][1])
        for k, v in self.uiDirDict.items():
            setattr(ThLiveLinkFace, v, self.dirList[k.isCheckedIdF()][1])
        self.setHeadScaleF()

    def setHeadScaleF(self):
        setattr(ThLiveLinkFace, 'headScale', self.headScale.value())

    def setHeadF(self):
        headCtrl = self.headCtrl.getDataF()
        self.headCtrlWidget.setHidden(False if headCtrl else True)
        setattr(ThLiveLinkFace, 'ctrlHead', headCtrl)

    def setHeadDirF(self, ui):
        # 設定 class
        data = self.dirList[ui.isCheckedIdF()][1]  # 獲取 ui 的值
        setattr(ThLiveLinkFace, self.uiDirDict[ui], data)

    def setHeadAxisF(self, ui):
        # 設定 ui
        mainData = self.axisList[ui.isCheckedIdF()][1]  # 獲取 ui 的值
        # 獲取其他 ui 列表與值
        otherUiList = list(self.uiAxisDict.keys())
        otherUiList.remove(ui)
        otherDataList = [self.axisList[x.isCheckedIdF()][1] for x in otherUiList]
        # 沒更改就停止
        if not mainData in otherDataList:
            return
        # 更改其他 ui 值
        indexDict = {'x': 0, 'y': 1, 'z': 2}
        appDataList = list(set(indexDict.keys()) - set(otherDataList))  # 找可用的 data
        otherUi = otherUiList[otherDataList.index(mainData)]  # 要變更的 ui
        otherUi.setCheckedF(indexDict[appDataList[0]])
        # 設定 class
        setattr(ThLiveLinkFace, self.uiAxisDict[ui], mainData)
        setattr(ThLiveLinkFace, self.uiAxisDict[otherUi], appDataList[0])

    def evaluationModeF(self, mode):
        if cmds.evaluationManager(q=True, mode=True)[0] != mode:
            cmds.evaluationManager(mode=mode)

    def loadF(self):
        filePath, filterType = QtWidgets.QFileDialog.getOpenFileName(
            self, caption='Open File', filter='JSON (*.json)')
        if not filePath:
            return
        with open(filePath, 'r') as f:
            ThLiveLinkFace.expression = json.load(f)
        # re ui
        self.createExWidgetF()

    def saveF(self):
        filePath, filterType = QtWidgets.QFileDialog.getSaveFileName(
            self, caption='Save File', filter='JSON (*.json)')
        if not filePath:
            return
        with open(filePath, 'w') as f:
            json.dump(ThLiveLinkFace.expression, f, indent=4)

    def createExWidgetF(self):
        """創建表達式 UI"""
        if self.exWidgetList:
            for n in self.exWidgetList:
                n.close()
            self.exWidgetList = []
        for i, n in enumerate(ThLiveLinkFace.expression):
            grpBox = ThUiFrameGrp()
            self.exLayout.addWidget(grpBox)
            self.exWidgetList.append(grpBox)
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
            if n['annotation']:
                label = ThUiLabelAnnotation(f"* {n['annotation']}")
                layout1.addWidget(label)
            #
            layout2 = QtWidgets.QHBoxLayout()
            layout2.setContentsMargins(0, 0, 0, 0)
            layout2.setSpacing(2 * ThUiConfig.pxSize)
            layout1.addLayout(layout2)
            #
            exId = ThUiSpinBox(value_=i)
            exId.valueChanged.connect(lambda w=exId, x=i: self.modifyExIdF(w, x))
            exId.setObjectName('sizeSpinBox_30')
            layout2.addWidget(exId)
            #
            line = ThUiSeparationLine('V')
            layout2.addWidget(line)
            #
            button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.start')
            button.clicked.connect(
                thDoUndoF(thGetSysMessageF(lambda x=i: ThLiveLinkFace.toExpressionListF('start', x))))
            layout2.addWidget(button)
            #
            button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.end')
            button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda x=i: ThLiveLinkFace.toExpressionListF('end', x))))
            layout2.addWidget(button)
            #
            line = ThUiSeparationLine('V')
            layout2.addWidget(line)
            #
            button = ThUiAppPushButton(tr_key='ui.toolboxes_6.live_link_face.del')
            button.setObjectName('sizeBtn_45')
            button.clicked.connect(partial(self.delExWidgetF, i))
            layout2.addWidget(button)

    def defExWidgetF(self):
        ThLiveLinkFace.defExpressionF()
        # re ui
        self.createExWidgetF()

    def modifyExIdF(self, newIndex, index):
        data = ThLiveLinkFace.expression
        len_ = len(data) - 1
        if newIndex > len_ or newIndex == index:
            return
        data[newIndex], data[index] = data[index], data[newIndex]
        ThLiveLinkFace.expression = data
        # re ui
        self.createExWidgetF()

    def addExWidgetF(self):
        # add data
        ThLiveLinkFace.addExpressionF(
            self.annotation.text(),
            self.ignoreValue.value())
        # re ui
        self.createExWidgetF()

    def delExWidgetF(self, index):
        ThLiveLinkFace.delExpressionF(index)
        # re ui
        self.createExWidgetF()

    @thDoUndoF
    @thGetSysMessageF
    def bakeToCtrlKeyF(self):
        if ThLiveLinkFace.isApp:
            ThLiveLinkFace.endF()
            setKeyText(self.appBtn, 'ui.toolboxes_6.live_link_face.connect', 'text')
        ThLiveLinkFace.bakeToCtrlKeyF(
            self.namespace.text().strip())

    @thDoUndoF
    @thGetSysMessageF
    def keyF(self):
        if ThLiveLinkFace.isApp:
            ThLiveLinkFace.endF()
            setKeyText(self.appBtn, 'ui.toolboxes_6.live_link_face.connect', 'text')
        ThLiveLinkFace.keyF(
            self.namespace.text().strip())

    def appF(self):
        # 判斷是否創建控制器
        isAttrList = [x for x in ThEditArkit.attrTongueList if not cmds.objExists(f'{x}_ARKIT_ctrl')]
        if isAttrList:
            result = QtWidgets.QMessageBox.question(
                self, 'Check',
                tr('ui.toolboxes_6.live_link_face.the_required_controller_is_missing_in_the_scene'),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
            if result == QtWidgets.QMessageBox.Yes:
                for i, n in enumerate(isAttrList):
                    rcc = ThRigCreateCtrl(f'{n}_ARKIT', 'right')
                    txtList = thCreateTxtF(n, [rcc.mainGrp], .7)
                    cmds.move(1.456396, -0.150942, 0, txtList, r=True)
                    cmds.move(0, i, 0, rcc.mainGrp)
            else:
                return
        cmds.playbackOptions(e=True, playbackSpeed=1, maxPlaybackSpeed=0)  # 實時撥放速度
        if ThLiveLinkFace.isApp:
            ThLiveLinkFace.endF()
            setKeyText(self.appBtn, 'ui.toolboxes_6.live_link_face.connect', 'text')
        else:
            port = self.port.value()
            if len(str(port)) != 5:
                cmds.warning(tr('ui.toolboxes_6.live_link_face.port_must_be_5_digits'))
                return
            # 執行
            if ThLiveLinkFace.appF(
                    port,
                    self.namespace.text().strip(),
                    self.startFrame.value(),
                    self.isTongue.isChecked()):
                setKeyText(self.appBtn, 'ui.toolboxes_6.live_link_face.stop', 'text')


class ThUiObjAverager(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.obj_averager.objs_averager', check=check)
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
        label = thTrLabelF('ui.toolboxes_6.obj_averager.axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.axial = ThUiCheckBox([n[0] for n in self.axialList], [True, True, True], 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.obj_averager.select_obj_apply')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.applyF)))
        layout1.addWidget(button)

    def applyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        axialList = ['x', 'y', 'z']
        doAxialList = [axialList[_i] for _i, _a in enumerate(self.axial.isCheckedListF()) if _a]
        #
        averager = ThObjAverager(
            selectList,
            axisList=doAxialList)
        averager.averageF()


class ThUiToolBoxTexturePathSwitcher(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_6.texture_path_switcher.texture_path_switcher', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.texture_path_switcher.switch')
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
        label = QtWidgets.QLabel('system:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.system = QtWidgets.QLineEdit()
        self.system.setText('ThTexturePathSwitcher_data')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.system)
        #
        fIndex += 1
        label = QtWidgets.QLabel('old prefix:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.oldPrefix = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.oldPrefix)
        #
        fIndex += 1
        label = QtWidgets.QLabel('new prefix:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.newPrefix = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.newPrefix)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.texture_path_switcher.apply')
        button.clicked.connect(self.switchF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.texture_path_switcher.undo')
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
            tr_key='ui.toolboxes_6.texture_path_switcher.select_system_list_apply')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.texture_path_switcher.to_old')
        button.clicked.connect(lambda: self.undoF('old'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.texture_path_switcher.to_new')
        button.clicked.connect(lambda: self.undoF('new'))
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def undoF(self, mode):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        ThTexturePathSwitcher.undoF(selectList, mode)

    @thDoUndoF
    @thGetSysMessageF
    def switchF(self):
        tps = ThTexturePathSwitcher(self.system.text())
        tps.switchF(
            oldPrefix=self.oldPrefix.text(),
            newPrefix=self.newPrefix.text())


class ThUiToolBoxEditAdv(ThUiToolBox):
    jointList = [
        'AnklemiddleSlider0{}', 'AnklemiddleSlider1{}', 'AnklemiddleSlider2{}',
        'AnklemiddleSlider3{}', 'ElbowmiddleSlider0{}', 'ElbowmiddleSlider2{}',
        'HipmiddleSlider0{}', 'HipmiddleSlider1{}', 'HipmiddleSlider2{}',
        'HipmiddleSlider3{}', 'IndexFinger1middleSlider0{}', 'IndexFinger1middleSlider1{}',
        'IndexFinger1middleSlider2{}', 'IndexFinger1middleSlider3{}',
        'IndexFinger2middleSlider0{}', 'IndexFinger2middleSlider1{}',
        'IndexFinger2middleSlider2{}', 'IndexFinger2middleSlider3{}',
        'IndexFinger3middleSlider0{}', 'IndexFinger3middleSlider1{}',
        'IndexFinger3middleSlider2{}', 'IndexFinger3middleSlider3{}',
        'KneemiddleSlider0{}', 'KneemiddleSlider2{}', 'MiddleFinger1middleSlider0{}',
        'MiddleFinger1middleSlider1{}', 'MiddleFinger1middleSlider2{}',
        'MiddleFinger1middleSlider3{}', 'MiddleFinger2middleSlider0{}',
        'MiddleFinger2middleSlider1{}', 'MiddleFinger2middleSlider2{}',
        'MiddleFinger2middleSlider3{}', 'MiddleFinger3middleSlider0{}',
        'MiddleFinger3middleSlider1{}', 'MiddleFinger3middleSlider2{}',
        'MiddleFinger3middleSlider3{}', 'PinkyFinger1middleSlider0{}',
        'PinkyFinger1middleSlider1{}', 'PinkyFinger1middleSlider2{}',
        'PinkyFinger1middleSlider3{}', 'PinkyFinger2middleSlider0{}',
        'PinkyFinger2middleSlider1{}', 'PinkyFinger2middleSlider2{}',
        'PinkyFinger2middleSlider3{}', 'PinkyFinger3middleSlider0{}',
        'PinkyFinger3middleSlider1{}', 'PinkyFinger3middleSlider2{}',
        'PinkyFinger3middleSlider3{}', 'RingFinger1middleSlider0{}',
        'RingFinger1middleSlider1{}', 'RingFinger1middleSlider2{}',
        'RingFinger1middleSlider3{}', 'RingFinger2middleSlider0{}',
        'RingFinger2middleSlider1{}', 'RingFinger2middleSlider2{}',
        'RingFinger2middleSlider3{}', 'RingFinger3middleSlider0{}',
        'RingFinger3middleSlider1{}', 'RingFinger3middleSlider2{}',
        'RingFinger3middleSlider3{}', 'ShouldermiddleSlider0{}',
        'ShouldermiddleSlider1{}', 'ShouldermiddleSlider2{}',
        'ShouldermiddleSlider3{}', 'ThumbFinger2middleSlider0{}',
        'ThumbFinger2middleSlider1{}', 'ThumbFinger2middleSlider2{}',
        'ThumbFinger2middleSlider3{}', 'ThumbFinger3middleSlider0{}',
        'ThumbFinger3middleSlider1{}', 'ThumbFinger3middleSlider2{}',
        'ThumbFinger3middleSlider3{}', 'ToesmiddleSlider0{}',
        'ToesmiddleSlider1{}', 'ToesmiddleSlider2{}',
        'ToesmiddleSlider3{}', 'WristmiddleSlider0{}',
        'WristmiddleSlider1{}', 'WristmiddleSlider2{}', 'WristmiddleSlider3{}']
    #
    defCv = [
        'MiddleFinger1{}_middleProfile', 'MiddleFinger2{}_middleProfile',
        'MiddleFinger3{}_middleProfile', 'RingFinger1{}_middleProfile',
        'RingFinger2{}_middleProfile', 'RingFinger3{}_middleProfile',
        'Shoulder{}_middleProfile', 'Elbow{}_middleProfile',
        'ThumbFinger2{}_middleProfile', 'Wrist{}_middleProfile',
        'ThumbFinger3{}_middleProfile', 'IndexFinger3{}_middleProfile',
        'IndexFinger2{}_middleProfile', 'IndexFinger1{}_middleProfile',
        'Hip{}_middleProfile', 'Ankle{}_middleProfile', 'Knee{}_middleProfile',
        'Toes{}_middleProfile', 'PinkyFinger1{}_middleProfile',
        'PinkyFinger2{}_middleProfile', 'PinkyFinger3{}_middleProfile']

    def __init__(self, parent=None, check=False):
        super().__init__(
            label='edit ADV', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.edit_adv.mirror_slider_value')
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
        label = thTrLabelF('ui.toolboxes_6.edit_adv.direction')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.lrList = [['L -> R', '_R'], ['R -> L', '_L']]
        self.lr = ThUiRadioButtonBox([x[0] for x in self.lrList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.lr)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_adv.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_6.edit_adv.select_middleprofile')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.edit_adv.apply')
        button.clicked.connect(self.selectMiddleProfileF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def selectMiddleProfileF(self):
        selectList = [x.format(lr) for x in self.defCv for lr in ['_L', '_R']]
        selectList = [x for x in selectList if cmds.objExists(x)]
        cmds.select(selectList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        mode = self.lrList[self.lr.isCheckedIdF()][1]
        #
        mirrirLr = '_R' if '_L' == mode else '_L'
        #
        for j in self.jointList:
            getJoint = j.format(mirrirLr)
            setJoint = j.format(mode)
            if cmds.objExists(getJoint) and cmds.objExists(setJoint):
                cmds.setAttr(f'{setJoint}.slide', cmds.getAttr(f'{getJoint}.slide'))


class ThUiToolBoxVlSys(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='vl system', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.vl_sys.create_vl')
        button.clicked.connect(self.createVlF)
        layout1.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_6.vl_sys.apply_constraint_based_on_skin_weight')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.funcComboBox = ThUiComboBox()
        self.setFuncListF()
        layout2.addWidget(self.funcComboBox)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_6.vl_sys.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.appFuncListOpenF)
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def appFuncListOpenF(self):
        index = self.funcComboBox.currentIndex()
        eval(self.funcList[index][1])

    def setFuncListF(self):
        self.funcList = [
            ['ui.toolboxes_6.vl_sys.use_vl_system_to_apply_parent_constraint_based_o',
                'ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="parent").applyConstraintsF()',
                ''],
            ['ui.toolboxes_6.vl_sys.use_vl_system_to_apply_point_constraint_based_on',
                'ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="point").applyConstraintsF()',
                ''],
            ['ui.toolboxes_6.vl_sys.use_vl_system_to_apply_rotate_constraint_based_o',
                'ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="rotate").applyConstraintsF()',
                ''],
            ['ui.toolboxes_6.vl_sys.use_vl_system_to_apply_scale_constraint_based_on',
                'ThVlSysSkinDrivenConstraint(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1], conMode="scale").applyConstraintsF()',
                ''], ]
        for label in self.funcList:
            addLabelItem(self.funcComboBox, label[0])
        self.funcComboBox.setInputMaxWidthF()

    @thDoUndoF
    @thGetSysMessageF
    def createVlF(self):
        ThVtxLocator().createVlF()



