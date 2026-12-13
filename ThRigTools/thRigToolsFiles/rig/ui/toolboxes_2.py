# -*- coding:utf-8 -*-
"""工具箱分頁 toolboxes_2.py（原 rig.py「GUI (選擇性)」段）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiToolBox
from .toolboxes_1 import *  # noqa: F401,F403  # 前一段的基底類別

class ThUiToolBoxExportSkinWeight(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('匯出/ 匯入蒙皮頂點的權重數據'), check=check)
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
            ThLanguage.tr('* 匯出需選擇模型執行，匯入則否'))
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(ThLanguage.tr('匯出'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.expottFileF)))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('匯入'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.importFileF)))
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('打開路徑'))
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
        self.isModifyImportData = QtWidgets.QCheckBox(ThLanguage.tr('modify import data'))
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
        label = ThUiLabelAnnotation(ThLanguage.tr('* mdl'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('開始/ 結束:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('替換字符:'))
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
        label = ThUiLabelAnnotation(ThLanguage.tr('* joint'))
        layout2_1.setWidget(fIndex_1, QtWidgets.QFormLayout.SpanningRole, label)
        #
        fIndex_1 += 1
        label = QtWidgets.QLabel(ThLanguage.tr('開始/ 結束:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('替換字符:'))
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
        button = ThUiAppPushButton(
            ThLanguage.tr('選擇到連接骨骼的模型\n(選擇根骨骼執行)'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.selectConnectMeshF)))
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

    preferencesPath = f'{TH_TOOLS_FILE_PATH}/files/json/preferences.json'

    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('< 關於本工具 / 偏好設定 >'), check=check)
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
        # 分割窗口
        self.splitter = ThUiSplitter()
        self.splitter.setOrientation(QtCore.Qt.Vertical)
        layout0.addWidget(self.splitter)
        # 作者簡介
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('作者簡介'))
        self.splitter.addWidget(grpBox)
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
        self.textWidget1 = ThUiPlainTextEdit()
        self.textWidget1.setMinimumHeight(ThUiConfig.pxF(115))
        self.textWidget1.setReadOnly(True)
        self.textWidget1.setPlainText(
            ThLanguage.tr(
                '- 作者: 東尼龍古(筆名)\n- 工具簡介: TH RIG TOOLS 是基於 3D軟體 MAYA 所開發的角色綁定工具，內容主要包括一般常用循環事件、處理 Skin 權重、創建控制器、動畫常用工具等。')
        )
        layout1.addWidget(self.textWidget1)
        # 工具說明
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('權責說明'))
        self.splitter.addWidget(grpBox)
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
        self.textWidget2 = ThUiPlainTextEdit()
        self.textWidget2.setMinimumHeight(ThUiConfig.pxF(75))
        self.textWidget2.setReadOnly(True)
        self.textWidget2.setPlainText(
            ThLanguage.tr(
                '本工具以 MIT License 發布，詳見 LICENSE'))
        layout1.addWidget(self.textWidget2)
        # 設定分割窗口比例
        self.setStretchFactorF()
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize,
            4 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.layout.addLayout(layout1)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('preferences'))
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
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('視窗大小:'))
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.uiSize = ThUiSpinBox(ThUiConfig.pxSize)
        self.setUiSizeUiF()  # 設定 UI
        self.uiSize.valueChanged.connect(lambda: self.setUiSizeF())
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.uiSize)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('語言:'))
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.langModeList = [
            [ThLanguage.tr('繁體中文'), 'zh_TW'],
            [ThLanguage.tr('簡體中文'), 'zh_CN'],
            [ThLanguage.tr('英文'), 'en']]
        self.langMode = ThUiRadioButtonBox([n[0] for n in self.langModeList], 0, 'V')
        self.langMode.bg.buttonClicked.connect(lambda: self.setLangModeF())
        layout1.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.langMode)
        #
        button = ThUiAppPushButton(ThLanguage.tr('官方網站'))
        button.clicked.connect(lambda: webbrowser.open('https://sx785878.wixsite.com/thrigtools'))
        layout0.addWidget(button)
        #
        self._initDnF()

    def _initDnF(self):
        # 設定 UI
        setData = {'zh_TW': 0, 'zh_CN': 1, 'en': 2}
        self.langMode.setCheckedF(setData.get(ThLanguage.lang, 0))
        self.uiSize.setValue(ThUiConfig.pxSize)

    @thGetSysMessageF
    def setLangModeF(self):
        # 獲取數據
        try:
            with open(self.preferencesPath, 'r') as f:
                data = json.load(f)
        except (IOError, OSError):
            data = {}
        # 寫入數據
        setData = self.langModeList[self.langMode.isCheckedIdF()][1]
        data['Lang'] = setData
        with open(self.preferencesPath, 'w') as f:
            json.dump(data, f)
        #
        print(ThLanguage.tr('設定完成，請重新啟動本工具'))

    def setUiSizeUiF(self):
        # 獲取數據
        try:
            with open(self.preferencesPath, 'r') as f:
                data = json.load(f)
        except (IOError, OSError):
            data = {}
        # 設定 UI
        setData = data.get('UI Size')
        if setData is not None:
            self.uiSize.setValue(setData)

    @thGetSysMessageF
    def setUiSizeF(self):
        # 獲取數據
        try:
            with open(self.preferencesPath, 'r') as f:
                data = json.load(f)
        except (IOError, OSError):
            data = {}
        # 寫入數據
        setData = self.uiSize.value()
        data['UI Size'] = setData
        with open(self.preferencesPath, 'w') as f:
            json.dump(data, f)
        print(ThLanguage.tr('設定完成，請重新啟動本工具!'))

    def setStretchFactorF(self):
        """設定分割窗口比例"""
        textList = [self.textWidget1, self.textWidget2]
        textLenList = []
        for text in textList:
            textLenList.append(len(text.toPlainText()))
        # textLenWeightList = thAverageDataF(textLenList, 10.0)
        textLenWeightList = [50, 50]
        for i, text in enumerate(textList):
            self.splitter.setStretchFactor(i, textLenWeightList[i])


class ThUiToolBoxRename(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('重命名'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/tI9rB4eU8N0')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('去除重複名稱'))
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
        self.clearIfSelect = QtWidgets.QCheckBox(ThLanguage.tr('選擇到物件'))
        self.clearIfSelect.setChecked(True)
        layout2.addWidget(self.clearIfSelect, 30)
        #
        line = ThUiSeparationLine('V')
        layout2.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('搜尋場景中的重複名稱'))
        button.clicked.connect(self.findRepeatRenameF)
        layout2.addWidget(button, 70)
        #
        labelText = ThLanguage.tr(
            '* 若選擇物件執行，只會更改選擇的物件\n')
        labelText += ThLanguage.tr(
            '* 若無選擇物件執行，將更改場景中所有物件')
        label = ThUiLabelAnnotation(labelText)
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        button = ThUiAppPushButton(
            ThLanguage.tr(
                '重命名重複名稱物件\n(選擇/ 不選擇物件執行)'))
        button.clicked.connect(self.clearRepeatRenameF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('批量重命名'))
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
        self.renameText = QtWidgets.QLineEdit()
        self.renameText.setPlaceholderText('object')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.renameText)
        #
        fIndex += 1
        self.renameIfChange = QtWidgets.QCheckBox(ThLanguage.tr('重命名子層級物件'))
        self.renameIfChange.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.renameIfChange)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.renameF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('添加(前/ 後)綴'))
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
        self.prefixText = QtWidgets.QLineEdit()
        self.prefixText.setPlaceholderText('prefix_')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.prefixText)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('方向:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.prefixModeList = [[ThLanguage.tr('前'), 'front'],
            [ThLanguage.tr('後'), 'back']]
        self.prefixMode = ThUiRadioButtonBox([n[0] for n in self.prefixModeList], 0, 'H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.prefixMode)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.addPrefixF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('去除指定字符'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('字符:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.replaceText = QtWidgets.QLineEdit()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.replaceText)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.replaceNameF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('清除指定長度'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('長度:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('選擇物件執行'))
        button.clicked.connect(self.relApplyF)
        layout3.addWidget(button, 60)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('交換名稱'))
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
        self.switchList1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.switchList1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.switchList2 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.switchList2)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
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
            label=ThLanguage.tr('鏡像工具'), check=check)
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
        label = ThUiLabelAnnotation(
            ThLanguage.tr(
                '* "列表一" 與 "列表二" 的物件數量要相同\n') + ThLanguage.tr(
                '* 且，物件的排序也要是相對應的'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('列表一:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scList1 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scList1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('列表二:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.scList2 = ThUiLineBoxList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scList2)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('交換列表位置'))
        button.clicked.connect(self.exchangeCopyWeightListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        button = ThUiPushButton(ThLanguage.tr('選擇全部列表物件'))
        button.clicked.connect(self.selectAllApplyF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('軸向:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性:'))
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
        self.scIsCustomAttr = QtWidgets.QCheckBox(ThLanguage.tr('鏡像自訂屬性'))
        self.scIsCustomAttr.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.scIsCustomAttr)
        #
        fIndex += 1
        self.isSwap = QtWidgets.QCheckBox(ThLanguage.tr('左右鏡像模式'))
        self.isSwap.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isSwap)
        #
        """ fIndex += 1
        self.isDirectSwapAttr = QtWidgets.QCheckBox(ThLanguage.tr('左右數值交換模式'))
        self.isDirectSwapAttr.setChecked(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.isDirectSwapAttr)
        # 互斥：勾選其中一個時，自動取消另一個
        self.isDirectSwapAttr.stateChanged.connect(
            lambda state: self.isSwap.setChecked(False) if state else None)
        self.isSwap.stateChanged.connect(
            lambda state: self.isDirectSwapAttr.setChecked(False) if state else None) """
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
        label = ThUiLabelAnnotation(ThLanguage.tr('* step1: 創建定位器\n(需要在初始 pose 狀態下執行)'))
        layout3.addWidget(label)
        #
        button = ThUiPushButton(ThLanguage.tr('執行'))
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
        label = ThUiLabelAnnotation(ThLanguage.tr('* step2: 鏡像'))
        layout5.addWidget(label, 50)
        #
        self.isTimeRange = QtWidgets.QCheckBox(ThLanguage.tr('使用時間範圍'))
        self.isTimeRange.setChecked(False)
        layout5.addWidget(self.isTimeRange, 50, QtCore.Qt.AlignRight)
        #
        layout5 = QtWidgets.QHBoxLayout()
        layout5.setContentsMargins(0, 0, 0, 0)
        layout5.setSpacing(2 * ThUiConfig.pxSize)
        layout4.addLayout(layout5)
        #
        label = QtWidgets.QLabel(ThLanguage.tr('開始/ 結束:'))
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
        button = ThUiPushButton(ThLanguage.tr('執行'))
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
        label = ThUiLabelAnnotation(ThLanguage.tr('* step3: 刪除定位器\n(直接執行)'))
        layout3.addWidget(label)
        #
        button = ThUiPushButton(ThLanguage.tr('執行'))
        button.setObjectName('sizeBtn_45')
        button.clicked.connect(self.deleteLocF)
        layout3.addWidget(button)
        # 附屬功能
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('{ 保存列表數據 }'))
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
        label = ThUiLabelAnnotation(
            ThLanguage.tr(
                '* 本功能用於保存 "列表一"、"列表二" 數據\n') + ThLanguage.tr(
                '* 本功能會在場景中創建名為 "customCtrlMirror_data" 的物件，目的為保存數據，請勿將其刪除!'))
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
            ThLanguage.tr(
                '* 數據導回列表功能只能選擇其一\n* 刪除則可以複選'))
        self.topBotton.addHelpTextF(label)
        layout1.addWidget(label)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * int(ThUiConfig.pxSize))
        layout1.addLayout(layout2)
        #
        button = ThUiPushButton(ThLanguage.tr('讀取\n存檔'))
        button.clicked.connect(self.getSystemF)
        layout2.addWidget(button)
        #
        button = ThUiPushButton(ThLanguage.tr('將選擇的數據導回\n"列表一"、"列表二"'))
        button.clicked.connect(thDoUndoF(thGetSysMessageF(self.setSystemToBoxF)))
        layout2.addWidget(button)
        #
        button = ThUiPushButton(ThLanguage.tr('刪除選擇\n的數據列表'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('新列表名稱:'))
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
        button = ThUiPushButton(ThLanguage.tr('保存 "列表一"、"列表二" 數據'))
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
            print('請先在腳色初始 pose 狀態下創建定位器，再執行本功能!')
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
        print('執行鏡像完成')

    def listWidgetWidthF(self):
        """調整 listWidget 高度（滑桿值＝UI Size 1 的 px，實際值 × pxSize）"""
        pos = self.saveListSlider.value()
        self.saveList.setMinimumHeightFromSliderF(pos)


class ThUiToolBoxListTool(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('列表工具: "單列表"'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/i-VXXYby2yg')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('主要操作列表'))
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
                '* 在此欄位導入要操作之物件後可使用下方附屬功能'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('控制器屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ctrlAttrList = ThUiLineBoxAttrList(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ctrlAttrList)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇控制器執行'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('控制器:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('軸向:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.saAttrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.saAttrList)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('偏移:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.mvValue = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.mvValue)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.saApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('批量 "物件" 設置關鍵偵'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.inpAttr = ThUiLineBoxAttr(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.inpAttr)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('值/ 初始時間/ 添加時間:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.stApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('批量 "屬性" 設置關鍵偵'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.bkAttrList = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.bkAttrList)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.bkApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('創建變形器'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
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
            label=ThLanguage.tr('列表工具: "雙列表"'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/N0PowBkwoXw')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('主要操作列表'))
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
                '* 在此欄位導入要操作之物件後可使用下方附屬功能'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸入列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list1 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.list2 = ThUiLineBoxList(flatten=True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.list2)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('交換列表位置'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸入屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList1 = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList1)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出屬性列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.attrList2 = ThUiLineBoxAttrList()
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.attrList2)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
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
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('工具集'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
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
            [ThLanguage.tr('parent 到輸入'), 'parent', ''],
            [ThLanguage.tr('skin(選擇的骨骼)'), 'skin select', ''],
            ['skin', 'skin', ''],
            ['blendShape', 'blendShape', ''],
            ['offset connect(inp)', 'offsetConnect(inp)', ''],
            ['offset connect(out)', 'offsetConnect(out)', ''],
            ['blendShape(add)', 'add blendShape', ''],
            ['wire', 'wire', ''],
            ['wrap', 'wrap', ''],
            [ThLanguage.tr('使用 constrain 功能做位置吸附'), 'adsorption', ''],
            [ThLanguage.tr('使用 xform 功能做位置吸附'), 'xform', ''],
            [ThLanguage.tr('transform 數值傳遞(輸入屬性回到預設)'), 'data transfer', ''],
            [ThLanguage.tr('transform 數值傳遞(不更動輸入)'), 'data transfer not', ''],
            [ThLanguage.tr('頂點數值傳遞'), 'vtx transfer', ''],
            [ThLanguage.tr('軸心吸附到目標'), 'axis adsorption', ''],
            [ThLanguage.tr('指定為相同材質'), 'setToMaterial', 'https://youtu.be/MQI5FFQs8L4'],
            [ThLanguage.tr('複製控制器造型'), 'copyCurveShape', ''],
            [ThLanguage.tr('依據座標重新排序'), 'objectSorter', ''],
            [ThLanguage.tr('比較 uv 是否相同'), 'checkUVMatch', ''],
            [ThLanguage.tr('傳遞連接'), 'transferConnection', '']]
        for label in self.otherList:
            self.other.addItem(label[0])
        self.other.setInputMaxWidthF()


class ThUiToolBoxSelectIndex(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label=ThLanguage.tr('選擇: "相對" 頂點'), check=check)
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
        label = QtWidgets.QLabel(ThLanguage.tr('頂點列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.spi = None
        self.vertexList = ThUiLineBoxList(flatten=True)
        self.vertexList.inputButton.clicked.connect(self.inputDataF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.vertexList)
        #
        button = ThUiAppPushButton(ThLanguage.tr('選擇模型執行'))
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
            label=ThLanguage.tr('選擇: "指定" 物件'), check=check)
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
        label = QtWidgets.QLabel(ThLanguage.tr('列表:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('篩選:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(fIndex, QtWidgets.QFormLayout.FieldRole, layout3)
        #
        self.yesNoList = [[ThLanguage.tr('包含'), 'yes'], [ThLanguage.tr('排除'), 'no']]
        self.yesNo = ThUiRadioButtonBox([n[0] for n in self.yesNoList], 0, 'H')
        layout3.addWidget(self.yesNo, 45)
        #
        self.filterText = QtWidgets.QLineEdit()
        layout3.addWidget(self.filterText, 35)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.filterApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('去除:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.clearApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('開始/ 結束:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.addApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('替換字符:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.repApplyF)
        layout3.addWidget(button, 20)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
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
            label=ThLanguage.tr('轉移 weight'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/SaQ1G5RTzaM')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('多對多/ 多對一'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('模型列表:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸入骨骼列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlOutput = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlOutput)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出骨頭列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlInput = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlInput)
        #
        fIndex += 1
        button = ThUiAppPushButton(ThLanguage.tr('交換列表位置'))
        button.clicked.connect(self.exchangeListF)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, button)
        #
        fIndex += 1
        line = ThUiSeparationLine('H')
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.SpanningRole, line)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('縮放權重值:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.ltlWeight = ThUiDoubleSpinBox(value_=1)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlWeight)
        #
        fIndex += 1
        self.ltlUseOm2 = QtWidgets.QCheckBox(ThLanguage.tr('使用 "om2" 設定權重'))
        self.ltlUseOm2.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.ltlUseOm2)
        #
        button = ThUiAppPushButton(ThLanguage.tr('執行'))
        button.clicked.connect(self.ltlApplyF)
        layout1.addWidget(button)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('拆分權重值'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸入模型:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disOutputMesh = ThUiLineBox(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disOutputMesh)
        self.disOutputMesh.inputButton.clicked.connect(self.disInputJointF)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸入骨骼列表:'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('輸出模型列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disInputMesh = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disInputMesh)
        #
        fIndex += 1
        label = QtWidgets.QLabel(ThLanguage.tr('輸出骨頭列表:'))
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
        #
        self.disInputJointList = ThUiLineBoxList(False)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disInputJointList)
        #
        fIndex += 1
        self.doPruneWeightsArgList = QtWidgets.QCheckBox(ThLanguage.tr('修剪最小值'))
        self.doPruneWeightsArgList.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.doPruneWeightsArgList)
        #
        fIndex += 1
        self.disUseOm2 = QtWidgets.QCheckBox(ThLanguage.tr('使用 "om2" 設定權重'))
        self.disUseOm2.setChecked(True)
        layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, self.disUseOm2)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(ThLanguage.tr('拆分'))
        button.clicked.connect(self.disApplyF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(ThLanguage.tr('返回'))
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
            label=ThLanguage.tr('權重規範'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('https://youtu.be/AkpXhVlUk5M')
        parent.addWidget(self)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('四捨五入(!undo)'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('小數點位數:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('選擇模型執行'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('設置:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('選擇模型執行'))
        button.clicked.connect(self.setInfF)
        layout3.addWidget(button, 60)
        #
        line = ThUiSeparationLine('V')
        layout3.addWidget(line)
        #
        button = ThUiAppPushButton(ThLanguage.tr('打印'))
        button.clicked.connect(self.printInfF)
        layout3.addWidget(button, 25)
        #
        grpBox = QtWidgets.QGroupBox(ThLanguage.tr('修剪權重最小值(!undo)'))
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
        label = QtWidgets.QLabel(ThLanguage.tr('值:'))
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
        button = ThUiAppPushButton(ThLanguage.tr('直接執行'))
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
            print(f'模型 ({_m}):')
            for _inf, _idData in _infData:
                print(f'- 骨骼數量 {_inf}: {_idData}')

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



