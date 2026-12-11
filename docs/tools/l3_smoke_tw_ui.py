# -*- coding:utf-8 -*-
"""觸手波動 UI 的自驗證據包（在**開著的** Maya 裡跑，不要用 mayapy）。

用法（Maya 的 Script Editor）::

    import runpy
    ns = runpy.run_path(r'<repo>/docs/tools/l3_smoke_tw_ui.py')
    ns['thRunSmokeF'](r'<repo>/.smoke-evidence')

輸出（每次一個時間戳資料夾）
----------------------------
    l3_01_window_empty.png      未讀取鏈：參數區變灰
    l3_02_window_mounted.png    10 節臨時鏈已掛上、滑桿有值
    l3_03_window_layers4.png    層數切到 4：第 3／4 層面板出現
    l3_04_window_layers2.png    層數降回 2：面板收起、wave3* 屬性與 key 都還在
    l3_05_window_tri.png        第 1 層切三軸：X／Y／Z 各自振幅／相位
    l3_06_window_rebuild.png    「重建」按鈕：只換表達式、key 不動
    l3_07_window_preset.png     套用「螺旋」預設、第 2 層開啟
    l3_08_window_preview.png    預覽相位中途
    l3_08b_installed_panel.png  「場景中已安裝的效果」面板（兩套）
    l3_09_window_cleared.png    重置後（只動 UI）
    l3_10_window_no_install.png 移除全部後：沒有安裝、下拉與按鈕停用
    manifest.json               時間／Maya 版本／git HEAD／檔案 sha256／每張 PNG sha256
    stdout.txt                  原始輸出

只會動自己建的 ``l3tw_*`` 臨時鏈，跑完會拆掉；不碰使用者的場景內容，也不存檔。
"""

import datetime
import hashlib
import json
import os
import sys
import traceback

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH_TOOLS = os.path.join(REPO, 'ThRigTools')

FILES = [
    'thRigToolsFiles/thTentacleWaveUI.py',
    'thRigToolsFiles/thTentacleWave.py',
    'install_tentacleWave.py',
]

CHAIN_PREFIX = 'l3tw'
CHAIN_COUNT = 10


class _Tee(object):
    def __init__(self, stream, path):
        self.stream = stream
        self.file = open(path, 'w', encoding='utf-8', newline='\n')

    def write(self, data):
        self.stream.write(data)
        self.file.write(data)

    def flush(self):
        self.stream.flush()
        self.file.flush()


