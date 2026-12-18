# -*- coding:utf-8 -*-
r"""髮片（hair cards）→ 單條置中 NURBS 曲線的核心演算法。

這個檔案只做幾何與場景操作，介面在 ``thHairCard2CurveUI.py``；
演算法本身移植自已驗證過的單檔工具（Maya 2027：13 個髮片 mesh、566 條曲線，
0 條自我交叉／折返，離卡面最大 0.51 單位），數學與門檻值都沒有改。

用途
----
每一張卡片（mesh 上獨立的 shell）抽出一條沿卡片走向、位於卡片中心的曲線。
輸出命名 ``<prefix>_guide_##``，集中在 ``<mesh 名>_NURBS_grp`` 群組裡。
這些曲線可以直接餵給 XGen Interactive Groom 的 Guide modifier
（Attribute Editor → Use Selected Curve as Guide）。

用法（Script Editor，Python 分頁）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thHairCard2Curve as h2c

    h2c.thConvertSelectedHairCardsF()          # 用目前選取＋預設值
    h2c.thConvertSelectedHairCardsF(samples=12, min_len=3.0, orient="y",
                                    scalp="SCALP_grow")

參數
----
samples  每條曲線的點數（CV 數，預設 12）
min_len  短於此長度（場景單位）的卡片直接跳過，預設 3.0，設 0 就全收
orient   髮根方向：``"y"``＝Y 較高的一端當根（預設）、``"scalp"``＝離 scalp
         近的一端、``"none"``＝保持幾何推導的順序
scalp    給 ``orient="scalp"`` 用的生長面物件名稱（預設 ``SCALP_grow``）
prefix   指定檔名前綴；None ＝ 用 mesh 名第一個底線前的字
         （``Bangs02_lod0_mesh`` → ``Bangs02``）
group    指定輸出群組；None ＝ ``<mesh 名>_NURBS_grp``
verbose  印出進度與每張 mesh 的摘要

原理（為什麼不能只取中點）
--------------------------
扁平卡片：對每個頂點算「離邊界最遠」的深度，最深的一圈就是中軸，再沿截面取質心。
只取頂點平均會貼在頂點密的那一側，卡片一側加密（XGen 匯出的卡片很常見）曲線
就會偏掉；中軸法吃的是拓撲距離，不受頂點分佈影響。

管狀卡片（三角截面、只有兩端是邊界）：深度最大處會落在中段截面上，中軸法會退化
成一圈或一條短線（管子的「最深處」不是一條沿管長的軸），所以改用
「主軸切片質心」：沿卡片最長軸（共變異數矩陣最大特徵向量）切層、每層取質心。

兩者用「曲線長度是否達到卡片對角 55%」自動切換，不需要使用者判斷卡片類型；
主軸法的結果如果比中軸法長，也會改用主軸法（管狀卡片的中軸線通常短於對角 55%）。

不做的事
--------
* 不刪除或修改原髮片 mesh／材質，只在場景新增輸出群組與 NURBS 曲線。
* 不改選取以外的物件；端點選取入口只變更目前的選取。
* 不 import ``rig``／Qt／PySide；本核心維持可獨立於 UI 使用。
"""

from __future__ import annotations

import math
from collections import defaultdict, deque

import maya.api.OpenMaya as om
import maya.cmds as cmds

try:
    from .i18n import tr
except ImportError:  # pragma: no cover - 以頂層模組載入時
    from thRigToolsFiles.i18n import tr

try:
    import numpy as np
except Exception:                                        # Maya 一定有 numpy，保險用
    np = None

__version__ = "1.0"

#: 介面與核心共用的預設值（UI 一律從這裡讀，避免兩邊各寫一份）
DEFAULT_SAMPLES = 12
DEFAULT_MIN_LEN = 3.0
DEFAULT_ORIENT = "y"
DEFAULT_SCALP = "SCALP_grow"

#: 曲線端點選取用的端點代號（UI 與核心共用）
CURVE_END_HEAD = "head"
CURVE_END_TAIL = "tail"

__all__ = [
    'thConvertHairCardMeshF',
    'thConvertSelectedHairCardsF',
    'thGetCurveEndpointIndexF',
    'thFindCurveShapesF',
    'thSelectCurveEndpointCVsF',
    'DEFAULT_SAMPLES',
    'DEFAULT_MIN_LEN',
    'DEFAULT_ORIENT',
    'DEFAULT_SCALP',
    'CURVE_END_HEAD',
    'CURVE_END_TAIL',
]


