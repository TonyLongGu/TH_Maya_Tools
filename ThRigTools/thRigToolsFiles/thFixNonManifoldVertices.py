# -*- coding:utf-8 -*-
r"""修復非流形頂點（non-manifold vertices）中由重複頂點造成的問題。

Sculpt 在非流形網格上會報
``Sculpting cannot be performed on non-manifold geometry``。
實際案例 ``SKM_MHC_Hinako_V3_FaceMesh1`` 有 3 個非流形頂點
（vtx[25518]、vtx[25520]、vtx[25523]），三者座標與 UV 完全相同；
用 ``polyMergeVertex`` 把重複頂點合併後，nonManifoldVertices 與
nonManifoldEdges 都歸零，面數不變、UV set／color set 保留。

這支腳本會在非流形頂點本身與其 one-ring 鄰居（相鄰面的所有頂點）中，
找出座標在容差內重複的聚類，再擴大到整個 mesh 中同座標的重複頂點，
一起用 polyMergeVertex 合併；每次合併後都會
檢查非流形頂點數是否下降、面數是否不變，沒改善就立即還原該次合併。
不刪面、不刪邊、不執行破壞性 cleanup。合併後若仍有其他非流形
（例如 bowtie／lamina 這類不是重複頂點造成的），只回報剩餘數量與編號，
留給主人自行判斷怎麼處理。

用法（Script Editor，Python 分頁）::

    # 直接執行：File > Open Script 開啟本檔後 Ctrl+Enter（Execute）。
    # 不需先載入 TH_Maya_Tools 主工具或手動設定 sys.path；少數情況可先
    # 把工作目錄切到 repo 以讓 fallback 搜尋到 ThRigTools。
    #
    # 或由 Python 匯入（主工具、測試）：
    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thFixNonManifoldVertices as fixnm

    fixnm.thFixSelectedNonManifoldVerticesF()          # 用目前選取＋預設容差
    fixnm.thFixSelectedNonManifoldVerticesF(tolerance=1e-5)

檔案最後有 ``__main__`` 入口，會處理目前選取的 mesh。直接執行時會自動
把 repo 的 ``ThRigTools`` 加入 ``sys.path``；若 i18n 套件仍無法載入，則
退回讀取同套件 ``files/languages`` 的 catalog JSON，訊息維持繁體中文。
正常由主工具以套件匯入時維持原本 i18n 行為，不會觸發 direct-run bootstrap。

行為
----
- 支援目前選取的一或多個 mesh transform／shape；無選取或非 mesh 會顯示訊息。
- 找出所有 non-manifold vertices，把它們本身與 one-ring 鄰居裡座標距離
  <= ``tolerance``（預設 1e-4 cm）的重複聚類用 ``polyMergeVertex(ch=False)``
  合併成 1 個頂點；合併後非流形沒下降或面數改變就還原該次合併。
- 全部修改包在一個 undo chunk 內，按一次 Ctrl+Z 可整批還原；不會自動存檔。
- 合併只會動到頂點，面數不變；UV set／color set 由 Maya 保留，腳本會檢查
  合併前後的名稱並回報是否有變。
- 若 mesh 有 skinCluster 或其他歷史，會在報告中提醒：Maya 合併頂點時會依
  skinCluster 規則處理權重，必要時主人可先確認或移除歷史再做。
- 沒有需要修的 mesh 時只回報乾淨、不改場景。

注意
----
- 重複頂點若帶不同 UV／頂點色，合併後 Maya 只會保留其中一組值；本腳本
  不合併座標不同的點，但若同一聚類的 UV 不同，Maya 的合併結果仍以 Maya
  的規則為準，請在合併後檢查 UV／彩繪。
- 選取裡可能包含非 mesh 物件，會另外列出並略過，不影響其餘 mesh。
"""

from __future__ import annotations

import json
import math
import os
import re
import sys

import maya.api.OpenMaya as om
import maya.cmds as cmds


# ---------------------------------------------------------------- direct-run bootstrap

