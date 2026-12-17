# -*- coding:utf-8 -*-
r"""XGen 曲線一鍵校正（thXGenGuideFix）核心邏輯。

用途
----
對目前選取的一條 XGen guide／work curve 做一次校正，幾何與連線邏輯移植自
既有的單檔工具 ``xgen_guide_fix_tool.py`` v0.3（演算法與門檻值不變）：

* Root CV0 吸附到頭皮 ``SCALP_grow`` 表面外 ``root_clearance``（預設 0.08 cm）。
* 曲線穿入頭皮的 CV 與取樣點用表面法線推回 ``curve_clearance``（預設 0.08 cm）。
* 尚未接入 description 的 dynamic guide（新複製的曲線）：移入對應的
  ``XGEN_<Part>_guides_grp``、連到 ``xgmCurveToSpline.inputCurves`` 的下一個 index、
  在 Density Mask 新 root 周圍半徑 ``mask_root_radius``（預設 1.0 cm）補生長區。
* 原本已連接的 work curve：root 有搬動時，對照 baseline root，移除舊 root 附近
  沒有其他 root 覆蓋的 mask 白面，並在新 root 附近新增白面。
* Mask 修改前備份到 ``<xgen_dir>/mask_backups/``；baseline 存到
  ``<xgen_dir>/tools/xgen_guide_roots_baseline.json``。
* 預設更新 XGen preview；不自動存檔。

用法
----
Script Editor（Python 分頁）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thXGenGuideFix as xgf

    result = xgf.thFixSelectedCurveF()          # 用目前選取＋預設值
    print(result['report'])

    # 指定 XGen 目錄（baseline／mask 備份位置）與頭皮 shape：
    xgf.thFixSelectedCurveF(xgen_dir=r"<xgen_dir>", scalp_shape="SCALP_growShape")

    # 一次處理多條選取曲線（依序、同一個 undo chunk；失敗不中斷其他）：
    batch = xgf.thFixSelectedCurvesF()          # 多曲線入口，亦相容單條
    print(batch['report'])
    xgf.thResolveSelectedCurvesF()              # 只解析選取，不動場景

    # 只做幾何校正（不碰工作組、guide 連線、mask 或 baseline）：
    xgf.thCorrectCurveF(shape="guide_curve|curveShape")

不做的事
--------
* 不建立 UI、不 import Qt／PySide、不 import ``rig``；介面在 ``thXGenGuideFixUI.py``。
* 不改 ``xgen_guide_fix_tool.py`` 原始檔，也不改曲線的 degree／knots／CV 數或歷史。
* 不刪除任何曲線或節點，不自動存檔；檔案（mask PNG、mask 備份、baseline JSON）
  的寫入不在 Maya undo 範圍內（與原工具相同）。
* 不在模組 import 時操作場景；所有場景動作都在公開 ``th...F`` 入口內發生。
* 不硬寫本機絕對路徑：XGen 目錄預設由場景檔所在資料夾推導，也可由參數指定。
"""

from __future__ import annotations

import datetime
import json
import math
import os
import shutil
import struct
import zlib

import maya.api.OpenMaya as om
import maya.cmds as cmds

try:  # 以套件成員載入（建議）
    from .i18n import tr
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    from thRigToolsFiles.i18n import tr

__version__ = "0.5.0"

#: 原工具固定設定（UI 預設值也讀這裡）
DEFAULT_SCALP_SHAPE = "SCALP_growShape"
MASK_SIZE = 2048
ROOT_CLEARANCE = 0.08
CURVE_CLEARANCE = 0.08
MASK_ROOT_RADIUS = 1.0
DEFAULT_ITERATIONS = 10
DEFAULT_RESIDUAL_ITERS = 12

#: undo chunk 名稱
CHUNK_NAME = "XGenGuideFix"

#: baseline 與 mask 備份的相對位置（相對於 XGen 目錄）
BASELINE_RELDIR_PARTS = ("tools", "xgen_guide_roots_baseline.json")
MASK_BACKUP_DIRNAME = "mask_backups"

__all__ = [
    "thFixSelectedCurveF",
    "thFixSelectedCurvesF",
    "thCorrectCurveF",
    "thCurveStatsF",
    "thResolveSelectedCurveF",
    "thResolveSelectedCurvesF",
    "thResolveTargetF",
    "thFindDescNodesF",
    "thUpdateMaskForRootF",
    "thLoadBaselineF",
    "thSaveBaselineF",
    "thMakeBaselineKeyF",
    "DEFAULT_SCALP_SHAPE",
    "ROOT_CLEARANCE",
    "CURVE_CLEARANCE",
    "MASK_ROOT_RADIUS",
    "MASK_SIZE",
]


class _GuideFixError(RuntimeError):
    """可預期的使用者錯誤（帶穩定 status 供 UI／測試判斷）。"""

    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


# ------------------------------------------------------------------ 頭皮與曲線幾何

def _scalpErrorF(scalp_shape):
    return _GuideFixError(
        "missing_scalp",
        tr("xgen_guide_fix.core.message.scalp_shape_not_found_fmt",
           p0=scalp_shape))


def _getScalpFnF(scalp_shape=DEFAULT_SCALP_SHAPE):
    """回傳頭皮 mesh 的 MFnMesh；每次操作重新解析，避免場景換檔後快取失效。"""
    name = str(scalp_shape or DEFAULT_SCALP_SHAPE).strip() or DEFAULT_SCALP_SHAPE
    matches = cmds.ls(name, long=True) or []
    if len(matches) != 1:
        raise _scalpErrorF(name)
    selection = om.MSelectionList()
    try:
        selection.add(matches[0])
        return om.MFnMesh(selection.getDagPath(0))
    except Exception:
        raise _scalpErrorF(name)


def _sdNF(p, sg):
    """回傳 (帶號距離, 表面法線, 最近點)；與原工具 sd_n 相同。"""
    q, fi = sg.getClosestPoint(om.MPoint(p[0], p[1], p[2]), om.MSpace.kWorld)
    n = sg.getPolygonNormal(fi, om.MSpace.kWorld)
    vx, vy, vz = p[0] - q.x, p[1] - q.y, p[2] - q.z
    d = math.sqrt(vx * vx + vy * vy + vz * vz)
    s = vx * n.x + vy * n.y + vz * n.z
    sd = math.copysign(d, s) if d > 1e-9 else 0.0
    return sd, (n.x, n.y, n.z), (q.x, q.y, q.z)


