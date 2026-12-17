# -*- coding:utf-8 -*-
"""一次性遷移腳本：舊 .ts + ThLanguage.tr／QT_TRANSLATE_NOOP → 語意 key catalog。

執行時機：方案 B 全量遷移的最初一步（必須在舊 .ts/ThLanguage.tr 還在時跑）。
轉完後 .ts/.qm 與舊 lupdate/lrelease 路線即移除，本腳本保留作歷史紀錄，
不屬於日常建置流程。
"""
import ast
import json
import os
import re
import sys
import xml.etree.ElementTree as ET

REPO_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH_FILES = os.path.join(REPO_DIR, 'ThRigTools', 'thRigToolsFiles')
LANG_DIR = os.path.join(TH_FILES, 'files', 'languages')

# 舊 .ts 漏掉的 13 條字串（程式碼有、.ts 沒有）；人工補三語。
MISSING_TRANSLATIONS = {
    ' scale range: ': {
        'en': ' scale range: ',
        'zh_CN': ' 缩放范围: ',
    },
    'LiveLink 執行緒未在 {} 秒內結束': {
        'en': 'LiveLink thread did not finish within {} seconds',
        'zh_CN': 'LiveLink 线程未在 {} 秒内结束',
    },
    'port 需要 5 位數': {
        'en': 'port must be 5 digits',
        'zh_CN': 'port 需要 5 位数',
    },
    'reset render stats — (select objects apply)': {
        'en': 'reset render stats — (select objects apply)',
        'zh_CN': '重置渲染统计 — (选择物件执行)',
    },
    '僅對應到 {} / {} 個 cluster 的 follicle': {
        'en': 'Only matched {} / {} clusters to follicles',
        'zh_CN': '仅对应到 {} / {} 个 cluster 的 follicle',
    },
    '已存在 vlCluster，請先確認': {
        'en': 'vlCluster already exists, please confirm first',
        'zh_CN': '已存在 vlCluster，请先确认',
    },
    '建立 cluster 完成，共': {
        'en': 'Cluster created, total',
        'zh_CN': '创建 cluster 完成，共',
    },
    '找不到 live mesh': {
        'en': 'Live mesh not found',
        'zh_CN': '找不到 live mesh',
    },
    '無法綁定連接埠 {}: {}': {
        'en': 'Cannot bind port {}: {}',
        'zh_CN': '无法绑定端口 {}: {}',
    },
    '移除 LiveLink 回調失敗: {}': {
        'en': 'Failed to remove LiveLink callback: {}',
        'zh_CN': '移除 LiveLink 回调失败: {}',
    },
    '讀取 LiveLink 資料失敗: {}': {
        'en': 'Failed to read LiveLink data: {}',
        'zh_CN': '读取 LiveLink 资料失败: {}',
    },
    '頂點數不是 3 的倍數，已忽略最後 {} 個頂點': {
        'en': 'Vertex count is not a multiple of 3; ignored the last {} vertices',
        'zh_CN': '顶点数不是 3 的倍数，已忽略最后 {} 个顶点',
    },
    '頂點數不足，無法建立 cluster': {
        'en': 'Not enough vertices to create cluster',
        'zh_CN': '顶点数不足，无法创建 cluster',
    },
}

SKIP_DIRS = ('__pycache__', 'i18n')

MODULE_PREFIXES = {
    'rig/core.py': 'rig.core',
    'rig/core_anim.py': 'rig.core_anim',
    'rig/core_ctrl.py': 'rig.core_ctrl',
    'rig/core_data.py': 'rig.core_data',
    'rig/core_deform.py': 'rig.core_deform',
    'rig/core_naming.py': 'rig.core_naming',
    'rig/core_rig.py': 'rig.core_rig',
    'rig/core_skin.py': 'rig.core_skin',
    'rig/_boot.py': 'rig.boot',
    'rig/__init__.py': 'rig.init',
    'rig/__main__.py': 'rig.main',
    'rig/ui/main.py': 'ui.main',
    'rig/ui/widgets.py': 'ui.widgets',
    'rig/ui/progress.py': 'ui.progress',
    'rig/ui/__init__.py': 'ui.init',
    'thTentacleWaveUI.py': 'wave.ui',
    'thTentacleSpringUI.py': 'spring.ui',
    'thTentacleSpring.py': 'spring.core',
    'thTentacleWave.py': 'wave.core',
    'thHairCard2CurveUI.py': 'hair.ui',
    'thHairCard2Curve.py': 'hair.core',
    'thCurveCVSmoothUI.py': 'cvs.ui',
    'thCurveCVSmooth.py': 'cvs.core',
}

