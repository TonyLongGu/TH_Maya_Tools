# -*- coding:utf-8 -*-
"""TH_MAYA_TOOLS 測試 runner（行為＋契約）。

用法（在 repo 根目錄下）：
  mayapy ThRigTools\\tests\\run_tests.py
  mayapy ThRigTools\\tests\\run_tests.py --evidence-dir .smoke-evidence\\c_tests_...
  mayapy ThRigTools\\tests\\run_tests.py --mutate behavior --stdout-file .smoke-evidence\\...\\mutation_stdout.txt

預設：跑 tests 內所有 test_*.py，印出逐項結果，並在 --evidence-dir 寫 manifest.json。
--mutate behavior：把 thListToMelF 換成錯的實作（行為測試應轉紅）。
--mutate contract：把 thAverageDataF 換成錯的簽名（契約測試應轉紅）。
--mutate dd_contract：刪掉 dd.ThExpoerFbx（dd 契約測試應轉紅）。
--mutate removed_tool_contract：刪掉 removed_tool.REMOVED_TOOLUiMain（removed_tool 契約測試應轉紅）。
mutation 只在 process 記憶體裡 patch／刪除屬性，不動 repo 檔案。
"""
import argparse
import datetime
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

START = time.perf_counter()

# 讓 unicode 訊息在 cp950 主控台不會拋 UnicodeEncodeError（檔案仍以 UTF-8 寫）
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(errors='replace')
    except Exception:  # noqa: BLE001
        pass

import maya.standalone  # noqa: E402

_STANDALONE_T0 = time.perf_counter()
try:
    maya.standalone.initialize(name='python')
except Exception:  # noqa: BLE001
    pass
STANDALONE_SEC = time.perf_counter() - _STANDALONE_T0

IMPORT_T0 = time.perf_counter()
import thRigToolsFiles.rig as rig  # noqa: E402
IMPORT_SEC = time.perf_counter() - IMPORT_T0

MUTATIONS = {
    'behavior': {'module': 'rig', 'target': 'thListToMelF',
                 'replacement': lambda list_: str(list_),
                 'desc': '回傳 str(list_) 不做 mel 轉換（["a", "b"] 變成 "[\'a\', \'b\']"）'},
    'contract': {'module': 'rig', 'target': 'thAverageDataF',
                 'replacement': lambda dataList: dataList,
                 'desc': '簽名改成 (dataList)，缺 max_=1.0'},
    'dd_contract': {'module': 'dd', 'target': 'ThExpoerFbx', 'delete': True,
                    'desc': '刪掉 dd.ThExpoerFbx（模擬改名／星號匯出漏東西）'},
    'removed_tool_contract': {'module': 'removed_tool', 'target': 'REMOVED_TOOLUiMain', 'delete': True,
                     'desc': '刪掉 removed_tool.REMOVED_TOOLUiMain（install_REMOVED_TOOL.py 會取這個名字）'},
}


class Tee(object):
    def __init__(self, stream, path):
        self.stream = stream
        self.file = open(path, 'w', encoding='utf-8', newline='\n')

    def write(self, data):
        self.stream.write(data)
        self.file.write(data)

    def flush(self):
        self.stream.flush()
        self.file.flush()

    def close(self):
        self.flush()
        self.file.close()


class Recorder(unittest.TextTestResult):
    def __init__(self, *a, **kw):
        super(Recorder, self).__init__(*a, **kw)
        self.records = []
        self._t0 = None
        self._n_fail = 0
        self._n_err = 0
        self._n_skip = 0

    def startTest(self, test):
        self._t0 = time.perf_counter()
        self._n_fail = len(self.failures)
        self._n_err = len(self.errors)
        self._n_skip = len(self.skipped)
        super(Recorder, self).startTest(test)

    def stopTest(self, test):
        dur = time.perf_counter() - self._t0
        if len(self.errors) > self._n_err:
            status = 'ERROR'
        elif len(self.failures) > self._n_fail:
            status = 'FAIL'
        elif len(self.skipped) > self._n_skip:
            status = 'skip'
        else:
            status = 'ok'
        self.records.append({'id': test.id(), 'status': status, 'duration_sec': round(dur, 4)})
        super(Recorder, self).stopTest(test)


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def git_head():
    dotgit = os.path.join(REPO_DIR, '.git')
    try:
        head = open(os.path.join(dotgit, 'HEAD'), 'r', encoding='utf-8').read().strip()
        if head.startswith('ref:'):
            ref = head.split(':', 1)[1].strip()
            with open(os.path.join(dotgit, ref.replace('/', os.sep)), 'r', encoding='utf-8') as f:
                return f.read().strip()
        return head
    except OSError:
        return '<unavailable>'


