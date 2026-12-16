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

    # shelf 按鈕由主工具 install.py 安裝（主工具「通用」分頁內建本工具）。

B) 併進主工具列（模組化）::

    在 ``rig/ui/main.py`` 的 ``toolBoxListF()`` 加一行::

        from thRigToolsFiles.thHairCard2CurveUI import ThUiToolBoxHairCard2Curve
        widgetList.append(ThUiToolBoxHairCard2Curve(layout, False))

    就會跟其他工具一樣出現在 ThUiMain 的分頁裡，右上角 ``+`` 可另外開成小視窗。

版面全部走 ``rig/ui/`` 的框架（跟 ``ThUiToolBoxSelectType`` 同一套）
------------------------------------------------------------------------
* 區段：``thUiSectionF(self.layout, 標題)`` → ``ThUiFrameGrp``／``QGroupBox``，
  標題置中由共用 QSS 決定，這裡不覆寫任何樣式。
* 表單：``ThUiFormLayout``（右對齊標籤 + ``AllNonFixedFieldsGrow``），
  每一列 ``setWidget(LabelRole, QLabel(...))`` ＋ ``setWidget(FieldRole, ...)``。
  標籤的「冒號線」對齊（右緣），不是左緣——這是其他工具看起來一致的原因。
* scalp 列：欄位是一個組合控件（``QHBoxLayout``：唯讀 line edit ＋ ``用選取``
  小按鈕），做法同 ``ThUiToolBoxSelectType`` 的 ``customType`` 列。
* 按鈕：``thUiButtonF``／``thUiButtonRowF``。
* 日誌：框架的 ``ThUiPlainTextEdit``（不另外包子類），高度用
  ``setMaximumHeight`` 封頂、``Expanding`` 撐開。
