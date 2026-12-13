# -*- coding:utf-8 -*-
r"""觸手跟隨模擬 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

介面只負責「讀寫屬性、呼叫公開 API」，彈簧數學全部在 ``thTentacleSpring.py``。

兩種用法
--------
A) 獨立浮動視窗（給美術用）::

    import sys
    sys.path.insert(0, r"<...>\ThRigTools")
    import thRigToolsFiles.thTentacleSpringUI as ui
    ui.thShowTentacleSpringWindowF()

    # shelf 按鈕走 install_tentacleSpring.py。

B) 併進主工具列::

    from thRigToolsFiles.thTentacleSpringUI import ThUiToolBoxTentacleSpring
    widgetList.append(ThUiToolBoxTentacleSpring(layout, False))

設計原則
--------
* 只用 ``thTentacleSpring`` 的公開 API，不碰私有函式。
* 參數一律先讀場景實際值再顯示；UI 不自己記住任何数值。
* 滑桿拖動包 undo chunk：拖一整條＝一步 undo。
* 沒安裝時參數／烘焙區整列變灰（含標籤），避免「改了沒反應」。
* 鏈清單在上、高度滑桿在下（全專案統一版面）。
"""

import maya.cmds as cmds
import os

try:  # 以套件成員載入（建議）
    from . import thTentacleSpring as ts
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    import thTentacleSpring as ts

#: 載入當下的檔案時間戳：之後若磁碟上的檔案被改（我改程式），就提示重新載入
_LOADED_MTIME = {}


def _stampF(path):
    try:
        return os.path.getmtime(path)
    except Exception:
        return None


for _path in (getattr(ts, "__file__", None), __file__):
    if _path:
        _LOADED_MTIME[_path] = _stampF(_path)


def thStaleFilesF():
    """回傳「磁碟上比載入時新」的檔案清單（空＝沒有更新）。"""
    stale = []
    for path, stamp in _LOADED_MTIME.items():
        current = _stampF(path)
        if stamp is not None and current is not None and current > stamp + 1e-6:
            stale.append(path)
    return stale

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThLanguage,
        ThUiAppPushButton,
        ThUiComboBox,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiLabelAnnotation,
        ThUiListWidget,
        ThUiOther,
        ThUiSeparationLine,
        ThUiSlider,
        ThUiSpinBox,
        ThUiToolBox,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認 ThRigTools 資料夾在 sys.path 裡，且 thRigToolsFiles\\rig\\ui\\ '
        '完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxTentacleSpring',
    'thShowTentacleSpringWindowF',
    'thCloseTentacleSpringWindowF',
    'thStaleFilesF',
    'SPRING_FIELDS',
    'AXIS_MODE_LABELS',
]

#: 浮點參數列：(屬性, 標籤, 滑桿下限, 滑桿上限, 小數位)
#: 硬限與預設一律取自模組的 ``ROOT_ATTRS``，這裡只給「常用區間」。
SPRING_FIELDS = (
    ('springStiffness', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '硬度'),
     0.05, 1.5, 2),
    ('springDamping', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '阻尼'),
     0.05, 1.5, 2),
    ('springGain', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '拖尾增益'),
     0.0, 1.0, 2),
    ('springTipWeight', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '末端權重'),
     0.0, 1.0, 2),
    ('springMaxAngle', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '單節角度上限'),
     5.0, 90.0, 0),
    ('springMaxSpeed', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '角速度上限'),
     60.0, 1440.0, 0),
)

#: 少數參數的單位說明明放在 tooltip，避免長標籤把整排滑桿壓短
FIELD_TOOLTIPS = {
    'springMaxSpeed': QtCore.QT_TRANSLATE_NOOP(
        'ThLanguage',
        '每秒最多轉幾度（60–1440）。24fps 下 480 ≈ 每格 20 度'),
}

#: 影響軸限制的顯示文字（值＝屬性 enum 的索引）
AXIS_MODE_LABELS = (
    (0, QtCore.QT_TRANSLATE_NOOP('ThLanguage', '自由 free')),
    (1, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'X 軸')),
    (2, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'Y 軸')),
    (3, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'Z 軸')),
    (4, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'XY 平面')),
    (5, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'XZ 平面')),
    (6, QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'YZ 平面')),
)


def attrDefsF():
    """屬性名 → (型別, 預設, 最小, 最大)，直接取自模組定義。"""
    return dict((name, (kind, default, low, high))
                for name, kind, default, low, high, _nice in ts.ROOT_ATTRS)


def defaultAttrsF():
    """屬性名 → 預設值（沒安裝、或按「重置」時顯示這組）。"""
    return dict((name, default) for name, _kind, default, _low, _high, _nice
                in ts.ROOT_ATTRS)


# ------------------------------------------------- 長節點名換行（狀態列）

#: 狀態列顏色：與 thTentacleWaveUI 同一組（正常＝綠、錯誤＝淡紅）。
#: 不能只靠 QSS 的 QLabel#annotation——那條把顏色固定成紅的。
#: 2026-11-14 使用者要求兩支工具風格一致：一般提示（尚未烘焙、沒有動作來源…）
#: 跟成功訊息同一色（觸手波動的慣例），只有真正的失敗才用 ERROR。
STATUS_COLOR_OK = 'rgb(150,200,170)'
STATUS_COLOR_ERROR = 'rgb(220,150,140)'

#: 節點／表達式名稱裡的分隔符：QLabel 的 wordWrap 只斷空白，這些字後面
#: 沒有空白，整串會被當成「一個字」而無法換行。
#: （同 thTentacleWaveUI 的實作；兩邊由各自的 UI 契約測試釘住同樣行為）
STATUS_BREAK_CHARS = '|_/\\:.'


def _breakableTextF(text, breakChars=None):
    """在分隔符後面插入零寬空白（U+200B），讓長節點名可以在分隔處換行。

    為什麼需要：狀態列會整串印出節點路徑（``group2_joint1_ctrl_grp1_…``），
    中間沒有空白，QLabel 的最小寬就等於那串字的寬度（實測 713px），
    比視窗內容區（365px）還寬 → 出現橫向捲軸、面板被撐寬（2026-11-13）。

    零寬空白不佔寬度也看不到，只是告訴 Qt「這裡可以斷行」。已經含 U+200B
    的字串會先清掉再插：這個檔案會把狀態列的文字讀回來再接新訊息，
    不去重就會越疊越多。
    """
    if not text:
        return text or ''
    breaks = STATUS_BREAK_CHARS if breakChars is None else breakChars
    text = text.replace('\u200b', '')
    pieces = []
    for char in text:
        pieces.append(char)
        if char in breaks:
            pieces.append('\u200b')
    return ''.join(pieces)


