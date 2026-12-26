# -*- coding:utf-8 -*-
r"""XGen 髮絲穿插頭皮校正 UI（thXGenScalpClearanceUI）。

用途
----
提供 ``ThUiToolBoxXGenScalpClearance`` 與獨立 ``ThUiOther`` 原型視窗
``thShowXGenScalpClearanceWindowF()``：選碰撞頭皮 mesh、選處理範圍（全場景
支援的 descriptions／清單選取的 descriptions／XGen Select 已選髮絲）、調安全
距離與段中點修正、預檢、套用與還原先前 cache 連接。幾何與 Alembic 全部在
``thXGenScalpClearance.py``，本檔只負責介面與參數收集。

開發期用法（direct-run，不需要安裝檔）
------------------------------------
在 Maya Script Editor 用 ``File > Open Script`` 開啟本檔（開在新分頁並保留
檔名），於該 Python 分頁按 ``Ctrl+Enter``／Execute 執行整份檔案；尾端
``if _thDevDirectRun:`` 會呼叫共用 ``ThRigTools/dev/thDevInstall.py`` 的
``thDevRunUiF`` 重載本工具並開啟可滾動的完整 ``ThUiOther`` 視窗。

版面規則
--------
* 全部用 ``thRigToolsFiles.rig.ui.widgets`` 的框架元件，不複製框架、不自訂樣式。
* 表單用 ``ThUiFormLayout``＋``thTrLabelF``；手排列標籤用 ``ThUiFieldLabel``，
  在 ``showEvent`` 量測欄寬；區段用 ``thUiSectionF``；分隔線用
  ``ThUiSeparationLine('H')``；按鈕列用 ``thUiButtonRowF``；說明用
  ``ThUiLabelAnnotation``。
* 尺寸一律 ``ThUiConfig.pxF()``／``* ThUiConfig.pxSize``，不寫死 px。
* 一次性工具不設狀態列／結果框，回饋一律 ``print`` 到 Script Editor，加
  ``[thXGenScalpClearance]`` 前綴。
* 所有文字走語意 key ``xgen_scalp_clearance.ui.*``，三語 JSON catalog 同步加 key。
"""

# 直接執行 bootstrap：從 Script Editor 分頁或 __file__ 找 repo，載入 dev/thDevInstall.py 共用 helper。
def _thDevPrepareDirectRunF():
    import sys

    package, name = globals().get('__package__'), globals().get('__name__')
    if (isinstance(package, str) and package and isinstance(name, str)
            and name.startswith(package + '.')
            and getattr(sys.modules.get(package), '__path__', None) is not None
            and getattr(globals().get('__spec__'), 'name', None) == name):
        return False

    import os
    import runpy

    def query(func):
        try:
            return func()
        except Exception:
            return None

    current = focused = None
    tabs = ()
    try:
        from maya import cmds, mel
    except ImportError:
        pass
    else:
        current = query(lambda: mel.eval('getCurrentExecuterFilename()'))
        control = query(lambda: mel.eval('$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter'))
        focused = query(lambda: cmds.cmdScrollFieldExecuter(control, q=True, filename=True)) if control else None
        controls = query(lambda: cmds.lsUI(type='cmdScrollFieldExecuter')) or ()
        tabs = [query(lambda tab=c: cmds.cmdScrollFieldExecuter(tab, q=True, filename=True)) for c in controls]
    file_hint = globals().get('__file__')
    for path in (current, focused, *tabs, file_hint):
        if not isinstance(path, str) or os.path.basename(path) != 'thXGenScalpClearanceUI.py':
            continue
        folder = os.path.dirname(os.path.realpath(path))
        if os.path.basename(folder) != 'thRigToolsFiles':
            continue
        helper = os.path.join(os.path.dirname(folder), 'dev', 'thDevInstall.py')
        if os.path.isfile(path) and os.path.isfile(helper):
            return runpy.run_path(helper)['_bootstrapDirectRunUiF']('thXGenScalpClearance', current, focused, tabs, file_hint)
    raise ImportError('Cannot locate the tool source. Use File > Open Script to run its Python tab, '
                      'or run thDevRunUiFileF with the absolute UI path in a fresh Maya session.')


_thDevDirectRun = _thDevPrepareDirectRunF()