def _uniqueLongNodeF(name, status="ambiguous_node",
                     key="xgen_guide_fix.core.message.ambiguous_node_fmt"):
    """Resolve name to exactly one long path (long=True); raise on missing/ambiguous."""
    matches = cmds.ls(name, long=True) or []
    if len(matches) != 1:
        raise _GuideFixError(status, tr(key, p0=name))
    return next(iter(matches))


def _curveShapeF(tr):
    sh = cmds.listRelatives(tr, s=True, type="nurbsCurve", f=True) or []
    return sh[0] if sh else None


def _cvNamesF(shape):
    names = cmds.ls(shape + ".cv[*]", flatten=True) or []
    names.sort(key=lambda s: int(s.split("[")[-1].rstrip("]")))
    return names


def _fnCurveF(shape):
    selection = om.MSelectionList()
    selection.add(shape)
    return om.MFnNurbsCurve(selection.getDagPath(0))


def _curveSamplesF(shape, sg, n=41):
    fn = _fnCurveF(shape)
    a, b = fn.knotDomain
    vals = []
    for i in range(n):
        p = fn.getPointAtParam(a + (b - a) * i / float(n - 1), om.MSpace.kWorld)
        sd, nrm, q = _sdNF((p.x, p.y, p.z), sg)
        vals.append({"i": i, "f": i / float(n - 1), "sd": sd, "n": nrm})
    return vals


def _curveStatsImplF(shape, sg):
    fn = _fnCurveF(shape)
    cvs = [(float(p[0]), float(p[1]), float(p[2]))
           for p in fn.cvPositions(om.MSpace.kWorld)]
    root_sd, _, _ = _sdNF(cvs[0], sg)
    samples = _curveSamplesF(shape, sg)
    sds = [x["sd"] for x in samples]
    return {
        "cv_count": len(cvs),
        "root": list(cvs[0]),
        "root_sd": root_sd,
        "min_sd": min(sds) if sds else None,
        "inside_lt_-0.02": sum(1 for v in sds if v < -0.02),
        "length": fn.length(),
    }


def thCurveStatsF(shape, scalp_shape=DEFAULT_SCALP_SHAPE):
    """回傳曲線目前相對頭皮表面的統計（形狀與原工具 _curve_stats 相同）。"""
    sg = _getScalpFnF(scalp_shape)
    return _curveStatsImplF(shape, sg)


def _correctCurveImplF(shape, sg, snap_root=True,
                       root_clearance=ROOT_CLEARANCE,
                       curve_clearance=CURVE_CLEARANCE,
                       iterations=DEFAULT_ITERATIONS,
                       residual_iters=DEFAULT_RESIDUAL_ITERS):
    """原工具 correct_curve 的完整演算法（不自行改動門檻或迭代順序）。"""
    fn = _fnCurveF(shape)
    orig_cvs = [(float(p[0]), float(p[1]), float(p[2]))
                for p in fn.cvPositions(om.MSpace.kWorld)]
    names = _cvNamesF(shape)
    cur = [list(p) for p in orig_cvs]
    ncv = len(cur)
    if ncv == 0:
        return {"moved": 0, "max_move": 0.0, "root_moved": 0.0}
    root_moved = 0.0
    if snap_root:
        p = cur[0]
        sd, n, q = _sdNF(p, sg)
        target = [q[i] + n[i] * root_clearance for i in range(3)]
        d = math.sqrt(sum((target[i] - p[i]) ** 2 for i in range(3)))
        root_moved = d
        cur[0] = target
        if d > 1e-6:
            cmds.xform(names[0], ws=True, t=tuple(target))
    for _ in range(iterations):
        changed = False
        for j in range(1, ncv):
            p = cur[j]
            sd, n, q = _sdNF(p, sg)
            if sd < curve_clearance:
                need = curve_clearance - sd
                cur[j] = [p[0] + n[0] * need, p[1] + n[1] * need,
                          p[2] + n[2] * need]
                changed = True
        if not changed:
            break
        for j in range(1, ncv):
            cmds.xform(names[j], ws=True, t=tuple(cur[j]))
    for _ in range(residual_iters):
        samples = _curveSamplesF(shape, sg)
        worst = None
        for s in samples:
            if s["i"] == 0:
                continue
            if worst is None or s["sd"] < worst["sd"]:
                worst = s
        if worst is None or worst["sd"] >= curve_clearance - 1e-4:
            break
        j = max(1, min(ncv - 1, int(round(worst["f"] * (ncv - 1)))))
        p = cur[j]
        need = curve_clearance - worst["sd"]
        cur[j] = [p[0] + worst["n"][0] * need * 1.1,
                  p[1] + worst["n"][1] * need * 1.1,
                  p[2] + worst["n"][2] * need * 1.1]
        cmds.xform(names[j], ws=True, t=tuple(cur[j]))
    moved = 0
    max_move = 0.0
    for p0, p1 in zip(orig_cvs, cur):
        d = math.sqrt(sum((p1[k] - p0[k]) ** 2 for k in range(3)))
        if d > 1e-5:
            moved += 1
            max_move = max(max_move, d)
    return {"moved": moved, "max_move": max_move, "root_moved": root_moved}


def thCorrectCurveF(shape, snap_root=True, root_clearance=ROOT_CLEARANCE,
                    curve_clearance=CURVE_CLEARANCE,
                    iterations=DEFAULT_ITERATIONS,
                    residual_iters=DEFAULT_RESIDUAL_ITERS,
                    scalp_shape=DEFAULT_SCALP_SHAPE):
    """只做幾何校正（整段包在一個 undo chunk；回傳原工具的三個統計欄位）。"""
    sg = _getScalpFnF(scalp_shape)
    cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME)
    try:
        return _correctCurveImplF(
            shape, sg, snap_root=snap_root,
            root_clearance=root_clearance,
            curve_clearance=curve_clearance,
            iterations=iterations, residual_iters=residual_iters)
    finally:
        cmds.undoInfo(closeChunk=True)


# ------------------------------------------------------------------ baseline 與路徑

def _resolveXgenDirF(xgen_dir=None, mask_path=None):
    """解析 XGen 目錄：明確參數 > 場景檔所在資料夾 > mask 所在資料夾 > cwd。"""
    if xgen_dir:
        return os.path.abspath(os.path.expanduser(str(xgen_dir)))
    scene = ""
    try:
        scene = cmds.file(query=True, sceneName=True) or ""
    except Exception:
        scene = ""
    if scene:
        return os.path.dirname(os.path.abspath(scene))
    if mask_path:
        return os.path.dirname(os.path.abspath(mask_path))
    return os.path.abspath(os.getcwd())


