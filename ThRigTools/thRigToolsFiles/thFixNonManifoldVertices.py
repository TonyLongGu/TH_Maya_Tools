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

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thFixNonManifoldVertices as fixnm

    fixnm.thFixSelectedNonManifoldVerticesF()          # 用目前選取＋預設容差
    fixnm.thFixSelectedNonManifoldVerticesF(tolerance=1e-5)

也可以直接拖進 Maya，或把本檔內容貼進 Script Editor 執行
（檔案最後有 ``__main__`` 入口，會處理目前選取的 mesh）。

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

import math
import re

import maya.api.OpenMaya as om
import maya.cmds as cmds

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
            failed_reason = "%s（%s）" % ("polyMergeVertex 失敗", exc)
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
                failed_reason = "候選合併後未改善且無法還原：%s" % exc
            rejected_candidates.append(list(target))
            skipped_signatures.add(target_signature)
            if verbose:
                print("[FixNonManifold] %s：候選 %s 合併後非流形未下降"
                      "（%d → %d），已還原、不保留。" % (
                          display, "、".join("vtx[%d]" % vid for vid in target),
                          nm_before_count, len(nm_after_list)))
            continue

        merged_clusters.append(list(target))
        merged_vertex_ids.extend(target)
        if verbose:
            print("[FixNonManifold] %s：合併重複頂點 %s（%d → %d 個頂點，"
                  "非流形 %d → %d）" % (
                      display, "、".join("vtx[%d]" % vid for vid in target),
                      v_before, counts_after["vertices"],
                      nm_before_count, len(nm_after_list)))

    after_counts = _counts(shape)
    after_nm_v = _non_manifold_vertices(shape)
    after_nm_e = _non_manifold_edges(shape)
    uv_sets_after, color_sets_after = _uv_and_color_sets(shape)

    changed = after_counts["vertices"] != before_counts["vertices"]
    if changed and skin_clusters:
        history_note = "mesh 有 skinCluster（%s）：頂點合併由 Maya 處理權重，請確認影響範圍。" % (
            "、".join(skin_clusters))
    elif changed and had_history:
        history_note = "mesh 有建構歷史（共 %d 個節點）：合併已用 ch=False，請確認歷史節點仍正常。" % (
            len(history))

    if uv_sets_before != uv_sets_after:
        history_note = ((history_note + " ") if history_note else "") + (
            "注意：UV set 由 %s 變成 %s。" % (uv_sets_before, uv_sets_after))
    if color_sets_before != color_sets_after:
        history_note = ((history_note + " ") if history_note else "") + (
            "注意：color set 由 %s 變成 %s。" % (color_sets_before, color_sets_after))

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
        print("[FixNonManifold] %s：沒有非流形頂點，乾淨，未修改。" % name)
        return
    if stats["changed"]:
        print("[FixNonManifold] %s：已合併 %d 組重複頂點（移除 %d 個重複頂點）；"
              "頂點 %d → %d、面 %d → %d、邊 %d → %d。" % (
                  name, len(stats["merged_clusters"]),
                  stats["vertices_before"] - stats["vertices_after"],
                  stats["vertices_before"], stats["vertices_after"],
                  stats["faces_before"], stats["faces_after"],
                  stats["edges_before"], stats["edges_after"]))
    else:
        print("[FixNonManifold] %s：有 %d 個非流形頂點，但沒有座標重複的聚類，未修改。" % (
            name, len(stats["nonmanifold_vertices_before"])))
    if stats["nonmanifold_vertices_after"]:
        print("[FixNonManifold] %s：合併後仍殘留 %d 個非流形頂點：%s%s" % (
            name, len(stats["nonmanifold_vertices_after"]),
            "、".join("vtx[%d]" % vid for vid in stats["nonmanifold_vertices_after"]),
            ("（剩餘非流形邊：%s）" % "、".join("edge[%d]" % eid for eid in stats["nonmanifold_edges_after"]))
            if stats["nonmanifold_edges_after"] else ""))
        print("[FixNonManifold] %s：殘留的非流形不是重複頂點造成，未自動刪面或 cleanup。" % name)
    elif stats["nonmanifold_edges_after"]:
        print("[FixNonManifold] %s：仍殘留 %d 個非流形邊：%s；未自動刪面或 cleanup。" % (
            name, len(stats["nonmanifold_edges_after"]),
            "、".join("edge[%d]" % eid for eid in stats["nonmanifold_edges_after"])))
    else:
        print("[FixNonManifold] %s：修復後 nonManifoldVertices=0、nonManifoldEdges=0。" % name)
    if stats["uv_sets"] or stats["color_sets"]:
        print("[FixNonManifold] %s：UV set=%s、color set=%s。" % (
            name, stats["uv_sets"], stats["color_sets"]))
    if stats.get("rejected_candidates"):
        print("[FixNonManifold] %s：已略過 %d 組合併後未改善的重複候選（已還原）。" % (
            name, len(stats["rejected_candidates"])))
    if stats["note"]:
        print("[FixNonManifold] %s：%s" % (name, stats["note"]))
    if stats["error"]:
        print("[FixNonManifold] %s：錯誤：%s" % (name, stats["error"]))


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
        cmds.warning("[FixNonManifold] 沒有選取任何物件。請先選取要檢查的 poly mesh（transform 或 shape）。")
        return []

    shapes, non_mesh = _resolve_shapes(selection)
    if non_mesh:
        cmds.warning("[FixNonManifold] 選取裡有非 poly mesh 節點，已略過：%s" % "、".join(non_mesh))
    if not shapes:
        cmds.warning("[FixNonManifold] 選取裡沒有 poly mesh，沒有修改場景。"
                     "請選取 mesh transform 或 shape（不是 vtx/face 元件）。")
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
                print("[FixNonManifold] 選取的 %d 個 mesh 都沒有非流形頂點，全部乾淨，未修改場景。" % len(plan))
        elif verbose:
            print("[FixNonManifold] 沒有可合併的重複非流形頂點，未修改場景；"
                  "殘留的非流形請自行判斷是否處理。")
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
                    print("[FixNonManifold] %s：失敗：%s" % (stats["mesh"], exc))
            results.append(stats)
            if verbose:
                _print_mesh_report(stats)
    finally:
        cmds.undoInfo(closeChunk=True)

    if verbose:
        changed = [r for r in results if r.get("changed")]
        residual = [r for r in results if r.get("nonmanifold_vertices_after")]
        print("[FixNonManifold] 完成：%d 個 mesh，其中 %d 個已修改、%d 個仍有非流形頂點。"
              "可用 Ctrl+Z 一次還原。" % (len(results), len(changed), len(residual)))
    return results


if __name__ == "__main__":
    thFixSelectedNonManifoldVerticesF()