# Maya Script Editor 直接執行檔案時會以 __name__ == "__main__"、
# __package__ 為 None、co_filename == "<maya console>" 執行，且通常沒有
# __file__；此時要先自行定位 repo 的 ThRigTools 並加進 sys.path，否則
# 下面 from thRigToolsFiles.i18n import tr 會 ModuleNotFoundError。
_TH_DIRECT_RUN = (globals().get("__name__") == "__main__"
                  and not globals().get("__package__"))
_TH_TOOLS_ROOT = None
_TH_SCRIPT_FILE = None
_TH_I18N_FALLBACK = False


def _findSelfScriptFileF():
    """回傳本腳本檔案絕對路徑；Script Editor 直接執行時可能沒有 __file__。"""
    file_name = globals().get("__file__")
    if file_name:
        try:
            if os.path.isfile(file_name):
                return os.path.abspath(file_name)
        except (OSError, TypeError, ValueError):
            pass
    # Maya Script Editor：從最後聚焦的 command executer 取得開啟的檔名。
    try:
        import maya.mel as _mel
        ctrl = _mel.eval(
            "$gLastFocusedCommandExecuter=$gLastFocusedCommandExecuter")
        if ctrl:
            file_name = cmds.cmdScrollFieldExecuter(
                ctrl, query=True, filename=True)
            if file_name and os.path.isfile(file_name):
                return os.path.abspath(file_name)
    except Exception:
        pass
    return None


def _toolsRootFromScriptFileF(file_name):
    if not file_name:
        return None
    try:
        script_path = os.path.abspath(file_name)
    except (OSError, TypeError, ValueError):
        return None
    package_dir = os.path.dirname(script_path)
    if os.path.basename(package_dir).lower() != "thrigtoolsfiles":
        return None
    if not os.path.isdir(os.path.join(package_dir, "i18n")):
        return None
    return os.path.dirname(package_dir)


def _toolsRootFromLoadedModulesF():
    for name, module in list(sys.modules.items()):
        if name != "thRigToolsFiles" and not name.startswith("thRigToolsFiles."):
            continue
        module_file = getattr(module, "__file__", None)
        if not module_file:
            continue
        try:
            folder = os.path.dirname(os.path.abspath(module_file))
        except (OSError, TypeError, ValueError):
            continue
        while folder and folder != os.path.dirname(folder):
            if os.path.basename(folder).lower() == "thrigtoolsfiles":
                if os.path.isdir(os.path.join(folder, "i18n")):
                    return os.path.dirname(folder)
                break
            folder = os.path.dirname(folder)
    return None


def _toolsRootFromSearchPathF():
    """從目前工作目錄與 sys.path 找含 thRigToolsFiles/i18n 的 ThRigTools。"""
    bases = []
    try:
        bases.append(os.getcwd())
    except OSError:
        pass
    bases.extend([p for p in sys.path if p])
    seen = set()
    for base in bases:
        try:
            base_abs = os.path.abspath(base)
        except (OSError, TypeError, ValueError):
            continue
        key = os.path.normcase(base_abs)
        if key in seen:
            continue
        seen.add(key)
        for candidate in (os.path.join(base_abs, "ThRigTools"), base_abs):
            marker = os.path.join(
                candidate, "thRigToolsFiles", "i18n", "__init__.py")
            script = os.path.join(
                candidate, "thRigToolsFiles", "thFixNonManifoldVertices.py")
            if os.path.isfile(marker) and os.path.isfile(script):
                return candidate
    return None


def _pathListedF(path):
    try:
        target = os.path.normcase(os.path.abspath(path))
    except (OSError, TypeError, ValueError):
        return False
    for entry in sys.path:
        if not entry:
            continue
        try:
            if os.path.normcase(os.path.abspath(entry)) == target:
                return True
        except (OSError, TypeError, ValueError):
            continue
    return False