def _resolveBaselinePathF(xgen_dir=None, baseline_path=None):
    if baseline_path:
        return os.path.abspath(os.path.expanduser(str(baseline_path)))
    return os.path.join(
        _resolveXgenDirF(xgen_dir), *BASELINE_RELDIR_PARTS)


def thLoadBaselineF(xgen_dir=None, baseline_path=None):
    """讀取 baseline JSON；檔案不存在或格式錯誤時回傳新的預設資料。"""
    path = _resolveBaselinePathF(xgen_dir=xgen_dir, baseline_path=baseline_path)
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
            if isinstance(data, dict) and isinstance(data.get("roots"), dict):
                return data
        except Exception:
            pass
    return {
        "version": 1,
        "created": datetime.datetime.now().isoformat(timespec="seconds"),
        "roots": {},
    }


def thSaveBaselineF(data, xgen_dir=None, baseline_path=None):
    """寫回 baseline JSON（UTF-8、indent=1）；失敗回傳 False，不丟例外。"""
    path = _resolveBaselinePathF(xgen_dir=xgen_dir, baseline_path=baseline_path)
    try:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=1)
        return True
    except Exception:
        return False


def thMakeBaselineKeyF(work_group, tr_name):
    return "%s/%s" % (
        str(work_group).split("|")[-1],
        str(tr_name).split("|")[-1])


# ------------------------------------------------------------------ 選取／目標／XGen 節點

def _scanSelectedCurvesF(selection):
    """把選取清單分成唯一曲線與略過項目（重複選取／非曲線），保留順序。"""
    curves = []
    skipped = []
    seen = set()
    for item in selection:
        for obj in (cmds.ls(item, objectsOnly=True, long=True) or []):
            node_type = cmds.nodeType(obj)
            curve_tr = None
            if node_type == "nurbsCurve":
                parents = cmds.listRelatives(obj, p=True, f=True) or []
                if parents:
                    curve_tr = parents[0]
            elif node_type == "transform":
                if _curveShapeF(obj):
                    curve_tr = obj
            if curve_tr is None:
                skipped.append({
                    "name": obj.split("|")[-1],
                    "node": obj,
                    "reason": "not_curve",
                    "status": "skipped",
                })
                continue
            long_name = _uniqueLongNodeF(
                curve_tr, "ambiguous_curve",
                "xgen_guide_fix.core.message.ambiguous_node_fmt")
            if long_name in seen:
                skipped.append({
                    "name": long_name.split("|")[-1],
                    "node": long_name,
                    "reason": "duplicate",
                    "status": "skipped",
                })
                continue
            seen.add(long_name)
            curves.append({"tr": long_name, "shape": _curveShapeF(long_name)})
    return {"curves": curves, "skipped": skipped}


def _selectionListF(selection):
    if selection is None:
        return list(cmds.ls(selection=True, long=True) or [])
    if isinstance(selection, str):
        return [selection]
    return list(selection)


def _resolveSelectedCurveInnerF(selection):
    curves = _scanSelectedCurvesF(selection)["curves"]
    if len(curves) == 0:
        raise _GuideFixError(
            "no_selection",
            tr("xgen_guide_fix.core.message.select_one_curve_first"))
    if len(curves) > 1:
        raise _GuideFixError(
            "multiple_curves",
            tr("xgen_guide_fix.core.message.select_only_one_curve_fmt",
               p0=len(curves)))
    return curves[0]


def thResolveSelectedCurveF(selection=None):
    """解析目前選取（或傳入的選取清單）成唯一一條 NURBS 曲線。"""
    return _resolveSelectedCurveInnerF(_selectionListF(selection))


def thResolveSelectedCurvesF(selection=None):
    """解析目前選取（或傳入清單）成所有唯一 NURBS 曲線。

    回傳 ``curves``（依選取順序去重，每項含長路徑 ``tr`` 與 ``shape``）、
    ``skipped``（重複選取／非曲線，含 ``name``、``node``、``reason``）與
    ``duplicate_count``／``ignored_count``；空選取不丟例外，由呼叫端決定。
    """
    scanned = _scanSelectedCurvesF(_selectionListF(selection))
    skipped = scanned["skipped"]
    return {
        "curves": scanned["curves"],
        "skipped": skipped,
        "duplicate_count": sum(
            1 for item in skipped if item["reason"] == "duplicate"),
        "ignored_count": sum(
            1 for item in skipped if item["reason"] == "not_curve"),
    }


def _parseShortFromNameF(tr_name):
    name = str(tr_name).split("|")[-1]
    if name.startswith("XG_") and "_guide_" in name:
        idx = name.find("_guide_")
        if idx > 3:
            return name[3:idx]
    return None


def _resolveTargetInnerF(tr_name):
    parent = cmds.listRelatives(tr_name, p=True, f=True) or []
    if parent:
        pnt = parent[0]
        pnm = pnt.split("|")[-1]
        if pnm.startswith("XGEN_") and pnm.endswith("_guides_grp"):
            short = pnm[len("XGEN_"):-len("_guides_grp")]
            work_group = pnm
        else:
            short = _parseShortFromNameF(tr_name)
            work_group = "XGEN_%s_guides_grp" % short if short else None
    else:
        short = _parseShortFromNameF(tr_name)
        work_group = "XGEN_%s_guides_grp" % short if short else None
    if not short:
        raise _GuideFixError(
            "invalid_name",
            tr("xgen_guide_fix.core.message.cannot_determine_part_fmt"))
    desc = short + "_test"
    if not cmds.objExists(work_group):
        raise _GuideFixError(
            "missing_work_group",
            tr("xgen_guide_fix.core.message.missing_work_group_fmt",
               p0=work_group))
    if not cmds.objExists(desc):
        raise _GuideFixError(
            "missing_description",
            tr("xgen_guide_fix.core.message.missing_description_fmt",
               p0=desc))
    return {"short": short, "desc": desc, "work_group": work_group}


def thResolveTargetF(tr_name):
    """由曲線名稱／所在群組推導分區、description 與 work group 名稱。"""
    return _resolveTargetInnerF(tr_name)


