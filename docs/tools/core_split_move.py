# -*- coding:utf-8 -*-
"""階段 2 的類別搬移產生器（core.py → core_<feature>.py），可重跑、輸出確定性。

用法（預設 dry-run，只印報告不寫檔）：
    python core_split_move.py --classes ThA,ThB,ThC
    python core_split_move.py --classes ThA,ThB,ThC --apply

預設路徑以本檔位置推算（docs/tools/ 的上兩層＝repo 根），不寫死磁碟機。
同一輸入必得同一輸出：不寫時間戳、不依賴 dict 順序、不做互動詢問。

搬移規則（不得手改，改這裡）：
  1. 取段以 AST 節點為準：start = min(類別 lineno, 裝飾器 lineno)、end = end_lineno。
  2. 段末緊接的空行一併吸收（最多 2 行），這樣原檔刪除後，前後相鄰類別仍是標準 2 空行。
  3. 段本文逐位元搬移：不 dedent、不重排、不改縮排與註解；新建檔案沿用原檔的換行字元（本 repo 為 CRLF）。
  4. 寫檔前後各驗一次：逐位元切片、ast.dump、新檔 body ＝ 原 body 去節點，三項全過才落盤。
"""
import argparse
import ast
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
RIG_DIR = os.path.join(REPO_ROOT, 'ThRigTools',
                       'thRigToolsFiles', 'rig')

MAX_TRAILING_BLANKS = 2


def read_text(path):
    with open(path, 'rb') as f:
        raw = f.read()
    return raw.decode('utf-8')


def write_text(path, text):
    """二進位寫入，避免文字模式把 CRLF 轉成 LF。"""
    with open(path, 'wb') as f:
        f.write(text.encode('utf-8'))


def show(path, root):
    """同磁碟機給相對路徑，跨磁碟機退回絕對路徑（不讓報告影響流程）。"""
    try:
        return os.path.relpath(path, root)
    except ValueError:
        return path


def detect_eol(text):
    crlf = text.count('\r\n')
    lf = text.count('\n') - crlf
    if crlf and lf:
        raise SystemExit('混用 CRLF／LF，拒絕處理：%d CRLF / %d LF' % (crlf, lf))
    return '\r\n' if crlf else '\n'


def node_start(node):
    start = node.lineno
    for dec in getattr(node, 'decorator_list', []):
        start = min(start, dec.lineno)
    return start


def find_classes(tree, names):
    found = {}
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name in names:
            if node.name in found:
                raise SystemExit('類別重複定義，拒絕處理：%s' % node.name)
            found[node.name] = node
    missing = [n for n in names if n not in found]
    if missing:
        raise SystemExit('找不到類別：%s' % ', '.join(missing))
    return [found[n] for n in names]


def take_segments(lines, nodes):
    """回傳 [(name, start, end, body_lines)]，body 不含段末空行。"""
    segs = []
    for node in nodes:
        start, end = node_start(node), node.end_lineno
        body = lines[start - 1:end]
        if not body or not body[-1].strip():
            raise SystemExit('%s 的結尾不是程式碼行，段邊界可疑' % node.name)
        blanks = 0
        idx = end
        while idx < len(lines) and not lines[idx].strip() and blanks < MAX_TRAILING_BLANKS:
            blanks += 1
            idx += 1
        segs.append((node.name, start, end, blanks, body))
    return segs


def build_dst(segs, eol, base_module, doc):
    header = [
        '# -*- coding:utf-8 -*-',
        '"""%s"""' % doc,
        'from .%s import *%s# noqa: F401,F403' % (base_module, ' ' * 2),
        '',
        '',
    ]
    out = [l + eol for l in header]
    for i, (_name, _s, _e, _b, body) in enumerate(segs):
        out.extend(body)
        if i != len(segs) - 1:
            out.append(eol * 2)
    return ''.join(out)


def remove_from_src(lines, segs):
    drop = set()
    for _name, start, end, blanks, _body in segs:
        for i in range(start - 1, end + blanks):
            drop.add(i)
    return [line for i, line in enumerate(lines) if i not in drop]


def check_byte_identical(dst_text, segs, eol):
    dst_lines = dst_text.splitlines(keepends=True)
    dst_nodes = [n for n in ast.parse(dst_text).body if isinstance(n, ast.ClassDef)]
    if len(dst_nodes) != len(segs):
        raise SystemExit('新檔類別數 %d，預期 %d' % (len(dst_nodes), len(segs)))
    for (name, _s, _e, _b, body), node in zip(segs, dst_nodes):
        if node.name != name:
            raise SystemExit('新檔類別順序不符：%s vs %s' % (node.name, name))
        got = dst_lines[node_start(node) - 1:node.end_lineno]
        if got != body:
            raise SystemExit('切片不逐位元相同：%s' % name)
    return len(segs)


