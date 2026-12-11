# -*- coding: utf-8 -*-
"""UI 翻譯檔的標點檢查（.ts）。

規則（Qt／GNOME 的慣例）：冒號是**詞條的一部分**，跟標點一起翻譯，因為冒號的
字形與前後間距是語言相關的（法文寫「Nom :」，中文可用全形「：」）。所以
msgid 結尾有冒號時，msgstr 也必須有；沒有時兩邊都不該有。

這支工具就是代替「每次翻譯都要記得補冒號」這件事：
    mayapy docs/tools/ui_i18n_check.py            # 只檢查，有問題 exit 1
    mayapy docs/tools/ui_i18n_check.py --fix      # 直接補／去掉冒號
    mayapy docs/tools/ui_i18n_check.py --list     # 連通過的也列出來

--fix 只改 <translation> 的文字，其餘位元組（縮排、換行、DOCTYPE）原樣保留；
不會像 ElementTree 那樣重寫整個檔案。

注意：改 .ts 之後要用 lupdate/lrelease 重新產生 .qm 才會生效；本機目前沒有
lrelease（Maya 的 PySide6 只附 uic/rcc），.qm 得在別臺或另裝 Qt 工具鏈重出。
"""
import argparse
import os
import re
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, unescape

DEFAULT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    'ThRigTools', 'thRigToolsFiles', 'files', 'languages')

COLONS = (':', '\uff1a')      # 半形、全形

_MESSAGE = re.compile(r'<message>.*?</message>', re.S)
_SOURCE = re.compile(r'<source>(.*?)</source>', re.S)
_TRANSLATION = re.compile(r'(<translation\b[^>]*>)(.*?)(</translation>)', re.S)


def _hasTrailingColonF(text):
    return bool(text) and text.rstrip().endswith(COLONS)


def _stripColonF(text):
    text = text.rstrip()
    while text.endswith(COLONS):
        text = text[:-1].rstrip()
    return text


def _fixF(source, translation):
    """讓 translation 結尾的冒號跟 source 一致；回傳修正後的字串。"""
    if _hasTrailingColonF(source) and not _hasTrailingColonF(translation):
        return translation.rstrip() + ':'
    if not _hasTrailingColonF(source) and _hasTrailingColonF(translation):
        return _stripColonF(translation)
    return translation


def _collectIssuesF(tree):
    """回傳 [(context, source, translation)]，只含冒號不一致且已翻譯的條目。"""
    issues = []
    checked = 0
    for ctx in tree.iter('context'):
        ctxName = ctx.findtext('name')
        for msg in ctx.iter('message'):
            srcEl = msg.find('source')
            trEl = msg.find('translation')
            if srcEl is None or trEl is None:
                continue
            if trEl.get('type') in ('unfinished', 'vanished', 'obsolete'):
                continue
            src = srcEl.text or ''
            tr = trEl.text or ''
            if not src.strip() or not tr.strip():
                continue
            checked += 1
            if _hasTrailingColonF(src) != _hasTrailingColonF(tr):
                issues.append((ctxName, src, tr))
    return checked, issues


def _applyFixF(path, issues):
    """只換 <translation> 內文，其餘位元組不動。回傳實際改了幾條。"""
    with open(path, 'rb') as f:
        text = f.read().decode('utf-8')
    wanted = {}
    for _ctx, src, tr in issues:
        wanted.setdefault(src, tr)
    changed = 0

    def replMessage(match):
        block = match.group(0)
        srcMatch = _SOURCE.search(block)
        trMatch = _TRANSLATION.search(block)
        if not srcMatch or not trMatch:
            return block
        src = unescape(srcMatch.group(1))
        if src not in wanted:
            return block
        tr = unescape(trMatch.group(2))
        fixed = _fixF(src, tr)
        if fixed == tr:
            return block
        nonlocal changed
        changed += 1
        newBlock = block[:trMatch.start(2)] + escape(fixed) + block[trMatch.end(2):]
        return newBlock

    text = _MESSAGE.sub(replMessage, text)
    with open(path, 'wb') as f:
        f.write(text.encode('utf-8'))
    return changed


def checkTsF(path, fix=False, listAll=False):
    tree = ET.parse(path)
    checked, issues = _collectIssuesF(tree)
    if listAll and not issues:
        for ctx in tree.iter('context'):
            for msg in ctx.iter('message'):
                src = msg.findtext('source') or ''
                tr = msg.findtext('translation') or ''
                if src and tr:
                    print('  ok    [%s] %s -> %s' % (ctx.findtext('name'), src, tr))
    if fix and issues:
        _applyFixF(path, issues)
    return checked, issues


def mainF(argv=None):
    parser = argparse.ArgumentParser(description='檢查 .ts 標籤冒號一致性')
    parser.add_argument('--ts-dir', default=DEFAULT_DIR)
    parser.add_argument('--fix', action='store_true', help='直接補／去掉冒號')
    parser.add_argument('--list', action='store_true', help='連通過的也列')
    args = parser.parse_args(argv)

    files = sorted(f for f in os.listdir(args.ts_dir) if f.endswith('.ts'))
    if not files:
        print('找不到 .ts：%s' % args.ts_dir)
        return 1

    totalIssues = 0
    for name in files:
        path = os.path.join(args.ts_dir, name)
        checked, issues = checkTsF(path, fix=args.fix, listAll=args.list)
        totalIssues += len(issues)
        print('%s：檢查 %d 條，冒號不一致 %d 條%s'
              % (name, checked, len(issues),
                 '（已修正）' if args.fix and issues else ''))
        for ctxName, src, tr in issues[:20]:
            print('   [%s] %r -> %r' % (ctxName, src, tr))
        if len(issues) > 20:
            print('   ...另有 %d 條' % (len(issues) - 20))

    print('SUMMARY issues=%d status=%s' % (
        totalIssues, 'PASS' if totalIssues == 0 else 'FAIL'))
    return 0 if totalIssues == 0 else 1


if __name__ == '__main__':
    raise SystemExit(mainF())