def _findDescNodesInnerF(desc):
    shp = cmds.ls(desc + "_Shape", long=True)
    if not shp:
        raise _GuideFixError(
            "missing_description_shape",
            tr("xgen_guide_fix.core.message.missing_description_shape_fmt",
               p0=desc))
    shp = shp[0]
    chain = []
    plugs = cmds.listConnections(
        shp + ".inSplineData", p=True, s=True, d=False) or []
    cur = plugs[0].split(".")[0] if plugs else None
    seen = set()
    while cur and cur not in seen:
        seen.add(cur)
        chain.insert(0, cur)
        if cmds.nodeType(cur) == "xgmSplineBase":
            break
        p2 = cmds.listConnections(
            cur + ".inSplineData", p=True, s=True, d=False) or []
        cur = p2[0].split(".")[0] if p2 else None
    guide = [n for n in chain if cmds.nodeType(n) == "xgmModifierGuide"]
    base = [n for n in chain if cmds.nodeType(n) == "xgmSplineBase"]
    if not guide or not base:
        raise _GuideFixError(
            "broken_desc_chain",
            tr("xgen_guide_fix.core.message.incomplete_description_chain_fmt",
               p0=desc))
    guide_node = guide[0]
    base_node = base[0]
    in_plugs = cmds.listConnections(
        guide_node + ".inGuideData", p=True, s=True, d=False) or []
    if not in_plugs:
        raise _GuideFixError(
            "missing_guide_connection",
            tr("xgen_guide_fix.core.message.missing_guide_data_connection_fmt",
               p0=guide_node))
    in_shape = in_plugs[0].split(".")[0]
    prev = cmds.listConnections(
        in_shape + ".inSplineData", p=True, s=True, d=False) or []
    cs = None
    for plug in prev:
        source = plug.split(".")[0]
        if cmds.nodeType(source) == "xgmCurveToSpline":
            cs = source
            break
    if not cs:
        raise _GuideFixError(
            "missing_curve_to_spline",
            tr("xgen_guide_fix.core.message.missing_curve_to_spline_fmt",
               p0=desc))
    mask_plugs = cmds.listConnections(
        base_node + ".densityMask", p=True, s=True, d=False) or []
    mask_file = None
    for plug in mask_plugs:
        source = plug.split(".")[0]
        if cmds.nodeType(source) == "file":
            mask_file = source
            break
    if not mask_file:
        fallback = desc + "_densityMask_file"
        mask_file = fallback if cmds.objExists(fallback) else None
    return {
        "desc": desc,
        "shape": shp,
        "base": base_node,
        "guide": guide_node,
        "in_shape": in_shape,
        "curve_to_spline": cs,
        "mask_file": mask_file,
    }


def thFindDescNodesF(desc):
    """解析 description shape 的 XGen 節點鏈（base／guide／curveToSpline／mask file）。"""
    return _findDescNodesInnerF(desc)


def _isInWorkgroupF(tr_name, work_group):
    parent = cmds.listRelatives(tr_name, p=True, f=True) or []
    return bool(parent and parent[0].split("|")[-1] == work_group)


def _isConnectedToGuideF(shape, curve_to_spline):
    dest = cmds.listConnections(
        shape + ".worldSpace", p=True, s=False, d=True) or []
    return any(x.startswith(curve_to_spline + ".inputCurves") for x in dest), dest


# ------------------------------------------------------------------ mask PNG（PIL 優先，內建 fallback）

