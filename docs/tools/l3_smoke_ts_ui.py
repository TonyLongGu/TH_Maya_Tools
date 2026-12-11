# -*- coding:utf-8 -*-
"""L3 smoke：觸手跟隨模擬 UI（thTentacleSpringUI）的 GUI 證據包。

一定要在**真的 Maya GUI** 裡跑（widget.grab 需要 Qt 視窗；mayapy 建 QWidget 會崩）。

用法（Maya Script Editor 或 commandPort）：
    import runpy
    runpy.run_path(r'<repo>/docs/tools/l3_smoke_ts_ui.py', run_name='__main__')

輸出到 ``<repo>\\.smoke-evidence\\ts_ui_<時間>\\``：
    l3_01_window_empty.png      未安裝：參數／烘焙區變灰
    l3_02_window_installed.png  10 節鏈、參數可調
    l3_03_window_reset.png      「重置」後：清單清空、參數回預設
    l3_04_window_baked.png      烘焙 0–40 後狀態
    l3_05_window_removed.png    清除＋移除後回到未安裝
    manifest.json               git HEAD／Maya 版本／模組 sha256／每張 PNG sha256／逐項 ok
    stdout.txt                  原始輸出

流程直接在**目前開啟的場景**上跑（不換檔、不開對話框）：有 joint1_ctrl 就用它，
沒有的話建一條同結構的 10 節臨時鏈，測完刪掉。跑之前請先存檔。
任何一項失敗 → summary.status = FAIL，回傳值帶 status，呼叫端可據此退件。

⚠️ 不要在這個腳本裡加 `cmds.file(...open/save)` 或 `QApplication.processEvents()`：
指令是透過 Maya 的 commandPort 進來的，任何阻塞式操作都會卡死 port 的處理執行緒，
之後就會出現「7001 在 netstat 是 LISTENING、但連上去被拒、重開又 10048」。
真的卡死時的復原（在 Maya Script Editor 貼）：

    import maya.cmds as cmds
    try:
        cmds.commandPort(name="127.0.0.1:7001", close=True)
    except Exception as exc:
        print("close failed:", exc)
    cmds.commandPort(name="127.0.0.1:7001", sourceType="python")

（名稱要跟 `userSetup.py` 建立時一致：`127.0.0.1:7001`，不是 `:7001`。）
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
    'thRigToolsFiles/thTentacleSpringUI.py',
    'thRigToolsFiles/thTentacleSpring.py',
    'install_tentacleSpring.py',
]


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


def _probe_portsF():
    """記錄 commandPort 狀態（7001 殭屍那次就是靠這個看出來的）。"""
    import socket
    result = {}
    for port in (7001, 7011):
        sock = socket.socket()
        sock.settimeout(0.4)
        try:
            sock.connect(('127.0.0.1', port))
            result[str(port)] = 'connect_ok'
        except Exception as exc:
            result[str(port)] = '%s(%s)' % (type(exc).__name__, getattr(exc, 'winerror', ''))
        finally:
            sock.close()
    return result


def _gitHeadF():
    try:
        with open(os.path.join(REPO, '.git', 'HEAD'), 'r', encoding='utf-8') as handle:
            head = handle.read().strip()
        if head.startswith('ref: '):
            ref = os.path.join(REPO, '.git', head[5:].replace('/', os.sep))
            with open(ref, 'r', encoding='utf-8') as handle:
                return handle.read().strip()
        return head
    except Exception:
        return '<unknown>'


def _buildChainF(prefix='l3ts', count=10, spacing=2.0):
    """建一條與正式 rig 同結構的臨時鏈（控制器 → FP joint → grp1..3 → 下一節）。"""
    import maya.cmds as cmds
    root = None
    previousJoint = None
    for index in range(count):
        name = '%s_ctrl%d' % (prefix, index)
        ctrl = cmds.circle(n=name, ch=False)[0]
        grp1 = cmds.createNode('transform', n=name + '_grp1')
        grp2 = cmds.createNode('transform', n=name + '_grp2', p=grp1)
        grp3 = cmds.createNode('transform', n=name + '_grp3', p=grp2)
        cmds.parent(ctrl, grp3, relative=True)
        cmds.setAttr(grp1 + '.translateZ', 8.0 if index == 0 else -spacing)
        if previousJoint is not None:
            cmds.parent(grp1, previousJoint, relative=True)
        previousJoint = cmds.createNode('joint', n=name + '_FP_joint1', p=ctrl)
        if index == 0:
            root = ctrl
    return root


def thRunSmokeF(outRoot=None):
    """跑一輪 UI 證據採集；回傳 manifest。"""
    import maya.cmds as cmds
    from PySide6 import QtWidgets

    if TH_TOOLS not in sys.path:
        sys.path.insert(0, TH_TOOLS)

    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    outDir = os.path.join(outRoot or os.path.join(REPO, '.smoke-evidence'),
                          'ts_ui_%s' % stamp)
    os.makedirs(outDir, exist_ok=True)

    manifest = {
        'tool': 'thTentacleSpringUI',
        'started': datetime.datetime.now().isoformat(timespec='seconds'),
        'maya_version': cmds.about(version=True),
        'maya_pid': os.getpid(),
        'command_ports': _probe_portsF(),
        'git_head': _gitHeadF(),
        'repo': REPO,
        'files': {},
        'items': [],
        'png': {},
        'shots': [],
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

    def shoot(widget, index, tag):
        path = os.path.join(outDir, 'l3_%02d_%s.png' % (index, tag))
        widget.grab().save(path)
        manifest['png'][os.path.basename(path)] = _sha256F(path)
        manifest['shots'].append(os.path.basename(path))
        return path

    oldTee = sys.stdout
    sys.stdout = _Tee(oldTee, os.path.join(outDir, 'stdout.txt'))
    win = None
    try:
        # 一定吃磁碟上的最新版：Maya 的 sys.modules 會留著舊模組
        for name in list(sys.modules):
            if name in ('thRigToolsFiles.thTentacleSpring',
                        'thRigToolsFiles.thTentacleSpringUI') \
                    or name.startswith('thRigToolsFiles.thTentacleSpringUI.'):
                sys.modules.pop(name, None)
        import thRigToolsFiles.thTentacleSpring as ts
        import thRigToolsFiles.thTentacleSpringUI as ui

        # 舊版視窗先關掉，避免拿到快取模組的 UI
        for widget in list(QtWidgets.QApplication.instance().topLevelWidgets()):
            try:
                # 標題帶版本號（Tentacle Spring v1.1.7）：用 startswith 才關得到舊版視窗
                if widget.windowTitle().startswith('Tentacle Spring'):
                    widget.close()
                    widget.deleteLater()
            except RuntimeError:
                pass

        # 只在目前場景上跑（不換檔、不開對話框）：有 joint1_ctrl 就用它，
        # 沒有的話建一條同結構的 10 節臨時鏈，測完刪掉。
        rootName = 'joint1_ctrl'
        built = False
        if not cmds.objExists(rootName):
            rootName = _buildChainF()
            built = True
        record('test_chain', bool(rootName), rootName)

        for root in ts.thGetInstalledTentacleSpringRootsF():
            ts.thRemoveTentacleSpringF(root, clearBake=True)
        cmds.select(clear=True)

        win = ui.thShowTentacleSpringWindowF()
        win.resize(380, 900)
        tb = win.toolBox
        tb.refreshF()
        shoot(win, 1, 'window_empty')
        record('window_empty', tb.chainList.count() == 0 and not tb.bakeButton.isEnabled(),
               'status=%s bakeEnabled=%s' % (tb.statusLabel.text(), tb.bakeButton.isEnabled()))

        # 依使用者實際操作：選「他要的那 9 節」（不含鏈的最上層），按讀取選取
        chainNames = ts.thGetTentacleSpringChainF(rootName)
        selection = chainNames[1:] if len(chainNames) > 1 else chainNames
        cmds.select(selection, replace=True)
        tb._loadSelectionF()
        chain = [tb.chainList.item(i).data(0x0100) for i in range(tb.chainList.count())]
        record('chain_loaded', chain == selection, chain)
        record('chain_count', len(chain) == 9, 'n=%d' % len(chain))
        record('no_root_field', not hasattr(tb, 'rootEdit'), 'rootEdit absent')
        record('chain_numbering',
               '（屬性）' in tb.chainList.item(0).text(),
               tb.chainList.item(0).text())
        record('driver_row', 'driverLabel' in dir(tb), tb.driverLabel.text())

        # 清單已有東西時，單選別的一節再按「讀取選取」必須換成新選的（2026-11-13 回報）
        cmds.select(chainNames[0], replace=True)
        tb._loadSelectionF()
        reloaded = [tb.chainList.item(i).data(0x0100)
                    for i in range(tb.chainList.count())]
        record('reload_follows_selection',
               len(reloaded) == len(chainNames) and reloaded[0] == chainNames[0],
               'head=%s n=%d' % (reloaded[0] if reloaded else None, len(reloaded)))

        # 「重置」：清單與參數回預設；不動場景（場景安裝由「移除」負責）
        tb._resetF()
        defaults = ui.defaultAttrsF()
        values = dict((name, tb._rows[name].spin.value()) for name in tb._rows)
        record('reset_clears_panel',
               tb.chainList.count() == 0 and tb._root is None
               and not tb._rows['springStiffness'].spin.isEnabled()
               and all(abs(values[k] - float(defaults[k])) < 1e-9 for k in values)
               and '重置' in tb.statusLabel.text(),
               'list=%d values=%s' % (tb.chainList.count(), values))
        shoot(win, 3, 'window_reset')
        # 重置後要還能再用：把清單填回來（後面安裝流程照舊）
        cmds.select(selection, replace=True)
        tb._loadSelectionF()
        record('refill_after_reset',
               [tb.chainList.item(i).data(0x0100) for i in range(tb.chainList.count())]
               == list(selection),
               'n=%d' % tb.chainList.count())

        # 讓鏈有動作來源：對最上層祖先打一段旋轉（模擬「上層有動畫」的情境）
        driver = chainNames[0]
        for _ in range(8):
            parents = cmds.listRelatives(driver, parent=True, fullPath=False) or []
            if not parents:
                break
            driver = parents[0]
        for frame, value in ((0, 0.0), (8, 20.0), (16, 0.0), (40, 0.0)):
            cmds.setKeyframe(driver, at="rotateY", t=frame, v=value)
        tb._refreshDriverStateF()
        record('driver_detected', '上層' in tb.driverLabel.text(), tb.driverLabel.text())

        tb._installF()
        tb.refreshF()
        shoot(win, 2, 'window_installed')
        host = chain[0]
        attrs = [a for a in (cmds.listAttr(host, userDefined=True) or [])
                 if a.startswith('spring')]
        record('installed', len(attrs) == 7 and tb.bakeButton.isEnabled(),
               'attrs=%d status=%s' % (len(attrs), tb.statusLabel.text()))

        follower = chain[1] if len(chain) > 1 else rootName
        tb.startSpin.setValue(0)
        tb.endSpin.setValue(40)
        tb.layerCheck.setChecked(True)   # 用獨立動畫層，不吃掉場景既有 key
        tb._bakeF()
        tb.refreshF()
        shoot(win, 4, 'window_baked')
        infoAfterBake = ts.thGetTentacleSpringInfoF(host) or {}
        bakeInfo = infoAfterBake.get('bake') or {}
        record('baked', bool(bakeInfo), 'bake=%s label=%s' % (bakeInfo, tb.bakeLabel.text()))

        tb._clearBakeF()
        tb._removeF()
        tb.refreshF()
        shoot(win, 5, 'window_removed')
        leftAttrs = [a for a in (cmds.listAttr(host, userDefined=True) or [])
                     if a.startswith('spring')]
        leftKeys = int(cmds.keyframe(follower, q=True, keyframeCount=True) or 0)
        record('removed_clean', not leftAttrs and not leftKeys
               and not (cmds.ls('*_thSpring*') or []),
               'attrs=%s keys=%s' % (leftAttrs, leftKeys))
        if built:
            cmds.delete(rootName)

        manifest['summary'] = {
            'status': 'PASS' if all(i['ok'] for i in manifest['items']) else 'FAIL',
            'items': len(manifest['items']),
            'failed': [i['item'] for i in manifest['items'] if not i['ok']],
        }
    except Exception:
        manifest['items'].append({'item': 'exception', 'ok': False,
                                  'detail': traceback.format_exc()[-2000:]})
        manifest['summary'] = {'status': 'FAIL', 'exception': True}
    finally:
        try:
            manifest['finished'] = datetime.datetime.now().isoformat(timespec='seconds')
            with open(os.path.join(outDir, 'manifest.json'), 'w', encoding='utf-8') as handle:
                json.dump(manifest, handle, ensure_ascii=False, indent=1)
        finally:
            sys.stdout.flush()
            sys.stdout = oldTee
        print('[ts_ui] status=%s → %s' % (manifest['summary']['status'], outDir))
    return manifest


if __name__ == '__main__':
    result = thRunSmokeF()
    sys.exit(0 if result['summary']['status'] == 'PASS' else 1)



