# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_2.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox

class ThUiToolBoxExportSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.export_skin_weight.export_import_skin_weight_data', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/e8jekQkfwm8')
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
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_2.export_skin_weight.export_needs_to_select_the_model_apply_otherwise')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.export_skin_weight.export')
        button.clicked.connect(self.expottFileF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.export_skin_weight.import')
        button.clicked.connect(self.importFileF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.export_skin_weight.open_path')
        button.clicked.connect(lambda: thOpenPathF('file'))
        layout2.addWidget(button)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.isModifyImportData = thTrCheckBoxF('ui.toolboxes_2.export_skin_weight.modify_import_data')
        self.isModifyImportData.setChecked(False)
        self.isModifyImportData.stateChanged.connect(self.setUiModifyImportDataF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isModifyImportData)
        #
        self.modifyImportDataUi = ThUiFrameGrp()
        layout1.addWidget(self.modifyImportDataUi)
        #
        self.setUiModifyImportDataF()
        #
        layout1_1 = QtWidgets.QVBoxLayout()
        layout1_1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1_1.setSpacing(2 * ThUiConfig.pxSize)
        self.modifyImportDataUi.setLayout(layout1_1)
        #
        fIndex_1 = -1
        layout2_1 = ThUiFormLayout()
        layout2_1.setContentsMargins(0, 0, 0, 0)
        layout2_1.setSpacing(2 * ThUiConfig.pxSize)
        layout1_1.addLayout(layout2_1)
        #
        fIndex_1 += 1
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.export_skin_weight.mdl')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_2.export_skin_weight.start_end')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.mdlStartAdd = QtWidgets.QLineEdit()
        self.mdlStartAdd.setText('')
        layout3_1.addWidget(self.mdlStartAdd)
        #
        self.mdlEndAdd = QtWidgets.QLineEdit()
        self.mdlEndAdd.setText('')
        layout3_1.addWidget(self.mdlEndAdd)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_2.export_skin_weight.replace')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.mdlInpReplace = QtWidgets.QLineEdit()
        self.mdlInpReplace.setText('')
        layout3_1.addWidget(self.mdlInpReplace)
        #
        self.mdlOutReplace = QtWidgets.QLineEdit()
        self.mdlOutReplace.setText('')
        layout3_1.addWidget(self.mdlOutReplace)
        #
        fIndex_1 += 1
        line = ThUiSeparationLine('H')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex_1 += 1
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.export_skin_weight.joint')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_2.export_skin_weight.start_end')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.jointStartAdd = QtWidgets.QLineEdit()
        self.jointStartAdd.setText('')
        layout3_1.addWidget(self.jointStartAdd)
        #
        self.jointEndAdd = QtWidgets.QLineEdit()
        self.jointEndAdd.setText('')
        layout3_1.addWidget(self.jointEndAdd)
        #
        fIndex_1 += 1
        label = thTrLabelF('ui.toolboxes_2.export_skin_weight.replace')
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3_1 = QtWidgets.QHBoxLayout()
        layout3_1.setContentsMargins(0, 0, 0, 0)
        layout3_1.setSpacing(2 * ThUiConfig.pxSize)
        layout2_1.setLayout(fIndex_1, QtWidgets.QFormLayout.FieldRole, layout3_1)
        #
        self.jointInpReplace = QtWidgets.QLineEdit()
        self.jointInpReplace.setText('')
        layout3_1.addWidget(self.jointInpReplace)
        #
        self.jointOutReplace = QtWidgets.QLineEdit()
        self.jointOutReplace.setText('')
        layout3_1.addWidget(self.jointOutReplace)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.export_skin_weight.auxiliary_function')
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
        button = ThUiAppPushButton(
            tr_key='ui.toolboxes_2.export_skin_weight.select_model_which_joint_attached_select_root_jo')
        button.clicked.connect(self.selectConnectMeshF)
        layout1.addWidget(button)

    def setUiModifyImportDataF(self):
        if self.isModifyImportData.isChecked():
            self.modifyImportDataUi.show()
        else:
            self.modifyImportDataUi.hide()

    @thDoUndoF
    @thGetSysMessageF
    def selectConnectMeshF(self):
        selectList = cmds.ls(sl=True, l=True)
        if not selectList:
            return
        childJointList = cmds.listRelatives(selectList, ad=True, f=True, type='joint')
        if childJointList:
            selectList.extend(childJointList)
        cmds.select(thFindJointConnectMeshF(selectList), r=True)

    @thDoUndoF
    @thGetSysMessageF
    def expottFileF(self):
        ThCopyWeightApi().exportWeightFileF(cmds.ls(sl=True))

    @thDoUndoF
    @thGetSysMessageF
    def importFileF(self):
        ThCopyWeightApi().importWeightFileF(
            isModifyImportData=self.isModifyImportData.isChecked(),
            mdlStartAdd=self.mdlStartAdd.text(),
            mdlEndAdd=self.mdlEndAdd.text(),
            mdlInpReplace=self.mdlInpReplace.text(),
            mdlOutReplace=self.mdlOutReplace.text(),
            jointStartAdd=self.jointStartAdd.text(),
            jointEndAdd=self.jointEndAdd.text(),
            jointInpReplace=self.jointInpReplace.text(),
            jointOutReplace=self.jointOutReplace.text())


