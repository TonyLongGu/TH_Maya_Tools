# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_5.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox
from .toolboxes_1 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_2 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_3 import *  # noqa: F401,F403  # 前一段的基底類別
from .toolboxes_4 import *  # noqa: F401,F403  # 前一段的基底類別

class ThUiToolBoxDynCtrl(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='dynamics ctrl', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.dyn_ctrl.create_controller')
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
        label = thTrLabelF('ui.toolboxes_5.dyn_ctrl.type')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.objTypeList = [['cloth', 'cloth'], ['hair', 'hair'], ['nucleus', 'nucleus']]
        self.objType = ThUiRadioButtonBox(
            [n[0] for n in self.objTypeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.objType)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.dyn_ctrl.quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.quantity = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.quantity)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.dyn_ctrl.glyph')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.fontComboBox = ThUiFontComboBox()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.fontComboBox)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.dyn_ctrl.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.dyn_ctrl.select_specified_category_under_hierarchy')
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
        button = ThUiAppPushButton('nCloth')
        button.clicked.connect(lambda: self.selTypApplyF('nCloth'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('hairSys')
        button.clicked.connect(lambda: self.selTypApplyF('hairSystem'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('nucleus')
        button.clicked.connect(lambda: self.selTypApplyF('nucleus'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('nRigid')
        button.clicked.connect(lambda: self.selTypApplyF('nRigid'))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.dyn_ctrl.connect_object')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.dyn_ctrl.select_dyn_nodes_and_ctrl_apply')
        button.clicked.connect(self.connectApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def selTypApplyF(self, type):
        ThDynamicsCtrl.selectTypeF(type)

    @thDoUndoF
    @thGetSysMessageF
    def connectApplyF(self):
        ThConnDynNode(cmds.ls(sl=True))

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        dynCtrl = ThDynamicsCtrl(
            self.objTypeList[self.objType.isCheckedIdF()][1],
            self.fontComboBox.currentFont().family())
        dynCtrl.createF(self.quantity.value())


class ThUiToolBoxRand(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.rand.random_toolset', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/TLXVpnLoers')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.rand.random_selection')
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
        label = thTrLabelF('ui.toolboxes_5.rand.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sInputList = ThUiLineBoxList(ifShowHideButton=False, flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sInputList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sQuantity = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sQuantity)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.rand.apply')
        button.clicked.connect(self.sApplyF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.rand.currently_select')
        button.clicked.connect(self.sFilterF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.rand.no_select')
        button.clicked.connect(self.sNewF)
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.rand.random_value_setting')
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
        label = thTrLabelF('ui.toolboxes_5.rand.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aInputList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aInputList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aAttrList = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aAttrList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.max_min')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.aMin = ThUiDoubleSpinBox(value_=0)
        layout3.addWidget(self.aMin)
        #
        self.aMax = ThUiDoubleSpinBox(value_=10)
        layout3.addWidget(self.aMax)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.rand.apply')
        button.clicked.connect(self.aApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.rand.random_filter_merge_two_lists')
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
        label = thTrLabelF('ui.toolboxes_5.rand.list_1')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.combineInputList1 = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.combineInputList1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.list_2')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.combineInputList2 = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.combineInputList2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.rand.quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.combineQuantity = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.combineQuantity)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.rand.apply')
        button.clicked.connect(self.combineApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def combineApplyF(self):
        thIntegrationListF(
            self.combineInputList1.getDataF(), self.combineInputList2.getDataF(),
            self.combineQuantity.value())

    @thDoUndoF
    @thGetSysMessageF
    def aApplyF(self):
        thRandDataF(
            self.aInputList.getDataF(), self.aAttrList.getDataF(), self.aMin.value(),
            self.aMax.value())

    @thDoUndoF
    @thGetSysMessageF
    def sFilterF(self):
        cmds.select(self.rs.newList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def sNewF(self):
        cmds.select(self.rs.oldList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def sApplyF(self):
        self.rs = ThRandSelect(
            self.sInputList.getDataF(), self.sQuantity.value())


class ThUiToolBoxEditBlendShape(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='bs: edit blend shape', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/8UFFrqB8OCE')
        parent.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.export_bs')
        button.clicked.connect(lambda: self.reBsNodeAppF('exp'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.import_bs')
        button.clicked.connect(lambda: self.reBsNodeAppF('inp'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.reset_bs')
        button.clicked.connect(lambda: self.reBsNodeAppF('re'))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.edit_blend_shape.get_model_without_deformation_effects')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.select_model_apply')
        button.clicked.connect(self.ndApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.edit_blend_shape.rebuild')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.select_model_apply')
        button.clicked.connect(self.reApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.edit_blend_shape.create')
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
        #
        self.crIfDelHis = thTrCheckBoxF('ui.toolboxes_5.edit_blend_shape.delete_history')
        layout2.addWidget(self.crIfDelHis, 40)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.select_add_mdl_apply')
        button.clicked.connect(self.createBlendShapeF)
        layout2.addWidget(button, 60)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.edit_blend_shape.add')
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
        label = thTrLabelF('ui.toolboxes_5.edit_blend_shape.out_mesh')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addInputMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addInputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.edit_blend_shape.out_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addInputNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addInputNode)
        self.addInputMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.addInputNode))
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.select_add_mdl_apply')
        button.clicked.connect(self.addApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.edit_blend_shape.reduce')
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
        #
        self.difIfCopy = thTrCheckBoxF('ui.toolboxes_5.edit_blend_shape.copy_model')
        layout2.addWidget(self.difIfCopy, 40)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.edit_blend_shape.select_sequentially_base_start_end_apply')
        button.clicked.connect(self.differenceApplyF)
        layout2.addWidget(button, 60)

    @thDoUndoF
    @thGetSysMessageF
    def reBsNodeAppF(self, mode):
        app = {
            'exp': "ThResetBlendShape().exportF(cmds.ls(sl=True))",
            'inp': "ThResetBlendShape().importF()",
            're': "ThResetBlendShape().resetF(cmds.ls(sl=True))"}
        eval(app[mode])
        sys.stdout.write(tr('ui.toolboxes_5.edit_blend_shape.apply_done'))

    @thDoUndoF
    @thGetSysMessageF
    def reApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        for n in selectList:
            ThEditBlendShape.resetBlendShapeF(n)
        cmds.select(selectList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def createBlendShapeF(self):
        ThEditBlendShape.createBlendShapeF(
            delHis=self.crIfDelHis.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def ndApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        newMeshList = ThEditBlendShape.baseShapeF(selectList)
        cmds.select(newMeshList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def addApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThEditBlendShape.addF(
            self.addInputNode.getDataF(), self.addInputMesh.getDataF(), selectList)

    @thDoUndoF
    @thGetSysMessageF
    def differenceApplyF(self):
        selectList = cmds.ls(sl=True)
        if len(selectList) < 3:
            return
        ThEditBlendShape.differenceF(
            selectList[0], selectList[1], selectList[2], self.difIfCopy.isChecked())


class ThUiToolBoxWrapBs(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.wrap_bs.bs_match_target_and_connect_attributes', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/u8HPfqAWXik')
        parenr.addWidget(self)
        #
        self.ebsw = None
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
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        layout2.addStretch(1)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.load')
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
        label = thTrLabelF('ui.toolboxes_5.wrap_bs.out_models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.outMeshList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.outMeshList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.wrap_bs.inp_model')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.wrapInputMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.wrapInputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.wrap_bs.inp_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.wrapInputNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.wrapInputNode)
        self.wrapInputMesh.inputButton.clicked.connect(
            lambda: self.sbsInBsNodeF(self.wrapInputNode, True))
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.wrap_bs.inp_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.wrapAttrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.wrapAttrList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.wrap_bs.wrap_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.wrapModeList = [
            ['wrap', 'wrap'],
            ['proximityWrap', 'proximityWrap'],
            ['blendShape', 'blendShape'],
            ['customize', 'customize']]
        self.wrapMode = ThUiRadioButtonBox([n[0] for n in self.wrapModeList], 0, 'V')
        self.wrapMode.bg.buttonClicked.connect(self.setProximityWrapW)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.wrapMode)
        #
        fIndex += 1
        self.proximityWrapW = ThUiFrameGrp()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.proximityWrapW)
        self.setProximityWrapW()
        #
        layout1_1 = QtWidgets.QVBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.proximityWrapW.setLayout(layout1_1)
        #
        label = ThUiLabelAnnotation('')
        bindCallback(label, lambda _label=label: _label.setText(
            tr('ui.toolboxes_5.wrap_bs.the_output_model_must_have_the_freeze_transforma')
            + '\n'
            + tr('ui.toolboxes_5.wrap_bs.the_correct_input_model_shape_function_standardi')),
            run_now=True)
        self.topBotton.addHelpTextF(label)
        layout1_1.addWidget(label)
        #
        self.isCorrectionBaseShape = thTrCheckBoxF('ui.toolboxes_5.wrap_bs.correction_inp_mesh_shape')
        self.isCorrectionBaseShape.setChecked(True)
        layout1_1.addWidget(self.isCorrectionBaseShape)
        #
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_5.wrap_bs.the_create_wrap_correction_is_used_for_wrap_corr')
        self.topBotton.addHelpTextF(label)
        layout1_1.addWidget(label)
        #
        layout1_2 = QtWidgets.QHBoxLayout()
        layout1_2.setContentsMargins(0, 0, 0, 0)
        layout1_2.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout1_2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.create_wrap_correction')
        button.clicked.connect(self.proximityWrapF)
        layout1_2.addWidget(button, 60)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.cancel')
        button.clicked.connect(self.cancelF)
        layout1_2.addWidget(button, 40)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.create_control')
        button.clicked.connect(self.createControlF)
        layout2.addWidget(button, 60)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.cancel_2')
        button.clicked.connect(self.cancelF)
        layout2.addWidget(button, 40)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.wrap_bs.bake_bs')
        button.clicked.connect(self.bakeBsF)
        layout1.addWidget(button)

    def setProximityWrapW(self):
        mode = self.wrapModeList[self.wrapMode.isCheckedIdF()][1]
        self.proximityWrapW.setHidden(False if mode == 'proximityWrap' else True)

    def loadF(self):
        if cmds.objExists('ThEditBlendShape_wrapF'):
            data = ThGrpSaveData('ThEditBlendShape_wrapF').getF()
            self.outMeshList.setDataF(data['newObjList'])
            self.wrapInputMesh.setDataF(data['oldObj'])
            self.wrapInputNode.setDataF(data['oldObjBs'])
            self.wrapAttrList.setDataF(data['attrList'])
        else:
            self.outMeshList.setDataF([])
            self.wrapInputMesh.setDataF('')
            self.wrapInputNode.setDataF('')
            self.wrapAttrList.setDataF([])

    @thDoUndoF
    @thGetSysMessageF
    def bakeBsF(self):
        ThEditBlendShapeWrap().bakeBsF()

    @thDoUndoF
    @thGetSysMessageF
    def cancelF(self):
        ThEditBlendShapeWrap().cancelF()

    @thDoUndoF
    @thGetSysMessageF
    def createControlF(self):
        ebsw = ThEditBlendShapeWrap(
            oldObj=self.wrapInputMesh.getDataF(),
            newObjList=self.outMeshList.getDataF(),
            oldObjBs=self.wrapInputNode.getDataF(),
            attrList=self.wrapAttrList.getDataF(),
            mode=self.wrapModeList[self.wrapMode.isCheckedIdF()][1],
            isCorrectionBaseShape=self.isCorrectionBaseShape.isChecked())
        ebsw.createControlF()

    @thDoUndoF
    @thGetSysMessageF
    def proximityWrapF(self):
        ebsw = ThEditBlendShapeWrap(
            oldObj=self.wrapInputMesh.getDataF(),
            newObjList=self.outMeshList.getDataF(),
            oldObjBs=self.wrapInputNode.getDataF(),
            attrList=self.wrapAttrList.getDataF(),
            mode=self.wrapModeList[self.wrapMode.isCheckedIdF()][1],
            isCorrectionBaseShape=self.isCorrectionBaseShape.isChecked())
        ebsw.proximityWrapF()


class ThUiToolBoxSkinWeightSetBs(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.skin_weight_set_bs.bs_set_blend_weights_based_on_skin_weights', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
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
        label = thTrLabelF('ui.toolboxes_5.skin_weight_set_bs.out_mesh')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sbwMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sbwMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.skin_weight_set_bs.out_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sbwNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sbwNode)
        self.sbwMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.sbwNode))
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_set_bs.create_joint')
        button.clicked.connect(self.sbwJointApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_set_bs.apply')
        button.clicked.connect(self.sbwApplyF)
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def sbwJointApplyF(self):
        ThEditBlendShape.isSkinWeightCreateJointF(
            mesh=self.sbwMesh.getDataF(), node=self.sbwNode.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def sbwApplyF(self):
        ThEditBlendShape.isSkinWeightF(
            mesh=self.sbwMesh.getDataF(), node=self.sbwNode.getDataF())


class ThUiToolBoxSkinWeightSplitMdl(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.skin_weight_split_mdl.bs_based_on_skin_weight_splitting_model', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/FzDRutDm6yk')
        parenr.addWidget(self)
        #
        grpBox = ThUiFrameGrp()
        self.layout.addWidget(grpBox)
        #
        self.sbsLayout1 = QtWidgets.QVBoxLayout()
        self.sbsLayout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        self.sbsLayout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(self.sbsLayout1)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        self.sbsLayout1.addLayout(layout2)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_5.skin_weight_split_mdl.step1_duplicate_a_base_model_step2_create_a_spli')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.skin_weight_split_mdl.split_quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sbsSplitPlaneQuantityList = [['2', 2], ['4', 4]]
        self.sbsSplitPlaneQuantity = ThUiRadioButtonBox(
            [n[0] for n in self.sbsSplitPlaneQuantityList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sbsSplitPlaneQuantity)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.select_copy_model_apply')
        button.clicked.connect(self.sbsSplitPlaneApplyF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_5.skin_weight_split_mdl.step3_apply_the_copy_model_skin_to_the_split_too')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.select_copy_model_and_split_mdl_apply')
        button.clicked.connect(self.sbsCopyWeightF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_5.skin_weight_split_mdl.step4_blend_the_model_to_be_split_to_the_base_mo')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = QtWidgets.QLabel('mesh:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sbsMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sbsMesh)
        #
        fIndex += 1
        label = QtWidgets.QLabel('blend node:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sbsNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sbsNode)
        self.sbsMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.sbsNode, True))
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.skin_weight_split_mdl.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrName = ThUiLineBoxAttr(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrName)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        self.sbsLayout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.create_button')
        button.clicked.connect(self.sbsApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.undo_weight')
        button.clicked.connect(self.sbsReApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.split_and_copy')
        button.clicked.connect(self.sbsSplitApplyF)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        self.sbsLayout1.addWidget(line)
        #
        self.sbsWidget = None
        #
        grpBox = QtWidgets.QGroupBox('{ smooth weight }')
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
        label = QtWidgets.QLabel('value/ loop:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.smoothWeight = ThUiDoubleSpinBox(value_=1)
        layout3.addWidget(self.smoothWeight)
        #
        self.smoothQuantity = ThUiSpinBox(1)
        layout3.addWidget(self.smoothQuantity)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.skin_weight_split_mdl.select_obj_apply')
        button.clicked.connect(self.smoothApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def sbsCopyWeightF(self):
        sel = cmds.ls(sl=True)
        csaw = ThCopySkinAndWeight([sel[-1]], sel[:-1])
        csaw.copySkinF()
        csaw.copyWeightF()
        csaw.setMaxInfluencesF()

    @thDoUndoF
    @thGetSysMessageF
    def sbsSplitPlaneApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        smtb = ThSplitMeshPlane(
            selectList[0],
            self.sbsSplitPlaneQuantityList[self.sbsSplitPlaneQuantity.isCheckedIdF()][1])
        smtb.createPlaneF()

    def sbsApplyF(self):
        spbs = ThSkinSplitBlendShape(
            self.sbsMesh.getDataF(), self.sbsNode.getDataF())
        #
        if self.sbsWidget:
            self.sbsWidget.close()
            self.sbsWidget = None
        #
        self.sbsWidget = ThUiFrameGrp()
        self.sbsLayout1.addWidget(self.sbsWidget)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.sbsWidget.setLayout(layout1)
        for i, n in enumerate(spbs.data[0]):
            button = ThUiAppPushButton(n)
            button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda i=i: spbs.setWeightF(i))))
            layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def sbsReApplyF(self):
        spbs = ThSkinSplitBlendShape(
            self.sbsMesh.getDataF(), self.sbsNode.getDataF())
        spbs.reWeightF()

    @thDoUndoF
    @thGetSysMessageF
    def sbsSplitApplyF(self):
        spbs = ThSkinSplitBlendShape(
            self.sbsMesh.getDataF(), self.sbsNode.getDataF(), self.attrName.getDataF())
        spbs.splitCopyF()

    @thDoUndoF
    @thGetSysMessageF
    def smoothApplyF(self):
        ThEditSkinWeightSmooth(
            list_=cmds.ls(sl=True), quantity=self.smoothQuantity.value(),
            value=self.smoothWeight.value())


class ThUiToolBoxDynCommon(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.dyn_common.animation_toolset', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/Ld6jkp1tFEE')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox('play blast')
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
        label = thTrLabelF('ui.toolboxes_5.dyn_common.start_end')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.playStart = ThUiSpinBox(value_=0)
        layout3.addWidget(self.playStart, 30)
        #
        self.playEnd = ThUiSpinBox(value_=80)
        layout3.addWidget(self.playEnd, 30)
        #
        button = ThUiAppPushButton('get')
        button.clicked.connect(self.playBlastGetF)
        layout3.addWidget(button, 20)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.dyn_common.apply')
        button.clicked.connect(self.playBlastApplyF)
        layout3.addWidget(button, 20)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.dyn_common.toolset')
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
        self.funcComboBox = ThUiComboBox()
        self.setFuncListF()
        layout1.addWidget(self.funcComboBox)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.dyn_common.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.appFuncListOpenF)
        layout1.addWidget(button)
        #
        self.toolsetButton = ThUiAppPushButton('?')
        self.toolsetButton.setObjectName('sizeBtn_10')
        self.toolsetButton.clicked.connect(self.appFuncListOpenHelpF)
        layout1.addWidget(self.toolsetButton)

    def playBlastGetF(self):
        staet = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        self.playStart.setValue(staet)
        self.playEnd.setValue(end)

    @thDoUndoF
    @thGetSysMessageF
    def playBlastApplyF(self):
        thPlayBlastF(
            self.playStart.value(), self.playEnd.value())

    def appFuncListOpenHelpF(self):
        index = self.funcComboBox.currentIndex()
        http = self.funcList[index][2]
        if http:
            webbrowser.open(http)
        else:
            cmds.warning('no demo videos yet!')

    @thDoUndoF
    @thGetSysMessageF
    def appFuncListOpenF(self):
        index = self.funcComboBox.currentIndex()
        eval(self.funcList[index][1])

    def setFuncListF(self):
        self.funcList = [
            ['ui.toolboxes_5.dyn_common.interactive_play_direct_apply', 'thInteractivePlaybackF()',
                'https://youtu.be/2UJCPIuiuQQ'], ['ui.toolboxes_5.dyn_common.disconnect_select_mechanics_node_from_solver_cho',
                'thDisconnectHairNucleusF(cmds.ls(sl=True))', ''],
            ['ui.toolboxes_5.dyn_common.batch_create_solvers_select_mechanics_node_apply',
                'thAssignNSolverF(cmds.ls(sl=True))', 'https://youtu.be/2-sOeADy8YA'],
            ['ui.toolboxes_5.dyn_common.delete_unused_solvers_direct_apply', 'thDeleteNotNucleusF()',
                'https://youtu.be/llwLVoJEkR8'],
            ['ui.toolboxes_5.dyn_common.print_name_of_solver_used_choose_mechanics_node',
                'thPrintUseNucleusF()', ''],
            ['ui.toolboxes_5.dyn_common.set_hik_ik_attr_direct_apply', 'ThSetHIKAttr.setArmIkF()', ''],
            ['ui.toolboxes_5.dyn_common.batch_key_attr_to_frame_select_objects_and_attr',
                'thBatchSetKeyToFrameF()', 'https://youtu.be/LCPMf19BtDs'], ['ui.toolboxes_5.dyn_common.move_specified_attr_out_of_animation_layer_selec',
                'thReAnimAttrAppF()', 'https://youtu.be/yh_tWoOV_Fs']]
        for label in self.funcList:
            addLabelItem(self.funcComboBox, label[0])
        self.funcComboBox.setInputMaxWidthF()


class ThUiToolBoxFields(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.fields.disturbance_field', check=check)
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
        label = thTrLabelF('ui.toolboxes_5.fields.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.fields.node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.dynNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.dynNode)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.fields.controller')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrl)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.fields.select_model_apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        thFieldTurbulenceF(
            cmds.ls(sl=True), self.ctrl.getDataF(), self.dynNode.getDataF(), self.addLabel.text())


class ThUiToolBoxExtrudeJoint(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.extrude_joint.musculoskeletal_system', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.extrude_joint.step_1_create_joint')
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
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.out_joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpJoint = ThUiLineBox(False)
        self.inpJoint.inputButton.clicked.connect(self._inJointF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpJoint)
        #
        fIndex += 1
        self.quantityWidget = ThUiFrameGrp()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.quantityWidget)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.quantityWidget.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.quantity')
        layout2_1.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.quantityList = [['1', 1], ['2', 2]]
        self.quantity = ThUiRadioButtonBox(
            [n[0] for n in self.quantityList], 0, 'H')
        self.quantity.bg.buttonClicked.connect(self._setIsParentF)
        layout2_1.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.quantity)
        #
        fIndex += 1
        self.toFather = QtWidgets.QCheckBox('1 parent to father')
        self.toFather.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.toFather)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.new_joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.newJointList = ThUiLineBoxList(False)
        self.newJointList.inputButton.clicked.connect(self._inJointListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.newJointList)
        #
        fIndex += 1
        self.button1 = ThUiAppPushButton(tr_key='ui.toolboxes_5.extrude_joint.apply')
        self.button1.clicked.connect(self.apply1F)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.button1)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('all')
        button.clicked.connect(lambda: self.selectJointModeF('all'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.selectJointModeF('1'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('2')
        button.clicked.connect(lambda: self.selectJointModeF('2'))
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.extrude_joint.step_2_create_the_controller')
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
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshList = ThUiLineBoxList(False)
        self.meshList.inputButton.clicked.connect(self.setInputMeshListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.meshList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.ctrl_size')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlSize = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlSize)
        #
        fIndex += 1
        self.button2 = ThUiAppPushButton(tr_key='ui.toolboxes_5.extrude_joint.apply')
        self.button2.clicked.connect(self.apply2F)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.button2)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        button = ThUiAppPushButton('ctrl')
        button.clicked.connect(lambda: self.selectJointModeF('ctrl'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.extrude_joint.step_3_edit_weight')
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
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.weightJointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.weightJointList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.extrude_joint.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.weightMeshList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.weightMeshList)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.editWeightWidget = None
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.extrude_joint.create_edit_list')
        button.clicked.connect(partial(self.setEditWeightButtonF, layout1))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.extrude_joint.apply_soft_to_weight')
        button.clicked.connect(self.softToWeightF)
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.extrude_joint.auxiliary_function')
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
        #
        button = ThUiAppPushButton('paint\ntool')
        button.clicked.connect(self.paintF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('mirror\njoint')
        button.clicked.connect(self.mirrorJointF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('mirror\nweight')
        button.clicked.connect(cmds.MirrorSkinWeightsOptions)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('reset system data')
        button.clicked.connect(lambda: ThExtrudeJoint().resetSysDataF())
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def mirrorJointF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        # 解除父子關系
        ThReconstructionParent(selectList).applyF()
        #
        newJoint = thMirrorJointF(joints=selectList, axial='x')
        # delete constrain
        thDeleteConstrainNodeF(newJoint)
        # 重做父子關係
        ThReconstructionParent().applyF()

    @thDoUndoF
    @thGetSysMessageF
    def paintF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        cmds.select(
            cmds.polyListComponentConversion(selectList, tv=True), r=True)
        cmds.ArtPaintSkinWeightsToolOptions()

    @thDoUndoF
    @thGetSysMessageF
    def softToWeightF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        meshList = self.weightMeshList.getDataF()
        jointList = self.weightJointList.getDataF()
        # get sys
        dict_ = readNotesF('extrude_data') or {}
        for j in jointList:
            father = dict_[j]
            ThLockJointWeight(meshList + [j, father], 'lock')
            #
            cmds.select(selectList, r=True)
            ThSoftToSkin(j, selectList).applyF()

    def setEditWeightButtonF(self, layout1):
        if self.editWeightWidget:
            self.editWeightWidget.close()
        self.editWeightWidget = ThUiFrameGrp()
        layout1.addWidget(self.editWeightWidget)
        #
        layout2 = QtWidgets.QVBoxLayout()
        layout2.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        self.editWeightWidget.setLayout(layout2)
        #
        meshList = self.weightMeshList.getDataF()
        jointList = self.weightJointList.getDataF()
        # get sys
        dict_ = readNotesF('extrude_data') or {}
        for j in jointList:
            # find father
            father = dict_[j]
            #
            layout3 = QtWidgets.QHBoxLayout()
            layout3.setContentsMargins(0, 0, 0, 0)
            layout3.setSpacing(2 * ThUiConfig.pxSize)
            layout2.addLayout(layout3)
            #
            button = ThUiAppPushButton(j)
            # button.clicked.connect(lambda x, j=j, f=father: ThLockJointWeight(meshList+[j,f], 'lock'))
            button.clicked.connect(partial(self._lockJointWeightF, meshList + [j, father], 'lock'))
            layout3.addWidget(button)
            #
            button = ThUiAppPushButton('soft')
            # button.clicked.connect(lambda x, j=j: SoftToSkin(j, cmds.ls(sl=True)).applyF())
            button.clicked.connect(partial(self._SoftToSkinF, j))
            layout3.addWidget(button)

    def _lockJointWeightF(self, list_, mode):
        ThLockJointWeight(list_, mode)

    def _SoftToSkinF(self, joint):
        ThSoftToSkin(joint, cmds.ls(sl=True)).applyF()

    def setInputMeshListF(self):
        selectList = cmds.ls(sl=True)
        self.weightMeshList.setDataF(selectList)

    @thDoUndoF
    @thGetSysMessageF
    def apply2F(self):
        self.ej_cls.rigF(
            self.ctrlSize.value(), self.meshList.getDataF())
        setKeyText(self.button2, 'ui.toolboxes_5.extrude_joint.apply_format', 'text', p0=self.inpJoint.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def selectJointModeF(self, mode):
        applyDict = {
            'all': 'self.ej_cls.new_joint', '1': 'self.ej_cls.new_joint[0]',
            '2': 'self.ej_cls.new_joint[1]', 'ctrl': 'self.ej_cls.ctrl_list'}
        cmds.select(eval(applyDict[mode]), r=True)

    @thDoUndoF
    @thGetSysMessageF
    def apply1F(self):
        inpJoint = self.inpJoint.getDataF()
        self.ej_cls = ThExtrudeJoint(
            inpJoint, self.quantityList[self.quantity.isCheckedIdF()][1],
            self.newJointList.getDataF(), self.toFather.isChecked())
        self.ej_cls.createJointF()
        #
        setKeyText(self.button1, 'ui.toolboxes_5.extrude_joint.apply_format', 'text', p0=inpJoint)
        # joint list to new joint ui
        self.newJointList.setDataF(self.ej_cls.newJoint)
        self.weightJointList.setDataF(self.ej_cls.newJoint)
        self._inJointListF()

    def _setIsParentF(self):
        hidden = False if self.quantityList[self.quantity.isCheckedIdF()][1] == 1 else True
        self.toFather.setHidden(hidden)

    def _inJointListF(self):
        newJointList = self.newJointList.getDataF()
        if not newJointList:
            return
        self.quantityWidget.hide()
        if len(newJointList) == 1:
            self.toFather.show()
        else:
            self.toFather.hide()

    def _inJointF(self):
        """Input 目標骨骼"""
        self.newJointList.setDataF([])
        self._resetF()

    def _resetF(self):
        """重置參數"""
        self._showWidgetF()
        self._clearButtonTextF()

    def _showWidgetF(self):
        """顯示小部件"""
        self.quantityWidget.show()
        self._setIsParentF()

    def _clearButtonTextF(self):
        """清理 button text"""
        setKeyText(self.button1, 'ui.toolboxes_5.extrude_joint.apply', 'text')
        setKeyText(self.button2, 'ui.toolboxes_5.extrude_joint.apply', 'text')


class ThUiToolBoxAffectSystem(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.affect_system.affect_system', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.step_1_set_attr_name')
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
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.affect_system.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.label = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.label)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('select <')
        button.clicked.connect(lambda: self.inputLabelF('select'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('attr <')
        button.clicked.connect(lambda: self.inputLabelF('attr'))
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.step_2_create_locator')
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
        label = thTrLabelF('ui.toolboxes_5.affect_system.axis_orientation')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.axialList = [['world', 'world'], ['object', 'object']]
        self.axial = ThUiRadioButtonBox([n[0] for n in self.axialList], 1, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.axial)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.affect_system.axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aimList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.aim = ThUiRadioButtonBox([n[0] for n in self.aimList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.aim)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.affect_system.direction')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.directionList = [['+', '+'], ['-', '-']]
        self.direction = ThUiRadioButtonBox([n[0] for n in self.directionList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.direction)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.affect_system.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.refList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.refList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.affect_system.inp_ctrls')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlRefList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlRefList)
        #
        self.button2 = ThUiAppPushButton(tr_key='ui.toolboxes_5.affect_system.apply')
        self.button2.clicked.connect(self.apply2F)
        layout1.addWidget(self.button2)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.step_3_set_start_and_end')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.affect_system.start')
        button.clicked.connect(lambda: self.apply3F('start'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.affect_system.end')
        button.clicked.connect(lambda: self.apply3F('end'))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.step_4_set_system_usage_data')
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
        label = thTrLabelF('ui.toolboxes_5.affect_system.quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.useQuantityList = [['1', 1], ['2', 2], ['3', 3]]
        self.useQuantity = ThUiRadioButtonBox(
            [n[0] for n in self.useQuantityList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.useQuantity)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.affect_system.apply')
        button.clicked.connect(self.apply4F)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.edit_pose')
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
        label = thTrLabelF('ui.toolboxes_5.affect_system.accordance')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.editAccordingList = [['ui.toolboxes_5.affect_system.name_2', 'label'], ['attr', 'box']]
        self.editAccording = ThUiRadioButtonBox(
            [n[0] for n in self.editAccordingList], 0, 'H', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.editAccording)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout3)
        #
        button = ThUiAppPushButton('to start pose')
        button.clicked.connect(lambda: self.toPoseF('start'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('to end pose')
        button.clicked.connect(lambda: self.toPoseF('end'))
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.affect_system.edit_system')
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
        button = ThUiAppPushButton('select system')
        button.clicked.connect(self.selectSysF)
        layout1.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton('delete tool')
        button.clicked.connect(lambda: ThAffectSystemList())
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('check locator')
        button.clicked.connect(lambda: ThAffectSystem().checkLocRrotateF())
        layout2.addWidget(button)

    def selectSysF(self):
        if cmds.objExists('affectSystem_data'):
            cmds.select('affectSystem_data', r=True)

    @thDoUndoF
    @thGetSysMessageF
    def toPoseF(self, mode):
        attrList = [self.label.text()]
        if self.editAccordingList[self.editAccording.isCheckedIdF()][1] == 'box':
            attrList = thGetMainChannelBoxF()
        ThAffectSystem().setCtrlF(mode, attrList)

    def apply4F(self):
        self.asCls.setDataF(self.useQuantityList[self.useQuantity.isCheckedIdF()][1])
        sys.stdout.write(' Apply ok!\\n')

    def apply3F(self, mode):
        self.asCls.savePoseF(mode)
        appDict = {'start': self.asCls.startData, 'end': self.asCls.endData}
        sys.stdout.write(' {}: {}\\n'.format(mode, appDict[mode]))

    @thDoUndoF
    @thGetSysMessageF
    def apply2F(self):
        attr = self.label.text()
        # 判斷偏移植
        offset = self.directionList[self.direction.isCheckedIdF()][1]
        offsetInt = 1 if offset == '+' else -1
        # 創建 loc
        self.asCls = ThAffectSystem(
            self.refList.getDataF(), attr, self.aimList[self.aim.isCheckedIdF()][1],
            self.axialList[self.axial.isCheckedIdF()][1], offsetInt, self.ctrlRefList.getDataF())
        self.asCls.createF()
        # 如果是編輯模式
        if self.asCls.isEdit:
            # 導回列表
            self.refList.setDataF(self.asCls.objs)
            self.ctrlRefList.setDataF(self.asCls.ctrl)
            # 就修改 button 顯示方式
            setKeyText(self.button2, 'ui.toolboxes_5.affect_system.edit_format', 'text', p0=attr)
        else:
            setKeyText(self.button2, 'ui.toolboxes_5.affect_system.create_format', 'text', p0=attr)
        cmds.select(self.asCls.ctrl, r=True)

    def inputLabelF(self, mode):
        if mode == 'select':
            selectList = cmds.ls(sl=True)
            self.label.setText(selectList[0] if selectList else '')
        else:
            attrList = thGetMainChannelBoxF()
            self.label.setText(attrList[0] if attrList else '')


class ThUiToolBoxSmoothAnimCv(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.smooth_anim_cv.smooth_animation_curve', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/QCL9TFv9CgQ?t=116')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.smooth_anim_cv.smooth')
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
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.range')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sacTimeRangeList = [['ui.toolboxes_5.smooth_anim_cv.select', 'select'],
            ['ui.toolboxes_5.smooth_anim_cv.total_length', 'play']]
        self.sacTimeRange = ThUiRadioButtonBox([n[0] for n in self.sacTimeRangeList], 0, 'H', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sacTimeRange)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.smooth_loop')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sacStrength = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sacStrength)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.scale')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sacKeep = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sacKeep)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.smooth_anim_cv.select_animation_curve_apply')
        button.clicked.connect(self.sacApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.smooth_anim_cv.filter')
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
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.range')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.filterTimeRangeList = [['ui.toolboxes_5.smooth_anim_cv.select', 'select'],
            ['ui.toolboxes_5.smooth_anim_cv.total_length', 'play']]
        self.filterTimeRange = ThUiRadioButtonBox([n[0] for n in self.filterTimeRangeList], 0, 'H', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.filterTimeRange)
        #
        fIndex += 1
        label = QtWidgets.QLabel('time tolerance:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.sacTimeTolerance = ThUiDoubleSpinBox(value_=.06)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.sacTimeTolerance)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.smooth_anim_cv.select_animation_curve_apply')
        button.clicked.connect(self.filterApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.smooth_anim_cv.reset_anim_cv_limit_value_360_degrees')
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
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.range')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.reCustomTimeRangeList = [['ui.toolboxes_5.smooth_anim_cv.customize', True],
            ['ui.toolboxes_5.smooth_anim_cv.total_length', False]]
        self.reCustomTimeRange = ThUiRadioButtonBox(
            [n[0] for n in self.reCustomTimeRangeList], 1, 'H', tr_keys=True)
        self.reCustomTimeRange.bg.buttonClicked.connect(self.reSetReTimeRangeF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.reCustomTimeRange)
        #
        self.reCustomTimeRangeWidgets = ThUiFrameGrp()
        layout1.addWidget(self.reCustomTimeRangeWidgets)
        self.reSetReTimeRangeF()
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.reCustomTimeRangeWidgets.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_5.smooth_anim_cv.start_end')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rePlayStart = ThUiSpinBox(value_=1)
        layout3.addWidget(self.rePlayStart)
        #
        self.rePlayEnd = ThUiSpinBox(value_=80)
        layout3.addWidget(self.rePlayEnd)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.smooth_anim_cv.select_obj_apply')
        button.clicked.connect(self.reApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def filterApplyF(self):
        sac = ThSmoothAnimCv(self.filterTimeRangeList[self.filterTimeRange.isCheckedIdF()][1])
        sac.filterCurveF(
            timeTolerance=self.sacTimeTolerance.value())

    @thDoUndoF
    @thGetSysMessageF
    def sacApplyF(self):
        sac = ThSmoothAnimCv(self.sacTimeRangeList[self.sacTimeRange.isCheckedIdF()][1])
        sac.smoothF(
            strongValue=self.sacStrength.value(), keepValue=self.sacKeep.value())

    def reSetReTimeRangeF(self):
        result = self.reCustomTimeRangeList[self.reCustomTimeRange.isCheckedIdF()][1]
        self.reCustomTimeRangeWidgets.setHidden(not result)

    @thDoUndoF
    @thGetSysMessageF
    def reApplyF(self):
        selectList = cmds.ls(sl=True)
        timeRange = None
        if self.reCustomTimeRangeList[self.reCustomTimeRange.isCheckedIdF()][1]:
            timeRange = [self.rePlayStart.value(), self.rePlayEnd.value()]
        if selectList:
            ThBackMocapRotate(selectList, timeRange)


class ThUiToolBoxShootAttrAnim(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.shoot_attr_anim.action_recording', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/NVLqy4kd8l8')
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
        label = thTrLabelF('ui.toolboxes_5.shoot_attr_anim.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        self.attrList.setDataF(['tx', 'ty', 'tz'])
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        label = QtWidgets.QLabel('fps:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.fps = ThUiSpinBox(value_=24)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.fps)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.shoot_attr_anim.start_frame')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.startFrame = ThUiSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.startFrame)
        #
        fIndex += 1
        self.ifClear = thTrCheckBoxF('ui.toolboxes_5.shoot_attr_anim.clear_up_blank_data')
        self.ifClear.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifClear)
        #
        self.saa = ThShootAttrAnim()
        #
        self.appButton = ThUiAppPushButton(tr_key='ui.toolboxes_5.shoot_attr_anim.start_recording_select_object_apply')
        self.appButton.clicked.connect(self.applyF)
        layout1.addWidget(self.appButton)
        #
        grpBox = QtWidgets.QGroupBox('key')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.shoot_attr_anim.set_to_frame')
        button.clicked.connect(self.keyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_5.shoot_attr_anim.create_curve')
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
        label = QtWidgets.QLabel('degree:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.degreeCv = ThUiSpinBox(value_=3)
        layout3.addWidget(self.degreeCv)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.shoot_attr_anim.apply')
        button.clicked.connect(self.createCvF)
        layout3.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def createCvF(self):
        if self.saa.ifApp:
            self._endF()
        if self.saa.data:
            self.saa.createCvF(degree=self.degreeCv.value())

    @thDoUndoF
    @thGetSysMessageF
    def keyF(self):
        if self.saa.ifApp:
            self._endF()
        if self.saa.data:
            self.saa.keyF(startFrame=self.startFrame.value())
            sys.stdout.write(tr('ui.toolboxes_5.shoot_attr_anim.set_done'))

    def _endF(self):
        self.saa.endF(
            ifClearData=self.ifClear.isChecked())
        setKeyText(self.appButton, 'ui.toolboxes_5.shoot_attr_anim.start_recording_select_object_apply', 'text')
        sys.stdout.write(tr('ui.toolboxes_5.shoot_attr_anim.end_recording'))

    def applyF(self):
        if self.saa.ifApp:
            self._endF()
        else:
            selectList = cmds.ls(sl=True)
            if not selectList:
                cmds.warning(tr('ui.toolboxes_5.shoot_attr_anim.please_select_an_object_before_apply_function'))
                return
            self.saa.startF(
                obj=selectList[0], attr=self.attrList.getDataF(), fps=self.fps.value())
            #
            setKeyText(self.appButton, 'ui.toolboxes_5.shoot_attr_anim.end_recording_2', 'text')
            sys.stdout.write(tr('ui.toolboxes_5.shoot_attr_anim.start_recording'))


class ThUiToolBoxPtInpObjChangeEx(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_5.pt_inp_obj_change_ex.list_attr_driven_0_to_1_value', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/gv49R_1Nt9s')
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
        label = thTrLabelF('ui.toolboxes_5.pt_inp_obj_change_ex.out_obj_and_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.objAttr = ThUiLineBoxObjAttr(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.objAttr)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.pt_inp_obj_change_ex.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpObjList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpObjList)
        self.inpObjList.inputButton.clicked.connect(self.doClassF)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.pt_inp_obj_change_ex.attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        self.attrList.inputButton.clicked.connect(self.inpAttrListF)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_5.pt_inp_obj_change_ex.define_changes')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.pt_inp_obj_change_ex.start')
        button.clicked.connect(lambda: self.getDataF('start'))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.pt_inp_obj_change_ex.end')
        button.clicked.connect(lambda: self.getDataF('end'))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('mode:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.modeList = ['multipli', 'add']
        self.mode = ThUiRadioButtonBox([x for x in self.modeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mode)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifExpression = thTrCheckBoxF('ui.toolboxes_5.pt_inp_obj_change_ex.create_expression')
        self.ifExpression.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifExpression)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_5.pt_inp_obj_change_ex.apply')
        button.clicked.connect(self.appPrintF)
        layout1.addWidget(button)
        #
        self.pioce = None

    def inpAttrListF(self):
        if self.pioce:
            print(123)
            self.pioce.inpAttrListF(self.attrList.getDataF())

    def doClassF(self):
        self.pioce = ThPtInpObjChangeEx(
            inpObjList=self.inpObjList.getDataF(),
            attrList=self.attrList.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def appPrintF(self):
        errorText = None
        if not self.pioce:
            errorText = tr('ui.toolboxes_5.pt_inp_obj_change_ex.please_set_the_source_list_first')
        else:
            if not self.pioce.startData:
                errorText = tr('ui.toolboxes_5.pt_inp_obj_change_ex.please_define_the_starting_action_first')
            elif not self.pioce.endData:
                errorText = tr('ui.toolboxes_5.pt_inp_obj_change_ex.please_define_the_end_action_first')
        if errorText:
            cmds.warning(errorText)
            return
        self.pioce.printF(
            objAttr=self.objAttr.getDataF(),
            ifEx=self.ifExpression.isChecked(),
            mode=self.modeList[self.mode.isCheckedIdF()])

    @thDoUndoF
    @thGetSysMessageF
    def getDataF(self, mode):
        if not self.pioce:
            errorText = tr('ui.toolboxes_5.pt_inp_obj_change_ex.please_set_the_source_list_first')
            cmds.warning(errorText)
            return
        self.pioce.getDataF(mode)



