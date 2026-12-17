# -*- coding:utf-8 -*-
r"""NURBS 曲線 CV 點平滑（Laplacian smoothing）的核心演算法。

這個檔案只做選取解析、座標計算與場景寫入，介面在 ``thCurveCVSmoothUI.py``。

用途
----
Maya 裡選取一個或多個 NURBS 曲線的 CV 元件（例如 ``guide_curve.cv[0:4]``、
多條曲線混合選取），每次呼叫對選取的 CV 套用一次同步 Laplacian 平滑::

    v_i <- v_i + (lam / 2) * (v_{i-1} + v_{i+1} - 2 * v_i)

* 只改被選取的 CV；未選取的相鄰 CV 固定不動，只當邊界鄰居。
* 每條曲線各自獨立處理；同一次迭代全部用更新前的座標計算（同步更新）。
* ``protect_endpoints=True``（預設）時，曲線第一個（根端 index 0）與最後一個
  CV 即使被選到也固定不動，避免 XGen guide 根端移位。
* ``protect_endpoints=False`` 時端點可以移動：端點只有一個相鄰 CV，少掉的
  另一側鄰居視為停在端點自己（固定邊界），因此更新量是
  ``(lam / 2) * (v_neighbor - v_endpoint)``，與內部公式同一個 λ 權重。
* 每條曲線的 CV 依索引排序；只有實際位置改變的 CV 會寫回。
* 整批寫入包在同一個 Maya undo chunk，按一次 Ctrl+Z 還原一次。
* 只寫 CV 位置，不改 degree、spans、knots、CV 數、歷史或輸出連線；
  操作前後的 CV 選取狀態會保留。

用法（Script Editor，Python 分頁）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thCurveCVSmooth as cvs

    cvs.thSmoothSelectedCurveCVsF()             # 用目前選取＋預設 λ=0.5
    cvs.thSmoothSelectedCurveCVsF(lam=0.3, protect_endpoints=False)

不做的事
--------
* 不接受整條曲線物件選取（必須是 CV 元件），避免一次改到沒預期的整條曲線。
* 不改選取以外的物件，也不刪除、重建曲線。
"""

from __future__ import annotations

import math
import re

import maya.cmds as cmds

try:
    from .i18n import tr
except ImportError:  # pragma: no cover - 以頂層模組載入時
    from thRigToolsFiles.i18n import tr

__version__ = "1.0"

#: 介面與核心共用的預設值
DEFAULT_LAMBDA = 0.5
#: 滑桿建議範圍
LAMBDA_MIN = 0.05
LAMBDA_MAX = 0.8
#: 數值框／核心可接受範圍（超過 1 會震盪放大，不允許）
LAMBDA_HARD_MIN = 0.01
LAMBDA_HARD_MAX = 1.0
DEFAULT_PROTECT_ENDPOINTS = True

#: 判定「真的有移動」的座標門檻
POSITION_EPSILON = 1e-10

__all__ = [
    'thComputeSmoothStepF',
    'thSmoothSelectedCurveCVsF',
    'DEFAULT_LAMBDA',
    'LAMBDA_MIN',
    'LAMBDA_MAX',
    'LAMBDA_HARD_MIN',
    'LAMBDA_HARD_MAX',
    'DEFAULT_PROTECT_ENDPOINTS',
]

_CV_COMPONENT_RE = re.compile(
    r'^(?P<node>.+?)\.(?P<attr>cv|controlVertex)\[(?P<ranges>[0-9:,\s]+)\]$',
    re.IGNORECASE)


# ---------------------------------------------------------------- 數學

def _validateLambdaF(lam):
    try:
        value = float(lam)
    except (TypeError, ValueError):
        raise ValueError("lam 必須是數字，收到 %r" % (lam,))
    if not math.isfinite(value) or value < LAMBDA_HARD_MIN or value > LAMBDA_HARD_MAX:
        raise ValueError(
            "lam 必須在 %.2f–%.2f 之間，收到 %r"
            % (LAMBDA_HARD_MIN, LAMBDA_HARD_MAX, lam))
    return value