class ThUiAuthorInformation(ThUiToolBox):

    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.author_information.about_this_tool_preferences', check=check)
        self.topBotton.connShowOtherWinF(self.__class__, False)
        parent.addWidget(self)
        # 主窗體
        widget0 = QtWidgets.QWidget()
        self.layout.addWidget(widget0)
        #
        layout0 = QtWidgets.QVBoxLayout()
        layout0.setContentsMargins(
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize)
        layout0.setSpacing(6 * ThUiConfig.pxSize)
        widget0.setLayout(layout0)
        grpBox = thTrGroupBoxF('ui.toolboxes_2.author_information.preferences')
        layout0.addWidget(grpBox)
        #
        fIndex = -1
        layout1 = ThUiFormLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        self._preferencesForm = layout1
        self.uiSizeLabel = None
        self.uiSize = None
        #
        fIndex += 1
        self.fontLabel = thTrLabelF('ui.text_size.label')
        self.fontLabel.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.fontLabel.setIndent(0)
        fontLayout = thUiRowF(spacing=3)
        fontLayout.addWidget(self.fontLabel)
        fontLayout.addStretch()
        self.fontSmaller = ThUiPushButton('−')
        self.fontSizeLabel = QtWidgets.QLabel()
        self.fontSizeLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.fontLarger = ThUiPushButton('+')
        self.fontReset = ThUiPushButton(tr_key='ui.text_size.reset')
        for button, nameKey, tipKey in (
                (self.fontSmaller, 'ui.text_size.decrease', 'ui.text_size.decrease_hint'),
                (self.fontLarger, 'ui.text_size.increase', 'ui.text_size.increase_hint')):
            setKeyText(button, nameKey, 'setAccessibleName')
            setKeyText(button, tipKey, 'toolTip')
        setKeyText(self.fontReset, 'ui.text_size.reset_name', 'setAccessibleName')
        setKeyText(self.fontReset, 'ui.text_size.reset_hint', 'toolTip',
                   px=ThUiConfig.defaultFontSize)
        for widget in (self.fontSmaller, self.fontSizeLabel, self.fontLarger):
            fontLayout.addWidget(widget)
        fontLayout.addStretch()
        fontLayout.addWidget(self.fontReset)
        self.fontSmaller.clicked.connect(lambda: self._changeFontSizeF(-1))
        self.fontLarger.clicked.connect(lambda: self._changeFontSizeF(1))
        self.fontReset.clicked.connect(lambda: self._changeFontSizeF())
        layout1.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, fontLayout)
        self.refreshTextGeometryF()
        bindCallback(self, self._fitFontRowF)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.author_information.language')
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.langModeList = [
            ['ui.toolboxes_2.author_information.traditional_chinese_short', 'zh_TW'],
            ['ui.toolboxes_2.author_information.simplified_chinese_short', 'zh_CN'],
            ['ui.toolboxes_2.author_information.english', 'en']]
        self.langMode = ThUiRadioButtonBox(
            [n[0] for n in self.langModeList], 0, 'V', tr_keys=True)
        for radio, key in zip(self.langMode.radioButtonList, (
                'ui.toolboxes_2.author_information.traditional_chinese',
                'ui.toolboxes_2.author_information.simplified_chinese')):
            setKeyText(radio, key, 'setAccessibleName')
            setKeyText(radio, key, 'toolTip')
        # 偏好設定的語言 radio 由 tr_keys 綁定自動更新文字
        self.langMode.bg.buttonClicked.connect(lambda: self.setLangModeF())
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.langMode)
        #
        self._initDnF()
        ThInitUi.preferenceSignals.uiSizeSaved.connect(self._syncUiSizeF)

    def _syncUiSizeF(self):
        saved = ThInitUi.savedUiSizeF()
        show = ThUiConfig.pxSize != 1 or saved != 1
        if self.uiSize is None:
            if not show:
                return
            self.uiSizeLabel = thTrLabelF('ui.toolboxes_2.author_information.ui_size')
            self.uiSize = ThUiSpinBox(saved, min_=1)
            self.uiSize.valueChanged.connect(lambda: self.setUiSizeF())

        if self.uiSize.value() != saved:
            blocked = self.uiSize.blockSignals(True)
            try:
                self.uiSize.setValue(saved)
            finally:
                self.uiSize.blockSignals(blocked)

        form = self._preferencesForm
        row = form.getWidgetPosition(self.uiSize)[0]
        if (row >= 0) == show:
            return
        if show:
            form.insertRow(0, self.uiSizeLabel, self.uiSize)
            self.uiSizeLabel.show()
            self.uiSize.show()
        else:
            # PySide2 沒有 takeRow，先移出元件以免 removeRow 刪除正在發訊號的 spin。
            for widget in (self.uiSizeLabel, self.uiSize):
                form.removeWidget(widget)
                widget.hide()
                widget.setParent(None)
            form.removeRow(row)
        self.requestResize.emit()

    def _syncLangRadioF(self):
        setData = {'zh_TW': 0, 'zh_CN': 1, 'en': 2}
        self.langMode.setCheckedF(setData.get(ThI18n.instance().language(), 0))

    def _initDnF(self):
        self._syncLangRadioF()
        self._syncUiSizeF()

    @thGetSysMessageF
    def setLangModeF(self):
        # 語言即時切換：由集中式服務原子寫回 preferences.json 並發 languageChanged
        setData = self.langModeList[self.langMode.isCheckedIdF()][1]
        if not ThI18n.instance().setLanguage(setData):
            # 寫入失敗時 service 維持舊語系；radio 也要同步還原，不留半套狀態
            self._syncLangRadioF()
            return False
        print(tr('ui.toolboxes_2.author_information.language_switched'))
        return True

    def _changeFontSizeF(self, step=None):
        from .text_size import changeSizeF

        changeSizeF(self, step)

    def showEvent(self, event):
        super().showEvent(event)
        self._fitFontRowF()

    def _fitFontRowF(self):
        smaller, larger, reset = self.fontSmaller, self.fontLarger, self.fontReset
        buttons = (smaller, larger, reset)
        height = max(button.sizeHint().height() for button in buttons)
        width = max(ThUiConfig.pxF(22), smaller.sizeHint().width(), larger.sizeHint().width())
        smaller.setFixedSize(width, height)
        larger.setFixedSize(width, height)
        reset.setFixedHeight(height)
        labelWidth = self.fontLabel.fontMetrics().horizontalAdvance(self.fontLabel.text())
        self.fontLabel.setMinimumWidth(labelWidth + ThUiConfig.pxF(4))
        metrics = self.fontSizeLabel.fontMetrics()
        valueWidth = max(
            metrics.horizontalAdvance(tr('ui.text_size.value', px=size))
            for size in range(ThUiConfig.minFontSize, ThUiConfig.maxFontSize + 1))
        self.fontSizeLabel.setFixedWidth(valueWidth + ThUiConfig.pxF(4))

    def refreshTextGeometryF(self):
        size = ThUiConfig.fontSize
        setKeyText(self.fontSizeLabel, 'ui.text_size.value', px=size)
        setKeyText(self.fontSizeLabel, 'ui.text_size.value_name', 'setAccessibleName', px=size)
        setKeyText(self.fontSizeLabel, 'ui.text_size.effective', 'toolTip',
                   px=ThUiConfig.pxF(size))
        self.fontSmaller.setEnabled(size > ThUiConfig.minFontSize)
        self.fontLarger.setEnabled(size < ThUiConfig.maxFontSize)
        self.fontReset.setEnabled(size != ThUiConfig.defaultFontSize)
        self._fitFontRowF()

    @thGetSysMessageF
    def setUiSizeF(self):
        try:
            changed = ThInitUi.saveUiSizeF(self.uiSize.value())
        except (OSError, ValueError):
            self._syncUiSizeF()
            print(tr('ui.text_size.save_failed'))
            return
        if changed:
            print(tr('ui.toolboxes_2.author_information.the_setting_is_completed_please_restart_this_too'))