_PCT_RE = re.compile(
    r'%(?:\(([^)]+)\))?([#0\- +]*)(\d*)(?:\.(\d+))?[hlL]?([diouxXeEfFgGcrsa%])')


def _load_ts(name):
    path = os.path.join(LANG_DIR, name)
    tree = ET.parse(path)
    out = {}
    for msg in tree.iter('message'):
        src = msg.findtext('source')
        tr = msg.find('translation')
        val = (tr.text or '') if tr is not None else ''
        if src is not None:
            out[src] = val
    return out


def _py_files():
    out = []
    for base, dirs, names in os.walk(TH_FILES):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in sorted(names):
            if name.endswith('.py'):
                out.append(os.path.join(base, name))
    return sorted(out)


def _line_starts(text):
    starts = [0]
    for i, ch in enumerate(text):
        if ch == '\n':
            starts.append(i + 1)
    return starts


def _offset_from_pos(text, starts, lineno, byteCol):
    lineStart = starts[lineno - 1]
    lineEnd = starts[lineno] if lineno < len(starts) else len(text)
    lineText = text[lineStart:lineEnd]
    prefix = lineText.encode('utf-8')[:byteCol].decode('utf-8')
    return lineStart + len(prefix)


def _node_span(text, starts, node):
    return (
        _offset_from_pos(text, starts, node.lineno, node.col_offset),
        _offset_from_pos(text, starts, node.end_lineno, node.end_col_offset),
    )


def _seg(text, starts, node):
    a, b = _node_span(text, starts, node)
    return text[a:b]


def _is_tr_call(node):
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == 'tr'
            and isinstance(node.func.value, ast.Name)
            and node.func.value.id == 'ThLanguage')


def _is_noop_call(node):
    return (isinstance(node, ast.Call)
            and ast.unparse(node.func).split('.')[-1] == 'QT_TRANSLATE_NOOP')


def _is_new_tr_call(node):
    return (isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == 'tr')


