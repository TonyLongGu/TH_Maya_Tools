# -*- coding:utf-8 -*-
"""主視窗外殼、模式面板及共用視窗。"""
from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiModifyClassData
from .text_size import ownedWidgetsF, refreshGeometryF

# ————————————————————————————————————————————————————————————————————————————————
# GUI (選擇性)

class ThUiMain(MayaQWidgetDockableMixin, QtWidgets.QWidget):
    """主要視窗"""
    instanceCls = None

    def __init__(self, parent=None):
        # 處理動態父級視窗
        if parent is None:
            parent = thGetParentMainWindowF()
        # 初始化父類
        super().__init__(parent)
        #
        __class__.instanceCls = self
        self._widthFitMinimums = {}
        #
        # self.setObjectName('mainWidget1')  # maya 不能寫這段，會覆蓋 MayaQWidgetDockableMixin 命名
        self.setMinimumSize(ThUiConfig.pxF(300), ThUiConfig.pxF(500))
        self.resize(ThUiConfig.pxF(300), ThUiConfig.pxF(500))  # 顯示時尺寸
        #
        self.setWindowTitle('TH RIG Tools')
        # 佈局
        self.layout = QtWidgets.QVBoxLayout()
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(self.layout)
        # 分割窗口
        self.splitter = ThUiSplitter()
        self.splitter.setOrientation(QtCore.Qt.Vertical)
        self.layout.addWidget(self.splitter)
        #
        self.toolBoxListF()  # 工具列表
        self.logF()  # 日誌
        self.progressBarF()  # 進度條
        # 設置 color
        ThUiConfig.applyThemeF(self, shortcuts=True)
        # 停靠於 MAYA UI 上
        self.setDockableParameters(
            area='right', width=ThUiConfig.pxF(300), widthS=-1,
            height=ThUiConfig.pxF(500), heightS=-1,
            x=-1, y=-1, xS=0, yS=0,
            allowedArea='all', dockable=True, floating=False)
        # 延遲初始化 Slider
        QtCore.QTimer.singleShot(0, self._initF)
        # UI Size > 1 時量完 QSS 字型後把視窗撐到最長按鈕不被裁
        QtCore.QTimer.singleShot(0, self._fitWidthF)
        bindCallback(self, self._onLanguageChangedF)

    def _onLanguageChangedF(self):
        """即時切換語言後重算版面（英文通常比中文長）。"""
        if ThUiConfig.fontSize != ThUiConfig.defaultFontSize:
            refreshGeometryF(self)
        self.layout.invalidate()
        self.layout.activate()
        self.updateGeometry()
        if ThUiConfig.pxSize > 1:
            self._fitWidthF()

    def refreshTextGeometryF(self):
        for widget, minimum in self._widthFitMinimums.items():
            widget.setMinimumWidth(minimum)
        self._widthFitMinimums.clear()
        if ThUiConfig.fontSize == ThUiConfig.defaultFontSize:
            QtCore.QTimer.singleShot(0, self._fitWidthF)

    def _initF(self):
        # 分割窗口比例：最後一格（log）約 10%，其餘格平分剩下的 90%（依實際格數）
        height = self.size().height()
        count = self.splitter.count()
        if count < 2:
            return
        size = height * .9 / (count - 1)
        self.splitter.setSizes([int(size)] * (count - 1) + [int(height * .1)])

    def logF(self):
        grpBox = QtWidgets.QFrame()
        self.splitter.addWidget(grpBox)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        grpBox.setLayout(layout1)
        #
        self.log = ThUiPlainTextEdit()
        self.log.setMinimumHeight(ThUiConfig.pxF(60))
        self.log.setObjectName('pteLog')
        self.log.setReadOnly(True)
        layout1.addWidget(self.log)
        #
        button = ThUiAppPushButton(tr_key='ui.main.main.clear')
        button.clicked.connect(lambda: self.log.clear())
        layout1.addWidget(button)

    def progressBarF(self):
        """進度條"""
        self.progressBar = QtWidgets.QProgressBar()
        self.progressBar.setTextVisible(False)
        h = 6 * ThUiConfig.pxSize
        radius = int(3 * ThUiConfig.pxSize)
        marginV = 2 * ThUiConfig.pxSize
        marginH = 3 * ThUiConfig.pxSize
        chunkRadius = int(1 * ThUiConfig.pxSize)
        self.progressBar.setFixedHeight(h)
        self.progressBar.setValue(0)
        self.progressBar.setStyleSheet(
            f"QProgressBar {{ max-height: {h}px; min-height: {h}px; border: none; border-radius: {radius}px; background: rgb(30,30,30); }}"
            f"QProgressBar::chunk {{"
            f"  background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 rgb(140,40,40), stop:0.75 rgb(205,65,65), stop:1.0 rgb(255,130,130));"
            f"  border-radius: {chunkRadius}px;"
            f"  margin-top: {marginV}px; margin-bottom: {marginV}px;"
            f"  margin-left: {marginH}px; margin-right: {marginH}px;"
            f"}}"
        )
        self.progressBar.setVisible(True)
        self.layout.addWidget(self.progressBar)

    def toolBoxListF(self):
        """工具列表"""
        #
        widget0 = QtWidgets.QWidget()
        self.splitter.addWidget(widget0)
        #
        layout0 = QtWidgets.QVBoxLayout()
        layout0.setContentsMargins(
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize,
            2 * ThUiConfig.pxSize)
        layout0.setSpacing(2 * ThUiConfig.pxSize)
        widget0.setLayout(layout0)
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        layout0.addLayout(layout1)
        #
        # 穩定 mode id → 語意 key；不再用譯文當 dict key
        modeButtonDefs = [
            ('common', 'ui.main.main.general'),
            ('skin', 'ui.main.main.joint'),
            ('ctrl', 'ui.main.main.ctrl'),
            ('anim', 'ui.main.main.animation')]
        #
        foldButtonDef = ThUiPushButton('▲')
        foldButtonDef.setObjectName('foldButton')
        layout1.addWidget(foldButtonDef, 12)
        #
        modeButtonList = []
        for _modeId, _modeKey in modeButtonDefs:
            button = ThUiPushButton(tr_key=_modeKey)
            button.setObjectName('modeButton')
            button.setProperty('check', False)
            layout1.addWidget(button, 22)
            modeButtonList.append(button)
        # 滾動條
        scrollArea = ThUiScrollAreaWithAnimation()
        scrollArea.setObjectName('mainScrollArea')
        scrollArea.setWidgetResizable(True)
        scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
        layout0.addWidget(scrollArea)
        # 小部件
        widget1 = QtWidgets.QWidget()
        widget1.setObjectName('mainWidget2')
        scrollArea.setWidget(widget1)
        # 佈局
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        widget1.setLayout(layout1)
        # 共用捲動區，模式首次切入時才建立，已建立的面板保留使用者輸入。
        self._modeLayout = layout1
        self._modeBuilders = {
            'common': self.commonModeF,
            'skin': self.skinModeF,
            'ctrl': self.ctrlModeF,
            'anim': self.dynamicModeF,
        }
        self._activeMode = None
        self._buildingMode = False
        self._foldDefaults = {}
        btnWidgetDict = {modeId: [button, None]
                         for (modeId, _), button in zip(modeButtonDefs, modeButtonList)}
        for _btn in modeButtonList:
            _btn.clicked.connect(partial(self.switchModeF, _btn, btnWidgetDict))
        foldButtonDef.clicked.connect(partial(self.setFoldButtonDefF, self._foldDefaults))
        foldButtonDef.clicked.connect(lambda: self.setFoldButtonDefChF(self.cbUi))
        # 彈簧
        spacerItem = QtWidgets.QSpacerItem(
            0, 0, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
        layout1.addItem(spacerItem)
        # 初始化 button
        self.switchModeF(modeButtonList[0], btnWidgetDict)

    def setFoldButtonDefChF(self, cbUi):
        """關閉控件"""
        try:
            cbUi.hideFuncListF()
        except:
            pass

    def setFoldButtonDefF(self, data):
        """回復各工具箱初始開合狀態。未建的模式日後直接取得相同預設。"""
        for _w, _is in data.items():
            _w.switchWidgetF(_is)

    def _buildModeF(self, modeId):
        # 暫存於未連接的 layout。建構器中途失敗時，目前的視窗和模式保持原樣。
        staging = QtWidgets.QVBoxLayout()
        widgets = None
        self._buildingMode = True
        try:
            widgets = self._modeBuilders[modeId](staging)
        finally:
            self._buildingMode = False
            # takeAt 解除 layout item 的所有權。尚未附到主窗的半成品由 Qt 回收。
            while staging.count():
                widget = staging.takeAt(0).widget()
                if widget is not None and widgets is None:
                    widget.deleteLater()
        for widget in widgets:
            widget.hide()
            self._modeLayout.insertWidget(self._modeLayout.count() - 1, widget)
            self._foldDefaults[widget] = widget.check
        return widgets

    def switchModeF(self, button, data):
        """切換已建面板，按鈕目前所在的模式不重複執行顯示流程。"""
        if self._buildingMode:
            return
        for modeId, (modeButton, widgets) in data.items():
            if modeButton is button:
                break
        else:
            return
        previousMode = self._activeMode
        if modeId == previousMode:
            return
        firstVisit = widgets is None
        if firstVisit:
            widgets = self._buildModeF(modeId)
            data[modeId][1] = widgets
        if previousMode is not None:
            previousButton, previousWidgets = data[previousMode]
            previousButton.setProperty('check', False)
            previousButton.setStyle(previousButton.style())
            for widget in previousWidgets:
                widget.hide()
        self._activeMode = modeId
        button.setProperty('check', True)
        button.setStyle(button.style())
        for widget in widgets:
            widget.show()
            if firstVisit and ThUiConfig.fontSize != ThUiConfig.defaultFontSize:
                refreshGeometryF(widget)
        if firstVisit and previousMode is not None and ThUiConfig.pxSize > 1:
            QtCore.QTimer.singleShot(0, self._fitWidthF)

    def closeEvent(self, event):
        # 中斷 iPhone 連線
        if ThLiveLinkFace.isApp:
            ThLiveLinkFace.endF()
        super().closeEvent(event)

    def showEvent(self, e):
        super().showEvent(e)
        # show 後 QSS 字型才 polish；dock 也可能在這之後才給真正寬度。
        QtCore.QTimer.singleShot(0, self._fitWidthF)

    def _fitWidthF(self):
        """UI Size > 1 時把最小寬度撐到能容納最長按鈕文字。

        1 倍完全不做（維持原本 300px 起跳與使用者拉過的寬度）；2 倍時字型與
        padding 都放大，長字串按鈕（工具集列表）若卡在 600px 會截字，所以在
        第一次顯示、QSS 字型已套上後量一次 sizeHint。
        """
        if (ThUiConfig.pxSize <= 1
                or ThUiConfig.fontSize != ThUiConfig.defaultFontSize):
            return
        buttons = [widget for widget in ownedWidgetsF(self)
                   if isinstance(widget, QtWidgets.QPushButton)]
        if not buttons:
            return
        width = max(button.sizeHint().width() for button in buttons)
        width += ThUiConfig.pxF(60)  # 捲軸＋版面內距
        screen = QtWidgets.QApplication.primaryScreen()
        if screen is not None:
            width = min(width, screen.availableGeometry().width() - ThUiConfig.pxF(40))
        if width > self.minimumWidth():
            self._setFitMinimumWidthF(self, width)
        if width > self.width():
            self.resize(width, self.height())
        # 視窗變寬不等於內容變寬：讓捲動區的內容與最長按鈕一起跟上。
        self.layout.invalidate()
        self.layout.activate()
        self._syncContentWidthF(width)

    def _syncContentWidthF(self, width):
        """把主捲動區的內容與長按鈕撐到 ``width``（只改寬度，不動高度）。

        `QScrollArea(widgetResizable=True)` 只會在可見、layout 真的跑過時把內容
        拉成 viewport 寬；`ThUiMain` 先建好、之後才 show（或另一個沒 show 的實例
        被量測）時，內容會停在建立當下的 640，按鈕文字就被裁。這裡把內容 widget
        與長按鈕的最小寬度補上，並在 layout 還是舊寬度時手動跑一次幾何配置。
        """
        area = self.findChild(QtWidgets.QScrollArea, 'mainScrollArea')
        if area is None:
            return
        content = area.widget()
        if content is None:
            return
        # 留 8px 給捲軸／邊框，避免內容比視窗寬反而出現不必要的水平捲軸。
        buttons = [widget for widget in ownedWidgetsF(content)
                   if isinstance(widget, QtWidgets.QPushButton)]
        maxHint = max([button.sizeHint().width() for button in buttons] or [0])
        target = max(ThUiConfig.pxF(200), maxHint + ThUiConfig.pxF(16))
        target = min(target, max(ThUiConfig.pxF(200), width - ThUiConfig.pxF(8)))
        self._setFitMinimumWidthF(content, target)
        # 內容 + 垂直捲軸 + 邊框；這個值仍要小於視窗寬，否則會多出水平捲軸。
        self._setFitMinimumWidthF(area, min(width, target + ThUiConfig.pxF(15) + ThUiConfig.pxF(8)))
        for button in buttons:
            hint = button.sizeHint().width()
            if hint > button.minimumWidth():
                self._setFitMinimumWidthF(button, hint)
        # 可見且 layout 已是新寬度時，Qt 自己會排；只有還沒 show／layout 仍是
        # 舊寬度（使用者回報的 640）才需要手動把幾何撐開。
        if (self.isVisible()
                and self.layout.geometry().width() >= self.width() - 1):
            return
        content.resize(max(content.width(), target), content.height())
        for button in buttons:
            hint = button.sizeHint().width()
            if hint <= button.width():
                continue
            parent = button.parentWidget()
            while parent is not None and parent is not content:
                parent.resize(max(parent.width(), target), parent.height())
                parent = parent.parentWidget()
        for group in content.findChildren(QtWidgets.QGroupBox):
            group.resize(max(group.width(), target), group.height())
            layout = getattr(group, 'layout', None)
            if isinstance(layout, QtWidgets.QLayout):
                layout.activate()
        layout = getattr(content, 'layout', None)
        if isinstance(layout, QtWidgets.QLayout):
            layout.activate()

    def _setFitMinimumWidthF(self, widget, width):
        self._widthFitMinimums.setdefault(widget, widget.minimumWidth())
        widget.setMinimumWidth(width)

    def floatingChanged(self, isFloating):
        super().floatingChanged(isFloating)

    def commonModeF(self, layout):
        from .toolboxes_1 import (
            ThUiToolBoxCommonBox,
            ThUiToolBoxSelectSet,
            ThUiToolBoxSelectType,
        )
        from .toolboxes_2 import (
            ThUiAuthorInformation,
            ThUiToolBoxListToList,
            ThUiToolBoxListTool,
            ThUiToolBoxMirrorTransform,
            ThUiToolBoxNamespaceSelect,
            ThUiToolBoxRename,
            ThUiToolBoxSelectIndex,
        )
        from .toolboxes_5 import (
            ThUiToolBoxRand,
        )
        from .toolboxes_6 import (
            ThUiObjAverager,
            ThUiToolBoxSelRangeNameObj,
            ThUiToolBoxTexturePathSwitcher,
        )

        widgetList = []
        # 訊息
        widgetList.append(ThUiAuthorInformation(layout, False))
        # 通用工具集
        self.cbUi = ThUiToolBoxCommonBox(layout, True)
        widgetList.append(self.cbUi)
        # 列表工具/ 選擇集
        widgetList.append(ThUiToolBoxSelectSet(layout, True))
        # 重命名
        widgetList.append(ThUiToolBoxRename(layout, False))
        # 選擇 "類別" 物件
        widgetList.append(ThUiToolBoxSelectType(layout, False))
        # 選擇 "指定" 物件
        widgetList.append(ThUiToolBoxNamespaceSelect(layout, False))
        # 選擇 "序列" 物件
        widgetList.append(ThUiToolBoxSelRangeNameObj(layout, False))
        # 選擇 "相對" 頂點
        widgetList.append(ThUiToolBoxSelectIndex(layout, False))
        # 列表工具(單列表)
        widgetList.append(ThUiToolBoxListTool(layout, False))
        # 列表工具(雙列表)
        widgetList.append(ThUiToolBoxListToList(layout, False))
        # 鏡像工具
        widgetList.append(ThUiToolBoxMirrorTransform(layout, False))
        # 髮片轉曲線（外部工具 UI；函式內 import 避免 rig.ui.__init__ 注入循環）
        from thRigToolsFiles.thHairCard2CurveUI import ThUiToolBoxHairCard2Curve
        widgetList.append(ThUiToolBoxHairCard2Curve(layout, False))
        # CV 點平滑（外部工具 UI；與髮片轉曲線同屬曲線／XGen guide 流程）
        from thRigToolsFiles.thCurveCVSmoothUI import ThUiToolBoxCurveCVSmooth
        widgetList.append(ThUiToolBoxCurveCVSmooth(layout, False))
        # 隨機工具集
        widgetList.append(ThUiToolBoxRand(layout, False))
        # 物件等距對齊
        widgetList.append(ThUiObjAverager(layout, False))
        # Texture path switcher
        widgetList.append(ThUiToolBoxTexturePathSwitcher(layout, False))
        return widgetList

    def skinModeF(self, layout):
        from .toolboxes_1 import (
            ThUiToolBoxCommonSkinTools,
            ThUiToolBoxCopyWeight,
            ThUiToolBoxSkinJoint,
            ThUiToolBoxSkinWeight,
            ThUiToolBoxSmoothWeight,
            ThUiToolBoxSoftToSkinWeight,
        )
        from .toolboxes_2 import (
            ThUiToolBoxExportSkinWeight,
            ThUiToolBoxTransferSkinWeight,
            ThUiToolBoxWeightSpecification,
        )
        from .toolboxes_6 import (
            ThUiToolBoxDefToSkin,
            ThUiToolBoxEditSelectJointSkinWeight,
        )

        widgetList = []
        # 骨骼工具集
        widgetList.append(ThUiToolBoxCommonSkinTools(layout, True))
        # 編輯骨骼
        widgetList.append(ThUiToolBoxSkinJoint(layout, True))
        # 複製權重
        widgetList.append(ThUiToolBoxCopyWeight(layout, True))
        # 編輯權重
        widgetList.append(ThUiToolBoxSkinWeight(layout, True))
        # Soft to skin weight
        widgetList.append(ThUiToolBoxSoftToSkinWeight(layout, False))
        # Smooth weight
        widgetList.append(ThUiToolBoxSmoothWeight(layout, False))
        # 編輯指定骨骼權重
        widgetList.append(ThUiToolBoxEditSelectJointSkinWeight(layout, False))
        # 變形器轉換蒙皮權重
        widgetList.append(ThUiToolBoxDefToSkin(layout, False))
        # 匯出/ 匯入蒙皮頂點的權重數據
        widgetList.append(ThUiToolBoxExportSkinWeight(layout, False))
        # 轉移 weight
        widgetList.append(ThUiToolBoxTransferSkinWeight(layout, False))
        # 權重規範
        widgetList.append(ThUiToolBoxWeightSpecification(layout, False))
        return widgetList

    def ctrlModeF(self, layout):
        from .toolboxes_3 import (
            ThUiToolBoxAnimToDrivenKey,
            ThUiToolBoxBsToSkinWeight,
            ThUiToolBoxCtrlBlendShape,
            ThUiToolBoxCtrlToObject,
            ThUiToolBoxDrivenKeySys,
            ThUiToolBoxEditCtrl,
            ThUiToolBoxHelpTxt,
            ThUiToolBoxLimitInformation,
            ThUiToolBoxObjToCtrl,
            ThUiToolBoxRotateOrder,
            ThUiToolUiCtrl,
        )
        from .toolboxes_4 import (
            ThUiToolBoxAimCtrl,
            ThUiToolBoxCurveJoint,
            ThUiToolBoxDefSoft,
            ThUiToolBoxFaceRig,
            ThUiToolBoxFollowCvLoc,
            ThUiToolBoxFollowOffset,
            ThUiToolBoxIkElasticity,
            ThUiToolBoxMouthRig,
            ThUiToolBoxObjectCurve,
            ThUiToolBoxReelRig,
            ThUiToolBoxSequentialStartDual,
            ThUiToolBoxSequentialStartSingle,
            ThUiToolBoxWeightToCtrl,
            ThUiToolBoxWheel,
        )
        from .toolboxes_5 import (
            ThUiToolBoxAffectSystem,
            ThUiToolBoxEditBlendShape,
            ThUiToolBoxExtrudeJoint,
            ThUiToolBoxPtInpObjChangeEx,
            ThUiToolBoxSkinWeightSetBs,
            ThUiToolBoxSkinWeightSplitMdl,
            ThUiToolBoxWrapBs,
        )
        from .toolboxes_6 import (
            ThUiToolBoxBsScaleWeight,
            ThUiToolBoxEditAdv,
            ThUiToolBoxLoopValueRangeLimit,
            ThUiToolBoxModifyPivotBoundingBox,
            ThUiToolBoxVlSys,
        )

        widgetList = []
        # 編輯控制器
        widgetList.append(ThUiToolBoxEditCtrl(layout, True))
        # Rotate order
        widgetList.append(ThUiToolBoxRotateOrder(layout, False))
        # Limit information
        widgetList.append(ThUiToolBoxLimitInformation(layout, False))
        # Ctrl objects
        widgetList.append(ThUiToolBoxCtrlToObject(layout, False))
        # Objects ctrl
        widgetList.append(ThUiToolBoxObjToCtrl(layout, False))
        # IK spline
        widgetList.append(ThUiToolBoxIkElasticity(layout, False))
        # 少數控制多數
        widgetList.append(ThUiToolBoxWeightToCtrl(layout, False))
        # 手柄控制器
        widgetList.append(ThUiToolUiCtrl(layout, False))
        # Help
        widgetList.append(ThUiToolBoxHelpTxt(layout, False))
        # 軸心移動到邊界
        widgetList.append(ThUiToolBoxModifyPivotBoundingBox(layout, False))
        # BS: Edit blend shape
        widgetList.append(ThUiToolBoxEditBlendShape(layout, False))
        # BS: Edit blend shape ctrl
        widgetList.append(ThUiToolBoxCtrlBlendShape(layout, False))
        # BS: 匹配目標並連接屬性
        widgetList.append(ThUiToolBoxWrapBs(layout, False))
        # BS: 縮放權重值
        widgetList.append(ThUiToolBoxBsScaleWeight(layout, False))
        # BS: 依據 skin 權重拆分模型
        widgetList.append(ThUiToolBoxSkinWeightSplitMdl(layout, False))
        # BS: BS 轉 Skin 權重
        widgetList.append(ThUiToolBoxBsToSkinWeight(layout, False))
        # BS: 依據 skin 權重設定 blend 權重
        widgetList.append(ThUiToolBoxSkinWeightSetBs(layout, False))
        # 列表屬性驅動 0 到 1 屬性值
        widgetList.append(ThUiToolBoxPtInpObjChangeEx(layout, False))
        # 列表屬性值 0 到 1 循環
        widgetList.append(ThUiToolBoxLoopValueRangeLimit(layout, False))
        # 骨骼肌肉系統
        widgetList.append(ThUiToolBoxExtrudeJoint(layout, False))
        # 牽動系統
        widgetList.append(ThUiToolBoxAffectSystem(layout, False))
        # Driven key system
        widgetList.append(ThUiToolBoxDrivenKeySys(layout, False))
        # Animation to driven key
        widgetList.append(ThUiToolBoxAnimToDrivenKey(layout, False))
        # Soft ctrl
        widgetList.append(ThUiToolBoxDefSoft(layout, False))
        # 目標控制器
        widgetList.append(ThUiToolBoxAimCtrl(layout, False))
        # 序列控制器
        widgetList.append(ThUiToolBoxSequentialStartSingle(layout, False))
        # 序列控制器
        widgetList.append(ThUiToolBoxSequentialStartDual(layout, False))
        # 拉鍊嘴型
        widgetList.append(ThUiToolBoxMouthRig(layout, False))
        # 創建表情控制器
        widgetList.append(ThUiToolBoxFaceRig(layout, False))
        # 卷軸
        widgetList.append(ThUiToolBoxReelRig(layout, False))
        # 依據物件創建 curve
        widgetList.append(ThUiToolBoxObjectCurve(layout, False))
        # 依據選擇 curve 創建 joint
        widgetList.append(ThUiToolBoxCurveJoint(layout, False))
        # 創建跟隨 curve 的 locator
        widgetList.append(ThUiToolBoxFollowCvLoc(layout, False))
        # 輪子控制器
        widgetList.append(ThUiToolBoxWheel(layout, False))
        # 物件跟隨序列偏移
        widgetList.append(ThUiToolBoxFollowOffset(layout, False))
        # 物件跟隨序列偏移
        widgetList.append(ThUiToolBoxEditAdv(layout, False))
        # Vl system
        widgetList.append(ThUiToolBoxVlSys(layout, False))
        return widgetList

    def dynamicModeF(self, layout):
        from .toolboxes_4 import (
            ThUiToolBoxDynamicsOutliner,
        )
        from .toolboxes_5 import (
            ThUiToolBoxDynCommon,
            ThUiToolBoxDynCtrl,
            ThUiToolBoxFields,
            ThUiToolBoxShootAttrAnim,
            ThUiToolBoxSmoothAnimCv,
        )
        from .toolboxes_6 import (
            ThUiLiveLinkFace,
            ThUiToolBoxAlignAndKey,
            ThUiToolBoxArkitCustomFace,
            ThUiToolBoxSmoothIkAnim,
            ThUiToolBoxSolverDisplay,
        )

        widgetList = []
        # 動畫工具集
        widgetList.append(ThUiToolBoxDynCommon(layout, True))
        # 對位並 KEY
        widgetList.append(ThUiToolBoxAlignAndKey(layout, True))
        # 時間/ 影格換算（外部工具 UI；函式內 import 避免 rig.ui 注入循環）
        from thRigToolsFiles.thTimeFrameConvertUI import ThUiToolBoxTimeFrameConvert
        widgetList.append(ThUiToolBoxTimeFrameConvert(layout, True))
        # Solver display
        widgetList.append(ThUiToolBoxSolverDisplay(layout, True))
        # 擾亂場
        widgetList.append(ThUiToolBoxFields(layout, False))
        # Dynamics ctrl
        widgetList.append(ThUiToolBoxDynCtrl(layout, False))
        # Dynamics outliner
        widgetList.append(ThUiToolBoxDynamicsOutliner(layout, False))
        # 觸手跟隨、觸手波動（外部工具 UI；函式內 import 避免 rig.ui 注入循環）
        from thRigToolsFiles.thTentacleSpringUI import ThUiToolBoxTentacleSpring
        from thRigToolsFiles.thTentacleWaveUI import ThUiToolBoxTentacleWave
        widgetList.append(ThUiToolBoxTentacleSpring(layout, False))
        widgetList.append(ThUiToolBoxTentacleWave(layout, False))
        # 平滑動畫曲線
        widgetList.append(ThUiToolBoxSmoothAnimCv(layout, False))
        # Smooth IK animation
        widgetList.append(ThUiToolBoxSmoothIkAnim(layout, False))
        # 動作錄製
        widgetList.append(ThUiToolBoxShootAttrAnim(layout, False))
        # ARKIT: Define face shapes
        widgetList.append(ThUiToolBoxArkitCustomFace(layout, False))
        # ARKIT: Live link face
        widgetList.append(ThUiLiveLinkFace(layout, False))
        return widgetList


class ThUiLogoShow(QtWidgets.QDialog):
    """顯示 LOGO 動畫"""

    instanceCls = None

    def __init__(self):
        super().__init__()
        global TH_TOOLS_FILE_PATH
        #
        self.setAttribute(QtCore.Qt.WA_TranslucentBackground, True)
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        #
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(
            ThUiConfig.pxF(2), ThUiConfig.pxF(2),
            ThUiConfig.pxF(2), ThUiConfig.pxF(2))
        layout1.setSpacing(ThUiConfig.pxF(2))
        self.setLayout(layout1)
        #
        movie = QtGui.QMovie(f'{TH_TOOLS_FILE_PATH}/files/icons/logoShow.gif')
        label = QtWidgets.QLabel(self)
        label.setMovie(movie)
        movie.start()
        layout1.addWidget(label)
        #
        QtWidgets.QApplication.processEvents()
        #
        self.timer = QtCore.QTimer(self)
        self.timer.start(2500)
        self.timer.timeout.connect(self.timeDeleteUiF)

    def show(self):
        if __class__.instanceCls:
            __class__.instanceCls.close()
            __class__.instanceCls.deleteLater()
        __class__.instanceCls = self
        #
        super().show()

    def timeDeleteUiF(self):
        self.close()
        self.deleteLater()


class ThUiToolBoxDeleteDvKey(ThUiToolBox):
    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='ui.main.delete_dv_key.delete_driven_key_tool', check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        self.topBotton.addDemoF('')
        parent.addWidget(self)
        # 分割窗口
        self.splitter = ThUiSplitter()
        self.splitter.setOrientation(QtCore.Qt.Horizontal)
        self.layout.addWidget(self.splitter)
        # ctrl attr list
        grpBox = thTrGroupBoxF('ui.main.delete_dv_key.ctrl_attr_list')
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
        self.ctrlAttrList = ThUiListWidget()
        self.ctrlAttrList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.ctrlAttrList.itemSelectionChanged.connect(lambda: self._selectListObjF('obj'))
        self.ctrlAttrList.clicked.connect(lambda: self._selectListObjF('obj'))
        layout1.addWidget(self.ctrlAttrList)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        sizePolicy = QtWidgets.QSizePolicy(
            QtWidgets.QSizePolicy.Minimum,
            QtWidgets.QSizePolicy.Fixed)
        #
        button = ThUiAppPushButton(tr_key='ui.main.delete_dv_key.del')
        button.setSizePolicy(sizePolicy)
        button.clicked.connect(self._delF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.main.delete_dv_key.select_grp')
        button.setSizePolicy(sizePolicy)
        button.clicked.connect(lambda: self._selectListObjF('grp'))
        layout2.addWidget(button)
        # 分割窗口
        self.splitter2_1 = ThUiSplitter()
        self.splitter2_1.setOrientation(QtCore.Qt.Vertical)
        self.splitter.addWidget(self.splitter2_1)
        # objects
        grpBox = thTrGroupBoxF('ui.main.delete_dv_key.objects')
        self.splitter2_1.addWidget(grpBox)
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
        self.objList = ThUiListWidget()
        self.objList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.objList.itemSelectionChanged.connect(lambda: self._selectListObj2F(self.objList))
        self.objList.clicked.connect(lambda: self._selectListObj2F(self.objList))
        layout1.addWidget(self.objList)
        # groups
        grpBox = thTrGroupBoxF('ui.main.delete_dv_key.groups')
        self.splitter2_1.addWidget(grpBox)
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
        self.grpList = ThUiListWidget()
        self.grpList.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
        self.grpList.itemSelectionChanged.connect(lambda: self._selectListObj2F(self.grpList))
        self.grpList.clicked.connect(lambda: self._selectListObj2F(self.grpList))
        layout1.addWidget(self.grpList)
        #
        QtCore.QTimer.singleShot(0, self._initF)

    def _initF(self):
        # 分割窗口比例
        height = self.size().height()
        width = self.size().width()
        self.splitter.setSizes([width * .5, width * .5])
        self.splitter2_1.setSizes([height * .5, height * .5])
        #
        self._inputF()

    def _inputF(self):
        """寫入列表"""
        self.ctrlAttrList.clear()
        #
        drivenKeyData = cmds.ls('drivenKeySystem_data', long=True) or []
        if not drivenKeyData or not cmds.objExists(drivenKeyData[0]):
            return
        #
        self.sysDict = ThDrivenKeySystem.loadSysDataF()
        #
        ctrlAttr = list(self.sysDict.keys())
        ctrlAttr.sort()
        #
        for n in ctrlAttr:
            self.ctrlAttrList.addItem(n)

    def _selectListObjF(self, type):
        """選擇列表物件"""
        # 選擇的列表
        ctrlAttrList = self.ctrlAttrList.selectedItems()
        ctrlAttr = ctrlAttrList[0].text()
        # 資料寫入 list2
        self.objList.clear()
        for n in self.sysDict[ctrlAttr]['obj']:
            self.objList.addItem(n)
        # 資料寫入 list2 grp
        self.grpList.clear()
        for n in self.sysDict[ctrlAttr]['grp']:
            self.grpList.addItem(n)
        # 選擇到 grp
        objList = []
        for n in ctrlAttrList:
            objList.extend(self.sysDict[n.text()][type])
        cmds.select(objList, r=True)

    def _selectListObj2F(self, ui):
        """選擇列表物件"""
        # 選擇的列表
        items = ui.selectedItems()
        sels = [i.text() for i in items]
        cmds.select(sels, r=True)

    @thDoUndoF
    @thGetSysMessageF
    def _delF(self):
        """刪除指定物件"""
        # 選擇的列表
        items = self.ctrlAttrList.selectedItems()
        selList = [i.text() for i in items]
        objList = cmds.ls(sl=True)
        #
        dks = ThDrivenKeySystem()
        if objList:
            dks.deleteF(selList, objList)
        else:
            dks.deleteF(selList)
        # 刷新列表
        self._inputF()