def _loadStandaloneCatalogF(script_file):
    folders = []
    if script_file:
        try:
            script_dir = os.path.dirname(os.path.abspath(script_file))
        except (OSError, TypeError, ValueError):
            script_dir = None
        if script_dir:
            folders.append(os.path.join(script_dir, "files", "languages"))
            parent = os.path.dirname(script_dir)
            folders.append(os.path.join(
                parent, "thRigToolsFiles", "files", "languages"))
    root = _TH_TOOLS_ROOT or _toolsRootFromSearchPathF()
    if root:
        folders.append(os.path.join(
            root, "thRigToolsFiles", "files", "languages"))
    seen = set()
    for folder in folders:
        key = os.path.normcase(os.path.abspath(folder))
        if key in seen:
            continue
        seen.add(key)
        for lang in ("zh_TW", "zh_CN"):
            path = os.path.join(folder, "%s.json" % lang)
            try:
                with open(path, "r", encoding="utf-8") as handle:
                    data = json.load(handle)
            except (OSError, ValueError):
                continue
            if isinstance(data, dict):
                catalog = {
                    str(k): str(v) for k, v in data.items()
                    if isinstance(v, str)
                }
                if catalog:
                    return catalog
    return {}


_STANDALONE_PARAM_RE = re.compile(
    r"\{([A-Za-z_][A-Za-z0-9_]*)(?:!([rsa]))?(?::([^{}]*))?\}")


def _makeStandaloneTrF(script_file):
    """i18n 套件載不到時的後備翻譯：直接讀 catalog JSON（預設 zh_TW）。"""
    catalog = _loadStandaloneCatalogF(script_file)

    def trStandaloneF(key, **params):
        if not isinstance(key, str):
            key = str(key)
        template = catalog.get(key, key)
        if not params:
            return template

        def repl(match):
            name, conv, spec = match.group(1), match.group(2), match.group(3)
            if name not in params:
                return match.group(0)
            value = params[name]
            if callable(value):
                value = value()
            if conv == "r":
                value = repr(value)
            elif conv == "s":
                value = str(value)
            elif conv == "a":
                value = ascii(value)
            try:
                return format(value, spec or "")
            except (TypeError, ValueError):
                return str(value)

        return _STANDALONE_PARAM_RE.sub(repl, template)

    return trStandaloneF


if _TH_DIRECT_RUN:
    _found_script = _findSelfScriptFileF()
    _candidate_roots = (
        _toolsRootFromScriptFileF(_found_script),
        _toolsRootFromLoadedModulesF(),
        _toolsRootFromSearchPathF(),
    )
    for _candidate_root in _candidate_roots:
        if _candidate_root:
            _TH_TOOLS_ROOT = _candidate_root
            break
    if _TH_TOOLS_ROOT and not _pathListedF(_TH_TOOLS_ROOT):
        sys.path.insert(0, _TH_TOOLS_ROOT)
    if _found_script is None and _TH_TOOLS_ROOT:
        _candidate_script = os.path.join(
            _TH_TOOLS_ROOT, "thRigToolsFiles", "thFixNonManifoldVertices.py")
        if os.path.isfile(_candidate_script):
            _found_script = _candidate_script
    _TH_SCRIPT_FILE = _found_script
else:
    _script = globals().get("__file__")
    if _script:
        try:
            _TH_SCRIPT_FILE = os.path.abspath(_script)
        except (OSError, TypeError, ValueError):
            _TH_SCRIPT_FILE = None

try:
    from .i18n import tr
except ImportError:
    try:
        from thRigToolsFiles.i18n import tr
    except Exception:
        if not _TH_DIRECT_RUN:
            raise
        tr = _makeStandaloneTrF(_TH_SCRIPT_FILE)
        _TH_I18N_FALLBACK = True

__version__ = "1.0"

#: 判定「座標重複」的預設距離容差（cm）
DEFAULT_TOLERANCE = 1e-4

__all__ = [
    "thFixNonManifoldMeshF",
    "thFixSelectedNonManifoldVerticesF",
    "DEFAULT_TOLERANCE",
]


# ---------------------------------------------------------------- 小工具

def _long_name(node):
    """把節點解析成唯一長路徑；同名無法分辨時回原值。"""
    if not node:
        return node
    try:
        matches = cmds.ls(node, long=True) or []
    except (ValueError, RuntimeError):
        matches = []
    if len(matches) == 1:
        return matches[0]
    return node