def _literal_str(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _parent_map(tree):
    parent = {}
    for p in ast.walk(tree):
        for c in ast.iter_child_nodes(p):
            parent[c] = p
    return parent


def _enclosing_scope(node, parent):
    names = []
    cur = parent.get(node)
    while cur is not None:
        if isinstance(cur, ast.ClassDef):
            names.append(('class', cur.name))
        elif isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.append(('func', cur.name))
        cur = parent.get(cur)
    return list(reversed(names))


def _camel_to_snake(name):
    name = name.lstrip('_')
    name = re.sub(r'^(ThUiToolBox|ThUiTool|ThUi)', '', name)
    name = re.sub(r'(?<=[a-z0-9])(?=[A-Z])', '_', name)
    name = re.sub(r'(?<=[A-Z])(?=[A-Z][a-z])', '_', name)
    return name.lower()


def _scope_slug(scope):
    if not scope:
        return 'module'
    # 同一個 class 共用 context；模組層 function／NOOP table 用 function/module scope
    for kind, name in reversed(scope):
        if kind == 'class':
            return _camel_to_snake(name) or 'class'
    kind, name = scope[-1]
    slug = _camel_to_snake(name)
    return slug or 'module'


def _slugify(text, fallback='msg'):
    # 優先取英文譯文；沒有可用 ASCII 字就拿 fallback + 序號
    text = text or ''
    words = re.findall(r'[A-Za-z0-9]+', text)
    if not words:
        return fallback
    slug = '_'.join(w.lower() for w in words)
    slug = slug[:48].strip('_')
    return slug or fallback


def _format_infoF(node, parent):
    p = parent.get(node)
    if isinstance(p, ast.BinOp) and isinstance(p.op, ast.Mod) and p.left is node:
        return 'pct'
    if isinstance(p, ast.Attribute) and p.attr == 'format':
        gp = parent.get(p)
        if isinstance(gp, ast.Call) and gp.func is p:
            return 'fmt'
    return ''


class KeyAllocator(object):
    def __init__(self, enTs, zhTs):
        self.enTs = enTs
        self.zhTs = zhTs
        self.entries = {}      # key -> {'msgid': str, 'zh_TW': str, 'en': str, 'zh_CN': str}
        self.usedKeys = set()
        self.msgidToKey = {}   # (prefix, scope_slug, msgid, variant) -> key
        self.constantKeys = {} # (file, constName) -> key

    def _translationsF(self, msgid):
        en = self.enTs.get(msgid, '')
        zh = self.zhTs.get(msgid, '')
        if not en.strip():
            en = msgid
        if not zh.strip():
            zh = msgid
        if msgid in MISSING_TRANSLATIONS:
            en = MISSING_TRANSLATIONS[msgid]['en']
            zh = MISSING_TRANSLATIONS[msgid]['zh_CN']
        return en, zh

    def allocateF(self, keyBase, msgid):
        key = keyBase
        n = 2
        while key in self.usedKeys:
            key = '%s_%d' % (keyBase, n)
            n += 1
        self.usedKeys.add(key)
        en, zh = self._translationsF(msgid)
        self.entries[key] = {
            'msgid': msgid, 'zh_TW': msgid, 'en': en, 'zh_CN': zh,
        }
        return key

    def keyForF(self, prefix, scopeSlug, msgid, variant=''):
        marker = (prefix, scopeSlug, msgid, variant)
        if marker in self.msgidToKey:
            return self.msgidToKey[marker]
        en, _zh = self._translationsF(msgid)
        slug = _slugify(en if re.search(r'[A-Za-z]', en) else msgid)
        if variant == 'pct':
            slug += '_fmt'
        elif variant == 'fmt':
            slug += '_format'
        base = '%s.%s.%s' % (prefix, scopeSlug, slug)
        key = self.allocateF(base, msgid)
        self.msgidToKey[marker] = key
        return key

    def keyForConstantF(self, prefix, constName, msgid):
        marker = (prefix, constName)
        if marker in self.constantKeys:
            return self.constantKeys[marker]
        slug = constName.lower().strip('_')
        base = '%s.labels.%s' % (prefix, re.sub(r'[^a-z0-9_]+', '_', slug))
        key = self.allocateF(base, msgid)
        self.constantKeys[marker] = key
        return key


def _prefix_for(rel):
    rel = rel.replace('\\', '/')
    if rel in MODULE_PREFIXES:
        return MODULE_PREFIXES[rel]
    m = re.match(r'rig/ui/(toolboxes_\d+)\.py$', rel)
    if m:
        return 'ui.' + m.group(1)
    stem = os.path.splitext(os.path.basename(rel))[0]
    return _camel_to_snake(stem)


def _verify_format_template(template, kind):
    if kind == 'pct':
        return len([m for m in _PCT_RE.finditer(template) if m.group(5) != '%'])
    if kind == 'fmt':
        return len(re.findall(r'\{(\d*)(?::[^{}]*)?\}', template))
    return 0


def _convert_pct_template(template):
    counter = [0]

    def repl(match):
        flags, width, prec, conv = match.group(2), match.group(3), match.group(4), match.group(5)
        if conv == '%':
            return '%'
        idx = counter[0]
        counter[0] += 1
        name = 'p%d' % idx
        conversion = ''
        if conv == 'r':
            conversion = '!r'
            spec = ''
        elif conv == 's':
            spec = ''
        else:
            typeMap = {'i': 'd', 'u': 'd', 'x': 'x', 'X': 'X', 'o': 'o',
                       'e': 'e', 'E': 'E', 'f': 'f', 'F': 'F',
                       'g': 'g', 'G': 'G', 'c': '', 'd': 'd'}
            typeChar = typeMap.get(conv, '')
            spec = ''
            if '-' in flags:
                spec += '<'
            if '0' in flags and '-' not in flags:
                spec += '0'
            if '+' in flags:
                spec += '+'
            elif ' ' in flags:
                spec += ' '
            if width:
                spec += width
            if prec is not None:
                spec += '.' + prec
            spec += typeChar
        if conversion:
            return '{%s%s}' % (name, conversion)
        if spec:
            return '{%s:%s}' % (name, spec)
        return '{%s}' % name

    return _PCT_RE.sub(repl, template)


def _convert_fmt_template(template):
    counter = [0]

    def repl(match):
        idx = counter[0]
        counter[0] += 1
        spec = match.group(2) or ''
        if spec:
            return '{p%d%s}' % (idx, spec)
        return '{p%d}' % idx

    return re.sub(r'\{(\d*)(:[^{}]*)?\}', repl, template)


def _apply_editsF(text, edits):
    # edits: list of (start, end, replacement)
    for start, end, repl in sorted(edits, key=lambda e: (e[0], e[1]), reverse=True):
        text = text[:start] + repl + text[end:]
    return text


def phase1_rewrite(alloc, files):
    """把 ThLanguage.tr(...) 換成 tr('key')、NOOP 換成 key 字串；收集 catalog。"""
    for path in files:
        text = open(path, 'r', encoding='utf-8').read()
        if 'ThLanguage.tr' not in text and 'QT_TRANSLATE_NOOP' not in text:
            continue
        tree = ast.parse(text)
        starts = _line_starts(text)
        parent = _parent_map(tree)
        rel = os.path.relpath(path, TH_FILES).replace('\\', '/')
        prefix = _prefix_for(rel)
        # module-level constants used in tr(NAME): 先建表
        constMap = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                    and isinstance(node.targets[0], ast.Name) \
                    and isinstance(node.value, ast.Constant) \
                    and isinstance(node.value.value, str):
                constMap[node.targets[0].id] = node
        edits = []
        # non-literal tr with module constant: allocate constant key & rewrite constant value
        handledConsts = set()
        for node in ast.walk(tree):
            if _is_tr_call(node) and node.args and not _literal_str(node.args[0]):
                arg = node.args[0]
                if isinstance(arg, ast.Name) and arg.id in constMap and arg.id not in handledConsts:
                    constNode = constMap[arg.id]
                    msgid = constNode.value.value
                    key = alloc.keyForConstantF(prefix, arg.id, msgid)
                    s, e = _node_span(text, starts, constNode.value)
                    edits.append((s, e, repr(key)))
                    handledConsts.add(arg.id)
        # literal tr and NOOP
        for node in ast.walk(tree):
            if _is_tr_call(node) and node.args:
                lit = _literal_str(node.args[0])
                if lit is not None:
                    scope = _enclosing_scope(node, parent)
                    variant = _format_infoF(node, parent)
                    key = alloc.keyForF(prefix, _scope_slug(scope), lit, variant)
                    s, e = _node_span(text, starts, node)
                    edits.append((s, e, "tr(%r)" % key))
                else:
                    # 非 literal：只把 ThLanguage.tr 換成 tr（arg 本身的 key 由 table/常數提供）
                    s, e = _node_span(text, starts, node.func)
                    edits.append((s, e, 'tr'))
            elif _is_noop_call(node) and len(node.args) >= 2:
                msgid = _literal_str(node.args[1])
                if msgid is None:
                    continue
                scope = _enclosing_scope(node, parent)
                key = alloc.keyForF(prefix, _scope_slug(scope), msgid)
                s, e = _node_span(text, starts, node)
                edits.append((s, e, repr(key)))
        text = _apply_editsF(text, edits)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)


