# -*- coding:utf-8 -*-
r"""XGen Interactive Groom 髮絲穿插頭皮校正核心（thXGenScalpClearance）。

用途
----
對 cache-based XGen Interactive Groom（例如 Hinako 的
``xgmSplineCache -> xgmModifierSculpt -> xgmSplineDescription``）做頭皮穿插
預檢與校正。幾何計算使用目前 evaluated splines，只推實際穿入頭皮的 CV 以及
段中點修正需要的端點，髮根預設固定；結果以「原 base cache + delta」寫成新的
唯一 Alembic cache，插回原 cache 與既有 sculpt 之間，因此保留 active Sculpt
與既有手梳結果，舊 cache 連接可用 ``thXgenScalpClearanceRestoreF`` 還原。

用法
----
Script Editor（Python）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thXgenScalpClearance as xgsc

    xgsc.thXgenScalpClearanceDiscoverF()
    xgsc.thXgenScalpClearanceInspectF(scalp="SCALP_grow", scope="all")
    xgsc.thXgenScalpClearanceApplyF(scalp="SCALP_grow", scope="all", margin=0.05)
    xgsc.thXgenScalpClearanceRestoreF()

不做的事
--------
* 不建立 UI、不 import Qt／PySide／rig。
* 不支援含 Sculpt 以外 modifier（Scale／Guide／Clump／Noise／Cut／Collision）
  的 chain，也不支援沒有 xgmSplineCache 的 base 描述；遇到時明確回報 skip／錯誤，
  不嘗試重接或修改既有 chain。
* 不修改原 Alembic cache 檔、不覆寫既有檔案；新檔名唯一，失敗時刪除本次產生的
  新檔與新節點並還原既有接線。
* 不處理 Length；Length 直接使用 Maya 原生 XGen Length 筆刷。
* 不在 import 時操作場景；所有場景動作都在公開 ``th...F`` 函式內發生。
"""

from __future__ import annotations

import math
import os
import re
import shutil
import tempfile
import time
import uuid

try:  # 以套件成員載入（建議）
    from .i18n import tr
except ImportError:  # 以頂層模組載入
    from thRigToolsFiles.i18n import tr

__version__ = "1.0.0"

CHUNK_NAME = "thXgenScalpClearance"
TOOL_LOG_PREFIX = "[thXGenScalpClearance]"

DEFAULT_SCALP = "SCALP_grow"
DEFAULT_MARGIN_CM = 0.05
DEFAULT_MIDPOINT_CLEARANCE_CM = 0.01

#: 小於此深度（cm）的表面內數值視為數值誤差，不列為穿入。
PENETRATION_TOLERANCE_CM = 0.005
MAX_PUSH_CM = 1.5
MAX_CV_ITER = 8
MAX_MID_ITER = 10
MAX_FINAL_PASS = 4

SCOPE_ALL = "all"
SCOPE_DESCRIPTIONS = "descriptions"
SCOPE_XGEN_SELECT = "xgen_select"
VALID_SCOPES = (SCOPE_ALL, SCOPE_DESCRIPTIONS, SCOPE_XGEN_SELECT)

ATTR_MANAGED = "thXgscManaged"
ATTR_TOKEN = "thXgscToken"
ATTR_PREV_SOURCE = "thXgscPrevSource"
ATTR_PREV_SOURCE_UUID = "thXgscPrevSourceUuid"
ATTR_NEW_FILE = "thXgscNewFile"
ATTR_DESC = "thXgscDesc"
ATTR_PREV_DEST = "thXgscPrevDest"

CACHE_SCALAR_ATTRS = (
    "startFrame",
    "endFrame",
    "time",
    "speed",
    "offset",
    "cycleType",
    "width",
    "widthTaper",
    "widthTaperStart",
)

__all__ = [
    "thXgenScalpClearanceDiscoverF",
    "thXgenScalpClearanceInspectF",
    "thXgenScalpClearanceApplyF",
    "thXgenScalpClearanceRestoreF",
]


# ---------------------------------------------------------------------------
# 基本工具

def _cmdsF():
    import maya.cmds as cmds
    return cmds


def _logF(message_key, params=None, verbose=True):
    message = tr(message_key, **(params or {}))
    if verbose:
        for line in str(message).splitlines() or [""]:
            print("%s %s" % (TOOL_LOG_PREFIX, line) if line else TOOL_LOG_PREFIX)
    return message


def _normalizeMessageKeyF(message_key):
    if (isinstance(message_key, str)
            and not message_key.startswith("xgen_scalp_clearance.")):
        return "xgen_scalp_clearance.core.message." + message_key
    return message_key


def _errorResultF(status, message_key, params=None, verbose=False, **extra):
    message_key = _normalizeMessageKeyF(message_key)
    message = _logF(message_key, params, verbose)
    result = {
        "status": status,
        "ok": False,
        "message_key": message_key,
        "message": message,
        "message_params": dict(params or {}),
    }
    result.update(extra)
    return result


def _safeRemoveFileF(path):
    if not path:
        return True
    import gc
    for _ in range(6):
        try:
            if os.path.exists(path):
                os.remove(path)
            return True
        except Exception:
            gc.collect()
            time.sleep(0.05)
    return not os.path.exists(path)


def _ensureXgenF():
    cmds = _cmdsF()
    if not hasattr(cmds, "xgmSplineQuery"):
        try:
            cmds.loadPlugin("xgenToolkit", quiet=True)
        except Exception:
            pass
    return hasattr(cmds, "xgmSplineQuery") and hasattr(cmds, "xgmSplineCache")


def _validateParamsF(margin, fix_midpoints, midpoint_clearance, fix_roots):
    try:
        margin = float(margin)
    except (TypeError, ValueError):
        return None, ("invalid_margin_fmt", {"p0": margin})
    if not math.isfinite(margin) or margin < 0.0:
        return None, ("invalid_margin_fmt", {"p0": margin})
    try:
        midpoint_clearance = float(midpoint_clearance)
    except (TypeError, ValueError):
        return None, ("invalid_midpoint_clearance_fmt", {"p0": midpoint_clearance})
    if not math.isfinite(midpoint_clearance) or midpoint_clearance < 0.0:
        return None, ("invalid_midpoint_clearance_fmt", {"p0": midpoint_clearance})
    return {
        "margin": margin,
        "fix_midpoints": bool(fix_midpoints),
        "midpoint_clearance": midpoint_clearance,
        "fix_roots": bool(fix_roots),
    }, None


def _isGuideDescriptionF(cmds, shape):
    try:
        outs = cmds.listConnections(
            shape + ".outSplineData", s=False, d=True, plugs=True,
            fullNodeName=True) or []
    except Exception:
        return False
    if not outs:
        return False
    return all(str(plug).endswith(".inGuideData") for plug in outs)


def _descriptionBaseNameF(shape):
    short = shape.rsplit("|", 1)[-1]
    if short.endswith("Shape") and len(short) > 5:
        return short[:-5]
    return short


def _resolveCacheFilePathF(cmds, cache_node):
    try:
        fileName = cmds.getAttr(cache_node + ".fileName") or ""
    except Exception:
        return ""
    if not fileName:
        return ""
    if os.path.isabs(fileName):
        return os.path.normpath(fileName)
    expanded = fileName
    try:
        expanded = cmds.workspace(expandName=fileName) or fileName
    except Exception:
        pass
    if expanded and os.path.exists(expanded):
        return os.path.normpath(expanded)
    scene = ""
    try:
        scene = cmds.file(q=True, sn=True) or ""
    except Exception:
        pass
    if scene:
        candidate = os.path.normpath(os.path.join(os.path.dirname(scene), fileName))
        if os.path.exists(candidate):
            return candidate
    return os.path.normpath(fileName)


def _analyzeDescriptionF(cmds, shape):
    """解析單一 xgmSplineDescription 的上游 chain 與支援狀態。"""
    shape_short = shape.rsplit("|", 1)[-1]
    name = _descriptionBaseNameF(shape)
    info = {
        "name": name,
        "shape": shape,
        "shape_name": shape_short,
        "supported": False,
        "status": "unsupported",
        "reason": "",
        "reason_params": {},
        "chain": [],
        "chain_types": [],
        "cache": "",
        "cache_file": "",
        "cache_file_raw": "",
        "active_description": "",
        "cache_out_plug": "",
        "active_sculpt": "",
        "spline_count": 0,
        "selected_count": 0,
    }
    if _isGuideDescriptionF(cmds, shape):
        info["status"] = "guide_data"
        info["reason"] = "guide_data"
        return info

    # 查 spline 數量與 XGen Select 選取數（失敗時保留 0）
    try:
        info["spline_count"] = int(cmds.xgmSplineQuery(shape, splineCount=True) or 0)
    except Exception:
        info["spline_count"] = 0
    try:
        info["selected_count"] = int(
            cmds.xgmSplineQuery(shape, selectedSplineCount=True) or 0)
    except Exception:
        info["selected_count"] = 0
    try:
        active = cmds.listConnections(
            shape + ".activeSculpt", s=True, d=False, fullNodeName=True) or []
        info["active_sculpt"] = active[0] if active else ""
    except Exception:
        info["active_sculpt"] = ""

    chain_up = []
    types_up = []
    unsupported_types = []
    found_cache = ""
    stopped_reason = ""
    visited = set()
    cur_plug = shape + ".inSplineData"
    for _step in range(64):
        if cur_plug in visited:
            stopped_reason = "cycle"
            break
        visited.add(cur_plug)
        try:
            sources = cmds.listConnections(
                cur_plug, s=True, d=False, plugs=True, fullNodeName=True) or []
        except Exception:
            sources = []
        if not sources:
            if not chain_up:
                stopped_reason = "no_input"
            break
        if len(sources) > 1:
            stopped_reason = "multiple_inputs"
            break
        node = str(sources[0]).rsplit(".", 1)[0]
        try:
            node_type = cmds.nodeType(node)
        except Exception:
            stopped_reason = "unknown_node"
            break
        chain_up.append(node)
        types_up.append(node_type)
        if node_type == "xgmSplineCache":
            found_cache = node
            break
        if node_type == "xgmModifierSculpt":
            cur_plug = node + ".inSplineData"
            continue
        if node_type.startswith("xgmModifier"):
            unsupported_types.append(node_type)
            cur_plug = node + ".inSplineData"
            continue
        # xgmSplineBase／其他非 modifier 節點：紀錄後停止
        unsupported_types.append(node_type)
        break

    chain_nodes = list(reversed(chain_up))
    chain_types = list(reversed(types_up))
    info["chain"] = chain_nodes + [shape_short]
    info["chain_types"] = chain_types + ["xgmSplineDescription"]

    if stopped_reason == "cycle":
        info["reason"] = "unsupported_chain_cycle"
        return info
    if stopped_reason == "multiple_inputs":
        info["reason"] = "unsupported_multiple_inputs"
        return info
    if not found_cache:
        if unsupported_types:
            info["reason"] = "unsupported_chain"
            info["reason_params"] = {"p0": ", ".join(unsupported_types)}
        elif stopped_reason == "no_input":
            info["reason"] = "unsupported_no_input"
        else:
            info["reason"] = "unsupported_no_cache"
        return info

    info["cache"] = found_cache
    try:
        info["active_description"] = cmds.getAttr(
            found_cache + ".activeDescription") or ""
    except Exception:
        info["active_description"] = ""
    try:
        raw = cmds.getAttr(found_cache + ".fileName") or ""
    except Exception:
        raw = ""
    info["cache_file_raw"] = raw
    info["cache_file"] = _resolveCacheFilePathF(cmds, found_cache)

    if unsupported_types:
        info["reason"] = "unsupported_chain"
        info["reason_params"] = {"p0": ", ".join(unsupported_types)}
        return info
    if stopped_reason in ("cycle", "multiple_inputs"):
        info["reason"] = "unsupported_chain"
        info["reason_params"] = {"p0": stopped_reason}
        return info
    if info["active_description"] != name:
        info["reason"] = "cache_description_mismatch"
        info["reason_params"] = {
            "p0": found_cache,
            "p1": info["active_description"] or "(empty)",
        }
        return info
    if not info["cache_file"] or not os.path.isfile(info["cache_file"]):
        info["reason"] = "missing_cache_file"
        info["reason_params"] = {"p0": info["cache_file"] or raw or "(empty)"}
        return info

    try:
        outs = cmds.listConnections(
            found_cache + ".outSplineData", s=False, d=True, plugs=True,
            fullNodeName=True) or []
    except Exception:
        outs = []
    if len(outs) != 1:
        info["reason"] = "unsupported_cache_output"
        info["reason_params"] = {"p0": len(outs)}
        return info
    out_node = str(outs[0]).rsplit(".", 1)[0]
    expected_next = chain_nodes[1] if len(chain_nodes) > 1 else shape
    if out_node != expected_next and out_node.rsplit("|", 1)[-1] != expected_next.rsplit("|", 1)[-1]:
        info["reason"] = "unsupported_cache_output"
        info["reason_params"] = {"p0": outs[0]}
        return info

    info["cache_out_plug"] = str(outs[0])
    # 確認 cache->...->shape 這條路徑只有 Sculpt modifier（或直接進 shape）
    modifier_types = [t for t in chain_types if t != "xgmSplineCache"]
    if any(t != "xgmModifierSculpt" for t in modifier_types):
        info["reason"] = "unsupported_chain"
        info["reason_params"] = {"p0": ", ".join(modifier_types)}
        return info

    info["supported"] = True
    info["status"] = "supported"
    info["reason"] = ""
    info["reason_params"] = {}
    return info