def _parse_component_ids(lines):
    """解析 polyInfo 的回傳值成排序後的整數 id list。

    Maya 可能會回傳 "Non-manifold vertices: 1 2 3" 這種文字格式，也可能
    直接回傳元件名稱例如 ["mesh.vtx[25516:25517]", "mesh.vtx[25520]"]；
    兩種都處理，範圍語法 [a:b] 會展開。
    """
    ids = set()
    for line in lines or []:
        line = str(line)
        found_bracket = False
        for bracket in re.findall(r"\[([^\]]*)\]", line):
            found_bracket = True
            for token in bracket.replace(",", " ").split():
                if ":" in token:
                    parts = token.split(":")
                    if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                        start, end = int(parts[0]), int(parts[1])
                        if start <= end:
                            ids.update(range(start, end + 1))
                elif token.isdigit():
                    ids.add(int(token))
        if found_bracket:
            continue
        # 沒有中括號時，取冒號後的純數字（舊式 polyInfo 文字格式）
        if ":" in line:
            tail = line.split(":", 1)[1]
            for token in tail.replace(",", " ").split():
                if token.isdigit():
                    ids.add(int(token))
    return sorted(ids)


def _non_manifold_vertices(shape):
    return _parse_component_ids(cmds.polyInfo(shape, nonManifoldVertices=True))


def _non_manifold_edges(shape):
    return _parse_component_ids(cmds.polyInfo(shape, nonManifoldEdges=True))


def _counts(shape):
    return {
        "vertices": int(cmds.polyEvaluate(shape, vertex=True) or 0),
        "faces": int(cmds.polyEvaluate(shape, face=True) or 0),
        "edges": int(cmds.polyEvaluate(shape, edge=True) or 0),
    }


def _uv_and_color_sets(shape):
    try:
        uv_sets = list(cmds.polyUVSet(shape, query=True, allUVSets=True) or [])
    except Exception:
        uv_sets = []
    try:
        color_sets = list(cmds.polyColorSet(shape, query=True, allColorSets=True) or [])
    except Exception:
        color_sets = []
    return uv_sets, color_sets


def _mesh_points(shape):
    """回傳 mesh 的局部座標點（MPoint list）。"""
    selection = om.MSelectionList()
    selection.add(shape)
    dag = selection.getDagPath(0)
    fn_mesh = om.MFnMesh(dag)
    # 逐一複製成獨立 MPoint，避免 MPointArray 生命週期造成懸空參考
    return [om.MPoint(p) for p in fn_mesh.getPoints(om.MSpace.kObject)]


def _find_duplicate_clusters(points, vertex_ids, tolerance):
    """在指定的 vertex_ids 裡找出座標距離 <= tolerance 的聚類。

    使用空間網格加速；只回傳大小 >= 2 的聚類，依最小頂點編號排序。
    """
    vertex_ids = sorted(set(vertex_ids))
    if len(vertex_ids) < 2:
        return []
    parent = {vid: vid for vid in vertex_ids}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            if ra < rb:
                parent[rb] = ra
            else:
                parent[ra] = rb

    if tolerance <= 0.0:
        by_key = {}
        for vid in vertex_ids:
            p = points[vid]
            key = (p.x, p.y, p.z)
            if key in by_key:
                union(by_key[key], vid)
            else:
                by_key[key] = vid
    else:
        tol2 = tolerance * tolerance
        cells = {}
        for vid in vertex_ids:
            p = points[vid]
            key = (int(math.floor(p.x / tolerance)),
                   int(math.floor(p.y / tolerance)),
                   int(math.floor(p.z / tolerance)))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        for other in cells.get((key[0] + dx, key[1] + dy, key[2] + dz), ()):
                            q = points[other]
                            ddx, ddy, ddz = p.x - q.x, p.y - q.y, p.z - q.z
                            if ddx * ddx + ddy * ddy + ddz * ddz <= tol2:
                                union(other, vid)
            cells.setdefault(key, []).append(vid)

    grouped = {}
    for vid in vertex_ids:
        grouped.setdefault(find(vid), []).append(vid)
    clusters = [sorted(members) for members in grouped.values() if len(members) >= 2]
    clusters.sort(key=lambda members: members[0])
    return clusters


