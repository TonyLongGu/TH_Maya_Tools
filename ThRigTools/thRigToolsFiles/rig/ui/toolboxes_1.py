# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_1.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox

class ThUiToolBoxCommonBox(ThUiToolBox):
    def __init__(self, parent=None, check=True):
        super().__init__(
            label_key='ui.toolboxes_1.common_box.general_tool', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/5OLgzqQb56s')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_box.counterpoint')
        self.layout.addWidget(grpBox)
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.point')
        layout1.addWidget(button)
        button.clicked.connect(lambda: self.adsorptionF('t'))
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.rotate')
        layout1.addWidget(button)
        button.clicked.connect(lambda: self.adsorptionF('r'))
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.point_rotate')
        layout1.addWidget(button)
        button.clicked.connect(lambda: self.adsorptionF('tr'))
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.vertex')
        layout1.addWidget(button)
        button.clicked.connect(lambda: self.adsorptionF('vertex'))
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_box.edit_transform')
        self.layout.addWidget(grpBox)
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
        button = ThUiAppPushButton('center pivot')
        button.clicked.connect(self.centerPivotF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('freeze')
        button.clicked.connect(self.makeIdentityF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('delete history')
        button.clicked.connect(self.deleteHistoryF)
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.show_hide_axis')
        button.clicked.connect(self.localRotationAxesF)
        layout2.addWidget(button)
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.show_hide_handle')
        button.clicked.connect(self.selectionHandlesF)
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_box.batch_parent')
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
        label = thTrLabelF('ui.toolboxes_1.common_box.layer_quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.spinBox = ThUiSpinBox()
        layout3.addWidget(self.spinBox)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        self.checkBoxReverseList = thTrCheckBoxF('ui.toolboxes_1.common_box.reverse')
        self.checkBoxReverseList.setChecked(False)
        layout3.addWidget(self.checkBoxReverseList)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.apply')
        button.clicked.connect(self.parentListF)
        layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_box.toolset')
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
        layout3 = QtWidgets.QVBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.addLayout(layout3)
        #
        self.funcComboBox1 = ThUiComboBox()
        self.funcComboBox1.activated.connect(self.setFuncListButtonF)
        self.setFuncListF()
        layout3.addWidget(self.funcComboBox1)
        #
        self.funcComboBox2 = ThUiComboBox()
        layout3.addWidget(self.funcComboBox2)
        self.setFuncListButtonF()
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.appFuncListOpenF)
        layout2.addWidget(button)
        #
        self.toolsetButton = ThUiAppPushButton('?')
        self.toolsetButton.setObjectName('sizeBtn_10')
        self.toolsetButton.clicked.connect(self.appFuncListOpenHelpF)
        layout2.addWidget(self.toolsetButton)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        self.funcListWidgetBool = False
        self.funcButton = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_box.expand_list')
        layout1.addWidget(self.funcButton)
        self.funcButton.clicked.connect(self.toggleFuncListF)
        #
        self.funcListWidget = QtWidgets.QWidget()
        self.layout.addWidget(self.funcListWidget)
        self.funcLayout = QtWidgets.QVBoxLayout()
        self.funcLayout.setContentsMargins(0, 0, 0, 0)
        self.funcLayout.setSpacing(ThUiConfig.pxF(6))
        self.funcListWidget.setLayout(self.funcLayout)
        #
        line = ThUiSeparationLine('H')
        self.funcLayout.addWidget(line)
        #
        self._setFuncListOpenF()  # 設置列表
        self.funcListWidget.hide()

    @thDoUndoF
    @thGetSysMessageF
    def parentListF(self):
        thGrpParentF(
            cmds.ls(sl=True), self.checkBoxReverseList.isChecked(), self.spinBox.value())

    def _setFuncListOpenF(self):
        for label in self.funcList:
            grpBox = thTrGroupBoxF(label[0])
            self.funcLayout.addWidget(grpBox)
            layout1 = QtWidgets.QVBoxLayout()
            layout1.setContentsMargins(
                4 * ThUiConfig.pxSize,
                4 * ThUiConfig.pxSize,
                4 * ThUiConfig.pxSize,
                4 * ThUiConfig.pxSize)
            layout1.setSpacing(2 * ThUiConfig.pxSize)
            grpBox.setLayout(layout1)
            #
            for button in label[1]:
                foncButton = ThUiAppPushButton(tr_key=button[0])
                bindText(foncButton, button[0], 'toolTip')
                foncButton.setObjectName('funcListButton')
                layout1.addWidget(foncButton)
                foncButton.clicked.connect(thDoUndoF(thGetSysMessageF(lambda s=button[1]: eval(s))))

    def appFuncListOpenHelpF(self):
        index1 = self.funcComboBox1.currentIndex()
        index2 = self.funcComboBox2.currentIndex()
        http = self.funcList[index1][1][index2][2]
        if http:
            webbrowser.open(http)
        else:
            cmds.warning('no demo videos yet!')

    @thDoUndoF
    @thGetSysMessageF
    def appFuncListOpenF(self):
        index1 = self.funcComboBox1.currentIndex()
        index2 = self.funcComboBox2.currentIndex()
        eval(self.funcList[index1][1][index2][1])

    def hideFuncListF(self):
        self.funcListWidget.hide()
        setKeyText(self.funcButton, 'ui.toolboxes_1.common_box.expand_list', 'text')
        self.funcListWidgetBool = False

    def toggleFuncListF(self):
        if self.funcListWidgetBool:
            self.hideFuncListF()
        else:
            self.funcListWidget.show()
            setKeyText(self.funcButton, 'ui.toolboxes_1.common_box.collapse_list', 'text')
            self.funcListWidgetBool = True

    @thDoUndoF
    @thGetSysMessageF
    def adsorptionF(self, mode):
        selectList = cmds.ls(sl=True)
        ThAdsorptionObj(selectList[:-1], selectList[-1], mode)

    @thGetSysMessageF
    def centerPivotF(self):
        cmds.xform(cp=True)

    @thGetSysMessageF
    def makeIdentityF(self):
        cmds.makeIdentity(apply=1, t=1, r=1, s=1)

    @thGetSysMessageF
    def deleteHistoryF(self):
        cmds.delete(ch=True)

    @thGetSysMessageF
    def localRotationAxesF(self):
        ThTransformDisplay(cmds.ls(sl=True), 'axes')

    @thGetSysMessageF
    def selectionHandlesF(self):
        ThTransformDisplay(cmds.ls(sl=True), 'handles')

    @staticmethod
    def _copyTextToClipboardF(text):
        """把文字複製到系統剪貼簿；無 GUI／Qt 剪貼簿不可用時回傳 False 不拋錯。"""
        try:
            app = QtWidgets.QApplication.instance()
            if app is None:
                return False
            clipboard = (app.clipboard() if hasattr(app, 'clipboard')
                         else QtWidgets.QApplication.clipboard())
            if clipboard is None:
                return False
            clipboard.setText(text)
            return True
        except Exception:
            return False

    @staticmethod
    def thCopySelectObjectNamesF():
        """打印並複製目前選取物件名稱清單（Python list 字面值）。"""
        nameList = cmds.ls(selection=True) or []
        if not nameList:
            print(tr('ui.toolboxes_1.common_box.no_selection_to_copy_object_names'))
            return None
        text = str(nameList)
        print(text)
        ThUiToolBoxCommonBox._copyTextToClipboardF(text)
        return text

    @staticmethod
    def thFixNonManifoldVerticesF():
        """呼叫既有非流形頂點修復公開入口（保留選取需求、訊息回報與 undo 行為）。"""
        from thRigToolsFiles.thFixNonManifoldVertices import (
            thFixSelectedNonManifoldVerticesF)
        return thFixSelectedNonManifoldVerticesF()

    def setFuncListF(self):
        # [label, [button, function]]
        self.funcList = [
            ['ui.toolboxes_1.common_box.general_functions', [
                ['ui.toolboxes_1.common_box.pivot_to_center_select_obj_apply',
                    'thPivotToWorldF(cmds.ls(sl=True))', 'https://youtu.be/9cMXzp6Tx4o'],
                ['ui.toolboxes_1.common_box.axial_snap_add_select_reference_object_at_the_en',
                    'thEditPivotF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])',
                    'https://youtu.be/2QyGkWUyVrs'],
                ['ui.toolboxes_1.common_box.pivot_snap_and_constrain_parent_add_select_refer',
                    'thAdsorptionAndConstrainF(cmds.ls(sl=True), "parent")', 'https://youtu.be/iCqEOzrqOmA'],
                ['ui.toolboxes_1.common_box.pivot_snap_and_constrain_point_add_select_refere',
                    'thAdsorptionAndConstrainF(cmds.ls(sl=True), "point")', 'https://youtu.be/iCqEOzrqOmA'],
                ['ui.toolboxes_1.common_box.filter_the_number_of_vretex_the_curve_with_the_s',
                    'ThSelectIsTypeCtrl(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])',
                    'https://youtu.be/PAS85dc1SHk'],
                ['ui.toolboxes_1.common_box.filter_out_the_same_mesh_add_select_reference_ob',
                    'cmds.select(thFindVtxSameF(cmds.ls(sl=True)),r=True)',
                    'https://youtu.be/FJ3_JF9Wm50'],
                ['ui.toolboxes_1.common_box.make_copies_based_on_the_number_of_selected_obje',
                    'thCopyAndAlignF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1])',
                    'https://youtu.be/QlslVI02gRc'],
                ['ui.toolboxes_1.common_box.copy_and_align_add_select_reference_object_at_th',
                    'thCopyAndAlignF(cmds.ls(sl=True)[:-1],cmds.ls(sl=True)[-1],True)',
                    'https://youtu.be/RCq_6jl7ML8'],
                ['ui.toolboxes_1.common_box.remove_namespace_direct_apply', 'thDelNamespaceF()',
                    'https://youtu.be/JBP87ARiXHE'],
                ['ui.toolboxes_1.common_box.delete_unknown_node_direct_apply', 'thDelUnknownF()', ''],
                ['ui.toolboxes_1.common_box.copy_currently_selected_object_names_select_obj_apply',
                    'ThUiToolBoxCommonBox.thCopySelectObjectNamesF()', ''],
                ['ui.toolboxes_1.common_box.print_the_currently_select_object_select_obj_app',
                    'thFromPythonPrintSelectF()', 'https://youtu.be/UhYaiwpO674'],
                ['ui.toolboxes_1.common_box.print_set_object_matrix_data_select_obj_apply',
                    'ThPrintSetMatrixData()', ''],
                ['ui.toolboxes_1.common_box.print_set_object_attr_values_select_obj_apply',
                    'ThPrintSetAttrData(None)', 'https://youtu.be/zqqySr_sAHA'],
                ['ui.toolboxes_1.common_box.print_set_object_attribute_values_translate_sele',
                    'ThPrintSetAttrData(["tx","ty","tz"])', 'https://youtu.be/zqqySr_sAHA'],
                ['ui.toolboxes_1.common_box.print_set_object_attr_value_rotate_select_obj_ap',
                    'ThPrintSetAttrData(["rx","ry","rz"])', 'https://youtu.be/zqqySr_sAHA'],
                ['ui.toolboxes_1.common_box.reverse_selection_order_select_objs_apply',
                    'cmds.select(cmds.ls(sl=True)[::-1])', 'https://youtu.be/csO-SoVm1C0'],
                ['ui.toolboxes_1.common_box.swap_names_select_two_objects_apply',
                    'ThRenameExchange([cmds.ls(sl=True)[0]], [cmds.ls(sl=True)[1]])',
                    'https://youtu.be/5mdf7qSOixI'],
                ['ui.toolboxes_1.common_box.swap_positions_select_two_objects_apply',
                    'thSwapPositionsF(cmds.ls(sl=True)[0], cmds.ls(sl=True)[1])',
                    ''],
                ['ui.toolboxes_1.common_box.clear_cgabblastpaneloptchangecallback_direct_app',
                    'thClearCgAbBlastPanelOptChangeCallbackF()',
                    ''],
                ['ui.toolboxes_1.common_box.print_user_script_nodes_direct_apply',
                    'thPrintUserScriptNodesF()',
                    ''], ], ],
            ['ui.toolboxes_1.common_box.open_file_path', [
                ['ui.toolboxes_1.common_box.open_this_file_path', 'thOpenPathF("file")', ''],
                ['ui.toolboxes_1.common_box.open_preset_path', 'thOpenPathF("default")', ''],
                ['ui.toolboxes_1.common_box.the_path_where_the_file_is_saved_when_opening_th', 'thOpenPathF("temp")',
                    ''],
                ['ui.toolboxes_1.common_box.batch_reference_select_file_apply', 'ThBatchReference()', ''], ], ],
            ['ui.toolboxes_1.common_box.polygon', [
                ['ui.toolboxes_1.common_box.vertex_value_transfer_select_the_reference_objec',
                    'ThSetMeshPoint().applyF(cmds.ls(sl=True)[0],cmds.ls(sl=True)[1])',
                    'https://youtu.be/CdPEMv5YY0M'],
                ['ui.toolboxes_1.common_box.vertex_value_transfer_standardize_shape_select_t',
                    'ThSetMeshPoint().applyF(cmds.ls(sl=True)[0],cmds.ls(sl=True)[1], isCorrectionBaseShape=True)', ''],
                ['ui.toolboxes_1.common_box.vertex_value_transfer_undo_direct_apply',
                    'ThSetMeshPoint().resetCoordinateF()', 'https://youtu.be/mpLkhd2haRw'],
                ['ui.toolboxes_1.common_box.close_all_blendshape_editing_states_direct_apply',
                    'ThEditBlendShape.offEditF()', 'https://youtu.be/XXMH9KMtKI0'],
                ['ui.toolboxes_1.common_box.rename_blendshape_and_skin_based_on_the_object_n',
                    'ThEditBlendShape.reBsNameF(isReSkin=True)', ''],
                ['ui.toolboxes_1.common_box.select_the_face_facing_the_camera_select_obj_app',
                    'thFaceToCamF(cmds.ls(sl=True)[0])', 'https://youtu.be/sXE7Ma_SYxw'],
                ['ui.toolboxes_1.common_box.remove_redundant_shapes_select_objects_apply',
                    'ThClearChShapeNode(cmds.ls(sl=True), True)', ''],
                ['ui.toolboxes_1.common_box.remove_redundant_shape_type_shape_direct_apply',
                    'ThClearChShapeNode(isPrint=True)', ''],
                ['ui.toolboxes_1.common_box.reset_render_stats_select_objects_apply',
                    'thSetRendAttr()', ''],
                ['ui.toolboxes_1.common_box.rebuild_mesh_blendshape_and_skinweight_select_me',
                    'ThReSkinAndBs(cmds.ls(sl=True))', 'https://youtu.be/fgDIeYi-NCo'],
                ['ui.toolboxes_1.common_box.rebuild_mesh_blendshape_and_skinweight_copy_sele',
                    'ThReSkinAndBs(cmds.ls(sl=True), True)', 'https://youtu.be/fgDIeYi-NCo'],
                ['ui.toolboxes_1.common_box.snap_vertices_to_nearest_select_the_vertex_to_re',
                    'ThSnapVerticesToNearest.stepSnapVerticesToNearestF()', 'https://youtu.be/53-2rop4qLo'],
                ['ui.toolboxes_1.common_box.set_selected_vertex_normals_select_the_vertex_to',
                    'ThCopyPointNormal.copySelectedVertexInfoF()', 'https://youtu.be/CF39ds6snAo'],
                ['ui.toolboxes_1.common_box.clean_small_blend_shape_changes_threshold_0_015',
                    'ThBlendShapeCleaner.appSelCleanSmallMorphChangesF(threshold=0.015)', ''],
                ['ui.toolboxes_1.common_box.flatten_model_to_uv_select_mesh_apply',
                    'thFlattenModelToUvF()', ''],
                ['ui.toolboxes_1.common_box.fix_non_manifold_vertices_select_mesh_apply',
                    'ThUiToolBoxCommonBox.thFixNonManifoldVerticesF()', ''], ], ],
            ['ui.toolboxes_1.common_box.shape_node', [
                ['ui.toolboxes_1.common_box.on_off_visibility_attr_select_apply',
                    'thSetShapeAttrF(cmds.ls(sl=True), "visibility")', ''],
                ['ui.toolboxes_1.common_box.on_off_template_attr_select_obj_apply',
                    'thSetShapeAttrF(cmds.ls(sl=True), "template")', ''], ], ],
            ['ui.toolboxes_1.common_box.material', [
                ['ui.toolboxes_1.common_box.select_to_shader_select_obj_apply',
                    'cmds.select(thGetMaterialF(cmds.ls(sl=True)), r=True)', ''],
                ['ui.toolboxes_1.common_box.apply_the_material_of_the_last_select_model_last',
                    'thUseSelMaterialF(cmds.ls(sl=True))', ''],
                ['ui.toolboxes_1.common_box.delete_local_material_after_applying_reference_m',
                    'thDeleteRepeatMaterialF(print_=True)', ''],
                ['ui.toolboxes_1.common_box.unlock_related_node_locks_due_to_material_specif',
                    'thUnlockDefaultNodesF()', ''], ], ],
            ['ui.toolboxes_1.common_box.animation', [
                ['ui.toolboxes_1.common_box.set_key_mode_to_spline_direct_apply',
                    'thKeyTangentModeF("spline")', ''],
                ['ui.toolboxes_1.common_box.set_key_mode_to_clamped_direct_apply',
                    'thKeyTangentModeF("clamped")', ''],
                ['ui.toolboxes_1.common_box.set_key_mode_to_linear_direct_apply',
                    'thKeyTangentModeF("linear")', ''], ], ],
            ['ui.toolboxes_1.common_box.maya_tool', [
                ['ui.toolboxes_1.common_box.set_driven_key',
                    'cmds.SetDrivenKey()', ''],
                ['ui.toolboxes_1.common_box.animation_curve_editor',
                    'cmds.GraphEditor()', ''],
                ['ui.toolboxes_1.common_box.component_editor',
                    'cmds.ComponentEditor()', ''],
                ['ui.toolboxes_1.common_box.blend_shape_editor',
                    'cmds.ShapeEditor()', ''],
                ['ui.toolboxes_1.common_box.material_editor',
                    'cmds.HypershadeWindow()', ''],
                ['ui.toolboxes_1.common_box.sculpting_brush_old',
                    'mel.eval("artPuttyToolScript 3")', ''],
                ['ui.toolboxes_1.common_box.namespace_editor',
                    'mel.eval("namespaceEditor")', ''], ], ], ]
        #
        for labelButtonFunc in self.funcList:
            addLabelItem(self.funcComboBox1, labelButtonFunc[0])
        self.funcComboBox1.setInputMaxWidthF()

    def setFuncListButtonF(self):
        # 清空
        self.funcComboBox2.clear()
        # 獲取 index
        index = self.funcComboBox1.currentIndex()
        # 創建
        for button in self.funcList[index][1]:
            addLabelItem(self.funcComboBox2, button[0])
        self.funcComboBox2.setInputMaxWidthF()


class ThUiToolBoxSelectSet(ThUiToolBox):
    # 列表項目是否隱藏：存在 item 的 data role，delegate 繪製時讀取
    HIDDEN_ROLE = QtCore.Qt.UserRole + 1

    class _HiddenDimItemDelegate(QtWidgets.QStyledItemDelegate):
        """隱藏物件的列表文字轉暗；滑鼠旋停稍微調亮；選取時維持明亮可讀。

        顏色每次繪製都取自 ThUiConfig 目前主題 palette 的 disabled／一般／
        selected 文字色，所以主題或 palette 換掉後不用重建 delegate 也會跟著更新。
        """

        HOVER_BLEND = 0.5  # hover 介於 dim 與正常文字色之間（不超過正常亮度）

        @staticmethod
        def textColorF(palette=None, selected=False, hovered=False):
            # QSS 會把清單 widget 的 palette 文字色蓋成一般文字色，主題色要從
            # ThUiConfig 取得；每次呼叫都重讀，主題切換後不用重建 delegate。
            if palette is None:
                palette = ThUiConfig.getPalette()
            if selected:
                return palette.color(QtGui.QPalette.HighlightedText)
            dim = palette.color(QtGui.QPalette.Disabled, QtGui.QPalette.Text)
            if not hovered:
                return dim
            normal = palette.color(QtGui.QPalette.Text)
            ratio = ThUiToolBoxSelectSet._HiddenDimItemDelegate.HOVER_BLEND
            channels = []
            for dimValue, normalValue in (
                    (dim.red(), normal.red()),
                    (dim.green(), normal.green()),
                    (dim.blue(), normal.blue())):
                value = int(round(dimValue + (normalValue - dimValue) * ratio))
                if normalValue >= dimValue:
                    value = min(value, normalValue)
                else:
                    value = max(value, normalValue)
                channels.append(value)
            return QtGui.QColor(*channels)

        def paint(self, painter, option, index):
            if not index.data(ThUiToolBoxSelectSet.HIDDEN_ROLE):
                super().paint(painter, option, index)
                return
            opt = QtWidgets.QStyleOptionViewItem(option)
            self.initStyleOption(opt, index)
            widget = opt.widget if opt.widget is not None else self.parent()
            style = (widget.style() if widget is not None
                     else QtWidgets.QApplication.style())
            textRect = style.subElementRect(
                QtWidgets.QStyle.SE_ItemViewItemText, opt, widget)
            text = opt.text
            opt.text = ''
            # 背景／選取底色交給 style（沿用 QSS）；文字自己畫才能蓋過 QSS 的 item 文字色
            style.drawControl(
                QtWidgets.QStyle.CE_ItemViewItem, opt, painter, widget)
            selected = bool(opt.state & QtWidgets.QStyle.State_Selected)
            hovered = bool(opt.state & QtWidgets.QStyle.State_MouseOver)
            color = self.textColorF(None, selected, hovered)
            painter.save()
            painter.setPen(color)
            elided = opt.fontMetrics.elidedText(
                text, QtCore.Qt.ElideRight, textRect.width())
            painter.drawText(textRect, int(opt.displayAlignment), elided)
            painter.restore()

    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.select_set.list_tool_sets', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/KCuxp1yLpc4')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.select_set.list_tool')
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
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.system = QtWidgets.QLineEdit()
        self.system.setText('mySetsSystem_data')
        layout3.addWidget(self.system)
        #
        self.inpSys = ThUiAppPushButton('<')
        self.inpSys.setObjectName('sizeBtn_20')
        self.inpSys.clicked.connect(self.inpSysF)
        layout3.addWidget(self.inpSys)
        #
        self.listWidget = ThUiListWidget()
        self.listWidget.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.listWidget.setItemDelegate(
            self._HiddenDimItemDelegate(self.listWidget))
        self.listWidget.itemSelectionChanged.connect(self.selectListObjF)
        self.listWidget.clicked.connect(self.selectListObjF)
        layout1.addWidget(self.listWidget)
        #
        # 列表高度滑桿：統一放在清單下方（2026-11-13 使用者定案）
        self.listSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.listSlider.setDpiHeightF()
        layout1.addWidget(self.listSlider)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        self.list_ = []
        button = ThUiAppPushButton('>')
        button.clicked.connect(lambda: self.addToListWidgetF())
        layout2.addWidget(button, 13)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton('H')
        button.clicked.connect(self.hideListObjsF)
        layout2.addWidget(button, 13)
        #
        button = ThUiAppPushButton('S')
        button.clicked.connect(self.showListObjsF)
        layout2.addWidget(button, 13)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.go_initial_value')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: thCtrlDefaultPoseF(self.list_))))
        layout2.addWidget(button, 31)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.refresh_list')
        button.clicked.connect(self.resetListF)
        layout2.addWidget(button, 30)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.select')
        button.clicked.connect(lambda: cmds.select(self.list_, r=True))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.select_add')
        button.clicked.connect(lambda: cmds.select(self.list_, add=True))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.select_exchange')
        button.clicked.connect(lambda: cmds.select(self.list_, tgl=True))
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.add_to_list')
        button.clicked.connect(self.addListF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.remove_from_list')
        button.clicked.connect(self.removeListF)
        layout2.addWidget(button)
        #
        self.listLineEdit = QtWidgets.QLineEdit()
        setKeyText(self.listLineEdit, 'ui.toolboxes_1.select_set.rename_press_enter_apply', 'placeholderText')
        self.listLineEdit.returnPressed.connect(self.listRenameF)
        layout1.addWidget(self.listLineEdit)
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
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_1.select_set.scale_attr_value')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.select_set.attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList(False)
        self.attrList.setDataF(['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz'])
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, layout3)
        #
        for i in [0, 0.3, 0.6, 0.9, 1.1, 1.3, 1.6, 2]:
            button = ThUiAppPushButton(str(i))
            button.clicked.connect(partial(self.scaleAttrObjListF, i))
            layout3.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.select_set.sets')
        self.layout.addWidget(grpBox)
        #
        self.setLayout = QtWidgets.QVBoxLayout()
        self.setLayout.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        self.setLayout.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(self.setLayout)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout.addLayout(layout2)
        #
        self.setsSystemData = {}
        self.setWidgetList = []
        #
        self.checkBox = thTrCheckBoxF('ui.toolboxes_1.select_set.save_location')
        self.checkBox.setChecked(True)
        layout2.addWidget(self.checkBox, 28)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.create')
        button.clicked.connect(self.addItemF)
        layout2.addWidget(button, 18)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.save')
        button.clicked.connect(self.saveSetsDataF)
        layout2.addWidget(button, 18)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.get')
        button.clicked.connect(self.getSetsDataF)
        layout2.addWidget(button, 18)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.del')
        button.clicked.connect(self.clearSetsWidgeAllF)
        layout2.addWidget(button, 18)
        #
        line = ThUiSeparationLine('H')
        self.setLayout.addWidget(line)
        #
        QtCore.QTimer.singleShot(0, self._initF)

    @thDoUndoF
    @thGetSysMessageF
    def scaleAttrObjListF(self, value):
        if not self.list_:
            return
        #
        errorList = self.scaleObjsAttrsF(
            self.list_, self.attrList.getDataF(), value)
        if errorList:
            cmds.warning(tr('ui.toolboxes_1.message.cannot_scale_the_following_attributes',
                            p0=errorList))

    @staticmethod
    def scaleObjsAttrsF(objs, attrList, value):
        """縮放屬性值（scale 用 (原始值-1)*value+1，只縮一次）；回傳失敗清單。"""
        errorList = []
        scaleAttrs = ('sx', 'sy', 'sz')
        for attr in attrList:
            if attr in scaleAttrs:
                continue
            for obj in objs:
                nodeAttr = '{}.{}'.format(obj, attr)
                try:
                    cmds.setAttr(nodeAttr, cmds.getAttr(nodeAttr) * value)
                except (RuntimeError, ValueError):
                    errorList.append([obj, attr])
        for attr in scaleAttrs:
            for obj in objs:
                nodeAttr = '{}.{}'.format(obj, attr)
                try:
                    cmds.setAttr(
                        nodeAttr, ((cmds.getAttr(nodeAttr) - 1) * value) + 1)
                except (RuntimeError, ValueError):
                    errorList.append([obj, attr])
        return errorList

    def inpSysF(self):
        selectList = cmds.ls(sl=True)
        self.system.setText(selectList[0] if selectList else '')

    def clearSetsWidgeAllF(self):
        for ui in self.setWidgetList:
            ui.close()
        self.setsSystemData = {}
        self.setWidgetList = []

    def getSetsDataF(self):
        sys = self.system.text()
        self.clearSetsWidgeAllF()
        self.setsSystemData = ThSaveObjsAttrData.loadFromNodeF(sys)
        for id, uiData in self.setsSystemData.items():
            self.addItemWidgetF(id, uiData[0], uiData[1])

    @thDoUndoF
    @thGetSysMessageF
    def saveSetsDataF(self):
        ThSaveObjsAttrData.saveToNodeF(self.system.text(), self.setsSystemData)

    def _findSetIdF(self):
        key_ = list(self.setsSystemData.keys())
        len_ = len(key_)
        id_ = len_ + 1
        for i in range(1, len_ + 1):
            if i not in key_:
                id_ = i
                break
        return id_

    @thDoUndoF
    @thGetSysMessageF
    def listRenameF(self):
        index = self.listWidget.currentRow()
        if index < 0:
            return
        newName = self.listLineEdit.text()
        newName = cmds.rename(self.list_[index], newName)
        self.list_[index] = newName
        self.addToListWidgetF(self.list_)

    def selectListObjF(self):
        # 選取／點擊時順便同步場景中的可見性狀態
        self.refreshHiddenStatesF()
        # 找目前選擇的對象
        selectItemList = self.listWidget.selectedItems()
        if not selectItemList:
            return
        # 找對象的 text
        selectItemTextList = [item.text() for item in selectItemList]
        cmds.select(selectItemTextList, r=True)
        #
        self.listLineEdit.setText(selectItemTextList[0])

    def removeListF(self):
        """移出列表工具"""
        sel = cmds.ls(sl=True, fl=True)
        self.addToListWidgetF(self.removeObjsFromListF(self.list_, sel))

    def addListF(self):
        """添加列表工具"""
        sel = cmds.ls(sl=True, fl=True)
        self.addToListWidgetF(self.addObjsToListF(self.list_, sel))

    @staticmethod
    def addObjsToListF(list_, objs):
        """列表工具加入物件；沿用 set 去重，不保證加入順序（現況）。"""
        return list(set(list_) | set(objs))

    @staticmethod
    def removeObjsFromListF(list_, objs):
        """列表工具移出物件；沿用 set 去重，不保證剩餘順序（現況）。"""
        return list(set(list_) - set(objs))

    def resetListF(self):
        """更新列表工具"""
        list_ = [n for n in self.list_ if cmds.objExists(n)]
        self.addToListWidgetF(list_)

    def addToListWidgetF(self, list_=None):
        """數據到列表工具"""
        self.list_ = list_ if not list_ is None else cmds.ls(sl=True, fl=True)
        self.listWidget.clear()
        for n in self.list_:
            self.listWidget.addItem(n)
        self.refreshHiddenStatesF()

    def showEvent(self, event):
        super().showEvent(event)
        self.refreshHiddenStatesF()

    @staticmethod
    def isObjHiddenF(obj):
        """回傳 obj 目前是否實際隱藏；找不到或查不到時安全回傳 False。"""
        try:
            if not isinstance(obj, str) or not obj:
                return False
            if not cmds.objExists(obj):
                return False
            node = obj.split('.', 1)[0].strip()
            if not node or not cmds.objExists(node):
                return False
            visited = set()
            current = node
            while current and current not in visited:
                visited.add(current)
                # 節點本身 visibility（transform、shape、DAG 節點都有）
                try:
                    if not cmds.getAttr(current + '.visibility'):
                        return True
                except Exception:
                    pass
                # display layer 隱藏（含父節點所屬圖層）
                try:
                    layers = cmds.listConnections(
                        current, type='displayLayer') or []
                except Exception:
                    layers = []
                for layer in layers:
                    try:
                        if not cmds.getAttr(layer + '.visibility'):
                            return True
                    except Exception:
                        pass
                # 父節點隱藏會讓整個子樹不可見
                try:
                    parents = cmds.listRelatives(
                        current, parent=True, fullPath=True) or []
                except Exception:
                    parents = []
                current = parents[0] if parents else None
            return False
        except Exception:
            return False

    def refreshHiddenStatesF(self):
        """重新查詢清單物件可見性並更新列表項目標記（僅事件時呼叫，不輪詢）。"""
        hiddenList = []
        for i in range(self.listWidget.count()):
            item = self.listWidget.item(i)
            if item is None:
                continue
            hidden = self.isObjHiddenF(item.text())
            hiddenList.append(hidden)
            if item.data(self.HIDDEN_ROLE) != hidden:
                item.setData(self.HIDDEN_ROLE, hidden)
        return hiddenList

    def hideListObjsF(self):
        cmds.hide(self.list_)
        self.refreshHiddenStatesF()

    def showListObjsF(self):
        cmds.showHidden(self.list_)
        self.refreshHiddenStatesF()

    def _hideObjsF(self, objs):
        cmds.hide(objs)
        self.refreshHiddenStatesF()

    def _showObjsF(self, objs):
        cmds.showHidden(objs)
        self.refreshHiddenStatesF()

    def _initF(self):
        self.listSlider.blockSignals(True)
        self.listSlider.setMinimum(50)
        self.listSlider.setMaximum(600)
        defaultHeight = 150
        self.listSlider.setValue(defaultHeight)
        self.listWidget.setHeightFromSliderF(defaultHeight)
        self.listSlider.blockSignals(False)
        self.listSlider.valueChanged.connect(self.listWidget.setHeightFromSliderF)

    def addItemF(self):
        """添加選擇集控件"""
        selectList = cmds.ls(sl=True, fl=True)
        if not selectList:
            return
        #
        data = []
        ifUndo = False if [n for n in selectList if '.' in n] else True
        if ifUndo and self.checkBox.isChecked():
            soad = ThSaveObjsAttrData(selectList)
            soad.saveF()
            data = soad.data
        else:
            data = [[n, None] for n in selectList]
        # 找 ID
        id_ = self._findSetIdF()
        # 保存數據
        text = selectList[0] + '...' if len(selectList) > 1 else selectList[0]
        self.setsSystemData[id_] = [data, text]
        # 創建
        self.addItemWidgetF(id_, data, text)

    def reLabelF(self, id_, ui):
        """更新標籤名稱"""
        self.setsSystemData[id_][1] = ui.text()

    def addItemWidgetF(self, id_, saveData, text):
        # 正規化資料（新舊格式都轉成 list），UI 只處理 list
        dataList = ThSaveObjsAttrData.toDataListF(saveData)
        # 獲取列表與值
        key_ = [n[0] for n in dataList]
        #
        widget = QtWidgets.QWidget()
        self.setLayout.addWidget(widget)
        self.setWidgetList.append(widget)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        widget.setLayout(layout1)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        listButton = ThUiAppPushButton(str(len(key_)))
        listButton.clicked.connect(lambda: self.addToListWidgetF(key_))
        layout2.addWidget(listButton, 18)
        #
        lineEdit = QtWidgets.QLineEdit(text)
        lineEdit.returnPressed.connect(lambda: self.reLabelF(id_, lineEdit))
        lineEdit.editingFinished.connect(lambda: self.reLabelF(id_, lineEdit))
        layout2.addWidget(lineEdit, 82)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.sel')
        button.clicked.connect(lambda: self.selectF(key_, 'r'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.sel_2')
        button.clicked.connect(lambda: self.selectF(key_, 'add'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('H')
        button.clicked.connect(lambda: self._hideObjsF(key_))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton('S')
        button.clicked.connect(lambda: self._showObjsF(key_))
        layout2.addWidget(button)
        #
        defaultButton = ThUiAppPushButton('←')
        layout2.addWidget(defaultButton)
        #
        saveButton = ThUiAppPushButton('→')
        layout2.addWidget(saveButton)
        # 判斷是否為變換
        ifUndo = True
        for n in key_:
            if '.' in n:
                ifUndo = False
                break
        if ifUndo:
            defaultButton.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: thCtrlDefaultPoseF(key_))))
        else:
            defaultButton.setEnabled(False)
        # 判斷數據有無
        value_ = [n[1] for n in dataList]
        ifData = False
        for v in value_:
            if not v is None:
                ifData = True
                break
        if ifData:
            saveButton.clicked.connect(
                thDoUndoF(thGetSysMessageF(lambda: ThSaveObjsAttrData(data=dataList).redoSaveF())))
        else:
            saveButton.setEnabled(False)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.select_set.del')
        button.clicked.connect(lambda: self.deleteItemWidgetF(widget, id_))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)

    @thDoUndoF
    @thGetSysMessageF
    def selectF(self, list_, mode='r'):
        self.selectObjsF(list_, mode)

    @staticmethod
    def selectObjsF(list_, mode='r'):
        """選取清單中存在的物件，找不到的統一 warning；回傳找不到的清單。"""
        found = [n for n in list_ if cmds.objExists(n)]
        missing = [n for n in list_ if not cmds.objExists(n)]
        if mode == 'add':
            cmds.select(found, add=True)
        else:
            cmds.select(found, r=True)
        if missing:
            cmds.warning(tr('ui.toolboxes_1.message.cannot_find_the_following_objects',
                            p0=missing))
        return missing

    def deleteItemWidgetF(self, ui, id_):
        ui.close()
        # 刪除數據
        self.setsSystemData.pop(id_)
        self.setWidgetList.remove(ui)


class ThUiToolBoxSelectType(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.select_type.select_type_object', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/bg4VfXbZYtw')
        parent.addWidget(self)
        #
        grpBox, layout1 = thUiSectionF(self.layout)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_1.select_type.the_get_object_type_input_box_with_a_name_will_r')
        self.topBotton.addHelpTextF(label)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.select_type.get_type')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.customType = QtWidgets.QLineEdit()
        layout3.addWidget(self.customType, 55)
        #
        thUiButtonF(layout3, '<', self.getObjTypeF, 20)
        thUiButtonF(layout3, key='ui.toolboxes_1.select_type.reset', slot=self.reObjTypeF, stretch=25)
        #
        fIndex += 1
        self.typeLabel = thTrLabelF('ui.toolboxes_1.select_type.select_type')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, self.typeLabel)
        #
        self.selType = ThUiComboBox()
        self.setSelTypeListF()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.selType)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.select_type.select_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.setSelModeListF()
        self.selMode = ThUiRadioButtonBox([n[0] for n in self.selModeList], 2, 'V', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.selMode)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.ifSelUp = thTrCheckBoxF('ui.toolboxes_1.select_type.select_to_transform')
        self.ifSelUp.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ifSelUp)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.select_type.apply', slot=self.applyF)
        # 附屬功能
        grpBox, layout1 = thUiSectionF(self.layout, title_key='ui.toolboxes_1.select_type.auxiliary_function', layoutCls=QtWidgets.QHBoxLayout)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.select_type.select_up', slot=lambda: cmds.pickWalk(d='up'))
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.select_type.select_down', slot=lambda: cmds.pickWalk(d='down'))

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        sel = cmds.ls(sl=True)
        appType = self.selTypeList[self.selType.currentIndex()]
        customTypeText = self.customType.text()
        if customTypeText.strip():
            appType = customTypeText
        sto = ThSelectTypeObject(
            objs=sel, mode=self.selModeList[self.selMode.isCheckedIdF()][1], type=appType,
            transform=self.ifSelUp.isChecked())
        sto.selectObjsF()

    def reObjTypeF(self):
        self.customType.setText('')
        self.typeLabel.setHidden(False)
        self.selType.setHidden(False)

    def getObjTypeF(self):
        sel = cmds.ls(sl=True)
        if not sel:
            self.customType.setText('')
            self.typeLabel.setHidden(False)
            self.selType.setHidden(False)
        else:
            objTypeList = thTypeF([sel[0]])
            self.customType.setText(objTypeList[0])
            self.typeLabel.setHidden(True)
            self.selType.setHidden(True)
        cmds.select(cl=True)

    def setSelTypeListF(self):
        self.selTypeList = [
            'transform',
            'mesh',
            'nurbsCurve',
            '-' * 30,
            'joint',
            'skinCluster',
            'locator',
            'ikHandle',
            '-' * 30,
            'parentConstraint',
            'pointConstraint',
            'orientConstraint',
            'scaleConstraint',
            'aimConstraint',
            '-' * 30,
            'blendShape',
            'cluster',
            'lattice',
            'wire',
            'blend',
            'nonlinear',
            'sculpt',
            'expression',
            '-' * 30,
            'nucleus',
            'nCloth',
            'hairSystem',
            '-' * 30,
            'animLayer']
        for label in self.selTypeList:
            self.selType.addItem(label)
        self.selType.setInputMaxWidthF()

    def setSelModeListF(self):
        self.selModeList = [['ui.toolboxes_1.select_type.all_sub_levels', 'father'],
            ['ui.toolboxes_1.select_type.filter_currently_objs', 'select'],
            ['ui.toolboxes_1.select_type.search_the_entire_scene', 'scenes'],
            ['ui.toolboxes_1.select_type.search_in_history', 'history'],
            ['ui.toolboxes_1.select_type.find_in_link', 'connect']]


