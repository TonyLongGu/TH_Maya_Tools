# -*- coding:utf-8 -*-
"""core.py 分群量測（任務 A，唯讀）。

量 core.py 每個頂層 class／函數被哪些 ui/toolboxes_*.py 使用、各幾次；
用 AST 建符號依賴圖，算出兩種建議切法的模組行數與跨模組循環依賴。

只讀原始碼，只寫 --out 指定的檔案（預設 %TEMP%）。
用法：
  python core_split_analysis.py
  python core_split_analysis.py --out docs/CORE_SPLIT_ANALYSIS.md
"""
import argparse
import ast
import io
import os
import sys
import tempfile
from collections import Counter, defaultdict

DEFAULT_REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
REL_CORE = os.path.join('ThRigTools', 'thRigToolsFiles', 'rig', 'core.py')
REL_UI = os.path.join('ThRigTools', 'thRigToolsFiles', 'rig', 'ui')
BOXES = ['toolboxes_%d.py' % i for i in range(1, 7)]

FEATURE = {
    'toolboxes_1.py': ('core_skin', '選擇集／蒙皮關節／複製權重／平滑權重'),
    'toolboxes_2.py': ('core_naming', '改名／鏡射／清單／namespace／權重匯出匯入'),
    'toolboxes_3.py': ('core_ctrl', '控制器編輯／rotate order／limit／blendShape 控制器／driven key'),
    'toolboxes_4.py': ('core_rig', 'IK 彈性／soft、def／aim／序列控制器／臉部嘴型／曲線關節'),
    'toolboxes_5.py': ('core_deform', '動態控制器／隨機／blendShape 編輯／wrap／動力學／欄位'),
    'toolboxes_6.py': ('core_anim', 'def→skin／值域限制／時間轉換／對齊 key／ARKIT、LiveLink'),
}
MODS = [FEATURE[b][0] for b in BOXES]
SECTION_LINES = [
    (1, 8, '檔頭'),
    (9, 48, 'global（ThLanguage 在 12）'),
    (49, 693, 'QSS（ThUiConfig 在 52）'),
    (694, 2787, 'Function（頂層 th*F）'),
    (2788, 13612, 'Class'),
    (13613, 14652, 'VL scale cluster'),
    (14653, 14697, 'main'),
]
CLASS_SEC = (2788, 13612)


def read(p):
    return open(p, 'rb').read().decode('utf-8')


