# -*- coding:utf-8 -*-
r"""髮片轉曲線 UI：ThUiOther 獨立小視窗 ＋ 可併進 ThUiMain 的 toolbox 類別。

這個檔案只負責「介面與參數收集」，幾何全部在 ``thHairCard2Curve.py``，
不重複實作；介面也不自行記住結果，摘要一律來自核心回傳的統計。

兩種用法
--------
A) 獨立浮動視窗（給別人測試用）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thHairCard2CurveUI as ui
    ui.thShowHairCard2CurveWindowF()

    # 也可以做成 shelf 按鈕，安裝檔 install_hairCard2Curve.py 就是走這條。

B) 併進主工具列（模組化）::

    在 ``rig/ui/main.py`` 的 ``toolBoxListF()`` 加一行::

        from thRigToolsFiles.thHairCard2CurveUI import ThUiToolBoxHairCard2Curve
        widgetList.append(ThUiToolBoxHairCard2Curve(layout, False))

    就會跟其他工具一樣出現在 ThUiMain 的分頁裡，右上角 ``+`` 可另外開成小視窗。

設計原則
--------
* 只依賴 ``thHairCard2Curve`` 的兩個公開函式，不碰內部私有函式。
* 選項與核心的預設值一模一樣（12 點、最短 3.0、Y 當根、SCALP_grow），
  按下去什麼都不用改就是工具驗證過的那組參數。
* 轉換本身是核心的事：一次 undo、進度視窗、群組去重都在那邊，
  UI 只負責把參數傳進去、把每個 mesh 的摘要列出來。
"""

import maya.cmds as cmds

try:  # 以套件成員載入（建議）
    from . import thHairCard2Curve as h2c
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    import thHairCard2Curve as h2c

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtWidgets,
        ThLanguage,
        ThUiAppPushButton,
        ThUiComboBox,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiPlainTextEdit,
        ThUiSpinBox,
        ThUiToolBox,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認 ThRigTools 資料夾在 sys.path 裡，且 thRigToolsFiles\\rig\\ui\\ '
        '完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxHairCard2Curve',
    'thShowHairCard2CurveWindowF',
    'thCloseHairCard2CurveWindowF',
]

#: 狀態列顏色（全專案一致）
STATUS_COLOR_OK = 'rgb(150,200,170)'
STATUS_COLOR_ERROR = 'rgb(220,150,140)'

#: 髮根方向下拉：值就是核心的 orient 參數
ORIENT_ITEMS = (
    ('y', 'Y 較高的一端（建議）'),
    ('scalp', '離 scalp 近的一端'),
    ('none', '不調整'),
)

WINDOW_TITLE = 'Hair Card 2 Curve'