class _SliderRow(QtWidgets.QWidget):
    """一列：標籤＋滑桿＋數值框。滑桿走 0–1000，數值框可打到屬性硬限。"""

    def __init__(self, label, hardMin, hardMax, softMin, softMax, decimals,
                 onValueChanged, onEmitStart=None, onEmitEnd=None):
        super().__init__()
        self._softMin = float(softMin)
        self._softMax = float(softMax)
        self._onValueChanged = onValueChanged
        self._syncing = False

        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(layout)

        self.label = ThUiFieldLabel(ThLanguage.tr(label))
        layout.addWidget(self.label)

        self.slider = ThUiSlider(QtCore.Qt.Horizontal)
        self.slider.setRange(0, 1000)
        layout.addWidget(self.slider, 1)

        self.spin = ThUiDoubleSpinBox(min_=hardMin, max_=hardMax, ecimals=decimals)
        self.spin.setObjectName('twSpin')
        self.spin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        layout.addWidget(self.spin)

        self.slider.valueChanged.connect(self._fromSliderF)
        self.spin.valueChanged.connect(self._fromSpinF)
        if onEmitStart is not None:
            self.slider.sliderPressed.connect(onEmitStart)
        if onEmitEnd is not None:
            self.slider.sliderReleased.connect(onEmitEnd)

    def _fromSliderF(self, _value):
        if self._syncing:
            return
        value = self._softMin + (self._softMax - self._softMin) * self.slider.value() / 1000.0
        self._syncing = True
        self.spin.setValue(value)
        self._syncing = False
        self._onValueChanged(value)

    def _fromSpinF(self, value):
        if self._syncing:
            return
        self._syncing = True
        self._setSliderF(value)
        self._syncing = False
        self._onValueChanged(value)

    def _setSliderF(self, value):
        span = self._softMax - self._softMin
        if span <= 0:
            return
        ratio = (float(value) - self._softMin) / span
        ratio = max(0.0, min(1.0, ratio))
        self._syncing = True
        self.slider.setValue(int(round(ratio * 1000)))
        self._syncing = False

    def setValueF(self, value, block=True):
        """外部同步用：預設不觸發回寫。"""
        self._syncing = block
        try:
            self.spin.setValue(float(value))
            self._setSliderF(value)
        finally:
            self._syncing = False


# ------------------------------------------------------------------ Toolbox


