# -*- coding:utf-8 -*-
"""主視窗外殼 ThUiMain（原 rig.py「GUI (選擇性)」段開頭）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
"""
from .._boot import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403
from .widgets import *  # noqa: F401,F403  # 基底類別 ThUiModifyClassData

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
        ThUiConfig.applyThemeF(self)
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
        self.layout.invalidate()
        self.layout.activate()
        self.updateGeometry()
        if ThUiConfig.pxSize > 1:
            self._fitWidthF()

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
        # 工具列
        btnWidgetDict = {}
        modeFuncList = [self.commonModeF, self.skinModeF, self.ctrlModeF, self.dynamicModeF]
        for _i, (_modeId, _modeKey) in enumerate(modeButtonDefs):
            widgetLisat = modeFuncList[_i](layout1)
            btnWidgetDict[_modeId] = [modeButtonList[_i], widgetLisat]
        # 創建模組切換功能
        for _btn in modeButtonList:
            _btn.clicked.connect(partial(self.switchModeF, _btn, btnWidgetDict))
        # 創建一鍵收合
        allWidgetData = {_: _.check for _ in btnWidgetDict.values() for _ in _[1]}
        foldButtonDef.clicked.connect(partial(self.setFoldButtonDefF, allWidgetData))
        foldButtonDef.clicked.connect(partial(self.setFoldButtonDefChF, btnWidgetDict['common'][1][1]))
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
        """關閉控件"""
        for _w, _is in data.items():
            _w.switchWidgetF(_is)

    def switchModeF(self, button, data):
        """功能模組切換"""
        for _bn, _btnWids in data.items():
            if _btnWids[0] is button:
                _btnWids[0].setProperty('check', True)
                _btnWids[0].setStyle(_btnWids[0].style())
                for _w in _btnWids[1]:
                    _w.show()
            else:
                _btnWids[0].setProperty('check', False)
                _btnWids[0].setStyle(_btnWids[0].style())
                for _w in _btnWids[1]:
                    _w.hide()

    def closeEvent(self):
        # 中斷 iPhone 連線
        if ThLiveLinkFace.isApp:
            ThLiveLinkFace.endF()
        super().closeEvent()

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
        if ThUiConfig.pxSize <= 1:
            return
        buttons = self.findChildren(QtWidgets.QPushButton)
        if not buttons:
            return
        width = max(button.sizeHint().width() for button in buttons)
        width += ThUiConfig.pxF(60)  # 捲軸＋版面內距
        screen = QtWidgets.QApplication.primaryScreen()
        if screen is not None:
            width = min(width, screen.availableGeometry().width() - ThUiConfig.pxF(40))
        if width > self.minimumWidth():
            self.setMinimumWidth(width)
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
        buttons = content.findChildren(QtWidgets.QPushButton)
        maxHint = max([button.sizeHint().width() for button in buttons] or [0])
        target = max(ThUiConfig.pxF(200), maxHint + ThUiConfig.pxF(16))
        target = min(target, max(ThUiConfig.pxF(200), width - ThUiConfig.pxF(8)))
        content.setMinimumWidth(target)
        # 內容 + 垂直捲軸 + 邊框；這個值仍要小於視窗寬，否則會多出水平捲軸。
        area.setMinimumWidth(min(width, target + ThUiConfig.pxF(15) + ThUiConfig.pxF(8)))
        for button in buttons:
            hint = button.sizeHint().width()
            if hint > button.minimumWidth():
                button.setMinimumWidth(hint)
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

    def floatingChanged(self, isFloating):
        super().floatingChanged(isFloating)

    def commonModeF(self, layout):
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
        # XGen guide 校正（外部工具 UI；與髮片轉曲線／CV 點平滑同屬 XGen guide 流程）
        from thRigToolsFiles.thXGenGuideFixUI import ThUiToolBoxXGenGuideFix
        widgetList.append(ThUiToolBoxXGenGuideFix(layout, False))
        # 隨機工具集
        widgetList.append(ThUiToolBoxRand(layout, False))
        # 物件等距對齊
        widgetList.append(ThUiObjAverager(layout, False))
        # Texture path switcher
        widgetList.append(ThUiToolBoxTexturePathSwitcher(layout, False))
        return widgetList

    def skinModeF(self, layout):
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
        widgetList = []
        # 動畫工具集
        widgetList.append(ThUiToolBoxDynCommon(layout, True))
        # 對位並 KEY
        widgetList.append(ThUiToolBoxAlignAndKey(layout, True))
        # 時間/ 影格換算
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


