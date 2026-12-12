# -*- coding:utf-8 -*-
"""在「已經開著的 Maya GUI」裡跑 ThRigTools 測試（mayapy 壞掉時的替代路徑）。

為什麼需要這支：
  Maya 2027.1 的 mayapy 目前壞在 `from maya import OpenMayaUI`
  （DLL load failed while importing _OpenMayaUI），但主人平常使用的是
  開著的 2027 GUI；GUI 內的 Python 是完整的，可以直接跑同一套測試。

用法（Maya Script Editor，或以 command port／任何可 exec 的方式）：
  p = r"<repo>\\ThRigTools\\tests\\run_in_maya.py"
  exec(open(p, encoding="utf-8").read(), {"__file__": p})

  若你的 exec 沒有帶 `__file__`，本檔會依序用 cwd／sys.path／已載入的
  `thRigToolsFiles` 回推 `ThRigTools/tests/run_in_maya.py`；最保險還是像上面
  一樣傳 `__file__`。

  Script Editor 也可以先放參數再 exec：
  THRIG_RUN_OPTIONS = {"pattern": "test_rig_*.py"}
  exec(open(p, encoding="utf-8").read(), {"__file__": p,
                                          "THRIG_RUN_OPTIONS": THRIG_RUN_OPTIONS})

在 mayapy（batch）也適用，等同 run_tests.py 的路徑：
  mayapy ThRigTools\\tests\\run_in_maya.py
  mayapy ThRigTools\\tests\\run_in_maya.py --pattern "test_rig_*.py"
  mayapy ThRigTools\\tests\\run_in_maya.py --include-gui-unfriendly
  mayapy ThRigTools\\tests\\run_in_maya.py --evidence-dir .smoke-evidence\\gui-tests

與 run_tests.py 的差異：
  - 不做 mutation（那是 run_tests.py 的批次驗證功能）。
  - 預設在 GUI 下跳過 2 個 GUI 不適用的 test_tentacle_spring 測試
    （scriptJob 總數會被 GUI 既有 job 污染；disable 後彎曲量受即時評估影響）。
    這些 skip 寫在 test 內，mayapy／batch 下不會跳過。
  - `--include-gui-unfriendly` 會在 GUI 下硬跑那 2 項（預期轉紅，只供除錯）。

重要：本檔會先清掉 sys.modules 裡的 `thRigToolsFiles*` 與 tests 目錄下所有
模組（含 rig_harness），再把 tests 與 ThRigTools 插到 sys.path 前面。
不先清會指到 GUI 早先載入的舊包，測試等於在測舊程式碼。
"""
import argparse
import datetime
import json
import os
import sys
import time
import unittest

# ---------------------------------------------------------------------------
# 路徑：優先用 __file__；exec(open(...).read()) 沒帶時才退回搜尋。
# ---------------------------------------------------------------------------

def _thisFileF():
    try:
        path = os.path.abspath(__file__)
        if os.path.isfile(path):
            return path
    except NameError:
        pass

    # 貼整份內容進 Script Editor 時沒有 __file__；若 GUI 已經載入本工具，
    # 從 thRigToolsFiles 的位置回推同一份 repo 的 tests/run_in_maya.py。
    for moduleName in ('thRigToolsFiles', 'thRigToolsFiles.rig'):
        module = sys.modules.get(moduleName)
        modulePath = getattr(module, '__file__', None) if module else None
        if not modulePath:
            continue
        folder = os.path.dirname(os.path.abspath(modulePath))
        while folder and folder != os.path.dirname(folder):
            if os.path.basename(folder) == 'thRigToolsFiles':
                candidate = os.path.join(os.path.dirname(folder), 'tests',
                                         'run_in_maya.py')
                if os.path.isfile(candidate):
                    return os.path.abspath(candidate)
                break
            folder = os.path.dirname(folder)

    seen = set()
    bases = [os.getcwd()] + [p for p in sys.path if p]
    for base in bases:
        base = os.path.abspath(base)
        if base in seen:
            continue
        seen.add(base)
        for rel in (('ThRigTools', 'tests', 'run_in_maya.py'),
                    ('tests', 'run_in_maya.py'),
                    ('run_in_maya.py',)):
            candidate = os.path.join(base, *rel)
            if os.path.isfile(candidate):
                return os.path.abspath(candidate)
    raise RuntimeError(
        'run_in_maya.py 找不到自己的路徑；請用 exec(open(p).read(), '
        '{"__file__": p}) 把 __file__ 傳進來。')


_THIS_FILE = _thisFileF()
TESTS_DIR = os.path.dirname(_THIS_FILE)
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
REPO_DIR = os.path.dirname(TH_TOOLS_DIR)

