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
  標題置中由共用 QSS 決定，這裡不覆寫任何樣式。「轉換選項」框內是
  參數表＋``ThUiSeparationLine('H')`` 水平分隔線＋動作按鈕列；
  「曲線頂點選取」是另一個獨立框；只有單一子區段時不另加外層小標題。
* 表單：``ThUiFormLayout``（右對齊標籤 + ``AllNonFixedFieldsGrow``），
  每一列 ``setWidget(LabelRole, QLabel(...))`` ＋ ``setWidget(FieldRole, ...)``。
  標籤的「冒號線」對齊（右緣），不是左緣——這是其他工具看起來一致的原因。
* scalp 列：欄位是一個組合控件（``QHBoxLayout``：唯讀 line edit ＋ ``用選取``
  小按鈕），做法同 ``ThUiToolBoxSelectType`` 的 ``customType`` 列。
* 按鈕：``thUiButtonF``／``thUiButtonRowF``，轉換按鈕列放在「轉換選項」框內。
* 操作反饋：面板不設狀態列或結果框，訊息一律用 ``print`` 輸出到
  Maya Script Editor（stdout），加 ``[thHairCard2Curve]`` 前綴。
* 間距與尺寸：一律 ``ThUiConfig.pxSize``／``ThUiConfig.pxF()``。
"""

# 直接執行（Maya Script Editor File > Open Script／runpy）時沒有 package，必須在任何
# thRigToolsFiles 匯入之前先定位 repo 並把 ThRigTools 加進 sys.path；正常被 main.py
# import 時 _thDevPrepareDirectRunF() 回 False、完全不碰 sys.path。完整定位／去重規則
# 集中在 dev/thDevInstall.py 的 thDevPrepareDirectRunF；這裡只收集 anchors（__file__、
# 目前／最後 focused／所有已開啟 Script Editor 分頁檔名、已載入套件、sys.path、cwd），
# 找到合法 ThRigTools repo 後載入共用 helper 委派處理，不再掃描鄰近資料夾。
def _thDevPrepareDirectRunF():
    """判斷是否直接執行 UI 檔；直接執行時委派共用 dev helper 定位 repo root。"""
    import os, sys
    _g = globals()
    _name = globals().get('__name__')
    _package = globals().get('__package__')
    if (isinstance(_package, str) and _package
            and isinstance(_name, str)
            and _name.startswith(_package + '.')):
        _spec = globals().get('__spec__')
        _parent = sys.modules.get(_package)
        if (_parent is not None
                and getattr(_parent, '__path__', None) is not None
                and _spec is not None
                and getattr(_spec, 'name', None) == _name):
            return False
    filePath = globals().get('__file__')
    _anchors = [filePath]
    try:
        import maya.cmds as _cmds
        import maya.mel as _mel
        _about = getattr(_cmds, 'about', None)
        if not (callable(_about) and _about(batch=True)):
            _anchors.append(_mel.eval('getCurrentExecuterFilename()'))
            _ctrl = _mel.eval(
                '$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter')
            if _ctrl:
                _anchors.append(_cmds.cmdScrollFieldExecuter(
                    _ctrl, q=True, filename=True))
            for _ctrl in (_cmds.lsUI(type='cmdScrollFieldExecuter') or []):
                _anchors.append(_cmds.cmdScrollFieldExecuter(
                    _ctrl, q=True, filename=True))
    except Exception:
        pass
    for _modName in ('thRigToolsFiles', 'dev'):
        _mod = sys.modules.get(_modName)
        if _mod is not None:
            _anchors.append(getattr(_mod, '__file__', None))
            _anchors.extend(getattr(_mod, '__path__', None) or [])
    _anchors.extend(sys.path)
    try:
        _anchors.append(os.getcwd())
    except Exception:
        pass
    for _anchor in _anchors:
        if not isinstance(_anchor, str) or not _anchor:
            continue
        _base = _anchor if os.path.isdir(_anchor) else os.path.dirname(_anchor)
        for _depth in range(4):
            if not _base:
                break
            for _root in (_base, os.path.join(_base, 'ThRigTools')):
                _helper = os.path.join(_root, 'dev', 'thDevInstall.py')
                if (os.path.isdir(os.path.join(_root, 'thRigToolsFiles'))
                        and os.path.isfile(_helper)):
                    import importlib.util
                    _spec = importlib.util.spec_from_file_location(
                        '_thDevDirectRunBootstrap', _helper)
                    _mod = importlib.util.module_from_spec(_spec)
                    _spec.loader.exec_module(_mod)
                    return _mod.thDevPrepareDirectRunF(_g, _anchors, _helper)
            _parent = os.path.dirname(_base)
            if _parent == _base:
                break
            _base = _parent
    return True


_thDevDirectRun = _thDevPrepareDirectRunF()

import re

import maya.cmds as cmds

if not _thDevDirectRun:
    from . import thHairCard2Curve as h2c
else:  # 直接執行：上方 bootstrap 已把 repo 的 ThRigTools 加進 sys.path
    try:
        from thRigToolsFiles import thHairCard2Curve as h2c
    except ImportError as _thDevImportErr:
        raise ImportError(
            '無法匯入 thRigToolsFiles.thHairCard2Curve。\n'
            '請在 Maya Script Editor 用 File > Open Script 開啟本檔（會開在新分頁並保留檔名），'
            '在該分頁執行整份檔案；不要把內容貼到未關聯檔名的 Python 分頁。\n'
            '若仍無法自動定位 repo，先在 Script Editor 執行這一行，再重跑本檔：\n'
            '    import sys; sys.path.insert(0, r"<repo>\\ThRigTools")\n'
            '（把 <repo> 換成 ThRigTools 的上一層資料夾），'
            '或執行 thDevRunUiF("thHairCard2Curve", "thShowHairCard2CurveWindowF")。\n'
            '原始錯誤：%s' % (_thDevImportErr,)) from _thDevImportErr

try:
    from thRigToolsFiles.rig.ui.widgets import (
        QtCore,
        QtWidgets,
        ThI18n,
        tr,
        bindText,
        setKeyText,
        bindCallback,
        addTrItem,
        setItemKeyText,
        registerTrWidget,
        thTrLabelF,
        thTrGroupBoxF,
        thTrCheckBoxF,
        thTrRadioButtonF,
        thTrListItemF,
        ThUiComboBox,
        ThUiConfig,
        ThUiDoubleSpinBox,
        ThUiFormLayout,
        ThUiLabelAnnotation,
        ThUiOther,
        ThUiSeparationLine,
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

#: 操作反饋訊息前綴（print 到 Maya Script Editor）
TOOL_LOG_PREFIX = '[thHairCard2Curve]'

#: 髮根方向下拉：值就是核心的 orient 參數。
#: 文字刻意短（窄到 304px 的欄位也放得下，不會被裁掉），完整說明在 tooltip；
ORIENT_ITEMS = (
    ('y', 'hair.ui.module.higher_y_recommended'),
    ('scalp', 'hair.ui.module.near_scalp'),
    ('none', 'hair.ui.module.no_adjustment'),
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
        # 標題只留「髮片轉曲線」：主工具內容寬約 281px，舊的雙語長標題
        # 「髮片轉曲線 Hair Card 2 Curve」本身最小寬 283px，會溢出 2px。
        # 英文介面由翻譯顯示完整 "Hair Card 2 Curve"（約 100px），仍不超寬。
        super().__init__(label_key='hair.ui.hair_card2_curve.hair_card_2_curve', check=check)
        # 右上角「+」：在 ThUiMain 裡可以另開小視窗（repo 既有慣例）
        self.topBotton.connShowOtherWinF(self.__class__)
        if parent is not None:
            parent.addWidget(self)
        #: 使用者手動按過「用選取」後，showEvent 不可再覆蓋 scalp 欄位
        self._scalpUserTouched = False
        self._buildUiF()
        # 即時切換語系時重新量欄高與說明換行高度
        bindCallback(self, self._onLanguageChangedF)

    # ---------------------------------------------------------- 介面組裝

    def _buildUiF(self):
        self._formSectionF()
        self._helpSectionF()
        # 多出來的垂直空間留在說明與端點選取之間，讓最後的「曲線頂點選取」
        # 區段貼齊面板底部，也避免拉伸上方的動作按鈕列
        self.layout.addStretch(1)
        # 曲線頂點選取固定放在面板最底部（所有其他區段／說明之後）
        self._curveEndpointSectionF()
        self._alignRowHeightsF()
        self._syncScalpFromSelectionF()

    def _formSectionF(self):
        """「轉換選項」區塊：ThUiFormLayout 參數表＋下方動作按鈕列。

        按鈕與參數在同一個 thUiSectionF 框內；「曲線頂點選取」仍是獨立區段。
        之後同級功能直接再呼叫一次 thUiSectionF，不另加巢狀小標題。
        """
        grpBox, layout1 = thUiSectionF(self.layout, title_key='hair.ui.hair_card2_curve.conversion_options')
        self.conversionOptionsSection = grpBox

        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(2 * ThUiConfig.pxSize)
        layout1.addLayout(layout2)
        self.formLayout = layout2

        # 1) 每條點數（spin box）
        layout2.setWidget(0, QtWidgets.QFormLayout.LabelRole,
                          thTrLabelF('hair.ui.hair_card2_curve.points_per_curve'))
        self.samplesSpin = ThUiSpinBox(h2c.DEFAULT_SAMPLES, 4, 60)
        setKeyText(self.samplesSpin, 'hair.ui.hair_card2_curve.cv_count_per_curve_fewer_lighter_curve_easier_in', 'toolTip')
        layout2.setWidget(0, QtWidgets.QFormLayout.FieldRole, self.samplesSpin)

        # 2) 最短長度（double spin box）
        layout2.setWidget(1, QtWidgets.QFormLayout.LabelRole,
                          thTrLabelF('hair.ui.hair_card2_curve.min_length'))
        self.minLenSpin = ThUiDoubleSpinBox(
            h2c.DEFAULT_MIN_LEN, 0.0, 10000.0, 2)
        self.minLenSpin.setSingleStep(0.5)
        setKeyText(self.minLenSpin, 'hair.ui.hair_card2_curve.skip_cards_shorter_than_this_scene_units_0_keep', 'toolTip')
        layout2.setWidget(1, QtWidgets.QFormLayout.FieldRole, self.minLenSpin)

        # 3) 髮根方向（下拉）
        layout2.setWidget(2, QtWidgets.QFormLayout.LabelRole,
                          thTrLabelF('hair.ui.hair_card2_curve.root_direction'))
        self.orientCombo = ThUiComboBox()
        for value, text in ORIENT_ITEMS:
            addTrItem(self.orientCombo, text, value)
        # 下拉的內容很長：不要讓它用最長的字串去撐最小寬（否則窄視窗被撐開）
        self.orientCombo.setSizeAdjustPolicy(
            QtWidgets.QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.orientCombo.setMinimumContentsLength(8)
        setKeyText(self.orientCombo, 'hair.ui.hair_card2_curve.which_end_is_the_root_y_higher_y_end_upward_grow', 'toolTip')
        layout2.setWidget(2, QtWidgets.QFormLayout.FieldRole, self.orientCombo)

        # 4) scalp 物件：欄位是一個組合控件（唯讀 line edit ＋ 用選取），
        #    做法同 ThUiToolBoxSelectType 的 customType 列。
        layout2.setWidget(3, QtWidgets.QFormLayout.LabelRole,
                          thTrLabelF('hair.ui.hair_card2_curve.scalp_object'))
        layout3 = QtWidgets.QHBoxLayout()
        layout3.setContentsMargins(0, 0, 0, 0)
        layout3.setSpacing(2 * ThUiConfig.pxSize)
        layout2.setLayout(3, QtWidgets.QFormLayout.FieldRole, layout3)
        self.scalpEdit = QtWidgets.QLineEdit(h2c.DEFAULT_SCALP)
        # 這裡存的是物件名稱，不是自由輸入：唯讀，只能由「用選取」或開窗同步填入
        self.scalpEdit.setReadOnly(True)
        setKeyText(self.scalpEdit, 'hair.ui.hair_card2_curve.growth_surface_for_near_scalp_falls_back_to_y_te', 'toolTip')
        layout3.addWidget(self.scalpEdit, 55)
        # 不給 stretch：按鈕維持自己的寬度（36px 文字 + padding），不隨視窗變寬
        self.pickButton = thUiButtonF(layout3, key='hair.ui.hair_card2_curve.use_selection', slot=self._pickScalpF)
        setKeyText(self.pickButton, 'hair.ui.hair_card2_curve.fill_the_field_with_the_currently_selected_objec', 'toolTip')
        # 窄、不撐高列：寬度用 pxSize 給下限，垂直維持 Fixed
        self.pickButton.setMinimumWidth(ThUiConfig.pxF(36))
        self.pickButton.setSizePolicy(
            QtWidgets.QSizePolicy.Minimum, QtWidgets.QSizePolicy.Fixed)

        # 5) 檔名前綴（line edit；提示在 placeholder，不是欄位的值）
        layout2.setWidget(4, QtWidgets.QFormLayout.LabelRole,
                          thTrLabelF('hair.ui.hair_card2_curve.prefix'))
        self.prefixEdit = QtWidgets.QLineEdit('')
        setKeyText(self.prefixEdit, 'hair.ui.hair_card2_curve.empty_mesh_name', 'placeholderText')
        setKeyText(self.prefixEdit, 'hair.ui.hair_card2_curve.curve_prefix_empty_text_before_the_first_undersc', 'toolTip')
        layout2.setWidget(4, QtWidgets.QFormLayout.FieldRole, self.prefixEdit)

        # 表單與動作按鈕列之間的水平分隔線（沿用鏡像工具的框架控件與共用 QSS）
        self.optionsSeparator = ThUiSeparationLine('H')
        layout1.addWidget(self.optionsSeparator)

        # 動作按鈕列放在同一個「轉換選項」區塊的表單下方
        _, buttons = thUiButtonRowF(layout1, [
            ('hair.ui.hair_card2_curve.convert_selection', self._runF, 1),
            ('hair.ui.hair_card2_curve.reset', self._resetF),
        ])
        self.runButton, self.resetButton = buttons
        # 次要動作只佔自己的寬度：sizeHint（30px）會讓文字貼著按鈕邊緣，
        # 補到 48px 當左右留白；主要動作吃 stretch，整列右緣不變。
        self.resetButton.setMinimumWidth(ThUiConfig.pxF(48))
        setKeyText(self.runButton, 'hair.ui.hair_card2_curve.convert_selected_hair_card_meshes_into_curves_on', 'toolTip')
        setKeyText(self.resetButton, 'hair.ui.hair_card2_curve.reset_options_resets_this_panel_only_scene_curve', 'toolTip')

    def _helpSectionF(self):
        # 刻意簡短：預設寬 380 與 -20%（304）都只佔固定的幾行，底邊不會被切掉
        self.helpLabel = ThUiLabelAnnotation(tr_key='hair.ui.hair_card2_curve.output_mesh_nurbs_grp_prefix_guide_re_runs_use_n')
        self.helpLabel.setWordWrap(True)
        self.helpLabel.setMinimumWidth(0)
        self.helpLabel.setSizePolicy(
            QtWidgets.QSizePolicy.Ignored, QtWidgets.QSizePolicy.Preferred)
        self.layout.addWidget(self.helpLabel, 0)

    def _curveEndpointSectionF(self):
        """曲線端點選取：把目前選取的 NURBS 曲線換成頭／尾 CV。"""
        grpBox, layout = thUiSectionF(self.layout, title_key='hair.ui.hair_card2_curve.curve_endpoint_selection')
        self.curveEndpointSection = grpBox
        _, buttons = thUiButtonRowF(layout, [
            ('hair.ui.hair_card2_curve.select_head_cv',
             lambda: self._selectCurveEndpointF(h2c.CURVE_END_HEAD), 1),
            ('hair.ui.hair_card2_curve.select_tail_cv',
             lambda: self._selectCurveEndpointF(h2c.CURVE_END_TAIL), 1),
        ])
        self.selectHeadButton, self.selectTailButton = buttons
        setKeyText(self.selectHeadButton, 'hair.ui.hair_card2_curve.convert_the_selection_of_selected_nurbs_curves_t', 'toolTip')
        setKeyText(self.selectTailButton, 'hair.ui.hair_card2_curve.convert_the_selection_of_selected_nurbs_curves_t_2', 'toolTip')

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

    def _fitWrappedLabelF(self, label):
        """wordWrap 的 QLabel 在版面定寬後，把最小高度補到實際換行需要的高度。"""
        width = label.width()
        if width <= 0:
            return
        need = label.heightForWidth(width)
        if need > 0 and label.minimumHeight() != need:
            label.setMinimumHeight(need)

    def _onLanguageChangedF(self):
        self._alignRowHeightsF()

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
            self._printF(tr('hair.ui.hair_card2_curve.select_a_scalp_object_in_the_scene_first'))
            return
        self._scalpUserTouched = True
        self.scalpEdit.setText(selected[0].split('|')[-1])
        self._printF(tr('hair.ui.hair_card2_curve.scalp_object_set_to_s_fmt', p0=selected[0]))

    def _resetF(self):
        self._scalpUserTouched = False
        self.samplesSpin.setValue(h2c.DEFAULT_SAMPLES)
        self.minLenSpin.setValue(h2c.DEFAULT_MIN_LEN)
        self.orientCombo.setCurrentIndex(0)
        self.scalpEdit.setText(h2c.DEFAULT_SCALP)
        self.prefixEdit.setText('')
        self._printF(tr('hair.ui.hair_card2_curve.options_reset_scene_unchanged'))

    def _runF(self):
        if not (cmds.ls(selection=True) or []):
            self._printF(tr('hair.ui.hair_card2_curve.nothing_selected_select_the_hair_card_mesh_es_to'))
            return
        samples = int(self.samplesSpin.value())
        minLen = float(self.minLenSpin.value())
        orient = self.orientCombo.currentData() or 'y'
        scalp = (self.scalpEdit.text() or '').strip()
        prefix = (self.prefixEdit.text() or '').strip() or None
        self._printF(tr('hair.ui.hair_card2_curve.converting_d_selected_objects_fmt', p0=len(cmds.ls(selection=True) or [])))
        try:
            results = h2c.thConvertSelectedHairCardsF(
                samples=samples, min_len=minLen, orient=orient,
                scalp=scalp, prefix=prefix, verbose=False)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('hair.ui.hair_card2_curve.conversion_failed_s_fmt', p0=exc))
            return
        if not results:
            self._printF(tr('hair.ui.hair_card2_curve.no_convertible_poly_mesh_in_selection'))
            return
        self._printSummaryF(results)
        curves = sum(item.get('curves', 0) for item in results)
        skipped = sum(item.get('skipped', 0) for item in results)
        failed = [item for item in results if item.get('error')]
        if failed:
            self._printF(tr('hair.ui.hair_card2_curve.done_d_meshes_d_succeeded_d_failed_d_curves_d_ca_fmt', p0=len(results), p1=len(results) - len(failed), p2=len(failed), p3=curves, p4=skipped))
        else:
            self._printF(tr('hair.ui.hair_card2_curve.done_d_meshes_d_curves_d_cards_skipped_fmt', p0=len(results), p1=curves, p2=skipped))

    def _selectCurveEndpointF(self, end):
        """工具列「選取頭頂點／尾頂點」：呼叫核心把選取換成端點 CV。"""
        try:
            targets = h2c.thSelectCurveEndpointCVsF(end=end, verbose=False)
        except Exception as exc:  # pragma: no cover - 失敗要講清楚原因
            self._printF(tr('hair.ui.hair_card2_curve.selecting_endpoint_failed_s_fmt', p0=exc))
            return
        if not targets:
            self._printF(tr('hair.ui.hair_card2_curve.no_nurbs_curves_in_selection_selection_unchanged'))
            return
        if end == h2c.CURVE_END_TAIL:
            self._printF(
                tr('hair.ui.hair_card2_curve.selected_the_tail_cv_of_d_curve_s_fmt', p0=len(targets)))
        else:
            self._printF(
                tr('hair.ui.hair_card2_curve.selected_the_head_cv_of_d_curve_s_fmt', p0=len(targets)))

    def _printSummaryF(self, results):
        """把核心回傳的統計印到 stdout（一個 mesh 兩行：身分＋數字）。"""
        lines = []
        for index, stats in enumerate(results, 1):
            if stats.get('error'):
                lines.append(tr('hair.ui.hair_card2_curve.02d_s_failed_fmt', p0=index, p1=stats.get('mesh')))
                lines.append(tr('hair.ui.hair_card2_curve.s_fmt', p0=stats.get('error')))
                continue
            lines.append(tr('hair.ui.hair_card2_curve.02d_s_s_fmt', p0=index, p1=stats.get('mesh'), p2=stats.get('group')))
            lines.append(tr('hair.ui.hair_card2_curve.d_curves_skipped_d_length_2f_2f_centerline_dista_fmt', p0=stats.get('curves', 0), p1=stats.get('skipped', 0), p2=stats.get('length_min', 0.0), p3=stats.get('length_max', 0.0), p4=stats.get('offset_median', 0.0), p5=stats.get('offset_max', 0.0)))
        lines.append('')
        failed = len([item for item in results if item.get('error')])
        if failed:
            lines.append(tr('hair.ui.hair_card2_curve.total_d_meshes_d_failed_d_curves_fmt', p0=len(results), p1=failed, p2=sum(item.get('curves', 0) for item in results)))
        else:
            lines.append(tr('hair.ui.hair_card2_curve.total_d_meshes_d_curves_fmt', p0=len(results), p1=sum(item.get('curves', 0) for item in results)))
        self._printF('\n'.join(lines))

    def _printF(self, text):
        """操作反饋一律 print 到 Maya Script Editor（stdout），加工具前綴。"""
        lines = str(text or '').splitlines() or ['']
        for line in lines:
            if line:
                print('%s %s' % (TOOL_LOG_PREFIX, line))
            else:
                print(TOOL_LOG_PREFIX)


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

    # ifSpacerItem=False：這是短表單，不需要捲軸，內容高度由各區段實際 sizeHint 決定。
    window = ThUiOther(ThUiToolBoxHairCard2Curve, False, 380, None, parent=parent)
    window.setWindowTitle('%s v%s' % (WINDOW_TITLE, h2c.__version__))
    window.setProperty('h2cVersion', h2c.__version__)
    top = window.toolBox.topBotton
    for button in (top.copyWidgetButton, top.help, top.demo):
        button.hide()
    # 保留 top title bar（工具標題列），只隱藏 +／...／? 按鈕；與主工具「+」一致
    top.show()
    # 視窗變高時讓工具箱跟著長，版面撐滿視窗
    window.toolBox.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.toolBox.widget.setSizePolicy(
        QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
    window.show()
    _WINDOW = window
    if app is not None:
        app.processEvents()
    # 版面定寬後再算一次高度：說明文字換行後的高度才算得準
    try:
        box = window.toolBox
        box._alignRowHeightsF()
        window.setSizeF()
        # 留一點底邊餘裕：說明文字換行時不會把最底部的「曲線頂點選取」
        # 區段擠出視窗
        window.resize(window.width(), window.height() + ThUiConfig.pxF(14))
    except RuntimeError:
        pass
    return window


def thCloseHairCard2CurveWindowF():
    """關掉所有髮片轉曲線視窗（沒開就什麼都不做）。"""
    global _WINDOW
    windows = []
    if _WINDOW is not None:
        windows.append(_WINDOW)
    _WINDOW = None
    app = QtWidgets.QApplication.instance()
    if app is not None and hasattr(app, 'topLevelWidgets'):
        for widget in list(app.topLevelWidgets()):
            try:
                # 只收獨立視窗（ThUiOther）；主工具內嵌的實例不是頂層視窗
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
    from dev.thDevInstall import thDevRunUiF
    thDevRunUiF('thHairCard2Curve', 'thShowHairCard2CurveWindowF')