def _one_ring_vertices(shape, vertex_ids):
    """回傳指定頂點本身與其相鄰面所有頂點（one-ring）的編號。"""
    seeds = set(vertex_ids)
    if not seeds:
        return []
    selection = om.MSelectionList()
    selection.add(shape)
    dag = selection.getDagPath(0)
    fn_mesh = om.MFnMesh(dag)
    local = set(seeds)
    it = om.MItMeshVertex(dag)
    while not it.isDone():
        vid = it.index()
        if vid in seeds:
            for face_id in it.getConnectedFaces():
                local.update(fn_mesh.getPolygonVertices(face_id))
        it.next()
    return sorted(local)


def _expand_to_all_coincident(points, cluster, tolerance):
    """把局部聚類擴大成整個 mesh 中與其成員同座標的所有重複頂點。

    像 vtx[25520] 的非流形 one-ring 裡可能只先看到 vtx[25518]，
    但同座標的 vtx[25523] 不在 one-ring 內；一起合併才能真正只留 1 個點。
    """
    members = set(cluster)
    checked = set()
    tol2 = tolerance * tolerance
    while True:
        pending = [vid for vid in members if vid not in checked]
        if not pending:
            break
        for vid in pending:
            checked.add(vid)
            p = points[vid]
            for other, q in enumerate(points):
                if other in members:
                    continue
                if tolerance <= 0.0:
                    hit = (p.x == q.x and p.y == q.y and p.z == q.z)
                else:
                    ddx, ddy, ddz = p.x - q.x, p.y - q.y, p.z - q.z
                    hit = ddx * ddx + ddy * ddy + ddz * ddz <= tol2
                if hit:
                    members.add(other)
    return sorted(members)


def _find_local_candidate_clusters(shape, points, nonmanifold_ids, tolerance):
    """在非流形頂點與其 one-ring 鄰居中找座標重複的候選聚類。

    局部找到聚類後會再擴大到整個 mesh 中同座標的重複頂點；
    含非流形頂點本身的聚類排前面，其餘依最小頂點編號排序。
    """
    if not nonmanifold_ids:
        return []
    local_ids = _one_ring_vertices(shape, nonmanifold_ids)
    clusters = _find_duplicate_clusters(points, local_ids, tolerance)
    expanded = []
    seen = set()
    for cluster in clusters:
        full = _expand_to_all_coincident(points, cluster, tolerance)
        key = tuple(full)
        if key in seen:
            continue
        seen.add(key)
        expanded.append(full)
    nm_set = set(nonmanifold_ids)
    expanded.sort(key=lambda members: (
        0 if any(vid in nm_set for vid in members) else 1, members[0]))
    return expanded


def _cluster_signature(points, cluster):
    return tuple(sorted(
        (round(points[vid].x, 6), round(points[vid].y, 6), round(points[vid].z, 6))
        for vid in cluster))


def _resolve_shapes(selection):
    """把選取清單解析成 (mesh shape 長名稱 list, 非 mesh 節點 list)。"""
    shapes = []
    non_mesh = []
    seen_shapes = set()
    seen_non_mesh = set()
    for node in selection:
        node_type = cmds.nodeType(node)
        if node_type == "mesh":
            candidates = [node]
        elif node_type == "transform":
            candidates = [s for s in (cmds.listRelatives(
                node, shapes=True, type="mesh", fullPath=True) or [])
                if not cmds.getAttr(s + ".intermediateObject")]
        else:
            candidates = []
        if not candidates:
            if node not in seen_non_mesh:
                seen_non_mesh.add(node)
                non_mesh.append(node)
            continue
        for shape in candidates:
            shape = _long_name(shape)
            if shape not in seen_shapes:
                seen_shapes.add(shape)
                shapes.append(shape)
    return shapes, non_mesh


def _mesh_display_name(shape):
    transform = cmds.listRelatives(shape, parent=True, fullPath=True) or []
    if transform:
        return transform[0]
    return shape


# ---------------------------------------------------------------- 核心操作