class ThUiToolBoxCommonSkinTools(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.common_skin_tools.joint_toolset', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/POztehTD__8')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_skin_tools.create_mesh_from_select_joints')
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
        label = thTrLabelF('ui.toolboxes_1.common_skin_tools.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.createMeshList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.createMeshList)
        #
        fIndex += 1
        label = QtWidgets.QLabel('influences:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.createMeshInf = ThUiSpinBox(5)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.createMeshInf)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.common_skin_tools.create_mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.modeList = [['ui.toolboxes_1.common_skin_tools.by_selection_object', 1],
            ['ui.toolboxes_1.common_skin_tools.by_selection_object_ex', 2],
            ['ui.toolboxes_1.common_skin_tools.contains_sub_levels', 3]]
        self.mode = ThUiRadioButtonBox([n[0] for n in self.modeList], 1, 'V', tr_keys=True)
        self.mode.bg.buttonClicked.connect(self.createMeshChShowF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mode)
        #
        self.exWidget = ThUiFrameGrp()
        layout1.addWidget(self.exWidget)
        #
        layout1_1 = QtWidgets.QVBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.exWidget.setLayout(layout1_1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(0, 0, 0, 0)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout2_1)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_1.common_skin_tools.offset')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.exOffset = ThUiDoubleSpinBox(ecimals=4, value_=.1)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.exOffset)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_1.common_skin_tools.direction')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.aimList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.aim = ThUiRadioButtonBox([n[0] for n in self.aimList], 1, 'H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.aim)
        #
        fIndex_1 += 1
        line = ThUiSeparationLine('H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex_1 += 1
        self.exLoop = thTrCheckBoxF('ui.toolboxes_1.common_skin_tools.do_loop')
        self.exLoop.setChecked(False)
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.FieldRole, self.exLoop)
        #
        self.chWidget = ThUiFrameGrp()
        layout1.addWidget(self.chWidget)
        #
        layout1_1 = QtWidgets.QHBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.chWidget.setLayout(layout1_1)
        #
        self.createMeshLoop = thTrCheckBoxF('ui.toolboxes_1.common_skin_tools.do_loop')
        self.createMeshLoop.setChecked(True)
        layout1_1.addWidget(self.createMeshLoop)
        #
        line = ThUiSeparationLine('V')
        layout1_1.addWidget(line)
        #
        self.createMeshSkin = thTrCheckBoxF('ui.toolboxes_1.common_skin_tools.automatic_skin')
        self.createMeshSkin.setChecked(True)
        layout1_1.addWidget(self.createMeshSkin)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_skin_tools.apply')
        button.clicked.connect(self.createMeshApplyF)
        layout2.addWidget(button)
        #
        self.createMeshSkinButton = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_skin_tools.skin')
        self.createMeshSkinButton.clicked.connect(self.createMeshSkinApplyF)
        layout2.addWidget(self.createMeshSkinButton)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_skin_tools.smooth_mesh')
        button.clicked.connect(self.smoothMeshF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_skin_tools.copy_new_mesh')
        button.clicked.connect(self.copyNewMeshF)
        layout2.addWidget(button)
        #
        self.createMeshChShowF()
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.common_skin_tools.toolset')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.common_skin_tools.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.appFuncListOpenF)
        layout1.addWidget(button)
        #
        self.toolsetButton = ThUiAppPushButton('?')
        self.toolsetButton.setObjectName('sizeBtn_10')
        self.toolsetButton.clicked.connect(self.appFuncListOpenHelpF)
        layout1.addWidget(self.toolsetButton)

    @thDoUndoF
    @thGetSysMessageF
    def copyNewMeshF(self):
        selectList = cmds.ls(sl=True)
        typeList = thTypeF(selectList)
        doSelectList = [_s for _s, _t in zip(selectList, typeList) if _t == 'mesh']
        if not doSelectList:
            return
        #
        newMeshList = []
        for _s in doSelectList:
            jointList = thFindSkinJointF([_s])
            #
            dts = ThDefToSkin('ThUiToolBoxCommonSkinTools__copyNewMeshF')
            dts.applyF([_s], jointList, 50, True, False, False, False, 'y')
            cmds.parent(dts.newMeshList[0], w=True)
            cmds.delete(dts.systemName)
            newName = cmds.rename(dts.newMeshList[0], f'{selectList[0]}#')
            newMeshList.append(newName)
        #
        cmds.hide(doSelectList)
        cmds.select(newMeshList, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def smoothMeshF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        nodeList = []
        for s in selectList:
            result = cmds.polySmooth(
                s,
                mth=0, sdt=2, ovb=1, ofb=3, ofc=0, ost=0, ocr=1, dv=1, bnr=1,
                c=1, kb=1, ksb=1, khe=0, kt=1, kmb=1, suv=1, peh=0, sl=1,
                dpe=1, ps=0.1, ro=1, ch=1)
            if result:
                nodeList.extend(result)
        #
        cmds.select(selectList + nodeList)

    @thDoUndoF
    @thGetSysMessageF
    def createMeshSkinApplyF(self):
        if self.createMeshCls:
            newMesh = self.createMeshCls.newMesh
            cmds.delete(newMesh, ch=True)
            jointList = self.createMeshList.getDataF()
            cmds.skinCluster(
                jointList, newMesh, mi=self.createMeshInf.value(), dr=4.0, tsb=True)
            cmds.select(newMesh, r=True)

    def createMeshChShowF(self):
        id_ = self.modeList[self.mode.isCheckedIdF()][1]
        self.createMeshSkinButton.setHidden(True if id_ != 1 else False)
        self.exWidget.setHidden(False if id_ == 2 else True)
        self.chWidget.setHidden(False if id_ == 3 else True)

    @thDoUndoF
    @thGetSysMessageF
    def createMeshApplyF(self):
        selectList = self.createMeshList.getDataF()
        if not selectList:
            return
        id_ = self.modeList[self.mode.isCheckedIdF()][1]
        if id_ == 1:
            self.createMeshCls = ThCoordinateCreateMesh(selectList)
        elif id_ == 2:
            ThCoordinateCreateMeshLocal(
                objList=selectList, maxInfluences=self.createMeshInf.value(),
                axis=self.aimList[self.aim.isCheckedIdF()][1], offset=self.exOffset.value(),
                loop=self.exLoop.isChecked())
        elif id_ == 3:
            ThCreateChPoly(
                selectList, self.createMeshLoop.isChecked(), self.createMeshSkin.isChecked(),
                self.createMeshInf.value())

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
        self.funcList = [['ui.toolboxes_1.common_skin_tools.on_off_all_skin_envelope_attr_direct_apply',
            'ThSwitchSkinAll("envelope")', 'https://youtu.be/PZcc1CXFmFA'],
            ['ui.toolboxes_1.common_skin_tools.on_off_all_skin_skinningmethod_attr_direct_apply',
                'ThSwitchSkinAll("skinningMethod")', 'https://youtu.be/oeirDlbFs68'],
            ['ui.toolboxes_1.common_skin_tools.on_off_joint_segmentscalecompensate_attr_select',
                'thSwitchJointScaleAttrF(cmds.ls(sl=True))', 'https://youtu.be/wNwIC3bkdDo'],
            ['ui.toolboxes_1.common_skin_tools.reset_the_skin_bind_pose_select_root_joint_apply',
                'thResetBindPoseF()', ''],
            ['ui.toolboxes_1.common_skin_tools.create_joint_on_select_vertex_select_vertex_appl',
                'thVtxJointF(cmds.ls(sl=True, fl=True))', 'https://youtu.be/m39PLXLaFEc'],
            ['ui.toolboxes_1.common_skin_tools.show_hide_joints_select_joint_apply',
                'thJointDrawStyleF(cmds.ls(sl=True))', 'https://youtu.be/fiXxomzEVN0'],
            ['ui.toolboxes_1.common_skin_tools.select_skin_nodes_select_model_apply',
                'cmds.select(thFindSkinNodeF(cmds.ls(sl=True)), r=True)',
                'https://youtu.be/c8YAHrPwWvg'],
            ['ui.toolboxes_1.common_skin_tools.joint_vertex_select_model_and_joint_apply',
                'self.jointToVtxF()', 'https://youtu.be/aFxx7wumx84'],
            ['ui.toolboxes_1.common_skin_tools.joint_model_select_joint_apply', 'self.jointToMeshF()',
                'https://youtu.be/BMilE9LIMFs'],
            ['ui.toolboxes_1.common_skin_tools.model_joints_select_the_model_apply', 'self.meshToJointF()',
                'https://youtu.be/DtDxIg3Jy48'],
            ['ui.toolboxes_1.common_skin_tools.select_vertex_with_a_weight_value_other_than_1_s',
                'self.selectWeightNotFullF()', 'https://youtu.be/dPePS2kTZy8'],
            ['ui.toolboxes_1.common_skin_tools.select_vertices_influenced_by_specified_joints_o',
                'thSelectSkinVtxF()', ''],
            ['ui.toolboxes_1.common_skin_tools.move_weights_to_new_joint_select_joint_apply',
                'ThMoveSkinWeightToNewJoint(cmds.ls(sl=True))', 'https://youtu.be/S3qA76VddoQ'],
            ['ui.toolboxes_1.common_skin_tools.create_a_summary_group_based_on_the_number_of_ch',
                'ThJointLayoutGrp()', 'https://youtu.be/ROLrDwddUMg'],
            ['ui.toolboxes_1.common_skin_tools.test_joint_weighe_animation_select_objects_apply',
                'ThSetTestPoseAnim(cmds.ls(sl=True))', ''],
            ['ui.toolboxes_1.common_skin_tools.get_matrix_data_select_objs_apply',
                'ThMatrixSetPose.getF(cmds.ls(sl=True))', ''],
            ['ui.toolboxes_1.common_skin_tools.set_matrix_data_select_objs_apply',
                'ThMatrixSetPose.setF()', ''],
            ['ui.toolboxes_1.common_skin_tools.set_deltamush_weights_from_soft_selection_run_af',
                'ThSetDeltaMushWeight().setWeightF()', ''],
            ['ui.toolboxes_1.common_skin_tools.set_deltamush_weights_from_soft_selection_back_s',
                'ThSetDeltaMushWeight().backF()', '']]
        for label in self.funcList:
            addLabelItem(self.funcComboBox, label[0])
        self.funcComboBox.setInputMaxWidthF()

    @thDoUndoF
    @thGetSysMessageF
    def selectWeightNotFullF(self):
        ThSelectWeightVtx()

    @thDoUndoF
    @thGetSysMessageF
    def meshToJointF(self):
        cmds.select(thFindSkinJointF(cmds.ls(sl=True)), r=True)

    @thDoUndoF
    @thGetSysMessageF
    def jointToMeshF(self):
        cmds.select(thFindJointConnectMeshF(cmds.ls(sl=True)), r=True)

    @thDoUndoF
    @thGetSysMessageF
    def jointToVtxF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        typeList = thTypeF(selectList)
        meshList = [selectList[i] for i, n in enumerate(typeList) if n == 'mesh']
        jointList = [selectList[i] for i, n in enumerate(typeList) if n == 'joint']
        thSelectJointVtxF(jointList, meshList[0])


class ThUiToolBoxSkinJoint(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.skin_joint.edit_joint', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/Ud5ThPAm15U')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_joint.create_joint')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.joints')
        button.clicked.connect(cmds.JointTool)
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.center_world')
        button.clicked.connect(self.createJointF)
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.center_obj')
        button.clicked.connect(self.createSelectJointF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_joint.adjust_number_joint_segments')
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
        label = thTrLabelF('ui.toolboxes_1.skin_joint.quantity')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.mjqQuantity = ThUiSpinBox(value_=5)
        layout3.addWidget(self.mjqQuantity, 20)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.select_start_end_apply')
        button.clicked.connect(self.mjqApplyF)
        layout3.addWidget(button, 80)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_joint.edit_joint_display_state')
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.show_axis')
        button.clicked.connect(self.displayJointAxialApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.set_axis')
        button.clicked.connect(cmds.OrientJointOptions)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.set_end_joint_axis')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(lambda: ThJointAxialToWorld(cmds.ls(sl=True)))))
        layout2.addWidget(button)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.select_child_joints')
        button.clicked.connect(self.selectChJointApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.set_size')
        button.clicked.connect(lambda: mel.eval('jdsWin()'))
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_joint.reset_parent_child_layer')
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
        label = thTrLabelF('ui.toolboxes_1.skin_joint.axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.rpModeList = [['path', 'path'], ['sets', 'sets']]
        self.rpMode = ThUiRadioButtonBox(
            [n[0] for n in self.rpModeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.rpMode)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.rpSaveAttrData = thTrCheckBoxF('ui.toolboxes_1.skin_joint.save_attribute_values')
        self.rpSaveAttrData.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.rpSaveAttrData)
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
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.apply_select_object')
        button.clicked.connect(self.parentRedoF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.select_list_objs')
        button.clicked.connect(self.parentRedoSelectF)
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_joint.mirror_joint')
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
        label = thTrLabelF('ui.toolboxes_1.skin_joint.axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mjAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.mjRadioButton = ThUiRadioButtonBox(
            [n[0] for n in self.mjAxialList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mjRadioButton)
        #
        fIndex += 1
        self.mirrorCheckBox = thTrCheckBoxF('ui.toolboxes_1.skin_joint.automatically_rename_left_right')
        self.mirrorCheckBox.setChecked(True)
        self.mirrorCheckBox.stateChanged.connect(self.mirrorCheckBoxShowF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mirrorCheckBox)
        #
        fIndex += 1
        self.mirrorWidget = QtWidgets.QWidget()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mirrorWidget)
        self.mirrorCheckBoxShowF()
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        self.mirrorWidget.setLayout(layout2)
        #
        self.mirrorLineEdit1 = QtWidgets.QLineEdit()
        self.mirrorLineEdit1.setPlaceholderText('Left_')
        layout2.addWidget(self.mirrorLineEdit1)
        #
        label = QtWidgets.QLabel('>')
        layout2.addWidget(label)
        #
        self.mirrorLineEdit2 = QtWidgets.QLineEdit()
        self.mirrorLineEdit2.setPlaceholderText('Right_')
        layout2.addWidget(self.mirrorLineEdit2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_joint.apply_select_object')
        button.clicked.connect(self.mirrorJointF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def mjqApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThModifyJointQuantity(selectList, self.mjqQuantity.value())

    @thDoUndoF
    @thGetSysMessageF
    def parentRedoF(self):
        mode = self.rpModeList[self.rpMode.isCheckedIdF()][1]
        if mode == 'path':
            ThReconstructionParentOld(
                cmds.ls(sl=True),
                isSaveAttr=self.rpSaveAttrData.isChecked()).applyF()
        else:
            ThReconstructionParent(
                cmds.ls(sl=True),
                isSaveAttr=self.rpSaveAttrData.isChecked()).applyF()

    @thDoUndoF
    def parentRedoSelectF(self):
        mode = self.rpModeList[self.rpMode.isCheckedIdF()][1]
        if mode == 'path':
            ThReconstructionParentOld().selectF()
        else:
            ThReconstructionParent().selectF()

    @thDoUndoF
    @thGetSysMessageF
    def selectChJointApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        jointList = []
        for n in selectList:
            jointList.extend(cmds.listRelatives(n, ad=True, f=True, type='joint') or [])
            if cmds.nodeType(n) == 'joint':
                jointList.append(n)
        cmds.select(jointList[::-1], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def displayJointAxialApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThTransformDisplay(
            selectList=selectList, attr='axes', parent=True, type='joint')

    @thDoUndoF
    @thGetSysMessageF
    def mirrorJointF(self):
        axialLndex = self.mjRadioButton.isCheckedIdF()
        #
        thMirrorJointF(
            joints=cmds.ls(sl=True), axial=self.mjAxialList[axialLndex][1],
            renameName=[self.mirrorLineEdit1.text(), self.mirrorLineEdit2.text()],
            automaticRe=self.mirrorCheckBox.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def createJointF(self):
        cmds.select(cl=True)
        cmds.joint()

    @thDoUndoF
    @thGetSysMessageF
    def createSelectJointF(self):
        thSelCreateJointF(cmds.ls(sl=True, fl=True))

    def mirrorCheckBoxShowF(self):
        if self.mirrorCheckBox.isChecked():
            self.mirrorWidget.hide()
        else:
            self.mirrorWidget.show()


class ThUiToolBoxCopyWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.copy_weight.copy_weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/6Z0SCRwL4BA')
        parent.addWidget(self)
        #
        grpBox, layout1 = thUiSectionF(self.layout, title_key='ui.toolboxes_1.copy_weight.copy_weight_method_1')
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_1.copy_weight.built_in_automatic_skinning')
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
        label = thTrLabelF('ui.toolboxes_1.copy_weight.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.copyWeightList1 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.copyWeightList1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.copy_weight.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.copyWeightList2 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.copyWeightList2)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.copy_weight.swap_list')
        button.clicked.connect(self.exchangeCopyWeightListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.copy_weight.mode')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.cwCopyMode = ThUiComboBox()
        self.setCwCopyModeF()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.cwCopyMode)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.copy_weight.apply', slot=self.copyWeight1F)
        #
        grpBox, layout1 = thUiSectionF(self.layout, title_key='ui.toolboxes_1.copy_weight.copy_weight_method_2')
        #
        layout2 = thUiRowF(layout1)
        #
        self.autoSkinCheckBox = thTrCheckBoxF('ui.toolboxes_1.copy_weight.automatic_skin')
        self.autoSkinCheckBox.setChecked(True)
        layout2.addWidget(self.autoSkinCheckBox)
        #
        self.copyWeightCheckBox = thTrCheckBoxF('ui.toolboxes_1.copy_weight.copy_weight')
        self.copyWeightCheckBox.setChecked(True)
        layout2.addWidget(self.copyWeightCheckBox)
        #
        thUiButtonRowF(layout1, [
            ('ui.toolboxes_1.copy_weight.apply_add_sel_ref_2', self.copyWeight2F),
            ('ui.toolboxes_1.copy_weight.interactive_copy_add_sel_ref', self.copyWeight2_1F)])
        #
        grpBox, layout1 = thUiSectionF(self.layout, title_key='ui.toolboxes_1.copy_weight.copy_weight_method_3_undo')
        #
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_1.copy_weight.this_function_is_to_copy_the_model_weights_with')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.copy_weight.apply_add_sel_ref', slot=self.copyWeight3F)

    def setCwCopyModeF(self):
        self.cwCopyModeList = [['closestJoint', 'closestJoint'], ['oneToOne', 'oneToOne'],
            ['name', 'name'], ['uv', 'uv'], ['pointData', 'pointData']]
        for label in self.cwCopyModeList:
            self.cwCopyMode.addItem(label[0])
        self.cwCopyMode.setInputMaxWidthF()

    @thDoUndoF
    @thGetSysMessageF
    def copyWeight1F(self):
        mode = self.cwCopyModeList[self.cwCopyMode.currentIndex()][1]
        #
        list1 = self.copyWeightList1.getDataF()
        list2 = self.copyWeightList2.getDataF()
        #
        if mode == 'pointData':
            if len(list1) != len(list2):
                return
            #
            for _l1, _l2 in zip(list1, list2):
                ThCopyWeightApi().copyWeightF(_l1, _l2)
        else:
            csaw = ThCopySkinAndWeight(list1, list2)
            csaw.copySkinF()
            csaw.copyWeightF(mode)
            csaw.setMaxInfluencesF()

    @thDoUndoF
    @thGetSysMessageF
    def copyWeight3F(self):
        selectList = cmds.ls(sl=True)
        if len(selectList) > 1:
            ThCopyWeightApi().copyWeightF(selectList[1], selectList[0])

    @thDoUndoF
    @thGetSysMessageF
    def copyWeight2_1F(self):
        sel = cmds.ls(sl=True)
        if len(sel) != 2:
            cmds.warning(tr('ui.toolboxes_1.copy_weight.please_select_inp_out_apply'))
        csaw = ThCopySkinAndWeight([sel[1]], [sel[0]])
        csaw.copySkinF()
        csaw.copyWeightF()
        csaw = ThCopySkinAndWeight([sel[0]], [sel[1]])
        csaw.copyWeightF()
        csaw.setMaxInfluencesF()
        cmds.select(sel[1], r=True)

    @thDoUndoF
    @thGetSysMessageF
    def copyWeight2F(self):
        sel = cmds.ls(sl=True)
        csaw = ThCopySkinAndWeight([sel[-1]], sel[:-1])
        if self.autoSkinCheckBox.isChecked():
            csaw.copySkinF()
        if self.copyWeightCheckBox.isChecked():
            csaw.copyWeightF()
        csaw.setMaxInfluencesF()
        cmds.select(sel[0], r=True)
        sys.stdout.write(tr('ui.toolboxes_1.copy_weight.apply_done'))

    def exchangeCopyWeightListF(self):
        list1 = self.copyWeightList1.getDataF()
        list2 = self.copyWeightList2.getDataF()
        self.copyWeightList1.setDataF(list2)
        self.copyWeightList2.setDataF(list1)


class ThUiToolBoxSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_1.skin_weight.edit_weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/JZFxtD7arvc')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_weight.edit_local_weights_undo')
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
        layout1.addLayout(layout2, 70)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.local_select_faces_apply')
        button.clicked.connect(self.spdsApp1F)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.import_weights_direct_apply')
        button.clicked.connect(self.spdsApp2F)
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2, 70)
        #
        button = ThUiAppPushButton('H')
        button.clicked.connect(lambda: self.spdsHSF('hide'))
        layout2.addWidget(button, 15)
        #
        button = ThUiAppPushButton('S')
        button.clicked.connect(lambda: self.spdsHSF('show'))
        layout2.addWidget(button, 15)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.select_local_object')
        button.clicked.connect(self.spdsSelLocalF)
        layout2.addWidget(button, 70)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.del_save')
        button.clicked.connect(self.spdsApp3F)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_weight.paint')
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
        self.toVtxCheckBox = thTrCheckBoxF('ui.toolboxes_1.skin_weight.to_vertex')
        self.toVtxCheckBox.setChecked(True)
        layout1.addWidget(self.toVtxCheckBox)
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
        label = QtWidgets.QLabel('opacity:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('0.05')
        button.clicked.connect(lambda: self.setPaintOpacityF(.05))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.25')
        button.clicked.connect(lambda: self.setPaintOpacityF(.25))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.5')
        button.clicked.connect(lambda: self.setPaintOpacityF(.5))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.75')
        button.clicked.connect(lambda: self.setPaintOpacityF(.75))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.setPaintOpacityF(1))
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel('replace:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('0')
        button.clicked.connect(lambda: self.paintWeightF('absolute', 0))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.2')
        button.clicked.connect(lambda: self.paintWeightF('absolute', .2))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.4')
        button.clicked.connect(lambda: self.paintWeightF('absolute', .4))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.6')
        button.clicked.connect(lambda: self.paintWeightF('absolute', .6))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.8')
        button.clicked.connect(lambda: self.paintWeightF('absolute', .8))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.paintWeightF('absolute', 1))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('add:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('0.25')
        button.clicked.connect(lambda: self.paintWeightF('additive', .25))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.5')
        button.clicked.connect(lambda: self.paintWeightF('additive', .5))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.75')
        button.clicked.connect(lambda: self.paintWeightF('additive', .75))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('1')
        button.clicked.connect(lambda: self.paintWeightF('additive', 1))
        layout3.addWidget(button)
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
        button = ThUiAppPushButton('.75')
        button.clicked.connect(lambda: self.paintWeightF('scale', .75))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.5')
        button.clicked.connect(lambda: self.paintWeightF('scale', .5))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0.25')
        button.clicked.connect(lambda: self.paintWeightF('scale', .25))
        layout3.addWidget(button)
        #
        button = ThUiAppPushButton('0')
        button.clicked.connect(lambda: self.paintWeightF('scale', 0))
        layout3.addWidget(button)
        #
        fIndex += 1
        label = QtWidgets.QLabel('smooth:')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        button = ThUiAppPushButton('-')
        button.clicked.connect(lambda: self.paintWeightF('smooth', .5))
        layout3.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        button = ThUiAppPushButton('paint')
        button.clicked.connect(lambda: self.paintWeightF())
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_weight.edit_joint_weight_lock_status')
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
        label = thTrLabelF('ui.toolboxes_1.skin_weight.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ejList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ejList)
        #
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_1.skin_weight.select_joint_apply_add_model_apply_will_automati')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.on')
        button.clicked.connect(lambda: self.lockWeightJointF('lock'))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.off')
        button.clicked.connect(lambda: self.lockWeightJointF('nulock'))
        layout2.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_1.skin_weight.other_tools')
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
        self.otherTool = ThUiComboBox()
        self.otherToolList = [
            ['ui.toolboxes_1.skin_weight.mirror_weight', 'mirrorWeight'],
            ['ui.toolboxes_1.skin_weight.add_infuence', 'addInfuence'],
            ['ui.toolboxes_1.skin_weight.remove_unused_infuences', 'removeUnusedInfuences']]
        for label in self.otherToolList:
            addLabelItem(self.otherTool, label[0])
        self.otherTool.setInputMaxWidthF()
        layout2.addWidget(self.otherTool, 70)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_1.skin_weight.apply')
        button.clicked.connect(self.applyOtherToolF)
        layout2.addWidget(button, 30)

    @thDoUndoF
    @thGetSysMessageF
    def applyOtherToolF(self):
        mode = self.otherToolList[self.otherTool.currentIndex()][1]
        appDict = {
            'addInfuence': self._addInfuenceF,
            'mirrorWeight': cmds.MirrorSkinWeightsOptions,
            'removeUnusedInfuences': cmds.RemoveUnusedInfluences}
        appDict[mode]()

    def _addInfuenceF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        typeList = thTypeF(selectList)
        meshList = [s for s, t in zip(selectList, typeList) if t == 'mesh']
        jointList = [s for s, t in zip(selectList, typeList) if t == 'joint']
        for n in meshList:
            for nn in jointList:
                try:
                    cmds.skinCluster(n, e=True, wt=0, ai=nn)
                except:
                    pass

    @thDoUndoF
    @thGetSysMessageF
    def spdsSelLocalF(self):
        spds = ThSimplifyPolyDoSkin()
        if not spds.data:
            return
        #
        try:
            cmds.select(spds.data['select'], r=True)
        except:
            pass

    def spdsHSF(self, mode):
        spds = ThSimplifyPolyDoSkin()
        spds.hiddenF(mode)

    @thDoUndoF
    @thGetSysMessageF
    def spdsApp3F(self):
        spds = ThSimplifyPolyDoSkin()
        spds.deleteF()

    @thDoUndoF
    @thGetSysMessageF
    def spdsApp2F(self):
        spds = ThSimplifyPolyDoSkin()
        spds.copyWeightF()

    @thDoUndoF
    @thGetSysMessageF
    def spdsApp1F(self):
        selectList = cmds.ls(sl=True)
        spds = ThSimplifyPolyDoSkin(selectList)
        spds.simplifyF()

    @thDoUndoF
    @thGetSysMessageF
    def lockWeightJointF(self, mode):
        """鎖定指定 joint weight"""
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        typeList = thTypeF(selectList)
        selectMeshList = []
        for i, type in enumerate(typeList):
            if type == 'mesh':
                selectMeshList.append(selectList[i])
        #
        uiMesh = self.ejList.getDataF()
        if uiMesh or selectMeshList:
            if selectMeshList:
                ThLockJointWeight(selectList, mode)
            else:
                ThLockJointWeight(selectList + uiMesh, mode)
        if selectMeshList:
            self.ejList.setDataF(selectMeshList)

    def setPaintOpacityF(self, value):
        currentCtx = cmds.currentCtx()
        if currentCtx == 'selectSuperContext':
            return
        cmds.artAttrSkinPaintCtx(currentCtx, e=True, opacity=value)

    @thDoUndoF
    @thGetSysMessageF
    def paintWeightF(self, selectedattroper=None, value=None):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        # lock
        if not '.' in selectList[0]:
            typeList = thTypeF(selectList)
            if not 'mesh' in typeList:
                return
            if 'joint' in typeList:
                ThLockJointWeight(selectList, 'lock')
        # 轉為頂點
        if self.toVtxCheckBox.isChecked():
            cmds.select(cmds.polyListComponentConversion(selectList, tv=True), r=True)
        thSetPaintWeightFreeF(selectList)
        cmds.ArtPaintSkinWeightsToolOptions()
        # 設定筆刷
        if not selectedattroper is None and not value is None:
            if value == 0 or value == 1:
                cmds.artAttrSkinPaintCtx(cmds.currentCtx(), e=True, opacity=1)
            cmds.artAttrSkinPaintCtx(cmds.currentCtx(), e=True, selectedattroper=selectedattroper)
            cmds.artAttrSkinPaintCtx(cmds.currentCtx(), e=True, value=value)


class ThUiToolBoxSmoothWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='smooth weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/45fuC7OrgTo')
        parent.addWidget(self)
        #
        grpBox, layout1 = thUiSectionF(self.layout)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.smooth_weight.joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.smoothJointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.smoothJointList)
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
        fIndex += 1
        self.smoothRang = thTrCheckBoxF('ui.toolboxes_1.smooth_weight.use_current_weight_range')
        self.smoothRang.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.smoothRang)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.smooth_weight.select_obj_apply', slot=self.smoothApplyF)

    @thDoUndoF
    @thGetSysMessageF
    def smoothApplyF(self):
        ThEditSkinWeightSmooth(
            cmds.ls(sl=True), self.smoothQuantity.value(), self.smoothJointList.getDataF(),
            self.smoothWeight.value(), self.smoothRang.isChecked())


class ThUiToolBoxSoftToSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label='soft to skin weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/cCS1Xmnq9NQ')
        parent.addWidget(self)
        #
        grpBox, layout1 = thUiSectionF(self.layout)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.soft_to_skin_weight.joint')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.stkJoint = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.stkJoint)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_1.soft_to_skin_weight.scale_range')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scaleRange = ThUiDoubleSpinBox(ecimals=4, value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scaleRange)
        #
        fIndex += 1
        self.stkIsCh = thTrCheckBoxF('ui.toolboxes_1.soft_to_skin_weight.set_sub_levels_batches')
        self.stkIsCh.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.stkIsCh)
        #
        fIndex += 1
        self.stkUseOm2 = thTrCheckBoxF('ui.toolboxes_1.soft_to_skin_weight.use_om2_set_weights')
        self.stkUseOm2.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.stkUseOm2)
        #
        thUiButtonF(layout1, key='ui.toolboxes_1.soft_to_skin_weight.select_vertex_apply', slot=self.softToSkinF)

    @thDoUndoF
    @thGetSysMessageF
    def softToSkinF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        mel.eval('reflectionSetMode none')
        if self.stkIsCh.isChecked():
            sts = ThSoftToSkin(
                self.stkJoint.getDataF(), selectList, self.stkUseOm2.isChecked(), scaleRange=self.scaleRange.value())
            sts.batchApplyF()
        else:
            sts = ThSoftToSkin(self.stkJoint.getDataF(), selectList, self.stkUseOm2.isChecked())
            sts.applyF()



