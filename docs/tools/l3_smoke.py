# -*- coding:utf-8 -*-
"""L3 smoke：在 Maya 內產出可書面驗證的 GUI 證據包。

用法（兩種都支援）：
    docs\\tools\\l3_smoke.bat                  # 雙擊或命令列，預設輸出到 repo\\.smoke-evidence\\<時間>
    docs\\tools\\l3_smoke.bat D:\\some\\dir     # 指定輸出目錄
    docs\\tools\\l3_smoke.bat --force-fail     # 【測試鉤子】強制產出 status=FAIL 的 manifest
                                              #   只用來驗 bat 的失敗退出碼，不是正式用法

也可以直接在 Maya 的 Script Editor 執行：
    import runpy; runpy.run_path(r'<repo>/docs/tools/l3_smoke.py', run_name='__main__')

輸出（同一次執行綁定）：
    l3_01_ThUiMain_first_load.png
    l3_02..l3_11 十個工具箱
    l3_12_ThUiMain_reload.png
    manifest.json   時間／Maya 版本／git HEAD／模組 sha256／每張 PNG 的 sha256／逐項 ok 或 traceback
    stdout.txt      原始 stdout（由 bat 重導向）

任一項失敗 → manifest summary.status = "FAIL"，並以 exit code 1 結束 Maya。

【測試鉤子】--force-fail（或環境變數 L3_FORCE_FAIL=1）
    強制把 summary.status 改成 FAIL、forced_fail=true，用來驗 l3_smoke.bat 的
    非零退出碼路徑。正式驗收不要用這個參數。
"""

import hashlib
import json
import os
import subprocess
import sys
import time
import traceback

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SYS_ROOT = os.path.join(REPO, 'ThRigTools')
PKG_DIR = os.path.join(SYS_ROOT, 'thRigToolsFiles', 'rig')
DEFAULT_OUT = os.path.join(REPO, '.smoke-evidence', time.strftime('%Y%m%d-%H%M%S'))

TOOLBOXES = [
    'ThUiToolBoxCommonBox',
    'ThUiToolBoxSelectSet',
    'ThUiToolBoxSkinWeight',
    'ThUiToolBoxCopyWeight',
    'ThUiToolBoxMirrorTransform',
    'ThUiToolBoxDrivenKeySys',
    'ThUiToolBoxFaceRig',
    'ThUiToolBoxIkElasticity',
    'ThUiToolBoxRename',
    'ThUiToolBoxLimitInformation',
]

GIT_CANDIDATES = [
    r'C:\Program Files\Git\cmd\git.exe',
    r'C:\Program Files\Git\bin\git.exe',
    'git',
]

WATCHDOG_SECONDS = 300

_STATE = {'done': False, 'out_dir': None}


def _qt_module(name):
    """PySide 綁定：Maya 2026+ 是 PySide6，2024 是 PySide2，先 PySide6 再退回。"""
    try:
        return __import__('PySide6.%s' % name, fromlist=[name])
    except ImportError:
        return __import__('PySide2.%s' % name, fromlist=[name])


def _git(*args):
    for exe in GIT_CANDIDATES:
        try:
            out = subprocess.check_output([exe] + list(args), cwd=REPO,
                                          stderr=subprocess.STDOUT)
            return out.decode('utf-8', 'replace').strip()
        except Exception:
            continue
    return None


def _sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _module_hashes():
    out = {}
    for root, dirs, names in os.walk(PKG_DIR):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for n in sorted(names):
            if n.endswith('.py'):
                p = os.path.join(root, n)
                out[os.path.relpath(p, SYS_ROOT).replace('\\', '/')] = _sha256(p)
    return out


def _save_widget(widget, path):
    QtWidgets = _qt_module('QtWidgets')
    QtWidgets.QApplication.processEvents()
    pm = widget.grab()
    ok = pm.save(path, 'PNG')
    return bool(ok), [pm.width(), pm.height()]


def _parse_out(argv):
    for i, a in enumerate(argv):
        if a == '--out' and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith('--out='):
            return a.split('=', 1)[1]
    env = os.environ.get('L3_OUT', '').strip()
    if env:
        return env
    return DEFAULT_OUT


def _import_tool():
    import importlib
    if SYS_ROOT not in sys.path:
        sys.path.insert(0, SYS_ROOT)
    return importlib.import_module('thRigToolsFiles.rig')


def _purge_modules():
    for m in list(sys.modules):
        if m == 'thRigToolsFiles.rig' or m.startswith('thRigToolsFiles.rig.'):
            sys.modules.pop(m, None)