def _merge_clusters_on_mesh(shape, tolerance, verbose=True):
    """在單一 mesh 上合併座標重複的非流形頂點，回傳統計 dict。"""
    shape = _long_name(shape)
    display = _mesh_display_name(shape)
    before_counts = _counts(shape)
    before_nm_v = _non_manifold_vertices(shape)
    before_nm_e = _non_manifold_edges(shape)
    uv_sets_before, color_sets_before = _uv_and_color_sets(shape)

    history = cmds.listHistory(shape) or []
    skin_clusters = cmds.ls(history, type="skinCluster") or []
    had_history = len([h for h in history if h != shape]) > 0

    merged_clusters = []
    merged_vertex_ids = []
    rejected_candidates = []
    failed_reason = None
    skipped_signatures = set()
    history_note = None

    while True:
        nm_v = _non_manifold_vertices(shape)
        if not nm_v:
            break
        points = _mesh_points(shape)
        clusters = _find_local_candidate_clusters(shape, points, nm_v, tolerance)
        target = None
        target_signature = None
        for cluster in clusters:
            signature = _cluster_signature(points, cluster)
            if signature in skipped_signatures:
                continue
            target = cluster
            target_signature = signature
            break
        if target is None:
            break

        counts_now = _counts(shape)
        v_before = counts_now["vertices"]
        f_before = counts_now["faces"]
        nm_before_count = len(nm_v)
        components = ["%s.vtx[%d]" % (shape, vid) for vid in target]
        merge_distance = tolerance if tolerance > 0.0 else 1e-6
        try:
            cmds.polyMergeVertex(components, ch=False, distance=merge_distance)
        except Exception as exc:
            failed_reason = tr('fixnm.message.polymerge_failed', p0=exc)
            skipped_signatures.add(target_signature)
            continue

        counts_after = _counts(shape)
        nm_after_list = _non_manifold_vertices(shape)
        valid = (counts_after["vertices"] < v_before
                 and counts_after["faces"] == f_before
                 and len(nm_after_list) < nm_before_count)
        if not valid:
            try:
                cmds.undo()
            except Exception as exc:
                failed_reason = tr('fixnm.message.candidate_merge_failed_restore', p0=exc)
            rejected_candidates.append(list(target))
            skipped_signatures.add(target_signature)
            if verbose:
                print(tr('fixnm.message.msg_16',
                         p0=display,
                         p1="、".join("vtx[%d]" % vid for vid in target),
                         p2=nm_before_count, p3=len(nm_after_list)))
            continue

        merged_clusters.append(list(target))
        merged_vertex_ids.extend(target)
        if verbose:
            print(tr('fixnm.message.msg_12',
                     p0=display,
                     p1="、".join("vtx[%d]" % vid for vid in target),
                     p2=v_before, p3=counts_after["vertices"],
                     p4=nm_before_count, p5=len(nm_after_list)))

    after_counts = _counts(shape)
    after_nm_v = _non_manifold_vertices(shape)
    after_nm_e = _non_manifold_edges(shape)
    uv_sets_after, color_sets_after = _uv_and_color_sets(shape)

    changed = after_counts["vertices"] != before_counts["vertices"]
    if changed and skin_clusters:
        history_note = tr('fixnm.message.skincluster_history_note',
                          p0="、".join(skin_clusters))
    elif changed and had_history:
        history_note = tr('fixnm.message.construction_history_note',
                          p0=len(history))

    if uv_sets_before != uv_sets_after:
        history_note = ((history_note + " ") if history_note else "") + (
            tr('fixnm.message.uv_sets_changed_note',
               p0=uv_sets_before, p1=uv_sets_after))
    if color_sets_before != color_sets_after:
        history_note = ((history_note + " ") if history_note else "") + (
            tr('fixnm.message.color_sets_changed_note',
               p0=color_sets_before, p1=color_sets_after))

    stats = {
        "mesh": display,
        "shape": shape,
        "changed": changed,
        "tolerance": tolerance,
        "vertices_before": before_counts["vertices"],
        "vertices_after": after_counts["vertices"],
        "faces_before": before_counts["faces"],
        "faces_after": after_counts["faces"],
        "edges_before": before_counts["edges"],
        "edges_after": after_counts["edges"],
        "nonmanifold_vertices_before": before_nm_v,
        "nonmanifold_vertices_after": after_nm_v,
        "nonmanifold_edges_before": before_nm_e,
        "nonmanifold_edges_after": after_nm_e,
        "merged_clusters": merged_clusters,
        "merged_vertices": merged_vertex_ids,
        "rejected_candidates": rejected_candidates,
        "uv_sets": uv_sets_after,
        "color_sets": color_sets_after,
        "skin_clusters": skin_clusters,
        "had_history": had_history,
        "note": history_note,
        "error": failed_reason,
    }
    return stats


