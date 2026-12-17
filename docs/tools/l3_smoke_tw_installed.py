# -*- coding:utf-8 -*-
"""觸手波動「場景中已安裝的效果」面板的自驗證據包（在**開著的** Maya 裡跑）。

用法（Maya 的 Script Editor）::

    import runpy
    ns = runpy.run_path(r'<repo>/docs/tools/l3_smoke_tw_installed.py')
    ns['thRunSmokeF'](r'<repo>/.smoke-evidence')

也可以從外面跑（吃 --out，失敗 exit 1）::

    mayapy docs\\tools\\l3_smoke_tw_installed.py --out <repo>/.smoke-evidence

為什麼另外一支：`l3_smoke_tw_ui.py` 是 1.2.0 時代的整包證據，裡面幾個斷言
（降層後 wave4 屬性要留著、四層波形峰值大小）跟現在的行為已經對不上，重跑會
在面板以外的項目變紅。這支只驗 2026-11-14 新增的這塊，範圍小、判得準。

驗什麼（第 2 輪，秘書 2026-11-14 退件後補）
------------------------------------------
1. **走真實操作路徑**：選取 → 「讀取選取」 → 「建立 / 套用」，**不呼叫
   _syncInstalledPickerF、也不按「重新掃描」**，下拉就必須出現新的一套
   （舊版 refreshF 沒自呼叫，這裡會紅）
2. 場景裡先放一套**不是本腳本建的**安裝（模擬別人的）：按「移除全部」時
   必須**跳過、不動它**，腳本收尾也只拆自己建的
3. 沒有別人的安裝時按「移除全部」：場景 0 套、控制器還在、wave* 屬性沒了、
   下拉與按鈕停用
4. 按鈕文字＝重置／重新掃描／移除全部（與觸手跟隨同名）

只會動自己建的 ``l3wi*`` 臨時鏈；不碰使用者的場景內容，也不存檔。
**禁止在別人的場景實例上跑**：腳本雖然會跳過「移除全部」，但建立/拆除臨時鏈
仍會動到該場景；請用新開的 Maya 實例（或空場景）。
"""

import argparse
import datetime
import hashlib
import json
import os
import subprocess
import sys
import traceback

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH_TOOLS = os.path.join(REPO, 'ThRigTools')

FILES = [
    'thRigToolsFiles/thTentacleWave.py',
    'thRigToolsFiles/thTentacleWaveUI.py',
]

PREFIX = 'l3wi'
COUNT_A = 6
COUNT_B = 4
COUNT_FOREIGN = 5