# ---------------------------------------------------------------- 幾何小工具

def _length(points):
    total = 0.0
    for i in range(1, len(points)):
        total += (points[i] - points[i - 1]).length()
    return total


def _resample(points, count):
    """依弧長重新取樣成 count 點。"""
    count = int(count)
    if count < 2:
        raise ValueError("samples 至少要有 2 點，收到 %r" % (count,))
    if not points:
        raise ValueError("無法重新取樣空的路徑")
    if len(points) == 1:
        return [om.MVector(points[0]) for _ in range(count)]
    cumulative = [0.0]
    for i in range(1, len(points)):
        cumulative.append(cumulative[-1] + (points[i] - points[i - 1]).length())
    total = cumulative[-1]
    if total <= 1e-9:
        return [om.MVector(points[0]) for _ in range(count)]
    out = []
    j = 0
    for i in range(count):
        target = total * i / (count - 1.0)
        while j < len(cumulative) - 2 and cumulative[j + 1] < target:
            j += 1
        span = cumulative[j + 1] - cumulative[j]
        f = 0.0 if span <= 1e-12 else (target - cumulative[j]) / span
        out.append(om.MVector(points[j] * (1.0 - f) + points[j + 1] * f))
    return out


def _bbox_diagonal(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    zs = [p[2] for p in points]
    return math.sqrt((max(xs) - min(xs)) ** 2
                     + (max(ys) - min(ys)) ** 2
                     + (max(zs) - min(zs)) ** 2)


# ---------------------------------------------------------------- mesh 讀取

def _read_mesh(shape):
    """回傳 (世界座標點陣列, [(v0, v1, 是否邊界邊), ...])"""
    selection = om.MSelectionList()
    selection.add(shape)
    dag = selection.getDagPath(0)
    fn_mesh = om.MFnMesh(dag)
    points = [om.MVector(p) for p in fn_mesh.getPoints(om.MSpace.kWorld)]
    edges = []
    it = om.MItMeshEdge(dag)
    while not it.isDone():
        edges.append((it.vertexId(0), it.vertexId(1), it.onBoundary()))
        it.next()
    return points, edges


def _split_shells(vertex_count, edges):
    """用 union-find 把頂點分群 = 一張一張卡片。"""
    parent = list(range(vertex_count))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    used = set()
    for a, b, _ in edges:
        used.add(a)
        used.add(b)
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    shells = defaultdict(set)
    for v in used:
        shells[find(v)].add(v)
    return list(shells.values())


def _bfs(start, adjacency):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for n in adjacency.get(v, ()):
            if n not in dist:
                dist[n] = dist[v] + 1
                queue.append(n)
    return dist


def _order_path(comp, adjacency):
    """把一群頂點排成一條鏈（先找兩端，再取最短路徑）。"""
    sub = {v: [n for n in adjacency.get(v, ()) if n in comp] for v in comp}
    ends = [v for v, ns in sub.items() if len(ns) <= 1]
    start = ends[0] if ends else next(iter(comp))
    far = max(_bfs(start, sub), key=_bfs(start, sub).get)
    dist = _bfs(far, sub)
    other = max(dist, key=dist.get)
    previous = {other: None}
    queue = deque([other])
    while queue:
        v = queue.popleft()
        if v == far:
            break
        for n in sub.get(v, ()):
            if n not in previous:
                previous[n] = v
                queue.append(n)
    path = []
    v = far
    while v is not None:
        path.append(v)
        v = previous.get(v)
    return path


def _cross_section_centers(points, shell_vertices, path, radius):
    """把鏈上每一點拉回卡片截面中心（避免貼在單邊）。"""
    ordered = sorted(shell_vertices)
    out = []
    for idx in path:
        base = points[idx]
        acc = om.MVector()
        count = 0
        for v in ordered:
            if (points[v] - base).length() <= radius:
                acc += points[v]
                count += 1
        out.append(acc / count if count else base)
    return out


def _principal_axis_line(points, shell_vertices, samples, mean_edge):
    """主軸切片：沿卡片最長軸分層，每層取質心。管狀 / 退化卡片用。"""
    if np is None or len(shell_vertices) < 4:
        return None
    ordered = sorted(shell_vertices)
    arr = np.array([[points[v].x, points[v].y, points[v].z] for v in ordered])
    center = arr.mean(axis=0)
    delta = arr - center
    values, vectors = np.linalg.eigh(delta.T.dot(delta))
    axis = vectors[:, int(np.argmax(values))]
    t = delta.dot(axis)
    span = float(t.max() - t.min())
    if span < 1e-6:
        return None
    step = max(mean_edge * 0.8, span / 24.0)
    bins = int(max(4, min(32, round(span / step))))
    index = np.clip(((t - t.min()) / span * (bins - 1)).round().astype(int), 0, bins - 1)
    rows = []
    for b in range(bins):
        mask = index == b
        if mask.any():
            rows.append(om.MVector(*arr[mask].mean(axis=0)))
    if len(rows) < 2:
        return None
    rows.sort(key=lambda p: (p - om.MVector(*center)) * om.MVector(*axis))
    return _resample(rows, samples)


def _average_chains(chains, samples=12):
    """把多條中軸鏈平均成一條。

    各鏈長度可能不同：先各自依弧長重取樣成同樣點數、方向對齊後再逐點平均，
    每個位置都有所有鏈覆蓋，不會像舊版只除以鏈數而讓尾端往原點縮／折返。
    """
    if not chains:
        return []
    target = max(2, int(samples))
    resampled = [_resample(chain, target) for chain in chains]
    base = resampled[0]
    aligned = [base]
    for other in resampled[1:]:
        direct = ((other[0] - base[0]).length()
                  + (other[-1] - base[-1]).length())
        flipped = ((other[-1] - base[0]).length()
                   + (other[0] - base[-1]).length())
        aligned.append(list(reversed(other)) if flipped < direct else other)
    acc = []
    for index in range(target):
        point = om.MVector()
        for chain in aligned:
            point += chain[index]
        acc.append(point / len(aligned))
    return _resample(acc, target)


def _centerline(points, edges, shell_vertices, samples=12):
    adjacency = defaultdict(list)
    boundary = set()
    local_edges = []
    for a, b, on_boundary in edges:
        if a in shell_vertices and b in shell_vertices:
            adjacency[a].append(b)
            adjacency[b].append(a)
            local_edges.append((a, b))
            if on_boundary:
                boundary.add(a)
                boundary.add(b)
    if not adjacency:
        return None

    lengths = [(points[a] - points[b]).length() for a, b in local_edges]
    mean_edge = (sum(lengths) / len(lengths)) if lengths else 0.1
    radius = max(1.6 * mean_edge, 1e-4)
    diagonal = _bbox_diagonal([points[v] for v in shell_vertices])

    # --- 中軸法（扁平卡片） ---
    medial = None
    dist = {v: 0 for v in boundary} if boundary else {next(iter(shell_vertices)): 0}
    queue = deque(dist.keys())
    while queue:
        v = queue.popleft()
        for n in adjacency[v]:
            if n not in dist:
                dist[n] = dist[v] + 1
                queue.append(n)
    deepest = max(dist.values())
    core = set(v for v in shell_vertices if dist.get(v, -1) >= deepest)
    if core:
        comps, seen = [], set()
        for v in core:
            if v in seen:
                continue
            stack, comp = [v], {v}
            seen.add(v)
            while stack:
                cur = stack.pop()
                for n in adjacency[cur]:
                    if n in core and n not in seen:
                        seen.add(n)
                        comp.add(n)
                        stack.append(n)
            comps.append(comp)
        chains = []
        for comp in comps:
            path = _order_path(comp, adjacency)
            if len(path) >= 2:
                chains.append(_cross_section_centers(points, shell_vertices, path, radius))
        if chains:
            if len(chains) > 1:
                acc = _average_chains(chains, samples)
            else:
                acc = chains[0]
            if len(acc) >= 2:
                medial = _resample(acc, samples)

    if medial is not None and _length(medial) >= 0.55 * diagonal:
        return medial

    principal = _principal_axis_line(points, shell_vertices, samples, mean_edge)
    if principal is not None and (medial is None or _length(principal) > _length(medial)):
        return principal
    return medial


# ---------------------------------------------------------------- 髮根方向

def _closest_distance_fn(shape):
    selection = om.MSelectionList()
    selection.add(shape)
    fn_mesh = om.MFnMesh(selection.getDagPath(0))

    def distance(point):
        hit = fn_mesh.getClosestPoint(om.MPoint(point), om.MSpace.kWorld)
        return (om.MVector(hit[0]) - om.MVector(point)).length()

    return distance


def _orient(line, mode, scalp_fn):
    if mode == "none" or len(line) < 2:
        return line, "none"
    if mode == "scalp" and scalp_fn is not None:
        if scalp_fn(line[-1]) < scalp_fn(line[0]):
            return list(reversed(line)), "scalp"
        return line, "scalp"
    dy = line[0].y - line[-1].y
    if abs(dy) > 0.03 * max(_length(line), 1e-6):
        return (line if dy > 0 else list(reversed(line))), "y"
    if scalp_fn is not None:
        if scalp_fn(line[-1]) < scalp_fn(line[0]):
            return list(reversed(line)), "scalp"
        return line, "scalp"
    return line, "none"


# ---------------------------------------------------------------- 主流程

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


def _visible_shape(mesh):
    # 用 fullPath=True：同名 shape 時才會拿到唯一、可用的長路徑
    shapes = [s for s in (cmds.listRelatives(mesh, ad=True, type="mesh", fullPath=True) or [])
              if not cmds.getAttr(s + ".intermediateObject")]
    return shapes[0] if shapes else None


def _default_prefix(mesh):
    return mesh.rsplit("|", 1)[-1].split(":")[-1].split("_")[0]


def _unique_group(base):
    """同名群組已存在且有內容時，改用 base1 / base2 …，避免重跑時疊進舊資料。"""
    if not cmds.ls(base, long=True):
        return base
    if not cmds.objExists(base):
        return base
    if not (cmds.listRelatives(base, children=True) or []):
        return base
    index = 1
    while cmds.ls("%s%d" % (base, index), long=True):
        index += 1
    return "%s%d" % (base, index)


def _unique_name(base):
    if not cmds.ls(base, long=True):
        return base
    index = 1
    while cmds.ls("%s_%d" % (base, index), long=True):
        index += 1
    return "%s_%d" % (base, index)


def _resolve_group_name(group, mesh):
    """取得明確的輸出群組名：新群組用建立時回傳的名字，既有群組用唯一解析。"""
    if group:
        matches = cmds.ls(group, long=True) or []
        if not matches:
            raise RuntimeError("找不到指定的群組：%s" % group)
        if len(matches) > 1:
            raise RuntimeError(
                "群組名稱重複，無法判斷是哪一個：%s（%s）"
                % (group, "、".join(matches[:4])))
        resolved = matches[0]
        short = resolved.rsplit("|", 1)[-1]
        return group if group == short else resolved
    meshLeaf = mesh.rsplit("|", 1)[-1]
    base = _unique_group(meshLeaf + "_NURBS_grp")
    matches = cmds.ls(base, long=True) or []
    if not matches:
        created = cmds.group(empty=True, name=base)
        # cmds.group 回傳的就是建立成功的唯一名字（不再用 ls(group_name)[0] 猜）
        return created.rsplit("|", 1)[-1] if created else base
    if len(matches) > 1:
        raise RuntimeError(
            "群組名稱重複，無法判斷是哪一個：%s（%s）"
            % (base, "、".join(matches[:4])))
    return matches[0].rsplit("|", 1)[-1]


def thConvertHairCardMeshF(mesh, samples=DEFAULT_SAMPLES, min_len=DEFAULT_MIN_LEN,
                           orient=DEFAULT_ORIENT, scalp=DEFAULT_SCALP,
                           prefix=None, group=None, verbose=False):
    """轉換單一個髮片 mesh。回傳統計 dict。

    回傳的 dict 至少含：``mesh``、``group``、``curves``、``skipped``、
    ``length_min``、``length_max``、``offset_median``、``offset_max``。
    """
    samples = int(samples)
    if samples < 2:
        raise ValueError("samples 至少要有 2 點，收到 %r" % (samples,))
    shape = _visible_shape(mesh)
    if not shape:
        raise RuntimeError("找不到 mesh shape：%s" % mesh)

    points, edges = _read_mesh(shape)
    shells = _split_shells(len(points), edges)
    # 依「最小頂點索引」排序，輸出順序穩定、可重跑
    shells.sort(key=min)

    group_name = _resolve_group_name(group, mesh)

    scalp_fn = _closest_distance_fn(_long_name(scalp)) if (scalp and cmds.objExists(scalp)) else None
    surface_fn = _closest_distance_fn(shape)
    base_prefix = prefix or _default_prefix(mesh)

    made, lengths, deviations = [], [], []
    skipped = 0
    cancelled = False

    cmds.progressWindow(title=tr('hair.core.message.progress_title'), progress=0,
                        status=tr('hair.core.message.progress_status_cards',
                                  p0=mesh, p1=len(shells)),
                        isInterruptable=True)
    try:
        for index, shell in enumerate(shells):
            if cmds.progressWindow(query=True, isCancelled=True):
                cancelled = True
                # 已建立的曲線保留；剩下沒處理的卡片算跳過，統計才一致
                skipped += len(shells) - index
                break
            cmds.progressWindow(edit=True,
                                progress=int(100.0 * index / max(1, len(shells))),
                                status=tr('hair.core.message.progress_status_card_index',
                                          p0=mesh, p1=index + 1,
                                          p2=len(shells)))
            line = _centerline(points, edges, shell, samples=samples)
            if not line or _length(line) < max(min_len, 0.0):
                skipped += 1
                continue
            line, _ = _orient(line, orient, scalp_fn)
            curve = cmds.curve(point=[(p.x, p.y, p.z) for p in line],
                               degree=3, worldSpace=True)
            curve = cmds.rename(
                curve, _unique_name("%s_guide_%02d" % (base_prefix, len(made) + 1)))
            cmds.parent(curve, group_name)
            made.append(curve)
            lengths.append(cmds.arclen(curve))
            deviations.append(max(surface_fn(line[i])
                                  for i in (0, len(line) // 2, len(line) - 1)))
    finally:
        cmds.progressWindow(endProgress=True)

    stats = {
        "mesh": mesh,
        "group": group_name,
        "curves": len(made),
        "skipped": skipped,
        "length_min": round(min(lengths), 2) if lengths else 0.0,
        "length_max": round(max(lengths), 2) if lengths else 0.0,
        "offset_median": round(sorted(deviations)[len(deviations) // 2], 2) if deviations else 0.0,
        "offset_max": round(max(deviations), 2) if deviations else 0.0,
        "cancelled": cancelled,
    }
    if verbose:
        print(tr('hair.core.message.haircard2curve_mesh_curves_curves_skippe',
                 mesh=stats['mesh'], curves=stats['curves'],
                 skipped=stats['skipped'], length_min=stats['length_min'],
                 length_max=stats['length_max'], offset_median=stats['offset_median'],
                 offset_max=stats['offset_max']))
    return stats


def thConvertSelectedHairCardsF(samples=DEFAULT_SAMPLES, min_len=DEFAULT_MIN_LEN,
                                orient=DEFAULT_ORIENT, scalp=DEFAULT_SCALP,
                                prefix=None, group=None, verbose=True):
    """把目前選取的髮片 mesh（或它的 mesh shape）全部轉成曲線。

    回傳每個 mesh 一份統計 dict 的 list（同 ``thConvertHairCardMeshF``）。
    整批轉換包在同一個 undo chunk 裡，按一次 Ctrl+Z 就全部還原。
    """
    samples = int(samples)
    if samples < 2:
        raise ValueError("samples 至少要有 2 點，收到 %r" % (samples,))
    selection = cmds.ls(selection=True, long=True) or []
    if not selection:
        cmds.warning(tr('hair.core.message.select_the_hair_card_mesh_to_convert_fir'))
        return []

    meshes = []
    for node in selection:
        if cmds.nodeType(node) == "mesh":
            parent = cmds.listRelatives(node, parent=True, fullPath=True)
            node = parent[0] if parent else node
        if cmds.nodeType(node) == "transform" and _visible_shape(node):
            if node not in meshes:
                meshes.append(node)
    if not meshes:
        cmds.warning(tr('hair.core.message.no_usable_poly_mesh_in_selection'))

    results = []
    cmds.undoInfo(openChunk=True, chunkName="haircard2curve")
    try:
        for count, mesh in enumerate(meshes):
            cmds.progressWindow(title=tr('hair.core.message.progress_title'), progress=0,
                                status=tr('hair.core.message.progress_status_mesh',
                                          p0=count + 1, p1=len(meshes), p2=mesh),
                                isInterruptable=True)
            try:
                results.append(thConvertHairCardMeshF(
                    mesh, samples=samples, min_len=min_len, orient=orient,
                    scalp=scalp, prefix=prefix, group=group, verbose=verbose))
            except Exception as exc:
                # 單一 mesh 失敗不影響後面：記一筆失敗摘要，UI 才能顯示哪個失敗
                results.append({
                    "mesh": mesh,
                    "group": None,
                    "curves": 0,
                    "skipped": 0,
                    "length_min": 0.0,
                    "length_max": 0.0,
                    "offset_median": 0.0,
                    "offset_max": 0.0,
                    "cancelled": False,
                    "error": str(exc),
                })
                if verbose:
                    print(tr('hair.core.message.haircard2curve_failed_s_s',
                             p0=mesh, p1=exc))
            finally:
                cmds.progressWindow(endProgress=True)
    finally:
        cmds.undoInfo(closeChunk=True)

    total = sum(r["curves"] for r in results)
    failed = [r for r in results if r.get("error")]
    if verbose:
        print(tr('hair.core.message.haircard2curve_done_d_meshes_d_curves_s',
                 p0=len(results), p1=total,
                 p2=(tr('hair.core.message.d_failed', p0=len(failed))
                     if failed else "")))
    return results


# ---------------------------------------------------------------- 曲線端點選取

def thGetCurveEndpointIndexF(shape, end=CURVE_END_HEAD):
    """回傳曲線 shape 的端點 CV 索引：頭固定 0；尾 = spans + degree - 1。

    Maya 2027 的 ``.cv[-1]`` 會被解讀成 ``cv[0]``（頭），不能用負索引取尾。
    """
    if end == CURVE_END_HEAD:
        return 0
    if end == CURVE_END_TAIL:
        spans = int(cmds.getAttr(shape + ".spans"))
        degree = int(cmds.getAttr(shape + ".degree"))
        return spans + degree - 1
    raise ValueError("end 只能是 %r 或 %r，收到 %r"
                     % (CURVE_END_HEAD, CURVE_END_TAIL, end))


def thFindCurveShapesF(nodes=None):
    """從節點清單（預設目前選取）找出 NURBS 曲線 shape 的完整路徑。

    選取集可以是 transform 或 shape；非曲線或無法解析的節點直接跳過。
    回傳清單依選取順序、已去重。
    """
    if nodes is None:
        nodes = cmds.ls(selection=True, long=True) or []
    shapes = []
    seen = set()
    for raw in nodes or []:
        if not raw:
            continue
        # 選到 component（例如 curve.cv[0]）時，先取回它所屬的節點
        node = str(raw).split(".", 1)[0]
        try:
            matches = cmds.ls(node, long=True) or []
        except (RuntimeError, ValueError):
            matches = []
        if len(matches) == 1:
            node = matches[0]
        try:
            nodeType = cmds.nodeType(node)
        except (RuntimeError, ValueError):
            continue
        if nodeType == "nurbsCurve":
            found = [node]
        elif nodeType == "transform":
            found = cmds.listRelatives(
                node, shapes=True, type="nurbsCurve", fullPath=True) or []
        else:
            continue
        for shape in found:
            if shape in seen:
                continue
            try:
                if cmds.getAttr(shape + ".intermediateObject"):
                    continue
            except (RuntimeError, ValueError):
                pass
            seen.add(shape)
            shapes.append(shape)
    return shapes


def thSelectCurveEndpointCVsF(end=CURVE_END_HEAD, verbose=True):
    """把目前選取集的 NURBS 曲線換成每條曲線的頭／尾 CV 選取。

    只處理選取集裡的 NURBS 曲線，其他物件忽略；選取集裡完全沒有曲線時
    不改變原本選取、發出 warning 並回傳空清單。只改變選取，不動任何幾何。
    回傳選到的 CV 名稱清單（``<shape 完整路徑>.cv[i]``）。
    """
    if end not in (CURVE_END_HEAD, CURVE_END_TAIL):
        raise ValueError("end 只能是 %r 或 %r，收到 %r"
                         % (CURVE_END_HEAD, CURVE_END_TAIL, end))
    shapes = thFindCurveShapesF()
    if not shapes:
        cmds.warning(tr('hair.core.message.no_nurbs_curves_in_selection_selection_u'))
        return []
    targets = []
    for shape in shapes:
        index = thGetCurveEndpointIndexF(shape, end)
        targets.append("%s.cv[%d]" % (shape, index))
    cmds.select(targets, replace=True)
    if verbose:
        label = (tr('hair.core.message.endpoint_head')
                 if end == CURVE_END_HEAD else tr('hair.core.message.endpoint_tail'))
        print(tr('hair.core.message.haircard2curve_selected_s_vertices_of_d',
                 p0=len(targets), p1=label))
    return targets