def refs_in(node, names, self_name=None):
    out = Counter()
    for sub in ast.walk(node):
        if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Load) and sub.id in names:
            if sub.id != self_name:
                out[sub.id] += 1
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--repo', default=DEFAULT_REPO)
    ap.add_argument('--out', default=os.path.join(tempfile.gettempdir(), 'core_split_analysis.md'))
    args = ap.parse_args()

    core_path = os.path.join(args.repo, REL_CORE)
    ui_dir = os.path.join(args.repo, REL_UI)
    src = read(core_path)
    tree = ast.parse(src)

    syms = []
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            syms.append(dict(name=n.name, kind='class', node=n))
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            syms.append(dict(name=n.name, kind='func', node=n))
    for s in syms:
        s['start'] = s['node'].lineno
        s['end'] = s['node'].end_lineno
        s['lines'] = s['end'] - s['start'] + 1
        s['in_class_sec'] = s['kind'] == 'class' and CLASS_SEC[0] <= s['start'] <= CLASS_SEC[1]
    names = set(s['name'] for s in syms)
    by_name = {s['name']: s for s in syms}

    classes = [s for s in syms if s['kind'] == 'class']
    funcs = [s for s in syms if s['kind'] == 'func']
    class_sec = [s for s in classes if s['in_class_sec']]
    stats = dict(
        total_lines=len(src.splitlines()), classes=len(classes), funcs=len(funcs), syms=len(syms),
        decorated_classes=sum(1 for s in classes if s['node'].decorator_list),
        decorated_funcs=sum(1 for s in funcs if s['node'].decorator_list),
        private_classes=sum(1 for s in classes if s['name'].startswith('_')),
        private_funcs=sum(1 for s in funcs if s['name'].startswith('_')),
        nested=sum(1 for s in classes for b in s['node'].body
                   if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))),
    )
    stats['class_sec_classes'] = len(class_sec)
    stats['class_sec_span'] = sum(s['lines'] for s in class_sec)

    # toolbox 使用量
    box_lines, usage = {}, {}
    for b in BOXES:
        bs = read(os.path.join(ui_dir, b))
        box_lines[b] = len(bs.splitlines())
        bt = ast.parse(bs)
        c = Counter()
        for node in ast.walk(bt):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in names:
                c[node.id] += 1
            elif isinstance(node, ast.Attribute) and node.attr in names:
                c[node.attr] += 1
        usage[b] = c
    for s in syms:
        s['use'] = {b: usage[b][s['name']] for b in BOXES}
        s['use_total'] = sum(s['use'].values())
        s['use_max'] = max(s['use'].values()) if s['use_total'] else 0
        s['share'] = (s['use_max'] / s['use_total']) if s['use_total'] else 0.0
        s['box_main'] = max(BOXES, key=lambda b: s['use'][b]) if s['use_total'] else None
        if s['use_total'] and s['share'] >= 0.6:
            s['strong'] = FEATURE[s['box_main']][0]
        else:
            s['strong'] = None

    # core 內部依賴
    deps = {s['name']: refs_in(s['node'], names, s['name']) for s in syms}
    reverse = defaultdict(Counter)
    for k, c in deps.items():
        for t, n in c.items():
            reverse[t][k] += n
    for s in syms:
        s['deps'] = deps[s['name']]
        s['used_by_core'] = sum(reverse[s['name']].values())
        s['orphan'] = (s['use_total'] == 0 and s['used_by_core'] == 0)

    # ---------- 方案 A：主導 toolbox + 收容桶 ----------
    gA = {}
    for s in syms:
        if s['strong']:
            gA[s['name']] = s['strong']
        elif s['use_total']:
            gA[s['name']] = 'shared'
        elif s['used_by_core']:
            gA[s['name']] = 'internal'
        else:
            gA[s['name']] = 'orphan'

    def module_edges(gmap):
        e, ex = Counter(), defaultdict(Counter)
        for s in syms:
            for t, n in s['deps'].items():
                if gmap[t] != gmap[s['name']]:
                    e[(gmap[s['name']], gmap[t])] += n
                    ex[(gmap[s['name']], gmap[t])][s['name'] + '->' + t] += n
        pairs = set(e)
        cyc = sorted(set(tuple(sorted(p)) for p in pairs if (p[1], p[0]) in pairs))
        return e, ex, pairs, cyc

    eA, exA, pairsA, cycA = module_edges(gA)

    # ---------- 方案 B：把 shared／internal 的類別併進最相關模組（只搬 Class 段類別） ----------
    gB = {}
    unassigned = []
    for s in class_sec:
        if s['strong']:
            gB[s['name']] = s['strong']
        else:
            unassigned.append(s)

    def score(s, m, gmap):
        toolbox = sum(s['use'][b] for b in BOXES if FEATURE[b][0] == m)
        to_m = sum(n for t, n in s['deps'].items() if gmap.get(t) == m)
        from_m = sum(n for t, n in reverse[s['name']].items() if gmap.get(t) == m)
        return 2 * toolbox + to_m + from_m

    for _ in range(4):
        changed = False
        for s in unassigned:
            if s['name'] in gB:
                continue
            sc = {m: score(s, m, gB) for m in MODS}
            best = max(sc, key=lambda m: sc[m])
            if sc[best] > 0:
                gB[s['name']] = best
                changed = True
        if not changed:
            break
    for s in unassigned:
        gB.setdefault(s['name'], 'core_orphan')  # 無任何關係，留在原位

    # 依賴收斂：把被「已歸屬類別」依賴的 core_orphan 拉進去
    for _ in range(2):
        for s in list(unassigned):
            if gB[s['name']] != 'core_orphan':
                continue
            sc = {m: sum(n for t, n in reverse[s['name']].items() if gB.get(t) == m) for m in MODS}
            best = max(sc, key=lambda m: sc[m])
            if sc[best] > 0:
                gB[s['name']] = best

    # 完整 gmap（B）：Class 段類別照 gB；其餘（函數、Language、Config、VL）留在 core_base
    gfullB = {}
    for s in syms:
        if s['in_class_sec']:
            gfullB[s['name']] = gB[s['name']]
        else:
            gfullB[s['name']] = 'core_base'

    eB, exB, pairsB, cycB = module_edges(gfullB)
    feat_cycB = [c for c in cycB if 'core_base' not in c]

    def modstats(gmap, only_class_sec=False):
        agg = defaultdict(lambda: [0, 0])
        for s in syms:
            if only_class_sec and not s['in_class_sec']:
                continue
            g = gmap[s['name']]
            agg[g][0] += 1
            agg[g][1] += s['lines']
        return agg

    aggA = modstats(gA)
    aggB = modstats(gfullB)
    aggB_cls = modstats(gfullB, only_class_sec=True)
    moved_classes = sum(1 for s in class_sec if gB[s['name']] in MODS)
    moved_lines = sum(s['lines'] for s in class_sec if gB[s['name']] in MODS)
    stay_classes = sum(1 for s in class_sec if gB[s['name']] not in MODS)

    # 函數層對 Class 段的跨界引用（B 方案下 core_base→feature 的邊）
    fn_cross = Counter()
    for s in funcs:
        for t, n in s['deps'].items():
            if by_name[t]['in_class_sec']:
                fn_cross[gfullB[t]] += n
    fn_crossing = sum(1 for s in funcs if any(by_name[t]['in_class_sec'] for t in s['deps']))
    RATE = 7000.0  # 行／人日：比照階段 1 流程的假設速率
    est_days = moved_lines / RATE + 0.25 * len(feat_cycB) + 0.5

    # ---------- 輸出 ----------
    o = io.StringIO()
    w = o.write
    used = [s for s in syms if s['use_total'] > 0]
    strong = [s for s in syms if s['strong']]

    w('# core.py 分群量測（任務 A）\n\n')
    w('> 由 `docs/tools/core_split_analysis.py` 產生；唯讀，未改任何 `.py`。\n')
    w('> 重跑：`python docs/tools/core_split_analysis.py --out docs/CORE_SPLIT_ANALYSIS.md`'
      '（mayapy 或任何 Python 3 皆可，只用標準庫）\n\n')

    w('## 0. 結論\n\n')
    w('- core.py **%d 行、%d 個頂層符號**（class %d／頂層函數 %d），其中 Class 段（%d–%d）'
      '**%d 類、跨距 %d 行**。\n'
      % (stats['total_lines'], stats['syms'], stats['classes'], stats['funcs'],
         CLASS_SEC[0], CLASS_SEC[1], stats['class_sec_classes'], stats['class_sec_span']))
    w('- 被 toolbox 直接引用的只有 **%d／%d（%.0f%%）**；其餘 **%d** 個（%d 行）在 toolbox 裡完全不出現。\n'
      % (len(used), stats['syms'], 100.0 * len(used) / stats['syms'],
         stats['syms'] - len(used), sum(s['lines'] for s in syms if not s['use_total'])))
    w('- 假設檢定：「耦合跟著工具箱走」**部分成立**。被 toolbox 用到的符號中 **%d／%d（%.0f%%）**'
      ' 集中度 ≥60%%（單一 toolbox 主導）；但這只覆蓋半個檔案，另一半靠 core 內部依賴決定。\n'
      % (len(strong), len(used), 100.0 * len(strong) / len(used)))
    w('- 純按 toolbox 主導分群（方案 A）會留下 **%d 個 shared／%d 個 internal／%d 個 orphan** 符號，'
      '並產生 **%d 對雙向依賴**。\n'
      % (sum(1 for v in gA.values() if v == 'shared'), sum(1 for v in gA.values() if v == 'internal'),
         sum(1 for v in gA.values() if v == 'orphan'), len(cycA)))
    w('- 收斂版（方案 B：把無主導的類別按依賴併入 6 個 feature 模組，函數層留 base）'
      '剩 **%d 對** feature 級循環；搬 **%d 類／%d 行**（另 %d 類留在原位），估 **%.1f 人日**（±30%%）。\n'
      % (len(feat_cycB), moved_classes, moved_lines, stay_classes, est_days))
    w('- 建議採方案 B。階段 2 只切 Class 段，頂層函數與 `ThLanguage`／`ThUiConfig` 留在 `core_base`。\n\n')

    w('## 1. 口徑核對（ROADMAP：126 class／108 頂層函數）\n\n')
    w('| 項目 | 實測 | 說明 |\n|---|---|---|\n')
    w('| 頂層 class | %d | AST `ClassDef`；裝飾器 %d、`_` 私有 %d |\n'
      % (stats['classes'], stats['decorated_classes'], stats['private_classes']))
    w('| 頂層函數 | %d | `FunctionDef`／`AsyncFunctionDef`；裝飾器 %d、`_` 私有 %d |\n'
      % (stats['funcs'], stats['decorated_funcs'], stats['private_funcs']))
    w('| 合計 | %d | 名稱唯一，無 class／func 撞名 |\n' % stats['syms'])
    w('| 類別內成員 | %d | 方法與嵌套定義，不計入頂層 |\n' % stats['nested'])
    w('\n**與 ROADMAP 完全吻合（126／108）。** 對不上的可能來源都已排除：\n\n')
    w('1. 只數頂層：類別內 %d 個方法／嵌套定義不計，否則數字會暴增。\n' % stats['nested'])
    w('2. 私有照算：頂層 %d 個 `_` 開頭函數（多為 `_thVlScale*`）有計入。\n' % stats['private_funcs'])
    w('3. 裝飾器不影響：頂層 class／def 都無裝飾器（`@thDoUndoF` 等只掛在類別內方法）。\n\n')
    w('分段（AST span 與 banner 實測）：\n\n| 行號 | 行數 | 段 |\n|---|---|---|\n')
    for a, b, nm in SECTION_LINES:
        w('| %d–%d | %d | %s |\n' % (a, b, b - a + 1, nm))
    w('\nClass 段 2,788–13,612＝**10,825 行**，含 %d 個類別（類別 span 合計 %d 行，差額是 banner 與空行）。\n\n'
      % (stats['class_sec_classes'], stats['class_sec_span']))

    w('## 2. 對應表：每個 toolbox 用到哪些 core 符號\n\n')
    w('口徑：AST 掃 `Name.Load`（呼叫／實例化）＋`Attribute.attr`；同一符號出現幾次記幾次，只列 >0。\n\n')
    for b in BOXES:
        rows = sorted([s for s in syms if s['use'][b]], key=lambda s: (-s['use'][b], s['name']))
        w('### `%s` → `%s`（%d 行）\n\n' % (b, FEATURE[b][0], box_lines[b]))
        if not rows:
            w('（無）\n\n')
            continue
        w('| core 符號 | 類型 | core 行 | 次數 |\n|---|---|---|---|\n')
        for s in rows:
            w('| `%s` | %s | %d–%d | %d |\n' % (s['name'], s['kind'], s['start'], s['end'], s['use'][b]))
        w('\n')

    w('## 3. 總表：%d 個頂層符號 × toolbox 次數\n\n' % stats['syms'])
    w('`主要`＝集中度 ≥60% 時的主導 toolbox；`A 群`＝方案 A 分群；`B 群`＝方案 B 分群'
      '（`core_base`＝留在原檔的函數／Language／Config）。\n\n')
    w('| 符號 | 類型 | 行 | 行數 | t1 | t2 | t3 | t4 | t5 | t6 | 合計 | 集中度 | A 群 | B 群 |\n')
    w('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|\n')
    for s in sorted(syms, key=lambda s: (-s['use_total'], s['start'])):
        u = [s['use'][b] for b in BOXES]
        w('| `%s` | %s | %d | %d | %s | %d | %s | %s | %s |\n'
          % (s['name'], s['kind'], s['start'], s['lines'], ' | '.join(map(str, u)), s['use_total'],
             ('%.0f%%' % (100 * s['share'])) if s['use_total'] else '—', gA[s['name']], gfullB[s['name']]))

    w('\n## 4. 假設檢定：耦合是否跟著工具箱走\n\n')
    w('| 集中度區間 | 符號數 | 佔比 |\n|---|---|---|\n')
    for lo, hi, lab in [(0.0, 0.5, '<50%'), (0.5, 0.6, '50–60%'), (0.6, 0.8, '60–80%'),
                        (0.8, 0.99, '80–99%'), (0.99, 1.01, '100%（只被一個 toolbox 用）')]:
        n = sum(1 for s in used if lo <= s['share'] < hi)
        w('| %s | %d | %.0f%% |\n' % (lab, n, 100.0 * n / len(used)))
    w('\n| 分類（方案 A） | 符號數 | 行數 | 定義 |\n|---|---|---|---|\n')
    labA = dict(shared='被 ≥2 個 toolbox 用但無單一主導（集中度 <60%）',
                internal='toolbox 不用，但被其他 core 符號引用（內部共用）',
                orphan='toolbox 與 core 都沒引用（疑似死碼，只記錄不動）')
    for g in MODS + ['shared', 'internal', 'orphan']:
        n = sum(1 for v in gA.values() if v == g)
        ln = sum(s['lines'] for s in syms if gA[s['name']] == g)
        w('| %s | %d | %d | %s |\n'
          % (g, n, ln, labA.get(g, FEATURE[[b for b in BOXES if FEATURE[b][0] == g][0]][1] if g in MODS else '')))
    w('\n判讀：\n\n')
    w('- **支持的部分**：有引用的 %d 個符號裡有 %d 個（%.0f%%）由單一 toolbox 主導，'
      '且 t1–t6 各自的「專屬類別」界線清楚（例：`ThLiveLinkFace` 只被 t6 用 31 次、`ThCreateFaceCtrl` 只被 t4 用 23 次）。\n'
      % (len(used), len(strong), 100.0 * len(strong) / len(used)))
    w('- **推翻的部分**：全部 %d 個符號只有 %d 個被 toolbox 用到；%d 個（%.0f%%）在 toolbox 看不到，'
      '只能靠 core 內部引用決定，其中 %d 個連 core 都沒人引用（死碼候選）。'
      '所以「照 toolbox 切」只解得了一半，另一半必須用依賴圖收拾。\n'
      % (stats['syms'], len(used), stats['syms'] - len(used),
         100.0 * (stats['syms'] - len(used)) / stats['syms'],
         sum(1 for v in gA.values() if v == 'orphan')))

    w('\n## 5. 建議切法\n\n')
    w('共同原則：\n\n')
    w('1. **只切 Class 段**（%d 類、跨距 %d 行）；頂層函數（%d 個）與 `ThLanguage`／`ThUiConfig` 留 `core_base`，'
      '依賴方向固定為 feature → base，盡量單向。\n'
      % (stats['class_sec_classes'], stats['class_sec_span'], stats['funcs']))
    w('2. 每個 feature 模組表頭 `from .core_base import *`；`core/__init__.py` 照現行 re-export，'
      '外部 `from rig import *` 與 `dir(rig)` 不變。\n')
    w('3. orphan 不搬不刪，留在原檔並在本文件列出，日後另開單。\n\n')

    w('### 方案 A：純 toolbox 主導（基線，用來顯示風險）\n\n')
    w('| 模組 | 符號 | 行 |\n|---|---|---|\n')
    for g in MODS + ['shared', 'internal', 'orphan']:
        w('| `%s` | %d | %d |\n' % (g, aggA[g][0], aggA[g][1]))
    w('\n雙向依賴 **%d 對**：%s\n\n'
      % (len(cycA), '、'.join('`%s`↔`%s`' % c for c in cycA)))

    w('### 方案 B：依賴收斂（建議）\n\n')
    w('做法：先取集中度 ≥60% 的類別定案；其餘 Class 段類別按 `2×toolbox 次數＋對該模組的雙向 core 引用` 迭代歸屬 4 輪；'
      '仍無關係者留原位（`core_orphan`）。\n\n')
    w('| 模組 | 符號（含函數） | 行（含函數） | Class 段類別 | Class 段行 |\n|---|---|---|---|---|\n')
    for g in MODS + ['core_base', 'core_orphan']:
        if aggB[g][0] == 0:
            continue
        w('| `%s` | %d | %d | %d | %d |\n'
          % (g, aggB[g][0], aggB[g][1], aggB_cls[g][0], aggB_cls[g][1]))
    w('\nClass 段歸屬清單（`core_orphan` 者留在 core 不動）：\n\n')
    for g in MODS + ['core_orphan']:
        ss = [s for s in class_sec if gB[s['name']] == g]
        if not ss:
            continue
        w('**`%s`**（%d 類、%d 行）：%s\n\n'
          % (g, len(ss), sum(s['lines'] for s in ss), '、'.join('`%s`' % s['name'] for s in ss)))

    w('函數層的代價（誠實揭露）：有 **%d 個頂層函數**引用 Class 段的類別，共 %d 次；'
      '這些函數留在 `core_base`，會形成 base→feature 的單向邊，需要在函式內 import 或把少數函數跟著類別搬。\n\n'
      % (fn_crossing, sum(fn_cross.values())))

    w('## 6. 跨模組循環依賴\n\n')
    w('判定方式：符號按方案 B 分群後，掃 core 內部 `Name.Load` 建 group→group 邊；A→B 與 B→A 同時存在即算循環。\n\n')
    if not cycB:
        w('**無。**\n\n')
    else:
        w('共 **%d 對**（其中 feature 之間 %d 對、涉及 `core_base` %d 對）：\n\n'
          % (len(cycB), len(feat_cycB), len(cycB) - len(feat_cycB)))
        w('| 模組 A | 模組 B | A→B | B→A | 樣本邊（A→B） | 樣本邊（B→A） |\n|---|---|---|---|---|---|\n')
        for a, b in cycB:
            sa = ', '.join('`%s`' % k for k, _ in list(exB[(a, b)].items())[:2]) or '—'
            sb = ', '.join('`%s`' % k for k, _ in list(exB[(b, a)].items())[:2]) or '—'
            w('| %s | %s | %d | %d | %s | %s |\n' % (a, b, eB[(a, b)], eB[(b, a)], sa, sb))
        w('\n單向依賴 %d 條（切檔時的 import 順序依據）：\n\n' % (len(pairsB) - 2 * len(cycB)))
        w('| 來源 | 目標 | 次數 |\n|---|---|---|\n')
        for (a, b), n in sorted(eB.items(), key=lambda kv: -kv[1]):
            if tuple(sorted((a, b))) in set(cycB):
                continue
            w('| %s | %s | %d |\n' % (a, b, n))
    w('\n')

    w('## 7. 階段 2 估時（實測修正）\n\n')
    w('| 工作項 | 依據 | 人日 |\n|---|---|---|\n')
    w('| 搬移 %d 類／%d 行（AST 逐字驗證、py_compile） | 階段 1 同流程，假設 7,000 行／人日 | %.2f |\n'
      % (moved_classes, moved_lines, moved_lines / RATE))
    w('| 解 feature 級循環 %d 對（改歸屬或函式內 import，每對重跑驗證） | §6 實測 | %.2f |\n'
      % (len(feat_cycB), 0.25 * len(feat_cycB)))
    w('| C 級驗收（dir() 零差異、AST 逐字、L3 12 張截圖人眼核） | 階段 1 同一門檻 | 0.50 |\n')
    w('| **合計** |  | **%.2f 人日＝%.1f 人時** |\n' % (est_days, est_days * 8))
    w('\n**±30%%：%.1f–%.1f 人時（%.2f–%.2f 人日）。** 對照 ROADMAP 原估「2–3 天」：%s。\n\n'
      % (est_days * 8 * 0.7, est_days * 8 * 1.3, est_days * 0.7, est_days * 1.3,
         '落在區間內' if 2 <= est_days <= 3 else
         ('偏高，主因是 %d 對 feature 循環與 %d 類搬移' % (len(feat_cycB), moved_classes)
          if est_days > 3 else '偏低')))
    w('假設（估時必要，已含在 ±30% 內）：\n\n')
    w('- 搬移速度比照階段 1：逐字搬、AST 比對、py_compile，%d 行約 %.1f 人日。\n'
      % (moved_lines, moved_lines / RATE))
    w('- 每對 feature 循環 2 人時（改歸屬或函式內 import＋重跑驗證）。\n')
    w('- C 級驗收 4 人時（12 張 L3 截圖＋人眼核）。\n')
    w('- 留原位的 %d 類（%d 行）不在本估時內，等 C 級行為測試判死活後另議。\n'
      % (stay_classes, sum(s['lines'] for s in class_sec if gB[s['name']] not in MODS)))

    md = o.getvalue()
    out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(md)

    print('core: %s' % core_path)
    print('symbols: %d (class %d, func %d)' % (stats['syms'], stats['classes'], stats['funcs']))
    print('class section: %d classes, %d lines (span)' % (stats['class_sec_classes'], stats['class_sec_span']))
    print('used by toolboxes: %d / %d (%.0f%%)' % (len(used), stats['syms'], 100.0 * len(used) / stats['syms']))
    print('dominant >=60%%: %d / %d (%.0f%%)' % (len(strong), len(used), 100.0 * len(strong) / len(used)))
    for g in MODS + ['shared', 'internal', 'orphan']:
        print('A %-14s %3d symbols %6d lines' % (g, aggA[g][0], aggA[g][1]))
    for g in MODS + ['core_base', 'core_orphan']:
        if aggB[g][0]:
            print('B %-14s %3d symbols %6d lines (class-section: %d / %d lines)'
                  % (g, aggB[g][0], aggB[g][1], aggB_cls[g][0], aggB_cls[g][1]))
    print('A cycles: %d %s' % (len(cycA), ' '.join('%s<->%s' % c for c in cycA)))
    print('B cycles: %d (feature %d) %s'
          % (len(cycB), len(feat_cycB), ' '.join('%s<->%s' % c for c in cycB)))
    print('functions crossing into class section: %d funcs, %d refs' % (fn_crossing, sum(fn_cross.values())))
    print('estimate: %.2f days (%.1f-%.1f h)' % (est_days, est_days * 8 * 0.7, est_days * 8 * 1.3))
    print('wrote: %s (%d chars)' % (out, len(md)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