def thComputeSmoothStepF(points, selected_indices, lam=DEFAULT_LAMBDA,
                         protect_endpoints=DEFAULT_PROTECT_ENDPOINTS):
    """對一組點做一次同步 Laplacian 平滑（純數學，不碰 Maya 場景）。

    參數
    ----
    points            [(x, y, z), ...] 完整曲線的 CV 座標（含未選取的邊界鄰居）。
    selected_indices  被選取的 CV 索引（可重複、可不排序）。
    lam               強度 λ。
    protect_endpoints 是否固定第一個與最後一個 CV。

    回傳 ``(new_points, moved_indices, candidates, max_displacement)``：
    ``new_points`` 是更新後完整座標清單（未選取／受保護的點維持原值），
    ``candidates`` 是可套用公式的 CV 索引，``moved_indices`` 是實際有位移的
    索引（位移 > POSITION_EPSILON），``max_displacement`` 是最大位移量。
    """
    lam = _validateLambdaF(lam)
    count = len(points)
    base = [(float(p[0]), float(p[1]), float(p[2])) for p in points]
    targets = sorted(set(int(i) for i in selected_indices))
    candidates = []
    moved = []
    next_points = list(base)
    max_disp = 0.0
    for index in targets:
        if index < 0 or index >= count:
            continue
        if protect_endpoints and count > 1 and index in (0, count - 1):
            continue
        neighbors = []
        if index - 1 >= 0:
            neighbors.append(index - 1)
        if index + 1 < count:
            neighbors.append(index + 1)
        if not neighbors:
            continue
        candidates.append(index)
        current = base[index]
        # 鄰居永遠讀更新前的 base（同步更新）；缺少的一側視為與端點相同。
        sum_x = sum_y = sum_z = 0.0
        for neighbor in neighbors:
            point = base[neighbor]
            sum_x += point[0]
            sum_y += point[1]
            sum_z += point[2]
        # 內部點有兩個鄰居：sum - 2 * current；端點只有一個鄰居時
        # 少掉的一側用 current 補，等價於 sum - current。
        missing = 2 - len(neighbors)
        sum_x += current[0] * missing
        sum_y += current[1] * missing
        sum_z += current[2] * missing
        scale = lam / 2.0
        new_point = (
            current[0] + scale * (sum_x - 2.0 * current[0]),
            current[1] + scale * (sum_y - 2.0 * current[1]),
            current[2] + scale * (sum_z - 2.0 * current[2]),
        )
        dx = new_point[0] - current[0]
        dy = new_point[1] - current[1]
        dz = new_point[2] - current[2]
        distance = math.sqrt(dx * dx + dy * dy + dz * dz)
        if distance > POSITION_EPSILON:
            next_points[index] = new_point
            moved.append(index)
            if distance > max_disp:
                max_disp = distance
    return next_points, moved, candidates, max_disp


# ---------------------------------------------------------------- 選取解析

def _parseIndexRangesF(text):
    """展開 ``1:5``／``1``／``1:3,7`` 這類 CV 索引字串，回傳已排序的整數清單。"""
    indices = set()
    for piece in str(text).split(','):
        piece = piece.strip()
        if not piece:
            continue
        if ':' in piece:
            parts = piece.split(':', 1)
            try:
                start = int(parts[0].strip())
                end = int(parts[1].strip())
            except ValueError:
                continue
            if start > end:
                start, end = end, start
            indices.update(range(start, end + 1))
        else:
            try:
                indices.add(int(piece))
            except ValueError:
                continue
    return sorted(indices)


def _resolveCurveShapeF(rawNode):
    """把選取字串的節點部分解析成單一 nurbsCurve shape 完整路徑；不是曲線回 None。

    節點可能是 transform 或 shape、短名或完整路徑。依 WORKFLOW 的重名規則，
    ``cmds.ls`` 必須剛好 1 筆才往下走。
    """
    try:
        matches = cmds.ls(rawNode, long=True) or []
    except (RuntimeError, ValueError):
        return None
    if len(matches) != 1:
        return None
    node = matches[0]
    try:
        nodeType = cmds.nodeType(node)
    except (RuntimeError, ValueError):
        return None
    if nodeType == 'nurbsCurve':
        return node
    if nodeType != 'transform':
        return None
    shapes = cmds.listRelatives(
        node, shapes=True, type='nurbsCurve', fullPath=True) or []
    for shape in shapes:
        try:
            if cmds.getAttr(shape + '.intermediateObject'):
                continue
        except (RuntimeError, ValueError):
            pass
        return shape
    return None


def _collectCurveCVTargetsF(selection):
    """從 Maya 選取清單解析出 {shape: set(cv index)} 與忽略的原始字串清單。

    只接受 NURBS 曲線的 CV 元件；整條曲線、transform、mesh 或其他節點忽略。
    """
    targets = {}
    order = []
    ignored = []
    for raw in selection or []:
        text = str(raw)
        match = _CV_COMPONENT_RE.match(text)
        if not match:
            ignored.append(text)
            continue
        shape = _resolveCurveShapeF(match.group('node'))
        if not shape:
            ignored.append(text)
            continue
        try:
            cvCount = len(cmds.ls(shape + '.cv[*]', flatten=True) or [])
        except (RuntimeError, ValueError):
            ignored.append(text)
            continue
        indices = [i for i in _parseIndexRangesF(match.group('ranges'))
                   if 0 <= i < cvCount]
        if not indices:
            ignored.append(text)
            continue
        if shape not in targets:
            targets[shape] = set()
            order.append(shape)
        targets[shape].update(indices)
    ordered = [(shape, targets[shape]) for shape in order]
    return ordered, ignored


# ---------------------------------------------------------------- 場景操作