def _loadPngGrayF(path):
    """讀 8-bit PNG 成 2D uint8 灰階；沒有 PIL 時用 stdlib／numpy 解碼。"""
    import numpy as np
    try:
        from PIL import Image
        return np.array(Image.open(path).convert("L"))
    except Exception:
        pass
    with open(path, "rb") as handle:
        data = handle.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    pos = 8
    idat = []
    width = height = bit_depth = color_type = interlace = None
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        chunk_type = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if chunk_type == b"IHDR":
            (width, height, bit_depth, color_type,
             _comp, _flt, interlace) = struct.unpack(">IIBBBBB", chunk)
        elif chunk_type == b"IDAT":
            idat.append(chunk)
        elif chunk_type == b"IEND":
            break
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color_type)
    if (bit_depth != 8 or interlace != 0 or channels is None
            or width is None or height is None):
        raise ValueError("unsupported PNG format")
    raw = zlib.decompress(b"".join(idat))
    stride = width * channels
    rows = np.zeros((height, stride), dtype=np.uint8)
    prev = bytearray(stride)
    offset = 0
    for y in range(height):
        ftype = raw[offset]
        offset += 1
        filt = raw[offset:offset + stride]
        offset += stride
        if ftype == 0:
            cur = bytearray(filt)
        elif ftype == 1:
            cur = bytearray(stride)
            for i in range(stride):
                left = cur[i - channels] if i >= channels else 0
                cur[i] = (filt[i] + left) & 0xFF
        elif ftype == 2:
            cur = bytearray(stride)
            for i in range(stride):
                cur[i] = (filt[i] + prev[i]) & 0xFF
        elif ftype == 3:
            cur = bytearray(stride)
            for i in range(stride):
                left = cur[i - channels] if i >= channels else 0
                cur[i] = (filt[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            cur = bytearray(stride)
            for i in range(stride):
                a = cur[i - channels] if i >= channels else 0
                b = prev[i]
                c = prev[i - channels] if i >= channels else 0
                p = a + b - c
                pa = abs(p - a)
                pb = abs(p - b)
                pc = abs(p - c)
                if pa <= pb and pa <= pc:
                    pr = a
                elif pb <= pc:
                    pr = b
                else:
                    pr = c
                cur[i] = (filt[i] + pr) & 0xFF
        else:
            raise ValueError("unsupported PNG filter")
        rows[y] = np.frombuffer(bytes(cur), dtype=np.uint8, count=stride)
        prev = cur
    if color_type == 0:
        return rows.reshape(height, width)
    pixels = rows.reshape(height, width, channels).astype(np.float32)
    if color_type == 4:
        return pixels[:, :, 0].astype(np.uint8)
    gray = (0.299 * pixels[:, :, 0] + 0.587 * pixels[:, :, 1]
            + 0.114 * pixels[:, :, 2])
    return gray.round().astype(np.uint8)


def _writePngGrayF(path, arr):
    """寫 8-bit 灰階 PNG（filter 0），不依賴 PIL。"""
    import numpy as np
    arr = np.ascontiguousarray(arr, dtype=np.uint8)
    height, width = arr.shape
    raw = b"".join(b"\x00" + arr[y].tobytes() for y in range(height))

    def chunkF(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0)
    with open(path, "wb") as handle:
        handle.write(b"\x89PNG\r\n\x1a\n")
        handle.write(chunkF(b"IHDR", ihdr))
        handle.write(chunkF(b"IDAT", zlib.compress(raw, 6)))
        handle.write(chunkF(b"IEND", b""))


def _fillPolygonF(arr, poly):
    """掃描線填滿多邊形（UV 頂點已轉成像素座標）。"""
    if len(poly) < 3:
        return
    ys = [pt[1] for pt in poly]
    y_min = max(0, int(math.floor(min(ys))))
    y_max = min(arr.shape[0] - 1, int(math.ceil(max(ys))))
    edges = []
    count = len(poly)
    for i in range(count):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % count]
        if y1 == y2:
            continue
        edges.append((x1, y1, x2, y2))
    for y in range(y_min, y_max + 1):
        yc = y + 0.5
        xs = []
        for x1, y1, x2, y2 in edges:
            if (y1 > yc) != (y2 > yc):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        if not xs:
            continue
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            x_start = max(0, int(math.ceil(xs[i] - 0.5)))
            x_end = min(arr.shape[1] - 1, int(math.floor(xs[i + 1] - 0.5)))
            if x_start <= x_end:
                arr[y, x_start:x_end + 1] = 255


def _drawMaskFallbackF(path, faces, face_data):
    import numpy as np
    fng = face_data["fng"]
    arr = np.zeros((MASK_SIZE, MASK_SIZE), dtype=np.uint8)
    for fi in faces:
        n = fng.polygonVertexCount(fi)
        poly = []
        for j in range(n):
            u, v = fng.getPolygonUV(fi, j)
            poly.append((u * MASK_SIZE, (1.0 - v) * MASK_SIZE))
        _fillPolygonF(arr, poly)
    # PIL MaxFilter(3) 的近似：3x3 最大值（外側補 0）
    padded = np.pad(arr, 1, mode="constant", constant_values=0)
    dilated = np.zeros_like(arr)
    for dy in range(3):
        for dx in range(3):
            np.maximum(dilated, padded[dy:dy + MASK_SIZE, dx:dx + MASK_SIZE],
                       out=dilated)
    # PIL GaussianBlur(1.2) 的近似：sigma=1.2 可分離高斯（外側補 0）
    sigma = 1.2
    radius = max(1, int(math.ceil(3.0 * sigma)))
    taps = list(range(-radius, radius + 1))
    weights = [math.exp(-(t * t) / (2.0 * sigma * sigma)) for t in taps]
    total = sum(weights)
    weights = [w / total for w in weights]
    src = dilated.astype(np.float32)
    tmp = np.zeros_like(src)
    for t, w in zip(taps, weights):
        if w < 1e-6:
            continue
        if t == 0:
            tmp += src * w
        elif t > 0:
            tmp[:, :-t] += src[:, t:] * w
        else:
            tmp[:, -t:] += src[:, :t] * w
    out = np.zeros_like(src)
    for t, w in zip(taps, weights):
        if w < 1e-6:
            continue
        if t == 0:
            out += tmp * w
        elif t > 0:
            out[:-t, :] += tmp[t:, :] * w
        else:
            out[-t:, :] += tmp[:t, :] * w
    _writePngGrayF(path, np.clip(out, 0, 255).round().astype(np.uint8))


def _faceDataF(sg):
    import numpy as np
    fng = sg
    pts = np.array([[p.x, p.y, p.z] for p in fng.getPoints(om.MSpace.kWorld)])
    centers = np.array([pts[list(fng.getPolygonVertices(i))].mean(axis=0)
                        for i in range(fng.numPolygons)])
    uvs = []
    for fi in range(fng.numPolygons):
        n = fng.polygonVertexCount(fi)
        us = vs = 0.0
        for j in range(n):
            u, v = fng.getPolygonUV(fi, j)
            us += u
            vs += v
        uvs.append((us / n, vs / n))
    return {"pts": pts, "centers": centers, "uvs": uvs, "fng": fng}


def _whiteFacesFromPngF(path, face_data):
    arr = _loadPngGrayF(path)
    h, w = arr.shape
    white = set()
    for fi, (u, v) in enumerate(face_data["uvs"]):
        x = int(max(0, min(w - 1, u * w)))
        y = int(max(0, min(h - 1, (1.0 - v) * h)))
        if int(arr[y, x]) > 128:
            white.add(fi)
    return white


def _drawMaskF(path, faces, face_data):
    fng = face_data["fng"]
    try:
        from PIL import Image, ImageDraw, ImageFilter
    except Exception:
        _drawMaskFallbackF(path, faces, face_data)
        return
    img = Image.new("L", (MASK_SIZE, MASK_SIZE), 0)
    draw = ImageDraw.Draw(img)
    for fi in faces:
        n = fng.polygonVertexCount(fi)
        poly = []
        for j in range(n):
            u, v = fng.getPolygonUV(fi, j)
            poly.append((u * MASK_SIZE, (1.0 - v) * MASK_SIZE))
        draw.polygon(poly, fill=255)
    img = img.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    img.save(path)


def _workgroupRootsF(work_group):
    import numpy as np
    roots = []
    wg_long = _uniqueLongNodeF(
        work_group, "missing_work_group",
        "xgen_guide_fix.core.message.missing_work_group_fmt")
    for tr_name in cmds.listRelatives(
            wg_long, c=True, type="transform", f=True) or []:
        sh = _curveShapeF(tr_name)
        if not sh:
            continue
        p = _fnCurveF(sh).cvPositions(om.MSpace.kWorld)[0]
        roots.append(np.array([float(p[0]), float(p[1]), float(p[2])]))
    return np.array(roots) if roots else np.empty((0, 3))


def _updateMaskImplF(nodes, work_group, new_root, old_root, is_new_guide,
                     xgen_dir=None, backup_dir=None,
                     scalp_shape=DEFAULT_SCALP_SHAPE,
                     mask_root_radius=MASK_ROOT_RADIUS, sg=None):
    import numpy as np
    file_node = nodes.get("mask_file")
    if not file_node or not cmds.objExists(file_node):
        return {
            "changed": False,
            "reason": tr("xgen_guide_fix.core.message.mask_file_node_missing"),
            "added": 0,
            "removed": 0,
        }
    path = cmds.getAttr(file_node + ".fileTextureName")
    if not path or not os.path.exists(path):
        return {
            "changed": False,
            "reason": tr("xgen_guide_fix.core.message.mask_file_missing_fmt",
                         p0=path),
            "added": 0,
            "removed": 0,
        }
    if sg is None:
        sg = _getScalpFnF(scalp_shape)
    face_data = _faceDataF(sg)
    centers = face_data["centers"]
    white = _whiteFacesFromPngF(path, face_data)
    moved = (math.sqrt(sum((new_root[i] - old_root[i]) ** 2
                           for i in range(3)))
             if old_root else 0.0)
    if (not is_new_guide) and moved < 0.02:
        return {
            "changed": False,
            "reason": tr("xgen_guide_fix.core.message.root_not_moved"),
            "added": 0,
            "removed": 0,
            "path": path,
        }
    add_set = set(np.where(
        np.linalg.norm(centers - np.array(new_root), axis=1)
        <= mask_root_radius)[0].tolist())
    added = add_set - white
    removed = set()
    if (not is_new_guide) and old_root is not None and moved >= 0.02:
        others = _workgroupRootsF(work_group)
        old_near = set(np.where(
            np.linalg.norm(centers - np.array(old_root), axis=1)
            <= mask_root_radius)[0].tolist())
        covered = set()
        for root in others:
            covered.update(np.where(
                np.linalg.norm(centers - root, axis=1)
                <= mask_root_radius)[0].tolist())
        removed = (old_near & white) - covered
    new_white = (white | added) - removed
    if not added and not removed:
        return {
            "changed": False,
            "reason": tr("xgen_guide_fix.core.message.mask_unchanged"),
            "added": 0,
            "removed": 0,
            "path": path,
        }
    if backup_dir:
        backup_root = os.path.abspath(os.path.expanduser(str(backup_dir)))
    else:
        backup_root = os.path.join(
            _resolveXgenDirF(xgen_dir, mask_path=path), MASK_BACKUP_DIRNAME)
    os.makedirs(backup_root, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(
        backup_root,
        "%s_before_%s.png" % (os.path.splitext(os.path.basename(path))[0], stamp))
    try:
        shutil.copyfile(path, backup_path)
    except Exception:
        backup_path = None
    _drawMaskF(path, new_white, face_data)
    try:
        cmds.setAttr(file_node + ".fileTextureName", "", type="string")
        cmds.setAttr(file_node + ".fileTextureName",
                     path.replace("\\", "/"), type="string")
    except Exception:
        pass
    return {
        "changed": True,
        "added": len(added),
        "removed": len(removed),
        "path": path,
        "backup": backup_path,
        "faces_before": len(white),
        "faces_after": len(new_white),
    }


def thUpdateMaskForRootF(nodes, work_group, new_root, old_root, is_new_guide,
                         xgen_dir=None, backup_dir=None,
                         scalp_shape=DEFAULT_SCALP_SHAPE,
                         mask_root_radius=MASK_ROOT_RADIUS):
    """依 root 新舊位置更新 Density Mask（修改前備份；不變更時不寫檔）。"""
    return _updateMaskImplF(
        nodes, work_group, new_root, old_root, is_new_guide,
        xgen_dir=xgen_dir, backup_dir=backup_dir,
        scalp_shape=scalp_shape, mask_root_radius=mask_root_radius)


# ------------------------------------------------------------------ one-click action

def _verbosePrintF(text, verbose):
    if verbose and text:
        print(text)


def _previewDescF(desc):
    """對一個 description 重建 XGen preview 並刷新視窗（失敗不丟例外）。"""
    try:
        import maya.mel as mel
        mel.eval('xgmPreview -progress {"%s"};' % desc)
    except Exception:
        pass
    try:
        cmds.refresh(force=True)
    except Exception:
        pass


def _fixCurveImplF(curve_tr, shape=None, base_data=None, snap_root=True,
                   root_clearance=ROOT_CLEARANCE,
                   curve_clearance=CURVE_CLEARANCE,
                   mask_root_radius=MASK_ROOT_RADIUS,
                   scalp_shape=DEFAULT_SCALP_SHAPE,
                   xgen_dir=None, baseline_path=None, backup_dir=None,
                   iterations=DEFAULT_ITERATIONS,
                   residual_iters=DEFAULT_RESIDUAL_ITERS,
                   preview=True, select_new_guide=True):
    tr_name = curve_tr.split("|")[-1]
    if shape is None:
        shape = _curveShapeF(curve_tr)
    target = _resolveTargetInnerF(curve_tr)
    desc = target["desc"]
    work_group = target["work_group"]
    nodes = _findDescNodesInnerF(desc)
    was_connected, _dest = _isConnectedToGuideF(
        shape, nodes["curve_to_spline"])
    is_new_guide = not was_connected
    baseline = (base_data if base_data is not None
                else thLoadBaselineF(xgen_dir=xgen_dir,
                                     baseline_path=baseline_path))
    key = thMakeBaselineKeyF(work_group, curve_tr)
    fn = _fnCurveF(shape)
    current_root = fn.cvPositions(om.MSpace.kWorld)[0]
    current_root = [float(current_root[0]), float(current_root[1]),
                    float(current_root[2])]
    baseline_warning = None
    if is_new_guide:
        old_root = None
    else:
        old_root = baseline["roots"].get(key)
        if old_root is None:
            old_root = current_root
            baseline_warning = tr(
                "xgen_guide_fix.core.message.baseline_missing_root_fmt")
        else:
            baseline_warning = None
    sg = _getScalpFnF(scalp_shape)
    lines = []
    before = _curveStatsImplF(shape, sg)
    res = _correctCurveImplF(
        shape, sg, snap_root=snap_root,
        root_clearance=root_clearance,
        curve_clearance=curve_clearance,
        iterations=iterations, residual_iters=residual_iters)
    after = _curveStatsImplF(shape, sg)
    new_root = after["root"]
    lines.append(tr("xgen_guide_fix.core.message.report_curve_fmt",
                    p0=curve_tr.split("|")[-1]))
    lines.append(tr("xgen_guide_fix.core.message.report_target_fmt",
                    p0=desc, p1=work_group))
    if is_new_guide:
        lines.append(tr(
            "xgen_guide_fix.core.message.report_type_new_guide"))
    else:
        lines.append(tr(
            "xgen_guide_fix.core.message.report_type_existing_guide"))
    lines.append(tr(
        "xgen_guide_fix.core.message.report_geometry_fmt",
        moved=res["moved"], max_move=res["max_move"],
        root_moved=res["root_moved"]))
    lines.append(tr(
        "xgen_guide_fix.core.message.report_stats_fmt",
        min_before=before["min_sd"], min_after=after["min_sd"],
        inside_before=before["inside_lt_-0.02"],
        inside_after=after["inside_lt_-0.02"],
        root_sd=after["root_sd"]))
    if baseline_warning:
        lines.append(tr("xgen_guide_fix.core.message.report_note_fmt",
                        p0=baseline_warning))
    if is_new_guide:
        wg_long = _uniqueLongNodeF(
            work_group, "missing_work_group",
            "xgen_guide_fix.core.message.missing_work_group_fmt")
        if not _isInWorkgroupF(curve_tr, work_group):
            cmds.parent(curve_tr, wg_long)
            curve_tr = _uniqueLongNodeF(
                tr_name, "ambiguous_curve",
                "xgen_guide_fix.core.message.ambiguous_node_fmt")
            shape = _curveShapeF(curve_tr)
        cs = nodes["curve_to_spline"]
        idxs = cmds.getAttr(cs + ".inputCurves", multiIndices=True) or []
        next_i = (max(idxs) + 1) if idxs else 0
        cmds.connectAttr(shape + ".worldSpace",
                         cs + ".inputCurves[%d]" % next_i)
        lines.append(tr(
            "xgen_guide_fix.core.message.report_added_guide_fmt",
            p0=cs, p1=next_i))
        if select_new_guide:
            cmds.select(curve_tr, r=True)
        key = thMakeBaselineKeyF(work_group, curve_tr)
    else:
        if not _isInWorkgroupF(curve_tr, work_group):
            wg_long = _uniqueLongNodeF(
                work_group, "missing_work_group",
                "xgen_guide_fix.core.message.missing_work_group_fmt")
            cmds.parent(curve_tr, wg_long)
            curve_tr = _uniqueLongNodeF(
                tr_name, "ambiguous_curve",
                "xgen_guide_fix.core.message.ambiguous_node_fmt")
            shape = _curveShapeF(curve_tr)
    mask_res = _updateMaskImplF(
        nodes, work_group, new_root, old_root, is_new_guide,
        xgen_dir=xgen_dir, backup_dir=backup_dir,
        scalp_shape=scalp_shape, mask_root_radius=mask_root_radius, sg=sg)
    if mask_res["changed"]:
        lines.append(tr(
            "xgen_guide_fix.core.message.report_mask_changed_fmt",
            before=mask_res.get("faces_before", 0),
            after=mask_res.get("faces_after", 0),
            added=mask_res.get("added", 0), removed=mask_res.get("removed", 0)))
        if mask_res.get("backup"):
            lines.append(tr(
                "xgen_guide_fix.core.message.report_mask_backup_fmt",
                p0=mask_res["backup"]))
    else:
        lines.append(tr(
            "xgen_guide_fix.core.message.report_mask_reason_fmt",
            p0=mask_res.get("reason",
                            tr("xgen_guide_fix.core.message.mask_not_modified"))))
    if preview:
        _previewDescF(desc)
    try:
        has_guide = bool(cmds.xgmMakeGuideDynamic(
            nodes["guide"], query=True, hasGuide=True))
        lines.append(tr(
            "xgen_guide_fix.core.message.report_guide_status_fmt",
            p0=has_guide))
    except Exception:
        pass
    baseline["roots"][key] = [round(float(v), 6) for v in new_root]
    baseline["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    saved = thSaveBaselineF(baseline, xgen_dir=xgen_dir,
                            baseline_path=baseline_path)
    report = "\n".join(lines)
    return {
        "status": "ok",
        "ok": True,
        "report": report,
        "lines": lines,
        "curve": curve_tr,
        "curve_name": curve_tr.split("|")[-1],
        "shape": shape,
        "desc": desc,
        "work_group": work_group,
        "is_new_guide": is_new_guide,
        "baseline_key": key,
        "baseline_warning": baseline_warning,
        "before": before,
        "after": after,
        "correction": res,
        "mask": mask_res,
        "baseline_saved": saved,
        "preview": bool(preview),
    }


def _fixImplF(base_data=None, snap_root=True,
              root_clearance=ROOT_CLEARANCE,
              curve_clearance=CURVE_CLEARANCE,
              mask_root_radius=MASK_ROOT_RADIUS,
              scalp_shape=DEFAULT_SCALP_SHAPE,
              xgen_dir=None, baseline_path=None, backup_dir=None,
              iterations=DEFAULT_ITERATIONS,
              residual_iters=DEFAULT_RESIDUAL_ITERS,
              preview=True):
    sel = _resolveSelectedCurveInnerF(
        cmds.ls(selection=True, long=True) or [])
    return _fixCurveImplF(
        sel["tr"], sel["shape"], base_data=base_data,
        snap_root=snap_root, root_clearance=root_clearance,
        curve_clearance=curve_clearance,
        mask_root_radius=mask_root_radius, scalp_shape=scalp_shape,
        xgen_dir=xgen_dir, baseline_path=baseline_path,
        backup_dir=backup_dir, iterations=iterations,
        residual_iters=residual_iters, preview=preview,
        select_new_guide=True)


def thFixSelectedCurveF(base_data=None, snap_root=True,
                        root_clearance=ROOT_CLEARANCE,
                        curve_clearance=CURVE_CLEARANCE,
                        mask_root_radius=MASK_ROOT_RADIUS,
                        scalp_shape=DEFAULT_SCALP_SHAPE,
                        xgen_dir=None, baseline_path=None, backup_dir=None,
                        iterations=DEFAULT_ITERATIONS,
                        residual_iters=DEFAULT_RESIDUAL_ITERS,
                        preview=True, verbose=True):
    """一鍵校正目前選取的一條曲線並同步 XGen dynamic guide／Density Mask。

    回傳 dict：成功時 ``status='ok'``、``ok=True``、``report``（多行字串）、
    ``lines``、``correction``、``mask``、``before``／``after``、``baseline_key``；
    可預期的選取／命名／description 錯誤回傳 ``status='no_selection'``／
    ``'multiple_curves'``／``'invalid_name'``／``'missing_work_group'``／
    ``'missing_description'``／... 與 ``message``。整段場景操作包在一個 undo
    chunk 內；mask PNG 與 baseline JSON 的檔案寫入不在 undo 範圍。
    """
    try:
        cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME)
        try:
            result = _fixImplF(
                base_data=base_data, snap_root=snap_root,
                root_clearance=root_clearance,
                curve_clearance=curve_clearance,
                mask_root_radius=mask_root_radius,
                scalp_shape=scalp_shape,
                xgen_dir=xgen_dir, baseline_path=baseline_path,
                backup_dir=backup_dir, iterations=iterations,
                residual_iters=residual_iters, preview=preview)
        finally:
            cmds.undoInfo(closeChunk=True)
    except _GuideFixError as exc:
        _verbosePrintF(exc.message, verbose)
        return {
            "status": exc.status,
            "ok": False,
            "message": exc.message,
            "report": exc.message,
            "lines": [exc.message],
        }
    _verbosePrintF(result["report"], verbose)
    return result


def _skippedLineF(skip):
    if skip.get("reason") == "duplicate":
        return tr(
            "xgen_guide_fix.core.message.report_skipped_duplicate_fmt",
            p0=skip.get("name", ""))
    return tr(
        "xgen_guide_fix.core.message.report_skipped_not_curve_fmt",
        p0=skip.get("name", ""))


def thFixSelectedCurvesF(base_data=None, snap_root=True,
                         root_clearance=ROOT_CLEARANCE,
                         curve_clearance=CURVE_CLEARANCE,
                         mask_root_radius=MASK_ROOT_RADIUS,
                         scalp_shape=DEFAULT_SCALP_SHAPE,
                         xgen_dir=None, baseline_path=None, backup_dir=None,
                         iterations=DEFAULT_ITERATIONS,
                         residual_iters=DEFAULT_RESIDUAL_ITERS,
                         preview=True, verbose=True, selection=None):
    """一鍵依序校正目前選取（或 ``selection``）的所有唯一曲線。

    與 ``thFixSelectedCurveF`` 相同的單根參數與流程，但整個批次共用一次 undo
    chunk：重複選取會合併、非曲線物件略過；單根失敗（可預期或未預期）只記在
    ``results`` 與報告中，不中斷其他曲線。preview 依 description 去重，在批次
    結束後每個有成功曲線的 description 各重建一次。

    回傳 dict：``status`` 為 ``'ok'``（有成功且無失敗）、``'partial'``（部分
    失敗）、``'failed'``（全部失敗）或 ``'no_selection'``（沒有曲線）；``ok``
    僅在 ``status='ok'`` 為 True。另有 ``report``／``lines``、計數
    ``succeeded``／``skipped``／``failed``／``total``、``results``（每根曲線的
    成功結果或失敗 dict）、``skipped_items``（重複選取／非曲線與原因）及
    ``previewed_descs``。mask PNG、備份與 baseline JSON 的檔案寫入不在 undo 範圍。
    """
    try:
        resolved = thResolveSelectedCurvesF(selection)
    except _GuideFixError as exc:
        _verbosePrintF(exc.message, verbose)
        return {
            "status": exc.status,
            "ok": False,
            "message": exc.message,
            "report": exc.message,
            "lines": [exc.message],
            "total": 0,
            "succeeded": 0,
            "skipped": 0,
            "failed": 0,
            "duplicate_count": 0,
            "ignored_count": 0,
            "results": [],
            "skipped_items": [],
            "preview": bool(preview),
            "previewed_descs": [],
        }
    curves = resolved["curves"]
    skipped = resolved["skipped"]
    if not curves:
        lines = [tr("xgen_guide_fix.core.message.select_one_curve_first")]
        for skip in skipped:
            lines.append(_skippedLineF(skip))
        report = "\n".join(lines)
        result = {
            "status": "no_selection",
            "ok": False,
            "message": lines[0],
            "report": report,
            "lines": lines,
            "total": len(skipped),
            "succeeded": 0,
            "skipped": len(skipped),
            "failed": 0,
            "duplicate_count": resolved["duplicate_count"],
            "ignored_count": resolved["ignored_count"],
            "results": [],
            "skipped_items": skipped,
            "preview": bool(preview),
            "previewed_descs": [],
        }
        _verbosePrintF(report, verbose)
        return result

    baseline = (base_data if base_data is not None
                else thLoadBaselineF(xgen_dir=xgen_dir,
                                     baseline_path=baseline_path))
    results = []
    cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME)
    try:
        for entry in curves:
            try:
                item = _fixCurveImplF(
                    entry["tr"], entry["shape"], base_data=baseline,
                    snap_root=snap_root,
                    root_clearance=root_clearance,
                    curve_clearance=curve_clearance,
                    mask_root_radius=mask_root_radius,
                    scalp_shape=scalp_shape, xgen_dir=xgen_dir,
                    baseline_path=baseline_path, backup_dir=backup_dir,
                    iterations=iterations, residual_iters=residual_iters,
                    preview=False, select_new_guide=False)
            except _GuideFixError as exc:
                item = {
                    "status": exc.status,
                    "ok": False,
                    "message": exc.message,
                    "report": exc.message,
                    "lines": [exc.message],
                    "curve": entry["tr"],
                    "curve_name": entry["tr"].split("|")[-1],
                }
            except Exception as exc:
                message = tr(
                    "xgen_guide_fix.core.message.unexpected_error_fmt",
                    p0=exc)
                item = {
                    "status": "unexpected_error",
                    "ok": False,
                    "message": message,
                    "report": message,
                    "lines": [message],
                    "curve": entry["tr"],
                    "curve_name": entry["tr"].split("|")[-1],
                }
            results.append(item)
    finally:
        cmds.undoInfo(closeChunk=True)

    preview_descs = []
    if preview:
        for item in results:
            if item.get("ok") and item.get("desc") not in preview_descs:
                preview_descs.append(item["desc"])
        for desc in preview_descs:
            _previewDescF(desc)
        for item in results:
            if item.get("ok"):
                item["preview"] = True

    lines = []
    succeeded = 0
    failed = 0
    for item in results:
        if item.get("ok"):
            succeeded += 1
            lines.extend(item.get("lines") or [])
        else:
            failed += 1
            lines.append(tr(
                "xgen_guide_fix.core.message.report_curve_failed_fmt",
                p0=item.get("curve_name", ""),
                p1=item.get("message", "")))
    for skip in skipped:
        lines.append(_skippedLineF(skip))
    total = len(curves) + len(skipped)
    lines.append(tr(
        "xgen_guide_fix.core.message.report_multi_summary_fmt",
        succeeded=succeeded, skipped=len(skipped),
        failed=failed, total=total))
    if failed == 0:
        status = "ok"
    elif succeeded > 0:
        status = "partial"
    else:
        status = "failed"
    report = "\n".join(lines)
    result = {
        "status": status,
        "ok": status == "ok",
        "report": report,
        "lines": lines,
        "total": total,
        "succeeded": succeeded,
        "skipped": len(skipped),
        "failed": failed,
        "duplicate_count": resolved["duplicate_count"],
        "ignored_count": resolved["ignored_count"],
        "results": results,
        "skipped_items": skipped,
        "preview": bool(preview),
        "previewed_descs": preview_descs,
    }
    _verbosePrintF(report, verbose)
    return result
