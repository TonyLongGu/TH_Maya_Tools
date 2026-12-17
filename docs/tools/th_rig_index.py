# -*- coding:utf-8 -*-
"""產生 rig 套件的索引（寫進 rig/__init__.py）與 docs/RIG_PY_NAVIGATION.md。

2026-11-09 階段1：rig.py 已拆成 rig/ 套件，本腳本改為「多檔」模式。

用法：
    mayapy "<repo>\\docs\\tools\\th_rig_index.py"

只讀取 .py 檔做 AST 解析，不 import maya 模組，所以不需要 Maya 環境。
"""
import ast
import io
import os
import re
import sys
import unicodedata

# 路徑由本檔位置推導（docs/tools/ → repo 根），換電腦或換資料夾都不用改
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE = os.path.join(REPO, 'ThRigTools', 'thRigToolsFiles')
PKG = os.path.join(BASE, 'rig')
INIT = os.path.join(PKG, '__init__.py')
DOCS = os.path.join(REPO, 'docs', 'RIG_PY_NAVIGATION.md')
NL = '\r\n'
BEGIN = '# === INDEX BEGIN ==='
END = '# === INDEX END ==='

PURPOSE = {
    '_boot.py': '_boot   匯入區、Maya 版本、TH_TOOLS_FILE_PATH、裝飾器（原 rig.py 1-164 行）',
    'core_data.py': 'data    .notes／.nts 共用讀寫層（ast.literal_eval＋repr）',
    'core.py': 'core    base：108 個頂層函數＋ThUiConfig＋孤兒類（i18n 在 thRigToolsFiles/i18n）',
    'core_ctrl.py': 'ctrl    控制器（階段 2 第 1 批，3 類）',
    'core_naming.py': 'naming  命名／權重（階段 2 第 2 批，18 類）',
    'core_skin.py': 'skin    蒙皮／權重（階段 2 第 3 批，15 類）',
    'core_deform.py': 'deform  變形／blendShape（階段 2 第 4 批，18 類）',
    'core_anim.py': 'anim    動畫／ARKit（階段 2 第 5 批，18 類）',
    'core_rig.py': 'rig     骨架／控制器（階段 2 第 6 批，20 類）',
    'ui/__init__.py': 'ui      子套件入口：依基底類別順序載入 widgets → toolboxes → main → progress',
    'ui/widgets.py': 'ui       GUI 通用性元件（原「GUI (通用性)」段）',
    'ui/progress.py': 'ui       ThUiProgressBar（單獨成檔：方法內引用 ThUiMain）',
    'ui/main.py': 'ui       ThUiMain 主視窗外殼（原「GUI (選擇性)」段開頭）',
    'ui/toolboxes_1.py': 'ui       工具箱分頁 1',
    'ui/toolboxes_2.py': 'ui       工具箱分頁 2',
    'ui/toolboxes_3.py': 'ui       工具箱分頁 3',
    'ui/toolboxes_4.py': 'ui       工具箱分頁 4',
    'ui/toolboxes_5.py': 'ui       工具箱分頁 5',
    'ui/toolboxes_6.py': 'ui       工具箱分頁 6',
    '__main__.py': '__main__ 套件直接執行入口（原 test 段）',
    '__init__.py': '入口  re-export 全部公開名字＋相容層（UI 名字注入 core）',
}

KEY_SYMBOLS = ['thGetResourcePathF', 'thGetSysMessageF', 'thDoUndoF', 'ThI18n',
               'ThUiConfig', 'ThUiMain', 'ThUiLogoShow', 'ThInitUi', 'ThUiProgressBar']
KEY_NOTES = {
    'thGetResourcePathF': '資源路徑（圖示／字型／.ma／語言檔）',
    'thGetSysMessageF': '系統訊息裝飾器，全檔連接數最高（243 邊）',
    'thDoUndoF': 'undo chunk 裝飾器（240 邊）',
    'ThI18n': '集中式翻譯服務，setLanguage 即時切換語言並發 languageChanged',
    'ThUiConfig': 'QSS 樣式與 UI 設定資料',
    'ThUiMain': '主視窗（MayaQWidgetDockableMixin）',
    'ThUiLogoShow': '啟動 logo 視窗，安裝器會一起開',
    'ThInitUi': 'UI 初始化，initDataF() 由安裝器呼叫',
    'ThUiProgressBar': '進度條，Class 段有 6 處呼叫',
}
RE_THF = re.compile(r'^th[A-Za-z0-9_]*F$')


def dwidth(s):
    return sum(2 if unicodedata.east_asian_width(c) in 'WF' else 1 for c in s)


def pad(s, w):
    return s + ' ' * max(0, w - dwidth(s))