* 間距與尺寸：一律 ``ThUiConfig.pxSize``／``ThUiConfig.pxF()``。
"""

import re

import maya.cmds as cmds

try:  # 以套件成員載入（建議）
    from . import thHairCard2Curve as h2c
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    import thHairCard2Curve as h2c

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThLanguage,
        ThUiComboBox,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiPlainTextEdit,
        ThUiSpinBox,
        ThUiToolBox,
        thUiButtonF,
        thUiButtonRowF,
        thUiSectionF,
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

#: 髮根方向下拉：值就是核心的 orient 參數。
#: 文字刻意短（窄到 304px 的欄位也放得下，不會被裁掉），完整說明在 tooltip；
#: 字串包 QT_TRANSLATE_NOOP 是為了讓 lupdate 掃得到（repo 既有慣例），
#: 真正的翻譯發生在 addItem 時的 ThLanguage.tr。
ORIENT_ITEMS = (
    ('y', QtCore.QT_TRANSLATE_NOOP('ThLanguage', 'Y 較高（建議）')),
    ('scalp', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '靠近 scalp')),
    ('none', QtCore.QT_TRANSLATE_NOOP('ThLanguage', '不調整')),
)

WINDOW_TITLE = 'Hair Card 2 Curve'

#: 日誌框高度（邏輯像素，套用時走 ThUiConfig.pxF）：
#: 最小＝看得出一行結果；最大＝封頂，避免空的時候吃掉整個視窗。
LOG_MIN_HEIGHT = 96
LOG_MAX_HEIGHT = 400


class ThUiToolBoxHairCard2Curve(ThUiToolBox):
    """髮片轉曲線工具箱：可獨立成一扇窗，也可直接放進 ThUiMain 的分頁。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        # 標題只留「髮片轉曲線」：主工具內容寬約 281px，舊的雙語長標題
        # 「髮片轉曲線 Hair Card 2 Curve」本身最小寬 283px，會溢出 2px。
        # 英文介面由翻譯顯示完整 "Hair Card 2 Curve"（約 100px），仍不超寬。
        super().__init__(label=ThLanguage.tr('髮片轉曲線'), check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        #: 使用者手動按過「用選取」後，showEvent 不可再覆蓋 scalp 欄位
        self._scalpUserTouched = False
        self._buildUiF()

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._formSectionF()
        self._actionSectionF()
        self._curveEndpointSectionF()
        self._statusSectionF()
        self._resultSectionF()
        self._helpSectionF()
        self._alignRowHeightsF()
        self._syncScalpFromSelectionF()

    def _formSectionF(self):
        """參數表：thUiSectionF（標題置中）＋ ThUiFormLayout 的兩欄表單。"""
        grpBox, layout1 = thUiSectionF(self.layout, ThLanguage.tr('轉換選項'))

        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        self.formLayout = layout2

        # 1) 每條點數（spin box）
        layout2.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('每條點數:')))
        self.samplesSpin = ThUiSpinBox(h2c.DEFAULT_SAMPLES, 4, 60)
        self.samplesSpin.setToolTip(ThLanguage.tr(
            '每條曲線的 CV 數。點數少＝曲線輕、XGen 好操作；'
            '點數多＝貼合卡片。預設 12（驗證過的設定）'))
        layout2.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.samplesSpin)

        # 2) 最短長度（double spin box）
        layout2.setWidget(1, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('最短長度:')))
        self.minLenSpin = ThUiDoubleSpinBox(
            h2c.DEFAULT_MIN_LEN, 0.0, 10000.0, 2)
        self.minLenSpin.setSingleStep(0.5)
        self.minLenSpin.setToolTip(ThLanguage.tr(
            '比這個長度短的卡片直接跳過（場景單位）。0＝全部收；'
            '預設 3.0 是拿來濾掉斷面／碎片的'))
        layout2.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.minLenSpin)

        # 3) 髮根方向（下拉）
        layout2.setWidget(2, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('髮根方向:')))
        self.orientCombo = ThUiComboBox()
        for value, text in ORIENT_ITEMS:
            self.orientCombo.addItem(ThLanguage.tr(text), value)
        # 下拉的內容很長：不要讓它用最長的字串去撐最小寬（否則窄視窗被撐開）
        self.orientCombo.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.orientCombo.setMinimumContentsLength(8)
        self.orientCombo.setToolTip(ThLanguage.tr(
            '哪一端當髮根。Y＝Y 較高的一端（往上長的頭髮）；'
            'scalp＝離 scalp 物件近的一端；不調整＝保持幾何推導的順序'))
        layout2.setWidget(2, QtWidgets.QFormLayout.FieldRole, self.orientCombo)

        # 4) scalp 物件：欄位是一個組合控件（唯讀 line edit ＋ 用選取），
        #    做法同 ThUiToolBoxSelectType 的 customType 列。
        layout2.setWidget(3, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('scalp 物件:')))
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(3, QtWidgets.QFormLayout.FieldRole, layout3)
        self.scalpEdit = QtWidgets.QLineEdit(h2c.DEFAULT_SCALP)
        # 這裡存的是物件名稱，不是自由輸入：唯讀，只能由「用選取」或開窗同步填入
        self.scalpEdit.setReadOnly(True)
        self.scalpEdit.setToolTip(ThLanguage.tr(
            '給「靠近 scalp」用的生長面；場景裡沒有這個物件時會退回用 Y 判斷'))
        layout3.addWidget(self.scalpEdit, 55)
        # 不給 stretch：按鈕維持自己的寬度（36px 文字 + padding），不隨視窗變寬
        self.pickButton = thUiButtonF(
            layout3, ThLanguage.tr('用選取'), self._pickScalpF)
        self.pickButton.setToolTip(ThLanguage.tr('把目前選取的物件填入欄位'))
        # 窄、不撐高列：寬度用 pxSize 給下限，垂直維持 Fixed
        self.pickButton.setMinimumWidth(ThUiConfig.pxF(36))
        self.pickButton.setSizePolicy(
            QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Fixed)

        # 5) 檔名前綴（line edit；提示在 placeholder，不是欄位的值）
        layout2.setWidget(4, QtWidgets.QFormLayout.LabelRole,
                          QtWidgets.QLabel(ThLanguage.tr('檔名前綴:')))
        self.prefixEdit = QtWidgets.QLineEdit('')
        self.prefixEdit.setPlaceholderText(ThLanguage.tr('留空＝mesh 名'))
        self.prefixEdit.setToolTip(ThLanguage.tr(
            '曲線前綴：留空＝用 mesh 名第一個底線前的字，'
            'Bangs02_lod0_mesh 會變成 Bangs02_guide_01'))
        layout2.setWidget(4, QtWidgets.QFormLayout.FieldRole, self.prefixEdit)

    def _actionSectionF(self):
        _, buttons = thUiButtonRowF(self.layout, [
            (ThLanguage.tr('轉換選取'), self._runF, 1),
            (ThLanguage.tr('重置'), self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        # 次要動作只佔自己的寬度：sizeHint（30px）會讓文字貼著按鈕邊緣，
        # 補到 48px 當左右留白；主要動作吃 stretch，整列右緣不變。
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        self.runButton.setToolTip(ThLanguage.tr(
            '把選取的髮片 mesh 一次轉成曲線（一張卡片一條，'
            '輸出到 <mesh>_NURBS_grp；一次 undo 可全部還原）'))
        self.resetButton.setToolTip(ThLanguage.tr(
            '選項回到預設值、清空摘要；只重置這個面板，場景裡的曲線不會被刪'))

    def _curveEndpointSectionF(self):
        """曲線端點選取：把目前選取的 NURBS 曲線換成頭／尾 CV。"""
        grpBox, layout = thUiSectionF(
            self.layout, ThLanguage.tr('曲線頂點選取'))
        self.curveEndpointSection = grpBox
        _, buttons = thUiButtonRowF(layout, [
            (ThLanguage.tr('選取頭頂點'),
             lambda: self._selectCurveEndpointF(h2c.CURVE_END_HEAD), 1),
            (ThLanguage.tr('選取尾頂點'),
             lambda: self._selectCurveEndpointF(h2c.CURVE_END_TAIL), 1),
        ])
        self.selectHeadButton, self.selectTailButton = buttons
        self.selectHeadButton.setToolTip(ThLanguage.tr(
            '把已選取 NURBS 曲線的選取轉成每條曲線的第一個 CV（頭頂點），'
            '可立刻移動或縮放'))
        self.selectTailButton.setToolTip(ThLanguage.tr(
            '把已選取 NURBS 曲線的選取轉成每條曲線的最後一個 CV（尾頂點），'
            '可立刻移動或縮放'))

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
        # 空的時候看得出來「這裡是結果」，不是一個吃掉半個視窗的黑洞
        self.resultEdit.setPlaceholderText(ThLanguage.tr('尚無結果'))
        self.resultEdit.setMinimumHeight(ThUiConfig.pxF(LOG_MIN_HEIGHT))
        # 框架的 QPlainTextEdit sizeHint 偏高（約 200px）：封頂，不讓它撐高視窗
        self.resultEdit.setMaximumHeight(ThUiConfig.pxF(LOG_MAX_HEIGHT))
        self.resultEdit.setSizePolicy(
            QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.resultEdit.setToolTip(ThLanguage.tr('每個 mesh 的轉換摘要（完成後才有內容）'))
        # stretch=1：視窗變高時由它吸收，而不是留下空白
        self.layout.addWidget(self.resultEdit, 1)

    def _helpSectionF(self):
        # 刻意簡短：預設寬 380 與 -20%（304）都只佔固定的幾行，底邊不會被切掉
        self.helpLabel = ThUiLabelAnnotation(ThLanguage.tr(
            '輸出 <mesh>_NURBS_grp／<prefix>_guide_##，重跑改 _NURBS_grp1…'))
        self.helpLabel.setWordWrap(True)
        self.helpLabel.setMinimumWidth(0)
        self.helpLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.helpLabel, 0)

    # ---------------------------------------------------------- 版面收尾

    def _alignRowHeightsF(self):
        """所有欄位同高：QFormLayout 的列高是「該列最高控件」，高度不一就會跳行。

        高度用控件自己的 sizeHint 取最大值（不是寫死像素），spin box 比 line
        edit 高一點時其他列跟上，列距才會一致。
        """
        fields = (self.samplesSpin, self.minLenSpin, self.orientCombo,
                  self.scalpEdit, self.prefixEdit)
        height = max(field.sizeHint().height() for field in fields)
        for field in fields:
            field.setFixedHeight(height)
        # 按鈕跟著欄位同高，才不會把 scalp 那一列撐高
        self.pickButton.setFixedHeight(height)
        self._fitWrappedLabelF(self.helpLabel)
        self._fitWrappedLabelF(self.statusLabel)

    def _fitWrappedLabelF(self, label):
        """wordWrap 的 QLabel 在版面定寬後，把最小高度補到實際換行需要的高度。"""
        width = label.width()
        if width <= 0:
            return
        need = label.heightForWidth(width)
        if need > 0 and label.minimumHeight() != need:
            label.setMinimumHeight(need)

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        # QSS 的字型／padding 要等第一次 polish 才定案，寬高在這裡重算一次
        self._alignRowHeightsF()
        # 只有在獨立視窗、欄位仍是預設值且使用者沒手動設定過時才自動填 scalp；
        # 嵌入主工具切分頁或已手動設定時不可覆蓋。
        self._syncScalpFromSelectionF()

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        # 視窗變窄 → 說明文字多一行；先補高度，不然視窗底邊會切字
        self._fitWrappedLabelF(self.helpLabel)
        self._fitWrappedLabelF(self.statusLabel)

    # ---------------------------------------------------------- 操作

    def _isStandaloneF(self):
        """是否屬於獨立視窗（ThUiOther）；嵌入主工具時回 False。"""
        parent = self.parentWidget()
        if parent is None:
            return True
        try:
            return isinstance(self.window(), ThUiOther)
        except Exception:
            return False

    def _looksLikeHairCardF(self, node):
        """合理判斷選取的是不是髮片 mesh（單選時不該把髮片本身填成 scalp）。"""
        leaf = node.rsplit('|', 1)[-1].split(':')[-1].lower()
        if any(token in leaf for token in ('hair', 'card', 'bang', 'fringe',
                                           'guide', 'nurbs')):
            return True
        if re.search(r'_lod\d+', leaf):
            return True
        try:
            bbox = cmds.exactWorldBoundingBox(node)
            dims = sorted([bbox[3] - bbox[0], bbox[4] - bbox[1],
                           bbox[5] - bbox[2]])
            # 扁平薄片（卡片）→ 不當 scalp；polySphere 等頭部 mesh 三軸接近不會中
            if dims[2] > 1e-6 and dims[0] < 0.25 * dims[2]:
                return True
        except Exception:
            pass
        return False

    def _syncScalpFromSelectionF(self):
        """獨立視窗初次開啟且欄位仍為預設時，把單一 scalp 選取自動填進欄位。"""
        if self._scalpUserTouched:
            return
        if not self._isStandaloneF():
            return
        current = (self.scalpEdit.text() or '').strip()
        if current not in ('', h2c.DEFAULT_SCALP):
            return
        selected = cmds.ls(selection=True, long=True) or []
        if len(selected) != 1:
            return
        node = selected[0]
        try:
            if cmds.nodeType(node) == 'mesh':
                return
        except Exception:
            return
        if self._looksLikeHairCardF(node):
            return
        self.scalpEdit.setText(node.split('|')[-1])

    def _pickScalpF(self):
        selected = cmds.ls(selection=True, long=True) or []
        if not selected:
            self._statusF(ThLanguage.tr('先在場景選一個 scalp 物件。'), error=True)
            return
        self._scalpUserTouched = True
        self.scalpEdit.setText(selected[0].split('|')[-1])
        self._statusF(ThLanguage.tr('scalp 物件設為 %s') % selected[0])

    def _resetF(self):
        self._scalpUserTouched = False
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
        curves = sum(item.get('curves', 0) for item in results)
        skipped = sum(item.get('skipped', 0) for item in results)
        failed = [item for item in results if item.get('error')]
        if failed:
            self._statusF(ThLanguage.tr(
                '完成：%d 個 mesh（成功 %d、失敗 %d）、共 %d 條曲線（跳過 %d 張卡片）')
                % (len(results), len(results) - len(failed), len(failed),
                   curves, skipped), error=True)
        else:
            self._statusF(ThLanguage.tr('完成：%d 個 mesh、共 %d 條曲線（跳過 %d 張卡片）')
                          % (len(results), curves, skipped))

    def _selectCurveEndpointF(self, end):
        """工具列「選取頭頂點／尾頂點」：呼叫核心把選取換成端點 CV。"""
        try:
            targets = h2c.thSelectCurveEndpointCVsF(end=end)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._statusF(ThLanguage.tr('選取頂點失敗：%s') % exc, error=True)
            return
        if not targets:
            self._statusF(ThLanguage.tr(
                '選取裡沒有 NURBS 曲線（原本的選取沒有變更）。'), error=True)
            return
        if end == h2c.CURVE_END_TAIL:
            self._statusF(
                ThLanguage.tr('已選取 %d 條曲線的尾頂點。') % len(targets))
        else:
            self._statusF(
                ThLanguage.tr('已選取 %d 條曲線的頭頂點。') % len(targets))

    def _setSummaryF(self, results):
        """把核心回傳的統計寫進摘要欄（一個 mesh 兩行：身分＋數字）。"""
        lines = []
        for index, stats in enumerate(results, 1):
            if stats.get('error'):
                lines.append(ThLanguage.tr('%02d  %s  →  失敗') % (
                    index, stats.get('mesh')))
                lines.append(ThLanguage.tr('     %s') % stats.get('error'))
                continue
            lines.append(ThLanguage.tr('%02d  %s  →  %s') % (
                index, stats.get('mesh'), stats.get('group')))
            lines.append(ThLanguage.tr(
                '     %d 條（跳過 %d）、長度 %.2f~%.2f、'
                '離卡面 中位 %.2f / 最大 %.2f') % (
                    stats.get('curves', 0), stats.get('skipped', 0),
                    stats.get('length_min', 0.0), stats.get('length_max', 0.0),
                    stats.get('offset_median', 0.0), stats.get('offset_max', 0.0)))
        lines.append('')
        failed = len([item for item in results if item.get('error')])
        if failed:
            lines.append(ThLanguage.tr('合計：%d 個 mesh（失敗 %d）、%d 條曲線') % (
                len(results), failed,
                sum(item.get('curves', 0) for item in results)))
        else:
            lines.append(ThLanguage.tr('合計：%d 個 mesh、%d 條曲線') % (
                len(results), sum(item.get('curves', 0) for item in results)))
        self.resultEdit.setPlainText('\n'.join(lines))

    def _statusF(self, text, error=False):
        text = text or ''
        self.statusLabel.setText(text)
        self.statusLabel.setToolTip(text)
        self.statusLabel.setStyleSheet(
            'color: %s;' % (STATUS_COLOR_ERROR if error else STATUS_COLOR_OK))
        self._fitWrappedLabelF(self.statusLabel)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowHairCard2CurveWindowF(parent=None):
    """開一扇獨立的髮片轉曲線視窗；已經開著就提到前面。"""
    global _WINDOW
    try:
        if _WINDOW is not None:
            # 使用者按 X 關閉後 _WINDOW 仍指向隱藏視窗：下次開窗要清掉重建
            if (_WINDOW.isVisible()
                    and _WINDOW.property('h2cVersion') == h2c.__version__):
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                _WINDOW.toolBox._syncScalpFromSelectionF()
                return _WINDOW
            _WINDOW.close()
            _WINDOW.deleteLater()
            _WINDOW = None
    except RuntimeError:  # C++ 物件已被 Maya 回收
        _WINDOW = None

    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if not (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    continue
                if (widget.isVisible()
                        and widget.property('h2cVersion') == h2c.__version__):
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    widget.toolBox._syncScalpFromSelectionF()
                    return widget
                # 舊版或已關閉的隱藏實例：清掉，避免殘留
                widget.close()
                widget.deleteLater()
            except RuntimeError:
                continue

    # ifSpacerItem=False：這是短表單，不需要捲軸；最後的空白不佔位，
    # 視窗變高時由日誌框吸收（見 _resultSectionF 的 stretch）。
    window = ThUiOther(ThUiToolBoxHairCard2Curve, False, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, h2c.__version__))
    window.setProperty('h2cVersion', h2c.__version__)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 視窗標題已經寫著工具名：獨立視窗不再重複一條同名的標題列
    # （ThUiMain 裡仍保留可收合的標題列）
    top.hide()
    # 視窗變高時讓工具箱跟著長，日誌框才吸得到多出來的空間
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    if app is not None:
        app.processEvents()
    # 版面定寬後再算一次高度：說明文字換行後的高度才算得準
    try:
        box = window.toolBox
        box._alignRowHeightsF()
        window.setSizeF()
        # 開窗時日誌框只留最小高度：框架 QPlainTextEdit 的 sizeHint 約 200px，
        # 照 hint 開窗會讓空日誌框吃掉四成高度；視窗變高時它會再長（到上限）。
        log = box.resultEdit
        extra = log.sizeHint().height() - log.minimumHeight()
        if extra > 0:
            window.resize(window.width(), max(window.minimumHeight(),
                                             window.height() - extra))
        # 留一行換行的餘裕：狀態訊息變長（例如顯示錯誤）時還有空間，
        # 不會把底下的說明文字擠出視窗
        window.resize(window.width(), window.height() + ThUiConfig.pxF(14))
    except RuntimeError:
        pass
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
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                # 只收獨立視窗（ThUiOther）；主工具內嵌的實例不是頂層視窗，不會被關掉
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                continue
    _WINDOW = None