class ThUiTimeRangeBox(QtWidgets.QWidget):
    """時間範圍"""

    def __init__(self):
        super().__init__()
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        self.stratTime = ThUiSpinBox(value_=1)
        layout1.addWidget(self.stratTime)
        #
        self.endTime = ThUiSpinBox(value_=24)
        layout1.addWidget(self.endTime)
        #
        line = ThUiSeparationLine('V')
        layout1.addWidget(line)
        #
        self.inputButton = ThUiAppPushButton('<')
        self.inputButton.setObjectName('sizeBtn_20')
        self.inputButton.clicked.connect(self.setDataF)
        layout1.addWidget(self.inputButton)

    def setDataF(self):
        start = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        self.stratTime.setValue(start)
        self.endTime.setValue(end)

    def getDataF(self):
        start = self.stratTime.value()
        end = self.endTime.value()
        return [start, end]


class ThUiCreateFaceCtrlData(ThUiModifyClassData):
    def __init__(self, parent=None, check=False):
        super().__init__(
            parent=parent, check=check, inCls=ThCreateFaceCtrlData, outCls=ThCreateFaceCtrl,
            clsAttr='data', label='edit face data', helpText=None)


class ThUiCtrlStyleListData:

    @classmethod
    def getCtrlStyleListF(cls):
        # 換行不留空行，需要時在空行前加 #
        # 改為函數後，當 ComboBox 呼叫此函數時，翻譯器早已安裝好了
        return [
            ['ui.main.ctrl_style_list_data.circle', 'circle'],
            ['ui.main.ctrl_style_list_data.ball', 'ball'],
            ['ui.main.ctrl_style_list_data.square', 'square'],
            ['ui.main.ctrl_style_list_data.cube', 'cube'],
            ['ui.main.ctrl_style_list_data.triangle', 'triangle'],
            ['ui.main.ctrl_style_list_data.hexagon', 'hexagon'],
            ['ui.main.ctrl_style_list_data.handle', 'handles'],
            ['ui.main.ctrl_style_list_data.cross', 'x'],
            ['ui.main.ctrl_style_list_data.rhombus', 'cones'],
            ['ui.main.ctrl_style_list_data.directionality_four_directions_arrows', 'arrow'],
            ['ui.main.ctrl_style_list_data.directivity_quad_triangular', 'angle1'],
            ['ui.main.ctrl_style_list_data.directivity_four_directions_trapezoid', 'angle2'],
            ['ui.main.ctrl_style_list_data.directivity_four_directions_square', 'angle3'],
            ['locator', 'locator'],
            ['joint', 'joint']]


