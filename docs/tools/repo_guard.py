#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""Repository guard：不需要 Maya 的靜態檢查，CI 與本機都能跑。

用法（repo 根目錄或任何位置皆可）：
    python docs/tools/repo_guard.py
    python docs/tools/repo_guard.py --root <repo 根目錄>

檢查項目（違規時印出檔案:行號並以 exit 1 結束）：
  1. tracked 檔案沒有已移除的內部工具：thRigToolsFiles/dd/、thRigToolsFiles/m7s*、
     igsMayaTools、install_DD.py、install_M7S.py。
  2. 文字檔沒有本機絕對路徑：``D:\\``、``C:\\Users\\``、``MayaPj``、
     ``Program Files\\Autodesk``。白名單明列在下方常數，不從檔案讀取。
  3. 根目錄有 ``LICENSE`` 且含 MIT 關鍵字。
  4. 文字檔沒有明顯的密碼／金鑰字樣。

白名單（故意寫死，改動需要 code review）：
  * ``README.md``：只放行含 Maya 安裝範例的那一行
    （``C:\\Program Files\\Autodesk\\Maya2027\\bin\\mayapy.exe``）。
  * ``docs/tools/maya_env.py``：這個檔案的工作就是列出各版本 Maya 的安裝根目錄。
  * ``docs/tools/public_pack_check.py``：封裝檢查腳本，內容保留原樣，含範例路徑與
    未包含工具的名稱。
  * ``docs/tools/repo_guard.py``：本檔本身保存了要搜尋的字串。
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

TEXT_SUFFIXES = {'.py', '.md', '.json', '.ts', '.txt', '.yml', '.yaml'}

# 以 repo 相對路徑（正斜線）表示，整檔放行。
ALLOWED_FILES = {
    'docs/tools/maya_env.py',
    'docs/tools/public_pack_check.py',
    'docs/tools/repo_guard.py',
}

# 只放行指定檔案的單行；值是「該行必須包含」的字串。
ALLOWED_LINES = {
    'README.md': 'C:\\Program Files\\Autodesk\\Maya2027\\bin\\mayapy.exe',
}

FORBIDDEN_PATH_PARTS = (
    'thrigtoolsfiles/dd/',
    'thrigtoolsfiles/m7s',
    'igsmayatools',
)
FORBIDDEN_BASENAMES = {'install_dd.py', 'install_m7s.py'}

ABSOLUTE_PATH_PATTERNS = (
    re.compile(r'D:\\'),
    re.compile(r'C:\\Users\\'),
    re.compile(r'MayaPj'),
    re.compile(r'Program Files\\Autodesk'),
)

SECRET_PATTERNS = (
    re.compile(r'password', re.IGNORECASE),
    re.compile(r'api[_-]?key', re.IGNORECASE),
    re.compile(r'secret', re.IGNORECASE),
    re.compile(r'BEGIN .*PRIVATE KEY', re.IGNORECASE),
)

MIT_MARKERS = ('MIT License', 'Permission is hereby granted')


def _repo_root(explicit: str | None) -> str:
    if explicit:
        return os.path.abspath(explicit)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _tracked_files(root: str) -> list[str]:
    """回傳 repo 相對路徑（正斜線）。git 不可用時退回檔案系統掃描。"""
    try:
        out = subprocess.check_output(
            ['git', '-C', root, 'ls-files', '-z'],
            stderr=subprocess.DEVNULL,
        )
        return [p.replace('\\', '/') for p in out.decode('utf-8').split('\0') if p]
    except (OSError, subprocess.CalledProcessError):
        found = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d != '.git']
            for name in filenames:
                full = os.path.join(dirpath, name)
                found.append(os.path.relpath(full, root).replace('\\', '/'))
        return sorted(found)


def _read_text(path: str) -> str | None:
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as handle:
            return handle.read()
    except OSError:
        return None


def check_tracked_paths(files: list[str], errors: list[str]) -> None:
    for rel in files:
        lower = rel.lower()
        base = lower.rsplit('/', 1)[-1]
        if base in FORBIDDEN_BASENAMES or any(part in lower for part in FORBIDDEN_PATH_PARTS):
            errors.append(f'{rel}: 已移除的內部工具仍在 tracked 檔案中')


def check_text_files(root: str, files: list[str], errors: list[str]) -> None:
    for rel in files:
        suffix = os.path.splitext(rel)[1].lower()
        if suffix not in TEXT_SUFFIXES or rel in ALLOWED_FILES:
            continue
        text = _read_text(os.path.join(root, rel))
        if text is None:
            errors.append(f'{rel}: 無法讀取')
            continue
        allow_line = ALLOWED_LINES.get(rel)
        for lineno, line in enumerate(text.splitlines(), 1):
            if allow_line and allow_line in line:
                continue
            for pattern in ABSOLUTE_PATH_PATTERNS:
                if pattern.search(line):
                    errors.append(f'{rel}:{lineno}: 本機絕對路徑（{pattern.pattern}）：{line.strip()[:120]}')
            for pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    errors.append(f'{rel}:{lineno}: 疑似密碼／金鑰（{pattern.pattern}）')


def check_license(root: str, errors: list[str]) -> None:
    path = os.path.join(root, 'LICENSE')
    if not os.path.isfile(path):
        errors.append('LICENSE: 根目錄缺少 LICENSE')
        return
    text = _read_text(path) or ''
    missing = [marker for marker in MIT_MARKERS if marker not in text]
    if missing:
        errors.append('LICENSE: 缺少 MIT 關鍵字：' + '、'.join(missing))


def main() -> int:
    parser = argparse.ArgumentParser(description='TH_Maya_Tools repository guard')
    parser.add_argument('--root', help='repo 根目錄（預設由本檔位置推算）')
    args = parser.parse_args()

    root = _repo_root(args.root)
    if not os.path.isdir(root):
        print(f'[guard] 找不到 repo 根目錄：{root}')
        return 1

    files = _tracked_files(root)
    errors: list[str] = []
    check_tracked_paths(files, errors)
    check_text_files(root, files, errors)
    check_license(root, errors)

    if errors:
        print(f'[guard] FAIL：{len(errors)} 項違規')
        for error in errors:
            print('  - ' + error)
        return 1

    print(f'[guard] PASS：{len(files)} 個 tracked 檔案，無違規')
    return 0


if __name__ == '__main__':
    sys.exit(main())