# 讓 unicode 訊息在 cp950 主控台不會拋 UnicodeEncodeError（檔案仍以 UTF-8 寫）
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors='replace')
    except Exception:  # noqa: BLE001  Maya Script Editor 的 stream 不一定有
        pass


# ---------------------------------------------------------------------------
# Maya 初始化狀態：GUI 已在跑就不要 initialize；mayapy 才需要 standalone。
# ---------------------------------------------------------------------------

import maya.cmds as cmds  # noqa: E402

if not hasattr(cmds, 'about'):
    # mayapy 在 initialize 之前，maya.cmds 只是半初始化模組（沒有 about）。
    import maya.standalone  # noqa: E402

    try:
        maya.standalone.initialize(name='python')
    except Exception:  # noqa: BLE001  重複初始化時 Maya 會拋錯，忽略即可
        pass

IS_BATCH = bool(cmds.about(batch=True))
MAYA_VERSION = str(cmds.about(version=True))


# ---------------------------------------------------------------------------
# 清模組＋設 sys.path：這是「不要測到舊包」的關鍵。
# ---------------------------------------------------------------------------

def _isUnderF(path, root):
    try:
        return os.path.commonpath([os.path.abspath(path), root]) == root
    except (ValueError, OSError):
        return False


def purgeModulesF():
    """移除 thRigToolsFiles* 與 tests 目錄下所有模組，回傳被移除的名字。"""
    removed = []
    keep = ('__main__', 'run_in_maya')
    for name, module in list(sys.modules.items()):
        if module is None or name in keep:
            continue
        if name == 'thRigToolsFiles' or name.startswith('thRigToolsFiles.'):
            del sys.modules[name]
            removed.append(name)
            continue
        if name == 'tests' or name.startswith('tests.'):
            # GUI 可能先載入了別份安裝的 tests 套件；留著會讓 discover 從錯的
            # 目錄匯入 test 模組（實測 2027 GUI：D:\PJ\... 的 tests 卡住本 repo）。
            path = getattr(module, '__file__', None)
            if not path or not _isUnderF(path, TESTS_DIR):
                del sys.modules[name]
                removed.append(name)
            continue
        path = getattr(module, '__file__', None)
        if path and _isUnderF(path, TESTS_DIR):
            del sys.modules[name]
            removed.append(name)
    return sorted(removed)


def preparePathsF():
    """把 tests 與 ThRigTools 放到 sys.path 最前面（tests 在最前）。"""
    for path in (TH_TOOLS_DIR, TESTS_DIR):
        while path in sys.path:
            sys.path.remove(path)
    sys.path.insert(0, TH_TOOLS_DIR)
    sys.path.insert(0, TESTS_DIR)


# ---------------------------------------------------------------------------
# 結果收集
# ---------------------------------------------------------------------------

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
        duration = time.perf_counter() - self._t0
        if len(self.errors) > self._n_err:
            status = 'ERROR'
        elif len(self.failures) > self._n_fail:
            status = 'FAIL'
        elif len(self.skipped) > self._n_skip:
            status = 'skip'
        else:
            status = 'ok'
        self.records.append({'id': test.id(), 'status': status,
                             'duration_sec': round(duration, 4)})
        super(Recorder, self).stopTest(test)


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def buildParserF():
    parser = argparse.ArgumentParser(
        prog='run_in_maya.py',
        description='在開著的 Maya GUI（或 mayapy）裡跑 ThRigTools 測試。')
    parser.add_argument('--pattern', default='test_*.py',
                        help='unittest discover 的檔名 pattern（預設 test_*.py）')
    parser.add_argument('--include-gui-unfriendly', action='store_true',
                        help='GUI 下也硬跑已知不適用的測試（預期轉紅，除錯用）')
    parser.add_argument('--evidence-dir', default=None,
                        help='寫 stdout.txt 與 manifest.json 的目錄')
    parser.add_argument('--label', default=None, help='manifest 裡的標籤')
    return parser