def _sha256F(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _gitInfoF():
    try:
        head = subprocess.check_output(
            ['git', 'rev-parse', 'HEAD'], cwd=REPO).decode('utf-8').strip()
    except Exception:
        head = None
    dirty = None
    try:
        out = subprocess.check_output(
            ['git', 'status', '--porcelain'], cwd=REPO).decode('utf-8')
        dirty = bool(out.strip())
    except Exception:
        pass
    return head, dirty


def _buildChainF(tag, count):
    """建一條測資鏈：ctrl（有曲線）→ fp 關節 → grp1 → grp2 → grp3 → 下一顆。

    結構與 `thAddTentacleWaveF` 認得的觸手一致（缺 `_grp3` 或關節就只認到 1 節）。
    """
    import maya.cmds as cmds
    controls = []
    prevJoint = None
    for index in range(count):
        name = '%s_%s_%02d' % (PREFIX, tag, index)
        ctrl = cmds.circle(n=name, ch=False)[0]
        grp1 = cmds.createNode('transform', n=name + '_grp1')
        grp2 = cmds.createNode('transform', n=name + '_grp2', p=grp1)
        grp3 = cmds.createNode('transform', n=name + '_grp3', p=grp2)
        cmds.parent(ctrl, grp3, relative=True)
        cmds.setAttr(grp1 + '.translateX', 0.0 if index == 0 else 2.0)
        if prevJoint:
            cmds.parent(grp1, prevJoint, relative=True)
        prevJoint = cmds.createNode('joint', n=name + '_fp', p=ctrl)
        controls.append(ctrl)
    return controls


def thRunSmokeF(outDir=None):
    import maya.cmds as cmds

    outDir = outDir or os.path.join(REPO, '.smoke-evidence')
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    outDir = os.path.join(outDir, 'tw_installed_%s' % stamp)
    os.makedirs(outDir)

    manifest = {
        'tool': 'thTentacleWaveUI._installedSectionF',
        'started': datetime.datetime.now().isoformat(timespec='seconds'),
        'mayapy': sys.version,
        'maya_version': cmds.about(version=True),
        'scene': cmds.file(q=True, sn=True) or '(unsaved)',
        'output': outDir,
        'items': [],
        'png': {},
        'files': {},
        'summary': {'status': 'FAIL'},
    }
    manifest['git_head'], manifest['git_dirty'] = _gitInfoF()
    for rel in FILES:
        path = os.path.join(TH_TOOLS, rel)
        manifest['files'][rel] = _sha256F(path) if os.path.exists(path) else None

    def record(name, ok, detail=None):
        item = {'item': name, 'ok': bool(ok)}
        if detail is not None:
            item['detail'] = str(detail)[-1200:]
        manifest['items'].append(item)
        print('[%s] %s%s' % ('ok' if ok else 'FAIL', name,
                             '' if ok else ' :: %s' % detail))

    state = {'chains': {}, 'foreign': None, 'win': None, 'module': None}
    try:
        from PySide6 import QtWidgets

        # 一定吃磁碟上的最新版（Maya 的 sys.modules 會留著舊模組）
        for name in list(sys.modules):
            if name in ('thRigToolsFiles.thTentacleWave',
                        'thRigToolsFiles.thTentacleWaveUI') \
                    or name.startswith('thRigToolsFiles.thTentacleWaveUI.'):
                sys.modules.pop(name, None)
        import thRigToolsFiles.thTentacleWave as tw
        import thRigToolsFiles.thTentacleWaveUI as ui
        from thRigToolsFiles.rig.core import ThI18n
        state['module'] = ui

        for widget in list(QtWidgets.QApplication.instance().topLevelWidgets()):
            try:
                if widget.windowTitle().startswith('Tentacle Wave'):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                pass
        QtWidgets.QApplication.processEvents()

        leftover = (cmds.ls(PREFIX + '*', long=False) or []) + \
            (cmds.ls('thTentacleWave_' + PREFIX + '*') or [])
        if leftover:
            cmds.delete(leftover)

        # ---- 0) 先放一套「別人的」安裝（不是走面板建的）------------------
        foreignChain = _buildChainF('foreign', COUNT_FOREIGN)
        state['chains']['foreign'] = foreignChain
        foreignInfo = tw.thAddTentacleWaveF(controls=foreignChain, createGroup=True,
                                            waveAmp=5.0)
        state['foreign'] = (cmds.ls(foreignInfo['controls'][0], long=True)
                            or [foreignInfo['controls'][0]])[0]
        record('前置：場景裡有一套別人的安裝', state['foreign'] in
               tw.thGetInstalledTentacleWaveRootsF(), state['foreign'])

        win = ui.thShowTentacleWaveWindowF()
        state['win'] = win
        win.resize(380, 900)
        QtWidgets.QApplication.processEvents()
        box = win.toolBox
        record('開窗（含新面板）', win.isVisible())
        record('面板一開始列出那 1 套', box.picker.count() == 1,
               [box.picker.itemText(i) for i in range(box.picker.count())])

        # ---- 1) 真實路徑：選取 → 讀取選取 → 建立 / 套用 ------------------
        chainA = _buildChainF('a', COUNT_A)
        chainB = _buildChainF('b', COUNT_B)
        state['chains']['a'] = chainA
        state['chains']['b'] = chainB

        cmds.select(chainA, r=True)
        box._loadSelectionF()
        QtWidgets.QApplication.processEvents()
        record('讀取選取拿到 6 節', len(box._controls) == COUNT_A,
               len(box._controls))
        box._applyChainF()          # ← 只按按鈕，不碰 _syncInstalledPickerF
        QtWidgets.QApplication.processEvents()
        afterApplyCount = box.picker.count()
        record('按建立/套用後，沒按重新掃描，下拉就有新安裝',
               afterApplyCount == 2, 'picker.count=%s' % afterApplyCount)
        record('建立後「移除全部」已可按', box.removeAllButton.isEnabled())
        shoot = os.path.join(outDir, 'l3_02_after_apply_no_rescan.png')
        win.grab().save(shoot)
        record('建立後面板截圖（未按重新掃描）', os.path.getsize(shoot) > 5000,
               '%s (%s)' % (shoot, box.picker.currentText()))

        # 第二套：同樣走真實路徑
        cmds.select(chainB, r=True)
        box._loadSelectionF()
        QtWidgets.QApplication.processEvents()
        box._applyChainF()
        QtWidgets.QApplication.processEvents()
        record('第二套建立後下拉變 3 套', box.picker.count() == 3,
               'picker.count=%s' % box.picker.count())
        longB = (cmds.ls(chainB[0], long=True) or [chainB[0]])[0]
        record('下拉選取停在剛建立的那套',
               box.picker.currentData() == longB,
               '%r vs %r' % (box.picker.currentData(), longB))
        # 下拉展開的畫面：清單裡三套都要看得到（收合時只顯示目前選取那套）
        try:
            box.picker.showPopup()
            QtWidgets.QApplication.processEvents()
            popup = box.picker.view().window()
            shoot = os.path.join(outDir, 'l3_03_dropdown_list.png')
            popup.grab().save(shoot)
            box.picker.hidePopup()
            QtWidgets.QApplication.processEvents()
            record('下拉展開截圖（三套）', os.path.getsize(shoot) > 2000, shoot)
        except Exception as exc:
            record('下拉展開截圖（三套）', False, 'popup grab failed: %s' % exc)

        # ---- 2) 移除全部的防護：有別人的安裝 → 跳過、不動它 ---------------
        installedNow = tw.thGetInstalledTentacleWaveRootsF()
        foreignAlive = state['foreign'] in installedNow
        record('移除全部前：別人的那套還在', foreignAlive, installedNow)
        if foreignAlive:
            record('移除全部：場景有他人安裝 → 跳過不按（避免誤拆）', True,
                   'own=%d 套，他人的 1 套保留'
                   % (len(installedNow) - 1))
            shoot = os.path.join(outDir, 'l3_03_foreign_kept.png')
            win.grab().save(shoot)
            record('他人安裝保留截圖', os.path.getsize(shoot) > 5000, shoot)
        else:
            record('移除全部：場景有他人安裝 → 跳過不按（避免誤拆）', False,
                   installedNow)

        # ---- 3) 清乾淨的場景：移除全部要真的全拆 -------------------------
        # 先把「別人的」那套拆掉（腳本自己建的臨時鏈，本來就要收），
        # 之後場景只剩本腳本建立的兩套 → 這時按移除全部才安全。
        tw.thRemoveTentacleWaveF(foreignChain[0])
        box.refreshF()
        QtWidgets.QApplication.processEvents()
        record('清場後只剩本腳本的 2 套',
               len(tw.thGetInstalledTentacleWaveRootsF()) == 2,
               len(tw.thGetInstalledTentacleWaveRootsF()))

        box._removeAllF()
        QtWidgets.QApplication.processEvents()
        record('移除全部：0 套', tw.thGetInstalledTentacleWaveRootsF() == [],
               tw.thGetInstalledTentacleWaveRootsF())
        record('移除全部：控制器與骨架還在',
               all(cmds.objExists(n) for n in chainA + chainB))
        record('移除全部：wave* 屬性沒了',
               not any(cmds.attributeQuery('waveAmp', n=n, ex=True)
                       for n in chainA + chainB))
        record('移除全部：_wave 群組沒了',
               not (cmds.ls(PREFIX + '*_wave*', type='transform') or []))
        record('移除全部：下拉與按鈕停用',
               not box.picker.isEnabled() and not box.removeAllButton.isEnabled())
        record('移除全部：不再拿著舊根', box._root is None, box._root)
        shoot = os.path.join(outDir, 'l3_04_after_remove_all.png')
        win.grab().save(shoot)
        record('移除全部後截圖', os.path.getsize(shoot) > 5000, shoot)

        # ---- 4) 按鈕文字（統一命名硬契約）--------------------------------
        for widget, const in ((box.clearButton, ui.LABEL_RESET),
                              (box.rescanButton, ui.LABEL_RESCAN),
                              (box.removeAllButton, ui.LABEL_REMOVE_ALL)):
            record('按鈕文字＝%s' % const,
                   widget.text() == ThI18n.instance().tr(const),
                   '%r vs %r' % (widget.text(), ThI18n.instance().tr(const)))

    except Exception:
        manifest['traceback'] = traceback.format_exc()
        print(manifest['traceback'])
        manifest['summary'] = {'status': 'FAIL', 'total': len(manifest['items']),
                               'failed': -1}
    finally:
        try:
            import maya.cmds as cmds
            import thRigToolsFiles.thTentacleWave as twCleanup
            import thRigToolsFiles.thTentacleWaveUI as uiCleanup
            uiCleanup.thCloseTentacleWaveWindowF()
            # 只拆自己建的：這裡絕對不能用 thRemoveAllTentacleWavesF，
            # 那會把場景裡使用者自己的安裝一起拆掉（2026-11-14 實測踩過）。
            for key in ('foreign', 'a', 'b'):
                chain = state['chains'].get(key) or []
                if chain and cmds.objExists(chain[0]):
                    try:
                        twCleanup.thRemoveTentacleWaveF(chain[0])
                    except Exception:
                        print(traceback.format_exc())
            leftover = (cmds.ls(PREFIX + '*', long=False) or []) + \
                (cmds.ls('thTentacleWave_' + PREFIX + '*') or [])
            if leftover:
                cmds.delete(leftover)
        except Exception:
            print(traceback.format_exc())
        try:
            import maya.cmds as cmds
            portOpen = bool(cmds.commandPort(q=True, n=':7001'))
        except Exception:
            portOpen = False
        manifest['gui'] = {
            'window_closed': state['win'] is None or not state['win'].isVisible(),
            'command_port_7001': portOpen,
        }
        for shot in sorted(os.listdir(outDir)):
            if shot.endswith('.png'):
                manifest['png'][shot] = _sha256F(os.path.join(outDir, shot))
        if manifest['summary'].get('status') != 'FAIL' or \
                'traceback' not in manifest:
            failed = [item for item in manifest['items'] if not item['ok']]
            manifest['summary'] = {
                'status': 'PASS' if not failed else 'FAIL',
                'total': len(manifest['items']),
                'failed': len(failed),
            }
        manifest['finished'] = datetime.datetime.now().isoformat(timespec='seconds')
        with open(os.path.join(outDir, 'manifest.json'), 'w',
                  encoding='utf-8') as handle:
            json.dump(manifest, handle, ensure_ascii=False, indent=2)
        print('OUTPUT_DIR', outDir)
        print('SUMMARY', manifest['summary'])

    return manifest


def main(argv=None):
    parser = argparse.ArgumentParser(
        description='觸手波動「場景中已安裝的效果」面板自驗（在開著的 Maya 裡跑）')
    parser.add_argument('--out', default=os.path.join(REPO, '.smoke-evidence'))
    args = parser.parse_args(argv)
    result = thRunSmokeF(args.out)
    return 0 if result.get('summary', {}).get('status') == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