def _const_key_mapF(tree):
    out = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 \
                and isinstance(node.targets[0], ast.Name) \
                and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            key = node.value.value
            # 只認已被 Phase1 換成 key 的常數（含 '.' 的語意 key）
            if '.' in key and not key.endswith(':'):
                out[node.targets[0].id] = key
    return out


def _tr_call_infoF(node, constMap):
    """return (key, paramsDictText) or None if not tr(...)"""
    if not _is_new_tr_call(node) or not node.args:
        return None
    arg = node.args[0]
    key = _literal_str(arg)
    if key is None and isinstance(arg, ast.Name) and arg.id in constMap:
        key = constMap[arg.id]
    if key is None:
        return None
    return key, list(node.keywords)


def phase2_formatting(alloc, files):
    """tr('key') % args / tr('key').format(args) → tr('key', p0=..., ...) + 轉 catalog 模板。"""
    problems = []
    convertedKeys = set()
    for path in files:
        text = open(path, 'r', encoding='utf-8').read()
        if 'tr(' not in text:
            continue
        tree = ast.parse(text)
        starts = _line_starts(text)
        parent = _parent_map(tree)
        constMap = _const_key_mapF(tree)
        edits = []
        # 先處理 .format（由內而外；若巢狀嵌套就多輪）
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            if node.func.attr != 'format' or not isinstance(node.func.value, ast.Call):
                continue
            info = _tr_call_infoF(node.func.value, constMap)
            if info is None:
                continue
            key, trKeywords = info
            if trKeywords:
                continue
            if node.keywords:
                problems.append('%s:%d named format args not auto' % (path, node.lineno))
                continue
            args = node.args
            template = alloc.entries.get(key, {}).get('zh_TW', '')
            n = _verify_format_template(template, 'fmt')
            if n != len(args):
                problems.append('%s:%d fmt count %d != args %d key=%s'
                                % (path, node.lineno, n, len(args), key))
                continue
            _convert_key_templatesF(alloc, key, 'fmt')
            convertedKeys.add(key)
            parts = ["tr(%r" % key]
            for i, arg in enumerate(args):
                parts.append(', p%d=%s' % (i, _seg(text, starts, arg)))
            parts.append(')')
            s, e = _node_span(text, starts, node)
            edits.append((s, e, ''.join(parts)))
        if edits:
            text = _apply_editsF(text, edits)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
        if '%' not in text:
            continue
        # reparse and handle % BinOp
        tree = ast.parse(text)
        starts = _line_starts(text)
        parent = _parent_map(tree)
        constMap = _const_key_mapF(tree)
        edits = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Mod):
                continue
            if not isinstance(node.left, ast.Call):
                continue
            info = _tr_call_infoF(node.left, constMap)
            if info is None:
                continue
            key, trKeywords = info
            if trKeywords:
                continue
            if isinstance(node.right, ast.Tuple):
                args = list(node.right.elts)
            else:
                args = [node.right]
            template = alloc.entries.get(key, {}).get('zh_TW', '')
            if not template and key not in alloc.entries:
                # 可能是動態 key（table 變數）—留給人工
                continue
            n = _verify_format_template(template, 'pct')
            if n == 0 and '%' not in template:
                problems.append('%s:%d no pct template key=%s' % (path, node.lineno, key))
                continue
            if n != len(args):
                problems.append('%s:%d pct count %d != args %d key=%s'
                                % (path, node.lineno, n, len(args), key))
                continue
            _convert_key_templatesF(alloc, key, 'pct')
            convertedKeys.add(key)
            parts = ["tr(%r" % key]
            for i, arg in enumerate(args):
                parts.append(', p%d=%s' % (i, _seg(text, starts, arg)))
            parts.append(')')
            s, e = _node_span(text, starts, node)
            edits.append((s, e, ''.join(parts)))
        if edits:
            text = _apply_editsF(text, edits)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)
    return problems, convertedKeys