class ThUiToolBoxRename(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.rename.rename', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/tI9rB4eU8N0')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.remove_duplicate_names')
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
        self.clearIfSelect = thTrCheckBoxF('ui.toolboxes_2.rename.select_obj')
        self.clearIfSelect.setChecked(True)
        layout2.addWidget(self.clearIfSelect, 30)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.search_for_duplicate_names_in_a_scene')
        button.clicked.connect(self.findRepeatRenameF)
        layout2.addWidget(button, 70)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.rename.help_full')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        button = ThUiAppPushButton(
            tr_key='ui.toolboxes_2.rename.rename_objects_with_duplicate_names_execute_with')
        button.clicked.connect(self.clearRepeatRenameF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.batch_rename')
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
        label = thTrLabelF('ui.toolboxes_2.rename.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.renameText = QtWidgets.QLineEdit()
        self.renameText.setPlaceholderText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.renameText)
        #
        fIndex += 1
        self.renameIfChange = thTrCheckBoxF('ui.toolboxes_2.rename.rename_sub_level_objects')
        self.renameIfChange.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.renameIfChange)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.select_obj_apply')
        button.clicked.connect(self.renameF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.add_pre_post_suffix')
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
        label = thTrLabelF('ui.toolboxes_2.rename.name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.prefixText = QtWidgets.QLineEdit()
        self.prefixText.setPlaceholderText('prefix_')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.prefixText)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.rename.direction')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.prefixModeList = [['ui.toolboxes_2.rename.former', 'front'],
            ['ui.toolboxes_2.rename.back', 'back']]
        self.prefixMode = ThUiRadioButtonBox([n[0] for n in self.prefixModeList], 0, 'H', tr_keys=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.prefixMode)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.select_obj_apply')
        button.clicked.connect(self.addPrefixF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.remove_specified_characters')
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
        label = thTrLabelF('ui.toolboxes_2.rename.character')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.replaceText = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.replaceText)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.select_obj_apply')
        button.clicked.connect(self.replaceNameF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.clear_the_specified_length')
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
        label = thTrLabelF('ui.toolboxes_2.rename.length')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rclQuantity = ThUiSpinBox(value_=1)
        layout3.addWidget(self.rclQuantity, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.select_obj_apply')
        button.clicked.connect(self.relApplyF)
        layout3.addWidget(button, 60)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.rename.exchange_name')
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
        label = thTrLabelF('ui.toolboxes_2.rename.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.switchList1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.switchList1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.rename.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.switchList2 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.switchList2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.rename.apply')
        button.clicked.connect(self.exchangeApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def exchangeApplyF(self):
        ThRenameExchange(
            self.switchList1.getDataF(), self.switchList2.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def relApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThRenameClearLen(
            selectList, self.rclQuantity.value())

    @thDoUndoF
    @thGetSysMessageF
    def replaceNameF(self):
        replace = self.replaceText.text()
        thClearStrF(cmds.ls(sl=True), replace)

    @thDoUndoF
    @thGetSysMessageF
    def addPrefixF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        prefix = self.prefixText.text()
        mode = self.prefixModeList[self.prefixMode.isCheckedIdF()][1]
        ThRemoveDuplicateNames.applyAffixF(selectList, prefix, mode)

    @thDoUndoF
    @thGetSysMessageF
    def renameF(self):
        sel = cmds.ls(sl=True)
        rdn = ThRemoveDuplicateNames(sel)
        rdn.doRenameF()
        # 用改名後的節點清單；原本的 sel 在去重後已失效（相對路徑找不到）。
        targets = rdn.newObjs if sel else []
        thBatchRenameF(
            targets, self.renameText.text(), self.renameIfChange.isChecked())

    @thDoUndoF
    @thGetSysMessageF
    def clearRepeatRenameF(self):
        rdn = ThRemoveDuplicateNames(cmds.ls(sl=True))
        rdn.doRenameF()

    @thDoUndoF
    @thGetSysMessageF
    def findRepeatRenameF(self):
        rdn = ThRemoveDuplicateNames(cmds.ls(sl=True))
        rdn.printMenuF(self.clearIfSelect.isChecked())


class ThUiToolBoxMirrorTransform(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.mirror_transform.mirror_tool', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/2tCTaLJN_Wk')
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
        layout1.setSpacing(2 * int(ThUiConfig.pxSize))
        grpBox.setLayout(layout1)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.mirror_transform.help_full')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * int(ThUiConfig.pxSize))
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.list_1')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scList1 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scList1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.list_2')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scList2 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scList2)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.mirror_transform.swap_list')
        button.clicked.connect(self.exchangeCopyWeightListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.select_all_list_objects')
        button.clicked.connect(self.selectAllApplyF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.axial')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.scAxial = ThUiRadioButtonBox([n[0] for n in self.scAxialList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scAxial)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.out_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scTAttrList = ['tx', 'ty', 'tz']
        self.scTAttr = ThUiCheckBox([x for x in self.scTAttrList], [True, True, True], 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scTAttr)
        #
        fIndex += 1
        self.scRAttrList = ['rx', 'ry', 'rz']
        self.scRAttr = ThUiCheckBox([x for x in self.scRAttrList], [True, True, True], 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scRAttr)
        #
        fIndex += 1
        self.scSAttrList = ['sx', 'sy', 'sz']
        self.scSAttr = ThUiCheckBox([x for x in self.scSAttrList], [True, True, True], 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scSAttr)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        self.scIsCustomAttr = thTrCheckBoxF('ui.toolboxes_2.mirror_transform.mirror_custom_attr')
        self.scIsCustomAttr.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scIsCustomAttr)
        #
        fIndex += 1
        self.isSwap = thTrCheckBoxF('ui.toolboxes_2.mirror_transform.mirrored_left_right_modes')
        self.isSwap.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isSwap)
        #
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, layout3)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.mirror_transform.step1_create_a_locator_must_run_in_the_initial_p')
        layout3.addWidget(label)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.createLocF)
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, layout3)
        #
        layout4 = QtWidgets.QVBoxLayout()
        layout4.setContentsMargins(0, 0, 0, 0)
        layout4.setSpacing(2 * ThUiConfig.pxSize)
        layout3.addLayout(layout4)
        #
        layout5 = QtWidgets.QHBoxLayout()
        layout5.setContentsMargins(0, 0, 0, 0)
        layout5.setSpacing(2 * ThUiConfig.pxSize)
        layout4.addLayout(layout5)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.mirror_transform.step2_mirror')
        layout5.addWidget(label, 50)
        #
        self.isTimeRange = thTrCheckBoxF('ui.toolboxes_2.mirror_transform.use_time_range')
        self.isTimeRange.setChecked(False)
        layout5.addWidget(self.isTimeRange, 50, QtCore.Qt.AlignRight)
        #
        layout5 = QtWidgets.QHBoxLayout()
        layout5.setContentsMargins(0, 0, 0, 0)
        layout5.setSpacing(2 * ThUiConfig.pxSize)
        layout4.addLayout(layout5)
        #
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.start_end')
        layout5.addWidget(label, 40)
        #
        self.playStart = ThUiSpinBox(value_=0)
        layout5.addWidget(self.playStart, 25)
        #
        self.playEnd = ThUiSpinBox(value_=80)
        layout5.addWidget(self.playEnd, 25)
        #
        button = ThUiAppPushButton('get')
        button.setObjectName('sizeBtn_25')
        button.clicked.connect(self.playBlastGetF)
        layout5.addWidget(button, 10)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.applyF)
        layout3.addWidget(button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.SpanningRole, layout3)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.mirror_transform.step3_delete_the_locator_run_directly')
        layout3.addWidget(label)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.deleteLocF)
        layout3.addWidget(button)
        # 附屬功能
        grpBox = thTrGroupBoxF('ui.toolboxes_2.mirror_transform.save_list_data')
        self.layout.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * int(ThUiConfig.pxSize))
        grpBox.setLayout(layout1)
        #
        label = ThUiLabelAnnotation(tr_key='ui.toolboxes_2.mirror_transform.save_help_full')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        self.saveListSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.saveListSlider.setMinimum(100)
        self.saveListSlider.setMaximum(800)
        self.saveListSlider.valueChanged[int].connect(self.listWidgetWidthF)
        layout1.addWidget(self.saveListSlider)
        #
        self.saveList = ThUiListWidget()
        self.saveList.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection)
        self.saveList.setMinimumWidth(ThUiConfig.pxF(50))
        self.saveList.setMinimumHeight(ThUiConfig.pxF(100))
        sizePolicy = QtWidgets.QSizePolicy(
            QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum)
        self.saveList.setSizePolicy(sizePolicy)
        layout1.addWidget(self.saveList)
        #
        label = ThUiLabelAnnotation(
            tr_key='ui.toolboxes_2.mirror_transform.you_can_only_select_one_of_the_data_import_list')
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * int(ThUiConfig.pxSize))
        layout1.addLayout(layout2)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.load_file')
        button.clicked.connect(self.getSystemF)
        layout2.addWidget(button)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.back_select_data_list_1_list_2')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.setSystemToBoxF)))
        layout2.addWidget(button)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.delete_select_data')
        button.clicked.connect((thDoUndoF(thGetSysMessageF(self.deleyeSystemListF))))
        layout2.addWidget(button)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * int(ThUiConfig.pxSize))
        layout1.addLayout(layout2)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.mirror_transform.new_name')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * int(ThUiConfig.pxSize))
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.saveLabel = QtWidgets.QLineEdit()
        self.saveLabel.setText('object_01')
        layout3.addWidget(self.saveLabel)
        #
        button = ThUiPushButton('<')
        button.setObjectName('sizeBtn_20')
        button.clicked.connect(self.inputSystemLabelF)
        layout3.addWidget(button)
        #
        button = ThUiPushButton(tr_key='ui.toolboxes_2.mirror_transform.save_list1_list_2_data')
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.saveSystrmF)))
        layout1.addWidget(button)

    def playBlastGetF(self):
        staet = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        self.playStart.setValue(staet)
        self.playEnd.setValue(end)

    def exchangeCopyWeightListF(self):
        list1 = self.scList1.getDataF()
        list2 = self.scList2.getDataF()
        self.scList1.setDataF(list2)
        self.scList2.setDataF(list1)

    def selectAllApplyF(self):
        list1 = self.scList1.getDataF()
        list2 = self.scList2.getDataF()
        cmds.select(list1 + list2, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def deleyeSystemListF(self):
        # 找目前選擇的對象
        selectItemList = self.saveList.selectedItems()
        if not selectItemList:
            return
        # 找對象的 text
        selectItemTextList = [item.text() for item in selectItemList]
        data = ThCtrlMirrorData.loadDataF()
        for selectItemText in selectItemTextList:
            data.pop(selectItemText, None)
        if data:
            ThCtrlMirrorData.saveDataF(data)
        else:
            cmds.delete(ThCtrlMirrorData.system)
        self.getSystemF()

    def inputSystemLabelF(self):
        selectItemList = self.saveList.selectedItems()
        if not selectItemList:
            return
        self.saveLabel.setText(selectItemList[0].text())

    def setSystemToBoxF(self):
        selectItemList = self.saveList.selectedItems()
        if not selectItemList:
            return
        label = selectItemList[0].text()
        data = ThCtrlMirrorData.loadDataF()
        if label not in data:
            return
        self.scList1.setDataF(data[label]['L'])
        self.scList2.setDataF(data[label]['R'])

    def saveSystrmF(self):
        label = self.saveLabel.text()
        if not label:
            return
        list1 = self.scList1.getDataF()
        list2 = self.scList2.getDataF()
        #
        cmd = ThCtrlMirrorData(label)
        cmd.addListF(list1, 'L')
        cmd.addListF(list2, 'R')
        # 刷新列表
        self.getSystemF()

    def getSystemF(self):
        self.saveList.clear()
        if cmds.objExists(ThCtrlMirrorData.system):
            data = ThCtrlMirrorData.loadDataF()
            for label in data:
                self.saveList.addItem(label)
    
    @thDoUndoF
    @thGetSysMessageF
    def deleteLocF(self):
        ThMirrorScaleData.deleteSystemF()
    
    @thDoUndoF
    @thGetSysMessageF
    def createLocF(self):
        sel = cmds.ls(sl=True)
        tAttrList = [self.scTAttrList[i] for i in self.scTAttr.isCheckedIdListF()]
        rAttrList = [self.scRAttrList[i] for i in self.scRAttr.isCheckedIdListF()]
        sAttrList = [self.scSAttrList[i] for i in self.scSAttr.isCheckedIdListF()]
        useAttrList = tAttrList + rAttrList + sAttrList
        #
        ThMirrorScaleData(
            list1=self.scList1.getDataF(),
            list2=self.scList2.getDataF(),
            axial=self.scAxialList[self.scAxial.isCheckedIdF()][1],
            setAttrList=useAttrList,
            transferData=self.scIsCustomAttr.isChecked())
        #
        cmds.select(sel, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def applyF(self):
        msd = ThMirrorScaleData()
        if not cmds.objExists(msd.systemName):
            print(tr('ui.toolboxes_2.message.create_the_locator_in_the_character_rest'))
            return
        #
        if self.isTimeRange.isChecked():
            # 計算時間範圍
            playStart = self.playStart.value()
            playEnd = self.playEnd.value()
            playRange = playEnd - playStart
            # 執行鏡像
            for i in range(playRange + 1):
                cmds.currentTime(playStart + i)
                msd.mirrorF(self.isSwap.isChecked())
                # 設置 key
                cmds.setKeyframe(msd.list1 + msd.list2)
        else:
            # 執行鏡像
            msd.mirrorF(self.isSwap.isChecked())
        #
        print(tr('ui.toolboxes_2.message.mirroring_completed'))

    def listWidgetWidthF(self):
        """調整 listWidget 高度（滑桿值＝UI Size 1 的 px，實際值 × pxSize）"""
        pos = self.saveListSlider.value()
        self.saveList.setMinimumHeightFromSliderF(pos)


class ThUiToolBoxListTool(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.list_tool.list_tool_single', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/i-VXXYby2yg')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_tool.main_set_list')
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
            tr_key='ui.toolboxes_2.list_tool.after_importing_the_object_to_be_operated_in_thi')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list1)
        #
        grpBox = QtWidgets.QGroupBox('connect')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.list_tool.controller_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAttrList = ThUiLineBoxAttrList(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAttrList)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_tool.select_controller_apply')
        button.clicked.connect(self.connApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox('constrain')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.controller')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.conMain = ThUiLineBox(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.conMain)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton('point')
        layout2.addWidget(button)
        button.clicked.connect(lambda: self.conApplyF('point'))
        #
        button = ThUiAppPushButton('orient')
        layout2.addWidget(button)
        button.clicked.connect(lambda: self.conApplyF('orient'))
        #
        button = ThUiAppPushButton('scale')
        layout2.addWidget(button)
        button.clicked.connect(lambda: self.conApplyF('scale'))
        #
        button = ThUiAppPushButton('parent')
        layout2.addWidget(button)
        button.clicked.connect(lambda: self.conApplyF('parent'))
        #
        button = ThUiAppPushButton('normal')
        layout2.addWidget(button)
        button.clicked.connect(self.conNormalApplyF)
        #
        line = ThUiSeparationLine('H')
        layout1.addWidget(line)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        label = thTrLabelF('ui.toolboxes_2.list_tool.axial')
        layout2.addWidget(label, 15)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        self.conAxialList = [['x', 'x'], ['y', 'y'], ['z', 'z']]
        self.conAxial = ThUiRadioButtonBox([n[0] for n in self.conAxialList], 0, 'H')
        layout2.addWidget(self.conAxial, 50)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton('tangent')
        layout2.addWidget(button, 35)
        button.clicked.connect(self.conCurveApplyF)
        #
        grpBox = QtWidgets.QGroupBox('set attrs')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.saAttrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.saAttrList)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.list_tool.offset')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mvValue = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mvValue)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_tool.apply')
        button.clicked.connect(self.saApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_tool.batch_objects_keyframe')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.out_attr')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpAttr = ThUiLineBoxAttr(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpAttr)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.list_tool.value_start_add_time')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.stOffset = ThUiDoubleSpinBox(value_=1)
        layout3.addWidget(self.stOffset)
        #
        self.stFrame = ThUiSpinBox(value_=1)
        layout3.addWidget(self.stFrame)
        #
        self.stAddFrame = ThUiSpinBox(value_=0)
        layout3.addWidget(self.stAddFrame)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_tool.apply')
        button.clicked.connect(self.stApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_tool.batch_attr_keyframe')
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
        label = thTrLabelF('ui.toolboxes_2.list_tool.attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.bkAttrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.bkAttrList)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_tool.apply')
        button.clicked.connect(self.bkApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_tool.create_deformer')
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
        self.nonlinear = ThUiComboBox()
        self.nonlinearList = ['bend', 'flare', 'sine', 'squash', 'twist', 'wave', 'cluster',
            'lattice']
        for label in self.nonlinearList:
            self.nonlinear.addItem(label)
        self.nonlinear.setInputMaxWidthF()
        layout1.addWidget(self.nonlinear)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_tool.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.nonlinearApplyF)
        layout1.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def bkApplyF(self):
        selectList = self.list1.getDataF()
        thBatchSetKeyToFrameF(
            self.list1.getDataF(), self.bkAttrList.getDataF())

    @thDoUndoF
    @thGetSysMessageF
    def nonlinearApplyF(self):
        selectList = self.list1.getDataF()
        if not selectList:
            return
        thSelCreateNonlinearF(
            selectList, self.nonlinearList[self.nonlinear.currentIndex()])

    @thDoUndoF
    @thGetSysMessageF
    def stApplyF(self):
        selectList = self.list1.getDataF()
        if not selectList:
            return
        attr = self.inpAttr.getDataF()
        if not attr:
            return
        thBatchSetKeyF(
            selectList, attr, self.stOffset.value(), self.stFrame.value(), self.stAddFrame.value())

    @thDoUndoF
    @thGetSysMessageF
    def saApplyF(self):
        attrList = self.saAttrList.getDataF()
        offset = self.mvValue.value()
        start = 0
        for n in self.list1.getDataF():
            for attr in attrList:
                cmds.setAttr('{}.{}'.format(n, attr), start)
                start += offset

    @thDoUndoF
    @thGetSysMessageF
    def conCurveApplyF(self):
        main = self.conMain.getDataF()
        axial = self.conAxialList[self.conAxial.isCheckedIdF()][1]
        app = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}
        for n in self.list1.getDataF():
            cmds.tangentConstraint(
                [main, n], worldUpType='vector', aimVector=app[axial], upVector=app[axial],
                worldUpVector=app[axial])

    @thDoUndoF
    @thGetSysMessageF
    def conNormalApplyF(self):
        main = self.conMain.getDataF()
        for n in self.list1.getDataF():
            cmds.normalConstraint(
                [main, n], weight=1, aimVector=[1, 0, 0], upVector=[0, 1, 0], worldUpType='vector',
                worldUpVector=[0, 1, 0])

    @thDoUndoF
    @thGetSysMessageF
    def conApplyF(self, mode='point'):
        appDict = {
            'point': 'cmds.pointConstraint({})', 'orient': 'cmds.orientConstraint({})',
            'scale': 'cmds.scaleConstraint({})', 'parent': 'cmds.parentConstraint({})'}
        main = self.conMain.getDataF()
        for n in self.list1.getDataF():
            eval(appDict[mode].format('[main,n], mo=True, weight=1'))

    @thDoUndoF
    @thGetSysMessageF
    def connApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        objList = self.list1.getDataF()
        attrList = self.attrList.getDataF()
        ctrlAttrList = self.ctrlAttrList.getDataF()
        attrListLen = len(attrList)
        ctrlAttrListLen = len(ctrlAttrList)
        #
        if attrListLen == ctrlAttrListLen:
            for n in objList:
                for i, attr in enumerate(attrList):
                    try:
                        cmds.connectAttr(
                            '{}.{}'.format(selectList[0], ctrlAttrList[i]), '{}.{}'.format(n, attr),
                            f=True)
                    except:
                        pass
        elif attrListLen > ctrlAttrListLen:
            for n in objList:
                for i, attr in enumerate(attrList):
                    try:
                        cmds.connectAttr(
                            '{}.{}'.format(selectList[0], ctrlAttrList[0]), '{}.{}'.format(n, attr),
                            f=True)
                    except:
                        pass