def _close_ui(cmds):
    w = getattr(cmds, 'thMainUiInstance', None)
    if w is not None:
        try:
            w.close()
            w.deleteLater()
        except Exception:
            pass
        try:
            del cmds.thMainUiInstance
        except Exception:
            pass
    logo = getattr(cmds, 'thLogoUiInstance', None)
    if logo is not None:
        try:
            logo.close()
            logo.deleteLater()
        except Exception:
            pass
        try:
            del cmds.thLogoUiInstance
        except Exception:
            pass


def _open_main(cmds, th):
    th.ThInitUi.initDataF()
    w = th.ThUiMain()
    w.show()
    w.resize(1150, 950)
    cmds.thMainUiInstance = w
    return w


def _record(items, seq, symbol, phase, widget, out_dir):
    QtWidgets = _qt_module('QtWidgets')
    QtWidgets.QApplication.processEvents()
    name = 'l3_%02d_%s%s.png' % (seq, symbol, '_reload' if phase == 'reload' else '')
    path = os.path.join(out_dir, name)
    row = {'seq': seq, 'symbol': symbol, 'phase': phase, 'png': name}
    try:
        ok, size = _save_widget(widget, path)
        row['png_size'] = size
        row['png_bytes'] = os.path.getsize(path) if os.path.exists(path) else 0
        row['png_sha256'] = _sha256(path) if os.path.exists(path) else None
        row['ok'] = bool(ok and row['png_bytes'] > 0)
        row['error'] = None if row['ok'] else 'grab/save returned false'
    except Exception:
        row['ok'] = False
        row['error'] = traceback.format_exc()
    items.append(row)
    if row['ok']:
        print('ok: %s seq=%d %s %s' % (name, seq, symbol, row['png_size']))
    else:
        print('FAIL: %s seq=%d %s\n%s' % (name, seq, symbol, row.get('error')))
    return row


def _open_toolbox(th, cls_name):
    widgets = sys.modules['thRigToolsFiles.rig.ui.widgets']
    cls = getattr(th, cls_name)
    w = widgets.ThUiOther(cls)
    w.show()
    w.resize(720, 600)
    return w


