# -*- coding:utf-8 -*-
"""GUI 通用性元件（原 rig.py「GUI (通用性)」段，ThUiProgressBar 另行放置）

原 rig.py 的 GUI 段原封搬入，未改任何一行。
本檔不含 ThUiProgressBar，它引用 ThUiMain，獨立放在 progress.py。
"""
from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from ..core import *  # noqa: F401,F403

# ————————————————————————————————————————————————————————————————————————————————
# GUI (通用性)

class ThUiTreeWidget(QtWidgets.QTreeWidget):
    """
    GUI TreeWidget 類別。
    """

    def __init__(self):
        super().__init__()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        vBar = self.verticalScrollBar()
        if vBar and vBar.maximum() > 0:
            step = vBar.singleStep() * 3
            if delta > 0:
                vBar.setValue(vBar.value() - step)
            elif delta < 0:
                vBar.setValue(vBar.value() + step)
        # 阻止滾動事件傳遞給父級 (Scroll Propagation)
        event.accept()


class ThUiPlainTextEdit(QtWidgets.QPlainTextEdit):
    """
    GUI PlainTextEdit 類別。
    """

    def __init__(self):
        super().__init__()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        vBar = self.verticalScrollBar()
        if vBar and vBar.maximum() > 0:
            step = vBar.singleStep() * 3
            if delta > 0:
                vBar.setValue(vBar.value() - step)
            elif delta < 0:
                vBar.setValue(vBar.value() + step)
        # 阻止滾動事件傳遞給父級 (Scroll Propagation)
        event.accept()


class ThUiSplitter(QtWidgets.QSplitter):
    def __init__(self, setHandleWidth=3):
        super().__init__()
        self.setHandleWidth(ThUiConfig.pxF(setHandleWidth))