def _convert_key_templatesF(alloc, key, kind):
    if key not in alloc.entries:
        return
    entry = alloc.entries[key]
    if entry.get('_converted'):
        return
    # 只轉一次；若模板已沒有對應格式（例如人工重複）就保留
    for lang in ('zh_TW', 'en', 'zh_CN'):
        val = entry[lang]
        if kind == 'pct':
            entry[lang] = _convert_pct_template(val)
        else:
            entry[lang] = _convert_fmt_template(val)
    entry['_converted'] = kind


def _is_good_tr_info(info):
    return info is not None


def phase3_bindings(files):
    """UI constructor / setter / addItem / framework helper 綁定轉換。"""
    ctorCustom = ('ThUiAppPushButton', 'ThUiPushButton', 'ThUiFieldLabel', 'ThUiLabelAnnotation')
    ctorQt = {
        'QtWidgets.QLabel': ('thTrLabelF', 'text'),
        'QtWidgets.QGroupBox': ('thTrGroupBoxF', 'title'),
        'QtWidgets.QCheckBox': ('thTrCheckBoxF', 'text'),
    }
    setterProps = {
        'setToolTip': 'toolTip',
        'setPlaceholderText': 'placeholderText',
        'setTitle': 'title',
        'setText': 'text',
        'setWindowTitle': 'windowTitle',
    }
    for path in files:
        text = open(path, 'r', encoding='utf-8').read()
        if 'tr(' not in text:
            continue
        tree = ast.parse(text)
        starts = _line_starts(text)
        parent = _parent_map(tree)
        constMap = _const_key_mapF(tree)
        edits = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fnName = ast.unparse(node.func)
            baseFn = fnName.split('.')[-1]
            # 1) custom ctor first arg tr(...)
            if baseFn in ctorCustom and node.args:
                info = _tr_call_infoF(node.args[0], constMap)
                if info is not None:
                    key, kw = info
                    if not kw and len(node.args) == 1 and not node.keywords:
                        s, e = _node_span(text, starts, node.args[0])
                        edits.append((s, e, "tr_key=%r" % key))
                    else:
                        # 有 params/額外參數：建立後再 bind（少見）
                        pass
                continue
            # 2) Qt widgets ctor
            if fnName in ctorQt and node.args:
                info = _tr_call_infoF(node.args[0], constMap)
                if info is not None:
                    key, kw = info
                    if not kw and len(node.args) == 1 and not node.keywords:
                        factory = ctorQt[fnName][0]
                        s, e = _node_span(text, starts, node)
                        edits.append((s, e, "%s(%r)" % (factory, key)))
                continue
            # 3) QListWidgetItem
            if fnName in ('QtWidgets.QListWidgetItem', 'QListWidgetItem') and node.args:
                info = _tr_call_infoF(node.args[0], constMap)
                if info is not None and not info[1] and len(node.args) == 1 and not node.keywords:
                    s, e = _node_span(text, starts, node)
                    edits.append((s, e, "thTrListItemF(%r)" % info[0]))
                continue
            # 4) keyword label=tr(...) on super().__init__ / ThUiToolBox
            for kwNode in node.keywords:
                if kwNode.arg == 'label' and isinstance(kwNode.value, ast.Call):
                    info = _tr_call_infoF(kwNode.value, constMap)
                    if info is not None and not info[1]:
                        s, e = _node_span(text, starts, kwNode)
                        edits.append((s, e, "label_key=%r" % info[0]))
            # 5) setter methods
            if isinstance(node.func, ast.Attribute) and node.func.attr in setterProps \
                    and len(node.args) == 1 and not node.keywords:
                attr = node.func.attr
                info = _tr_call_infoF(node.args[0], constMap)
                if info is not None:
                    key, trKw = info
                    recv = _seg(text, starts, node.func.value)
                    params = ''.join(', %s=%s' % (k.arg, _seg(text, starts, k.value)) for k in trKw)
                    s, e = _node_span(text, starts, node)
                    edits.append((s, e, "setKeyText(%s, %r, %r%s)"
                                  % (recv, key, setterProps[attr], params)))
                    continue
            # 6) addItem
            if isinstance(node.func, ast.Attribute) and node.func.attr == 'addItem' \
                    and node.args and not node.keywords:
                info = _tr_call_infoF(node.args[0], constMap)
                if info is not None:
                    key, trKw = info
                    recv = _seg(text, starts, node.func.value)
                    rest = [_seg(text, starts, a) for a in node.args[1:]]
                    params = ''.join(', %s=%s' % (k.arg, _seg(text, starts, k.value)) for k in trKw)
                    s, e = _node_span(text, starts, node)
                    if rest:
                        edits.append((s, e, "addTrItem(%s, %r, %s%s)"
                                      % (recv, key, ', '.join(rest), params)))
                    else:
                        edits.append((s, e, "addTrItem(%s, %r%s)" % (recv, key, params)))
                    continue
            # 7) thUiSectionF(parent, tr(...), ...)
            if fnName == 'thUiSectionF' and len(node.args) >= 2:
                info = _tr_call_infoF(node.args[1], constMap)
                if info is not None and not info[1]:
                    key = info[0]
                    extraNames = ['layoutCls', 'spacing', 'margins']
                    parts = ["title_key=%r" % key]
                    for i, extra in enumerate(node.args[2:]):
                        if i < len(extraNames):
                            parts.append('%s=%s' % (extraNames[i], _seg(text, starts, extra)))
                    for k in node.keywords:
                        parts.append('%s=%s' % (k.arg, _seg(text, starts, k.value)))
                    rebuilt = "thUiSectionF(%s, %s)" % (
                        _seg(text, starts, node.args[0]), ', '.join(parts))
                    s, e = _node_span(text, starts, node)
                    edits.append((s, e, rebuilt))
                    continue
            # 8) thUiButtonF(parent, tr(...), slot, stretch)
            if fnName == 'thUiButtonF' and len(node.args) >= 2:
                info = _tr_call_infoF(node.args[1], constMap)
                if info is not None and not info[1]:
                    key = info[0]
                    parentExpr = _seg(text, starts, node.args[0])
                    restParts = ["key=%r" % key]
                    names = ['slot', 'stretch']
                    for i, extra in enumerate(node.args[2:]):
                        if i < len(names):
                            restParts.append('%s=%s' % (names[i], _seg(text, starts, extra)))
                    for k in node.keywords:
                        restParts.append('%s=%s' % (k.arg, _seg(text, starts, k.value)))
                    rebuilt = "thUiButtonF(%s, %s)" % (parentExpr, ', '.join(restParts))
                    s, e = _node_span(text, starts, node)
                    edits.append((s, e, rebuilt))
                    continue
            # 9) thUiButtonRowF specs tuples: tr('key') -> 'key'
            if fnName == 'thUiButtonRowF' and len(node.args) >= 2 \
                    and isinstance(node.args[1], (ast.List, ast.Tuple)):
                for spec in node.args[1].elts:
                    if isinstance(spec, (ast.Tuple, ast.List)) and spec.elts:
                        info = _tr_call_infoF(spec.elts[0], constMap)
                        if info is not None and not info[1]:
                            s, e = _node_span(text, starts, spec.elts[0])
                            edits.append((s, e, repr(info[0])))
        if edits:
            text = _apply_editsF(text, edits)
            with open(path, 'w', encoding='utf-8', newline='\n') as f:
                f.write(text)