def thFixNonManifoldMeshF(mesh, tolerance=DEFAULT_TOLERANCE, verbose=True):
    """修復單一 mesh（transform 或 shape），回傳統計 dict。

    會自行開一個 undo chunk；若不想分開 undo，請用
    ``thFixSelectedNonManifoldVerticesF`` 一次處理多個選取。
    """
    tolerance = float(tolerance)
    if tolerance < 0.0:
        raise ValueError("tolerance 不能是負數，收到 %r" % (tolerance,))
    shape = _long_name(mesh)
    if not shape or not cmds.objExists(shape):
        raise RuntimeError("找不到 mesh：%s" % mesh)
    node_type = cmds.nodeType(shape)
    if node_type == "transform":
        shapes, _ = _resolve_shapes([shape])
        if not shapes:
            raise RuntimeError("選取的 transform 沒有 poly mesh shape：%s" % mesh)
        shape = shapes[0]
    elif node_type != "mesh":
        raise RuntimeError("不是 mesh：%s（%s）" % (mesh, node_type))

    nm_before = _non_manifold_vertices(shape)
    points = _mesh_points(shape)
    clusters = (_find_local_candidate_clusters(shape, points, nm_before, tolerance)
                if nm_before else [])
    if not clusters:
        stats = _merge_clusters_on_mesh(shape, tolerance, verbose=verbose)
        if verbose:
            _print_mesh_report(stats)
        return stats

    cmds.undoInfo(openChunk=True, chunkName="fixNonManifoldVertices")
    try:
        stats = _merge_clusters_on_mesh(shape, tolerance, verbose=verbose)
    finally:
        cmds.undoInfo(closeChunk=True)
    if verbose:
        _print_mesh_report(stats)
    return stats


def _print_mesh_report(stats):
    name = stats["mesh"]
    if not stats["nonmanifold_vertices_before"]:
        print(tr('fixnm.message.msg_3', p0=name))
        return
    if stats["changed"]:
        print(tr('fixnm.message.msg_4',
                 p0=name, p1=len(stats["merged_clusters"]),
                 p2=stats["vertices_before"] - stats["vertices_after"],
                 p3=stats["vertices_before"], p4=stats["vertices_after"],
                 p5=stats["faces_before"], p6=stats["faces_after"],
                 p7=stats["edges_before"], p8=stats["edges_after"]))
    else:
        print(tr('fixnm.message.msg_5',
                 p0=name, p1=len(stats["nonmanifold_vertices_before"])))
    if stats["nonmanifold_vertices_after"]:
        print(tr('fixnm.message.msg_6',
                 p0=name, p1=len(stats["nonmanifold_vertices_after"]),
                 p2="、".join("vtx[%d]" % vid for vid in stats["nonmanifold_vertices_after"]),
                 p3=(tr('fixnm.message.remaining_nonmanifold_edges',
                        p0="、".join("edge[%d]" % eid for eid in stats["nonmanifold_edges_after"]))
                     if stats["nonmanifold_edges_after"] else "")))
        print(tr('fixnm.message.msg_7', p0=name))
    elif stats["nonmanifold_edges_after"]:
        print(tr('fixnm.message.msg_13',
                 p0=name, p1=len(stats["nonmanifold_edges_after"]),
                 p2="、".join("edge[%d]" % eid for eid in stats["nonmanifold_edges_after"])))
    else:
        print(tr('fixnm.message.msg_14', p0=name))
    if stats["uv_sets"] or stats["color_sets"]:
        print(tr('fixnm.message.uv_color_sets_report',
                  p0=name, p1=stats["uv_sets"], p2=stats["color_sets"]))
    if stats.get("rejected_candidates"):
        print(tr('fixnm.message.msg_8',
                 p0=name, p1=len(stats["rejected_candidates"])))
    if stats["note"]:
        print(tr('fixnm.message.note_line', p0=name, p1=stats["note"]))
    if stats["error"]:
        print(tr('fixnm.message.msg_9', p0=name, p1=stats["error"]))