class ThUiToolBoxListToList(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.list_to_list.list_tool_dual', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/N0PowBkwoXw')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_to_list.main_set_list')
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
            tr_key='ui.toolboxes_2.list_to_list.after_importing_the_object_to_be_operated_in_thi')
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
        label = thTrLabelF('ui.toolboxes_2.list_to_list.inp_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.list_to_list.out_list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list2 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list2)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_to_list.swap_list')
        button.clicked.connect(self.exchangeListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        grpBox = QtWidgets.QGroupBox('connect')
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
        label = thTrLabelF('ui.toolboxes_2.list_to_list.inp_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList1 = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList1)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.list_to_list.out_attrs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList2 = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_to_list.apply')
        button.clicked.connect(self.connApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox('constrain')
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
        button = ThUiAppPushButton('point')
        button.clicked.connect(lambda: self.conApplyF('point'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('orient')
        button.clicked.connect(lambda: self.conApplyF('orient'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('scale')
        button.clicked.connect(lambda: self.conApplyF('scale'))
        layout1.addWidget(button)
        #
        button = ThUiAppPushButton('parent')
        button.clicked.connect(lambda: self.conApplyF('parent'))
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.list_to_list.toolset')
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
        self.other = ThUiComboBox()
        self.setOtherListF()
        layout1.addWidget(self.other)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.list_to_list.apply')
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.otherApplyF)
        layout1.addWidget(button)
        #
        self.toolsetButton = ThUiAppPushButton('?')
        self.toolsetButton.setObjectName('sizeBtn_10')
        self.toolsetButton.clicked.connect(self.appFuncListOpenHelpF)
        layout1.addWidget(self.toolsetButton)

    def appFuncListOpenHelpF(self):
        index = self.other.currentIndex()
        http = self.otherList[index][2]
        if http:
            webbrowser.open(http)
        else:
            cmds.warning('no demo videos yet!')

    @thDoUndoF
    @thGetSysMessageF
    def otherApplyF(self):
        list1 = self.list1.getDataF()
        list2 = self.list2.getDataF()
        ThTwoListTools(
            list1, list2, self.otherList[self.other.currentIndex()][1])

    @thDoUndoF
    @thGetSysMessageF
    def conApplyF(self, mode='point'):
        appDict = {
            'point': 'cmds.pointConstraint({})', 'orient': 'cmds.orientConstraint({})',
            'scale': 'cmds.scaleConstraint({})', 'parent': 'cmds.parentConstraint({},dr=True)'}
        list1 = self.list1.getDataF()
        list2 = self.list2.getDataF()
        for i in range(len(list1)):
            eval(appDict[mode].format('[list1[i],list2[i]], mo=True, weight=1'))

    @thDoUndoF
    @thGetSysMessageF
    def connApplyF(self):
        list1 = self.list1.getDataF()
        list2 = self.list2.getDataF()
        attrList1 = self.attrList1.getDataF()
        attrList2 = self.attrList2.getDataF()
        for i in range(len(list1)):
            for ii in range(len(attrList1)):
                cmds.connectAttr(
                    list1[i] + '.' + attrList1[ii], list2[i] + '.' + attrList2[ii], f=True)

    def exchangeListF(self):
        list1 = self.list1.getDataF()
        list2 = self.list2.getDataF()
        self.list1.setDataF(list2)
        self.list2.setDataF(list1)

    def setOtherListF(self):
        self.otherList = [
            ['ui.toolboxes_2.list_to_list.parent_to_input', 'parent', ''],
            ['ui.toolboxes_2.list_to_list.skin_selected_joint', 'skin select', ''],
            ['skin', 'skin', ''],
            ['blendShape', 'blendShape', ''],
            ['offset connect(inp)', 'offsetConnect(inp)', ''],
            ['offset connect(out)', 'offsetConnect(out)', ''],
            ['blendShape(add)', 'add blendShape', ''],
            ['wire', 'wire', ''],
            ['wrap', 'wrap', ''],
            ['ui.toolboxes_2.list_to_list.use_the_constrain_function_to_do_position_adsorp', 'adsorption', ''],
            ['ui.toolboxes_2.list_to_list.use_xform_to_do_position_adsorption', 'xform', ''],
            ['ui.toolboxes_2.list_to_list.the_transform_property_passes_numerical_values_r', 'data transfer', ''],
            ['ui.toolboxes_2.list_to_list.transform_passes_numerical_values_without_changi', 'data transfer not', ''],
            ['ui.toolboxes_2.list_to_list.vertex_value_transfer', 'vtx transfer', ''],
            ['ui.toolboxes_2.list_to_list.axis_snap_to_target', 'axis adsorption', ''],
            ['ui.toolboxes_2.list_to_list.set_to_the_same_material', 'setToMaterial', 'https://youtu.be/MQI5FFQs8L4'],
            ['ui.toolboxes_2.list_to_list.copy_curve_shapes', 'copyCurveShape', ''],
            ['ui.toolboxes_2.list_to_list.reorder_by_coordinates', 'objectSorter', ''],
            ['ui.toolboxes_2.list_to_list.check_uv_match', 'checkUVMatch', ''],
            ['ui.toolboxes_2.list_to_list.transfer_connection', 'transferConnection', '']]
        for label in self.otherList:
            addLabelItem(self.other, label[0])
        self.other.setInputMaxWidthF()


class ThUiToolBoxSelectIndex(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.select_index.select_relative_vretex', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/dXLRMbWsQR0')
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
        label = thTrLabelF('ui.toolboxes_2.select_index.vertexs')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.spi = None
        self.vertexList = ThUiLineBoxList(flatten=True)
        self.vertexList.inputButton.clicked.connect(self.inputDataF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.vertexList)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.select_index.select_model_apply')
        button.clicked.connect(self.applyF)
        layout1.addWidget(button)

    def applyF(self):
        if self.spi:
            self.spi.doSelectF(cmds.ls(sl=True))

    def inputDataF(self):
        self.spi = ThSelectPointIndex(cmds.ls(sl=True, fl=True))
        self.spi.saveF()


class ThUiToolBoxNamespaceSelect(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.namespace_select.select_specify_object', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/MxPMD8Qlm_4')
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
        label = thTrLabelF('ui.toolboxes_2.namespace_select.list')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list1)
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
        label = thTrLabelF('ui.toolboxes_2.namespace_select.filter')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.yesNoList = [['ui.toolboxes_2.namespace_select.include', 'yes'], ['ui.toolboxes_2.namespace_select.exclude', 'no']]
        self.yesNo = ThUiRadioButtonBox([n[0] for n in self.yesNoList], 0, 'H', tr_keys=True)
        layout3.addWidget(self.yesNo, 45)
        #
        self.filterText = QtWidgets.QLineEdit()
        layout3.addWidget(self.filterText, 35)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.namespace_select.apply')
        button.clicked.connect(self.filterApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.namespace_select.remove')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.clearText = QtWidgets.QLineEdit()
        layout3.addWidget(self.clearText, 80)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.namespace_select.apply')
        button.clicked.connect(self.clearApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.namespace_select.start_end')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.addStartText = QtWidgets.QLineEdit()
        layout3.addWidget(self.addStartText, 40)
        #
        self.addEndText = QtWidgets.QLineEdit()
        layout3.addWidget(self.addEndText, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.namespace_select.apply')
        button.clicked.connect(self.addApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.namespace_select.replace')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.rep1 = QtWidgets.QLineEdit()
        layout3.addWidget(self.rep1, 40)
        #
        self.rep2 = QtWidgets.QLineEdit()
        layout3.addWidget(self.rep2, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.namespace_select.apply')
        button.clicked.connect(self.repApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.namespace_select.apply')
        button.clicked.connect(self.applyAllF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, button)

    @thDoUndoF
    @thGetSysMessageF
    def clearApplyF(self):
        ThSelectCustomizeObj.modifyStrF(
            list_=self.list1.getDataF(),
            clearStr=self.clearText.text())

    @thDoUndoF
    @thGetSysMessageF
    def addApplyF(self):
        ThSelectCustomizeObj.modifyStrF(
            list_=self.list1.getDataF(),
            addStartText=self.addStartText.text(),
            addEndStr=self.addEndText.text())

    @thDoUndoF
    @thGetSysMessageF
    def repApplyF(self):
        ThSelectCustomizeObj.modifyStrF(
            list_=self.list1.getDataF(),
            repList=[self.rep1.text(), self.rep2.text()])

    @thDoUndoF
    @thGetSysMessageF
    def filterApplyF(self):
        ThSelectCustomizeObj.filterApplyF(
            self.list1.getDataF(),
            self.filterText.text(),
            self.yesNoList[self.yesNo.isCheckedIdF()][1])

    @thDoUndoF
    @thGetSysMessageF
    def applyAllF(self):
        ThSelectCustomizeObj().modifyStrF(
            list_=self.list1.getDataF(),
            clearStr=self.clearText.text(),
            addStartText=self.addStartText.text(),
            addEndStr=self.addEndText.text(),
            repList=[self.rep1.text(), self.rep2.text()])


class ThUiToolBoxTransferSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.transfer_skin_weight.move_weight', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/SaQ1G5RTzaM')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.transfer_skin_weight.many_to_many_many_to_one')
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
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlMeshList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlMeshList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.inp_joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlOutput = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlOutput)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.out_joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlInput = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlInput)
        #
        fIndex += 1
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.transfer_skin_weight.swap_list')
        button.clicked.connect(self.exchangeListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.scale_weight')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlWeight = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlWeight)
        #
        fIndex += 1
        self.ltlUseOm2 = thTrCheckBoxF('ui.toolboxes_2.transfer_skin_weight.use_om2_set_weights')
        self.ltlUseOm2.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlUseOm2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.transfer_skin_weight.apply')
        button.clicked.connect(self.ltlApplyF)
        layout1.addWidget(button)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.transfer_skin_weight.split_weight')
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
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.inp_model')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disOutputMesh = ThUiLineBox(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disOutputMesh)
        self.disOutputMesh.inputButton.clicked.connect(self.disInputJointF)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.inp_joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disOutputJointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disOutputJointList)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.out_models')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disInputMesh = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disInputMesh)
        #
        fIndex += 1
        label = thTrLabelF('ui.toolboxes_2.transfer_skin_weight.out_joints')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disInputJointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disInputJointList)
        #
        fIndex += 1
        self.doPruneWeightsArgList = thTrCheckBoxF('ui.toolboxes_2.transfer_skin_weight.prune_small_value')
        self.doPruneWeightsArgList.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.doPruneWeightsArgList)
        #
        fIndex += 1
        self.disUseOm2 = thTrCheckBoxF('ui.toolboxes_2.transfer_skin_weight.use_om2_set_weights')
        self.disUseOm2.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disUseOm2)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.transfer_skin_weight.split')
        button.clicked.connect(self.disApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.transfer_skin_weight.undo')
        button.clicked.connect(self.disApplyBackF)
        layout2.addWidget(button)

    @thDoUndoF
    @thGetSysMessageF
    def disApplyBackF(self):
        newJointList = self.disInputJointList.getDataF()
        oldJointList = self.disOutputJointList.getDataF()
        oldJointList = [_ for _ in oldJointList if not _ in newJointList]
        #
        ThMoveSkinWeightOm2(
            objs=self.disInputMesh.getDataF(),
            oldJointList=oldJointList,
            newJointList=newJointList,
            opacity=1)

    @thDoUndoF
    @thGetSysMessageF
    def disApplyF(self):
        ThTwoObjWeightBlend(
            refObj=self.disOutputMesh.getDataF(), mainObjList=self.disInputMesh.getDataF(),
            refJointList=self.disOutputJointList.getDataF(),
            mainJointList=self.disInputJointList.getDataF(), om2=self.disUseOm2.isChecked(),
            doPruneWeightsArgList=self.doPruneWeightsArgList.isChecked())

    def disInputJointF(self):
        cmds.RemoveUnusedInfluences()
        sel = cmds.ls(sl=True)
        if sel:
            cmds.RemoveUnusedInfluences()
            jointList = thFindSkinJointF(sel)
            self.disOutputJointList.setDataF(jointList)

    @thDoUndoF
    @thGetSysMessageF
    def ltlApplyF(self):
        if self.ltlUseOm2.isChecked():
            ThMoveSkinWeightOm2(
                objs=self.ltlMeshList.getDataF(), oldJointList=self.ltlOutput.getDataF(),
                newJointList=self.ltlInput.getDataF(), opacity=self.ltlWeight.value())
        else:
            ThMoveSkinWeight(
                objs=self.ltlMeshList.getDataF(), oldJointList=self.ltlOutput.getDataF(),
                newJointList=self.ltlInput.getDataF(), opacity=self.ltlWeight.value())

    def exchangeListF(self):
        list1 = self.ltlOutput.getDataF()
        list2 = self.ltlInput.getDataF()
        self.ltlOutput.setDataF(list2)
        self.ltlInput.setDataF(list1)


class ThUiToolBoxWeightSpecification(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.toolboxes_2.weight_specification.weight_specification', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/AkpXhVlUk5M')
        parent.addWidget(self)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.weight_specification.rounding_undo')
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
        label = thTrLabelF('ui.toolboxes_2.weight_specification.number_decimal')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.point = ThUiSpinBox(value_=6)
        layout3.addWidget(self.point, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.weight_specification.select_model_apply')
        button.clicked.connect(self.roundingApplyF)
        layout3.addWidget(button, 60)
        #
        grpBox = QtWidgets.QGroupBox('influences(!undo)')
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
        label = thTrLabelF('ui.toolboxes_2.weight_specification.set')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.influences = ThUiSpinBox(value_=4)
        layout3.addWidget(self.influences, 15)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.weight_specification.select_model_apply')
        button.clicked.connect(self.setInfF)
        layout3.addWidget(button, 60)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.weight_specification.print')
        button.clicked.connect(self.printInfF)
        layout3.addWidget(button, 25)
        #
        grpBox = thTrGroupBoxF('ui.toolboxes_2.weight_specification.prune_small_weight_undo')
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
        label = thTrLabelF('ui.toolboxes_2.weight_specification.value')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.pruneWeight = ThUiDoubleSpinBox(ecimals=6, value_=.000001)
        layout3.addWidget(self.pruneWeight, 40)
        #
        button = ThUiAppPushButton(tr_key='ui.toolboxes_2.weight_specification.direct_apply')
        button.clicked.connect(self.pruneWeightApplyF)
        layout3.addWidget(button, 60)

    @thDoUndoF
    @thGetSysMessageF
    def pruneWeightApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        ThCopyWeightApi().clearMinF(
            selectList, self.pruneWeight.value())

    @thDoUndoF
    @thGetSysMessageF
    def roundingApplyF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        cwa = ThCopyWeightApi()
        cwa.roundWeightF(selectList, self.point.value())

    @thDoUndoF
    @thGetSysMessageF
    def printInfF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        cwa = ThCopyWeightApi()
        data = cwa.getMaxInfluencesF(
            selectList, self.influences.value())
        #
        for _m, _infData in data.items():
            if not _infData:
                continue
            #
            print('')
            print(f"{tr('ui.toolboxes_2.message.model')}{_m}):")
            for _inf, _idData in _infData:
                print(f"{tr('ui.toolboxes_2.message.joint_count')}{_inf}: {_idData}")

    @thDoUndoF
    @thGetSysMessageF
    def setInfF(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        cwa = ThCopyWeightApi()
        cwa.setMaxInfluencesF(
            selectList, self.influences.value())


class ThUiEditCtrlColorData:
    colorDataList = [[(100, 100, 100), 0], [(0, 0, 0), 1], [(255, 0, 0), 13], [(155, 0, 40), 4],
        [(63, 34, 31), 11], [(138, 72, 51), 10], [(228, 172, 121), 21], [(255, 255, 102), 22],
        [(105, 161, 48), 26], [(0, 70, 25), 7], [(0, 153, 84), 23], [(0, 255, 0), 14],
        [(0, 4, 96), 5], [(0, 65, 153), 15], [(48, 103, 161), 29], [(48, 161, 161), 28],
        [(0, 0, 255), 6], [(102, 230, 255), 18], [(111, 48, 161), 30], [(161, 48, 106), 31]]