class ThUiToolBoxTentacleSpring(ThUiToolBox):
    """觸手跟隨模擬工具箱：可獨立成一扇窗，也可放進 ThUiMain 分頁。"""

    def __init__(self, parent=None, check=False):
        super().__init__(label=ThLanguage.tr('觸手跟隨 Spring Follow'), check=check)
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)

        self._root = None
        self._syncing = False
        #: 填「已安裝」下拉時擋回呼（不然每填一格就載入一次）
        self._syncingPicker = False
        #: 只有「標籤＋欄位」、沒有數值框的列（軸模式）：停用時要連標籤一起灰
        self._fieldRows = []
        self._rows = {}
        self._bakeInfo = None
        self._buildUiF()

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._installedSectionF()
        self._chainSectionF()
        self._driverSectionF()
        self._statusSectionF()
        self._paramSectionF()
        self._actionSectionF()
        self._bakeSectionF()
        note = ThUiLabelAnnotation(ThLanguage.tr(
            '用法：在場景依「根 → 尾」順序選取控制器 →「讀取選取」→「安裝 / 更新」。'
            '參數會建在第一個選取的控制器上；驅動來源自動判斷（第一個自己有動畫就用它，'
            '否則用有動畫的上層）。播放／拖時間軸即時計算，確認後再按「烘焙」。'
            '已經裝好的要接著改：最上面「場景中已安裝的效果」選一套就會載回來。'))
        self.layout.addWidget(note)
        self._setEnabledStateF(False)

    def _installedSectionF(self):
        """「場景中已安裝的效果」：下拉選一套載回面板，或一次全部拆掉。

        為什麼要有：安裝在場景裡的東西本來只靠「開窗時自動挑最近那套」，有多套時
        沒辦法指定要編輯哪一套，也沒辦法一次清乾淨（使用者 2026-11-13 要求）。
        """
        group = QtWidgets.QGroupBox(ThLanguage.tr('場景中已安裝的效果'))
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(
            ThUiConfig.pxF(4), ThUiConfig.pxF(4),
            ThUiConfig.pxF(4), ThUiConfig.pxF(4))
        layout.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(layout)
        self.layout.addWidget(group)

        self.picker = ThUiComboBox()
        self.picker.setToolTip(ThLanguage.tr(
            '這裡列的是場景中已經裝好跟隨模擬的鏈；選一套就會載回下面的清單與參數，'
            '可以接著編輯'))
        layout.addWidget(self.picker)

        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * ThUiConfig.pxSize)
        self.rescanButton = ThUiAppPushButton(ThLanguage.tr('重新掃描'))
        self.rescanButton.setToolTip(ThLanguage.tr('重新掃一次場景（用腳本裝完沒有自動更新時按）'))
        row.addWidget(self.rescanButton)
        self.removeAllButton = ThUiAppPushButton(ThLanguage.tr('移除全部'))
        self.removeAllButton.setToolTip(ThLanguage.tr(
            '把場景裡**所有**這套工具的安裝一次拆掉（屬性、資料節點、烘焙 key）；'
            '不會刪控制器或骨架'))
        row.addWidget(self.removeAllButton)
        layout.addLayout(row)

        self.picker.currentIndexChanged.connect(self._pickerChangedF)
        # 使用者「再點一次同一套」也要載入（currentIndexChanged 不會響），用 activated
        try:
            self.picker.activated[int].connect(self._pickerChangedF)
        except Exception:
            try:
                self.picker.activated.connect(self._pickerChangedF)
            except Exception:
                pass
        self.rescanButton.clicked.connect(self._rescanF)
        self.removeAllButton.clicked.connect(self._removeAllF)
        self._syncInstalledPickerF()

    def _chainSectionF(self):
        group = QtWidgets.QGroupBox(ThLanguage.tr('控制器（依選取順序）'))
        layout = QtWidgets.QVBoxLayout()
        layout.setContentsMargins(
            ThUiConfig.pxF(4), ThUiConfig.pxF(4),
            ThUiConfig.pxF(4), ThUiConfig.pxF(4))
        layout.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(layout)
        self.layout.addWidget(group)
        #: 標題會依安裝狀態補「· 已安裝 N 節／· 未安裝」，讓「清單有東西」不等於「裝好了」
        self._chainGroup = group

        self.chainList = ThUiListWidget()
        self.chainList.setToolTip(ThLanguage.tr('點一下就在場景選取那一節'))
        # 硬下限只留一點點，高度交給下面的滑桿控制（跟觸手波動同一套做法）
        self.chainList.setMinimumHeight(ThUiConfig.pxF(40))
        layout.addWidget(self.chainList)

        self.listSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.listSlider.setRange(50, 600)
        self.listSlider.setValue(200)
        self.listSlider.setToolTip(ThLanguage.tr('拖動可調整清單高度'))
        layout.addWidget(self.listSlider)
        self.chainList.setHeightFromSliderF(200)

        # 鏈操作按鈕放在清單與高度滑桿**下方**（2026-11-14 使用者定案，
        # 與觸手波動一致）：讀取選取 → 補齊下游 → 選取鏈。
        rowButtons = QtWidgets.QHBoxLayout()
        rowButtons.setContentsMargins(0, 0, 0, 0)
        rowButtons.setSpacing(2 * ThUiConfig.pxSize)
        self.loadButton = ThUiAppPushButton(ThLanguage.tr('讀取選取'))
        self.loadButton.setToolTip(ThLanguage.tr(
            '在場景裡依順序選好控制器（根 → 尾）再按這裡；只選一個就沿階層自動抓整串'))
        rowButtons.addWidget(self.loadButton)
        self.extendButton = ThUiAppPushButton(ThLanguage.tr('補齊下游'))
        self.extendButton.setToolTip(ThLanguage.tr(
            '只選了鏈的前幾節時，從最後一節往下自動補齊（預設不自動做）'))
        rowButtons.addWidget(self.extendButton)
        self.selectButton = ThUiAppPushButton(ThLanguage.tr('選取鏈'))
        self.selectButton.setToolTip(ThLanguage.tr('在場景裡選起清單中的控制器'))
        rowButtons.addWidget(self.selectButton)
        layout.addLayout(rowButtons)

        self.loadButton.clicked.connect(self._loadSelectionF)
        self.selectButton.clicked.connect(self._selectChainF)
        self.extendButton.clicked.connect(self._extendChainF)
        self.chainList.itemClicked.connect(self._selectChainItemF)
        self.listSlider.valueChanged.connect(self.chainList.setHeightFromSliderF)

    def _driverSectionF(self):
        """唯讀的「驅動來源」列：告訴使用者這次是跟誰的動作。

        2026-11-14 使用者定案：不另外做一個奶油色標籤（右對齊會跟下面的狀態行
        不對齊、兩種顏色也難讀），改成同一行「驅動來源：內容」、左對齊、同一個綠色。
        """
        # 兩行（驅動來源、狀態）放進同一個容器、行距設 0，
        # 這樣行距＝字型的 lineSpacing，與下方「用法」註解一致（實測都是 17px）
        self._infoBox = QtWidgets.QVBoxLayout()
        self._infoBox.setContentsMargins(0, 0, 0, 0)
        self._infoBox.setSpacing(0)
        self.driverLabel = ThUiLabelAnnotation(
            self._driverTextF(ThLanguage.tr('尚未判定')))
        self.driverLabel.setStyleSheet('color: %s;' % STATUS_COLOR_OK)
        self.driverLabel.setWordWrap(True)
        self.driverLabel.setMinimumWidth(0)
        self.driverLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self._infoBox.addWidget(self.driverLabel)
        self.layout.addLayout(self._infoBox)

    @staticmethod
    def _driverTextF(text):
        """驅動來源的顯示文字：固定用「驅動來源：內容」單行格式。"""
        return '%s：%s' % (ThLanguage.tr('驅動來源'), text)

    def _statusSectionF(self):
        self.statusLabel = ThUiLabelAnnotation('')
        self.statusLabel.setWordWrap(True)
        # 狀態訊息帶完整節點路徑（沒有空白、wordWrap 斷不開）：不能讓它用
        # 自己的最小寬決定版面寬度，否則面板會被那串字撐開。
        self.statusLabel.setMinimumWidth(0)
        self.statusLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self._infoBox.addWidget(self.statusLabel)

    def _paramSectionF(self):
        group = QtWidgets.QGroupBox(ThLanguage.tr('參數（存在根控制器上）'))
        outer = QtWidgets.QVBoxLayout()
        outer.setContentsMargins(
            ThUiConfig.pxF(4), ThUiConfig.pxF(4),
            ThUiConfig.pxF(4), ThUiConfig.pxF(4))
        outer.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(outer)
        self.layout.addWidget(group)
        self._paramGroup = group

        rowPreset = QtWidgets.QHBoxLayout()
        rowPreset.setContentsMargins(0, 0, 0, 0)
        rowPreset.setSpacing(2 * ThUiConfig.pxSize)
        presetLabel = ThUiFieldLabel(ThLanguage.tr('情境預設'))
        self._fieldRows.append(presetLabel)
        rowPreset.addWidget(presetLabel)
        self.presetCombo = ThUiComboBox()
        self.presetCombo.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.presetCombo.setMinimumContentsLength(8)
        for preset in ts.thGetTentacleSpringPresetsF():
            self.presetCombo.addItem(ThLanguage.tr(preset['label']), preset['id'])
        self.presetCombo.setToolTip(ThLanguage.tr(
            '不同介質的起點值：只改 6 個參數，不會動「啟用跟隨模擬」與烘焙'))
        rowPreset.addWidget(self.presetCombo, 1)
        self.presetButton = ThUiAppPushButton(ThLanguage.tr('套用'))
        self.presetButton.setToolTip(ThLanguage.tr(
            '套用這組參數到根控制器（一次 undo 可還原）'))
        rowPreset.addWidget(self.presetButton)
        outer.addLayout(rowPreset)
        self.presetButton.clicked.connect(self._applyPresetF)

        self.enabledCheck = QtWidgets.QCheckBox(ThLanguage.tr('啟用跟隨模擬'))
        self.enabledCheck.setToolTip(ThLanguage.tr('關閉時回到靜止姿態並停止運算'))
        outer.addWidget(self.enabledCheck)
        self.enabledCheck.toggled.connect(self._enabledChangedF)

        defs = attrDefsF()
        for name, label, softMin, softMax, decimals in SPRING_FIELDS:
            kind, default, low, high = defs[name]
            row = _SliderRow(label, low, high, softMin, softMax, decimals,
                             lambda value, n=name: self._writeF(n, value),
                             self._beginUndoF, self._endUndoF)
            self._rows[name] = row
            if name in FIELD_TOOLTIPS:
                row.setToolTip(ThLanguage.tr(FIELD_TOOLTIPS[name]))
            outer.addWidget(row)

        rowAxis = QtWidgets.QHBoxLayout()
        rowAxis.setContentsMargins(0, 0, 0, 0)
        rowAxis.setSpacing(2 * ThUiConfig.pxSize)
        axisLabel = ThUiFieldLabel(ThLanguage.tr('影響軸'))
        self._fieldRows.append(axisLabel)
        rowAxis.addWidget(axisLabel)
        self.axisCombo = ThUiComboBox()
        for value, text in AXIS_MODE_LABELS:
            self.axisCombo.addItem(ThLanguage.tr(text), value)
        self.axisCombo.setToolTip(ThLanguage.tr('只讓指定軸向的彎曲生效（根控制器局部座標）'))
        rowAxis.addWidget(self.axisCombo, 1)
        outer.addLayout(rowAxis)
        self.axisCombo.currentIndexChanged.connect(self._axisChangedF)

        # 標籤欄與數值框寬度全區統一（2026-11-14 使用者定案）：
        # 由最長的那個標籤決定欄寬，其餘同寬右對齊；數值框固定寬度，
        # 滑桿起點與數值框起點才會整排對齊。字寬用 QFontMetrics 算，
        # 不用 sizeHint（面板第一次顯示前，sizeHint 還是預設最小值）。
        self._alignFieldWidthsF()

    def _alignFieldWidthsF(self):
        labels = ([row.label for row in self._rows.values()]
                  + [label for label in self._fieldRows
                     if isinstance(label, ThUiFieldLabel)])
        if not labels:
            return
        metrics = labels[0].fontMetrics()
        try:
            width = max(metrics.horizontalAdvance(label.text())
                        for label in labels) + 8
        except AttributeError:      # PySide2 舊版沒有 horizontalAdvance
            width = max(metrics.width(label.text()) for label in labels) + 8
        for label in labels:
            label.setMinimumWidth(width)
            label.setMaximumWidth(width)
        spinWidth = int(58 * ThUiConfig.pxSize)
        for row in self._rows.values():
            row.spin.setMinimumWidth(spinWidth)
            row.spin.setMaximumWidth(spinWidth)

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        # 顯示後字型才定案，寬度重算一次（只做一次）
        if not getattr(self, '_fieldWidthsAligned', False):
            self._alignFieldWidthsF()
            self._fieldWidthsAligned = True

    def _actionSectionF(self):
        layout = QtWidgets.QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2 * ThUiConfig.pxSize)
        self.installButton = ThUiAppPushButton(ThLanguage.tr('安裝 / 更新'))
        self.installButton.setToolTip(ThLanguage.tr('把跟隨模擬裝到清單這條鏈上'))
        layout.addWidget(self.installButton)
        self.removeButton = ThUiAppPushButton(ThLanguage.tr('移除'))
        self.removeButton.setToolTip(ThLanguage.tr('把自己加的東西全部拆掉（含烘焙）'))
        layout.addWidget(self.removeButton)
        self.resetButton = ThUiAppPushButton(ThLanguage.tr('重置'))
        self.resetButton.setToolTip(ThLanguage.tr(
            '清空清單、參數回到預設值、狀態列清空；只重置這個面板，'
            '場景裡的安裝不會被拆（要拆按「移除」）'))
        layout.addWidget(self.resetButton)
        self.layout.addLayout(layout)

        self.recaptureCheck = QtWidgets.QCheckBox(ThLanguage.tr('重新擷取靜止姿態'))
        self.recaptureCheck.setToolTip(ThLanguage.tr('以目前姿態當新的靜止姿態（擺好 pose 再裝時勾）'))
        self.layout.addWidget(self.recaptureCheck)

        self.installButton.clicked.connect(self._installF)
        self.removeButton.clicked.connect(self._removeF)
        self.resetButton.clicked.connect(self._resetF)

    def _bakeSectionF(self):
        group = QtWidgets.QGroupBox(ThLanguage.tr('烘焙'))
        outer = QtWidgets.QVBoxLayout()
        outer.setContentsMargins(
            ThUiConfig.pxF(4), ThUiConfig.pxF(4),
            ThUiConfig.pxF(4), ThUiConfig.pxF(4))
        outer.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(outer)
        self.layout.addWidget(group)
        self._bakeGroup = group

        rowRange = QtWidgets.QHBoxLayout()
        rowRange.setContentsMargins(0, 0, 0, 0)
        rowRange.setSpacing(2 * ThUiConfig.pxSize)
        startLabel = ThUiFieldLabel(ThLanguage.tr('起始格'))
        self._fieldRows.append(startLabel)
        rowRange.addWidget(startLabel)
        self.startSpin = ThUiSpinBox(min_=-10000, max_=10000)
        rowRange.addWidget(self.startSpin)
        endLabel = ThUiFieldLabel(ThLanguage.tr('結束格'))
        self._fieldRows.append(endLabel)
        rowRange.addWidget(endLabel)
        self.endSpin = ThUiSpinBox(min_=-10000, max_=10000)
        rowRange.addWidget(self.endSpin)
        outer.addLayout(rowRange)

        self.layerCheck = QtWidgets.QCheckBox(ThLanguage.tr('烘到獨立 anim layer'))
        self.layerCheck.setToolTip(ThLanguage.tr('Base 層的既有動畫完全不受影響；清除時整層刪掉'))
        outer.addWidget(self.layerCheck)

        rowButtons = QtWidgets.QHBoxLayout()
        rowButtons.setContentsMargins(0, 0, 0, 0)
        rowButtons.setSpacing(2 * ThUiConfig.pxSize)
        self.bakeButton = ThUiAppPushButton(ThLanguage.tr('烘焙'))
        self.bakeButton.setToolTip(ThLanguage.tr('把 1/fps 的模擬結果寫成 rotate 關鍵影格'))
        rowButtons.addWidget(self.bakeButton)
        self.clearButton = ThUiAppPushButton(ThLanguage.tr('清除烘焙'))
        self.clearButton.setToolTip(ThLanguage.tr('只清掉本工具烤出來的 key'))
        rowButtons.addWidget(self.clearButton)
        outer.addLayout(rowButtons)

        self.bakeLabel = ThUiLabelAnnotation('')
        outer.addWidget(self.bakeLabel)

        self.bakeButton.clicked.connect(self._bakeF)
        self.clearButton.clicked.connect(self._clearBakeF)

    # ---------------------------------------------------------- 狀態

    def _statusF(self, text, error=False):
        label = getattr(self, 'statusLabel', None)
        if label is None:
            return
        text = text or ''
        # 長節點名插換行點；tooltip 留原文（複製得到乾淨的字串）
        label.setText(_breakableTextF(text))
        label.setToolTip(text)
        label.setProperty('error', bool(error))
        # 顏色要自己指定：全域 QSS 把 QLabel#annotation 固定成紅 rgb(255,110,110)，
        # 沒有 [error] 的規則，所以正常訊息也會變紅（2026-11-13 使用者回報）。
        # 跟觸手波動同一組：正常＝綠、錯誤＝淡紅。
        label.setStyleSheet('color: %s;' % (STATUS_COLOR_ERROR if error
                                            else STATUS_COLOR_OK))
        style = label.style()
        if style is not None:
            style.unpolish(label)
            style.polish(label)

    def _logF(self, text, error=False):
        """按鈕動作的訊息：面板狀態列 ＋ Script Editor 各一行。

        風格照安裝檔（``install_tentacleWave.py``／``install_tentacleSpring.py``）：
        ``[TentacleSpring] 動詞：結果（細節）``，一行講完、錯誤加 ``[警告]`` 標記。
        滑桿拖動不走這裡（每次變動都印會洗版），只有按鈕動作才留紀錄。
        """
        text = text or ''
        self._statusF(text, error=error)
        try:
            print('[TentacleSpring]%s %s' % ('[警告]' if error else '',
                                             text.replace('\u200b', '')))
        except Exception:
            pass

    def _setEnabledStateF(self, installed):
        for row in self._rows.values():
            row.setEnabled(installed)
        for widget in (self.enabledCheck, self.axisCombo, self.bakeButton,
                       self.clearButton, self.startSpin, self.endSpin,
                       self.layerCheck, self.removeButton,
                       self.presetCombo, self.presetButton):
            widget.setEnabled(installed)
        for label in self._fieldRows:
            label.setEnabled(installed)
        for group in (getattr(self, '_paramGroup', None),
                      getattr(self, '_bakeGroup', None)):
            if group is not None:
                group.setEnabled(installed)

    # ---------------------------------------------------------- 讀取

    def _syncInstalledPickerF(self):
        """把場景裡已安裝的根填進下拉；載回面板用。"""
        picker = getattr(self, 'picker', None)
        if picker is None:
            return
        roots = ts.thGetInstalledTentacleSpringRootsF()
        current = self._root or (picker.currentData() if picker.count() else None)
        self._syncingPicker = True
        try:
            picker.clear()
            if not roots:
                picker.addItem(ThLanguage.tr('（場景裡沒有安裝）'), None)
                picker.setEnabled(False)
                self.removeAllButton.setEnabled(False)
                self.removeAllButton.setToolTip(ThLanguage.tr(
                    '場景裡沒有本工具的安裝，所以不能按。清單裡的控制器只是選取，'
                    '要先按「安裝 / 更新」才有東西可以拆'))
                return
            picker.setEnabled(True)
            self.removeAllButton.setEnabled(True)
            self.removeAllButton.setToolTip(ThLanguage.tr(
                '把場景裡**所有**這套工具的安裝一次拆掉（屬性、資料節點、烘焙 key）；'
                '不會刪控制器或骨架'))
            index = 0
            for order, root in enumerate(roots):
                info = ts.thGetTentacleSpringInfoF(root) or {}
                label = '%02d  %s  ·  %d 節' % (
                    order + 1, root.rsplit('|', 1)[-1], len(info.get('chain') or []))
                picker.addItem(label, root)
                picker.setItemData(order, root, QtCore.Qt.ToolTipRole)
                if root == current:
                    index = order
            picker.setCurrentIndex(index)
        finally:
            self._syncingPicker = False

    def _pickerChangedF(self, _index=None):
        """從下拉載入某一套已安裝的鏈（可接著改參數、烘焙、移除）。"""
        if self._syncingPicker:
            return
        root = self.picker.currentData()
        if not root:
            return
        info = ts.thGetTentacleSpringInfoF(root)
        if not info:
            self._logF(ThLanguage.tr('這套已經不在場景裡了：%s') % root, error=True)
            self._syncInstalledPickerF()
            return
        self._setChainListF(info['chain'])
        self._applyStateF(info, updateChain=False)
        self._logF(ThLanguage.tr('已載入場景中的安裝：%s（%d 節）')
                   % (info['root'], len(info['chain'])))

    def _rescanF(self):
        """只重掃「場景中已安裝的效果」，不要動下面的鏈清單。

        舊版這裡會連同「目前選取」一起讀進清單，所以使用者選一個物件按掃描，
        看起來像工具「找到」了那個效果（2026-11-13 回報）。
        """
        self._syncInstalledPickerF()
        roots = ts.thGetInstalledTentacleSpringRootsF()
        if roots:
            self._logF(ThLanguage.tr('掃描結果：場景中有 %d 套安裝（下拉可選）')
                       % len(roots))
            return
        self._logF(ThLanguage.tr(
            '掃描結果：場景裡沒有本工具的安裝。清單裡的控制器只是「選取」，還沒安裝；'
            '要裝請按「安裝 / 更新」'), error=True)

    def _removeAllF(self):
        """一次拆掉場景裡所有本工具的安裝。"""
        result = ts.thRemoveAllTentacleSpringsF()
        self._setChainListF([])
        self._root = None
        self.refreshF()
        failed = result.get('failed') or []
        if not result.get('count') and not failed:
            self._logF(ThLanguage.tr('場景裡沒有本工具的安裝'), error=True)
            return
        text = ThLanguage.tr('已移除全部：%d 套' % result['count'])
        if failed:
            text += ThLanguage.tr('（%d 套失敗：%s）') % (
                len(failed), failed[0].get('error'))
        self._logF(text, error=bool(failed))

    def refreshF(self):
        """從場景重新讀一次狀態（不記住任何值）。"""
        installed = ts.thGetInstalledTentacleSpringRootsF()
        selected = cmds.ls(selection=True, long=True) or []
        root = None
        for node in selected:
            if node in installed:
                root = node
                break
        if root is None and installed:
            root = installed[0]
        if root is None and selected:
            root = selected[0]
        self._root = root if root and cmds.objExists(root) else None
        info = ts.thGetTentacleSpringInfoF(self._root) if self._root else None
        self._applyStateF(info, updateChain=True)
        self._syncInstalledPickerF()
        if info:
            self._statusF(self._installedTextF(info))
            self._checkVersionF(info)
            return
        self._statusF(ThLanguage.tr(
            '尚未安裝：選取控制器後按「讀取選取」→「安裝 / 更新」'))
        self._checkVersionF(None)

    def _installedTextF(self, info):
        """「已安裝：…」那一行的文字（純組字串，不寫介面）。"""
        engine = info.get('engine') or {}
        root = info.get('root')
        driver = info.get('driver') or root
        driverText = (driver if driver == root
                      else ThLanguage.tr('%s（上層）') % driver)
        return ThLanguage.tr('已安裝：%d 節 · 驅動來源 %s · tick %d%s') % (
            len(info.get('chain') or []), driverText, engine.get('ticks', 0),
            '· 即時計時器運行中' if engine.get('fastTimer') else '')

    def _applyStateF(self, info, updateChain=True):
        """依安裝資訊刷新介面（參數、啟用狀態、烘焙、驅動來源）。

        狀態列文字由呼叫端決定：這裡不寫，才不會把「抓到 N 節」那類訊息蓋掉。
        ``updateChain=False`` 用於「清單已經是新抓的」，不要被場景安裝資料蓋回去。
        """
        if not info:
            if updateChain:
                self._setChainListF(ts.thGetTentacleSpringChainF(self._root)
                                    if self._root and cmds.objExists(self._root)
                                    else [])
            # 沒安裝時顯示屬性預設值，而不是每個數值框的下限（避免誤會成「參數被改爛」）
            self._syncAttrsF(defaultAttrsF())
            self._setEnabledStateF(False)
            self._bakeInfo = None
            self.bakeLabel.setText('')
            self._setChainGroupStateF(None)
            # 換到一條沒安裝的鏈時要重判驅動來源，否則會留著上一條的字
            self._refreshDriverStateF()
            return None
        self._root = info['root']
        if updateChain:
            self._setChainListF(info['chain'])
        # 舊版安裝沒有新屬性時，顯示預設值而不是滑桿下限（例如最大角速度）
        attrs = dict(defaultAttrsF())
        attrs.update(info.get('attrs') or {})
        self._syncAttrsF(attrs)
        self._setEnabledStateF(True)
        available = info.get('attrs') or {}
        for name, row in self._rows.items():
            row.setEnabled(name in available)
        self._bakeInfo = info.get('bake') or None
        self._syncBakeLabelF()
        self._syncBakeToggleF()
        self._setChainGroupStateF(info)
        self._refreshDriverStateF()
        return info

    def _setChainGroupStateF(self, info):
        """在「控制器」標題後面標出已安裝／未安裝：清單有內容 ≠ 已經裝好。"""
        group = getattr(self, '_chainGroup', None)
        if group is None:
            return
        base = ThLanguage.tr('控制器（依選取順序）')
        if not info:
            group.setTitle(base + ThLanguage.tr('  ·  未安裝'))
            return
        group.setTitle(base + ThLanguage.tr('  ·  已安裝 %d 節')
                       % len(info.get('chain') or []))

    def _checkVersionF(self, info):
        """版本檢查：磁碟上的程式比載入的新、或場景安裝是舊版時，直接講清楚怎麼更新。"""
        notes = []
        stale = thStaleFilesF()
        if stale:
            notes.append(ThLanguage.tr(
                '磁碟上的程式比目前載入的新（%s）：關閉這個視窗→再按 shelf 按鈕；'
                '若還是一樣就重啟 Maya（模組快取）')
                         % ', '.join(os.path.basename(p) for p in stale))
        installVersion = (info or {}).get('version_install')
        if installVersion and installVersion != ts.__version__:
            notes.append(ThLanguage.tr(
                '場景內的安裝是 v%s、程式是 v%s：按「安裝 / 更新」升級（參數會沿用）')
                         % (installVersion, ts.__version__))
        if notes:
            # 版本提示是「怎麼升級」的說明，不是失敗：不要整行轉紅
            self._statusF(self.statusLabel.text() + ' · ' + '／'.join(notes))

    def _syncBakeLabelF(self):
        bake = self._bakeInfo or {}
        # 「尚未烘焙」是狀態說明，不是錯誤：用提示色，兩支工具看起來才一致
        self.bakeLabel.setStyleSheet('color: %s;' % STATUS_COLOR_OK)
        if bake.get('start') is None:
            self.bakeLabel.setText(ThLanguage.tr('尚未烘焙'))
            return
        self.bakeLabel.setText(ThLanguage.tr('已烘焙 %s–%s（%s 格）%s') % (
            int(bake.get('start', 0)), int(bake.get('end', 0)),
            int(bake.get('frames', 0)),
            '· anim layer %s' % bake['layer'] if bake.get('layer') else ''))

    def _syncBakeToggleF(self):
        """烘焙後「啟用跟隨模擬」怎麼作用：烤到動畫層＝靜音那層，烤在 Base＝停用。"""
        check = getattr(self, 'enabledCheck', None)
        if check is None:
            return
        bake = self._bakeInfo or {}
        layer = bake.get('layer')
        if bake.get('start') is None:
            check.setEnabled(True)
            check.setToolTip(ThLanguage.tr('關閉時回到靜止姿態並停止運算'))
            return
        if layer and cmds.objExists(layer) and cmds.nodeType(layer) == 'animLayer':
            muted = bool(cmds.animLayer(layer, query=True, mute=True))
            check.setEnabled(True)
            check.setToolTip(ThLanguage.tr(
                '已烘焙在動畫層 %s：關閉＝靜音這一層（可以再打開），'
                '要真的刪掉請按「清除烘焙」') % layer)
            self._syncing = True
            try:
                check.setChecked(not muted)
            finally:
                self._syncing = False
            return
        check.setEnabled(False)
        check.setToolTip(ThLanguage.tr(
            '已烘焙在 Base 層：動作是關鍵影格，開關不會有作用；'
            '要關掉請按「清除烘焙」，或改烤到獨立 anim layer'))

    def _setChainListF(self, chain):
        self.chainList.clear()
        for index, node in enumerate(chain or []):
            # 顯示用短名；資料存完整路徑（同名節點時才分辨得出是哪一組）
            label = node.rsplit('|', 1)[-1].split(':')[-1]
            if index == 0:
                text = '%02d  %s（屬性）' % (index + 1, label)
            else:
                text = '%02d  %s' % (index + 1, label)
            item = QtWidgets.QListWidgetItem(text)
            item.setData(QtCore.Qt.UserRole, node)
            item.setToolTip(node)
            self.chainList.addItem(item)

    def _syncAttrsF(self, attrs):
        self._syncing = True
        try:
            if 'springEnabled' in attrs:
                self.enabledCheck.setChecked(bool(attrs['springEnabled']))
            for name, row in self._rows.items():
                if name in attrs:
                    row.setValueF(attrs[name])
            mode = int(attrs.get('springAxisMode', 0) or 0)
            index = self.axisCombo.findData(mode)
            if index >= 0:
                self.axisCombo.setCurrentIndex(index)
        finally:
            self._syncing = False

    # ---------------------------------------------------------- 鏈

    def _loadSelectionF(self):
        """讀取選取：一律以**場景目前的選取**重抓（多選＝依選取順序當鏈清單）。

        以前單選時會沿用清單第一節，所以「清單已經有東西」就永遠讀不到新選的
        那一顆，使用者看到的就是「按了不會刷新」（2026-11-13 回報）。
        """
        selected = (cmds.ls(orderedSelection=True, long=True)
                    or cmds.ls(selection=True, long=True) or [])
        if not selected:
            self._logF(ThLanguage.tr('請先在場景選取控制器，再按「讀取選取」'),
                          error=True)
            return
        if len(selected) > 1:
            self._setChainListF(selected)
            self._root = selected[0]
            # 這一條若是已安裝的鏈，參數區要跟著亮起來（清單照舊用剛讀到的）
            info = ts.thGetTentacleSpringInfoF(self._root)
            self._applyStateF(info, updateChain=False)
            warnings = ts.thValidateTentacleSpringChainF(selected)
            if warnings:
                self._logF(ThLanguage.tr('讀到 %d 節，但：%s')
                              % (len(selected), warnings[0]), error=True)
                return
            self._logF(ThLanguage.tr('讀到 %d 節（根：%s），按「安裝 / 更新」')
                          % (len(selected), selected[0]))
            return
        self._loadChainF(selected[0])

    def _loadChainF(self, root=None):
        """沿階層抓一條鏈並刷新清單。

        ``root`` 省略時的順序：場景選取 → 清單第一節（清單是備援，不是首選）。
        """
        if not root:
            selected = cmds.ls(selection=True, long=True) or []
            names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                     for i in range(self.chainList.count())]
            root = selected[0] if selected else (names[0] if names else '')
        if not root or not cmds.objExists(root):
            self._logF(ThLanguage.tr('找不到控制器：%s') % (root or '（空）'), error=True)
            return
        chain = ts.thGetTentacleSpringChainF(root)
        self._setChainListF(chain)
        self._root = chain[0] if chain else root
        info = ts.thGetTentacleSpringInfoF(self._root)
        self._applyStateF(info, updateChain=False)
        if info:
            self._logF(self._installedTextF(info))
            self._checkVersionF(info)
            return
        self._logF(ThLanguage.tr('抓到 %d 節（根：%s），按「安裝 / 更新」')
                      % (len(chain), root))

    def _selectChainF(self):
        names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                 for i in range(self.chainList.count())]
        # 清單可能留著已被刪除／改名的節點：先濾掉，免得 cmds.select 拋錯
        names = [n for n in names if n and cmds.objExists(n)]
        if not names:
            self._logF(ThLanguage.tr('清單裡的控制器都不在場景裡了：按「讀取選取」重抓'),
                          error=True)
            return
        cmds.select(names, replace=True)

    def _extendChainF(self):
        """從清單最後一節往下補齊（使用者只選了前幾節時用）。"""
        names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                 for i in range(self.chainList.count())]
        if not names:
            self._logF(ThLanguage.tr('清單是空的：先「讀取選取」'), error=True)
            return
        tail = ts.thGetTentacleSpringChainF(names[-1])
        merged = names + [c for c in tail[1:] if c not in names]
        self._setChainListF(merged)
        self._refreshDriverStateF()
        self._logF(ThLanguage.tr('已補齊下游：%d 節') % len(merged))

    def _refreshDriverStateF(self):
        """唯讀判定驅動來源，並據此決定烘焙鈕能不能按。"""
        names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                 for i in range(self.chainList.count())]
        if not names:
            self.driverLabel.setText(self._driverTextF(ThLanguage.tr('尚未判定')))
            self.driverLabel.setStyleSheet('color: %s;' % STATUS_COLOR_OK)
            if hasattr(self, 'bakeButton'):
                self.bakeButton.setEnabled(False)
            return
        try:
            info = ts.thResolveTentacleSpringDriverF(names)
        except Exception as exc:
            self.driverLabel.setText(
                self._driverTextF(ThLanguage.tr('判定失敗：%s') % exc))
            self.driverLabel.setStyleSheet('color: %s;' % STATUS_COLOR_ERROR)
            if hasattr(self, 'bakeButton'):
                self.bakeButton.setEnabled(False)
            return
        mode = info.get('mode')
        if mode == 'ancestor':
            text = ThLanguage.tr('上層（%s 的動畫）· %d 節全部寫入') % (
                info.get('detail') or info.get('driver'), len(names))
        elif mode == 'self':
            text = ThLanguage.tr('第 1 節（自己的 key）· 寫後 %d 節') % (len(names) - 1)
        else:
            text = ThLanguage.tr('沒有動作來源（不寫 key、不能烘焙）')
        self.driverLabel.setText(self._driverTextF(text))
        # 一般狀態（含「沒有動作來源」）用提示色，不要像報錯
        self.driverLabel.setStyleSheet('color: %s;' % STATUS_COLOR_OK)
        if hasattr(self, 'bakeButton'):
            installed = bool(self._root and ts.thGetTentacleSpringInfoF(self._root))
            self.bakeButton.setEnabled(installed and mode != 'none')

    def _selectChainItemF(self, item):
        node = item.data(QtCore.Qt.UserRole)
        if node and cmds.objExists(node):
            cmds.select(node, replace=True)

    # ---------------------------------------------------------- 寫入

    def _beginUndoF(self):
        cmds.undoInfo(openChunk=True, chunkName='TentacleSpring')

    def _endUndoF(self):
        try:
            cmds.undoInfo(closeChunk=True)
        except Exception:
            pass

    def _writeF(self, attr, value):
        if self._syncing or not self._root:
            return
        plug = '%s.%s' % (self._root, attr)
        if not cmds.attributeQuery(attr, n=self._root, ex=True):
            return
        self._beginUndoF()
        try:
            cmds.setAttr(plug, float(value))
        finally:
            self._endUndoF()

    def _applyPresetF(self):
        """套用一組情境預設（只改 6 個參數，不動開關與烘焙）。"""
        if not self._root:
            self._logF(ThLanguage.tr('尚未安裝，無法套用預設'), error=True)
            return
        presetId = self.presetCombo.currentData()
        if not presetId:
            return
        self._beginUndoF()
        try:
            result = ts.thApplyTentacleSpringPresetF(self._root, presetId)
        finally:
            self._endUndoF()
        info = ts.thGetTentacleSpringInfoF(self._root) or {}
        self._syncAttrsF(info.get('attrs') or {})
        self._logF(ThLanguage.tr('已套用預設：%s') % result.get('label'))

    def _enabledChangedF(self, checked):
        if self._syncing or not self._root:
            return
        result = ts.thSetTentacleSpringEnabledF(self._root, bool(checked))
        mode = (result or {}).get('mode')
        if mode == 'bake_layer':
            self._logF(ThLanguage.tr('已%s烘焙動畫層：%s') % (
                ThLanguage.tr('取消靜音') if checked
                else ThLanguage.tr('靜音'),
                result.get('layer')))
        elif mode == 'bake_base':
            self._logF(ThLanguage.tr(
                '這個效果已經烘焙在 Base 層，開關不會改變畫面；'
                '要真的關掉請按「清除烘焙」，或下次改烤到獨立 anim layer'),
                error=True)

    def _axisChangedF(self, _index):
        if self._syncing or not self._root:
            return
        value = self.axisCombo.currentData()
        if value is None:
            return
        self._writeF('springAxisMode', int(value))

    # ---------------------------------------------------------- 動作

    def _installF(self):
        names = [self.chainList.item(i).data(QtCore.Qt.UserRole)
                 for i in range(self.chainList.count())]
        if not names:
            selected = (cmds.ls(orderedSelection=True, long=True)
                        or cmds.ls(selection=True, long=True) or [])
            names = selected
            if names:
                self._setChainListF(names)
        if not names or not cmds.objExists(names[0]):
            self._logF(ThLanguage.tr('請先在場景選取控制器，再按「讀取選取」'), error=True)
            return
        try:
            info = ts.thAddTentacleSpringF(names[0], controls=names,
                                           recaptureRest=self.recaptureCheck.isChecked())
        except Exception as exc:
            self._logF(ThLanguage.tr('安裝失敗：%s') % exc, error=True)
            return
        self._setChainListF(info['chain'])
        self.refreshF()
        warnings = [w for w in info.get('warnings') or [] if 'Qt' not in w]
        if warnings:
            self._logF(ThLanguage.tr('已安裝，但要注意：%s') % warnings[0], error=True)
            return
        if self._warnStaticDriverF(info['root']):
            return
        self._logF(ThLanguage.tr('已安裝：%s（%d 節，驅動來源 %s）') % (
            info['root'], len(info['chain']), info['driver']))

    def _warnStaticDriverF(self, root):
        """裝好後先看驅動來源有沒有動作；沒有就講清楚要動哪一節（回傳 True＝有警告）。"""
        try:
            driver = ts.thCheckTentacleSpringDriverF(root)
        except Exception:
            return False
        if driver.get('drives'):
            return False
        source = driver.get('driver') or root
        self._logF(ThLanguage.tr(
            '已安裝，但目前不會有變化：%s 在播放範圍內沒有旋轉（只有平移不算），'
            '在它身上做旋轉（或更上層、且那一層有動畫）才會有跟隨。') % source,
            error=True)
        return True

    def _removeF(self):
        # 只拆「面板這條」：以前 _root 不是安裝的根時會退而拆「第一條已安裝」，
        # 使用者看著 A 的清單按「移除」卻拆掉別條 B。
        info = ts.thGetTentacleSpringInfoF(self._root) if self._root else None
        root = (info or {}).get('root')
        installed = ts.thGetInstalledTentacleSpringRootsF()
        if not root:
            if installed:
                self._logF(ThLanguage.tr(
                    '清單這條沒有安裝；目前安裝的是 %s。選它再按「讀取選取」，'
                    '或在場景選它之後再按「移除」') % '、'.join(installed), error=True)
            else:
                self._logF(ThLanguage.tr('沒有可移除的安裝'), error=True)
            return
        result = ts.thRemoveTentacleSpringF(root)
        self.refreshF()
        self._logF(ThLanguage.tr('已移除：%s（屬性 %d 個、烘焙 %s）') % (
            result.get('root'), len(result.get('attrs') or []),
            '已清' if result.get('clearedBake') else '無'))

    def _resetF(self):
        """重置：清空清單、參數回預設值、狀態列清空（只動面板，不動場景）。

        拆場景裡的安裝是「移除」的工作：這裡刻意不碰它，避免使用者只是想重選
        一條鏈卻把 rig 上的屬性、烘焙全刪掉。
        """
        self._root = None
        self._bakeInfo = None
        self._setChainListF([])
        self._syncAttrsF(defaultAttrsF())
        self._setEnabledStateF(False)
        self.bakeLabel.setText('')
        self.recaptureCheck.setChecked(False)
        self.layerCheck.setChecked(False)
        try:
            self.startSpin.setValue(int(cmds.playbackOptions(q=True, min=True)))
            self.endSpin.setValue(int(cmds.playbackOptions(q=True, max=True)))
        except Exception:
            pass
        self._refreshDriverStateF()   # 清單空了：驅動來源回「尚未判定」、烘焙鈕停用
        self._syncInstalledPickerF()  # 場景裡的安裝沒被動，下拉要留著
        self._logF(ThLanguage.tr(
            '已重置：清單與參數回到預設（場景未變動；要拆安裝請按「移除」）'))

    # ---------------------------------------------------------- 烘焙

    def _bakeF(self):
        if not self._root:
            self._logF(ThLanguage.tr('尚未安裝，無法烘焙'), error=True)
            return
        start = int(self.startSpin.value())
        end = int(self.endSpin.value())
        if end < start:
            self._logF(ThLanguage.tr('影格範圍不對：%s → %s') % (start, end), error=True)
            return
        result = ts.thBakeTentacleSpringF(self._root, start, end,
                                          layer=self.layerCheck.isChecked())
        if not result.get('ok'):
            self._logF(ThLanguage.tr('沒有烘焙：%s') % result.get('message', ''), error=True)
            return
        self.refreshF()
        self._logF(ThLanguage.tr('已烘焙 %s–%s，共 %s 格') % (
            result.get('start'), result.get('end'), result.get('frames')))

    def _clearBakeF(self):
        if not self._root:
            return
        result = ts.thClearTentacleSpringBakeF(self._root)
        self.refreshF()
        self._logF(ThLanguage.tr('已清除烘焙') if result.get('cleared')
                      else ThLanguage.tr('沒有烘焙結果可清'))


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowTentacleSpringWindowF(parent=None):
    """開一扇獨立的觸手跟隨模擬視窗；已經開著就提到前面。"""
    global _WINDOW
    try:
        if _WINDOW is not None and _WINDOW.isVisible():
            # 版本不同＝模組重載後的舊視窗，關掉重建（否則標題永遠停在舊版）
            if _WINDOW.property('tsVersion') != ts.__version__:
                _WINDOW.close()
                _WINDOW.deleteLater()
                _WINDOW = None
            else:
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                _WINDOW.toolBox.refreshF()
                return _WINDOW
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    app = QtWidgets.QApplication.instance()
    if app is not None:
        for widget in app.topLevelWidgets():
            try:
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith('Tentacle Spring')
                        and widget.isVisible()):
                    # 版本不同就是模組重載後的舊視窗：關掉重建，否則標題會一直停在舊版
                    if widget.property('tsVersion') != ts.__version__:
                        widget.close()
                        widget.deleteLater()
                        continue
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    widget.toolBox.refreshF()
                    return widget
            except RuntimeError:
                continue

    window = ThUiOther(ThUiToolBoxTentacleSpring, True, 380, None, parent=parent)
    window.setWindowTitle('Tentacle Spring v%s' % ts.__version__)
    window.setProperty('tsVersion', ts.__version__)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    window.toolBox.startSpin.setValue(int(cmds.playbackOptions(q=True, min=True)))
    window.toolBox.endSpin.setValue(int(cmds.playbackOptions(q=True, max=True)))
    window.toolBox.refreshF()
    window.show()
    _WINDOW = window
    return window


def thCloseTentacleSpringWindowF():
    """關掉所有觸手跟隨視窗（沒開就什麼都不做）。"""
    global _WINDOW
    try:
        if _WINDOW is not None:
            _WINDOW.close()
            _WINDOW.deleteLater()
    except RuntimeError:
        pass
    _WINDOW = None
    app = QtWidgets.QApplication.instance()
    if app is not None:
        for widget in list(app.topLevelWidgets()):
            try:
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith('Tentacle Spring')):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                continue
    _WINDOW = None