def write_catalogs(alloc):
    os.makedirs(LANG_DIR, exist_ok=True)
    # 移除舊 .ts/.qm 是在成功後由外部處理；這裡只寫 JSON
    for lang in ('zh_TW', 'zh_CN', 'en'):
        data = {}
        for key in sorted(alloc.entries):
            data[key] = alloc.entries[key][lang]
        path = os.path.join(LANG_DIR, '%s.json' % lang)
        with open(path, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write('\n')


def mainF():
    enTs = _load_ts('en.ts')
    zhTs = _load_ts('zh_CN.ts')
    alloc = KeyAllocator(enTs, zhTs)
    files = _py_files()
    print('files with i18n scan:', len(files))
    phase1_rewrite(alloc, files)
    problems, converted = phase2_formatting(alloc, files)
    print('format problems:', len(problems))
    for p in problems:
        print('  PROBLEM', p)
    phase3_bindings(files)
    write_catalogs(alloc)
    # 檢查 catalog 內 key 數
    print('catalog keys:', len(alloc.entries))
    # 列出舊 .ts 有、程式碼已無的舊字串（不進 catalog）
    oldKeys = set(enTs)
    newMsgids = set(e['msgid'] for e in alloc.entries.values())
    stale = sorted(oldKeys - newMsgids)
    print('dropped obsolete ts strings:', len(stale))
    for s in stale:
        print('  STALE', repr(s))
    missing = sorted(newMsgids - oldKeys)
    print('newly added (not in ts):', len(missing))


if __name__ == '__main__':
    mainF()