if not _thDevDirectRun:
    from . import thXGenScalpClearance as xsc
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thXGenScalpClearance as xsc
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thXGenScalpClearance。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thXGenScalpClearance", "thShowXGenScalpClearanceWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThUiConfig,
        ThUiComboBox,
        ThUiDoubleSpinBox,
        ThUiFieldLabel,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiListWidget,
        ThUiOther,
        ThUiSeparationLine,
        ThUiSlider,
        ThUiToolBox,
        addTrItem,
        bindCallback,
        setKeyText,
        thTrCheckBoxF,
        thTrLabelF,
        thUiButtonF,
        thUiButtonRowF,
        thUiSectionF,
        tr,
    )
except ImportError as _importErr:  # pragma: no cover - 只在安裝不完整時發生
    raise ImportError(
        '找不到 ThRigTools 的通用 UI 部件（rig.ui.widgets）。\n'
        '請確認以 File > Open Script 開啟 UI 檔，或先把 ThRigTools 資料夾加入 sys.path'
        '（import sys; sys.path.insert(0, r"<repo>\\ThRigTools")），'
        '且 thRigToolsFiles\\rig\\ui\\ 完整存在。原始錯誤：%s' % _importErr)

__all__ = [
    'ThUiToolBoxXGenScalpClearance',
    'thShowXGenScalpClearanceWindowF',
    'thCloseXGenScalpClearanceWindowF',
]

#: 操作回饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thXGenScalpClearance]'

#: 獨立視窗標題前綴（install.py 的 _closeOldWindowsF 要同步加這個字串）
WINDOW_TITLE = 'XGen Scalp Clearance'

#: 範圍 combo 的穩定 id（邏輯一律看 userData，不要用 currentText()）
SCOPE_ITEMS = (
    (xsc.SCOPE_ALL, 'xgen_scalp_clearance.ui.scope_all'),
    (xsc.SCOPE_DESCRIPTIONS, 'xgen_scalp_clearance.ui.scope_descriptions'),
    (xsc.SCOPE_XGEN_SELECT, 'xgen_scalp_clearance.ui.scope_xgen_select'),
)

SPIN_WIDTH = 54
LIST_DEFAULT_HEIGHT = 110


