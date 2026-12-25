# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_3.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox
from .toolboxes_2 import ThUiEditCtrlColorData

class ThUiToolBoxEditCtrl(ThUiToolBox, ThUiEditCtrlColorData):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_3.edit_ctrl.controller_toolset', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/EXh0XVnD3ZQ')
        parent.addWidget(self)
        #
        global TH_TOOLS_FILE_PATH
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.edit_ctrl.create_controller')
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
        self.ctrlComboBox = ThUiComboBox()
        for label in ThUiCtrlStyleListData.getCtrlStyleListF():
            addLabelItem(self.ctrlComboBox, label[0], icon=QtGui.QIcon(f"{TH_TOOLS_FILE_PATH}/files/icons/ctrl_{label[1]}.png"))
        self.ctrlComboBox.setInputMaxWidthF()
        layout1.addWidget(self.ctrlComboBox, 70)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.edit_ctrl.apply')
        button.clicked.connect(self.createCtrlF)
        layout1.addWidget(button, 30)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.edit_ctrl.edit_controller')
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
        label = thTrLabelF('ui.toolboxes_3.edit_ctrl.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.outputList = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.outputList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel('translate:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.move = ThUiDoubleSpinBox(value_=2)
        layout3.addWidget(self.move, 31)
        #
        button = ThUiAppPushButton('x')
        button.clicked.connect(lambda: self.moveApplyF('x'))
        layout3.addWidget(button, 23)
        #
        button = ThUiAppPushButton('y')
        button.clicked.connect(lambda: self.moveApplyF('y'))
        layout3.addWidget(button, 23)
        #
        button = ThUiAppPushButton('z')
        button.clicked.connect(lambda: self.moveApplyF('z'))
        layout3.addWidget(button, 23)
        #
        fIndex += 1
        label = QtWidgets.QLabel('rotate:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rotate = ThUiDoubleSpinBox(value_=45)
        layout3.addWidget(self.rotate, 31)
        #
        button = ThUiAppPushButton('x')
        button.clicked.connect(lambda: self.rotateApplyF('x'))
        layout3.addWidget(button, 23)
        #
        button = ThUiAppPushButton('y')
        button.clicked.connect(lambda: self.rotateApplyF('y'))
        layout3.addWidget(button, 23)
        #
        button = ThUiAppPushButton('z')
        button.clicked.connect(lambda: self.rotateApplyF('z'))
        layout3.addWidget(button, 23)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.edit_ctrl.direction')
        button.clicked.connect(self.setDirF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('scale:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.scale = ThUiDoubleSpinBox(value_=2)
        layout3.addWidget(self.scale, 60)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.edit_ctrl.apply')
        button.clicked.connect(self.scaleApplyF)
        layout3.addWidget(button, 40)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.colorWidget = ThUiCtrlColor()
        self.colorWidget.colorIndex.connect(self.setColorF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.colorWidget)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.edit_ctrl.toolset')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.edit_ctrl.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.appFuncListOpenF)
        layout1.addWidget(button)
        #
        self.toolsetButton = ThUiAppPushButton('?')
        self.toolsetButton.setObjectName('sizeBtn_10')
        self.toolsetButton.clicked.connect(self.appFuncListOpenHelpF)
        layout1.addWidget(self.toolsetButton)

    def setDirF(self):
        self.move.setValue(self.move.value() * -1)
        self.rotate.setValue(self.rotate.value() * -1)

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
        self.funcList = [['ui.toolboxes_3.edit_ctrl.delete_constrain_select_objects_apply',
            'thDeleteConstrainNodeF(cmds.ls(sl=True))', 'https://youtu.be/HywzPvWLoGY'],
            ['ui.toolboxes_3.edit_ctrl.duplicate_blend_shape_from_selection_model_selec',
                'ThEditBlendShape.getSelectAttrF()', 'https://youtu.be/ka9ySGv1hxg'],
            ['ui.toolboxes_3.edit_ctrl.disconnect_restore_object_connect_1_select_objec',
                'ThDisconnectConnect("disconnectAttr_data1").switchF(cmds.ls(sl=True))',
                'https://youtu.be/0SM9BpIUFmc'],
            ['ui.toolboxes_3.edit_ctrl.disconnect_restore_object_connect_2_select_objec',
                'ThDisconnectConnect("disconnectAttr_data2").switchF(cmds.ls(sl=True))',
                'https://youtu.be/0SM9BpIUFmc'], ['ui.toolboxes_3.edit_ctrl.pass_attr_values_last_reference_object',
                'ThSetListAttrDataToSelect()', 'https://youtu.be/S2FqkO0YkKE'], ['ui.toolboxes_3.edit_ctrl.transfer_connection_last_reference_object',
                'ThDisconnectConnect().transferF(cmds.ls(sl=True)[-1], cmds.ls(sl=True)[:-1])',
                'https://youtu.be/c6vFAENWNj4'],
            ['ui.toolboxes_3.edit_ctrl.create_group_select_objects_apply',
                'cmds.select(thLocatorGrpF(cmds.ls(sl=True)), r=True)',
                'https://youtu.be/abGRupu0QJU'], ['ui.toolboxes_3.edit_ctrl.delete_up_useless_groups_in_the_hierarchy_select',
                'ThDelNoneConGrp(cmds.ls(sl=True))', 'https://youtu.be/FxrAvugQb7I'],
            ['ui.toolboxes_3.edit_ctrl.connect_locator_select_group_apply',
                'ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConLocF(False)',
                'https://youtu.be/tbGnoct9_TE'],
            ['ui.toolboxes_3.edit_ctrl.connect_locator_synchronize_hierarchy_select_gro',
                'ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConLocF(True)',
                'https://youtu.be/ZjMqBThuops'],
            ['ui.toolboxes_3.edit_ctrl.vertex_create_hair_follicles_select_vertex_apply',
                'ThVertexFollicle(cmds.ls(sl=True,fl=True)).applyF()',
                'https://youtu.be/nBQYdH7vauk'],
            ['ui.toolboxes_3.edit_ctrl.vertex_creation_locator_select_vertex_apply',
                'thVertexCreateLocF(cmds.ls(sl=True, fl=True))', 'https://youtu.be/M6mkxQUHfv8'],
            ['ui.toolboxes_3.edit_ctrl.replace_controller_shape_add_reference_object_at',
                'thReplaceCurveShapeF(cmds.ls(sl=True))', 'https://youtu.be/gDcjyGiEL4o'],
            ['ui.toolboxes_3.edit_ctrl.set_not_move_select_object_apply',
                'thSetNoAniF(cmds.ls(sl=True))', 'https://youtu.be/ORyOoqctG0M'],
            ['ui.toolboxes_3.edit_ctrl.create_joint_around_object_style_1_direct_apply',
                'ThFindVtxMaxDis(cmds.ls(sl=True,fl=True)).createF("anise")',
                'https://youtu.be/Y9SH7H3SA1M'],
            ['ui.toolboxes_3.edit_ctrl.create_joint_around_object_style_2_direct_apply',
                'ThFindVtxMaxDis(cmds.ls(sl=True,fl=True)).createF()',
                'https://youtu.be/QbZPUG4SP98'],
            ['ui.toolboxes_3.edit_ctrl.filter_transforms_with_values_select_object_appl',
                'thFilterTransformMoveF()', 'https://youtu.be/Y4z9rL8_HLc'], ['ui.toolboxes_3.edit_ctrl.duplicate_controller_and_connect_attr_connection',
                'ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConCtrlF(True,False)',
                'https://youtu.be/L0clsh8novw'], ['ui.toolboxes_3.edit_ctrl.duplicate_controller_and_connect_attr_connection_2',
                'ThDuplicateWithoutChildrenCon(cmds.ls(sl=True)).createConCtrlF(True,True)',
                'https://youtu.be/UD59sPSK7dg'], ['ui.toolboxes_3.edit_ctrl.add_weight_settings_to_object_transformation_att',
                'ThDuplicateObjConGrpWeight(cmds.ls(sl=True))', 'https://youtu.be/yiU-N5aJqjE'],
            ['ui.toolboxes_3.edit_ctrl.split_attrs_select_objects_and_attrs_apply',
                'ThSplitAttrData(mode="+")', 'https://youtu.be/NdrRwg1KJTw'],
            ['ui.toolboxes_3.edit_ctrl.split_attrs_weights_select_objects_and_attrs_app',
                'ThSplitAttrData(mode="*")', 'https://youtu.be/Wb5dQSqgkU8'],
            ['ui.toolboxes_3.edit_ctrl.create_in_between_attrs_soft_select_object_and_a',
                'ThCreateInBetweenAttr().softF()', 'https://youtu.be/SSoEFZlCqgM'],
            ['ui.toolboxes_3.edit_ctrl.create_in_between_attrs_ex_select_object_and_att',
                'ThCreateInBetweenAttr().exF()', 'https://youtu.be/HDm0dbgw7R8'],
            ['ui.toolboxes_3.edit_ctrl.reorder_objects_based_on_parent_hierarchy_select',
                'thSortByHierarchyF()', ''],
            ['ui.toolboxes_3.edit_ctrl.add_source_attributes_to_the_target_and_connect',
                'thCopyAndConnectAttributesF(cmds.ls(sl=True)[-1], thGetMainChannelBoxF(), cmds.ls(sl=True)[0])', ''],
            ['ui.toolboxes_3.edit_ctrl.convert_custom_float_attribute_to_int_select_obj',
                'ThAttrTypeConverter.convertAttributesF(cmds.ls(sl=True), thGetMainChannelBoxF(), "int")', ''],
            ['ui.toolboxes_3.edit_ctrl.convert_custom_int_attribute_to_float_select_obj',
                'ThAttrTypeConverter.convertAttributesF(cmds.ls(sl=True), thGetMainChannelBoxF(), "float")', ''],
            ['ui.toolboxes_3.edit_ctrl.add_lattice_to_model_select_model_and_lattice_ap',
                'ThDeformEdit.selConnFfdGeoF(cmds.ls(sl=True), mode="add")', ''],
            ['ui.toolboxes_3.edit_ctrl.remove_lattice_to_model_select_model_and_lattice',
                'ThDeformEdit.selConnFfdGeoF(cmds.ls(sl=True), mode="rm")', ''], ]
        for label in self.funcList:
            addLabelItem(self.funcComboBox, label[0])
        self.funcComboBox.setInputMaxWidthF()

    def createCtrlF(self):
        index = self.ctrlComboBox.currentIndex()
        thMyControllerF(
            style=ThUiCtrlStyleListData.getCtrlStyleListF()[index][1])

    @thDoUndoF
    @thGetSysMessageF
    def moveApplyF(self, xyz='x'):
        appList = cmds.ls(sl=True)
        if not appList:
            appList = self.outputList.getDataF()
        if not appList:
            return
        ThEditCvShape(appList).moveF(
            xyz, self.move.value())

    @thDoUndoF
    @thGetSysMessageF
    def rotateApplyF(self, xyz='x'):
        appList = cmds.ls(sl=True)
        if not appList:
            appList = self.outputList.getDataF()
        if not appList:
            return
        data = self.rotate.value()
        app_dict = {'x': [data, 0, 0], 'y': [0, data, 0], 'z': [0, 0, data]}
        ThEditCvShape(appList).rotateF(app_dict[xyz])

    @thDoUndoF
    @thGetSysMessageF
    def scaleApplyF(self):
        appList = cmds.ls(sl=True)
        if not appList:
            appList = self.outputList.getDataF()
        if not appList:
            return
        ThEditCvShape(appList).scaleF(self.scale.value())

    @thDoUndoF
    @thGetSysMessageF
    def setColorF(self, colorData):
        appList = cmds.ls(sl=True)
        if not appList:
            appList = self.outputList.getDataF()
        if not appList:
            return
        thSetCtrlColorF(appList, colorData)


class ThUiToolBoxRotateOrder(ThUiToolBox):
    ROTATE_ORDER_DATA = (('xyz', 0), ('yzx', 1), ('zxy', 2), ('xzy', 3), ('yxz', 4), ('zyx', 5))

    def __init__(self, parent=None, check=False):
        super().__init__(
            label='rotate order', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/JmCHuCaTwgs')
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
        self.labelList = ThUiComboBox()
        self.list_ = [list(data) for data in self.ROTATE_ORDER_DATA]
        for label in self.list_:
            self.labelList.addItem(label[0])
        self.labelList.setInputMaxWidthF()
        layout1.addWidget(self.labelList, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.rotate_order.select_obj_apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button, 60)

    @classmethod
    def rotateOrderEnumF(cls, label):
        """rotate order 字串轉 Maya enum；找不到時報錯，不默默套用。"""
        for itemLabel, enum in cls.ROTATE_ORDER_DATA:
            if itemLabel == label:
                return enum
        raise ValueError('未知的 rotate order: {!r}'.format(label))

    @classmethod
    def rotateOrderLabelF(cls, index):
        """Maya enum 轉 rotate order 字串；找不到時報錯。"""
        for itemLabel, enum in cls.ROTATE_ORDER_DATA:
            if enum == index:
                return itemLabel
        raise ValueError('未知的 rotate order enum: {!r}'.format(index))

    @staticmethod
    @thDoUndoF
    def applyRotateOrderF(objs, index):
        """對物件套用 rotateOrder；一次 undo 還原全部，回傳套不上的 [[物件, 原因], ...]。"""
        errorList = []
        for n in objs:
            try:
                cmds.setAttr('{}.rotateOrder'.format(n), index)
            except RuntimeError as err:
                errorList.append([n, str(err)])
        if errorList:
            cmds.warning(tr('ui.toolboxes_3.message.cannot_set_rotateorder',
                            p0=errorList))
        return errorList

    def applyF(self):
        return self.applyRotateOrderF(
            cmds.ls(sl=True), self.rotateOrderEnumF(self.labelList.currentText()))


class ThUiToolBoxLimitInformation(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='limit information', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox('translate')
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
        label = QtWidgets.QLabel('x:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataTx = ThUiDoubleSpinBox(value_=-1)
        self.minDataTx.setEnabled(False)
        layout3.addWidget(self.minDataTx, 30)
        #
        self.minCheckTx = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckTx, 10)
        #
        self.maxCheckTx = QtWidgets.QCheckBox()
        self.maxCheckTx.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckTx, 10)
        #
        self.maxDataTx = ThUiDoubleSpinBox(value_=1)
        self.maxDataTx.setEnabled(False)
        layout3.addWidget(self.maxDataTx, 30)
        #
        self.minCheckTx.stateChanged.connect(self.minDataTx.setEnabled)
        self.maxCheckTx.stateChanged.connect(self.maxDataTx.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('tx'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('y:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataTy = ThUiDoubleSpinBox(value_=-1)
        self.minDataTy.setEnabled(False)
        layout3.addWidget(self.minDataTy, 30)
        #
        self.minCheckTy = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckTy, 10)
        #
        self.maxCheckTy = QtWidgets.QCheckBox()
        self.maxCheckTy.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckTy, 10)
        #
        self.maxDataTy = ThUiDoubleSpinBox(value_=1)
        self.maxDataTy.setEnabled(False)
        layout3.addWidget(self.maxDataTy, 30)
        #
        self.minCheckTy.stateChanged.connect(self.minDataTy.setEnabled)
        self.maxCheckTy.stateChanged.connect(self.maxDataTy.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('ty'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('z:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataTz = ThUiDoubleSpinBox(value_=-1)
        self.minDataTz.setEnabled(False)
        layout3.addWidget(self.minDataTz, 30)
        #
        self.minCheckTz = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckTz, 10)
        #
        self.maxCheckTz = QtWidgets.QCheckBox()
        self.maxCheckTz.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckTz, 10)
        #
        self.maxDataTz = ThUiDoubleSpinBox(value_=1)
        self.maxDataTz.setEnabled(False)
        layout3.addWidget(self.maxDataTz, 30)
        #
        self.minCheckTz.stateChanged.connect(self.minDataTz.setEnabled)
        self.maxCheckTz.stateChanged.connect(self.maxDataTz.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('tz'))
        layout3.addWidget(button, 20)
        #
        grpBox = QtWidgets.QGroupBox('rotate')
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
        label = QtWidgets.QLabel('x:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataRx = ThUiDoubleSpinBox(value_=-45)
        self.minDataRx.setEnabled(False)
        layout3.addWidget(self.minDataRx, 30)
        #
        self.minCheckRx = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckRx, 10)
        #
        self.maxCheckRx = QtWidgets.QCheckBox()
        self.maxCheckRx.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckRx, 10)
        #
        self.maxDataRx = ThUiDoubleSpinBox(value_=45)
        self.maxDataRx.setEnabled(False)
        layout3.addWidget(self.maxDataRx, 30)
        #
        self.minCheckRx.stateChanged.connect(self.minDataRx.setEnabled)
        self.maxCheckRx.stateChanged.connect(self.maxDataRx.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('rx'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('y:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataRy = ThUiDoubleSpinBox(value_=-45)
        self.minDataRy.setEnabled(False)
        layout3.addWidget(self.minDataRy, 30)
        #
        self.minCheckRy = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckRy, 10)
        #
        self.maxCheckRy = QtWidgets.QCheckBox()
        self.maxCheckRy.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckRy, 10)
        #
        self.maxDataRy = ThUiDoubleSpinBox(value_=45)
        self.maxDataRy.setEnabled(False)
        layout3.addWidget(self.maxDataRy, 30)
        #
        self.minCheckRy.stateChanged.connect(self.minDataRy.setEnabled)
        self.maxCheckRy.stateChanged.connect(self.maxDataRy.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('ry'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('z:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataRz = ThUiDoubleSpinBox(value_=-45)
        self.minDataRz.setEnabled(False)
        layout3.addWidget(self.minDataRz, 30)
        #
        self.minCheckRz = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckRz, 10)
        #
        self.maxCheckRz = QtWidgets.QCheckBox()
        self.maxCheckRz.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckRz, 10)
        #
        self.maxDataRz = ThUiDoubleSpinBox(value_=45)
        self.maxDataRz.setEnabled(False)
        layout3.addWidget(self.maxDataRz, 30)
        #
        self.minCheckRz.stateChanged.connect(self.minDataRz.setEnabled)
        self.maxCheckRz.stateChanged.connect(self.maxDataRz.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('rz'))
        layout3.addWidget(button, 20)
        #
        grpBox = QtWidgets.QGroupBox('scale')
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
        label = QtWidgets.QLabel('x:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataSx = ThUiDoubleSpinBox(value_=-1)
        self.minDataSx.setEnabled(False)
        layout3.addWidget(self.minDataSx, 30)
        #
        self.minCheckSx = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckSx, 10)
        #
        self.maxCheckSx = QtWidgets.QCheckBox()
        self.maxCheckSx.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckSx, 10)
        #
        self.maxDataSx = ThUiDoubleSpinBox(value_=1)
        self.maxDataSx.setEnabled(False)
        layout3.addWidget(self.maxDataSx, 30)
        #
        self.minCheckSx.stateChanged.connect(self.minDataSx.setEnabled)
        self.maxCheckSx.stateChanged.connect(self.maxDataSx.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('sx'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('y:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataSy = ThUiDoubleSpinBox(value_=-1)
        self.minDataSy.setEnabled(False)
        layout3.addWidget(self.minDataSy, 30)
        #
        self.minCheckSy = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckSy, 10)
        #
        self.maxCheckSy = QtWidgets.QCheckBox()
        self.maxCheckSy.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckSy, 10)
        #
        self.maxDataSy = ThUiDoubleSpinBox(value_=1)
        self.maxDataSy.setEnabled(False)
        layout3.addWidget(self.maxDataSy, 30)
        #
        self.minCheckSy.stateChanged.connect(self.minDataSy.setEnabled)
        self.maxCheckSy.stateChanged.connect(self.maxDataSy.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('sy'))
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel('z:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.minDataSz = ThUiDoubleSpinBox(value_=-1)
        self.minDataSz.setEnabled(False)
        layout3.addWidget(self.minDataSz, 30)
        #
        self.minCheckSz = QtWidgets.QCheckBox()
        layout3.addWidget(self.minCheckSz, 10)
        #
        self.maxCheckSz = QtWidgets.QCheckBox()
        self.maxCheckSz.setLayoutDirection(QtCore.Qt.RightToLeft)
        layout3.addWidget(self.maxCheckSz, 10)
        #
        self.maxDataSz = ThUiDoubleSpinBox(value_=1)
        self.maxDataSz.setEnabled(False)
        layout3.addWidget(self.maxDataSz, 30)
        #
        self.minCheckSz.stateChanged.connect(self.minDataSz.setEnabled)
        self.maxCheckSz.stateChanged.connect(self.maxDataSz.setEnabled)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.limit_information.apply')
        button.clicked.connect(lambda: self.applyF('sz'))
        layout3.addWidget(button, 20)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self, attr):
        appDict = {
            'tx': {
                'MinData': self.minDataTx, 'MaxData': self.maxDataTx, 'IfMin': self.minCheckTx,
                'IfMax': self.maxCheckTx}, 'ty': {
                'MinData': self.minDataTy, 'MaxData': self.maxDataTy, 'IfMin': self.minCheckTy,
                'IfMax': self.maxCheckTy}, 'tz': {
                'MinData': self.minDataTz, 'MaxData': self.maxDataTz, 'IfMin': self.minCheckTz,
                'IfMax': self.maxCheckTz}, 'rx': {
                'MinData': self.minDataRx, 'MaxData': self.maxDataRx, 'IfMin': self.minCheckRx,
                'IfMax': self.maxCheckRx}, 'ry': {
                'MinData': self.minDataRy, 'MaxData': self.maxDataRy, 'IfMin': self.minCheckRy,
                'IfMax': self.maxCheckRy}, 'rz': {
                'MinData': self.minDataRz, 'MaxData': self.maxDataRz, 'IfMin': self.minCheckRz,
                'IfMax': self.maxCheckRz}, 'sx': {
                'MinData': self.minDataSx, 'MaxData': self.maxDataSx, 'IfMin': self.minCheckSx,
                'IfMax': self.maxCheckSx}, 'sy': {
                'MinData': self.minDataSy, 'MaxData': self.maxDataSy, 'IfMin': self.minCheckSy,
                'IfMax': self.maxCheckSy}, 'sz': {
                'MinData': self.minDataSz, 'MaxData': self.maxDataSz, 'IfMin': self.minCheckSz,
                'IfMax': self.maxCheckSz}}
        ThLimitInformation(
            cmds.ls(sl=True), attr,
            [appDict[attr]['MinData'].value(), appDict[attr]['MaxData'].value()],
            [appDict[attr]['IfMin'].isChecked(), appDict[attr]['IfMax'].isChecked()])


class ThUiToolUiCtrl(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_3.ui_ctrl.joystick_controller', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/qE89YIhwRcg')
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
        layout1.addLayout(layout2, 85)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ui_ctrl.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.lebel = QtWidgets.QLineEdit()
        self.lebel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.lebel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ui_ctrl.style')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.style = ThUiComboBox()
        self.styleList = [['ui.toolboxes_3.ui_ctrl.nine', 'nine'], ['ui.toolboxes_3.ui_ctrl.six_up', 'six up'],
            ['ui.toolboxes_3.ui_ctrl.six_dn', 'six dn'], ['ui.toolboxes_3.ui_ctrl.six_left', 'six left'],
            ['ui.toolboxes_3.ui_ctrl.six_right', 'six right'], ['ui.toolboxes_3.ui_ctrl.up_dn', 'up dn'],
            ['ui.toolboxes_3.ui_ctrl.left_right', 'left right'], ['ui.toolboxes_3.ui_ctrl.up', 'up'],
            ['ui.toolboxes_3.ui_ctrl.dn', 'dn'], ['ui.toolboxes_3.ui_ctrl.left', 'left'],
            ['ui.toolboxes_3.ui_ctrl.right', 'right']]
        for n in self.styleList:
            addLabelItem(self.style, n[0])
        self.style.setInputMaxWidthF()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.style)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ui_ctrl.rotate')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rotateX = ThUiDoubleSpinBox(value_=-90)
        layout3.addWidget(self.rotateX)
        #
        self.rotateY = ThUiDoubleSpinBox(value_=0)
        layout3.addWidget(self.rotateY)
        #
        self.rotateZ = ThUiDoubleSpinBox(value_=0)
        layout3.addWidget(self.rotateZ)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ui_ctrl.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button, 15)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThRigCreateCtrl(
            self.lebel.text(),
            self.styleList[self.style.currentIndex()][1],
            [self.rotateX.value(), self.rotateY.value(), self.rotateZ.value()])


class ThUiToolBoxHelpTxt(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='help word', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/qE89YIhwRcg')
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
        label = thTrLabelF('ui.toolboxes_3.help_txt.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.lebel = QtWidgets.QLineEdit()
        self.lebel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.lebel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.help_txt.size')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.size = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.size)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.help_txt.rotate')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rotateX = ThUiDoubleSpinBox(value_=-90)
        layout3.addWidget(self.rotateX)
        #
        self.rotateY = ThUiDoubleSpinBox(value_=0)
        layout3.addWidget(self.rotateY)
        #
        self.rotateZ = ThUiDoubleSpinBox(value_=0)
        layout3.addWidget(self.rotateZ)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.help_txt.glyph')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.fontComboBox = ThUiFontComboBox()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.fontComboBox)
        #
        fIndex += 1
        self.centerPivot = QtWidgets.QCheckBox('center pivot')
        self.centerPivot.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.centerPivot)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.help_txt.select_obj_apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        thCreateTxtF(
            txt=self.lebel.text(), objs=cmds.ls(sl=True), size=self.size.value(),
            font=self.fontComboBox.currentFont().family(),
            isCenterPivot=self.centerPivot.isChecked(),
            rotate=[self.rotateX.value(), self.rotateY.value(), self.rotateZ.value()])


class ThUiBsFunc:
    def sbsInBsNodeF(self, ui, ifSelectNode=False):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        nodeList = thFindBlendShapeNodeF(selectList[0])
        if not nodeList:
            return
        ui.setDataF(nodeList[0])
        if ifSelectNode:
            cmds.select(nodeList[0], r=True)


class ThUiToolBoxBsToSkinWeight(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parenr=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_3.bs_to_skin_weight.bs_bs_to_skin_weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/FWoaAidRTio')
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
        label = thTrLabelF('ui.toolboxes_3.bs_to_skin_weight.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.bs_to_skin_weight.out_mesh')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.bs_to_skin_weight.out_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputNode)
        self.inputMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.inputNode, True))
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.bs_to_skin_weight.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.bs_to_skin_weight.main_joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mainJoint = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mainJoint)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.bs_to_skin_weight.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        ThBsToSkinWeight(
            mesh=self.inputMesh.getDataF(), bsAttrList=self.attrList.getDataF(),
            mainJoint=self.mainJoint.getDataF(), jointName=self.addLabel.text(),
            bsNode=self.inputNode.getDataF())


class ThUiToolBoxCtrlBlendShape(ThUiToolBox, ThUiBsFunc):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='bs: edit blend shape ctrl', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/qE89YIhwRcg')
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
        label = thTrLabelF('ui.toolboxes_3.ctrl_blend_shape.out_mesh')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputMesh = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_blend_shape.out_node')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inputNode = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputNode)
        self.inputMesh.inputButton.clicked.connect(lambda: self.sbsInBsNodeF(self.inputNode))
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_blend_shape.out_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.getAttrModeList = [['add shape', 'addShape'], ['from shape editor', 'fromAttr']]
        self.getAttrMode = ThUiRadioButtonBox(
            [n[0] for n in self.getAttrModeList], 1, 'V')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.getAttrMode)
        #
        fIndex += 1
        self.inputAttr = ThUiLineBox(ifShowHideButton=False, ifShowSelectButton=False)
        self.inputAttr.setDataF = self.setDataF
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inputAttr)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_3.ctrl_blend_shape.select_ctrl_apply')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.up_left')
        button.clicked.connect(lambda: self.applyF('upLeft'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.up')
        button.clicked.connect(lambda: self.applyF('up'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.up_right')
        button.clicked.connect(lambda: self.applyF('upRight'))
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.left')
        button.clicked.connect(lambda: self.applyF('left'))
        layout2.addWidget(button)
        #
        widget = QtWidgets.QWidget()
        layout2.addWidget(widget)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.right')
        button.clicked.connect(lambda: self.applyF('right'))
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.down_left')
        button.clicked.connect(lambda: self.applyF('dnLeft'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.dn')
        button.clicked.connect(lambda: self.applyF('dn'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_blend_shape.down_right')
        button.clicked.connect(lambda: self.applyF('dnRight'))
        layout2.addWidget(button)

    def setDataF(self):
        mode = self.getAttrModeList[self.getAttrMode.isCheckedIdF()][1]
        if mode == 'addShape':
            selectList = cmds.ls(sl=True)
            if not selectList:
                return
            sel = selectList[0]
        else:
            sel = ThEditBlendShape.findSelectListIdAttrOneF()
            if not sel:
                return
        self.inputAttr.lineEdit.setText(sel)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self, mode):
        sel = cmds.ls(sl=True)
        if not sel:
            return
        ThEditBlendShape.ctrlF(
            self.inputNode.getDataF(), self.inputMesh.getDataF(), self.inputAttr.lineEdit.text(),
            sel[0], mode, self.getAttrModeList[self.getAttrMode.isCheckedIdF()][1])


class ThUiCtrlColor(QtWidgets.QWidget, ThUiEditCtrlColorData):
    colorIndex = QtCore.Signal(int)

    def __init__(self):
        super().__init__()
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.colorList1 = self.colorDataList[:10]
        for n in self.colorList1:
            button = ThUiPushButton()
            button.setStyleSheet(f'min-width: {5 * ThUiConfig.pxSize}px;background: rgb{n[0]};')
            button.clicked.connect(partial(self.setColorF, n[1]))
            layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.colorList2 = self.colorDataList[10:]
        for n in self.colorList2:
            button = ThUiPushButton()
            button.setStyleSheet(f'min-width: {5 * ThUiConfig.pxSize}px;background: rgb{n[0]};')
            button.clicked.connect(partial(self.setColorF, n[1]))
            layout2.addWidget(button)

    def setColorF(self, value):
        self.colorIndex.emit(value)


class ThUiToolBoxCtrlToObject(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='ctrl objects', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/mLYLTTS_FQo')
        parent.addWidget(self)
        #
        global TH_TOOLS_FILE_PATH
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
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.suffix')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.suffix = QtWidgets.QLineEdit()
        self.suffix.setText('_ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.suffix)
        #
        fIndex += 1
        self.ifUseObjectName = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.use_obj_name_naming')
        self.ifUseObjectName.setChecked(False)
        self.ifUseObjectName.stateChanged.connect(self.setUseObjectNameUiF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifUseObjectName)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.replace')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.replaceStr = QtWidgets.QLineEdit()
        self.replaceStr.setEnabled(False)
        self.replaceStr.setText('_joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.replaceStr)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_style')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlStyle = ThUiComboBox()
        for label in ThUiCtrlStyleListData.getCtrlStyleListF():
            addLabelItem(self.ctrlStyle, label[0], icon=QtGui.QIcon(f"{TH_TOOLS_FILE_PATH}/files/icons/ctrl_{label[1]}.png"))
        self.ctrlStyle.setInputMaxWidthF()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlStyle)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.ctrlAxial = ThUiRadioButtonBox([n[0] for n in self.ctrlAxialList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAxial)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.conMode = ThUiComboBox()
        self.conModeList = [['constrain', 'constrain'], ['connect', 'connect'],
            ['parent', 'parent'], ['not', 'not']]
        for label in self.conModeList:
            self.conMode.addItem(label[0])
        self.conMode.setInputMaxWidthF()
        self.conMode.activated.connect(self.setConModeUiF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.conMode)
        #
        fIndex += 1
        self.conModeWidgetList = []
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_attr')
        self.conModeWidgetList.append(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.conAttr = ThUiCheckBox(
            ['translate', 'rotate', 'scale'], [True, True, True], 'V')
        self.conModeWidgetList.append(self.conAttr)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.conAttr)
        #
        fIndex += 1
        self.ifConScaleAttr = QtWidgets.QCheckBox('constrain scale attr')
        self.conModeWidgetList.append(self.ifConScaleAttr)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifConScaleAttr)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.lock_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.lockAttr = ThUiCheckBox(
            ['translate', 'rotate', 'scale', 'visibility'], [False, False, False, True], 'V')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.lockAttr)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifMainGrp = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.create_main_grp')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifMainGrp)
        #
        fIndex += 1
        self.ifCtrlFollowObj = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.ctrl_axis_align_with_obj')
        self.ifCtrlFollowObj.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifCtrlFollowObj)
        #
        fIndex += 1
        self.ifParent = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.create_parent')
        self.ifParent.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifParent)
        #
        fIndex += 1
        self.ifWeight = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.create_weight_ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifWeight)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_size')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlSize = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlSize)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.grp_quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlGrp = ThUiSpinBox(value_=3)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlGrp)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.ctrl_color')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.ctrlColor = ThUiSpinBox(value_=18)
        layout3.addWidget(self.ctrlColor, 40)
        #
        self.ctrlColorButton = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.color_picker')
        layout3.addWidget(self.ctrlColorButton, 60)
        #
        fIndex += 1
        self.colorWidget = ThUiCtrlColor()
        self.colorWidget.colorIndex.connect(self.ctrlColor.setValue)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.colorWidget)
        self.ctrlColorButton.clicked.connect(self.setCtrlColorButtonF)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.create_on_select_object')
        button.clicked.connect(lambda: self.applyF('one'))
        layout1.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_3.ctrl_to_object.create_below_level_of_select_object')
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.isExcludeLastBone = thTrCheckBoxF('ui.toolboxes_3.ctrl_to_object.exclude_last_bone')
        self.isExcludeLastBone.setChecked(False)
        layout2.addWidget(self.isExcludeLastBone, 65)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.apply')
        button.clicked.connect(lambda: self.applyF('batch'))
        layout2.addWidget(button, 35)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.ctrl_to_object.edit_current_creation')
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
        label = thTrLabelF('ui.toolboxes_3.ctrl_to_object.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.obj')
        button.clicked.connect(self.selectObjF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.ctrl')
        button.clicked.connect(self.selectCtrlF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.to_vertex')
        button.clicked.connect(self.toVtxF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.ctrl_to_object.create_parent_direct_apply')
        button.clicked.connect(self.parentCtrlF)
        layout1.addWidget(button)

    def toVtxF(self):
        mel.eval('selectCurveCV("all")')

    @thDoUndoF
    @thGetSysMessageF
    def selectObjF(self):
        try:
            cmds.select(self.tcto.objList, r=True)
        except:
            pass

    @thDoUndoF
    @thGetSysMessageF
    def selectCtrlF(self):
        try:
            cmds.select(self.tcto.newCtrlList, r=True)
        except:
            pass

    @thDoUndoF
    @thGetSysMessageF
    def parentCtrlF(self):
        self.tcto.ctrlParentF()

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self, mode):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        kwargs = {
            'objList': selectList,
            'name': self.addLabel.text(),
            'ctrlStyle': ThUiCtrlStyleListData.getCtrlStyleListF()[self.ctrlStyle.currentIndex()][1],
            'ctrlAxial': self.ctrlAxialList[self.ctrlAxial.isCheckedIdF()][1],
            'ctrlMethod': self.conModeList[self.conMode.currentIndex()][1],
            'rigTRS': self.conAttr.isCheckedListF(),
            'ifUseConstrainScale': self.ifConScaleAttr.isChecked(),
            'lockHideAttr': self.lockAttr.isCheckedListF(),
            'ctrlSize': self.ctrlSize.value(),
            'ctrlColor': self.ctrlColor.value(),
            'grpLayout': self.ctrlGrp.value(),
            'ifCreateMainGrp': self.ifMainGrp.isChecked(),
            'adsorptionMode': 'tr' if self.ifCtrlFollowObj.isChecked() else 't',
            'ifParent': self.ifParent.isChecked(),
            'ifUseObjName': self.ifUseObjectName.isChecked(),
            'replaceStr': self.replaceStr.text().strip(),
            'suffix': self.suffix.text(),
            'ifWeight': self.ifWeight.isChecked(),
        }
        #
        if mode == 'one':
            self.tcto = ThCtrlToObject(**kwargs)
            self.tcto.createF()
            cmds.select(self.tcto.newCtrlList, r=True)
        else:
            ThCtrlToObject.batchCreateF(
                selectList,
                self.isExcludeLastBone.isChecked(),
                **kwargs)

    def setCtrlColorButtonF(self):
        self.colorWidget.setHidden(not self.colorWidget.isHidden())

    def setConModeUiF(self):
        conMode = self.conModeList[self.conMode.currentIndex()][1]
        if conMode == 'constrain':
            self.ifConScaleAttr.setEnabled(True)
        elif conMode == 'connect':
            self.ifConScaleAttr.setEnabled(False)
            self.ifConScaleAttr.setChecked(False)
        if conMode == 'constrain' or conMode == 'connect':
            for n in self.conModeWidgetList:
                n.show()
        else:
            for n in self.conModeWidgetList:
                n.hide()

    def setUseObjectNameUiF(self):
        app = self.ifUseObjectName.isChecked()
        self.replaceStr.setEnabled(app)
        self.addLabel.setEnabled(not app)


class ThUiToolBoxObjToCtrl(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='objects ctrl', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/dB40xHv2kgc')
        parent.addWidget(self)
        #
        global TH_TOOLS_FILE_PATH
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
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.addLabel = QtWidgets.QLineEdit()
        self.addLabel.setText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.addLabel)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.locator')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.locator = ThUiLineBoxList(ifShowHideButton=False, flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.locator)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.rotate_ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.rotateCtrl = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.rotateCtrl)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.create_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.createMode = ThUiComboBox()
        self.createModeList = [['ui.toolboxes_3.obj_to_ctrl.ctrl', 'ctrl'],
            ['ui.toolboxes_3.obj_to_ctrl.lock_move_ctrl', 'ctrl follow'],
            ['ui.toolboxes_3.obj_to_ctrl.locator_only', 'not']]
        for label in self.createModeList:
            addLabelItem(self.createMode, label[0])
        self.createMode.setInputMaxWidthF()
        self.createMode.activated.connect(self.setCreateModeUiF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.createMode)
        #
        fIndex += 1
        self.createModeWidgets = ThUiFrameGrp()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, self.createModeWidgets)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.createModeWidgets.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_style')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        # w
        self.ctrlStyle = ThUiComboBox()
        for label in ThUiCtrlStyleListData.getCtrlStyleListF():
            addLabelItem(self.ctrlStyle, label[0], icon=QtGui.QIcon(f"{TH_TOOLS_FILE_PATH}/files/icons/ctrl_{label[1]}.png"))
        self.ctrlStyle.setInputMaxWidthF()
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.ctrlStyle)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_axial')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.ctrlAxial = ThUiRadioButtonBox([n[0] for n in self.ctrlAxialList], 2, 'H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.ctrlAxial)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_size')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlSize = ThUiDoubleSpinBox(value_=1)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.ctrlSize)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_layer_quantity')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlGrpLayrt = ThUiSpinBox(value_=3)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.ctrlGrpLayrt)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_color')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.ctrlColor = ThUiSpinBox(value_=18)
        layout3_1.addWidget(self.ctrlColor, 40)
        #
        self.ctrlColorButton = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.color_picker')
        layout3_1.addWidget(self.ctrlColorButton, 60)
        #
        fIndex_1 += 1
        self.colorWidget = ThUiCtrlColor()
        self.colorWidget.colorIndex.connect(self.ctrlColor.setValue)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, self.colorWidget)
        self.ctrlColorButton.clicked.connect(self.setCtrlColorButtonF)
        #
        fIndex += 1
        self.ifMeshLoc = thTrCheckBoxF('ui.toolboxes_3.obj_to_ctrl.create_triangle_loc')
        self.ifMeshLoc.setChecked(True)
        self.ifMeshLoc.stateChanged.connect(lambda n: self.ifMeshLocWidgets.setHidden(not n))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifMeshLoc)
        #
        self.ifMeshLocWidgets = ThUiFrameGrp()
        layout1.addWidget(self.ifMeshLocWidgets)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        self.ifMeshLocWidgets.setLayout(layout2_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.ctrl_mode')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshLocConMode = ThUiComboBox()
        self.meshLocConModeList = [['skin', 'skin'], ['wrap', 'wrap'], ['proximityWrap', 'proximityWrap'],
            ['not', 'not']]
        for label in self.meshLocConModeList:
            self.meshLocConMode.addItem(label[0])
        self.meshLocConMode.setInputMaxWidthF()
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.meshLocConMode)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.control_inp')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshLocFollowOut = ThUiLineBox(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.meshLocFollowOut)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.loc_axial')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshLocAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.meshLocAxial = ThUiRadioButtonBox([n[0] for n in self.meshLocAxialList], 1, 'H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.meshLocAxial)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.loc_size')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.meshLocSize = ThUiDoubleSpinBox(value_=1)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.meshLocSize)
        #
        fIndex_1 += 1
        self.testLocSizeBtn = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.test_loc_size')
        self.testLocSizeBtn.clicked.connect(self.testLocSizeF)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.testLocSizeBtn)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.apply')
        button.clicked.connect(self.applyF)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.contrain')
        button.clicked.connect(self.applyContrainF)
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.obj_to_ctrl.edit_current_creation')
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
        label = thTrLabelF('ui.toolboxes_3.obj_to_ctrl.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('follicle')
        button.clicked.connect(self.selectFollicleF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.ctrl')
        button.clicked.connect(self.selectCtrlF)
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.obj_to_ctrl.uniform_weight')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.select_triangle_loc_apply')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThVtxLocator().uniteWightF(cmds.ls(sl=True)))))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.obj_to_ctrl.reset_uv_coordinates')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.select_triangle_loc_apply')
        button.clicked.connect(self.rePosApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.obj_to_ctrl.create_vl_scale_cluster')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.obj_to_ctrl.select_a_vl_model_to_run')
        button.clicked.connect(self.vlScaleClusterF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def vlScaleClusterF(self):
        thCreateVlScaleClusterF()

    @thDoUndoF
    @thGetSysMessageF
    def testLocSizeF(self):
        sData = ThVtxLocator().testCreateVlF()
        if sData:
            setKeyText(self.testLocSizeBtn, 'ui.toolboxes_3.obj_to_ctrl.test_loc_size', 'text')
            self.meshLocSize.setValue(sData)
        else:
            setKeyText(self.testLocSizeBtn, 'ui.toolboxes_3.obj_to_ctrl.return', 'text')

    @thDoUndoF
    @thGetSysMessageF
    def rePosApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThVtxLocator().resetUvPosF(
            self.rePosFollicleList.getDataF(), selectList[0])

    def selectFollicleF(self):
        cmds.select(self.vl.follicleList, r=True)

    def selectCtrlF(self):
        cmds.select(self.vl.newCtrlList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def applyContrainF(self):
        if self.vl:
            for f, o in zip(self.vl.follicleList, self.vl.objs):
                cmds.parentConstraint([f, o], mo=True, weight=1)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        self.vl = self._createVlFromUiF()
        self.vl.createVlAndFollicleF()

    def _createVlFromUiF(self):
        """只把 UI 參數收集成 ThVtxLocator；場景操作留給它自己。"""
        return ThVtxLocator(
            objs=self.locator.getDataF(),
            name=self.addLabel.text(),
            ifVl=self.ifMeshLoc.isChecked(),
            vlAim=self.meshLocAxialList[self.meshLocAxial.isCheckedIdF()][1],
            vlSize=self.meshLocSize.value(),
            controlVlMode=self.meshLocConModeList[self.meshLocConMode.currentIndex()][1],
            controlObj=self.meshLocFollowOut.getDataF(),
            rotateObj=self.rotateCtrl.getDataF(),
            ctrlStyle=ThUiCtrlStyleListData.getCtrlStyleListF()[self.ctrlStyle.currentIndex()][1],
            ctrlAxial=self.ctrlAxialList[self.ctrlAxial.isCheckedIdF()][1],
            ctrlSize=self.ctrlSize.value(),
            ctrlMode=self.createModeList[self.createMode.currentIndex()][1],
            ctrlColor=self.ctrlColor.value(),
            ctrlGrpLayer=self.ctrlGrpLayrt.value())

    def setCreateModeUiF(self):
        mode = self.createModeList[self.createMode.currentIndex()][1]
        ifHide = True if mode == 'not' or mode == 'loc joint' else False
        self.createModeWidgets.setHidden(ifHide)

    def setCtrlColorButtonF(self):
        self.colorWidget.setHidden(not self.colorWidget.isHidden())


class ThUiToolBoxDrivenKeySys(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='driven key system', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/eYs1j_OLWXU?t=712')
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
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.ctrl_and_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAttr = ThUiLineBoxObjAttr(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAttr)
        self.ctrlAttr.inputButton.clicked.connect(self.getSysF)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('-1')
        button.clicked.connect(lambda: self.setAttrApplyF(-1))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('-0.5')
        button.clicked.connect(lambda: self.setAttrApplyF(-0.5))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0')
        button.clicked.connect(lambda: self.setAttrApplyF(0))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.5')
        button.clicked.connect(lambda: self.setAttrApplyF(0.5))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.setAttrApplyF(1))
        layout3.addWidget(button)
        #
        fIndex += 1
        self.isAutoReadData = thTrCheckBoxF('ui.toolboxes_3.driven_key_sys.auto_read_data')
        self.isAutoReadData.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isAutoReadData)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpList)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.read_data')
        button.clicked.connect(self.getSysF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        self.attrList.setDataF(['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifGrp = thTrCheckBoxF('ui.toolboxes_3.driven_key_sys.create_group')
        self.ifGrp.setChecked(True)
        self.ifGrp.stateChanged.connect(self.setIfReGrpF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifGrp)
        #
        fIndex += 1
        self.ifReGrp = thTrCheckBoxF('ui.toolboxes_3.driven_key_sys.prefix_with_ctrl_name')
        self.ifReGrp.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifReGrp)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_3.driven_key_sys.edit_system')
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
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.select')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.out_list_group')
        button.clicked.connect(self.selGrpF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.all_ctrl')
        button.clicked.connect(self.selCtrlAllF)
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.all_group')
        button.clicked.connect(self.selGrpAllF)
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.scale_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.scaleValue = ThUiDoubleSpinBox(value_=.5)
        layout3.addWidget(self.scaleValue)
        #
        self.scaleList = ThUiLineBoxList(False)
        layout3.addWidget(self.scaleList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.edit_key')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.editTime = ThUiSpinBox(value_=10)
        layout3.addWidget(self.editTime, 20)
        #
        button = ThUiAppPushButton('to frame')
        button.clicked.connect(self.toCtrlF)
        layout3.addWidget(button, 40)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton('to group')
        button.clicked.connect(self.toGrpF)
        layout3.addWidget(button, 40)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.rename_ctrl')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.editRename = QtWidgets.QLineEdit()
        layout3.addWidget(self.editRename, 80)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.apply')
        button.clicked.connect(self.renameF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.driven_key_sys.delete')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.select_obj_apply')
        button.clicked.connect(self.deleteF)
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.select_sys_node')
        button.clicked.connect(self.selSysF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.delete_tool')
        button.clicked.connect(self.deleteToolF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.update')
        button.clicked.connect(lambda: ThDrivenKeySystem().reDataF())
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.preferred_handle_tool')
        button.clicked.connect(self.handlesF)
        layout2.addWidget(button, 30)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.anim_curve_editor')
        button.clicked.connect(cmds.GraphEditor)
        layout2.addWidget(button, 30)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.delete_static_key')
        button.clicked.connect(self.delUnitlessF)
        layout2.addWidget(button, 40)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.filePath = None
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.save')
        button.clicked.connect(self.saveF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.load')
        button.clicked.connect(self.loadF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.driven_key_sys.open_path')
        button.clicked.connect(self.openPathF)
        layout2.addWidget(button)

    def deleteToolF(self):
        from .main import ThUiToolBoxDeleteDvKey

        self.otherWin = ThUiOther(ThUiToolBoxDeleteDvKey, False, 500, 500, parent=self)
        self.otherWin.show()

    def openPathF(self):
        if self.filePath:
            os.startfile(os.path.dirname(self.filePath))

    @thDoUndoF
    @thGetSysMessageF
    def loadF(self):
        filePath, filterType = QtWidgets.QFileDialog.getOpenFileName(
            self, caption='Open File', filter='JSON (*.json)')
        #
        if not filePath:
            return
        #
        with open(filePath, 'r') as f:
            data = json.load(f)
            if data:
                ThDrivenKeySystem.setDrivenKeyDataF(data)

    @thDoUndoF
    @thGetSysMessageF
    def saveF(self):
        filePath, filterType = QtWidgets.QFileDialog.getSaveFileName(
            self, caption='Save File', filter='JSON (*.json)')
        #
        if not filePath:
            return
        #
        self.filePath = filePath
        #
        data = ThDrivenKeySystem.getDrivenKeyDataF()
        if not data:
            return
        #
        with open(filePath, 'w') as f:
            json.dump(data, f, indent=4)

    @thDoUndoF
    @thGetSysMessageF
    def setAttrApplyF(self, value):
        ctrlAttr = self.ctrlAttr.getDataF()
        cmds.setAttr(ctrlAttr, value)

    @thDoUndoF
    @thGetSysMessageF
    def delUnitlessF(self):
        ThDrivenKeySystem().delNotKeyF()

    @thDoUndoF
    @thGetSysMessageF
    def handlesF(self):
        ThTransformDisplay(self.getCtrlGrpListF()[1], 'handles')

    def selSysF(self):
        cmds.select('drivenKeySystem_data', r=True)

    @thDoUndoF
    @thGetSysMessageF
    def deleteF(self):
        sel = cmds.ls(sl=True)
        ctrlAttr = self.ctrlAttr.getDataF()
        dks = ThDrivenKeySystem()
        if sel:
            dks.deleteF([ctrlAttr], sel)
        else:
            dks.deleteF([ctrlAttr])

    @thDoUndoF
    @thGetSysMessageF
    def renameF(self):
        ctrlAttr = self.ctrlAttr.getDataF()
        newName = self.editRename.text()
        data = ThDrivenKeySystem.loadSysDataF()
        name = ctrlAttr.split('.')
        #
        if cmds.objExists(name[0]):
            newName = cmds.rename(name[0], newName + '#')
        #
        for key in list(data.keys()):
            dataName = key.split('.')
            if dataName[0] == name[0]:
                newKey = '{}.{}'.format(newName, dataName[1])
                data[newKey] = data.pop(key)
        ThDrivenKeySystem.saveSysDataF(data)
        #
        self.ctrlAttr.setDataF('{}.{}'.format(newName, name[1]))

    @thDoUndoF
    @thGetSysMessageF
    def selGrpF(self):
        cmds.select(self.getCtrlGrpListF()[1], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def selCtrlAllF(self):
        data = ThDrivenKeySystem.loadSysDataF()
        ctrlAttr = self.ctrlAttr.getDataF()
        cmds.select(data[ctrlAttr]['obj'], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def selGrpAllF(self):
        data = ThDrivenKeySystem.loadSysDataF()
        ctrlAttr = self.ctrlAttr.getDataF()
        cmds.select(data[ctrlAttr]['grp'], r=True)

    def getCtrlGrpListF(self):
        """獲取 sys ctrl grp 列表"""
        data = ThDrivenKeySystem.loadSysDataF()
        ctrlAttr = self.ctrlAttr.getDataF()
        inpList = self.inpList.getDataF()
        grpList = [ThDrivenKeySystem.getDrivenKeyGrpF(data, ctrlAttr, n) for n in inpList]
        return [inpList, grpList]

    @thDoUndoF
    @thGetSysMessageF
    def toGrpF(self):
        # 獲取列表
        ctrlGrpList = self.getCtrlGrpListF()
        # 數值傳遞
        thDataTransferF(
            refList=ctrlGrpList[0], newList=ctrlGrpList[1], clear=False,
            scaleList=self.scaleList.getDataF(), scaleValue=self.scaleValue.value())
        # driven key
        self.applyF()

    @thDoUndoF
    @thGetSysMessageF
    def toCtrlF(self):
        if not cmds.objExists('drivenKeySystem_data'):
            return
        # 獲取列表
        ctrlGrpList = self.getCtrlGrpListF()
        # default
        thCtrlDefaultPoseF(ctrlGrpList[0])
        # key
        cmds.setKeyframe(
            ctrlGrpList[0], breakdown=0, hierarchy='none', controlPoints=0, shape=0, t=1)
        # 數值傳遞
        thDataTransferF(
            refList=ctrlGrpList[1], newList=ctrlGrpList[0], clear=False, addUp=True)
        # key
        cmds.setKeyframe(
            ctrlGrpList[0], breakdown=0, hierarchy='none', controlPoints=0, shape=0,
            t=self.editTime.value())  # cmds.currentTime(self.editTime.value())

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        tdks = ThDrivenKeySystem(
            ctrlAttr=self.ctrlAttr.getDataF(), objects=self.inpList.getDataF(),
            attrList=self.attrList.getDataF(), isPrefix=self.ifReGrp.isChecked(),
            isGrp=self.ifGrp.isChecked())
        tdks.appF()

    def getSysF(self):
        """讀取系統"""
        if not cmds.objExists('drivenKeySystem_data'):
            self.inpList.setDataF([])
            return
        #
        if self.isAutoReadData.isChecked():
            ctrlAttr = self.ctrlAttr.getDataF()
            if not ctrlAttr:
                return
            data = ThDrivenKeySystem.loadSysDataF()
            # 導回列表
            if ctrlAttr in data:
                self.inpList.setDataF(data[ctrlAttr]['obj'])
            else:
                self.inpList.setDataF([])
            # set key
            self.applyF()

    def setIfReGrpF(self):
        ifGrp = self.ifGrp.isChecked()
        if not ifGrp:
            self.ifReGrp.setChecked(False)
            self.ifReGrp.setEnabled(False)
        else:
            self.ifReGrp.setEnabled(True)


class ThUiToolBoxAnimToDrivenKey(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='animation to driven key', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/2EVNNU3_Zv0')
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
        label = thTrLabelF('ui.toolboxes_3.anim_to_driven_key.ctrl_and_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAttr = ThUiLineBoxObjAttr()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAttr)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.anim_to_driven_key.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.objList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.objList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_3.anim_to_driven_key.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.objAttrList = ThUiLineBoxAttrList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.objAttrList)
        #
        fIndex += 1
        self.ifMyRange = thTrCheckBoxF('ui.toolboxes_3.anim_to_driven_key.custom_time_range')
        self.ifMyRange.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifMyRange)
        #
        fIndex += 1
        self.timeRange = ThUiTimeRangeBox()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.timeRange)
        self.ifMyRange.stateChanged.connect(lambda n: self.timeRange.setHidden(not n))
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_3.anim_to_driven_key.apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        start = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        if self.ifMyRange.isChecked():
            start, end = self.timeRange.getDataF()
        #
        akct = ThAnimKeyChangeType(
            objs=self.objList.getDataF(), mainCtrlAttr=self.ctrlAttr.getDataF(), startTime=start,
            endTime=end, keyAttrs=self.objAttrList.getDataF())
        akct.toDrivenKeyF()