def runF(pattern='test_*.py', include_gui_unfriendly=False,
         evidence_dir=None, label=None):
    start = time.perf_counter()
    ev_dir = os.path.abspath(evidence_dir) if evidence_dir else None

    if include_gui_unfriendly:
        os.environ['THRIG_RUN_GUI_UNFRIENDLY'] = '1'
    else:
        os.environ.pop('THRIG_RUN_GUI_UNFRIENDLY', None)

    teardown = []
    if ev_dir:
        os.makedirs(ev_dir, exist_ok=True)
        tee = Tee(sys.stdout, os.path.join(ev_dir, 'stdout.txt'))
        sys.stdout = tee
        teardown.append(tee)

    try:
        # 先清再插 path，順序不能顛倒（清的時候還不需要 path）。
        purged = purgeModulesF()
        preparePathsF()

        print('== TH_MAYA_TOOLS tests (run_in_maya) ==')
        print('time     :', datetime.datetime.now().isoformat(timespec='seconds'))
        print('mode     :', 'GUI' if not IS_BATCH else 'batch')
        print('maya     :', MAYA_VERSION, '| python:', sys.version.split()[0])
        print('exe      :', sys.executable)
        print('tests    :', TESTS_DIR)
        print('pattern  :', pattern)
        print('purged   : %d module(s)' % len(purged))
        if include_gui_unfriendly:
            print('gui skip : disabled (--include-gui-unfriendly)')
        print('evidence :', ev_dir or '<none>')
        sys.stdout.flush()

        t0 = time.perf_counter()
        loader = unittest.TestLoader()
        suite = loader.discover(start_dir=TESTS_DIR, pattern=pattern,
                                top_level_dir=TH_TOOLS_DIR)
        runner = unittest.TextTestRunner(verbosity=2, stream=sys.stdout,
                                         resultclass=Recorder)
        results = runner.run(suite)
        tests_sec = time.perf_counter() - t0

        records = results.records
        ok = sum(1 for r in records if r['status'] == 'ok')
        fail = sum(1 for r in records if r['status'] == 'FAIL')
        error = sum(1 for r in records if r['status'] == 'ERROR')
        skip = sum(1 for r in records if r['status'] == 'skip')
        status = ('PASS' if (fail == 0 and error == 0 and
                             results.wasSuccessful()) else 'FAIL')

        print('\nSUMMARY  tests=%d ok=%d fail=%d error=%d skip=%d  status=%s'
              % (len(records), ok, fail, error, skip, status))
        print('TIMING   tests=%.3fs total=%.3fs'
              % (tests_sec, time.perf_counter() - start))

        failed_ids = [r['id'] for r in records
                      if r['status'] in ('FAIL', 'ERROR')]
        if failed_ids:
            print('FAILURES')
            for test, _traceback in results.failures:
                print('  FAIL  %s' % test.id())
            for test, _traceback in results.errors:
                print('  ERROR %s' % test.id())
        else:
            print('FAILURES <none>')

        skip_reasons = {test.id(): reason for test, reason in results.skipped}
        if skip_reasons:
            print('SKIPPED')
            for test_id, reason in sorted(skip_reasons.items()):
                print('  skip  %s :: %s' % (test_id, reason))
            print('SKIP NOTE  GUI 不適用的 2 項在 mayapy／batch 下不會被跳過。')

        if ev_dir:
            manifest = {
                'run_id': os.path.basename(ev_dir),
                'created': datetime.datetime.now().isoformat(timespec='seconds'),
                'label': label or ('gui' if not IS_BATCH else 'batch'),
                'mode': 'gui' if not IS_BATCH else 'batch',
                'maya_version': MAYA_VERSION,
                'python_version': sys.version.split()[0],
                'executable': sys.executable,
                'repo_dir': REPO_DIR,
                'tests_dir': TESTS_DIR,
                'pattern': pattern,
                'include_gui_unfriendly': bool(include_gui_unfriendly),
                'purged_modules': purged,
                'summary': {'tests': len(records), 'ok': ok, 'fail': fail,
                            'error': error, 'skip': skip, 'status': status},
                'failures': failed_ids,
                'skipped': [{'id': key, 'reason': value}
                            for key, value in sorted(skip_reasons.items())],
                'tests': records,
            }
            manifest_path = os.path.join(ev_dir, 'manifest.json')
            with open(manifest_path, 'w', encoding='utf-8', newline='\n') as f:
                json.dump(manifest, f, ensure_ascii=False, indent=2)
            print('manifest :', manifest_path)

        sys.stdout.flush()
        return 0 if status == 'PASS' else 1
    finally:
        for tee in teardown:
            sys.stdout = tee.stream
            tee.close()


def mainF(argv=None, **overrides):
    parser = buildParserF()
    args, unknown = parser.parse_known_args(argv)
    if unknown:
        print('note     : 忽略未知參數 %r' % (unknown,))
    options = {'pattern': args.pattern,
               'include_gui_unfriendly': args.include_gui_unfriendly,
               'evidence_dir': args.evidence_dir,
               'label': args.label}
    for key, value in overrides.items():
        if value is not None and key in options:
            options[key] = value
    return runF(**options)


if globals().get('__name__', '__main__') == '__main__':
    _RUN_OPTIONS = globals().get('THRIG_RUN_OPTIONS') or {}
    _EXIT_CODE = mainF(None, **_RUN_OPTIONS)
    # 在 GUI 裡 sys.exit() 會把 Maya 帶掉；只有 mayapy／batch 才回傳 exit code。
    if IS_BATCH:
        sys.exit(_EXIT_CODE)