class ThUiToolBoxXGenScalpClearance(ThUiToolBox):
    """XGen 髮絲穿插頭皮校正工具箱：可放進 ThUiMain 分頁或包進 ThUiOther 視窗。

    參數
    ----
    parent: 要放進去的 layout（``QVBoxLayout``）；ThUiOther 與 ThUiMain 都傳 layout。
    check:  收合狀態，True＝展開。
    """

    def __init__(self, parent=None, check=False):
        super().__init__(
            label_key='xgen_scalp_clearance.ui.title', check=check)
        # 主工具列右上角「+」：在 ThUiMain 裡可另開 ThUiOther 小視窗
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        self._scalpPath = ''
        self._descData = []
        self._updatingDescList = False
        self._loaded = False
        self._lastToken = ''
        self._buildUiF()
        self._alignFormGeometryF()
        # 即時切換語系時重新量欄寬、說明換行高度與描述清單文字
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._optionsSectionF()
        self._descriptionsSectionF()
        self._helpSectionF()

    def _optionsSectionF(self):
        """「選項」區塊：參數表單＋分隔線＋動作按鈕列。"""
        grpBox, layout1 = thUiSectionF(
            self.layout, title_key='xgen_scalp_clearance.ui.section_options')
        self.optionsSection = grpBox

        form = ThUiFormLayout()
        form.setContentsMargins(0, 0, 0, 0)
        form.setHorizontalSpacing(2 * ThUiConfig.pxSize)
        form.setVerticalSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(form)
        self.formLayout = form

        # 0) 碰撞頭皮 mesh：唯讀欄位＋單一 ASCII '<' 選取按鈕
        form.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_scalp_clearance.ui.scalp'))
        scalpRow = QtWidgets.QHBoxLayout()
        scalpRow.setContentsMargins(0, 0, 0, 0)
        scalpRow.setSpacing(2 * ThUiConfig.pxSize)
        self.scalpEdit = QtWidgets.QLineEdit('')
        self.scalpEdit.setReadOnly(True)
        setKeyText(self.scalpEdit, 'xgen_scalp_clearance.ui.scalp_tip', 'toolTip')
        scalpRow.addWidget(self.scalpEdit, 1)
        self.pickButton = thUiButtonF(
            scalpRow, key='xgen_scalp_clearance.ui.pick_selection',
            slot=self._pickScalpF)
        self.pickButton.setSizePolicy(
            QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.pickButton.setAccessibleName(
            tr('xgen_scalp_clearance.ui.pick_selection_accessible'))
        setKeyText(self.pickButton,
                   'xgen_scalp_clearance.ui.pick_selection_tip', 'toolTip')
        form.setLayout(0, QtWidgets.QFormLayout.FieldRole, scalpRow)

        # 1) 範圍
        form.setWidget(1, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_scalp_clearance.ui.scope'))
        self.scopeCombo = ThUiComboBox()
        for value, key in SCOPE_ITEMS:
            addTrItem(self.scopeCombo, key, value)
        self.scopeCombo.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.scopeCombo.setMinimumContentsLength(8)
        setKeyText(self.scopeCombo, 'xgen_scalp_clearance.ui.scope_tip', 'toolTip')
        form.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.scopeCombo)

        # 2) 安全距離（cm）＋ 3) 段中點 ＋ 4) 髮根固定：
        #    三列共用同一個欄位左緣；安全距離數值靠左、段中點「修正」開關靠左
        #    而數值欄在右、固定髮根開關靠左；兩個數值欄固定同寬，間距一致。
        form.setWidget(2, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_scalp_clearance.ui.margin'))
        self.marginSpin = ThUiDoubleSpinBox(
            xsc.DEFAULT_MARGIN_CM, 0.0, 5.0, 3)
        self.marginSpin.setSingleStep(0.01)
        self.marginSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.marginSpin.setSizePolicy(
            QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.marginSpin.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.marginSpin, 'xgen_scalp_clearance.ui.margin_tip', 'toolTip')
        marginRow = QtWidgets.QHBoxLayout()
        marginRow.setContentsMargins(0, 0, 0, 0)
        marginRow.setSpacing(2 * ThUiConfig.pxSize)
        marginRow.addWidget(self.marginSpin)
        marginRow.addStretch(1)
        form.setLayout(2, QtWidgets.QFormLayout.FieldRole, marginRow)

        form.setWidget(3, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_scalp_clearance.ui.midpoints'))
        self.midpointSpin = ThUiDoubleSpinBox(
            xsc.DEFAULT_MIDPOINT_CLEARANCE_CM, 0.0, 5.0, 3)
        self.midpointSpin.setSingleStep(0.005)
        self.midpointSpin.setAlignment(QtCore.Qt.AlignRight | QtCore.Qt.AlignVCenter)
        self.midpointSpin.setSizePolicy(
            QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.midpointSpin.setFixedWidth(ThUiConfig.pxF(SPIN_WIDTH))
        setKeyText(self.midpointSpin,
                   'xgen_scalp_clearance.ui.midpoint_clearance_tip', 'toolTip')
        self.midpointCheck = thTrCheckBoxF(
            'xgen_scalp_clearance.ui.fix_midpoints')
        self.midpointCheck.setChecked(True)
        setKeyText(self.midpointCheck,
                   'xgen_scalp_clearance.ui.midpoints_tip', 'toolTip')
        midRow = QtWidgets.QHBoxLayout()
        midRow.setContentsMargins(0, 0, 0, 0)
        midRow.setSpacing(2 * ThUiConfig.pxSize)
        midRow.addWidget(self.midpointCheck)
        midRow.addWidget(self.midpointSpin)
        midRow.addStretch(1)
        form.setLayout(3, QtWidgets.QFormLayout.FieldRole, midRow)

        form.setWidget(4, QtWidgets.QFormLayout.LabelRole,
                       thTrLabelF('xgen_scalp_clearance.ui.roots'))
        self.rootCheck = thTrCheckBoxF('xgen_scalp_clearance.ui.lock_roots')
        self.rootCheck.setChecked(True)
        setKeyText(self.rootCheck, 'xgen_scalp_clearance.ui.roots_tip', 'toolTip')
        form.setWidget(4, QtWidgets.QFormLayout.FieldRole, self.rootCheck)

        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        _, buttons = thUiButtonRowF(layout1, [
            ('xgen_scalp_clearance.ui.preview', self._previewF, 1),
            ('xgen_scalp_clearance.ui.apply', self._runF, 1),
            ('xgen_scalp_clearance.ui.restore', self._restoreF, 1),
            ('xgen_scalp_clearance.ui.reset', self._resetF),
        ])
        (self.previewButton, self.applyButton,
         self.restoreButton, self.resetButton) = buttons
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(self.previewButton,
                   'xgen_scalp_clearance.ui.preview_tip', 'toolTip')
        setKeyText(self.applyButton,
                   'xgen_scalp_clearance.ui.apply_tip', 'toolTip')
        setKeyText(self.restoreButton,
                   'xgen_scalp_clearance.ui.restore_tip', 'toolTip')
        setKeyText(self.resetButton,
                   'xgen_scalp_clearance.ui.reset_tip', 'toolTip')

    def _descriptionsSectionF(self):
        """「Descriptions」區塊：手排欄位標籤＋重新掃描＋清單／高度滑桿。"""
        grpBox, layout = thUiSectionF(
            self.layout, title_key='xgen_scalp_clearance.ui.section_descriptions')
        self.descriptionsSection = grpBox

        rowLayout = QtWidgets.QHBoxLayout()
        rowLayout.setContentsMargins(0, 0, 0, 0)
        rowLayout.setSpacing(2 * ThUiConfig.pxSize)
        layout.addLayout(rowLayout)
        self.descFieldLabel = ThUiFieldLabel(
            tr_key='xgen_scalp_clearance.ui.descriptions_field')
        rowLayout.addWidget(self.descFieldLabel)
        rowLayout.addStretch(1)
        self.rescanButton = thUiButtonF(
            rowLayout, key='xgen_scalp_clearance.ui.rescan',
            slot=self._rescanF)
        self.rescanButton.setMinimumWidth(ThUiConfig.pxF(48))
        self.rescanButton.setSizePolicy(
            QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Fixed)
        setKeyText(self.rescanButton,
                   'xgen_scalp_clearance.ui.rescan_tip', 'toolTip')

        self.descList = ThUiListWidget()
        self.descList.setSelectionMode(
            QtWidgets.QAbstractItemView.ExtendedSelection)
        self.descList.setHeightFromSliderF(LIST_DEFAULT_HEIGHT)
        setKeyText(self.descList,
                   'xgen_scalp_clearance.ui.list_tip', 'toolTip')
        layout.addWidget(self.descList)

        # 清單高度滑桿固定在清單下方（UI 規範）
        self.listSlider = ThUiSlider(QtCore.Qt.Horizontal)
        self.listSlider.setRange(50, 400)
        self.listSlider.setValue(LIST_DEFAULT_HEIGHT)
        setKeyText(self.listSlider,
                   'xgen_scalp_clearance.ui.list_slider_tip', 'toolTip')
        layout.addWidget(self.listSlider)
        self.listSlider.valueChanged.connect(self.descList.setHeightFromSliderF)
        self.descList.itemSelectionChanged.connect(self._onDescSelectionChangedF)

    def _helpSectionF(self):
        self.helpLabel = ThUiLabelAnnotation(
            tr_key='xgen_scalp_clearance.ui.help')
        self.helpLabel.setWordWrap(True)
        self.helpLabel.setMinimumWidth(0)
        self.helpLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.helpLabel, 0)

    def _formControlWidgetsF(self):
        return (self.scalpEdit, self.pickButton, self.scopeCombo,
                self.marginSpin, self.midpointSpin, self.midpointCheck,
                self.rootCheck)

    def _alignFormGeometryF(self):
        """統一表單控件高度，並把 '<' 按鈕縮成貼合符號的寬度。"""
        widgets = self._formControlWidgetsF()
        height = 0
        for widget in widgets:
            try:
                hint = int(widget.sizeHint().height())
            except Exception:
                hint = 0
            if hint > height:
                height = hint
        if height <= 0:
            return
        for widget in widgets:
            if (widget.minimumHeight() != height
                    or widget.maximumHeight() != height):
                widget.setFixedHeight(height)
        spins = (self.marginSpin, self.midpointSpin)
        spinWidth = max(ThUiConfig.textWidthF(spin, SPIN_WIDTH) for spin in spins)
        for spin in spins:
            if (spin.minimumWidth() != spinWidth
                    or spin.maximumWidth() != spinWidth):
                spin.setFixedWidth(spinWidth)
        metrics = self.pickButton.fontMetrics()
        advance = getattr(metrics, 'horizontalAdvance', None) or metrics.width
        buttonWidth = advance(self.pickButton.text()) + 10 * ThUiConfig.pxSize
        buttonWidth = max(ThUiConfig.pxF(20), buttonWidth)
        buttonWidth = min(buttonWidth, height)
        if (self.pickButton.minimumWidth() != buttonWidth
                or self.pickButton.maximumWidth() != buttonWidth):
            self.pickButton.setFixedWidth(buttonWidth)

    def _alignFieldLabelsF(self):
        ThUiFieldLabel.alignColumnsF(self.findChildren(ThUiFieldLabel))

    def refreshTextGeometryF(self):
        self._alignFormGeometryF()
        self._alignFieldLabelsF()
        self.helpLabel.fitHeightF()

    def _onLanguageChangedF(self):
        self.refreshTextGeometryF()
        self._refreshDescriptionItemTextsF()
        self.pickButton.setAccessibleName(
            tr('xgen_scalp_clearance.ui.pick_selection_accessible'))

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        self.refreshTextGeometryF()
        if not self._loaded:
            self._loaded = True
            self._preloadFromSceneF()

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self.helpLabel.fitHeightF()

    # ---------------------------------------------------------- 場景／清單

    def _setScalpPathF(self, path):
        self._scalpPath = path or ''
        if self._scalpPath:
            short = self._scalpPath.rsplit('|', 1)[-1]
            self.scalpEdit.setText(short)
            self.scalpEdit.setToolTip(self._scalpPath)
        else:
            self.scalpEdit.setText('')
            setKeyText(self.scalpEdit, 'xgen_scalp_clearance.ui.scalp_tip',
                       'toolTip')

    def _preloadFromSceneF(self):
        self._prefillScalpF()
        self._refreshDescriptionsF(printSummary=False)

    def _prefillScalpF(self, force=False):
        if not force and self._scalpPath:
            return
        try:
            import maya.cmds as cmds
            found = cmds.ls(xsc.DEFAULT_SCALP, long=True) or []
        except Exception:
            found = []
        if len(found) == 1:
            self._setScalpPathF(found[0])
        elif force:
            self._setScalpPathF('')

    def _pickScalpF(self):
        try:
            import maya.cmds as cmds
            selected = cmds.ls(selection=True, long=True) or []
        except Exception:
            selected = []
        if not selected:
            self._printF(tr('xgen_scalp_clearance.ui.message.no_selection'))
            return
        path = selected[0]
        self._setScalpPathF(path)
        self._printF(tr('xgen_scalp_clearance.ui.message.scalp_set_fmt', p0=path))

    def _descTextF(self, desc):
        if desc.get('supported'):
            return tr('xgen_scalp_clearance.ui.desc.supported_fmt',
                      p0=desc.get('name', ''),
                      p1=int(desc.get('spline_count', 0) or 0))
        return tr('xgen_scalp_clearance.ui.desc.unsupported_fmt',
                  p0=desc.get('name', ''),
                  p1=xsc._formatReasonF(desc))

    def _descTooltipF(self, desc):
        chain = ' -> '.join(desc.get('chain') or []) or '(none)'
        if desc.get('supported'):
            return tr('xgen_scalp_clearance.ui.desc.tooltip_supported_fmt',
                      p0=chain,
                      p1=int(desc.get('selected_count', 0) or 0))
        return tr('xgen_scalp_clearance.ui.desc.tooltip_unsupported_fmt',
                  p0=xsc._formatReasonF(desc), p1=chain)

    def _refreshDescriptionItemTextsF(self):
        if not self._descData:
            return
        for row in range(self.descList.count()):
            item = self.descList.item(row)
            if item is None:
                continue
            desc = item.data(QtCore.Qt.UserRole + 1)
            if not isinstance(desc, dict):
                continue
            item.setText(self._descTextF(desc))
            item.setToolTip(self._descTooltipF(desc))

    def _refreshDescriptionsF(self, printSummary=True):
        selected_shapes = set()
        for item in self.descList.selectedItems() if hasattr(
                self.descList, 'selectedItems') else []:
            data = item.data(QtCore.Qt.UserRole)
            if data:
                selected_shapes.add(str(data))
        self._updatingDescList = True
        try:
            self.descList.clear()
            self._descData = []
            result = xsc.thXgenScalpClearanceDiscoverF(verbose=False)
            if not result.get('ok'):
                self._printF(tr(
                    'xgen_scalp_clearance.ui.message.discover_failed_fmt',
                    p0=result.get('message') or result.get('status', '')))
                return
            self._descData = list(result.get('descriptions') or [])
            for desc in self._descData:
                item = QtWidgets.QListWidgetItem(self._descTextF(desc))
                item.setData(QtCore.Qt.UserRole, desc.get('shape', ''))
                item.setData(QtCore.Qt.UserRole + 1, desc)
                item.setToolTip(self._descTooltipF(desc))
                self.descList.addItem(item)
                if desc.get('shape', '') in selected_shapes:
                    item.setSelected(True)
            # 若預設 scalp 還沒填，掃描時順便補
            if not self._scalpPath and result.get('scalp_default_exists'):
                self._prefillScalpF()
            if printSummary:
                supported = int(result.get('supported_count', 0) or 0)
                unsupported = int(result.get('unsupported_count', 0) or 0)
                self._printF(tr(
                    'xgen_scalp_clearance.ui.message.descriptions_refreshed_fmt',
                    p0=len(self._descData), p1=supported, p2=unsupported))
        except Exception as exc:
            self._printF(tr(
                'xgen_scalp_clearance.ui.message.discover_failed_fmt', p0=exc))
        finally:
            self._updatingDescList = False

    def _rescanF(self):
        self._refreshDescriptionsF(printSummary=True)

    def _onDescSelectionChangedF(self):
        if self._updatingDescList:
            return
        shapes = []
        for item in self.descList.selectedItems():
            data = item.data(QtCore.Qt.UserRole)
            if data:
                shapes.append(str(data))
        if not shapes:
            return
        try:
            import maya.cmds as cmds
            cmds.select(shapes, r=True)
        except Exception:
            pass

    def _selectedDescriptionsF(self):
        names = []
        by_shape = {d.get('shape', ''): d for d in self._descData}
        for item in self.descList.selectedItems():
            shape = str(item.data(QtCore.Qt.UserRole) or '')
            desc = by_shape.get(shape)
            if desc is not None and desc.get('name'):
                names.append(desc['name'])
        return names

    def _collectInputsF(self):
        scope = self.scopeCombo.currentData() or xsc.SCOPE_ALL
        descriptions = self._selectedDescriptionsF() if scope == xsc.SCOPE_DESCRIPTIONS else None
        return {
            'scalp': self._scalpPath or (self.scalpEdit.text() or '').strip(),
            'scope': scope,
            'descriptions': descriptions,
            'margin': float(self.marginSpin.value()),
            'fix_midpoints': bool(self.midpointCheck.isChecked()),
            'midpoint_clearance': float(self.midpointSpin.value()),
            'fix_roots': bool(self.rootCheck.isChecked()),
        }

    # ---------------------------------------------------------- 操作

    def _previewF(self):
        inputs = self._collectInputsF()
        self._printF(tr('xgen_scalp_clearance.ui.message.working_preview'))
        try:
            result = xsc.thXgenScalpClearanceInspectF(
                verbose=False, **inputs)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('xgen_scalp_clearance.ui.message.preview_failed_fmt',
                            p0=exc))
            return
        self._printInspectResultF(result, inputs)

    def _printInspectResultF(self, result, inputs):
        if not result.get('ok') and result.get('status') != 'ok':
            self._printF(tr('xgen_scalp_clearance.ui.message.preview_failed_fmt',
                            p0=result.get('message') or result.get('status', '')))
            return
        scalp = result.get('scalp') or {}
        lines = [tr('xgen_scalp_clearance.ui.message.inspect_header_fmt',
                    p0=scalp.get('name') or scalp.get('shape') or '')]
        entries = result.get('descriptions') or []
        for entry in entries:
            name = entry.get('name', '')
            stats = entry.get('stats') or {}
            if not entry.get('ok'):
                lines.append(tr('xgen_scalp_clearance.ui.message.inspect_error_fmt',
                                p0=name, p1=entry.get('error', '')))
                continue
            if stats.get('clean'):
                lines.append(tr('xgen_scalp_clearance.ui.message.inspect_clean_fmt',
                                p0=name))
            else:
                lines.append(tr(
                    'xgen_scalp_clearance.ui.message.inspect_desc_fmt',
                    p0=name,
                    p1=int(stats.get('strands_target', 0) or 0),
                    p2=int(stats.get('cv_total', 0) or 0),
                    p3=int(stats.get('penetrating_strands', 0) or 0),
                    p4=int(stats.get('penetrating_cv', 0) or 0),
                    p5=int(stats.get('midpoint_penetrating', 0) or 0),
                    p6=float(stats.get('depth_max_cm', 0.0) or 0.0),
                    p7=int(stats.get('affected_strands', 0) or 0)))
            root_inside = int(stats.get('root_inside_cv', 0) or 0)
            if root_inside:
                key = ('xgen_scalp_clearance.ui.message.inspect_roots_moving_fmt'
                       if not inputs.get('fix_roots')
                       else 'xgen_scalp_clearance.ui.message.inspect_roots_fmt')
                lines.append(tr(key, p0=root_inside))
            bmin = stats.get('affected_bbox_min')
            bmax = stats.get('affected_bbox_max')
            if bmin and bmax:
                lines.append(tr(
                    'xgen_scalp_clearance.ui.message.inspect_bbox_fmt',
                    p0=float(bmin[0]), p1=float(bmin[1]), p2=float(bmin[2]),
                    p3=float(bmax[0]), p4=float(bmax[1]), p5=float(bmax[2])))
        skipped = result.get('skipped') or []
        if skipped:
            text = '; '.join(
                '%s (%s)' % (d.get('name', ''), xsc._formatReasonF(d))
                for d in skipped)
            lines.append(tr(
                'xgen_scalp_clearance.ui.message.inspect_skipped_fmt', p0=text))
        totals = result.get('totals') or {}
        lines.append(tr(
            'xgen_scalp_clearance.ui.message.inspect_total_fmt',
            p0=int(totals.get('descriptions', 0) or 0),
            p1=int(totals.get('strands_target', 0) or 0),
            p2=int(totals.get('penetrating_strands', 0) or 0),
            p3=int(totals.get('penetrating_cv', 0) or 0),
            p4=int(totals.get('midpoint_penetrating', 0) or 0),
            p5=float(totals.get('depth_max_cm', 0.0) or 0.0)))
        self._printF('\n'.join(lines))

    def _runF(self):
        inputs = self._collectInputsF()
        self._printF(tr('xgen_scalp_clearance.ui.message.working_apply'))
        try:
            result = xsc.thXgenScalpClearanceApplyF(verbose=False, **inputs)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('xgen_scalp_clearance.ui.message.apply_failed_fmt',
                            p0=exc))
            return
        self._printApplyResultF(result)

    def _printApplyResultF(self, result):
        if not result.get('ok'):
            self._printF(tr(
                'xgen_scalp_clearance.ui.message.apply_failed_fmt',
                p0=result.get('message') or result.get('status', '')))
            return
        if result.get('status') == 'no_changes':
            lines = [tr('xgen_scalp_clearance.ui.message.apply_no_changes')]
            for entry in result.get('descriptions') or []:
                lines.append(tr(
                    'xgen_scalp_clearance.ui.message.apply_clean_fmt',
                    p0=entry.get('name', '')))
            skipped = result.get('skipped') or []
            if skipped:
                text = '; '.join(
                    '%s (%s)' % (d.get('name', ''), xsc._formatReasonF(d))
                    for d in skipped)
                lines.append(tr(
                    'xgen_scalp_clearance.ui.message.apply_skipped_fmt', p0=text))
            self._printF('\n'.join(lines))
            return
        totals = result.get('totals') or {}
        lines = [tr(
            'xgen_scalp_clearance.ui.message.apply_header_fmt',
            p0=len(result.get('files') or []),
            p1=int(totals.get('moved_strands', 0) or 0),
            p2=int(totals.get('moved_points', 0) or 0))]
        for entry in result.get('descriptions') or []:
            name = entry.get('name', '')
            if entry.get('status') == 'clean':
                lines.append(tr(
                    'xgen_scalp_clearance.ui.message.apply_clean_fmt', p0=name))
                continue
            post = entry.get('post') or {}
            lines.append(tr(
                'xgen_scalp_clearance.ui.message.apply_desc_fmt',
                p0=name,
                p1=int(post.get('moved_strands', 0) or 0),
                p2=int(post.get('moved_points', 0) or 0),
                p3=float(post.get('max_push_cm', 0.0) or 0.0),
                p4=float(post.get('roots_max_change_cm', 0.0) or 0.0),
                p5=int(post.get('post_penetrating_cv', 0) or 0),
                p6=int(post.get('post_midpoint_penetrating', 0) or 0)))
            lines.append(tr(
                'xgen_scalp_clearance.ui.message.apply_file_fmt',
                p0=entry.get('new_cache_node', ''),
                p1=entry.get('output_file', '')))
        skipped = result.get('skipped') or []
        if skipped:
            text = '; '.join(
                '%s (%s)' % (d.get('name', ''), xsc._formatReasonF(d))
                for d in skipped)
            lines.append(tr(
                'xgen_scalp_clearance.ui.message.apply_skipped_fmt', p0=text))
        lines.append(tr('xgen_scalp_clearance.ui.message.apply_restore_hint'))
        self._lastToken = result.get('token') or ''
        self._printF('\n'.join(lines))

    def _restoreF(self):
        token = self._lastToken or None
        try:
            result = xsc.thXgenScalpClearanceRestoreF(
                token=token, verbose=False)
        except Exception as exc:  # pragma: no cover
            self._printF(tr('xgen_scalp_clearance.ui.message.restore_failed_fmt',
                            p0=exc))
            return
        if not result.get('ok'):
            self._printF(tr('xgen_scalp_clearance.ui.message.restore_failed_fmt',
                            p0=result.get('message') or result.get('status', '')))
            return
        if result.get('status') == 'no_restore':
            self._printF(tr('xgen_scalp_clearance.ui.message.restore_nothing'))
            return
        restored = result.get('restored') or []
        lines = [tr('xgen_scalp_clearance.ui.message.restore_header_fmt',
                    p0=len(restored))]
        for entry in restored:
            lines.append(tr(
                'xgen_scalp_clearance.ui.message.restore_entry_fmt',
                p0=entry.get('description', ''),
                p1=entry.get('restored_cache_node', ''),
                p2=', '.join(entry.get('destination_plugs') or [])))
        self._lastToken = ''
        self._printF('\n'.join(lines))

    def _resetF(self):
        self.marginSpin.setValue(xsc.DEFAULT_MARGIN_CM)
        self.midpointCheck.setChecked(True)
        self.midpointSpin.setValue(xsc.DEFAULT_MIDPOINT_CLEARANCE_CM)
        self.rootCheck.setChecked(True)
        self.scopeCombo.setCurrentIndex(0)
        self._updatingDescList = True
        try:
            self.descList.clearSelection()
        finally:
            self._updatingDescList = False
        self._prefillScalpF(force=True)
        self._printF(tr('xgen_scalp_clearance.ui.message.options_reset'))

    def _printF(self, text):
        """一次性工具的回饋一律 print 到 Script Editor，加工具前綴。"""
        lines = str(text or '').splitlines() or ['']
        for line in lines:
            if line:
                print('%s %s' % (TOOL_LOG_PREFIX, line))
            else:
                print(TOOL_LOG_PREFIX)


# ------------------------------------------------------------------ 獨立視窗

_WINDOW = None


def thShowXGenScalpClearanceWindowF(parent=None):
    """開一扇獨立可滾動的 ThUiOther 小視窗；已開著且版本相同就提到前面。"""
    global _WINDOW
    version = getattr(xsc, '__version__', '0.0.0')
    try:
        if _WINDOW is not None:
            if (_WINDOW.isVisible()
                    and _WINDOW.property('xgscVersion') == version):
                _WINDOW.raise_()
                _WINDOW.activateWindow()
                return _WINDOW
            _WINDOW.close()
            _WINDOW.deleteLater()
            _WINDOW = None
    except RuntimeError:
        _WINDOW = None

    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if not (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    continue
                if (widget.isVisible()
                        and widget.property('xgscVersion') == version):
                    _WINDOW = widget
                    widget.raise_()
                    widget.activateWindow()
                    return widget
                widget.close()
                widget.deleteLater()
            except RuntimeError:
                continue

    # ifSpacerItem=True：與主工具「+」一致，內容包在 ThUiScrollAreaWithAnimation（垂直滾動條 AlwaysOn）。
    window = ThUiOther(ThUiToolBoxXGenScalpClearance, True, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, version))
    window.setProperty('xgscVersion', version)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 保留 top title bar（工具標題列），只隱藏 +／...／? 按鈕
    top.show()
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    if app is not None:
        app.processEvents()
    try:
        window.toolBox._alignFieldLabelsF()
        window.toolBox.helpLabel.fitHeightF()
        window.setSizeF()
    except RuntimeError:
        pass
    _WINDOW = window
    return window


def thCloseXGenScalpClearanceWindowF():
    """關掉所有獨立 XGen Scalp Clearance 視窗（不動主工具內嵌實例）。"""
    global _WINDOW
    windows = []
    if _WINDOW is not None:
        windows.append(_WINDOW)
    _WINDOW = None
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                if (isinstance(widget, ThUiOther)
                        and widget.windowTitle().startswith(WINDOW_TITLE)):
                    windows.append(widget)
            except RuntimeError:
                continue
    closed = []
    for window in windows:
        if any(window is seen for seen in closed):
            continue
        closed.append(window)
        try:
            window.close()
            window.deleteLater()
        except RuntimeError:
            continue


if _thDevDirectRun:
    thDevRunUiF = _thDevDirectRun
    thDevRunUiF('thXGenScalpClearance', 'thShowXGenScalpClearanceWindowF')