def thXgenScalpClearanceDiscoverF(verbose=False):
    """回傳場景中的 XGen IG 描述、支援狀態與 SCALP_grow 預設頭皮。"""
    cmds = _cmdsF()
    result = {
        "status": "ok",
        "ok": True,
        "descriptions": [],
        "supported": [],
        "unsupported": [],
        "scalp_default": "",
        "scalp_default_exists": False,
        "message_key": "",
        "message": "",
    }
    if not _ensureXgenF():
        err = _errorResultF(
            "xgen_unavailable", "xgen_scalp_clearance.core.message.xgen_unavailable",
            verbose=False)
        err.update(result)
        return err
    try:
        if cmds.ls(DEFAULT_SCALP, long=True):
            result["scalp_default"] = DEFAULT_SCALP
            result["scalp_default_exists"] = True
    except Exception:
        pass

    shapes = cmds.ls(type="xgmSplineDescription", long=True) or []
    descriptions = []
    for shape in sorted(shapes):
        info = _analyzeDescriptionF(cmds, shape)
        if info["status"] == "guide_data":
            continue
        descriptions.append(info)
    supported = [d for d in descriptions if d["supported"]]
    unsupported = [d for d in descriptions if not d["supported"]]
    descriptions.sort(key=lambda d: (0 if d["supported"] else 1, d["name"].lower()))
    result["descriptions"] = descriptions
    result["supported"] = supported
    result["unsupported"] = unsupported
    result["supported_count"] = len(supported)
    result["unsupported_count"] = len(unsupported)
    return result


def _resolveScalpF(scalp):
    cmds = _cmdsF()
    if not scalp or not str(scalp).strip():
        return None, ("scalp_missing", {})
    raw = str(scalp).strip()
    try:
        matches = cmds.ls(raw, long=True) or []
    except Exception:
        matches = []
    if not matches:
        return None, ("scalp_not_found_fmt", {"p0": raw})
    if len(matches) > 1:
        return None, ("scalp_ambiguous_fmt", {"p0": ", ".join(matches)})
    node = matches[0]
    try:
        node_type = cmds.nodeType(node)
    except Exception:
        return None, ("scalp_not_mesh_fmt", {"p0": node})
    if node_type == "transform":
        shapes = []
        try:
            shapes = cmds.listRelatives(
                node, shapes=True, fullPath=True, type="mesh") or []
            shapes = [s for s in shapes
                      if not cmds.getAttr(s + ".intermediateObject")]
        except Exception:
            shapes = []
        if not shapes:
            return None, ("scalp_not_mesh_fmt", {"p0": node})
        if len(shapes) > 1:
            return None, ("scalp_ambiguous_shape_fmt", {"p0": ", ".join(shapes)})
        shape = shapes[0]
        transform = node
    elif node_type == "mesh":
        shape = node
        parents = cmds.listRelatives(node, parent=True, fullPath=True) or []
        transform = parents[0] if parents else node
    else:
        return None, ("scalp_not_mesh_fmt", {"p0": node})
    try:
        faces = int(cmds.polyEvaluate(shape, face=True) or 0)
        verts = int(cmds.polyEvaluate(shape, vertex=True) or 0)
    except Exception:
        faces = verts = 0
    if faces <= 0 or verts <= 0:
        return None, ("scalp_empty_fmt", {"p0": shape})
    return {
        "shape": shape,
        "transform": transform,
        "name": transform.rsplit("|", 1)[-1],
        "path": transform,
    }, None


def _resolveTargetsF(scope, descriptions):
    """回傳 (targets, skipped_unsupported, errorTuple)。"""
    if scope not in VALID_SCOPES:
        return None, None, ("invalid_scope_fmt", {"p0": scope})
    discovered = thXgenScalpClearanceDiscoverF(verbose=False)
    if not discovered.get("ok"):
        return None, None, (
            discovered.get("message_key", "xgen_scalp_clearance.core.message.xgen_unavailable"),
            discovered.get("message_params", {}),
        )
    all_descs = discovered["descriptions"]
    by_name = {}
    by_shape = {}
    for desc in all_descs:
        by_name[desc["name"]] = desc
        by_shape[desc["shape"]] = desc
        by_shape[desc["shape_name"]] = desc

    if scope == SCOPE_ALL:
        targets = [d for d in all_descs if d["supported"]]
        skipped = [d for d in all_descs if not d["supported"]]
        if not targets:
            return None, None, ("no_supported_descriptions", {
                "p0": ", ".join(d["name"] for d in skipped) or "(none)"})
        return targets, skipped, None

    if scope == SCOPE_DESCRIPTIONS:
        requested = descriptions
        if isinstance(requested, str):
            requested = [requested]
        if not requested:
            return None, None, ("no_descriptions_selected", {})
        targets = []
        seen = set()
        bad = []
        unknown = []
        for raw in requested:
            key = str(raw)
            desc = by_name.get(key) or by_shape.get(key)
            if desc is None:
                # 也接受完整路徑
                for candidate in all_descs:
                    if candidate["shape"] == key or candidate["shape_name"] == key:
                        desc = candidate
                        break
            if desc is None:
                unknown.append(key)
                continue
            if not desc["supported"]:
                bad.append("%s (%s)" % (desc["name"], _formatReasonF(desc)))
                continue
            if desc["name"] in seen:
                continue
            seen.add(desc["name"])
            targets.append(desc)
        if unknown:
            return None, None, ("unknown_description_fmt", {"p0": ", ".join(unknown)})
        if bad:
            return None, None, ("selected_descriptions_unsupported_fmt", {"p0": "; ".join(bad)})
        if not targets:
            return None, None, ("no_descriptions_selected", {})
        return targets, [], None

    # SCOPE_XGEN_SELECT
    supported_selected = [d for d in all_descs if d["supported"] and d["selected_count"] > 0]
    unsupported_selected = [d for d in all_descs if not d["supported"] and d["selected_count"] > 0]
    if unsupported_selected:
        details = "; ".join("%s (%s)" % (d["name"], _formatReasonF(d))
                            for d in unsupported_selected)
        return None, None, ("xgen_selection_unsupported_fmt", {"p0": details})
    if not supported_selected:
        return None, None, ("no_xgen_selection", {})
    return supported_selected, [], None


def _formatReasonF(desc):
    """將描述的不支援原因轉成目前語系文字（供 UI／訊息使用）。"""
    reason = desc.get("reason") or ""
    params = desc.get("reason_params") or {}
    keyMap = {
        "guide_data": "xgen_scalp_clearance.ui.desc.reason_guide_data",
        "unsupported_chain": "xgen_scalp_clearance.ui.desc.reason_unsupported_chain",
        "unsupported_chain_cycle": "xgen_scalp_clearance.ui.desc.reason_unsupported_chain_cycle",
        "unsupported_multiple_inputs": "xgen_scalp_clearance.ui.desc.reason_multiple_inputs",
        "unsupported_no_input": "xgen_scalp_clearance.ui.desc.reason_no_input",
        "unsupported_no_cache": "xgen_scalp_clearance.ui.desc.reason_no_cache",
        "unsupported_cache_output": "xgen_scalp_clearance.ui.desc.reason_cache_output",
        "cache_description_mismatch": "xgen_scalp_clearance.ui.desc.reason_cache_mismatch",
        "missing_cache_file": "xgen_scalp_clearance.ui.desc.reason_missing_cache",
    }
    key = keyMap.get(reason, "xgen_scalp_clearance.ui.desc.reason_unknown")
    if reason == "unsupported_chain":
        return tr(key, p0=params.get("p0", ""))
    if reason in ("cache_description_mismatch", "missing_cache_file", "unsupported_cache_output"):
        return tr(key, p0=params.get("p0", ""))
    return tr(key)