class ThUiFlowLayout(QtWidgets.QLayout):
    """自動縮排的 layout"""

    def __init__(self, parent=None, margin=0, spacing=-1):
        super().__init__(parent)
        self._items = []
        self.setSpacing(spacing)
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self):
        return QtCore.Qt.Orientations(QtCore.Qt.Orientation(0))

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._doLayout(QtCore.QRect(0, 0, width, 0), True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._doLayout(rect, False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QtCore.QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        size += QtCore.QSize(2 * self.contentsMargins().top(), 2 * self.contentsMargins().top())
        return size

    def _doLayout(self, rect, testOnly):
        x = rect.x()
        y = rect.y()
        lineHeight = 0
        #
        for item in self._items:
            spaceX = self.spacing()
            spaceY = self.spacing()
            nextX = x + item.sizeHint().width() + spaceX
            if nextX - spaceX > rect.right() and lineHeight > 0:
                x = rect.x()
                y = y + lineHeight + spaceY
                nextX = x + item.sizeHint().width() + spaceX
                lineHeight = 0
            if not testOnly:
                item.setGeometry(QtCore.QRect(QtCore.QPoint(x, y), item.sizeHint()))
            x = nextX
            lineHeight = max(lineHeight, item.sizeHint().height())
        return y + lineHeight - rect.y()


class ThUiSelectFolders(QtWidgets.QFileDialog):
    """應用開檔，可選擇複數資料夾"""

    def __init__(self, parent=None, title=None, startDir="C:/"):
        super().__init__(parent, tr('ui.widgets.select_folder') if title is None else title)
        #
        self.setParent(None)  # 防止繼承 QSS
        #
        self.setFileMode(QtWidgets.QFileDialog.Directory)
        self.setOption(QtWidgets.QFileDialog.ShowDirsOnly, True)
        self.setOption(QtWidgets.QFileDialog.DontUseNativeDialog, True)
        self.setStyleSheet("")
        # 處理路徑，安全設定起始目錄
        startDir = self.normalizePathF(startDir)
        if startDir.startswith("\\\\"):
            try:
                url = QtCore.QUrl.fromLocalFile(startDir)
                self.setDirectoryUrl(url)
            except Exception as e:
                print(f"{tr('ui.widgets.message.failed_to_set_network_path')}{e}")
        else:
            if os.path.exists(startDir):
                self.setDirectory(startDir)
            else:
                print(f"{tr('ui.widgets.message.warning_start_path_does_not_exist')}{startDir}")
        # 防止拖拽錯誤
        view = self.findChild(QtWidgets.QListView)
        if view:
            view.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
            view.setDragEnabled(False)
            view.setAcceptDrops(False)
            view.setDragDropMode(QtWidgets.QAbstractItemView.NoDragDrop)
            view.setStyleSheet("")
        #
        treeView = self.findChild(QtWidgets.QTreeView)
        if treeView:
            treeView.setSelectionMode(QtWidgets.QAbstractItemView.ExtendedSelection)
            treeView.setDragEnabled(False)
            treeView.setAcceptDrops(False)
            treeView.setDragDropMode(QtWidgets.QAbstractItemView.NoDragDrop)
            treeView.setStyleSheet("")

    def selectFoldersF(self):
        if self.exec_():
            folderPaths = self.selectedFiles()
            folderPaths = [x.replace('/', '\\') for x in folderPaths]
            return folderPaths
        else:
            return []

    def normalizePathF(self, path):
        """
        清理路徑，去除多餘的斜線，避免錯誤
        """
        if not path:
            return ""
        path = path.rstrip("\\/")
        return path


class ThUiScrollAreaWithAnimation(QtWidgets.QScrollArea):
    """滾動條，支援右鍵拖拉 (pyside2與6通用版本)"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setCursor(QtCore.Qt.ArrowCursor)
        self.isRightDragging = False
        self.lastPos = QtCore.QPoint()
        self.lastDelta = QtCore.QPoint()
        # 安裝 event filter 到 viewport
        self.viewport().installEventFilter(self)
        # 遞迴安裝 event filter 到所有子控件
        QtCore.QTimer.singleShot(0, self._installEventFiltersF)

    def _installEventFiltersF(self):
        def recursiveInstallF(widget):
            widget.installEventFilter(self)
            for child in widget.findChildren(QtWidgets.QWidget):
                recursiveInstallF(child)
        #
        if self.widget():
            recursiveInstallF(self.widget())

    def eventFilter(self, obj, event):
        # 特定控件不攔截左鍵行為
        if isinstance(obj, (QtWidgets.QLineEdit, QtWidgets.QSpinBox, QtWidgets.QDoubleSpinBox)):
            if event.type() in [QtCore.QEvent.MouseButtonPress, QtCore.QEvent.MouseButtonRelease]:
                if event.button() != QtCore.Qt.RightButton:
                    return False
        # 右鍵按下開始拖動
        if event.type() == QtCore.QEvent.MouseButtonPress and event.button() == QtCore.Qt.RightButton:
            self.isRightDragging = True
            # 兼容 PySide6 (globalPosition) 與 PySide2 (globalPos) 的寫法
            if hasattr(event, "globalPosition"):
                globalMousePos = event.globalPosition().toPoint()
            else:
                globalMousePos = event.globalPos()
            #
            self.lastPos = self.viewport().mapFromGlobal(globalMousePos)
            self.setCursor(QtCore.Qt.ClosedHandCursor)
            self.viewport().grabMouse()
            return True
        # 拖動中
        elif event.type() == QtCore.QEvent.MouseMove and self.isRightDragging:
            # 兼容 PySide6 (globalPosition) 與 PySide2 (globalPos) 的寫法
            if hasattr(event, "globalPosition"):
                globalMousePos = event.globalPosition().toPoint()
            else:
                globalMousePos = event.globalPos()
            #
            currentPos = self.viewport().mapFromGlobal(globalMousePos)
            delta = currentPos - self.lastPos
            self.lastPos = currentPos
            self.lastDelta = delta
            dragFactor = 3.0
            hScroll = self.horizontalScrollBar()
            vScroll = self.verticalScrollBar()
            hScroll.setValue(hScroll.value() - delta.x() * dragFactor)
            vScroll.setValue(vScroll.value() - delta.y() * dragFactor)
            return True
        # 放開右鍵，停止拖動
        elif event.type() == QtCore.QEvent.MouseButtonRelease and event.button() == QtCore.Qt.RightButton:
            self.isRightDragging = False
            self.setCursor(QtCore.Qt.ArrowCursor)
            self.viewport().grabMouse() if hasattr(self.viewport(), "grabMouse") else None
            self.viewport().releaseMouse()
            return True
        # 動態安裝新加入的子 widget 的 event filter
        if event.type() == QtCore.QEvent.ChildAdded:
            child = event.child()
            if isinstance(child, QtWidgets.QWidget):
                child.installEventFilter(self)
        #
        return QtWidgets.QScrollArea.eventFilter(self, obj, event)

    def wheelEvent(self, event):
        scrollBar = self.verticalScrollBar()
        delta = event.angleDelta().y()
        if delta == 0:
            return
        scrollStep = 200
        duration = 200
        easing = QtCore.QEasingCurve.OutQuad
        currentValue = scrollBar.value()
        targetValue = currentValue - (delta / 120) * scrollStep
        targetValue = max(scrollBar.minimum(), min(scrollBar.maximum(), targetValue))
        if hasattr(self, "wheelAnim") and self.wheelAnim.state() == QtCore.QAbstractAnimation.Running:
            self.wheelAnim.stop()
        self.wheelAnim = QtCore.QPropertyAnimation(scrollBar, b"value")
        self.wheelAnim.setDuration(duration)
        self.wheelAnim.setEasingCurve(easing)
        self.wheelAnim.setStartValue(currentValue)
        self.wheelAnim.setEndValue(targetValue)
        self.wheelAnim.start()
        # 阻止滾動事件傳遞給父級 (Scroll Propagation)
        event.accept()


class ThUiFormLayout(QtWidgets.QFormLayout):
    """
    QtWidgets.QFormLayout.LabelRole
    QtWidgets.QFormLayout.FieldRole
    QtWidgets.QFormLayout.SpanningRole
    """

    def __init__(self, *, spacing=None, margins=None):
        super().__init__()
        self.setLabelAlignment(
            QtCore.Qt.AlignRight | QtCore.Qt.AlignTrailing | QtCore.Qt.AlignVCenter)
        self.setFieldGrowthPolicy(QtWidgets.QFormLayout.AllNonFixedFieldsGrow)
        if spacing is not None:
            self.setSpacing(ThUiConfig.pxF(spacing))
        if margins is not None:
            margin = ThUiConfig.pxF(margins)
            self.setContentsMargins(margin, margin, margin, margin)

    def setFieldF(self, row, label, field):
        """在指定列放翻譯標籤及單一控件或組合佈局。"""
        self.setWidget(row, QtWidgets.QFormLayout.LabelRole, label)
        if isinstance(field, QtWidgets.QLayout):
            self.setLayout(row, QtWidgets.QFormLayout.FieldRole, field)
        else:
            self.setWidget(row, QtWidgets.QFormLayout.FieldRole, field)


class ThUiLabelAnnotation(QtWidgets.QLabel):
    """註釋"""

    def __init__(self, *args, tr_key=None, **kwargs):
        if tr_key is not None and not args:
            super().__init__(**kwargs)
        else:
            super().__init__(*args, **kwargs)
        self.setObjectName('annotation')
        self.setWordWrap(True)
        if tr_key is not None:
            bindText(self, tr_key, 'text')

    def fitHeightF(self):
        """依目前空間重算換行高度，重排前的零尺寸可稍後再量。"""
        width = self.width()
        if width > 0:
            height = self.heightForWidth(width)
            if height > 0 and self.minimumHeight() != height:
                self.setMinimumHeight(height)


class ThUiFieldLabel(QtWidgets.QLabel):
    """屬性列標籤（表單標籤的統一版型）。

    慣例與 ``ThUiFormLayout`` 的表單標籤一致：**右對齊、結尾一個冒號、欄寬固定**。
    手排的列（QLabel＋QHBoxLayout，例如滑桿列）用它，才會跟其他工具的表單列
    對得起來；新工具不要再自己 ``QtWidgets.QLabel(...)`` ＋ ``setMinimumWidth``。

    整批改版型時只動下面兩個類別屬性：
    * ``alignment``：右對齊（跟表單標籤一致）或左對齊。
    * ``colon``：是否自動補冒號；已經有半形 ``:`` 或全形 ``：`` 的字串不會重複補。

    ``width`` 預設吃 ``ThUiConfig.fieldLabelWidth``，傳 0 表示不設最小寬度。
    """

    alignment = QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter
    colon = True

    def __init__(self, text='', width=None, colon=None, parent=None, tr_key=None):
        super().__init__('', parent)
        self._colon = type(self).colon if colon is None else bool(colon)
        self.setObjectName('fieldLabel')
        self.setAlignment(type(self).alignment)
        self.setFieldWidthF(width)
        if tr_key is not None:
            bindText(self, tr_key, 'text')
        elif text:
            super().setText(self._colonTextF(text))

    def setFieldWidthF(self, width=None):
        if width is None:
            width = ThUiConfig.fieldLabelWidth
        if width > 0:
            self.setMinimumWidth(int(width * ThUiConfig.pxSize))

    @staticmethod
    def alignColumnsF(labels):
        """用目前字型量測一組欄位標籤，包含呼叫端提供的隱藏列。"""
        labels = tuple(labels)
        width = ThUiConfig.pxF(ThUiConfig.fieldLabelWidth)
        for label in labels:
            metrics = label.fontMetrics()
            advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
            width = max(width, advance(label.text()))
        width += ThUiConfig.pxF(3)  # fieldLabel 的 QSS padding-right
        for label in labels:
            label.setFixedWidth(width)

    def setText(self, text):
        # 走 QLabel 的 setText，但保證結尾有冒號（動態改文字時也不會掉）
        super().setText(self._colonTextF(text))

    def _colonTextF(self, text):
        if not getattr(self, '_colon', False) or not text:
            return text
        if text.rstrip().endswith((':', '\uff1a')):
            return text
        return text + ':'


class ThCheckButton(QtWidgets.QPushButton):
    """可切換顏色顯示的按鈕"""

    toggled = QtCore.Signal(bool)

    def __init__(self, text='', parent=None):
        super().__init__(text, parent)
        self._checked = False
        self.setObjectName("modeButton")
        self.setProperty("check", "false")
        self.clicked.connect(self._onClickedF)

    def _onClickedF(self):
        self.setCheckedF(not self._checked)

    def setCheckedF(self, value):
        value = bool(value)
        if self._checked == value:
            return  # 防止 signal loop
        self._checked = value
        self.setProperty("check", "true" if value else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.toggled.emit(value)

    def checkedF(self):
        return self._checked


class ThUiPushButton(QtWidgets.QPushButton):
    """普通按鈕"""

    def __init__(self, *args, tr_key=None, **kwargs):
        if tr_key is not None and not args and 'text' not in kwargs:
            super().__init__(**kwargs)
        else:
            super().__init__(*args, **kwargs)
        self.setObjectName('appBtn')
        self.setSizePolicy(
            QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum))
        if tr_key is not None:
            bindText(self, tr_key, 'text')


class ThUiAppPushButton(QtWidgets.QPushButton):
    """按下有顏色漸變按鈕"""

    #: 這顆按鈕的樣式是「每個 widget 自己 setStyleSheet」，優先權比視窗的全域 QSS
    #: 高，全域寫的 ``QPushButton:disabled`` 蓋不到它；所以停用的灰色要在這裡也寫
    #: 一份，不然 setEnabled(False) 之後看起來還能按。
    DISABLED_QSS = """
QPushButton:disabled {
    background: rgb(70,70,70);
    color: rgb(120,120,120);
}
QPushButton:disabled:hover {
    background: rgb(70,70,70);
    color: rgb(120,120,120);
}
"""

    def __init__(self, text='', tr_key=None):
        super().__init__('' if tr_key is not None else text)
        self.setObjectName('appBtn')
        self.setSizePolicy(
            QtWidgets.QSizePolicy(QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Minimum))
        #
        self.pRgb = [180, 80, 80]
        self.hpRgb = [80, 125, 135]
        self.defaultColor = QtGui.QColor(95, 95, 95)
        self.pressedColor = QtGui.QColor(*self.pRgb)
        self.duration = 1000  # in milliseconds
        self.durationAnim = 0
        #
        self.setStyleSheet(self.generateQss(self.defaultColor))
        #
        self.clicked.connect(self.animateReset)
        if tr_key is not None:
            bindText(self, tr_key, 'text')

    def generateQss(self, bgColor):
        # 將顏色組成 qss 字串
        r, g, b = bgColor.red(), bgColor.green(), bgColor.blue()
        hr = self.hpRgb[0] - ((self.hpRgb[0] - self.pRgb[0]) * self.durationAnim)
        hg = self.hpRgb[1] - ((self.hpRgb[1] - self.pRgb[1]) * self.durationAnim)
        hb = self.hpRgb[2] - ((self.hpRgb[2] - self.pRgb[2]) * self.durationAnim)
        return """
QPushButton {{
    background: rgb({r},{g},{b});
    border-radius: {radius}px;
    padding: {padding}px;
}}
QPushButton:hover {{
    color: rgb(222,222,222);
    background: rgb({hr},{hg},{hb});
}}
        """.format(
            r=r, g=g, b=b,
            hr=hr, hg=hg, hb=hb,
            radius=4 * ThUiConfig.pxSize,
            padding=3 * ThUiConfig.pxSize,
            border=1 * ThUiConfig.pxSize) + self.DISABLED_QSS

    def animateReset(self):
        self.startTime = QtCore.QTime.currentTime()
        self.animation = QtCore.QVariantAnimation(
            startValue=self.pressedColor,
            endValue=self.defaultColor,
            duration=self.duration
        )
        self.animation.valueChanged.connect(self.updateBackground)
        self.animation.start()

    def updateBackground(self, color):
        self.setStyleSheet(self.generateQss(color))
        elapsed = self.startTime.msecsTo(QtCore.QTime.currentTime())
        self.durationAnim = max(0, (self.duration - elapsed) / 1000.0)


class ThUiFrameGrp(QtWidgets.QFrame):
    """框架"""

    def __init__(self):
        super().__init__()
        self.setObjectName('frameGrp')
        self.setFrameShape(QtWidgets.QFrame.Box)
        self.setFrameShadow(QtWidgets.QFrame.Plain)





class ThUiSeparationLine(QtWidgets.QFrame):
    """分隔線"""

    def __init__(self, mode, lineWidth=1, midLineWidth=0):
        super().__init__()
        self.setObjectName('spLine')
        modeDict = {'V': QtWidgets.QFrame.VLine, 'H': QtWidgets.QFrame.HLine}
        # 定義方向
        self.setFrameShape(modeDict[mode])
        self.setFrameShadow(QtWidgets.QFrame.Plain)
        # 定義樣式
        self.setLineWidth(lineWidth)
        self.setMidLineWidth(midLineWidth)
        # 設定 color
        pal = self.palette()
        pal.setColor(QtGui.QPalette.Base, QtGui.QColor(100, 100, 100))
        self.setPalette(pal)


# ————————————————————————————————————————————————————————————————————————————————
# 面板版型 builder：只封裝 toolboxes 裡最固定的幾種形狀，不做額外抽象。

def thUiSectionF(parent, title=None, layoutCls=QtWidgets.QVBoxLayout,
                 spacing=2, margins=4, title_key=None):
    """建立標題 group box（title=None 時用 ThUiFrameGrp）並掛進 parent。

    ``title_key`` 有值時建立 QGroupBox 並用 bindText 綁 title；舊的 title
    參數仍保留給未傳 key 的呼叫端。內距與間距沿用面板既有數值，回傳
    (grpBox, layout)。
    """
    if title_key is not None:
        grpBox = QtWidgets.QGroupBox()
        bindText(grpBox, title_key, 'title')
    else:
        grpBox = ThUiFrameGrp() if title is None else QtWidgets.QGroupBox(title)
    parent.addWidget(grpBox)
    layout = layoutCls()
    margin = margins * ThUiConfig.pxSize
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(spacing * ThUiConfig.pxSize)
    grpBox.setLayout(layout)
    return grpBox, layout


def thUiRowF(parent=None, spacing=2, margins=0):
    """建立水平列。可掛入控件、既有 layout，或交給表單欄位。"""
    layout = QtWidgets.QHBoxLayout()
    margin = margins * ThUiConfig.pxSize
    layout.setContentsMargins(margin, margin, margin, margin)
    layout.setSpacing(spacing * ThUiConfig.pxSize)
    if isinstance(parent, QtWidgets.QWidget):
        parent.setLayout(layout)
    elif parent is not None:
        parent.addLayout(layout)
    return layout


def thUiButtonF(parent, text=None, slot=None, stretch=None, key=None, **params):
    """建立 ThUiAppPushButton、接 slot、掛進 parent；回傳按鈕本體。

    ``key`` 有值時建立語意 key 綁定（可帶 named placeholder params）。
    """
    if key is not None:
        button = ThUiAppPushButton('')
        bindText(button, key, 'text', **params)
    else:
        button = ThUiAppPushButton(text or '')
    if slot is not None:
        button.clicked.connect(slot)
    if stretch is None:
        parent.addWidget(button)
    else:
        parent.addWidget(button, stretch)
    return button


def thUiButtonRowF(parent, specs):
    """一行按鈕：specs 為 (key, slot[, stretch]) 序列；回傳 (layout, buttons)。"""
    layout = thUiRowF(parent)
    buttons = []
    for spec in specs:
        key = spec[0]
        slot = spec[1] if len(spec) > 1 else None
        stretch = spec[2] if len(spec) > 2 else None
        buttons.append(thUiButtonF(layout, key=key, slot=slot, stretch=stretch))
    return layout, buttons


class ThUiFontComboBox(QtWidgets.QFontComboBox):
    """字形選擇下拉式選單"""

    def __init__(self):
        super().__init__()

    def wheelEvent(self, event):
        event.ignore()


class ThUiListWidget(QtWidgets.QListWidget):
    """列表部件"""

    def __init__(self, isEditable=False):
        super().__init__()
        self.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding,
            QtWidgets.QSizePolicy.Expanding)
        if isEditable:
            self.itemDoubleClicked.connect(self.onItemDoubleClicked)

    def onItemDoubleClicked(self, item):
        item.setFlags(item.flags() | QtCore.Qt.ItemIsEditable)
        self.editItem(item)

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        vBar = self.verticalScrollBar()
        if vBar and vBar.maximum() > 0:
            step = vBar.singleStep() * 3
            if delta > 0:
                vBar.setValue(vBar.value() - step)
            elif delta < 0:
                vBar.setValue(vBar.value() + step)
        # 阻止滾動事件傳遞給父級 (Scroll Propagation)
        event.accept()

    def setHeightFromSliderF(self, value):
        """清單高度滑桿：值是 UI Size 1 的 px，實際高度＝值 × pxSize。"""
        self.setFixedHeight(ThUiConfig.pxF(value))

    def setMinimumHeightFromSliderF(self, value):
        """同上，但保留 Qt 依內容長高的空間（存檔列表用）。"""
        self.setMinimumHeight(ThUiConfig.pxF(value))


class ThUiDoubleSpinBox(QtWidgets.QDoubleSpinBox):
    """Float Box"""

    def __init__(self, value_=None, min_=-999999, max_=999999, ecimals=2):
        super().__init__()
        self.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.setRange(min_, max_)
        self.setDecimals(ecimals)
        if value_:
            self.setValue(value_)

    def wheelEvent(self, event):
        event.ignore()


class ThUiSpinBox(QtWidgets.QSpinBox):
    """Int Box"""

    def __init__(self, value_=None, min_=-999999, max_=999999):
        super().__init__()
        self.setButtonSymbols(QtWidgets.QAbstractSpinBox.NoButtons)
        self.setRange(min_, max_)
        if value_:
            self.setValue(value_)

    def wheelEvent(self, event):
        event.ignore()


class ThUiComboBox(QtWidgets.QComboBox):
    """菜單欄"""

    def __init__(self, maxVisibleItems=30):
        super().__init__()
        self.setMaxVisibleItems(maxVisibleItems)
        self.setView(QtWidgets.QListView())
        self.setObjectName('thQComboBox')

    def setInputMaxWidthF(self, padding=40):
        self._popupPadding = padding
        fontMetrics = QtGui.QFontMetrics(self.font())
        maxTextWidth = 0
        for i in range(self.count()):
            width = fontMetrics.horizontalAdvance(self.itemText(i))
            maxTextWidth = max(maxTextWidth, width)
        # 預設寬度（當 QProxyStyle 被刪除時的備用方案，字型寬度 + 額外寬度預留給下拉箭頭）
        popupWidth = maxTextWidth + ThUiConfig.pxF(padding) + ThUiConfig.pxF(30)
        try:
            # 獲取樣式內邊距
            styleOpt = QtWidgets.QStyleOptionComboBox()
            self.initStyleOption(styleOpt)
            styleHint = self.style().sizeFromContents(
                QtWidgets.QStyle.CT_ComboBox,
                styleOpt,
                QtCore.QSize(maxTextWidth, 0),
                self)
            popupWidth = styleHint.width() + ThUiConfig.pxF(padding)
        except RuntimeError:
            # 當 PySide2.QtWidgets.QProxyStyle 已被刪除時，忽略錯誤，使用估算的寬度
            pass
        #
        self.view().setMinimumWidth(popupWidth)

    def refreshTextGeometryF(self):
        if hasattr(self, '_popupPadding'):
            self.setInputMaxWidthF(self._popupPadding)

    def wheelEvent(self, event):
        event.ignore()


class ThUiSlider(QtWidgets.QSlider):
    """拉霸 (pyside2與6通用版本)"""

    def setDpiHeightF(self):
        app = QtWidgets.QApplication.instance()
        screen = app.primaryScreen()
        screenHeight = screen.geometry().height()
        self.setMaximum(screenHeight)

    def wheelEvent(self, event):
        event.ignore()

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.LeftButton:
            # 兼容 PySide6 (position) 與 PySide2 (pos) 的寫法
            if hasattr(event, "position"):
                mousePos = event.position()
            else:
                mousePos = event.pos()
            #
            if self.orientation() == QtCore.Qt.Horizontal:
                sliderLength = self.width()
                clickPos = mousePos.x()
            else:
                sliderLength = self.height()
                clickPos = self.height() - mousePos.y()
            #
            minValue = self.minimum()
            maxValue = self.maximum()
            #
            ratio = clickPos / float(sliderLength)
            newValue = minValue + (maxValue - minValue) * ratio
            #
            self.setValue(int(newValue))
        #
        super().mousePressEvent(event)


class ThUiCheckBox(QtWidgets.QWidget):
    """確認部件"""

    def __init__(self, labelList, isCheckList, layoutMode='V'):
        super().__init__()
        layoutModeDict = {'V': QtWidgets.QVBoxLayout, 'H': QtWidgets.QHBoxLayout}
        layout1 = layoutModeDict[layoutMode]()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        self.checkBoxList = []
        for i, n in enumerate(labelList):
            checkBox = QtWidgets.QCheckBox(n)
            self.checkBoxList.append(checkBox)
            checkBox.setChecked(isCheckList[i])
            layout1.addWidget(checkBox)

    def isCheckedListF(self):
        list_ = []
        for n in self.checkBoxList:
            list_.append(n.isChecked())
        return list_

    def isCheckedIdListF(self):
        list_ = []
        for i, n in enumerate(self.checkBoxList):
            if n.isChecked():
                list_.append(i)
        return list_


class ThUiRadioButtonBox(QtWidgets.QWidget):
    """選單部件"""

    def __init__(self, nameList, index, layoutMode='V', tr_keys=False):
        super().__init__()
        layoutModeDict = {'V': QtWidgets.QVBoxLayout, 'H': QtWidgets.QHBoxLayout}
        layout1 = layoutModeDict[layoutMode]()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        self.radioButtonList = []
        self.bg = QtWidgets.QButtonGroup()
        for i, n in enumerate(nameList):
            if tr_keys and isTrKeyF(n):
                radioButton = QtWidgets.QRadioButton('')
                bindText(radioButton, n, 'text')
            else:
                radioButton = QtWidgets.QRadioButton(n)
            self.radioButtonList.append(radioButton)
            layout1.addWidget(radioButton)
            self.bg.addButton(radioButton, i)
        self.radioButtonList[index].setChecked(True)

    def setCheckedF(self, index):
        self.radioButtonList[index].setChecked(True)

    def isCheckedIdF(self):
        return self.bg.checkedId()


class ThUiToolBoxTopBtn(QtWidgets.QPushButton):
    """應用於 ThUiToolBox 的整合多功能按鈕"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setObjectName('toolButton')
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout1)
        #
        spacerItem = QtWidgets.QSpacerItem(
            0, 0, QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Minimum)
        layout1.addItem(spacerItem)
        #
        self.copyWidgetButton = ThUiPushButton('+')
        self.copyWidgetButton.setObjectName('copyButton')
        layout1.addWidget(self.copyWidgetButton)
        #
        self.helpCheck = False
        self.helpWidgetList = []
        self.help = ThUiPushButton('...')
        self.help.setObjectName('helpButton')
        self.help.setProperty('check', False)
        self.help.clicked.connect(self.setHiddenHelpTextF)
        layout1.addWidget(self.help)
        #
        self.demo = ThUiPushButton('?')
        self.demo.setObjectName('demoButton')
        self.demo.setProperty('check', False)
        layout1.addWidget(self.demo)

    def refreshTextGeometryF(self):
        if ThUiConfig.fontSize <= ThUiConfig.defaultFontSize:
            if getattr(self, '_textFitWidth', False):
                self.setMinimumWidth(0)
                self._textFitWidth = False
            return
        actions = self.layout()
        actions.invalidate()
        width = (self.fontMetrics().horizontalAdvance(self.text())
                 + actions.minimumSize().width() + ThUiConfig.pxF(8))
        self.setMinimumWidth(width)
        self._textFitWidth = True

    def showOtherWinF(self, func, ifSpacerItem=True):
        """顯示 copy 視窗"""
        self.otherWin = ThUiOther(func, ifSpacerItem, parent=self)
        self.otherWin.show()

    def connShowOtherWinF(self, func, ifSpacerItem=True):
        self.copyWidgetButton.clicked.connect(lambda: self.showOtherWinF(func, ifSpacerItem))

    def addDemoF(self, http):
        self.demo.setProperty('check', True)
        self.demo.clicked.connect(lambda: self.openPathOrUrlF(http))

    def openPathOrUrlF(self, target):
        """
        根據輸入是網址或本機檔案路徑，自動選擇開啟方式。
        - 若為以 http 開頭的網址 → 使用瀏覽器開啟
        - 若為本機檔案路徑 → 使用系統預設程式開啟
        """
        if isinstance(target, str) and target.lower().startswith(('http://', 'https://')):
            webbrowser.open(target)
        elif os.path.exists(target):
            os.startfile(target)  # Windows 專用
        else:
            print(f"{tr('ui.widgets.message.cannot_open_file_not_found_or_invalid_ur')}{target}")

    def addHelpTextF(self, text):
        self.help.setProperty('check', True)
        self.helpWidgetList.append(text)
        text.hide()

    def setHiddenHelpTextF(self):
        if not self.helpWidgetList:
            return
        if self.helpCheck:
            for widget in self.helpWidgetList:
                widget.hide()
            self.helpCheck = False
        else:
            for widget in self.helpWidgetList:
                widget.show()
            self.helpCheck = True


class ThUiToolBox(QtWidgets.QWidget):
    """Tool box"""
    requestResize = QtCore.Signal()

    def __init__(self, label='', check=False, label_key=None):
        super().__init__()
        self.check = check
        self._labelKey = label_key
        #
        self.layout = None
        #
        layoutMain = QtWidgets.QVBoxLayout()
        layoutMain.setContentsMargins(0, 0, 0, 0)
        layoutMain.setSpacing(0)
        self.setLayout(layoutMain)
        #
        layout1 = QtWidgets.QHBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(0)
        layoutMain.addLayout(layout1)
        #
        self.topBotton = ThUiToolBoxTopBtn('' if label_key is not None else label)
        if label_key is not None:
            bindText(self.topBotton, label_key, 'text')
        self.topBotton.setProperty('check', self.check)
        self.topBotton.clicked.connect(lambda: self.switchWidgetF())
        layout1.addWidget(self.topBotton)
        #
        self.widget = QtWidgets.QWidget()
        layoutMain.addWidget(self.widget)
        #
        self.layout = QtWidgets.QVBoxLayout()
        self.layout.setContentsMargins(
            ThUiConfig.pxF(2), ThUiConfig.pxF(6),
            ThUiConfig.pxF(2), ThUiConfig.pxF(6))
        self.layout.setSpacing(ThUiConfig.pxF(6))
        self.widget.setLayout(self.layout)
        #
        if not self.check:
            self.widget.hide()

    def switchWidgetF(self, check=None):
        """切換控件收合狀態"""
        check = not check if not check is None else self.check
        if check:
            self.widget.hide()
            self.check = False
        else:
            self.widget.show()
            self.check = True


class ThUiModifyClassData(ThUiToolBox):
    """編輯 json 控件"""

    def __init__(
        self, parent=None, check=False, inCls=None, outCls=None, clsAttr=None,
        label='', helpText=''):
        super().__init__(label=label, check=check)
        self.inCls = inCls
        self.outCls = outCls
        self.clsAttr = clsAttr
        #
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
        if helpText:
            label = ThUiLabelAnnotation(helpText)
            self.topBotton.addHelpTextF(label)
            layout1.addWidget(label)
        #
        self.textWidget = ThUiPlainTextEdit()
        self.textWidget.setReadOnly(False)
        layout1.addWidget(self.textWidget)
        #
        layout2 = QtWidgets.QHBoxLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        #
        button = ThUiAppPushButton(tr_key='ui.widgets.modify_class_data.revert_to_default')
        button.clicked.connect(self.resetF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.widgets.modify_class_data.reply_edit')
        button.clicked.connect(self.reNowF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.widgets.modify_class_data.get_data')
        button.clicked.connect(self.openF)
        layout2.addWidget(button)
        #
        button = ThUiAppPushButton(tr_key='ui.widgets.modify_class_data.save')
        button.clicked.connect(self.saveF)
        layout2.addWidget(button)
        #
        self.buttonApp = ThUiAppPushButton(tr_key='ui.widgets.modify_class_data.apply')
        self.buttonApp.clicked.connect(self.applyF)
        layout2.addWidget(self.buttonApp)
        #
        self.reNowF()

    def reNowF(self):
        try:
            text = getattr(self.outCls, self.clsAttr)
            self.textWidget.setPlainText(pprint.pformat(text))
        except:
            print(tr('ui.widgets.modify_class_data.error_getting_data'))

    def openF(self):
        global TH_TOOLS_FILE_PATH
        startDir = os.path.normpath(
            f'{TH_TOOLS_FILE_PATH}/files/json/')
        #
        filePath, _ = QtWidgets.QFileDialog.getOpenFileName(
            self,
            tr('ui.widgets.choose_json_file'),
            startDir,
            u'JSON (*.json)')
        if not filePath:
            return
        with open(filePath, 'r') as file:
            data = json.load(file)
        self.textWidget.setPlainText(pprint.pformat(data))
        sys.stdout.write(
            tr('ui.widgets.modify_class_data.after_the_reading_is_completed_confirm_data_is_c'))

    def saveF(self):
        data = self._getDataF()
        if data is None:
            return
        startDir = os.path.normpath(
            f'{TH_TOOLS_FILE_PATH}/files/json/')
        #
        filePath, selectedFilter = QtWidgets.QFileDialog.getSaveFileName(
            self,
            tr('ui.widgets.save_file'),
            startDir,
            u'json (*.json);;All Files (*.*)'
        )
        if not filePath:
            return
        with open(filePath, 'w') as file:
            json.dump(data, file, indent=4)
        sys.stdout.write(tr('ui.widgets.modify_class_data.archive_complete'))

    def _getDataF(self):
        try:
            data = self.textWidget.toPlainText()
            data = json.loads(data.replace("'", '"'))
            return data
        except:
            print(tr('ui.widgets.modify_class_data.grammatical_errors'))
            return None

    def applyF(self):
        data = self._getDataF()
        if data is None:
            return
        setattr(self.outCls, self.clsAttr, data)
        sys.stdout.write(tr('ui.widgets.modify_class_data.apply_done'))

    def resetF(self):
        try:
            text = getattr(self.inCls, self.clsAttr)
            self.textWidget.setPlainText(pprint.pformat(text))
        except:
            print(tr('ui.widgets.modify_class_data.error_getting_data'))


class ThUiOther(QtWidgets.QMainWindow):
    """顯示獨立小部件"""

    def __init__(self, toolBox, ifSpacerItem=True, doWidth=None, doHeight=None, parent=None):
        self.doWidth = doWidth
        self.doHeight = doHeight
        self._textFitSizes = None
        self._scrolls = ifSpacerItem
        # 處理動態父級視窗
        if parent is None:
            parent = thGetParentMainWindowF()
        #
        super().__init__(parent)
        #
        self.setWindowTitle('Window')
        self.setObjectName('mainWindow')
        self.setMinimumSize(ThUiConfig.pxF(300), ThUiConfig.pxF(30))
        # 主窗體
        widget1 = QtWidgets.QWidget()
        self.setCentralWidget(widget1)
        # . 佈局
        layout1 = QtWidgets.QVBoxLayout()
        layout1.setContentsMargins(0, 0, 0, 0)
        layout1.setSpacing(2 * int(ThUiConfig.pxSize))
        widget1.setLayout(layout1)
        # 滾動條
        if ifSpacerItem:
            scrollArea = ThUiScrollAreaWithAnimation()
            scrollArea.setObjectName('mainScrollArea')
            scrollArea.setWidgetResizable(True)
            scrollArea.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
            layout1.addWidget(scrollArea)
        # 小部件
        self.widget2 = QtWidgets.QWidget()
        self.widget2.setObjectName('mainWidget2')
        if ifSpacerItem:
            scrollArea.setWidget(self.widget2)
        else:
            layout1.addWidget(self.widget2)
        # 佈局
        self.layout2 = QtWidgets.QVBoxLayout()
        self.layout2.setContentsMargins(
            2 * int(ThUiConfig.pxSize),
            2 * int(ThUiConfig.pxSize),
            2 * int(ThUiConfig.pxSize),
            2 * int(ThUiConfig.pxSize))
        self.layout2.setSpacing(2 * int(ThUiConfig.pxSize))
        self.widget2.setLayout(self.layout2)
        # 工具列
        self.toolBox = toolBox(self.layout2, True)
        self.toolBox.topBotton.clicked.connect(self.setSizeF)
        # 自訂發射器控制縮放 ui
        if hasattr(self.toolBox, 'requestResize'):
            self.toolBox.requestResize.connect(self.setSizeF)
        # 彈簧
        if ifSpacerItem:
            spacerItem = QtWidgets.QSpacerItem(
                0, 0, QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Expanding)
            self.layout2.addItem(spacerItem)
        # 設置 color
        ThUiConfig.applyThemeF(self, shortcuts=True)
        #
        self.setSizeF()
        bindCallback(self, self._onLanguageChangedF)

    def _onLanguageChangedF(self):
        if ThUiConfig.fontSize != ThUiConfig.defaultFontSize:
            from .text_size import refreshGeometryF

            refreshGeometryF(self)
        self.layout2.invalidate()
        self.layout2.activate()
        self.setSizeF()

    def closeEvent(self, event):
        """關閉獨立／複製視窗時真正 deleteLater，destroyed 會清掉 i18n 綁定。"""
        super().closeEvent(event)
        self.deleteLater()

    def fitTextWindowF(self):
        """沒有捲動區的副本依文字佈局調整，縮小時回到原視窗尺寸。"""
        if self._scrolls:
            return
        current = self.size()
        base = current
        if self._textFitSizes is not None:
            previous, fitted = self._textFitSizes
            if current == fitted:
                base = previous
        target = base
        if self.toolBox.check and ThUiConfig.fontSize != ThUiConfig.defaultFontSize:
            content = self.centralWidget()
            target = base.expandedTo(content.sizeHint())
            handle = self.windowHandle()
            screen = handle.screen() if handle is not None else None
            if screen is not None:
                target = target.boundedTo(screen.availableGeometry().size())
        if target != current:
            self.resize(target)
        self._textFitSizes = (base, self.size()) if self.size() != base else None

    def setSizeF(self):
        widthData = ThUiConfig.pxF(self.doWidth or 300)
        #
        if self.toolBox.check:
            if self.doHeight:
                heightData = ThUiConfig.pxF(self.doHeight)
            else:
                heightData = self.widget2.sizeHint().height() + ThUiConfig.pxF(4)
                # 獲取螢幕高度
                screen = QtWidgets.QApplication.primaryScreen()
                screenHeight = screen.geometry().height()
                # 設定最小視窗高度，避免 UI 超過螢幕
                minScreenHeight = screenHeight - ThUiConfig.pxF(200)
                heightData = min(heightData, minScreenHeight)
        else:
            # 如果 toolBox 是關閉狀態，高度設為 35，否則使用計算出的高度
            heightData = ThUiConfig.pxF(35)
        # 設定視窗大小
        self.resize(widthData, heightData)
        self.fitTextWindowF()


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