def _sha256F(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _gitHeadF():
    git = os.path.join(REPO, '.git', 'HEAD')
    try:
        with open(git, 'r', encoding='utf-8') as handle:
            head = handle.read().strip()
        if head.startswith('ref: '):
            refPath = os.path.join(REPO, '.git', head[5:].replace('/', os.sep))
            with open(refPath, 'r', encoding='utf-8') as handle:
                return handle.read().strip()
        return head
    except Exception:
        return '<unknown>'


def thRunSmokeF(outRoot=None):
    """跑一輪 UI 證據採集；回傳 manifest dict。"""
    import maya.cmds as cmds

    if TH_TOOLS not in sys.path:
        sys.path.insert(0, TH_TOOLS)

    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    outDir = os.path.join(outRoot or os.path.join(REPO, '.smoke-evidence'),
                          'tw_ui_%s' % stamp)
    os.makedirs(outDir, exist_ok=True)

    manifest = {
        'tool': 'thTentacleWaveUI',
        'started': datetime.datetime.now().isoformat(timespec='seconds'),
        'maya_version': cmds.about(version=True),
        'git_head': _gitHeadF(),
        'repo': REPO,
        'files': {},
        'items': [],
        'png': {},
        'summary': {'status': 'FAIL'},
    }
    for rel in FILES:
        path = os.path.join(TH_TOOLS, rel)
        manifest['files'][rel] = _sha256F(path) if os.path.exists(path) else None

    def record(name, ok, detail=None):
        item = {'item': name, 'ok': bool(ok)}
        if detail:
            item['detail'] = str(detail)[-1200:]
        manifest['items'].append(item)
        print('[%s] %s%s' % ('ok' if ok else 'FAIL', name,
                             '' if ok else ' :: %s' % detail))

    oldTee = sys.stdout
    sys.stdout = _Tee(oldTee, os.path.join(outDir, 'stdout.txt'))
    state = {'chain': [], 'win': None, 'module': None}
    try:
        from PySide6 import QtCore, QtWidgets

        # 一定吃磁碟上的最新版：Maya 的 sys.modules 會留著舊模組，重跑會拿到舊 UI
        for name in list(sys.modules):
            if name in ('thRigToolsFiles.thTentacleWave',
                        'thRigToolsFiles.thTentacleWaveUI') \
                    or name.startswith('thRigToolsFiles.thTentacleWaveUI.'):
                sys.modules.pop(name, None)

        import thRigToolsFiles.thTentacleWave as tw
        import thRigToolsFiles.thTentacleWaveUI as ui
        state['module'] = ui

        # 先關掉舊版視窗，避免拿到快取模組的 UI
        for widget in list(QtWidgets.QApplication.instance().topLevelWidgets()):
            try:
                if widget.windowTitle() == 'Tentacle Wave':
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                pass
        QtWidgets.QApplication.processEvents()

        # 清掉上次沒拆乾淨的同名臨時鏈（含 joint 與表達式）
        leftover = cmds.ls(CHAIN_PREFIX + '*', long=False) or []
        if leftover:
            cmds.delete(leftover)
        leftover = cmds.ls('thTentacleWave_' + CHAIN_PREFIX + '*') or []
        if leftover:
            cmds.delete(leftover)

        # 10 節臨時鏈，結構照專案裡的觸手（測試用同一套）：
        #   ctrl（有曲線）→ 子關節 fp → grp1 → grp2 → grp3 → 下一顆 ctrl
        # 一定要有 `_grp3` 與 fp 關節：thAddTentacleWaveF 驅動的是 _grp3，抓鏈也靠
        # 「關節 → 下一個有 shape 的 transform」，純 transform 串它會只認到 1 節
        # （1.2.0 之後新建鏈一律要這種結構，舊證據腳本就是漏了這層而建不起來）。
        chain = []
        prevJoint = None
        for i in range(CHAIN_COUNT):
            name = '%s_%02d' % (CHAIN_PREFIX, i)
            ctrl = cmds.circle(n=name, ch=False)[0]
            grp1 = cmds.createNode('transform', n=name + '_grp1')
            grp2 = cmds.createNode('transform', n=name + '_grp2', p=grp1)
            grp3 = cmds.createNode('transform', n=name + '_grp3', p=grp2)
            cmds.parent(ctrl, grp3, relative=True)
            cmds.setAttr(grp1 + '.translateX', 0.0 if i == 0 else 2.0)
            if prevJoint:
                cmds.parent(grp1, prevJoint, relative=True)
            prevJoint = cmds.createNode('joint', n=name + '_fp', p=ctrl)
            chain.append(ctrl)
        state['chain'] = chain
        record('臨時鏈長度 18',
               abs(cmds.xform(chain[-1], q=True, ws=True, t=True)[0] - 18.0) < 1e-4)

        win = ui.thShowTentacleWaveWindowF()
        state['win'] = win
        win.resize(380, 880)
        QtWidgets.QApplication.processEvents()
        record('開窗', win.isVisible())

        shoot = os.path.join(outDir, 'l3_01_window_empty.png')
        win.grab().save(shoot)
        record('未掛載時截圖', os.path.getsize(shoot) > 5000, shoot)

        cmds.select(chain, r=True)
        win.toolBox._loadSelectionF()
        win.toolBox._applyChainF()
        QtWidgets.QApplication.processEvents()
        expr = 'thTentacleWave_%s_00' % CHAIN_PREFIX
        record('讀取選取＋建立', cmds.objExists(expr) and
               cmds.attributeQuery('waveAmp', n=chain[0], ex=True))
        record('自動建立 10 個 _wave 群組',
               len(cmds.ls(CHAIN_PREFIX + '*_wave*', type='transform') or []) == CHAIN_COUNT)

        shoot = os.path.join(outDir, 'l3_02_window_mounted.png')
        win.grab().save(shoot)
        record('掛載後截圖', os.path.getsize(shoot) > 5000, shoot)

        # 數值框寬度一致且約原本 2/3
        widths = set(win.toolBox._rows[key].spin.width() for key in
                     ('waveAmp', 'waveLength', 'wavePhase', 'waveTipGain',
                      'wave2Amp', 'wave2Length', 'wave2Phase', 'wave2TipGain'))
        record('數值框等寬且約 2/3', len(widths) == 1 and list(widths)[0] < 60,
               sorted(widths))

        # 列表高度滑桿
        before = win.toolBox.chainList.height()
        win.toolBox.listSlider.setValue(240)
        QtWidgets.QApplication.processEvents()
        after = win.toolBox.chainList.height()
        record('列表高度可調', before != after and after == 240,
               '%s -> %s' % (before, after))
        win.toolBox.listSlider.setValue(140)
        QtWidgets.QApplication.processEvents()

        # ---- C1 多層：層數控制、第 3／4 層面板、降層保 key --------------
        combo = win.toolBox.layerCountCombo
        layerGroups = win.toolBox._layerGroups
        record('層數選單為 2／3／4',
               [combo.itemData(i) for i in range(combo.count())] == [2, 3, 4],
               [combo.itemData(i) for i in range(combo.count())])
        record('預設 2 層時第 3／4 層面板隱藏',
               combo.currentData() == 2
               and not layerGroups[3].isVisible() and not layerGroups[4].isVisible(),
               'combo=%s v3=%s v4=%s' % (combo.currentData(),
                                         layerGroups[3].isVisible(),
                                         layerGroups[4].isVisible()))

        combo.setCurrentIndex(combo.findData(4))
        QtWidgets.QApplication.processEvents()
        record('切到 4 層：wave3*／wave4* 屬性已補上',
               all(cmds.attributeQuery(name, n=chain[0], ex=True)
                   for name in ('wave3Enable', 'wave3Amp', 'wave3Phase',
                                'wave3Axis', 'wave4Enable', 'wave4Amp',
                                'wave4Phase', 'wave4Axis'))
               and cmds.getAttr(chain[0] + '.waveLayerCount') == 4,
               cmds.getAttr(chain[0] + '.waveLayerCount'))
        record('切到 4 層：第 3／4 層面板可見',
               layerGroups[3].isVisible() and layerGroups[4].isVisible())
        exprText4 = cmds.expression(expr, q=True, s=True) if cmds.objExists(expr) else ''
        record('4 層表達式含第 3／4 層的項',
               all(probe in exprText4 for probe in
                   ('$amp3', '$ph3', '$mv3', '$amp4', '$ph4', '$ms4')))
        # 層數一多視窗就放不下：拍照前把鏈清單收窄、逐次長高到最後一個區塊的底邊
        win.toolBox.listSlider.setValue(50)
        QtWidgets.QApplication.processEvents()

        def _contentBottomF():
            bottom = 0
            layout = win.toolBox.layout
            for index in range(layout.count()):
                widget = layout.itemAt(index).widget()
                if widget is None or not widget.isVisible():
                    continue
                pos = widget.mapTo(win, QtCore.QPoint(0, 0))
                bottom = max(bottom, pos.y() + widget.height())
            return bottom

        for _ in range(6):
            need = _contentBottomF() + 16
            if need <= win.height():
                break
            win.resize(380, max(880, min(need, 2000)))
            QtWidgets.QApplication.processEvents()

        def _insideF(widget):
            pos = widget.mapTo(win, QtCore.QPoint(0, 0))
            return 0 <= pos.y() and pos.y() + widget.height() <= win.height()

        record('4 層時第 4 層面板與層數控制在視窗內（%dpx 高）' % win.height(),
               _insideF(layerGroups[3]) and _insideF(layerGroups[4])
               and _insideF(win.toolBox.layerCountCombo),
               'win=%s g3=%s g4=%s combo=%s'
               % (win.height(), _insideF(layerGroups[3]), _insideF(layerGroups[4]),
                  _insideF(win.toolBox.layerCountCombo)))
        shoot = os.path.join(outDir, 'l3_03_window_layers4.png')
        win.grab().save(shoot)
        record('4 層截圖', os.path.getsize(shoot) > 5000, shoot)

        # 4 組波各自能驅動：逐層只開一層、振幅 2／4／6／8，量尖端偏離靜止位置多少
        cmds.setAttr(chain[0] + '.waveEnable', 0.0)
        for layer in (2, 3, 4):
            cmds.setAttr('%s.wave%dEnable' % (chain[0], layer), 0.0)
        cmds.dgdirty(a=True)
        restTip = cmds.xform(chain[-1], q=True, ws=True, t=True)

        peaks = {}
        for target in (1, 2, 3, 4):
            prefix = 'wave' if target == 1 else 'wave%d' % target
            cmds.setAttr(chain[0] + '.waveEnable', 1.0)
            for layer in (2, 3, 4):
                cmds.setAttr('%s.wave%dEnable' % (chain[0], layer),
                             1.0 if layer == target else 0.0)
            cmds.setAttr('%s.%sAmp' % (chain[0], prefix), 4.0 * target)
            cmds.setAttr('%s.%sAxis' % (chain[0], prefix), 0)   # 全落在同一軸才比得出來
            cmds.setAttr('%s.%sPhase' % (chain[0], prefix), 0.0)
            cmds.dgdirty(a=True)
            tipNow = cmds.xform(chain[-1], q=True, ws=True, t=True)
            peaks[target] = round(max(abs(a - b)
                                      for a, b in zip(tipNow, restTip)), 4)
        record('4 組波各自驅動尖端', all(v > 0.1 for v in peaks.values()), peaks)
        record('4 組波可分別調參（振幅 4/8/12/16 → 位移遞增）',
               all(peaks[a] < peaks[b] for a, b in ((1, 2), (2, 3), (3, 4))), peaks)

        # 收尾前把數值調回一般兩層設定，截圖才讀得懂
        for attr, value in (('waveAmp', 8.0), ('wavePhase', 0.0), ('waveAxis', 0),
                            ('wave2Amp', 6.0), ('wave2Phase', 90.0),
                            ('wave2Axis', 1), ('wave3Amp', 6.0),
                            ('wave3Axis', 1), ('wave4Amp', 6.0),
                            ('wave4Axis', 1)):
            cmds.setAttr('%s.%s' % (chain[0], attr), value)

        # 降回 2 層：屬性、值、已打的 key 都要留
        plug3 = chain[0] + '.wave3Phase'
        cmds.setKeyframe(plug3, time=1, value=0.0)
        cmds.setKeyframe(plug3, time=24, value=90.0)
        keysBefore = list(zip(cmds.keyframe(plug3, q=True, timeChange=True) or [],
                              cmds.keyframe(plug3, q=True, valueChange=True) or []))
        combo.setCurrentIndex(combo.findData(2))
        QtWidgets.QApplication.processEvents()
        keysAfter = list(zip(cmds.keyframe(plug3, q=True, timeChange=True) or [],
                             cmds.keyframe(plug3, q=True, valueChange=True) or []))
        record('降回 2 層：wave3* 屬性仍在、Enable 與 Amp 歸零',
               cmds.attributeQuery('wave3Amp', n=chain[0], ex=True)
               and cmds.getAttr(chain[0] + '.wave3Enable') == 0.0
               and cmds.getAttr(chain[0] + '.wave3Amp') == 0.0
               and cmds.getAttr(chain[0] + '.waveLayerCount') == 2,
               'enable=%s amp=%s count=%s'
               % (cmds.getAttr(chain[0] + '.wave3Enable'),
                  cmds.getAttr(chain[0] + '.wave3Amp'),
                  cmds.getAttr(chain[0] + '.waveLayerCount')))
        record('降回 2 層：已打的 key 原封不動', keysAfter == keysBefore and keysBefore,
               '%s -> %s' % (keysBefore, keysAfter))
        exprText2 = cmds.expression(expr, q=True, s=True) if cmds.objExists(expr) else ''
        record('降回 2 層：表達式回到 2 層', '$amp3' not in exprText2)
        record('降回 2 層：第 3／4 層面板收起',
               not layerGroups[3].isVisible() and not layerGroups[4].isVisible())
        win.toolBox.listSlider.setValue(140)
        win.resize(380, 700)
        QtWidgets.QApplication.processEvents()
        win.resize(380, 880)
        QtWidgets.QApplication.processEvents()
        shoot = os.path.join(outDir, 'l3_04_window_layers2.png')
        shot = win.grab()
        shot.save(shoot)
        record('降回 2 層截圖', os.path.getsize(shoot) > 5000,
               '%s %dx%d' % (shoot, shot.width(), shot.height()))
        for layer in (3, 4):
            cmds.setAttr('%s.wave%dEnable' % (chain[0], layer), 0.0)
        win.toolBox.refreshF()
        QtWidgets.QApplication.processEvents()

        # ---- C3 三軸：第 1 層切成 X／Y／Z 各自振幅／相位 --------------
        triCombo = win.toolBox._triCombos[1]
        triCombo.setCurrentIndex(triCombo.findData(1))
        QtWidgets.QApplication.processEvents()
        record('第 1 層切三軸：屬性按需補上',
               all(cmds.attributeQuery(name, n=chain[0], ex=True)
                   for name in ('waveAxisMode', 'waveAmpX', 'waveAmpY',
                                'waveAmpZ', 'wavePhaseX', 'wavePhaseZ'))
               and cmds.getAttr(chain[0] + '.waveAxisMode') == 1)
        triText = cmds.expression(expr, q=True, s=True)
        record('三軸表達式含 X／Y／Z 三組項',
               all(probe in triText for probe in ('$ampX', '$phY', '$ampZ')))
        triInfo = tw.thGetTentacleWaveInfoF(chain[0])
        record('三軸驅動三軸通道（%d 節 × 3）' % CHAIN_COUNT,
               len(triInfo['driven']) == CHAIN_COUNT * 3, len(triInfo['driven']))
        record('三軸時 legacy 的振幅列收起',
               not win.toolBox._rows['waveAmp'].isVisible()
               and win.toolBox._rows['waveAmpX'].isVisible())

        # 只開 X 軸：X 會動、Y／Z 不動（=每軸獨立）
        cmds.setAttr(chain[0] + '.waveEnable', 1.0)
        cmds.setAttr(chain[0] + '.wave2Enable', 0.0)
        for axis in 'XYZ':
            cmds.setAttr('%s.waveAmp%s' % (chain[0], axis), 0.0)
            cmds.setAttr('%s.wavePhase%s' % (chain[0], axis), 0.0)
        cmds.setAttr(chain[0] + '.waveAmpX', 12.0)
        cmds.dgdirty(a=True)
        waveGroups = cmds.ls(CHAIN_PREFIX + '_*_wave', type='transform') or []

        def _axisPeaksF():
            return dict((axis, round(max(abs(cmds.getAttr(
                '%s.rotate%s' % (node, axis))) for node in waveGroups), 4))
                for axis in 'XYZ')

        peaksX = _axisPeaksF()
        record('三軸只開 X：只有 X 動', bool(waveGroups) and peaksX['X'] > 0.1
               and peaksX['Y'] == 0.0 and peaksX['Z'] == 0.0, peaksX)
        cmds.setAttr(chain[0] + '.waveAmpX', 0.0)
        cmds.setAttr(chain[0] + '.waveAmpZ', 9.0)
        cmds.setAttr(chain[0] + '.wavePhaseZ', 60.0)
        peaksZ = _axisPeaksF()
        record('三軸只開 Z：只有 Z 動', peaksZ['Z'] > 0.1
               and peaksZ['X'] == 0.0 and peaksZ['Y'] == 0.0, peaksZ)
        win.toolBox.refreshF()
        QtWidgets.QApplication.processEvents()
        # 最擠的情況：4 層 + 三軸。1277px 的視窗裡要能滾，重建按鈕不能被擠掉
        tw.thSetWaveLayersF(chain[0], 4)
        win.toolBox.refreshF()
        win.resize(380, 1277)
        QtWidgets.QApplication.processEvents()
        scroll = win.findChild(QtWidgets.QScrollArea)
        scrollMax = scroll.verticalScrollBar().maximum() if scroll is not None else -1
        buttonPos = win.toolBox.rebuildButton.mapTo(win, QtCore.QPoint(0, 0))
        record('1277px 視窗：4 層＋三軸可滾動、重建按鈕沒被擠掉',
               scroll is not None and scrollMax > 0
               and win.toolBox.rebuildButton.isVisible()
               and 0 <= buttonPos.y() < win.height(),
               'scrollMax=%s buttonY=%s win=%s' % (scrollMax, buttonPos.y(), win.height()))
        shoot = os.path.join(outDir, 'l3_05_window_tri.png')
        shot = win.grab()
        shot.save(shoot)
        record('三軸截圖', os.path.getsize(shoot) > 5000,
               '%s %dx%d' % (shoot, shot.width(), shot.height()))
        tw.thSetWaveLayersF(chain[0], 2)
        win.toolBox.refreshF()
        QtWidgets.QApplication.processEvents()

        # ---- 「重建」按鈕：只換表達式、key 不動 -----------------------
        phasePlug = chain[0] + '.wavePhase'
        cmds.setKeyframe(phasePlug, time=1, value=0.0)
        cmds.setKeyframe(phasePlug, time=24, value=45.0)
        keysBefore = list(zip(cmds.keyframe(phasePlug, q=True, timeChange=True) or [],
                              cmds.keyframe(phasePlug, q=True, valueChange=True) or []))
        textBefore = cmds.expression(expr, q=True, s=True)
        win.toolBox._rebuildF()
        QtWidgets.QApplication.processEvents()
        keysAfter = list(zip(cmds.keyframe(phasePlug, q=True, timeChange=True) or [],
                             cmds.keyframe(phasePlug, q=True, valueChange=True) or []))
        successText = win.toolBox.statusLabel.text()
        record('重建成功：key 與表達式都不變、狀態列寫出節數／層數／目標',
               keysAfter == keysBefore
               and cmds.expression(expr, q=True, s=True) == textBefore
               and '已重建' in successText and '節' in successText
               and '層' in successText and '目標' in successText,
               successText)
        win.resize(380, 880)
        QtWidgets.QApplication.processEvents()
        shoot = os.path.join(outDir, 'l3_06_window_rebuild.png')
        shot = win.grab()
        shot.save(shoot)
        record('重建截圖', os.path.getsize(shoot) > 5000,
               '%s %dx%d' % (shoot, shot.width(), shot.height()))

        # 重建失敗（把表達式暫時改名）：狀態列要寫原因、不能靜默
        cmds.rename(expr, expr + '_hide')
        QtWidgets.QApplication.processEvents()
        win.toolBox._rebuildF()
        QtWidgets.QApplication.processEvents()
        failText = win.toolBox.statusLabel.text()
        record('重建失敗：狀態列寫出原因', '重建失敗' in failText, failText[:90])
        cmds.rename(expr + '_hide', expr)
        win.toolBox.refreshF()
        QtWidgets.QApplication.processEvents()

        # 切回 legacy：表達式回到 2 軸、三軸屬性留著
        triCombo.setCurrentIndex(triCombo.findData(0))
        QtWidgets.QApplication.processEvents()
        backText = cmds.expression(expr, q=True, s=True)
        record('切回 legacy：不再有 $ampX，屬性仍在',
               '$ampX' not in backText
               and cmds.attributeQuery('waveAmpX', n=chain[0], ex=True))
        record('切回 legacy：振幅列回來了',
               win.toolBox._rows['waveAmp'].isVisible()
               and not win.toolBox._rows['waveAmpX'].isVisible())

        # 舊場景缺 waveDirection：寫入時要自動補，預覽停止後不能跳回正向
        cmds.deleteAttr(chain[0] + '.waveDirection')
        win.toolBox.refreshF()
        win.toolBox.directionCombo.setCurrentIndex(
            win.toolBox.directionCombo.findData(1))
        QtWidgets.QApplication.processEvents()
        record('舊場景自動補屬性',
               cmds.attributeQuery('waveDirection', n=chain[0], ex=True)
               and cmds.getAttr(chain[0] + '.waveDirection') == 1.0)
        win.toolBox._togglePreviewF()
        for _ in range(3):
            win.toolBox._previewTickF()
        win.toolBox._togglePreviewF()
        QtWidgets.QApplication.processEvents()
        record('預覽停止後方向仍為反向',
               cmds.getAttr(chain[0] + '.waveDirection') == 1.0
               and win.toolBox.directionCombo.currentIndex()
               == win.toolBox.directionCombo.findData(1))
        win.toolBox.directionCombo.setCurrentIndex(
            win.toolBox.directionCombo.findData(0))

        # 滑桿 → 屬性
        win.toolBox._rows['waveAmp'].slider.setValue(400)
        QtWidgets.QApplication.processEvents()
        amp = cmds.getAttr(chain[0] + '.waveAmp')
        record('滑桿寫入 waveAmp', abs(amp - 12.0) < 0.01, amp)

        # 預設
        win.toolBox._applyPresetF('spiral')
        QtWidgets.QApplication.processEvents()
        record('預設 spiral 開啟第 2 層',
               cmds.getAttr(chain[0] + '.wave2Enable') == 1.0)
        shoot = os.path.join(outDir, 'l3_07_window_preset.png')
        win.grab().save(shoot)
        record('預設後截圖', os.path.getsize(shoot) > 5000, shoot)

        # 建立時指定主彎曲軸（鏈沿 X，改用 y 當垂直軸）
        index = win.toolBox.axisCombo.findData('y')
        win.toolBox.axisCombo.setCurrentIndex(index)
        win.toolBox._applyChainF()
        QtWidgets.QApplication.processEvents()
        info = tw.thGetTentacleWaveInfoF(chain[0]) or {}
        record('指定主彎曲軸 y', info.get('axis') == 'y',
               '%s / chainAxis=%s' % (info.get('axis'), info.get('chainAxis')))

        # 播放方向
        win.toolBox.directionCombo.setCurrentIndex(
            win.toolBox.directionCombo.findData(1))
        record('播放方向切反向',
               cmds.getAttr(chain[0] + '.waveDirection') == 1.0)
        win.toolBox.directionCombo.setCurrentIndex(
            win.toolBox.directionCombo.findData(0))

        # 第二條鏈：兩條互不覆蓋
        chain2 = []
        prevJoint2 = None
        for i in range(4):
            name = '%s2_%02d' % (CHAIN_PREFIX, i)
            ctrl = cmds.circle(n=name, ch=False)[0]
            grp1 = cmds.createNode('transform', n=name + '_grp1')
            grp2 = cmds.createNode('transform', n=name + '_grp2', p=grp1)
            grp3 = cmds.createNode('transform', n=name + '_grp3', p=grp2)
            cmds.parent(ctrl, grp3, relative=True)
            cmds.setAttr(grp1 + '.translateX', 0.0 if i == 0 else 2.0)
            if prevJoint2:
                cmds.parent(grp1, prevJoint2, relative=True)
            prevJoint2 = cmds.createNode('joint', n=name + '_fp', p=ctrl)
            chain2.append(ctrl)
        state['chain2'] = chain2
        tw.thAddTentacleWaveF(controls=chain2, createGroup=True, axis='z',
                              waveAmp=3.0)
        record('第二條鏈獨立建立',
               cmds.objExists('thTentacleWave_%s2_00' % CHAIN_PREFIX)
               and cmds.getAttr(chain2[0] + '.waveAmp') == 3.0)

        # 「場景中已安裝的效果」面板：兩套都要列出來（2026-11-14 使用者要求）
        win.toolBox._syncInstalledPickerF()
        QtWidgets.QApplication.processEvents()
        picker = win.toolBox.picker
        record('已安裝面板列出 2 套',
               picker.count() == 2 and all(picker.itemData(i) for i in range(2)),
               [picker.itemText(i) for i in range(picker.count())])
        record('移除全部可按', win.toolBox.removeAllButton.isEnabled())
        win.toolBox._rescanF()
        QtWidgets.QApplication.processEvents()
        record('重新掃描後仍是 2 套', picker.count() == 2,
               picker.count())
        shoot = os.path.join(outDir, 'l3_08b_installed_panel.png')
        win.toolBox.picker.parentWidget().grab().save(shoot)
        record('已安裝面板截圖', os.path.getsize(shoot) > 2000, shoot)

        # 預覽（手動 tick，不依賴事件迴圈）
        cmds.setAttr(chain[0] + '.wavePhase', 0.0)
        win.toolBox.refreshF()
        win.toolBox._togglePreviewF()
        for _ in range(4):
            win.toolBox._previewTickF()
        QtWidgets.QApplication.processEvents()
        record('預覽中途相位有變',
               abs(cmds.getAttr(chain[0] + '.wavePhase')) > 1.0)
        shoot = os.path.join(outDir, 'l3_08_window_preview.png')
        win.grab().save(shoot)
        record('預覽截圖', os.path.getsize(shoot) > 5000, shoot)
        win.toolBox._togglePreviewF()
        record('停止預覽後相位還原',
               abs(cmds.getAttr(chain[0] + '.wavePhase')) < 0.001)

        # 重置：UI 回預設、場景不動
        win.toolBox._clearUiF()
        QtWidgets.QApplication.processEvents()
        record('重置只動 UI',
               win.toolBox._root is None
               and cmds.attributeQuery('waveAmp', n=chain[0], ex=True))
        shoot = os.path.join(outDir, 'l3_09_window_cleared.png')
        win.grab().save(shoot)
        record('重置後截圖', os.path.getsize(shoot) > 5000, shoot)
        cmds.select(chain, r=True)
        win.toolBox._loadSelectionF()

        # 移除：群組、屬性、表達式、父子都要還原
        win.toolBox._removeChainF()
        QtWidgets.QApplication.processEvents()
        record('移除表達式', not cmds.objExists(expr))
        record('移除這條鏈的 _wave 群組',
               not (cmds.ls(CHAIN_PREFIX + '_*_wave*', type='transform') or []))
        record('移除屬性', not cmds.attributeQuery('waveAmp', n=chain[0], ex=True))
        record('父子還原',
               cmds.listRelatives(chain[1], p=True) == [chain[0]])
        record('移除第一條不影響第二條',
               cmds.objExists('thTentacleWave_%s2_00' % CHAIN_PREFIX)
               and cmds.attributeQuery('waveAmp', n=chain2[0], ex=True))

        # 移除全部：第二條也拆掉，面板回到「沒有安裝」
        win.toolBox._syncInstalledPickerF()
        record('剩一套時下拉只有 1 套', win.toolBox.picker.count() == 1,
               win.toolBox.picker.count())
        win.toolBox._removeAllF()
        QtWidgets.QApplication.processEvents()
        record('移除全部：場景 0 套', tw.thGetInstalledTentacleWaveRootsF() == [])
        record('移除全部：第二條鏈的控制還在、屬性沒了',
               cmds.objExists(chain2[0])
               and not cmds.attributeQuery('waveAmp', n=chain2[0], ex=True))
        record('沒有安裝時下拉與移除全部停用',
               not win.toolBox.picker.isEnabled()
               and not win.toolBox.removeAllButton.isEnabled())
        shoot = os.path.join(outDir, 'l3_10_window_no_install.png')
        win.grab().save(shoot)
        record('沒有安裝時截圖', os.path.getsize(shoot) > 5000, shoot)

        for name in os.listdir(outDir):
            if name.endswith('.png'):
                manifest['png'][name] = _sha256F(os.path.join(outDir, name))

        failed = [item for item in manifest['items'] if not item['ok']]
        manifest['summary'] = {
            'status': 'PASS' if not failed else 'FAIL',
            'total': len(manifest['items']),
            'failed': len(failed),
        }
    except Exception:
        manifest['traceback'] = traceback.format_exc()
        print(manifest['traceback'])
        manifest['summary'] = {'status': 'FAIL', 'total': len(manifest['items']),
                               'failed': -1}
    finally:
        # 收乾淨：拆波動、關窗、刪臨時鏈
        try:
            import maya.cmds as cmds
            import thRigToolsFiles.thTentacleWave as twCleanup
            if state['chain'] and state['module'] is not None:
                state['module'].thCloseTentacleWaveWindowF()
                twCleanup.thRemoveTentacleWaveF(state['chain'][0])
            if state.get('chain2'):
                twCleanup.thRemoveTentacleWaveF(state['chain2'][0])
            leftover = cmds.ls(CHAIN_PREFIX + '*', long=False) or []
            if leftover:
                cmds.delete(leftover)
        except Exception:
            print(traceback.format_exc())
        try:
            portOpen = bool(cmds.commandPort(q=True, n=':7001'))
        except Exception:
            portOpen = False
        manifest['gui'] = {
            'window_closed': state['win'] is None or not state['win'].isVisible(),
            'command_port_7001': portOpen,
        }
        manifest['finished'] = datetime.datetime.now().isoformat(timespec='seconds')
        with open(os.path.join(outDir, 'manifest.json'), 'w', encoding='utf-8') as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=2)
        print('OUTPUT_DIR', outDir)
        print('SUMMARY', manifest['summary'])
        sys.stdout.file.close()
        sys.stdout = oldTee

    return manifest


if __name__ == '__main__':
    # mayapy 沒有 GUI，這裡只是留給「明確想用批次跑」的人；正常在 Maya 裡跑。
    result = thRunSmokeF()
    raise SystemExit(0 if result.get('summary', {}).get('status') == 'PASS' else 1)