class ThUiLineBox(QtWidgets.QWidget):
    """物件部件"""

    def __init__(self, ifShowHideButton=True, ifEnabled=False, ifShowSelectButton=True):
        super().__init__()
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        self.dataList = []
        self.lineEdit = QtWidgets.QLineEdit()
        self.lineEdit.setEnabled(ifEnabled)
        layout1.addWidget(self.lineEdit)
        #
        if ifShowHideButton:
            line = ThUiSeparationLine('V')
            layout1.addWidget(line)
            #
            button = ThUiAppPushButton('H')
            button.setObjectName('sizeBtn_20')
            button.clicked.connect(self.hideObjectF)
            layout1.addWidget(button)
            button = ThUiAppPushButton('S')
            button.setObjectName('sizeBtn_20')
            button.clicked.connect(self.showObjectF)
            layout1.addWidget(button)
        #
        if ifShowSelectButton:
            line = ThUiSeparationLine('V')
            layout1.addWidget(line)
            #
            button = ThUiAppPushButton(tr_key='ui.main.line_box.sel')
            button.setObjectName('sizeBtn_20')
            button.clicked.connect(self.selectF)
            layout1.addWidget(button)
        #
        line = ThUiSeparationLine('V')
        layout1.addWidget(line)
        #
        self.inputButton = ThUiAppPushButton('<')
        self.inputButton.setObjectName('sizeBtn_20')
        self.inputButton.clicked.connect(lambda: self.setDataF())
        layout1.addWidget(self.inputButton)

    def setDataF(self, data=None):
        if data is None:
            selectList = cmds.ls(sl=True, fl=True)
            data = selectList[0] if selectList else ''
        if '|' in data:
            result = QtWidgets.QMessageBox.question(
                self, 'Check',
                tr('ui.main.line_box.the_selected_object_contains_a_duplicate_name_do'),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
            if result == QtWidgets.QMessageBox.Yes:
                trdnCls = ThRemoveDuplicateNames([data])
                trdnCls.doRenameF()
                data = trdnCls.newObjs[0]
            else:
                self.lineEdit.setText('')
                return
        self.lineEdit.setText(data)

    def getDataF(self):
        return self.lineEdit.text()

    def selectF(self):
        cmds.select(self.lineEdit.text(), r=True)

    def showObjectF(self):
        cmds.showHidden(self.lineEdit.text())

    def hideObjectF(self):
        cmds.hide(self.lineEdit.text())


class ThUiLineBoxList(ThUiLineBox):
    """列表部件"""

    def __init__(
        self, ifShowHideButton=True, ifEnabled=False, ifShowSelectButton=True, flatten=False):
        super().__init__(
            ifShowHideButton, ifEnabled, ifShowSelectButton)
        self.flatten = flatten
        self.inputButton.setText('<<')

    @thDoUndoF
    def setDataF(self, data=None):
        appLs = {True: 'cmds.ls(sl=True, fl=True)', False: 'cmds.ls(sl=True)'}
        dataList = eval(appLs[self.flatten]) if data is None else data
        isRename = False
        for n in dataList:
            # 判斷重複名稱
            if '|' in n:
                isRename = True
                break
        # 重命名重複名稱
        if isRename:
            result = QtWidgets.QMessageBox.question(
                self, 'Check',
                tr('ui.main.line_box_list.the_selected_object_contains_a_duplicate_name_do'),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
            if result == QtWidgets.QMessageBox.Yes:
                trdnCls = ThRemoveDuplicateNames(dataList)
                trdnCls.doRenameF()
                dataList = trdnCls.newObjs
            else:
                cmds.select(dataList, r=True)
                self.lineEdit.setText('')
                return
        # 設定 UI
        self.dataList = dataList
        self.lineEdit.setText(str(len(dataList)))

    def getDataF(self):
        return self.dataList

    def selectF(self):
        doList = []
        errorList = []
        for n in self.dataList:
            if cmds.objExists(n):
                doList.append(n)
            else:
                errorList.append(n)
        cmds.select(doList, r=True)
        if errorList:
            cmds.warning(tr('ui.main.line_box_list.not_found_format', p0=errorList))

    def showObjectF(self):
        cmds.showHidden(self.dataList)

    def hideObjectF(self):
        cmds.hide(self.dataList)


class ThUiLineBoxAttr(ThUiLineBox):
    """屬性"""

    def __init__(self, ifEnabled=True):
        super().__init__(
            ifShowHideButton=False, ifEnabled=ifEnabled, ifShowSelectButton=False)
        self.inputButton.setText(':')

    def setDataF(self, data=None):
        if data is None:
            attrs = thGetMainChannelBoxF()
            data = attrs[0] if attrs else ''
        self.lineEdit.setText(data)


class ThUiLineBoxAttrList(ThUiLineBox):
    """屬性列表"""

    def __init__(self, ifEnabled=True):
        super().__init__(
            ifShowHideButton=False, ifEnabled=ifEnabled, ifShowSelectButton=False)
        self.inputButton.setText('::')

    def setDataF(self, data=None):
        if data is None:
            attrs = thGetMainChannelBoxF()
            data = attrs if attrs else []
        self.lineEdit.setText(', '.join(data) if data else '')

    def getDataF(self):
        text = self.lineEdit.text()
        return text.split(', ') if text else []


class ThUiLineBoxObjAttr(ThUiLineBox):
    """控制器與屬性"""

    def __init__(self, ifEnabled=False):
        super().__init__(
            ifShowHideButton=False, ifEnabled=ifEnabled)
        self.inputButton.setText('<:')

    def setDataF(self, data=None):
        if data:
            self.data = data
        else:
            selectList = cmds.ls(sl=True)
            if selectList:
                if '|' in selectList[0]:
                    result = QtWidgets.QMessageBox.question(
                        self, 'Check',
                        tr('ui.main.line_box_obj_attr.the_selected_object_contains_a_duplicate_name_do'),
                        QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No, QtWidgets.QMessageBox.No)
                    if result == QtWidgets.QMessageBox.Yes:
                        trdnCls = ThRemoveDuplicateNames([selectList[0]])
                        trdnCls.doRenameF()
                        obj = trdnCls.newObjs[0]
                    else:
                        cmds.select(selectList, r=True)
                        self.lineEdit.setText('')
                        return
                else:
                    obj = selectList[0]
            else:
                self.lineEdit.setText('')
                return
            #
            attrs = thGetMainChannelBoxF()
            if attrs:
                self.data = f'{obj}.{attrs[0]}'
            else:
                self.data = ''
        self.lineEdit.setText(self.data)

    def selectF(self):
        if self.data:
            cmds.select(self.data.split('.')[0], r=True)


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