def _printResultF(stats, verbose):
    if not verbose:
        return
    status = stats.get('status')
    prefix = '[thCurveCVSmooth]'
    if status == 'no_selection':
        print(tr('cvs.core.message.s_nothing_selected_select_nurbs_curve_cv', p0=prefix))
    elif status == 'no_curve_cv':
        print(tr('cvs.core.message.s_no_nurbs_curve_cvs_in_selection_select', p0=prefix))
    elif status == 'no_movable':
        print(tr('cvs.core.message.s_no_movable_cvs_maybe_only_protected_en', p0=prefix))
    elif status == 'no_change':
        print(tr('cvs.core.message.s_no_cvs_need_moving_already_smooth', p0=prefix))
    else:
        protect = tr('cvs.core.message.protect_endpoints_on') if stats.get('protect_endpoints') else tr('cvs.core.message.protect_endpoints_off')
        print(tr('cvs.core.message.s_smoothing_done_d_curves_affected_d_cvs',
                 p0=prefix, p1=stats.get('curves', 0), p2=stats.get('moved_cvs', 0),
                 p3=stats.get('max_displacement', 0.0), p4=stats.get('lam', 0.0),
                 p5=protect))


def thSmoothSelectedCurveCVsF(lam=DEFAULT_LAMBDA,
                              protect_endpoints=DEFAULT_PROTECT_ENDPOINTS,
                              verbose=True):
    """對目前選取的 NURBS 曲線 CV 套用一次 Laplacian 平滑。

    回傳統計 dict（``status`` 為 ``ok``／``no_selection``／``no_curve_cv``／
    ``no_movable``／``no_change``；另有 ``curves``、``moved_cvs``、
    ``max_displacement``、``lam``、``protect_endpoints``、``protected_cvs``）。
    無效選取不拋例外，只回傳對應狀態；只有 λ 不合法會 raise ValueError。
    整批座標寫入在同一個 undo chunk，按一次 Ctrl+Z 還原一次。
    """
    lam = _validateLambdaF(lam)
    protect = bool(protect_endpoints)
    stats = {
        'status': 'no_selection',
        'curves': 0,
        'selected_curves': 0,
        'moved_cvs': 0,
        'candidates': 0,
        'protected_cvs': 0,
        'max_displacement': 0.0,
        'lam': lam,
        'protect_endpoints': protect,
        'ignored': 0,
    }
    savedSelection = cmds.ls(selection=True, long=True) or []
    if not savedSelection:
        _printResultF(stats, verbose)
        return stats

    targets, ignored = _collectCurveCVTargetsF(savedSelection)
    stats['ignored'] = len(ignored)
    if not targets:
        stats['status'] = 'no_curve_cv'
        _printResultF(stats, verbose)
        return stats
    stats['selected_curves'] = len(targets)

    plans = []
    totalCandidates = 0
    totalProtected = 0
    for shape, selectedSet in targets:
        try:
            cvCount = len(
                cmds.ls(shape + '.cv[*]', flatten=True) or [])
        except (RuntimeError, ValueError):
            continue
        if cvCount <= 0:
            continue
        points = []
        for index in range(cvCount):
            position = cmds.pointPosition(
                '%s.cv[%d]' % (shape, index), world=True)
            points.append((position[0], position[1], position[2]))
        if protect and cvCount > 1:
            protected = sorted(i for i in selectedSet if i in (0, cvCount - 1))
        else:
            protected = []
        totalProtected += len(protected)
        newPoints, moved, candidates, maxDisp = thComputeSmoothStepF(
            points, selectedSet, lam=lam, protect_endpoints=protect)
        totalCandidates += len(candidates)
        updates = [(index, newPoints[index]) for index in moved]
        if updates:
            plans.append((shape, updates, maxDisp, len(candidates)))
            stats['curves'] += 1
            stats['moved_cvs'] += len(moved)
            stats['max_displacement'] = max(
                stats['max_displacement'], maxDisp)

    stats['candidates'] = totalCandidates
    stats['protected_cvs'] = totalProtected
    if totalCandidates == 0:
        stats['status'] = 'no_movable'
        _printResultF(stats, verbose)
        return stats
    if not plans:
        stats['status'] = 'no_change'
        _printResultF(stats, verbose)
        return stats

    stats['status'] = 'ok'
    wrote = False
    try:
        cmds.undoInfo(openChunk=True, chunkName='curveCvSmooth')
        try:
            for shape, updates, _maxDisp, _count in plans:
                for index, point in updates:
                    cmds.xform(
                        '%s.cv[%d]' % (shape, index),
                        worldSpace=True,
                        translation=[point[0], point[1], point[2]])
            wrote = True
        finally:
            cmds.undoInfo(closeChunk=True)
    finally:
        # 保留原本的 CV 選取狀態（含混合選取的非曲線物件）；若沒變就不必重選。
        try:
            current = cmds.ls(selection=True, long=True) or []
            if current != savedSelection:
                cmds.select(savedSelection, replace=True)
        except (RuntimeError, ValueError):
            pass
    if wrote:
        _printResultF(stats, verbose)
    return stats