def thFixSelectedNonManifoldVerticesF(tolerance=DEFAULT_TOLERANCE, verbose=True):
    """修復目前選取的一或多個 mesh 上由重複座標造成的非流形頂點。

    回傳每個 mesh 一份統計 dict 的 list（同 ``thFixNonManifoldMeshF``）。
    整批修改包在同一個 undo chunk 裡，按一次 Ctrl+Z 就全部還原。
    沒有選取、沒有 mesh、或所選 mesh 都乾淨時不會開 undo chunk、不改場景。
    """
    tolerance = float(tolerance)
    if tolerance < 0.0:
        raise ValueError("tolerance 不能是負數，收到 %r" % (tolerance,))

    selection = cmds.ls(selection=True, long=True) or []
    if not selection:
        cmds.warning(tr('fixnm.message.msg_1'))
        return []

    shapes, non_mesh = _resolve_shapes(selection)
    if non_mesh:
        cmds.warning(tr('fixnm.message.msg_10', p0="、".join(non_mesh)))
    if not shapes:
        cmds.warning(tr('fixnm.message.msg_2'))
        return []

    # 先做不修改場景的預檢，全部都不用修時不開 undo chunk、不動場景
    plan = []
    need_fix = False
    for shape in shapes:
        nm_v = _non_manifold_vertices(shape)
        points = _mesh_points(shape)
        clusters = (_find_local_candidate_clusters(shape, points, nm_v, tolerance)
                    if nm_v else [])
        plan.append((shape, nm_v, clusters))
        if clusters:
            need_fix = True

    if not need_fix:
        any_nm = any(nm_v for _, nm_v, _ in plan)
        if not any_nm:
            if verbose:
                print(tr('fixnm.message.msg_17', p0=len(plan)))
        elif verbose:
            print(tr('fixnm.message.msg_15'))
        # 仍然回傳統計方便呼叫端檢查
        results = []
        for shape, nm_v, _ in plan:
            # 預檢已確認沒有可合併的聚類；這裡只整理統計，不會改動 mesh
            plan_stats = _merge_clusters_on_mesh(shape, tolerance, verbose=False)
            results.append(plan_stats)
            if verbose:
                _print_mesh_report(plan_stats)
        return results

    results = []
    cmds.undoInfo(openChunk=True, chunkName="fixNonManifoldVertices")
    try:
        for shape, _nm_v, _clusters in plan:
            try:
                stats = _merge_clusters_on_mesh(shape, tolerance, verbose=verbose)
            except Exception as exc:
                # 單一 mesh 失敗不影響其他 mesh
                stats = {
                    "mesh": _mesh_display_name(shape),
                    "shape": shape,
                    "changed": False,
                    "tolerance": tolerance,
                    "vertices_before": 0,
                    "vertices_after": 0,
                    "faces_before": 0,
                    "faces_after": 0,
                    "edges_before": 0,
                    "edges_after": 0,
                    "nonmanifold_vertices_before": [],
                    "nonmanifold_vertices_after": [],
                    "nonmanifold_edges_before": [],
                    "nonmanifold_edges_after": [],
                    "merged_clusters": [],
                    "merged_vertices": [],
                    "rejected_candidates": [],
                    "uv_sets": [],
                    "color_sets": [],
                    "skin_clusters": [],
                    "had_history": False,
                    "note": None,
                    "error": str(exc),
                }
                if verbose:
                    print(tr('fixnm.message.msg_18',
                             p0=stats["mesh"], p1=exc))
            results.append(stats)
            if verbose:
                _print_mesh_report(stats)
    finally:
        cmds.undoInfo(closeChunk=True)

    if verbose:
        changed = [r for r in results if r.get("changed")]
        residual = [r for r in results if r.get("nonmanifold_vertices_after")]
        print(tr('fixnm.message.msg_11',
                 p0=len(results), p1=len(changed), p2=len(residual)))
    return results


if __name__ == "__main__":
    thFixSelectedNonManifoldVerticesF()