def _prepareContextF(scalp, scope, descriptions, margin, fix_midpoints,
                     midpoint_clearance, fix_roots, output_dir=None,
                     verbose=False):
    params, paramErr = _validateParamsF(
        margin, fix_midpoints, midpoint_clearance, fix_roots)
    if paramErr is not None:
        return None, _errorResultF("invalid_parameters", paramErr[0], paramErr[1], verbose)
    if not _ensureXgenF():
        return None, _errorResultF(
            "xgen_unavailable", "xgen_scalp_clearance.core.message.xgen_unavailable",
            verbose=verbose)
    scalpInfo, scalpErr = _resolveScalpF(scalp)
    if scalpErr is not None:
        return None, _errorResultF("invalid_scalp", scalpErr[0], scalpErr[1], verbose)
    targets, skipped, targetErr = _resolveTargetsF(scope, descriptions)
    if targetErr is not None:
        return None, _errorResultF("invalid_scope", targetErr[0], targetErr[1], verbose)
    if not targets:
        return None, _errorResultF(
            "no_targets", "xgen_scalp_clearance.core.message.no_supported_descriptions",
            verbose=verbose)
    cmds = _cmdsF()
    try:
        import numpy as np
        from alembic import Abc as A  # noqa: F401
        import imath as M  # noqa: F401
        meshData = _extractScalpMeshF(scalpInfo["shape"], np)
    except Exception as exc:
        return None, _errorResultF(
            "scalp_mesh_failed", "xgen_scalp_clearance.core.message.scalp_mesh_failed_fmt",
            {"p0": str(exc)}, verbose)
    try:
        meshIndex = _buildMeshIndexF(meshData["V"], meshData["F"], np)
    except Exception as exc:
        return None, _errorResultF(
            "scalp_mesh_failed", "xgen_scalp_clearance.core.message.scalp_mesh_failed_fmt",
            {"p0": str(exc)}, verbose)
    ctx = {
        "scalp": scalpInfo,
        "mesh": meshData,
        "mesh_index": meshIndex,
        "scope": scope,
        "targets": targets,
        "skipped": skipped,
        "params": params,
        "output_dir": output_dir,
        "verbose": verbose,
    }
    return ctx, None


# ---------------------------------------------------------------------------
# 頭皮網格與 signed distance

def _extractScalpMeshF(shape, np):
    import maya.api.OpenMaya as om
    selection = om.MSelectionList()
    selection.add(shape)
    dag = selection.getDagPath(0)
    if dag.node().apiType() == om.MFn.kTransform:
        dag.extendToShape()
    meshFn = om.MFnMesh(dag)
    pts = meshFn.getPoints(om.MSpace.kWorld)
    V = np.array([[p.x, p.y, p.z] for p in pts], dtype=np.float64)
    counts, indices = meshFn.getTriangles()
    countsArr = np.asarray(counts, dtype=np.int32)
    idxArr = np.asarray(indices, dtype=np.int32)
    tris = []
    if countsArr.size and countsArr.sum() > 0 and idxArr.size == int(countsArr.sum()) * 3:
        pos = 0
        for c in countsArr.tolist():
            for _ in range(int(c)):
                tris.append((int(idxArr[pos]), int(idxArr[pos + 1]), int(idxArr[pos + 2])))
                pos += 3
    elif idxArr.size % 3 == 0 and idxArr.size > 0:
        tris = [(int(idxArr[i]), int(idxArr[i + 1]), int(idxArr[i + 2]))
                for i in range(0, idxArr.size, 3)]
    if not tris:
        raise RuntimeError("scalp mesh has no triangles: %s" % shape)
    F = np.asarray(tris, dtype=np.int32)
    if V.shape[0] == 0:
        raise RuntimeError("scalp mesh has no vertices: %s" % shape)
    return {"V": V, "F": F, "shape": shape, "vertex_count": int(V.shape[0]),
            "triangle_count": int(F.shape[0])}


def _buildMeshIndexF(V, F, np):
    tri = V[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    fn = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-15)
    h = 1.2
    vmin = V.min(0) - 2.0
    vmax = V.max(0) + 2.0
    cmin = np.floor((tri.min(1) - vmin) / h).astype(np.int32)
    cmax = np.floor((tri.max(1) - vmin) / h).astype(np.int32)
    grid = {}
    for t in range(len(F)):
        for ix in range(int(cmin[t, 0]), int(cmax[t, 0]) + 1):
            for iy in range(int(cmin[t, 1]), int(cmax[t, 1]) + 1):
                for iz in range(int(cmin[t, 2]), int(cmax[t, 2]) + 1):
                    grid.setdefault((ix, iy, iz), []).append(t)
    return {
        "vmin": vmin,
        "vmax": vmax,
        "h": h,
        "grid": grid,
        "fn": fn,
        "A0": tri[:, 0].copy(),
        "B0": tri[:, 1].copy(),
        "C0": tri[:, 2].copy(),
        "AB0": (tri[:, 1] - tri[:, 0]).copy(),
        "AC0": (tri[:, 2] - tri[:, 0]).copy(),
        "bounds_min": V.min(0) - 2.0 * h,
        "bounds_max": V.max(0) + 2.0 * h,
    }