def maya_version():
    try:
        import maya.cmds as cmds
        return str(cmds.about(version=True))
    except Exception as e:  # noqa: BLE001
        return '<unavailable: %s>' % e


def gui_state():
    pids = []
    try:
        out = subprocess.check_output(['tasklist', '/FI', 'IMAGENAME eq maya.exe', '/FO', 'CSV', '/NH'],
                                      stderr=subprocess.DEVNULL).decode('mbcs', 'replace')
        for line in out.splitlines():
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) > 1 and parts[0].lower() == 'maya.exe':
                pids.append(parts[1])
    except Exception:  # noqa: BLE001
        pass
    listening = False
    try:
        s = socket.create_connection(('127.0.0.1', 7001), timeout=0.5)
        s.close()
        listening = True
    except OSError:
        listening = False
    return {'maya_gui_pids': pids, 'command_port_7001_listening': listening}


def collect_files():
    out = {}
    for name in sorted(os.listdir(TESTS_DIR)):
        if name.endswith('.py'):
            p = os.path.join(TESTS_DIR, name)
            out['tests/' + name] = {'sha256': sha256(p), 'bytes': os.path.getsize(p)}
    for rel in ('thRigToolsFiles/rig/__init__.py', 'thRigToolsFiles/rig/core.py',
                'thRigToolsFiles/rig/_boot.py'):
        p = os.path.join(TH_TOOLS_DIR, rel.replace('/', os.sep))
        if os.path.isfile(p):
            out[rel] = {'sha256': sha256(p), 'bytes': os.path.getsize(p)}
    # dd／removed_tool：現在都是單檔；階段 B 之後 dd 會變套件，兩種都收
    files_dir = os.path.join(TH_TOOLS_DIR, 'thRigToolsFiles')
    for base in ('dd', 'removed_tool'):
        single = os.path.join(files_dir, base + '.py')
        if os.path.isfile(single):
            out['thRigToolsFiles/%s.py' % base] = {'sha256': sha256(single),
                                                   'bytes': os.path.getsize(single)}
            continue
        pkg = os.path.join(files_dir, base)
        if os.path.isdir(pkg):
            for root, dirs, names in os.walk(pkg):
                dirs[:] = sorted(d for d in dirs if d != '__pycache__')
                for n in sorted(names):
                    if n.endswith('.py'):
                        p = os.path.join(root, n)
                        rel = os.path.relpath(p, TH_TOOLS_DIR).replace('\\', '/')
                        out[rel] = {'sha256': sha256(p), 'bytes': os.path.getsize(p)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--evidence-dir', default=None)
    ap.add_argument('--mutate', choices=['none', 'behavior', 'contract',
                                        'dd_contract', 'removed_tool_contract'], default='none')
    ap.add_argument('--stdout-file', default=None, help='把 stdout 另存一份（預設依 --evidence-dir 決定）')
    ap.add_argument('--startup-seconds', type=float, default=None,
                    help='mayapy 啟動耗時（由外部 probe 量測後傳入）')
    ap.add_argument('--label', default=None)
    args = ap.parse_args()

    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    ev_dir = os.path.abspath(args.evidence_dir) if args.evidence_dir else None
    if ev_dir:
        os.makedirs(ev_dir, exist_ok=True)

    stdout_path = args.stdout_file
    if stdout_path is None and ev_dir:
        stdout_path = os.path.join(ev_dir, 'stdout.txt' if args.mutate == 'none' else 'mutation_stdout.txt')
    tee = None
    if stdout_path:
        tee = Tee(sys.stdout, stdout_path)
        sys.stdout = tee

    print('== TH_MAYA_TOOLS tests ==')
    print('time     :', datetime.datetime.now().isoformat(timespec='seconds'))
    print('head     :', git_head())
    print('python   :', sys.version.split()[0], '| mayapy:', sys.executable)
    print('maya     :', maya_version())
    print('rig      :', rig.__file__)
    print('mutate   :', args.mutate)
    print('evidence :', ev_dir or '<none>')

    mutated = None
    results = None
    t_tests = 0.0
    if args.mutate != 'none':
        spec = MUTATIONS[args.mutate]
        if spec['module'] == 'rig':
            targetModule = rig
        else:
            targetModule = __import__('thRigToolsFiles.' + spec['module'], fromlist=['*'])
        if spec.get('delete'):
            delattr(targetModule, spec['target'])
        else:
            setattr(targetModule, spec['target'], spec['replacement'])
        mutated = {'mode': args.mutate, 'module': spec['module'], 'target': spec['target'],
                   'description': spec['desc'], 'applied': True,
                   'expected': '測試轉紅（FAIL 或 ERROR）'}
        print('MUTATION : %s.%s -> %s (%s)'
              % (spec['module'], spec['target'],
                 '<deleted>' if spec.get('delete') else '<broken>', spec['desc']))

    t0 = time.perf_counter()
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=TESTS_DIR, pattern='test_*.py', top_level_dir=TH_TOOLS_DIR)
    runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout, resultclass=Recorder)
    results = runner.run(suite)
    t_tests = time.perf_counter() - t0
    total = time.perf_counter() - START

    recs = results.records
    ok = sum(1 for r in recs if r['status'] == 'ok')
    fail = sum(1 for r in recs if r['status'] == 'FAIL')
    err = sum(1 for r in recs if r['status'] == 'ERROR')
    skip = sum(1 for r in recs if r['status'] == 'skip')
    status = 'PASS' if (fail == 0 and err == 0 and results.wasSuccessful()) else 'FAIL'

    print('\nSUMMARY  tests=%d ok=%d fail=%d error=%d skip=%d  status=%s'
          % (len(recs), ok, fail, err, skip, status))
    print('TIMING   standalone=%.3fs import=%.3fs tests=%.3fs total=%.3fs startup=%s'
          % (STANDALONE_SEC, IMPORT_SEC, t_tests, total,
             ('%.3fs' % args.startup_seconds) if args.startup_seconds is not None else '<not passed>'))
    if mutated:
        mutated['result'] = {'status': status, 'fail': fail, 'error': err,
                             'failed_tests': [r['id'] for r in recs if r['status'] in ('FAIL', 'ERROR')]}
        print('MUTATION RESULT: %s (fail=%d error=%d)' % (status, fail, err))

    if ev_dir:
        mpath = os.path.join(ev_dir, 'manifest.json')
        data = {}
        if os.path.isfile(mpath):
            try:
                data = json.load(open(mpath, 'r', encoding='utf-8'))
            except ValueError:
                data = {}
        data.setdefault('run_id', os.path.basename(ev_dir) if ev_dir else 'c_tests_' + stamp)
        data.setdefault('created', datetime.datetime.now().isoformat(timespec='seconds'))
        data['git_head'] = git_head()
        data['python_version'] = sys.version.split()[0]
        data['mayapy'] = sys.executable
        data['maya_version'] = maya_version()
        data['platform'] = sys.platform
        data['files'] = collect_files()
        data['gui'] = gui_state()
        data.setdefault('timings', {})
        data['timings'].update({
            'mayapy_startup_sec': args.startup_seconds,
            'maya_standalone_init_sec': round(STANDALONE_SEC, 3),
            'import_sec': round(IMPORT_SEC, 3),
            'tests_sec': round(t_tests, 3),
            'total_sec_this_process': round(total, 3),
            'note': 'startup 由同一支 mayapy 的 probe（-c pass）量測後傳入；standalone/import/tests 為本 process 實測',
        })
        data.setdefault('commands', [])
        data['commands'].append({
            'argv': sys.argv,
            'cwd': os.getcwd(),
            'env': {'MAYA_SKIP_USERSETUP_PY': os.environ.get('MAYA_SKIP_USERSETUP_PY')},
            'label': args.label or ('mutation' if args.mutate != 'none' else 'normal'),
        })
        if args.mutate == 'none':
            data['tests'] = recs
            data['summary'] = {'run': len(recs), 'ok': ok, 'fail': fail, 'error': err,
                               'skip': skip, 'status': status,
                               'unittest_failures': len(results.failures),
                               'unittest_errors': len(results.errors)}
            data.setdefault('mutations', [])
        else:
            data.setdefault('mutations', []).append(mutated)
            data['last_mutation'] = {'status': status, 'fail': fail, 'error': err,
                                     'unittest_failures': len(results.failures),
                                     'unittest_errors': len(results.errors)}
            data['mutation_stdout'] = 'mutation_stdout.txt'
        with open(mpath, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print('manifest :', mpath)

    if tee:
        sys.stdout = tee.stream
        tee.close()

    return 0 if status == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