class ThUiToolBoxHairCard2Curve(ThUiToolBox):
    """髮片轉曲線工具箱：可獨立成一扇窗，也可直接放進 ThUiMain 的分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(label=ThLanguage.tr('髮片轉曲線 Hair Card 2 Curve'), check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)

        #: 只含「標籤＋欄位」兩件式、沒有數值框的列：標籤要能跟著整列變灰
        self._fieldLabels = []
        self._buildUiF()

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionSectionF()
        self._actionSectionF()
        self._statusSectionF()
        self._resultSectionF()
        self._alignFieldLabelsF()

    def _rowF(self, layout, labelText, widget, stretch=True):
        """一列：右對齊標籤 ＋ 欄位。``stretch=False`` 給固定寬度的數值框。"""
        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(row)
        label = ThUiFieldLabel(ThLanguage.tr(labelText))
        self._fieldLabels.append(label)
        row.addWidget(label)
        row.addWidget(widget, 1 if stretch else 0)
        return row

    def _optionSectionF(self):
        group = QtWidgets.QGroupBox(ThLanguage.tr('轉換選項'))
        outer = QtWidgets.QVBoxLayout()
        outer.setContentsMargins(
            ThUiConfig.pxF(4), ThUiConfig.pxF(4),
            ThUiConfig.pxF(4), ThUiConfig.pxF(4))
        outer.setSpacing(2 * ThUiConfig.pxSize)
        group.setLayout(outer)
        self.layout.addWidget(group)

        self.samplesSpin = ThUiSpinBox(h2c.DEFAULT_SAMPLES, 4, 60)
        self.samplesSpin.setFixedWidth(int(58 * ThUiConfig.pxSize))
        self.samplesSpin.setToolTip(ThLanguage.tr(
            '每條曲線的 CV 數。點數少＝曲線輕、XGen 好操作；'
            '點數多＝貼合卡片。預設 12（驗證過的設定）'))
        self._rowF(outer, '每條點數', self.samplesSpin, stretch=False)

        self.minLenSpin = ThUiDoubleSpinBox(
            h2c.DEFAULT_MIN_LEN, 0.0, 10000.0, 2)
        self.minLenSpin.setSingleStep(0.5)
        self.minLenSpin.setFixedWidth(int(58 * ThUiConfig.pxSize))
        self.minLenSpin.setToolTip(ThLanguage.tr(
            '比這個長度短的卡片直接跳過（場景單位）。0＝全部收；'
            '預設 3.0 是拿來濾掉斷面／碎片的'))
        self._rowF(outer, '最短長度', self.minLenSpin, stretch=False)

        self.orientCombo = ThUiComboBox()
        for value, text in ORIENT_ITEMS:
            self.orientCombo.addItem(ThLanguage.tr(text), value)
        self.orientCombo.setToolTip(ThLanguage.tr(
            '哪一端當髮根。Y＝Y 較高的一端（往上長的頭髮）；'
            'scalp＝離 scalp 物件近的一端；不調整＝保持幾何推導的順序'))
        self._rowF(outer, '髮根方向', self.orientCombo)

        scalpRow = QtWidgets.QHBoxLayout()
        scalpRow.setContentsMargins(0, 0, 0, 0)
        scalpRow.setSpacing(2 * ThUiConfig.pxSize)
        outer.addLayout(scalpRow)
        label = ThUiFieldLabel(ThLanguage.tr('scalp 物件'))
        self._fieldLabels.append(label)
        scalpRow.addWidget(label)
        self.scalpEdit = QtWidgets.QLineEdit(h2c.DEFAULT_SCALP)
        self.scalpEdit.setToolTip(ThLanguage.tr(
            '給「離 scalp 近的一端」用的生長面；場景裡沒有這個物件時'
            '會退回用 Y 判斷。可以在場景選好物件再按「取選取」'))
        scalpRow.addWidget(self.scalpEdit, 1)
        pickButton = ThUiAppPushButton(ThLanguage.tr('取選取'))
        pickButton.setToolTip(ThLanguage.tr('把目前選取的第一個物件填進來'))
        pickButton.clicked.connect(self._pickScalpF)
        scalpRow.addWidget(pickButton)

        self.prefixEdit = QtWidgets.QLineEdit('')
        self.prefixEdit.setPlaceholderText(ThLanguage.tr('留空＝mesh 名第一個底線前的字'))
        self.prefixEdit.setToolTip(ThLanguage.tr(
            '曲線前綴：留空的話 Bangs02_lod0_mesh 會變成 Bangs02_guide_01'))
        self._rowF(outer, '檔名前綴', self.prefixEdit)

    def _actionSectionF(self):
        row = QtWidgets.QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(2 * ThUiConfig.pxSize)
        self.layout.addLayout(row)

        self.runButton = ThUiAppPushButton(ThLanguage.tr('轉換選取'))
        self.runButton.setToolTip(ThLanguage.tr(
            '把選取的髮片 mesh 一次轉成曲線（一張卡片一條，'
            '輸出到 <mesh>_NURBS_grp；一次 undo 可全部還原）'))
        self.runButton.clicked.connect(self._runF)
        row.addWidget(self.runButton)

        self.resetButton = ThUiAppPushButton(ThLanguage.tr('重置'))
        self.resetButton.setToolTip(ThLanguage.tr(
            '選項回到預設值、清空摘要；只重置這個面板，場景裡的曲線不會被刪'))
        self.resetButton.clicked.connect(self._resetF)
        row.addWidget(self.resetButton)

    def _statusSectionF(self):
        self.statusLabel = ThUiLabelAnnotation('')
        self.statusLabel.setWordWrap(True)
        # 狀態訊息帶完整節點名（沒有空白、wordWrap 斷不開）：不能讓它用
        # 自己的最小寬決定版面寬度，否則面板會被那串字撐開。
        self.statusLabel.setMinimumWidth(0)
        self.statusLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.statusLabel)
        self._statusF(ThLanguage.tr('選取髮片 mesh（可多選）後按「轉換選取」。'))

    def _resultSectionF(self):
        self.resultEdit = ThUiPlainTextEdit()
        self.resultEdit.setReadOnly(True)
        self.resultEdit.setFixedHeight(ThUiConfig.pxF(110))
        self.resultEdit.setToolTip(ThLanguage.tr('每個 mesh 的轉換摘要（完成後才有內容）'))
        self.layout.addWidget(self.resultEdit)

        note = ThUiLabelAnnotation(ThLanguage.tr(
            '輸出：<mesh>_NURBS_grp 內含 <prefix>_guide_##；'
            '重跑時舊群組已有內容就改用 _NURBS_grp1／2…，不會疊進舊資料。'))
        self.layout.addWidget(note)

    def _alignFieldLabelsF(self):
        """所有標籤共用一個欄寬（量測而來），冒號才會排成一條線。"""
        labels = self._fieldLabels
        if not labels:
            return
        width = 0
        for label in labels:
            metrics = label.fontMetrics()
            advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
            width = max(width, advance(label.text()))
        width = max(width, ThUiConfig.fieldLabelWidth * ThUiConfig.pxSize)
        width += 3 * ThUiConfig.pxSize          # QSS 的 padding-right
        for label in labels:
            label.setFixedWidth(width)

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        # 顯示後字型才定案，寬度重算一次（只做一次）
        if not getattr(self, '_fieldWidthsAligned', False):
            self._alignFieldLabelsF()
            self._fieldWidthsAligned = True

    # ---------------------------------------------------------- 操作

    def _pickScalpF(self):
        selected = cmds.ls(selection=True) or []
        if not selected:
            self._statusF(ThLanguage.tr('先在場景選一個 scalp 物件。'), error=True)
            return
        self.scalpEdit.setText(selected[0].split('|')[-1])
        self._statusF(ThLanguage.tr('scalp 物件設為 %s') % selected[0])

    def _resetF(self):
        self.samplesSpin.setValue(h2c.DEFAULT_SAMPLES)
        self.minLenSpin.setValue(h2c.DEFAULT_MIN_LEN)
        self.orientCombo.setCurrentIndex(0)
        self.scalpEdit.setText(h2c.DEFAULT_SCALP)
        self.prefixEdit.setText('')
        self.resultEdit.clear()
        self._statusF(ThLanguage.tr('已重置選項（場景內容沒有動）'))

    def _runF(self):
        if not (cmds.ls(selection=True) or []):
            self._statusF(ThLanguage.tr(
                '沒有選取。請先選要轉換的髮片 mesh（可多選）。'), error=True)
            return
        samples = int(self.samplesSpin.value())
        minLen = float(self.minLenSpin.value())
        orient = self.orientCombo.currentData() or 'y'
        scalp = (self.scalpEdit.text() or '').strip()
        prefix = (self.prefixEdit.text() or '').strip() or None
        self._statusF(ThLanguage.tr('轉換中…（%d 個選取物件）')
                      % len(cmds.ls(selection=True) or []))
        try:
            results = h2c.thConvertSelectedHairCardsF(
                samples=samples, min_len=minLen, orient=orient,
                scalp=scalp, prefix=prefix)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._statusF(ThLanguage.tr('轉換失敗：%s') % exc, error=True)
            return
        if not results:
            self._statusF(ThLanguage.tr('選取裡沒有可轉換的 poly mesh。'), error=True)
            return
        self._setSummaryF(results)
        curves = sum(item['curves'] for item in results)
        skipped = sum(item['skipped'] for item in results)
        self._statusF(ThLanguage.tr('完成：%d 個 mesh、共 %d 條曲線（跳過 %d 張卡片）')
                      % (len(results), curves, skipped))

    def _setSummaryF(self, results):
        """把核心回傳的統計寫進摘要欄（一個 mesh 兩行：身分＋數字）。"""
        lines = []
        for index, stats in enumerate(results, 1):
            lines.append('%02d  %s  →  %s' % (
                index, stats['mesh'], stats['group']))
            lines.append(
                '     %d 條（跳過 %d）、長度 %.2f~%.2f、'
                '離卡面 中位 %.2f / 最大 %.2f' % (
                    stats['curves'], stats['skipped'],
                    stats['length_min'], stats['length_max'],
                    stats['offset_median'], stats['offset_max']))
        lines.append('')
        lines.append('合計：%d 個 mesh、%d 條曲線' % (
            len(results), sum(item['curves'] for item in results)))
        self.resultEdit.setPlainText('\n'.join(lines))

    def _statusF(self, text, error=False):
        text = text or ''
        self.statusLabel.setText(text)
        self.statusLabel.setToolTip(text)
        self.statusLabel.setStyleSheet(
            'color: %s;' % (STATUS_COLOR_ERROR if error else STATUS_COLOR_OK))


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowHairCard2CurveWindowF(parent=None):
    """開一扇獨立的髮片轉曲線視窗；已經開著就提到前面。"""
    global _WINDOW
    try:
        if _WINDOW is not None and _WINDOW.isVisible():
            # 版本不同＝模組重載後的舊視窗，關掉重建（否則標題永遠停在舊版）
            if _WINDOW.property('h2cVersion') != h2c.__version__:
                _WINDOW.close()
                _WINDOW.deleteLater()
                _WINDOW = None
            else:
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                return _WINDOW
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    app = QtWidgets.QApplication.instance()
    if app is not None:
        for widget in app.topLevelWidgets():
            try:
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)
                        and widget.isVisible()):
                    if widget.property('h2cVersion') != h2c.__version__:
                        widget.close()
                        widget.deleteLater()
                        continue
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    return widget
            except RuntimeError:
                continue

    window = ThUiOther(ThUiToolBoxHairCard2Curve, True, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, h2c.__version__))
    window.setProperty('h2cVersion', h2c.__version__)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    window.show()
    _WINDOW = window
    return window


def thCloseHairCard2CurveWindowF():
    """關掉所有髮片轉曲線視窗（沒開就什麼都不做）。"""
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
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                continue
    _WINDOW = None