def _closestOnTrisF(points, A0, B0, C0, AB0, AC0):
    import numpy as np
    P = points[:, None, :]
    A = A0[None, :, :]
    B = B0[None, :, :]
    C = C0[None, :, :]
    AB = B - A
    AC = C - A
    AP = P - A
    d1 = np.sum(AB * AP, axis=-1)
    d2 = np.sum(AC * AP, axis=-1)
    BP = P - B
    d3 = np.sum(AB * BP, axis=-1)
    d4 = np.sum(AC * BP, axis=-1)
    CP = P - C
    d5 = np.sum(AB * CP, axis=-1)
    d6 = np.sum(AC * CP, axis=-1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    denom = va + vb + vc
    N, M = d1.shape
    out = np.empty((N, M, 3), dtype=np.float64)

    def set_mask(mask, values):
        ii, jj = np.nonzero(mask)
        if len(ii):
            out[ii, jj] = values

    m = (d1 <= 0) & (d2 <= 0)
    set_mask(m, np.broadcast_to(A0[None], out.shape)[m])
    m = (d3 >= 0) & (d4 <= d3)
    set_mask(m, np.broadcast_to(B0[None], out.shape)[m])
    m = ((vc <= 0) & (d1 >= 0) & (d3 <= 0)
         & ~((d1 <= 0) & (d2 <= 0)) & ~((d3 >= 0) & (d4 <= d3)))
    if m.any():
        ii, jj = np.nonzero(m)
        v = d1[ii, jj] / (d1[ii, jj] - d3[ii, jj])
        out[ii, jj] = A0[jj] + v[:, None] * AB0[jj]
    m = (d6 >= 0) & (d5 <= d6)
    set_mask(m, np.broadcast_to(C0[None], out.shape)[m])
    m = ((vb <= 0) & (d2 >= 0) & (d6 <= 0)
         & ~((d1 <= 0) & (d2 <= 0)) & ~((d6 >= 0) & (d5 <= d6)))
    if m.any():
        ii, jj = np.nonzero(m)
        w = d2[ii, jj] / (d2[ii, jj] - d6[ii, jj])
        out[ii, jj] = A0[jj] + w[:, None] * AC0[jj]
    m = ((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
         & ~((d3 >= 0) & (d4 <= d3)) & ~((d6 >= 0) & (d5 <= d6)))
    if m.any():
        ii, jj = np.nonzero(m)
        w = ((d4[ii, jj] - d3[ii, jj])
             / ((d4[ii, jj] - d3[ii, jj]) + (d5[ii, jj] - d6[ii, jj])))
        out[ii, jj] = B0[jj] + w[:, None] * (C0[jj] - B0[jj])
    m = (~((d1 <= 0) & (d2 <= 0)) & ~((d3 >= 0) & (d4 <= d3))
         & ~((d6 >= 0) & (d5 <= d6))
         & ~((vc <= 0) & (d1 >= 0) & (d3 <= 0))
         & ~((vb <= 0) & (d2 >= 0) & (d6 <= 0))
         & ~((va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)))
    if m.any():
        ii, jj = np.nonzero(m)
        dm = denom[ii, jj]
        dm = np.where(np.abs(dm) < 1e-15, 1.0, dm)
        vv = vb[ii, jj] / dm
        ww = vc[ii, jj] / dm
        out[ii, jj] = A0[jj] + vv[:, None] * AB0[jj] + ww[:, None] * AC0[jj]
    dist = np.linalg.norm(out - points[:, None, :], axis=-1)
    return dist, out


def _querySignedF(points, index, np):
    pts = np.ascontiguousarray(points, dtype=np.float64).reshape(-1, 3)
    N = len(pts)
    sd = np.full(N, np.nan, dtype=np.float64)
    nrm = np.zeros((N, 3), dtype=np.float64)
    cp = np.zeros((N, 3), dtype=np.float64)
    if N == 0:
        return sd, nrm, cp
    bmin = index["bounds_min"]
    bmax = index["bounds_max"]
    mask = ((pts[:, 0] >= bmin[0]) & (pts[:, 0] <= bmax[0])
            & (pts[:, 1] >= bmin[1]) & (pts[:, 1] <= bmax[1])
            & (pts[:, 2] >= bmin[2]) & (pts[:, 2] <= bmax[2]))
    valid_idx = np.nonzero(mask)[0]
    if valid_idx.size == 0:
        return sd, nrm, cp
    vmin = index["vmin"]
    h = index["h"]
    keys = np.floor((pts[valid_idx] - vmin) / h).astype(np.int64)
    cell_pts = {}
    for k, i in zip(map(tuple, keys.tolist()), valid_idx.tolist()):
        cell_pts.setdefault(k, []).append(i)
    grid = index["grid"]
    offsets = [(dx, dy, dz) for dx in (-1, 0, 1)
               for dy in (-1, 0, 1) for dz in (-1, 0, 1)]
    fn = index["fn"]
    A0 = index["A0"]
    B0 = index["B0"]
    C0 = index["C0"]
    AB0 = index["AB0"]
    AC0 = index["AC0"]
    for key, pidx in cell_pts.items():
        cands = None
        for dx, dy, dz in offsets:
            lst = grid.get((key[0] + dx, key[1] + dy, key[2] + dz))
            if lst:
                if cands is None:
                    cands = set(lst)
                else:
                    cands.update(lst)
        if not cands:
            continue
        cand = np.fromiter(cands, dtype=np.int32)
        pidx_arr = np.asarray(pidx, dtype=np.int32)
        chunk = max(1, int(4000000 / max(1, len(cand) * 8)))
        for s in range(0, len(pidx_arr), chunk):
            ii = pidx_arr[s:s + chunk]
            p = pts[ii]
            dd, closest = _closestOnTrisF(
                p, A0[cand], B0[cand], C0[cand], AB0[cand], AC0[cand])
            jbest = dd.argmin(axis=1)
            rows = np.arange(len(ii))
            c = closest[rows, jbest]
            tri_id = cand[jbest]
            n = fn[tri_id]
            sd[ii] = np.sum((p - c) * n, axis=1)
            nrm[ii] = n
            cp[ii] = c
    return sd, nrm, cp


def _queryShapeF(points3d, index, np):
    sh = points3d.shape[:-1]
    sd, nrm, _cp = _querySignedF(points3d.reshape(-1, 3), index, np)
    return sd.reshape(sh), nrm.reshape(sh + (3,))


# ---------------------------------------------------------------------------
# Alembic 讀寫

def _findArchiveChildF(arc, name):
    top = arc.getTop()
    for i in range(top.getNumChildren()):
        child = top.getChild(i)
        if child.getName() == name:
            return child
    return None


def _pointsFromArchiveChildF(child, np):
    points = []
    counts = []
    for i in range(child.getNumChildren()):
        ch = child.getChild(i)
        props = ch.getProperties()
        geom = props.getProperty(".geom")
        if geom is None:
            continue
        nv = np.asarray(
            list(geom.getProperty("nVertices").getValue()), dtype=np.int32)
        raw = np.asarray(
            [tuple(x) for x in geom.getProperty("P").getValue()],
            dtype=np.float32)
        if nv.size == 0:
            continue
        if raw.shape[0] != int(nv.sum()):
            raise RuntimeError("nVertices/P count mismatch")
        if raw.shape[0] % len(nv) != 0:
            raise RuntimeError("variable CV counts are not supported")
        pts = raw.reshape(len(nv), -1, 3)
        points.append(pts)
        counts.append(nv)
    if not points:
        raise RuntimeError("no spline geometry in archive child")
    P = np.concatenate(points, axis=0).astype(np.float64)
    if P.shape[1] < 2:
        raise RuntimeError("curves have fewer than 2 CVs")
    return P, counts


def _readDescriptionPointsF(path, desc_name, np):
    from alembic import Abc as A
    arc = A.IArchive(path)
    child = _findArchiveChildF(arc, desc_name)
    if child is None:
        raise RuntimeError("description %r not found in %s" % (desc_name, path))
    return _pointsFromArchiveChildF(child, np)


def _writeCacheTemplateF(template_path, output_path, updates, np):
    """以 template ABC 為模板複製所有屬性，只更新 updates 描述的 P/.selfBnds。"""
    from alembic import Abc as A
    import imath as M
    if os.path.exists(output_path):
        os.remove(output_path)
    arc = A.IArchive(template_path)
    target = A.OArchive(output_path)
    try:
        def fill_props(srcp, outp, pts_tensor, update):
            pts_flat = np.ascontiguousarray(pts_tensor, dtype=np.float32).reshape(-1, 3)
            for i in range(srcp.getNumProperties()):
                pp = srcp.getProperty(srcp.getPropertyHeader(i).getName())
                key = pp.getName()
                md = pp.getMetaData()
                if pp.isCompound():
                    fill_props(pp, A.OCompoundProperty(outp, key, md),
                               pts_tensor, update)
                    continue
                op = (A.OArrayProperty if pp.isArray() else A.OScalarProperty)(
                    outp, key, pp.getDataType(), md)
                if pp.getNumSamples() != 1:
                    raise RuntimeError("multi-sample cache property not supported: %s" % key)
                value = pp.getValue()
                if update and key == "P":
                    arr = M.V3fArray(pts_flat.shape[0])
                    for j, (x, y, z) in enumerate(pts_flat.tolist()):
                        arr[j] = M.V3f(x, y, z)
                    value = arr
                elif update and key == ".selfBnds":
                    value = M.Box3d(
                        M.V3d(*pts_flat.min(0).tolist()),
                        M.V3d(*pts_flat.max(0).tolist()))
                op.setValue(value)

        top = arc.getTop()
        found_updates = set()
        for ci in range(top.getNumChildren()):
            child = top.getChild(ci)
            name = child.getName()
            update = name in updates
            if update:
                found_updates.add(name)
                pts_all = np.ascontiguousarray(
                    np.asarray(updates[name], dtype=np.float32))
                if pts_all.ndim != 3:
                    raise RuntimeError("updated points must have shape (N, C, 3)")
            else:
                P_child, _counts = _pointsFromArchiveChildF(child, np)
                pts_all = np.ascontiguousarray(P_child, dtype=np.float32)
            ob = A.OObject(target.getTop(), name, child.getMetaData())
            fill_props(child.getProperties(), ob.getProperties(), pts_all, update)
            start = 0
            for i in range(child.getNumChildren()):
                src_ch = child.getChild(i)
                props = src_ch.getProperties()
                geom = props.getProperty(".geom")
                if geom is None:
                    cnt = 0
                else:
                    nv = np.asarray(
                        list(geom.getProperty("nVertices").getValue()),
                        dtype=np.int32)
                    cnt = int(len(nv))
                part = pts_all[start:start + cnt]
                start += cnt
                ch = A.OObject(ob, src_ch.getName(), src_ch.getMetaData())
                fill_props(props, ch.getProperties(), part, update)
            if start != pts_all.shape[0]:
                raise RuntimeError(
                    "point count mismatch for %s: %d != %d"
                    % (name, start, pts_all.shape[0]))
        missing = set(updates) - found_updates
        if missing:
            raise RuntimeError(
                "description(s) not found in template: %s" % ", ".join(sorted(missing)))
    finally:
        try:
            del target
        except Exception:
            pass
        try:
            del arc
        except Exception:
            pass


def _validateWrittenCacheF(path, updates, template_path, np):
    from alembic import Abc as A
    arc = A.IArchive(path)
    top = arc.getTop()
    template_arc = A.IArchive(template_path)
    template_top = template_arc.getTop()
    template_names = sorted(template_top.getChild(i).getName()
                            for i in range(template_top.getNumChildren()))
    names = sorted(top.getChild(i).getName() for i in range(top.getNumChildren()))
    if names != template_names:
        raise RuntimeError("description set changed")
    for name, expected in updates.items():
        child = _findArchiveChildF(arc, name)
        if child is None:
            raise RuntimeError("missing updated description %s" % name)
        got, _counts = _pointsFromArchiveChildF(child, np)
        exp = np.asarray(expected, dtype=np.float32).astype(np.float64)
        if got.shape != exp.shape:
            raise RuntimeError("shape changed for %s" % name)
        if float(np.max(np.abs(got - exp))) > 1e-6:
            raise RuntimeError("point data verification failed for %s" % name)


# ---------------------------------------------------------------------------
# 世界座標與選取索引

def _worldMatrixF(cmds, node):
    import numpy as np
    flat = cmds.getAttr(node + ".worldMatrix")
    if isinstance(flat, (list, tuple)) and len(flat) == 1 and isinstance(
            flat[0], (list, tuple)):
        flat = flat[0]
    return np.asarray(flat, dtype=np.float64).reshape(4, 4)


def _localToWorldF(P, matrix, np):
    return P @ matrix[:3, :3] + matrix[3, :3]


def _worldDeltaToLocalF(deltaWorld, matrix, np):
    inv = np.linalg.inv(matrix[:3, :3])
    return deltaWorld.reshape(-1, 3) @ inv


def _exportEvaluatedF(desc, tmpdir, np):
    cmds = _cmdsF()
    safe = re.sub(r"[^A-Za-z0-9_.-]", "_", desc["name"])
    out_path = os.path.join(
        tmpdir, "eval_%s_%s.abc" % (safe, uuid.uuid4().hex[:8]))
    try:
        frame = float(cmds.currentTime(q=True))
    except Exception:
        frame = 1.0
    frame_text = ("%g" % frame)
    job = (' -file "%s" -df ogawa -fr %s %s -step 1 -wfw -obj %s'
           % (out_path.replace("\\", "/"), frame_text, frame_text, desc["name"]))
    try:
        cmds.xgmSplineCache(export=True, j=job)
    except Exception as exc:
        raise RuntimeError("xgmSplineCache export failed: %s" % exc)
    if not os.path.isfile(out_path):
        raise RuntimeError("xgmSplineCache export did not create file")
    P_cur, _counts = _readDescriptionPointsF(out_path, desc["name"], np)
    return P_cur


def _selectedIndicesViaConvertF(desc, P_cur_local, expected_count, tmpdir, np):
    """用 xgmSplineGeometryConvert(convertSelected=True) 取回選取髮絲索引。

    轉出的 ribbon mesh 每條 spline 為 2*C 個頂點（每 CV 一對左右頂點），
    取每對中點即為 CV 位置，與 evaluated 匯出的曲線做精確唯一匹配；最後刪除
    暫存 mesh 並還原原本的 Maya 選取。
    """
    cmds = _cmdsF()
    import maya.api.OpenMaya as om
    if expected_count <= 0:
        raise RuntimeError("no splines selected")
    N, C, _ = P_cur_local.shape
    orig_sel = cmds.ls(selection=True, long=True) or []
    before_tops = set(cmds.ls(long=True, assemblies=True) or [])
    new_tops = []
    try:
        cmds.xgmSplineGeometryConvert(
            desc["name"], convertSelected=True, combineMesh=True,
            createGuideJoints=False, createStripJoints=False, autoBindSkin=False)
        after_tops = set(cmds.ls(long=True, assemblies=True) or [])
        new_tops = sorted(after_tops - before_tops)
        mesh = None
        for top in new_tops:
            try:
                if cmds.nodeType(top) != "transform":
                    continue
            except Exception:
                continue
            meshes = cmds.listRelatives(
                top, allDescendents=True, fullPath=True, type="mesh") or []
            if meshes:
                mesh = meshes[0]
                break
        if mesh is None:
            raise RuntimeError("convertSelected produced no mesh (selection state not supported)")
        selection = om.MSelectionList()
        selection.add(mesh)
        dag = selection.getDagPath(0)
        fn = om.MFnMesh(dag)
        pts = fn.getPoints(om.MSpace.kObject)
        verts = np.asarray([[p.x, p.y, p.z] for p in pts], dtype=np.float64)
        expected_verts = int(expected_count) * int(C) * 2
        if verts.shape[0] != expected_verts:
            raise RuntimeError(
                "convertSelected vertex count mismatch: %d vs expected %d"
                % (verts.shape[0], expected_verts))
        centers = verts.reshape(int(expected_count), int(C), 2, 3).mean(axis=2)
        matched = _matchConvertedCurvesF(centers, P_cur_local, np)
        if matched is None:
            raise RuntimeError(
                "cannot uniquely match converted ribbons to evaluated splines")
        if len(set(matched.tolist())) != len(matched.tolist()):
            raise RuntimeError(
                "converted ribbons matched duplicate spline indices")
        if len(matched.tolist()) != int(expected_count):
            raise RuntimeError(
                "matched spline count mismatch: %d vs %d"
                % (len(matched.tolist()), int(expected_count)))
        return np.sort(matched)
    finally:
        for top in new_tops:
            try:
                if cmds.objExists(top):
                    cmds.delete(top)
            except Exception:
                pass
        # 刪除所有本次建立的暫存 mesh（含 combineMesh 可能產生的其他頂層）
        for top in new_tops:
            try:
                if cmds.objExists(top):
                    cmds.delete(top)
            except Exception:
                pass
        try:
            if orig_sel:
                cmds.select(orig_sel, r=True)
            else:
                cmds.select(clear=True)
        except Exception:
            pass


def _matchConvertedCurvesF(centers, P_cur_local, np, cell_size=0.05, tolerance=1e-3):
    """將轉出的曲線中心線唯一匹配回 evaluated 曲線索引（不回傳部分匹配）。"""
    M = centers.shape[0]
    N = P_cur_local.shape[0]
    if M == 0 or N == 0:
        return None
    roots = P_cur_local[:, 0, :]
    grid = {}
    cell_keys = np.floor(roots / cell_size).astype(np.int64)
    for i in range(N):
        key = (int(cell_keys[i, 0]), int(cell_keys[i, 1]), int(cell_keys[i, 2]))
        grid.setdefault(key, []).append(i)
    out = np.full(M, -1, dtype=np.int64)
    used = set()
    for k in range(M):
        center = centers[k]
        if not np.all(np.isfinite(center)):
            return None
        root = center[0]
        ck = np.floor(root / cell_size).astype(np.int64)
        candidates = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    lst = grid.get((int(ck[0]) + dx, int(ck[1]) + dy,
                                    int(ck[2]) + dz))
                    if lst:
                        candidates.extend(lst)
        if not candidates:
            return None
        cand = np.asarray(sorted(set(candidates)), dtype=np.int64)
        err = np.max(np.abs(P_cur_local[cand] - center[None, :, :]), axis=(1, 2))
        good = np.nonzero(err <= tolerance)[0]
        if good.size == 0:
            return None
        # 允許同一 root 位置的重複曲線，但必須只有唯一一條在 tolerance 內吻合
        if good.size > 1:
            best = float(np.min(err[good]))
            # 若多條完全相同（重複曲線），仍無法唯一對應 → 視為不可靠
            if np.sum(err[good] <= max(tolerance, best + 1e-6)) != 1:
                return None
            pick = good[int(np.argmin(err[good]))]
        else:
            pick = good[0]
        idx = int(cand[pick])
        if idx in used:
            return None
        used.add(idx)
        out[k] = idx
    return out


# ---------------------------------------------------------------------------
# 預檢與校正計算

def _emptyStatsF(desc):
    return {
        "name": desc["name"],
        "shape": desc["shape"],
        "chain": list(desc.get("chain") or []),
        "chain_types": list(desc.get("chain_types") or []),
        "cache": desc.get("cache") or "",
        "cache_file": desc.get("cache_file") or "",
        "active_sculpt": desc.get("active_sculpt") or "",
        "strands_total": 0,
        "strands_target": 0,
        "cv_total": 0,
        "penetrating_cv": 0,
        "penetrating_strands": 0,
        "root_inside_cv": 0,
        "root_inside_strands": 0,
        "depth_max_cm": 0.0,
        "depth_mean_cm": 0.0,
        "depth_p90_cm": 0.0,
        "midpoint_penetrating": 0,
        "midpoint_penetrating_strands": 0,
        "affected_strands": 0,
        "affected_bbox_min": None,
        "affected_bbox_max": None,
        "affected_bbox_is_world": True,
        "clean": True,
    }


def _selectionInfoF(desc, P_cur_local, tmpdir, np, verbose=False):
    cmds = _cmdsF()
    try:
        selected_count = int(cmds.xgmSplineQuery(desc["shape"], selectedSplineCount=True) or 0)
    except Exception:
        selected_count = 0
    if selected_count <= 0:
        raise RuntimeError(tr("xgen_scalp_clearance.core.message.no_xgen_selection"))
    indices = _selectedIndicesViaConvertF(
        desc, P_cur_local, selected_count, tmpdir, np)
    return indices


def _computePrecheckStatsF(desc, P_world_target, target_indices, params, index, np,
                           return_arrays=False):
    stats = _emptyStatsF(desc)
    N, C, _ = P_world_target.shape
    stats["strands_total"] = int(P_world_target.shape[0]) if target_indices is None else None
    stats["strands_target"] = int(len(target_indices)) if target_indices is not None else int(N)
    stats["cv_total"] = int(stats["strands_target"] * C)
    sd, nrm = _queryShapeF(P_world_target, index, np)
    near = ~np.isnan(sd)
    pen = near & (sd < -PENETRATION_TOLERANCE_CM)
    root_pen = pen[:, 0] if C > 0 else np.zeros(len(sd), bool)
    nonroot_pen = pen.copy()
    if C > 0:
        nonroot_pen[:, 0] = False
    stats["penetrating_cv"] = int(nonroot_pen.sum())
    stats["penetrating_strands"] = int(nonroot_pen.any(axis=1).sum())
    stats["root_inside_cv"] = int(root_pen.sum())
    stats["root_inside_strands"] = int(root_pen.sum())
    depths = -sd[pen]
    if depths.size:
        stats["depth_max_cm"] = float(depths.max())
        stats["depth_mean_cm"] = float(depths.mean())
        stats["depth_p90_cm"] = float(np.quantile(depths, 0.9))
    mid_bad = np.zeros((N, max(0, C - 1)), dtype=bool)
    sdm = np.full((N, max(0, C - 1)), np.nan, dtype=np.float64)
    nrmm = np.zeros((N, max(0, C - 1), 3), dtype=np.float64)
    if params["fix_midpoints"] and C > 1:
        mid = (P_world_target[:, :-1] + P_world_target[:, 1:]) * 0.5
        sdm, nrmm = _queryShapeF(mid, index, np)
        mid_bad = (~np.isnan(sdm)) & (sdm < -PENETRATION_TOLERANCE_CM)
        stats["midpoint_penetrating"] = int(mid_bad.sum())
        stats["midpoint_penetrating_strands"] = int(mid_bad.any(axis=1).sum())
    affected_mask = nonroot_pen.any(axis=1)
    if stats["root_inside_cv"] and not params["fix_roots"]:
        affected_mask = affected_mask | root_pen
    if params["fix_midpoints"] and mid_bad.size:
        affected_mask = affected_mask | mid_bad.any(axis=1)
    stats["affected_strands"] = int(affected_mask.sum())
    stats["clean"] = (stats["penetrating_cv"] == 0
                      and stats["midpoint_penetrating"] == 0)
    # 受影響範圍 bbox（世界座標）：穿透 CV 與穿透段中點
    pts = []
    if nonroot_pen.any():
        pts.append(P_world_target[nonroot_pen])
    if params["fix_midpoints"] and mid_bad.any():
        mid = (P_world_target[:, :-1] + P_world_target[:, 1:]) * 0.5
        pts.append(mid[mid_bad])
    if pts:
        all_pts = np.concatenate(pts, axis=0).reshape(-1, 3)
        stats["affected_bbox_min"] = [float(x) for x in all_pts.min(0)]
        stats["affected_bbox_max"] = [float(x) for x in all_pts.max(0)]
    if return_arrays:
        return stats, {"sd": sd, "nrm": nrm, "sdm": sdm, "nrmm": nrmm}
    return stats


def thXgenScalpClearanceInspectF(scalp=DEFAULT_SCALP, scope=SCOPE_ALL,
                                 descriptions=None, margin=DEFAULT_MARGIN_CM,
                                 fix_midpoints=True,
                                 midpoint_clearance=DEFAULT_MIDPOINT_CLEARANCE_CM,
                                 fix_roots=True, verbose=False):
    """預檢：不寫檔、不改場景，回傳每個目標描述與整體的穿插統計。"""
    cmds = _cmdsF()
    ctx, err = _prepareContextF(
        scalp, scope, descriptions, margin, fix_midpoints,
        midpoint_clearance, fix_roots, verbose=verbose)
    if err is not None:
        return err
    import numpy as np
    tmpdir = tempfile.mkdtemp(prefix="thXgenScalpClearance_")
    try:
        params = ctx["params"]
        index = ctx["mesh_index"]
        entries = []
        skipped = [{"name": d["name"], "shape": d["shape"],
                    "status": "unsupported", "reason": d["reason"],
                    "reason_params": d.get("reason_params") or {}}
                   for d in ctx["skipped"]]
        setup_failed = False
        for desc in ctx["targets"]:
            entry = {"status": "ok", "ok": True, "name": desc["name"],
                     "shape": desc["shape"], "stats": _emptyStatsF(desc),
                     "error": ""}
            try:
                P_cur_local = _exportEvaluatedF(desc, tmpdir, np)
                N, C, _ = P_cur_local.shape
                target_indices = None
                if scope == SCOPE_XGEN_SELECT:
                    target_indices = _selectionInfoF(
                        desc, P_cur_local, tmpdir, np, verbose=False)
                    if len(target_indices) == 0:
                        raise RuntimeError(tr("xgen_scalp_clearance.core.message.no_xgen_selection"))
                matrix = _worldMatrixF(cmds, desc["shape"])
                P_world = _localToWorldF(P_cur_local, matrix, np)
                if target_indices is None:
                    P_target = P_world
                else:
                    P_target = P_world[target_indices]
                stats = _computePrecheckStatsF(
                    desc, P_target, target_indices, params, index, np)
                stats["strands_total"] = int(N)
                stats["cv_count"] = int(C)
                entry["stats"] = stats
            except Exception as exc:
                entry["status"] = "error"
                entry["ok"] = False
                entry["error"] = str(exc)
                setup_failed = True
            entries.append(entry)
        ok_count = sum(1 for e in entries if e["ok"])
        if ok_count == 0 and entries:
            status = "error"
            ok = False
            first_err = entries[0].get("error") or ""
            result = {
                "status": status, "ok": ok,
                "scalp": ctx["scalp"],
                "descriptions": entries,
                "skipped": skipped,
                "totals": _summarizeEntriesF(entries),
                "message_key": "xgen_scalp_clearance.core.message.inspect_failed_fmt",
                "message": tr("xgen_scalp_clearance.core.message.inspect_failed_fmt",
                              p0=first_err),
                "message_params": {"p0": first_err},
            }
            if verbose:
                _logF("xgen_scalp_clearance.core.message.inspect_failed_fmt",
                      {"p0": first_err}, True)
            return result
        total = _summarizeEntriesF(entries)
        result = {
            "status": "ok", "ok": True,
            "scalp": ctx["scalp"],
            "descriptions": entries,
            "skipped": skipped,
            "totals": total,
            "message_key": "xgen_scalp_clearance.core.message.inspect_done_fmt",
            "message": tr("xgen_scalp_clearance.core.message.inspect_done_fmt",
                          p0=total["descriptions"], p1=total["penetrating_cv"],
                          p2=total["penetrating_strands"]),
            "message_params": {"p0": total["descriptions"],
                               "p1": total["penetrating_cv"],
                               "p2": total["penetrating_strands"]},
        }
        if verbose:
            _logF("xgen_scalp_clearance.core.message.inspect_done_fmt",
                  result["message_params"], True)
        return result
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _summarizeEntriesF(entries):
    total = {
        "descriptions": 0,
        "strands_target": 0,
        "cv_total": 0,
        "penetrating_cv": 0,
        "penetrating_strands": 0,
        "root_inside_cv": 0,
        "midpoint_penetrating": 0,
        "midpoint_penetrating_strands": 0,
        "affected_strands": 0,
        "depth_max_cm": 0.0,
        "errors": 0,
    }
    for entry in entries:
        if not entry.get("ok"):
            total["errors"] += 1
            continue
        stats = entry.get("stats") or {}
        total["descriptions"] += 1
        total["strands_target"] += int(stats.get("strands_target", 0) or 0)
        total["cv_total"] += int(stats.get("cv_total", 0) or 0)
        total["penetrating_cv"] += int(stats.get("penetrating_cv", 0) or 0)
        total["penetrating_strands"] += int(stats.get("penetrating_strands", 0) or 0)
        total["root_inside_cv"] += int(stats.get("root_inside_cv", 0) or 0)
        total["midpoint_penetrating"] += int(stats.get("midpoint_penetrating", 0) or 0)
        total["midpoint_penetrating_strands"] += int(
            stats.get("midpoint_penetrating_strands", 0) or 0)
        total["affected_strands"] += int(stats.get("affected_strands", 0) or 0)
        total["depth_max_cm"] = max(
            total["depth_max_cm"], float(stats.get("depth_max_cm", 0.0) or 0.0))
    return total


def _pushCvsToMarginF(Qt, row_indices, index, allowed_mask, margin, np,
                      max_iter=MAX_CV_ITER):
    """對指定列的非固定 CV 迭代推到 margin 外；原地修改 Qt。"""
    if len(row_indices) == 0:
        return 0
    moved = 0
    for _ in range(max_iter):
        sdq, nrmq = _queryShapeF(Qt[row_indices], index, np)
        need = (~np.isnan(sdq)) & (sdq < 0.0) & allowed_mask[None, :]
        if not need.any():
            break
        rows, cols = np.where(need)
        push = (margin - sdq[rows, cols])[:, None] * nrmq[rows, cols]
        pn = np.linalg.norm(push, axis=1)
        scale = np.minimum(1.0, MAX_PUSH_CM / np.maximum(pn, 1e-9))
        push = push * scale[:, None]
        sub = Qt[row_indices].copy()
        sub[rows, cols] += push
        Qt[row_indices] = sub
        moved += int(len(rows))
    return moved


def _applyMidpointPushesF(Qt, rows, sdm, nrmm, allowed_mask, mid_target, np):
    """將指定列的穿透段中點推到 mid_target 外；只動可動端點。回傳是否有修改。"""
    bad = (~np.isnan(sdm)) & (sdm < -PENETRATION_TOLERANCE_CM)
    if not bad.any():
        return False
    br, bc = np.where(bad)
    pushes = (mid_target - sdm[br, bc])[:, None] * nrmm[br, bc]
    pn = np.linalg.norm(pushes, axis=1)
    scale = np.minimum(1.0, MAX_PUSH_CM / np.maximum(pn, 1e-9))
    pushes = pushes * scale[:, None]
    for k in range(len(br)):
        a = int(rows[int(br[k])])
        b = int(bc[k])
        push = pushes[k]
        can0 = bool(allowed_mask[b])
        can1 = bool(allowed_mask[b + 1])
        if can0 and can1:
            Qt[a, b] += push
            Qt[a, b + 1] += push
        elif can1:
            d1 = push * 2.0
            p1 = float(np.linalg.norm(d1))
            if p1 > MAX_PUSH_CM:
                d1 = d1 * (MAX_PUSH_CM / p1)
            Qt[a, b + 1] += d1
        elif can0:
            d0 = push * 2.0
            p0 = float(np.linalg.norm(d0))
            if p0 > MAX_PUSH_CM:
                d0 = d0 * (MAX_PUSH_CM / p0)
            Qt[a, b] += d0
    return True


def _computeDescriptionPlanF(desc, ctx, tmpdir, np):
    """計算單一描述的新 base cache 點陣列與統計（純計算，不改場景）。"""
    cmds = _cmdsF()
    params = ctx["params"]
    index = ctx["mesh_index"]
    P_cur_local = _exportEvaluatedF(desc, tmpdir, np)
    N, C, _ = P_cur_local.shape
    if C < 2:
        raise RuntimeError("curves need at least 2 CVs")
    P_base_local, _counts = _readDescriptionPointsF(
        desc["cache_file"], desc["name"], np)
    if P_base_local.shape != P_cur_local.shape:
        raise RuntimeError(
            "cache/current shape mismatch: %s vs %s"
            % (str(P_base_local.shape), str(P_cur_local.shape)))
    target_indices = None
    if ctx["scope"] == SCOPE_XGEN_SELECT:
        target_indices = _selectionInfoF(desc, P_cur_local, tmpdir, np,
                                         verbose=ctx.get("verbose", False))
        if len(target_indices) == 0:
            raise RuntimeError(tr("xgen_scalp_clearance.core.message.no_xgen_selection"))
    matrix = _worldMatrixF(cmds, desc["shape"])
    P_world = _localToWorldF(P_cur_local, matrix, np)
    if target_indices is None:
        P_target = P_world.copy()
    else:
        P_target = P_world[target_indices].copy()
    stats, init = _computePrecheckStatsF(
        desc, P_target, target_indices, params, index, np, return_arrays=True)
    stats["strands_total"] = int(N)
    stats["cv_count"] = int(C)
    sd0 = init["sd"]
    sdm0 = init["sdm"]

    Qt = P_target
    Nt = Qt.shape[0]
    allowed_mask = np.ones(C, dtype=bool)
    if params["fix_roots"]:
        allowed_mask[0] = False
    margin = params["margin"]
    mid_target = params["midpoint_clearance"]

    # 只把真正需要修正的髮絲列入 affected：CV < 0 或（勾選段中點時）中點 < -tol
    need0 = (~np.isnan(sd0)) & (sd0 < 0.0) & allowed_mask[None, :]
    affected = need0.any(axis=1)
    if params["fix_midpoints"] and C > 1:
        bad0 = (~np.isnan(sdm0)) & (sdm0 < -PENETRATION_TOLERANCE_CM)
        affected = affected | bad0.any(axis=1)
    if affected.any():
        _pushCvsToMarginF(Qt, np.nonzero(affected)[0], index, allowed_mask,
                          margin, np, max_iter=MAX_CV_ITER)

    converged = True
    if params["fix_midpoints"] and C > 1:
        for _outer in range(MAX_MID_ITER):
            rows = np.nonzero(affected)[0]
            if len(rows) == 0:
                break
            mid = (Qt[rows, :-1] + Qt[rows, 1:]) * 0.5
            sdm, nrmm = _queryShapeF(mid, index, np)
            if not _applyMidpointPushesF(
                    Qt, rows, sdm, nrmm, allowed_mask, mid_target, np):
                break
            _pushCvsToMarginF(Qt, np.nonzero(affected)[0], index, allowed_mask,
                              margin, np, max_iter=4)
        else:
            rows = np.nonzero(affected)[0]
            if len(rows):
                mid = (Qt[rows, :-1] + Qt[rows, 1:]) * 0.5
                sdm, _nrmm = _queryShapeF(mid, index, np)
                if np.any((~np.isnan(sdm)) & (sdm < -PENETRATION_TOLERANCE_CM)):
                    converged = False

    # 最後只重查受影響髮絲（未受影響者初始已無需修正且未移動）
    sd_final_aff = None
    sdm_final_aff = None
    for _pass in range(MAX_FINAL_PASS):
        rows = np.nonzero(affected)[0]
        if len(rows) == 0:
            break
        sd_aff, _nrm_aff = _queryShapeF(Qt[rows], index, np)
        residual = (~np.isnan(sd_aff)) & (sd_aff < -PENETRATION_TOLERANCE_CM)
        if params["fix_roots"]:
            residual[:, 0] = False
        sdm_aff = None
        nrmm_aff = None
        mid_bad = np.zeros((len(rows), max(0, C - 1)), dtype=bool)
        if params["fix_midpoints"] and C > 1:
            mid = (Qt[rows, :-1] + Qt[rows, 1:]) * 0.5
            sdm_aff, nrmm_aff = _queryShapeF(mid, index, np)
            mid_bad = (~np.isnan(sdm_aff)) & (
                sdm_aff < -PENETRATION_TOLERANCE_CM)
        if not residual.any() and not mid_bad.any():
            sd_final_aff = sd_aff
            sdm_final_aff = sdm_aff
            break
        if residual.any():
            _pushCvsToMarginF(Qt, rows, index, allowed_mask, margin, np,
                              max_iter=4)
        if mid_bad.any():
            _applyMidpointPushesF(Qt, rows, sdm_aff, nrmm_aff, allowed_mask,
                                  mid_target, np)
            _pushCvsToMarginF(Qt, np.nonzero(affected)[0], index,
                              allowed_mask, margin, np, max_iter=4)
    else:
        converged = False
    if not converged:
        raise RuntimeError(tr(
            "xgen_scalp_clearance.core.message.not_converged_fmt",
            p0=desc["name"]))

    rows = np.nonzero(affected)[0]
    if len(rows):
        if sd_final_aff is None:
            sd_final_aff, _nrm_aff = _queryShapeF(Qt[rows], index, np)
        if (params["fix_midpoints"] and C > 1
                and sdm_final_aff is None):
            mid = (Qt[rows, :-1] + Qt[rows, 1:]) * 0.5
            sdm_final_aff, _nrmm = _queryShapeF(mid, index, np)
    else:
        sd_final_aff = np.zeros((0, C), dtype=np.float64)
        sdm_final_aff = (np.zeros((0, C - 1), dtype=np.float64)
                         if (params["fix_midpoints"] and C > 1) else None)

    post_pen = (~np.isnan(sd_final_aff)) & (
        sd_final_aff < -PENETRATION_TOLERANCE_CM)
    if params["fix_roots"] and C > 0:
        post_pen[:, 0] = False
    post_pen_cv = int(post_pen.sum())
    post_pen_strands = int(post_pen.any(axis=1).sum()) if len(rows) else 0
    post_mid_cv = 0
    if sdm_final_aff is not None and sdm_final_aff.size:
        post_mid_cv = int(((~np.isnan(sdm_final_aff))
                           & (sdm_final_aff < -PENETRATION_TOLERANCE_CM)).sum())
    # 全域最小表面距離（未受影響的列用初始查詢、受影響的列用最終查詢）
    nonroot_vals = []
    if C > 1:
        unaffected = ~affected
        if unaffected.any():
            init_vals = sd0[unaffected, 1:]
            fin = init_vals[~np.isnan(init_vals)]
            if fin.size:
                nonroot_vals.append(float(fin.min()))
        if len(rows) and sd_final_aff is not None and sd_final_aff.shape[1] > 1:
            fin2 = sd_final_aff[:, 1:]
            fin2 = fin2[~np.isnan(fin2)]
            if fin2.size:
                nonroot_vals.append(float(fin2.min()))
    nonroot_min = min(nonroot_vals) if nonroot_vals else None
    mid_min = None
    if params["fix_midpoints"] and C > 1:
        mid_vals = []
        unaffected = ~affected
        if unaffected.any():
            initm = sdm0[unaffected]
            initm = initm[~np.isnan(initm)]
            if initm.size:
                mid_vals.append(float(initm.min()))
        if sdm_final_aff is not None and sdm_final_aff.size:
            finm = sdm_final_aff[~np.isnan(sdm_final_aff)]
            if finm.size:
                mid_vals.append(float(finm.min()))
        mid_min = min(mid_vals) if mid_vals else None

    delta_world = np.zeros_like(P_world)
    if target_indices is None:
        delta_world = Qt - P_world
    else:
        delta_world[target_indices] = Qt - P_world[target_indices]
    delta_local_flat = _worldDeltaToLocalF(delta_world, matrix, np)
    delta_local = delta_local_flat.reshape(P_world.shape)
    if params["fix_roots"]:
        delta_local[:, 0, :] = 0.0
    delta_world_norm = np.linalg.norm(delta_world, axis=2)
    moved_mask = delta_world_norm > 1e-4
    moved_strands = int(moved_mask.any(axis=1).sum())
    moved_points = int(moved_mask.sum())
    max_push = float(delta_world_norm.max()) if delta_world_norm.size else 0.0
    mean_push = (float(delta_world_norm[moved_mask].mean())
                 if moved_points else 0.0)
    roots_change = float(delta_world_norm[:, 0].max()) if Nt else 0.0
    if target_indices is None:
        non_target_max = 0.0
    else:
        non_target_mask = np.ones(N, dtype=bool)
        non_target_mask[target_indices] = False
        non_target_max = float(delta_world_norm[non_target_mask].max())             if non_target_mask.any() else 0.0
    P_base_new = P_base_local + delta_local
    P_expected_new = P_cur_local + delta_local
    post = {
        "moved_strands": moved_strands,
        "moved_points": moved_points,
        "max_push_cm": max_push,
        "mean_push_cm": mean_push,
        "roots_max_change_cm": roots_change,
        "non_target_max_change_cm": non_target_max,
        "post_penetrating_cv": post_pen_cv,
        "post_penetrating_strands": post_pen_strands,
        "post_midpoint_penetrating": post_mid_cv,
        "post_min_nonroot_sd_cm": nonroot_min,
        "post_min_midpoint_sd_cm": mid_min,
        "changed": moved_strands > 0 or moved_points > 0,
    }
    return {
        "desc": desc,
        "stats": stats,
        "post": post,
        "P_base_new": P_base_new,
        "P_expected_new": P_expected_new,
        "target_indices": target_indices,
    }


def _allocateUniqueAbcPathF(output_dir, source_file, desc_name, stamp):
    base_stem = os.path.splitext(os.path.basename(source_file))[0]
    safe_desc = re.sub(r"[^A-Za-z0-9_.-]", "_", desc_name)
    candidate = os.path.join(
        output_dir, "%s_Clearance_%s_%s.abc" % (base_stem, safe_desc, stamp))
    counter = 1
    while os.path.exists(candidate):
        counter += 1
        candidate = os.path.join(
            output_dir, "%s_Clearance_%s_%s_%d.abc"
            % (base_stem, safe_desc, stamp, counter))
    return candidate


def _setStringArrayF(cmds, plug, values):
    vals = [str(v) for v in (values or [])]
    if not vals:
        return
    cmds.setAttr(plug, len(vals), *vals, type="stringArray")


def _createClearanceCacheNodeF(cmds, plan, token, new_file_path):
    desc = plan["desc"]
    old_cache = desc["cache"]
    stamp = time.strftime("%Y%m%d_%H%M%S")
    base_name = "%s_ClearanceCache_%s" % (desc["name"], stamp)
    node = cmds.createNode("xgmSplineCache", name=base_name)
    try:
        cmds.setAttr(node + ".fileName", new_file_path.replace("\\", "/"),
                     type="string")
        try:
            old_descs = cmds.getAttr(old_cache + ".descriptions") or []
        except Exception:
            old_descs = [desc["name"]]
        if isinstance(old_descs, str):
            old_descs = [old_descs]
        _setStringArrayF(cmds, node + ".descriptions", old_descs)
        cmds.setAttr(node + ".activeDescription", desc["name"], type="string")
        for attr in CACHE_SCALAR_ATTRS:
            if cmds.objExists(old_cache + "." + attr) and cmds.objExists(node + "." + attr):
                try:
                    value = cmds.getAttr(old_cache + "." + attr)
                    cmds.setAttr(node + "." + attr, value)
                except Exception:
                    pass
        prev_uuid = ""
        try:
            uuids = cmds.ls(old_cache, uuid=True) or []
            if uuids:
                prev_uuid = uuids[0]
        except Exception:
            prev_uuid = ""
        attrs = (
            (ATTR_MANAGED, "1"),
            (ATTR_TOKEN, str(token)),
            (ATTR_PREV_SOURCE, str(old_cache)),
            (ATTR_PREV_SOURCE_UUID, str(prev_uuid)),
            (ATTR_NEW_FILE, str(new_file_path)),
            (ATTR_DESC, str(desc["name"])),
            (ATTR_PREV_DEST, str(desc["cache_out_plug"])),
        )
        for attr, value in attrs:
            cmds.addAttr(node, longName=attr, dataType="string")
            cmds.setAttr(node + "." + attr, value, type="string")
    except Exception:
        try:
            cmds.delete(node)
        except Exception:
            pass
        raise
    return node


def thXgenScalpClearanceApplyF(scalp=DEFAULT_SCALP, scope=SCOPE_ALL,
                               descriptions=None, margin=DEFAULT_MARGIN_CM,
                               fix_midpoints=True,
                               midpoint_clearance=DEFAULT_MIDPOINT_CLEARANCE_CM,
                               fix_roots=True, output_dir=None, verbose=False):
    """套用校正：計算全部目標、寫唯一新 cache、接回既有 sculpt，失敗完整回滾。"""
    cmds = _cmdsF()
    ctx, err = _prepareContextF(
        scalp, scope, descriptions, margin, fix_midpoints,
        midpoint_clearance, fix_roots, output_dir=output_dir, verbose=verbose)
    if err is not None:
        return err
    import numpy as np
    tmpdir = tempfile.mkdtemp(prefix="thXgenScalpClearance_")
    written_files = []
    created_nodes = []
    applied_pairs = []
    orig_sel = cmds.ls(selection=True, long=True) or []
    try:
        params = ctx["params"]
        plans = []
        entries = []
        skipped = [{"name": d["name"], "shape": d["shape"],
                    "status": "unsupported", "reason": d["reason"],
                    "reason_params": d.get("reason_params") or {}}
                   for d in ctx["skipped"]]
        failed = None
        for desc in ctx["targets"]:
            try:
                plan = _computeDescriptionPlanF(desc, ctx, tmpdir, np)
            except Exception as exc:
                failed = (desc["name"], str(exc))
                break
            plans.append(plan)
        if failed is not None:
            return _errorResultF(
                "compute_failed",
                "xgen_scalp_clearance.core.message.compute_failed_fmt",
                {"p0": failed[0], "p1": failed[1]}, verbose,
                descriptions=entries, skipped=skipped)
        changed_plans = [p for p in plans if p["post"]["changed"]]
        if not changed_plans:
            for plan in plans:
                entries.append({
                    "status": "clean", "ok": True, "name": plan["desc"]["name"],
                    "shape": plan["desc"]["shape"], "stats": plan["stats"],
                    "post": plan["post"], "output_file": "",
                    "new_cache_node": "", "previous_cache_node": "",
                })
            total = _summarizeEntriesF(entries)
            result = {
                "status": "no_changes", "ok": True,
                "scalp": ctx["scalp"],
                "descriptions": entries,
                "skipped": skipped,
                "totals": total,
                "files": [],
                "token": "",
                "message_key": "xgen_scalp_clearance.core.message.no_changes",
                "message": tr("xgen_scalp_clearance.core.message.no_changes"),
                "message_params": {},
            }
            if verbose:
                _logF("xgen_scalp_clearance.core.message.no_changes", {}, True)
            return result

        # ---- 先写全部新 Alembic 文件（scene 尚未修改）----
        stamp = time.strftime("%Y%m%d_%H%M%S")
        file_plans = []
        try:
            for plan in changed_plans:
                desc = plan["desc"]
                source_file = desc["cache_file"]
                out_dir = os.path.abspath(output_dir or os.path.dirname(source_file))
                if not os.path.isdir(out_dir):
                    os.makedirs(out_dir)
                final_path = _allocateUniqueAbcPathF(
                    out_dir, source_file, desc["name"], stamp)
                final_path = os.path.normpath(final_path)
                temp_path = final_path[:-4] + ".writing.abc"
                if os.path.exists(temp_path):
                    os.remove(temp_path)
                try:
                    _writeCacheTemplateF(
                        source_file, temp_path,
                        {desc["name"]: plan["P_base_new"]}, np)
                    _validateWrittenCacheF(
                        temp_path, {desc["name"]: plan["P_base_new"]},
                        source_file, np)
                    os.replace(temp_path, final_path)
                finally:
                    if os.path.exists(temp_path):
                        _safeRemoveFileF(temp_path)
                written_files.append(final_path)
                plan["output_file"] = final_path
                file_plans.append(plan)
        except Exception as exc:
            for path in written_files:
                _safeRemoveFileF(path)
            return _errorResultF(
                "write_failed",
                "xgen_scalp_clearance.core.message.write_failed_fmt",
                {"p0": str(exc), "p1": ""}, verbose,
                descriptions=entries, skipped=skipped,
                files=[])

        # ---- 場景接線（undo chunk；失敗完整回滾）----
        token = "%s_%s" % (
            time.strftime("%Y%m%d_%H%M%S"), uuid.uuid4().hex[:8])
        undo_opened = False
        try:
            cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME)
            undo_opened = True
            for plan in file_plans:
                desc = plan["desc"]
                old_cache = desc["cache"]
                dest_plug = desc["cache_out_plug"]
                new_node = _createClearanceCacheNodeF(
                    cmds, plan, token, plan["output_file"])
                created_nodes.append(new_node)
                # 先記錄原始接線，任何一步失敗都要能把它接回去
                applied_pairs.append((new_node, old_cache, dest_plug))
                if cmds.isConnected(old_cache + ".outSplineData", dest_plug):
                    cmds.disconnectAttr(old_cache + ".outSplineData", dest_plug)
                cmds.connectAttr(new_node + ".outSplineData", dest_plug, force=True)
                if not cmds.isConnected(new_node + ".outSplineData", dest_plug):
                    raise RuntimeError(
                        "connectAttr verification failed: %s" % dest_plug)
            # 確認 activeSculpt 未改變
            for plan in file_plans:
                desc = plan["desc"]
                now = cmds.listConnections(
                    desc["shape"] + ".activeSculpt", s=True, d=False,
                    fullNodeName=True) or []
                now_name = now[0] if now else ""
                if (now_name or "") != (desc.get("active_sculpt") or ""):
                    raise RuntimeError(
                        "activeSculpt changed for %s" % desc["name"])
            cmds.undoInfo(closeChunk=True)
            undo_opened = False
        except Exception as exc:
            # 先手動回滾，再關 undo chunk
            for new_node, old_cache, dest_plug in reversed(applied_pairs):
                try:
                    if cmds.objExists(new_node) and cmds.isConnected(
                            new_node + ".outSplineData", dest_plug):
                        cmds.disconnectAttr(new_node + ".outSplineData", dest_plug)
                except Exception:
                    pass
                try:
                    if cmds.objExists(old_cache):
                        cmds.connectAttr(old_cache + ".outSplineData", dest_plug,
                                         force=True)
                except Exception:
                    pass
                try:
                    if cmds.objExists(new_node):
                        cmds.delete(new_node)
                except Exception:
                    pass
            for node in created_nodes:
                try:
                    if cmds.objExists(node):
                        cmds.delete(node)
                except Exception:
                    pass
            if undo_opened:
                try:
                    cmds.undoInfo(closeChunk=True)
                except Exception:
                    pass
            for path in written_files:
                _safeRemoveFileF(path)
            return _errorResultF(
                "apply_failed",
                "xgen_scalp_clearance.core.message.apply_failed_rollback_fmt",
                {"p0": str(exc)}, verbose,
                descriptions=entries, skipped=skipped, files=[])

        # ---- 成功：組結果 ----
        for plan in plans:
            desc = plan["desc"]
            changed = plan["post"]["changed"]
            entries.append({
                "status": "applied" if changed else "clean",
                "ok": True,
                "name": desc["name"],
                "shape": desc["shape"],
                "stats": plan["stats"],
                "post": plan["post"],
                "output_file": plan.get("output_file", ""),
                "new_cache_node": plan.get("_new_node", ""),
                "previous_cache_node": desc["cache"],
                "previous_dest_plug": desc["cache_out_plug"],
            })
        # 補上實際 node 名稱到 entries（以順序對應 file_plans）
        idx_by_name = {}
        for plan in file_plans:
            idx_by_name[plan["desc"]["name"]] = plan
        for entry in entries:
            plan = idx_by_name.get(entry["name"])
            if plan is not None:
                for new_node, old_cache, dest_plug in applied_pairs:
                    # 從 new_node 動態屬性找出對應描述
                    try:
                        desc_attr = cmds.getAttr(new_node + "." + ATTR_DESC)
                    except Exception:
                        desc_attr = ""
                    if desc_attr == entry["name"]:
                        entry["new_cache_node"] = new_node
                        break
        total = _summarizeEntriesF(entries)
        total["moved_strands"] = sum(
            int(e.get("post", {}).get("moved_strands", 0) or 0) for e in entries)
        total["moved_points"] = sum(
            int(e.get("post", {}).get("moved_points", 0) or 0) for e in entries)
        result = {
            "status": "ok", "ok": True,
            "scalp": ctx["scalp"],
            "descriptions": entries,
            "skipped": skipped,
            "totals": total,
            "files": list(written_files),
            "token": token,
            "message_key": "xgen_scalp_clearance.core.message.apply_done_fmt",
            "message": tr("xgen_scalp_clearance.core.message.apply_done_fmt",
                          p0=len(written_files), p1=total["moved_strands"]),
            "message_params": {"p0": len(written_files),
                               "p1": total["moved_strands"]},
        }
        if verbose:
            _logF("xgen_scalp_clearance.core.message.apply_done_fmt",
                  result["message_params"], True)
        return result
    finally:
        try:
            if orig_sel:
                cmds.select(orig_sel, r=True)
            else:
                cmds.select(clear=True)
        except Exception:
            pass
        shutil.rmtree(tmpdir, ignore_errors=True)


# ---------------------------------------------------------------------------
# 還原先前 cache 連接

def _resolveNodeByUuidOrNameF(cmds, uuid_text, name_text):
    if uuid_text:
        try:
            found = cmds.ls(uuid_text, long=True) or []
            if len(found) == 1:
                return found[0]
        except Exception:
            pass
    if name_text:
        try:
            found = cmds.ls(name_text, long=True) or []
            if len(found) == 1:
                return found[0]
            if found and cmds.objExists(name_text):
                return name_text
        except Exception:
            pass
    return ""


def _managedCacheNodesF(cmds):
    entries = []
    for node in cmds.ls(type="xgmSplineCache", long=True) or []:
        try:
            if not cmds.objExists(node + "." + ATTR_MANAGED):
                continue
            token = cmds.getAttr(node + "." + ATTR_TOKEN) or ""
            prev_source = cmds.getAttr(node + "." + ATTR_PREV_SOURCE) or ""
            prev_uuid = cmds.getAttr(node + "." + ATTR_PREV_SOURCE_UUID) or ""
            new_file = cmds.getAttr(node + "." + ATTR_NEW_FILE) or ""
            desc_name = cmds.getAttr(node + "." + ATTR_DESC) or ""
            prev_dest = cmds.getAttr(node + "." + ATTR_PREV_DEST) or ""
        except Exception:
            continue
        entries.append({
            "node": node,
            "token": str(token),
            "prev_source": str(prev_source),
            "prev_uuid": str(prev_uuid),
            "new_file": str(new_file),
            "desc": str(desc_name),
            "prev_dest": str(prev_dest),
        })
    return entries


def thXgenScalpClearanceRestoreF(token=None, verbose=False):
    """還原本次（或最新一次）校正前的 cache 連接，清除工具建立的新節點與新檔。"""
    cmds = _cmdsF()
    if not _ensureXgenF():
        return _errorResultF(
            "xgen_unavailable", "xgen_scalp_clearance.core.message.xgen_unavailable",
            verbose=verbose)
    entries = _managedCacheNodesF(cmds)
    if not entries:
        result = {
            "status": "no_restore", "ok": True, "restored": [],
            "message_key": "xgen_scalp_clearance.core.message.restore_nothing",
            "message": tr("xgen_scalp_clearance.core.message.restore_nothing"),
            "message_params": {},
        }
        if verbose:
            _logF("xgen_scalp_clearance.core.message.restore_nothing", {}, True)
        return result
    if token:
        selected = [e for e in entries if e["token"] == str(token)]
    else:
        latest = max(e["token"] for e in entries)
        selected = [e for e in entries if e["token"] == latest]
    if not selected:
        msg = tr("xgen_scalp_clearance.core.message.restore_token_not_found_fmt",
                 p0=token)
        if verbose:
            print("%s %s" % (TOOL_LOG_PREFIX, msg))
        return {
            "status": "no_restore", "ok": False, "restored": [],
            "message_key": "xgen_scalp_clearance.core.message.restore_token_not_found_fmt",
            "message": msg,
            "message_params": {"p0": token},
        }
    plans = []
    missing = []
    for entry in selected:
        old_node = _resolveNodeByUuidOrNameF(
            cmds, entry["prev_uuid"], entry["prev_source"])
        if not old_node or not cmds.objExists(old_node):
            missing.append(entry["prev_source"] or entry["prev_uuid"])
            continue
        dests = []
        try:
            dests = cmds.listConnections(
                entry["node"] + ".outSplineData", s=False, d=True,
                plugs=True, fullNodeName=True) or []
        except Exception:
            dests = []
        if not dests and entry["prev_dest"]:
            dests = [entry["prev_dest"]]
        plans.append((entry, old_node, dests))
    if missing:
        msg = tr("xgen_scalp_clearance.core.message.restore_missing_source_fmt",
                 p0=", ".join(str(m) for m in missing))
        if verbose:
            print("%s %s" % (TOOL_LOG_PREFIX, msg))
        return {
            "status": "restore_failed", "ok": False, "restored": [],
            "message_key": "xgen_scalp_clearance.core.message.restore_missing_source_fmt",
            "message": msg,
            "message_params": {"p0": ", ".join(str(m) for m in missing)},
        }
    orig_sel = cmds.ls(selection=True, long=True) or []
    applied = []
    undo_opened = False
    try:
        cmds.undoInfo(openChunk=True, chunkName=CHUNK_NAME + "Restore")
        undo_opened = True
        for entry, old_node, dests in plans:
            new_node = entry["node"]
            for dest in dests:
                try:
                    if cmds.isConnected(new_node + ".outSplineData", dest):
                        cmds.disconnectAttr(new_node + ".outSplineData", dest)
                except Exception:
                    pass
                cmds.connectAttr(old_node + ".outSplineData", dest, force=True)
                if not cmds.isConnected(old_node + ".outSplineData", dest):
                    raise RuntimeError("restore connection failed: %s" % dest)
            applied.append((entry, old_node, dests))
        # 所有連接都還原成功後才刪除新節點與本次產生的新檔
        for entry, _old_node, _dests in applied:
            new_node = entry["node"]
            try:
                if cmds.objExists(new_node):
                    cmds.delete(new_node)
            except Exception:
                pass
        cmds.undoInfo(closeChunk=True)
        undo_opened = False
    except Exception as exc:
        for entry, old_node, dests in reversed(applied):
            new_node = entry["node"]
            for dest in dests:
                try:
                    if cmds.objExists(new_node) and cmds.isConnected(
                            new_node + ".outSplineData", dest):
                        cmds.disconnectAttr(new_node + ".outSplineData", dest)
                except Exception:
                    pass
                try:
                    if cmds.objExists(old_node):
                        cmds.connectAttr(old_node + ".outSplineData", dest,
                                         force=True)
                except Exception:
                    pass
        if undo_opened:
            try:
                cmds.undoInfo(closeChunk=True)
            except Exception:
                pass
        msg = tr("xgen_scalp_clearance.core.message.restore_failed_fmt",
                 p0=str(exc))
        if verbose:
            print("%s %s" % (TOOL_LOG_PREFIX, msg))
        return {
            "status": "restore_failed", "ok": False, "restored": [],
            "message_key": "xgen_scalp_clearance.core.message.restore_failed_fmt",
            "message": msg, "message_params": {"p0": str(exc)},
        }
    # 刪除本次產生的新 Alembic 檔（只刪 tool 自己記錄的路徑）
    for entry, _old_node, _dests in applied:
        path = entry.get("new_file") or ""
        if path:
            _safeRemoveFileF(path)
    restored = []
    for entry, old_node, dests in applied:
        restored.append({
            "description": entry["desc"],
            "new_cache_node": entry["node"],
            "restored_cache_node": old_node,
            "destination_plugs": list(dests),
            "removed_file": entry["new_file"],
        })
    try:
        if orig_sel:
            cmds.select(orig_sel, r=True)
        else:
            cmds.select(clear=True)
    except Exception:
        pass
    result = {
        "status": "restored", "ok": True, "restored": restored,
        "message_key": "xgen_scalp_clearance.core.message.restore_done_fmt",
        "message": tr("xgen_scalp_clearance.core.message.restore_done_fmt",
                      p0=len(restored)),
        "message_params": {"p0": len(restored)},
    }
    if verbose:
        _logF("xgen_scalp_clearance.core.message.restore_done_fmt",
              result["message_params"], True)
    return result