def run(out_dir=None):
    import maya.cmds as cmds
    QtWidgets = _qt_module('QtWidgets')

    out_dir = out_dir or _parse_out(sys.argv)
    os.makedirs(out_dir, exist_ok=True)
    _STATE['out_dir'] = out_dir

    # 原始 stdout 一律落檔（bat 用 start /wait 時主控台會被 Maya 吃掉）
    log_path = os.path.join(out_dir, 'stdout.txt')
    log_file = open(log_path, 'w', encoding='utf-8')
    real_stdout = sys.stdout

    class _Tee(object):
        def write(self, s):
            try:
                real_stdout.write(s)
            except Exception:
                pass
            log_file.write(s)
            log_file.flush()
            return len(s)

        def flush(self):
            try:
                real_stdout.flush()
            except Exception:
                pass
            log_file.flush()

    sys.stdout = _Tee()
    print('l3_smoke start  out=%s' % out_dir)

    started = time.time()
    items = []
    fatal = None
    timings = {}
    ports_before = list(cmds.commandPort(query=True, listPorts=True) or [])

    try:
        t0 = time.time()
        print('step: import thRigToolsFiles.rig')
        th = _import_tool()
        timings['import_s'] = round(time.time() - t0, 2)

        # 第一段：首次載入
        t0 = time.time()
        print('step: first load (ThInitUi.initDataF + ThUiMain)')
        main = _open_main(cmds, th)
        timings['first_load_s'] = round(time.time() - t0, 2)
        print('step: first load done')
        seq = 0

        seq += 1
        _record(items, seq, 'ThUiMain', 'first_load', main, out_dir)

        for name in TOOLBOXES:
            seq += 1
            win = None
            try:
                win = _open_toolbox(th, name)
                _record(items, seq, name, 'first_load', win, out_dir)
            except Exception:
                items.append({'seq': seq, 'symbol': name, 'phase': 'first_load',
                              'png': None, 'ok': False, 'error': traceback.format_exc()})
                print('FAIL: open %s\n%s' % (name, items[-1]['error']))
            finally:
                if win is not None:
                    try:
                        win.close()
                        win.deleteLater()
                    except Exception:
                        pass

        # ---- 第二段：關 UI → 清 sys.modules → 重載 → 開 ThUiMain ----
        t0 = time.time()
        _close_ui(cmds)
        purged = len([m for m in sys.modules
                      if m == 'thRigToolsFiles.rig' or m.startswith('thRigToolsFiles.rig.')])
        _purge_modules()
        th2 = _import_tool()
        modules_after = len([m for m in sys.modules
                             if m == 'thRigToolsFiles.rig' or m.startswith('thRigToolsFiles.rig.')])
        main2 = _open_main(cmds, th2)
        timings['reload_s'] = round(time.time() - t0, 2)
        timings['purged_modules'] = purged
        timings['modules_after_reload'] = modules_after

        seq += 1
        _record(items, seq, 'ThUiMain', 'reload', main2, out_dir)

    except Exception:
        fatal = traceback.format_exc()
        print('FATAL:\n%s' % fatal)

    finished = time.time()
    # 無人值守不需要 commandPort；userSetup 會自動開 7001，這裡關掉並記錄前後狀態。
    try:
        if any('7001' in str(p) for p in ports_before):
            cmds.commandPort(name='127.0.0.1:7001', close=True)
    except Exception:
        pass
    ports_after = list(cmds.commandPort(query=True, listPorts=True) or [])
    png_count = len([f for f in os.listdir(out_dir) if f.lower().endswith('.png')])
    ok_count = len([r for r in items if r.get('ok')])
    failed = len(items) - ok_count

    manifest = {
        'run': {
            'started': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(started)),
            'finished': time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(finished)),
            'duration_s': round(finished - started, 2),
            'out_dir': out_dir,
            'host': sys.executable,
        },
        'maya': {
            'version': cmds.about(version=True),
            'api': cmds.about(apiVersion=True),
            'command_port_before': ports_before,
            'command_port_after': ports_after,
        },
        'git': {
            'root': REPO,
            'head': _git('rev-parse', 'HEAD'),
            'subject': _git('log', '-1', '--pretty=%s'),
            'status_porcelain': _git('status', '--porcelain'),
        },
        'modules': {
            'package_dir': PKG_DIR,
            'sha256': _module_hashes(),
        },
        'timings': timings,
        'items': items,
        'summary': {
            'items': len(items),
            'ok': ok_count,
            'failed': failed,
            'png_count': png_count,
            'count_match': png_count == len([r for r in items if r.get('png')]),
            'fatal': fatal,
            'status': 'PASS' if (failed == 0 and fatal is None and png_count == len(items)) else 'FAIL',
        },
    }

    # 【測試鉤子】強制失敗，只為了驗 bat 的非零退出碼路徑。
    if ('--force-fail' in sys.argv) or (os.environ.get('L3_FORCE_FAIL') == '1'):
        manifest['summary']['forced_fail'] = True
        manifest['summary']['natural_status'] = manifest['summary']['status']
        manifest['summary']['status'] = 'FAIL'
        print('TEST HOOK: --force-fail -> status forced to FAIL')

    with open(os.path.join(out_dir, 'manifest.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    print('')
    print('OUT_DIR: %s' % out_dir)
    print('ITEMS: %d  OK: %d  FAILED: %d  PNG: %d' % (len(items), ok_count, failed, png_count))
    print('GIT_HEAD: %s' % manifest['git']['head'])
    print('MAYA: %s   FIRST_LOAD: %ss   RELOAD: %ss' % (
        manifest['maya']['version'], timings.get('first_load_s'), timings.get('reload_s')))
    print('RESULT: %s' % manifest['summary']['status'])
    _STATE['done'] = True

    code = 0 if manifest['summary']['status'] == 'PASS' else 1
    try:
        cmds.quit(force=True, exitCode=code)
    except TypeError:
        cmds.quit(force=True)
    return code


def _watchdog():
    time.sleep(WATCHDOG_SECONDS)
    if _STATE['done']:
        return
    import maya.cmds as cmds
    out = _STATE.get('out_dir') or _parse_out(sys.argv)
    try:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'manifest.json'), 'w', encoding='utf-8') as f:
            json.dump({'summary': {'status': 'FAIL', 'fatal': 'watchdog timeout after %ss' % WATCHDOG_SECONDS},
                       'run': {'out_dir': out}}, f, ensure_ascii=False, indent=1)
    except Exception:
        pass
    try:
        cmds.quit(force=True, exitCode=1)
    except Exception:
        cmds.quit(force=True)


if __name__ == '__main__':
    import threading

    QtCore = _qt_module('QtCore')

    threading.Thread(target=_watchdog, daemon=True).start()
    # 啟動期間建 Qt 視窗會讓 Maya 直接結束，所以等主迴圈穩定後（4 秒）才跑。
    QtCore.QTimer.singleShot(4000, run)