def collect():
    files = []
    for root, dirs, names in os.walk(PKG):
        dirs[:] = [d for d in dirs if d != '__pycache__']
        for n in sorted(names):
            if n.endswith('.py'):
                files.append(os.path.join(root, n))
    files.sort(key=lambda p: (os.path.relpath(p, PKG).count(os.sep), os.path.relpath(p, PKG)))

    info = []
    for path in files:
        rel = os.path.relpath(path, PKG).replace('\\', '/')
        src = io.open(path, encoding='utf-8', newline='').read()
        tree = ast.parse(src)
        syms = []
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                kind = 'class' if isinstance(node, ast.ClassDef) else 'def'
                syms.append({'name': node.name, 'kind': kind, 'line': node.lineno})
        body = src[:-2] if src.endswith(NL) else src
        info.append({'rel': rel, 'lines': len(body.split(NL)), 'syms': syms})
    return info


def stats(info):
    defs = [s for f in info for s in f['syms'] if s['kind'] == 'def']
    classes = [s for f in info for s in f['syms'] if s['kind'] == 'class']
    thf = [s for s in defs if RE_THF.match(s['name'])]
    ui = [s for s in classes if s['name'].startswith('ThUi')]
    return {
        'files': len(info),
        'lines': sum(f['lines'] for f in info),
        'defs': len(defs),
        'classes': len(classes),
        'thf': len(thf),
        'thf_exceptions': len(defs) - len(thf),
        'ui': len(ui),
        'non_ui': len(classes) - len(ui),
    }


def build_block(info, st, entry):
    out = [BEGIN]
    sep = '# ' + '\u2014' * 70
    out.append(sep)
    out.append('# 【套件索引｜由 docs/tools/th_rig_index.py 自動產生，勿手改行號】')
    out.append('#   原 rig.py 已改為 rig/ 套件；%d 個檔案、%d 行、%d 個類別、%d 個頂層函數。'
               % (st['files'], st['lines'], st['classes'], st['defs']))
    out.append('#   不要整檔讀：先看下表定位檔案，再用 grep 或行號偏移讀那一段。')
    out.append('#   完整索引（每個類別／函數的檔案:行號）：docs/RIG_PY_NAVIGATION.md')
    out.append('#')
    out.append('#   ' + pad('檔案', 22) + '%6s %5s %5s   %s' % ('行數', '類別', '函數', '用途'))
    for f in info:
        n_c = sum(1 for s in f['syms'] if s['kind'] == 'class')
        n_d = sum(1 for s in f['syms'] if s['kind'] == 'def')
        out.append('#   ' + pad(f['rel'], 22) + '%6d %5d %5d   %s' % (f['lines'], n_c, n_d,
                                                   PURPOSE.get(f['rel'], '')))
    out.append('#')
    y = []
    for name in KEY_SYMBOLS:
        loc = entry.get(name)
        if loc:
            y.append('%s:%s' % (name, loc))
    out.append('#   關鍵入口：' + '   '.join(y))
    out.append('#   命名統計：頂層函數 %d 個，其中嚴格符合 th*F 的 %d 個（例外 %d 個）；'
               '類別 %d 個（ThUi* %d、非 UI %d）。'
               % (st['defs'], st['thf'], st['thf_exceptions'], st['classes'], st['ui'], st['non_ui']))
    out.append(sep)
    out.append(END)
    return out


def write_index(info, st, entry):
    src = io.open(INIT, encoding='utf-8', newline='').read()
    lines = src.split(NL)
    try:
        b = lines.index(BEGIN)
        e = lines.index(END)
    except ValueError:
        print('FAIL: __init__.py 找不到索引標記')
        return False
    block = build_block(info, st, entry)
    lines[b:e + 1] = block
    io.open(INIT, 'w', encoding='utf-8', newline='').write(NL.join(lines))
    return True


