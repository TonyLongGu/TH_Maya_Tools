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
  5. ``ThRigTools/``、``_other/``、``docs/`` 的 .py 可用 Python 3.11 解析
     （與 CI 的 compileall 同範圍；含 PEP 701-only f-string 檢查）。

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
import ast
import io
import os
import re
import subprocess
import sys
import tokenize

TEXT_SUFFIXES = {'.py', '.md', '.json', '.ts', '.txt', '.yml', '.yaml'}
PY_SYNTAX_ROOTS = ('ThRigTools/', '_other/', 'docs/')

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


def _string_delim(text: str) -> tuple[str, bool] | None:
    """回傳字串／f-string token 的引號字元與是否 triple-quoted。"""
    index = 0
    while index < len(text) and text[index] not in '\'"':
        index += 1
    if index >= len(text):
        return None
    quote = text[index]
    return quote, text.startswith(quote * 3, index)


def _slice_source(lines: list[str], start: tuple[int, int], end: tuple[int, int]) -> str:
    start_line, start_col = start
    end_line, end_col = end
    if start_line == end_line:
        if 1 <= start_line <= len(lines):
            return lines[start_line - 1][start_col:end_col]
        return ''
    parts = []
    if 1 <= start_line <= len(lines):
        parts.append(lines[start_line - 1][start_col:])
    for lineno in range(start_line + 1, end_line):
        if 1 <= lineno <= len(lines):
            parts.append(lines[lineno - 1])
    if 1 <= end_line <= len(lines):
        parts.append(lines[end_line - 1][:end_col])
    return ''.join(parts)


def _check_fstring_expr(
    rel: str,
    lines: list[str],
    frames: list[tuple[str, bool]],
    field: dict[str, object],
    end_pos: tuple[int, int],
    errors: list[str],
) -> None:
    raw = _slice_source(lines, field['start'], end_pos)
    line = field['line']
    if '\\' in raw:
        errors.append(f"{rel}:{line}: Python 3.11 不支援 f-string 運算式內含反斜線")
    depth = field['fs_depth']
    if any(not triple for _, triple in frames[:depth]):
        if '\n' in raw or '\r' in raw:
            errors.append(f"{rel}:{line}: Python 3.11 不支援單引號 f-string 運算式跨行")


def _pep701_errors(rel: str, source: str) -> list[str]:
    """Python 3.12+ 的 parser 會放行 PEP 701-only 語法，這裡補做 3.11 相容檢查。"""
    if sys.version_info < (3, 12):
        return []
    fstring_start = getattr(tokenize, 'FSTRING_START', None)
    fstring_end = getattr(tokenize, 'FSTRING_END', None)
    fstring_middle = getattr(tokenize, 'FSTRING_MIDDLE', None)
    if fstring_start is None or fstring_end is None or fstring_middle is None:
        return []

    lines = source.splitlines(keepends=True)
    errors: list[str] = []
    frames: list[tuple[str, bool]] = []
    fields: list[dict[str, object]] = []

    def quote_error(lineno: int, token_text: str) -> None:
        errors.append(
            f"{rel}:{lineno}: Python 3.11 不支援 f-string 內使用與外層相同引號或巢狀衝突（{token_text}）"
        )

    def open_field(end_pos: tuple[int, int], lineno: int) -> None:
        fields.append({
            'fs_depth': len(frames),
            'start': end_pos,
            'braces': 0,
            'parens': 0,
            'brackets': 0,
            'in_format': False,
            'line': lineno,
        })

    try:
        for tok in tokenize.generate_tokens(io.StringIO(source).readline):
            ttype = tok.type
            if ttype == fstring_start:
                delim = _string_delim(tok.string)
                if delim:
                    quote, triple = delim
                    for frame_quote, frame_triple in frames:
                        if quote == frame_quote and (not frame_triple or triple):
                            quote_error(tok.start[0], tok.string)
                            break
                    frames.append((quote, triple))
                else:
                    frames.append(('', False))
                continue
            if ttype == fstring_end:
                if frames:
                    frames.pop()
                continue
            if ttype == fstring_middle or not frames:
                continue

            top_depth = len(frames)
            active = fields[-1] if fields and fields[-1]['fs_depth'] == top_depth else None
            if active is None:
                if ttype == tokenize.OP and tok.string == '{':
                    open_field(tok.end, tok.start[0])
                continue
            if active['in_format']:
                if ttype == tokenize.OP and tok.string == '{':
                    open_field(tok.end, tok.start[0])
                elif ttype == tokenize.OP and tok.string == '}':
                    fields.pop()
                continue
            if ttype == tokenize.COMMENT:
                errors.append(
                    f"{rel}:{tok.start[0]}: Python 3.11 不支援 f-string 運算式內含註解"
                )
                continue
            if ttype == tokenize.STRING:
                delim = _string_delim(tok.string)
                if delim:
                    quote, triple = delim
                    for frame_quote, frame_triple in frames:
                        if quote == frame_quote and (not frame_triple or triple):
                            quote_error(tok.start[0], tok.string)
                            break
                continue
            if ttype == tokenize.OP:
                text = tok.string
                if text == '{':
                    active['braces'] += 1
                elif text == '}':
                    if active['braces'] > 0:
                        active['braces'] -= 1
                    else:
                        _check_fstring_expr(rel, lines, frames, active, tok.start, errors)
                        fields.pop()
                elif text == '(':
                    active['parens'] += 1
                elif text == ')':
                    active['parens'] = max(0, active['parens'] - 1)
                elif text == '[':
                    active['brackets'] += 1
                elif text == ']':
                    active['brackets'] = max(0, active['brackets'] - 1)
                elif text == ':' and active['braces'] == 0 and active['parens'] == 0 and active['brackets'] == 0:
                    _check_fstring_expr(rel, lines, frames, active, tok.start, errors)
                    active['in_format'] = True
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return errors
    return errors


def check_py311_syntax(root: str, files: list[str], errors: list[str]) -> None:
    for rel in files:
        if not rel.endswith('.py') or not rel.startswith(PY_SYNTAX_ROOTS):
            continue
        try:
            with open(os.path.join(root, rel), 'rb') as handle:
                raw = handle.read()
        except OSError:
            errors.append(f'{rel}: 無法讀取')
            continue
        parse_kwargs = {'filename': rel}
        if sys.version_info >= (3, 11):
            parse_kwargs['feature_version'] = (3, 11)
        try:
            ast.parse(raw, **parse_kwargs)
        except SyntaxError as exc:
            lineno = exc.lineno or 1
            errors.append(f'{rel}:{lineno}: Python 3.11 語法不相容：{exc.msg}')
            continue
        if sys.version_info >= (3, 12):
            try:
                encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
                source = raw.decode(encoding)
            except (SyntaxError, UnicodeDecodeError, LookupError):
                continue
            errors.extend(_pep701_errors(rel, source))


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
    check_py311_syntax(root, files, errors)

    if errors:
        print(f'[guard] FAIL：{len(errors)} 項違規')
        for error in errors:
            print('  - ' + error)
        return 1

    print(f'[guard] PASS：{len(files)} 個 tracked 檔案，無違規')
    return 0


if __name__ == '__main__':
    sys.exit(main())