def check_ast_dump(src_text, dst_text, segs):
    src_nodes = {n.name: n for n in ast.parse(src_text).body
                 if isinstance(n, ast.ClassDef)}
    dst_nodes = {n.name: n for n in ast.parse(dst_text).body
                 if isinstance(n, ast.ClassDef)}
    for name, _s, _e, _b, _body in segs:
        a = ast.dump(src_nodes[name], include_attributes=False)
        b = ast.dump(dst_nodes[name], include_attributes=False)
        if a != b:
            raise SystemExit('ast.dump 不同：%s' % name)
    return len(segs)


def check_remaining_body(src_text, new_src_text, names):
    src_tree = ast.parse(src_text)
    new_tree = ast.parse(new_src_text)
    keep = [ast.dump(n, include_attributes=False) for n in src_tree.body
            if not (isinstance(n, ast.ClassDef) and n.name in names)]
    got = [ast.dump(n, include_attributes=False) for n in new_tree.body]
    if keep != got:
        raise SystemExit('新 core 的 body 與「原 body 去節點」不一致：'
                         '%d 個節點 vs %d 個' % (len(got), len(keep)))
    return len(got)


def main(argv=None):
    p = argparse.ArgumentParser(description='把 core.py 的類別搬到新模組（預設 dry-run）')
    p.add_argument('--src', default=os.path.join(RIG_DIR, 'core.py'),
                   help='來源模組（預設 rig/core.py）')
    p.add_argument('--dst', default=None,
                   help='目的模組（預設與來源同目錄、檔名取自 --module）')
    p.add_argument('--module', default='core_ctrl',
                   help='目的模組名（預設 core_ctrl）')
    p.add_argument('--classes', required=True,
                   help='逗號分隔的類別名，順序即搬移後順序')
    p.add_argument('--base', default='core',
                   help='表頭 star-import 的基底模組（預設 core）')
    p.add_argument('--doc', default=None,
                   help='目的模組 docstring（預設自動產生）')
    p.add_argument('--apply', action='store_true', help='實際寫檔（預設只印報告）')
    args = p.parse_args(argv)

    names = [n.strip() for n in args.classes.split(',') if n.strip()]
    dst = args.dst or os.path.join(os.path.dirname(args.src), args.module + '.py')
    doc = args.doc or ('rig %s：%s（階段 2 批次搬移，原文逐位元搬入）。'
                       % (args.module.replace('core_', ''), '／'.join(names)))

    src_text = read_text(args.src)
    eol = detect_eol(src_text)
    src_lines = src_text.splitlines(keepends=True)
    src_tree = ast.parse(src_text, args.src)

    nodes = find_classes(src_tree, names)
    segs = take_segments(src_lines, nodes)
    new_src_text = ''.join(remove_from_src(src_lines, segs))
    dst_text = build_dst(segs, eol, args.base, doc)

    print('repo      :', REPO_ROOT)
    print('src       :', show(args.src, REPO_ROOT))
    print('dst       :', show(dst, REPO_ROOT))
    print('eol       :', 'CRLF' if eol == '\r\n' else 'LF')
    print('src lines : %d -> %d' % (len(src_lines),
                                    len(new_src_text.splitlines(keepends=True))))
    print('dst lines : %d' % len(dst_text.splitlines(keepends=True)))
    for name, start, end, blanks, body in segs:
        print('  segment : %-24s %d-%d  %d 行（+%d 尾隨空行）'
              % (name, start, end, end - start + 1, blanks))

    check_byte_identical(dst_text, segs, eol)
    print('check 1/3 : 逐位元切片相同 OK')
    check_ast_dump(src_text, dst_text, segs)
    print('check 2/3 : ast.dump 相同 OK')
    kept = check_remaining_body(src_text, new_src_text, set(names))
    print('check 3/3 : 新 core body ＝ 原 body 去 %d 節點 OK（%d 個節點）'
          % (len(names), kept))

    if not args.apply:
        print('dry-run    : 未寫檔（加 --apply 才落盤）')
        return 0

    write_text(dst, dst_text)
    write_text(args.src, new_src_text)

    dst2 = read_text(dst)
    src2 = read_text(args.src)
    check_byte_identical(dst2, segs, eol)
    check_ast_dump(src_text, dst2, segs)
    check_remaining_body(src_text, src2, set(names))
    print('post-write : 三項重驗 OK，已寫入')
    return 0


if __name__ == '__main__':
    sys.exit(main())