def write_docs(info, st, entry):
    L = []
    add = L.append
    core_lines = next(f['lines'] for f in info if f['rel'] == 'core.py')
    add('# rig 套件導覽（原 rig.py）')
    add('')
    add('> 由 `docs/tools/th_rig_index.py` 自動產生。行號對應產生當下的檔案內容。')
    add('> 手動改動 `rig/` 內的檔案結構後要重跑產生器，否則行號會偏。')
    add('')
    add('## 這是什麼')
    add('')
    add('`ThRigTools/thRigToolsFiles/rig.py` 在 2026-11-09（階段1）已拆成 **`rig/` 套件**，')
    add('2026-11-09（階段2）再把 `core.py` 的 92 個 feature 類別拆成 `core_ctrl`／`core_naming`／`core_skin`／')
    add('`core_deform`／`core_anim`／`core_rig` 六個模組，`core.py` 只留 base（108 個 top-level 函數＋')
    add('`ThI18n`／`ThUiConfig`）與 24 個孤兒類。')
    add('對外入口仍是 `thRigToolsFiles.rig`，`from thRigToolsFiles.rig import *` 的公開名稱與拆檔前完全相同。')
    add('')
    add('| 項目 | 拆檔前（單一 rig.py） | 現在 |')
    add('|---|---|---|')
    add('| 檔案數 | 1 | %d |' % st['files'])
    add('| 總行數 | 31,275 | {:,} |'.format(st['lines']))
    add('| 單檔最大 | 31,275 | {:,}（core.py） |'.format(core_lines))
    add('| 類別 | 240 | %d |' % st['classes'])
    add('| 頂層函數 | 112 | %d |' % st['defs'])
    add('')
    add('**入口是 `rig/core.py`**（base，%d 行），六個 feature 模組與 `rig/ui/` 在其上。' % core_lines)
    add('')
    add('## 檔案總表')
    add('')
    add('| 檔案 | 行數 | 類別 | 函數 | 用途 |')
    add('|---|---|---|---|---|')
    for f in info:
        n_c = sum(1 for s in f['syms'] if s['kind'] == 'class')
        n_d = sum(1 for s in f['syms'] if s['kind'] == 'def')
        add('| `%s` | %d | %d | %d | %s |' % (f['rel'], f['lines'], n_c, n_d, PURPOSE.get(f['rel'], '')))
    add('')
    add('命名統計：頂層函數 **%d** 個，其中嚴格符合 `th*F` 的 **%d** 個（例外 %d 個：'
        '`thSetRendAttr`、`copyCurveShapeF`、`thGetObjAnimRangeF__old`、6 個 `_thVlScale*` 私有函數）；'
        '類別 **%d** 個（`ThUi*` %d、非 UI %d）。'
        % (st['defs'], st['thf'], st['thf_exceptions'], st['classes'], st['ui'], st['non_ui']))
    add('')
    add('（舊版文件寫「Class 段 126 個非 UI 類別」是錯的：該段實際 **116** 個，'
        '126 是全檔非 UI 總數；該 116 類已於階段 2 拆成六個 `core_*` 模組，'
        '其中 92 類搬出、24 類孤兒留在 `core.py`。）')
    add('')
    add('## 關鍵入口')
    add('')
    add('| 符號 | 位置 | 說明 |')
    add('|---|---|---|')
    for name in KEY_SYMBOLS:
        loc = entry.get(name)
        if loc:
            add('| `%s` | %s | %s |' % (name, loc, KEY_NOTES.get(name, '')))
    add('')
    add('## 常用指令')
    add('')
    add('```powershell')
    add('Select-String -LiteralPath <檔案> -Pattern "^\\s*def thXxxF"   # 找函數')
    add('mayapy docs\\tools\\th_rig_index.py                         # 重算索引（路徑相對 repo 根）')
    add('```')
    add('')
    add('## 各檔符號清單')
    add('')
    add('行號為 `def`／`class` 那行；方法（縮排的 def）不列，用名稱 grep 即可。')
    for f in info:
        if not f['syms']:
            continue
        add('')
        add('### `%s`（%d 行）' % (f['rel'], f['lines']))
        add('')
        if PURPOSE.get(f['rel']):
            add(PURPOSE[f['rel']])
            add('')
        add('| 符號 | 行號 |')
        add('|---|---|')
        for s in f['syms']:
            add('| `%s` | %d |' % (s['name'], s['line']))
        add('')
    add('## 產生器')
    add('')
    add('`docs/tools/th_rig_index.py`：只讀 AST、不 import maya。執行後會')
    add('①重寫 `rig/__init__.py` 的索引區塊（`# === INDEX BEGIN/END ===` 之間）②重寫本文件。')
    add('')
    add('```powershell')
    add('& "<Maya 安裝路徑>\\bin\\mayapy.exe" docs\\tools\\th_rig_index.py   # 或 python docs\\tools\\th_rig_index.py')
    add('```')
    add('')
    io.open(DOCS, 'w', encoding='utf-8', newline='').write(NL.join(L) + NL)


def main():
    info = collect()
    st = stats(info)
    entry = {}
    for f in info:
        for s in f['syms']:
            entry.setdefault(s['name'], '%s:%d' % (f['rel'], s['line']))
    ok = write_index(info, st, entry)
    write_docs(info, st, entry)
    print('files=%d lines=%d classes=%d defs=%d thf=%d' % (st['files'], st['lines'], st['classes'], st['defs'], st['thf']))
    print('index_written=%s' % ok)
    print('docs=%s' % DOCS)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())

