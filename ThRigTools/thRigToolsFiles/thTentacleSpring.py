# -*- coding:utf-8 -*-
r"""觸手跟隨模擬（tentacle spring）——可安裝、可移除、可烘焙的 rig 附加功能。

用途
----
在既有的 FK 控制器鏈上掛一層「二次動態」：拖動或轉動**根部控制器**時，後面的控制器
會依序落後、拖尾、回彈（跟隨／阻尼／過衝）。效果即時計算，**預設不烘焙**；確認喜歡
之後再一鍵把結果烤成各控制器的 rotate 關鍵影格。

與 ``thTentacleWave``（正弦波動）差別：那支是「時間函數」，這支是「根部動作的物理反應」，
沒有動作就完全靜止、不消耗運算。

數學模型（沿用 ``spring_chain.py``／``tentacle_sim.py`` 已驗證的模型）
--------------------------------------------------------------------
1. 每節控制器在根座標系裡有一個固定的靜止位置（安裝時擷取），根部一動，這些點跟著
   剛體移動，得到「目標位置」以及它的速度。
2. 目標速度推動一個局部彈簧偏移 ``d``：``acc = (target-d)*k - dv*c``，每幀用 2 次
   子步積分。所以拖得越快彎得越多，停下來會回彈並衰減。
3. 偏移後的位置做鏈長約束，得到每節方向；把靜止方向旋到目前方向（最小旋轉），
   乘上原本的世界旋轉，就是該控制器的世界旋轉。
4. 全部在根控制器局部座標裡算，根平移不會讓整條鏈翻向。

即時與烘焙的一致性
------------------
播放（時間在動）時，每一格固定推進 ``1/fps`` 秒，**與烘焙走完全相同的步進函式**，
所以烘焙曲線與即時模擬逐幀一致（實測誤差 < 0.001°）。同一格內拖控制器（時間不動）
才用實際經過時間，讓手動拖曳有自然的阻尼感。

播放期間的事件坑
----------------
Maya 在播放時會**抑制 scriptJob**：實測 ``timeChanged`` 與 ``idleEvent`` 在播放 1 秒內
都是 0 次（同一段時間畫面已前進 23 格）。因此本工具用 **Qt 計時器**當引擎：

* 快速計時器（16 ms）只在「有動靜」時啟動（拖控制器、播放、拖時間滑桿），靜止後自動關閉。
* 慢速監看計時器（100 ms）只做一件事：看 Maya 是否在播放，是就啟動快速計時器。
  它不進模擬、不動場景，所以靜止時**模擬 tick = 0**（見 ``thGetTentacleSpringInfoF``）。
* Qt 計時器由 UI 模組注入 QtCore provider（核心本身不 import PySide／Qt）；
  沒有 UI 或沒有 Qt（例如 ``mayapy`` 背景）時退回 scriptJob，或由呼叫端手動推進（測試用）。

用法（Maya Script Editor）
-------------------------
    import os
    import sys
    # 本檔在 <repo>\ThRigTools\thRigToolsFiles\，由 __file__ 推回 ThRigTools
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import thRigToolsFiles.thTentacleSpring as ts

    # A) 給根控制器，沿鏈自動抓（<= 這一條觸手鏈）
    ts.thAddTentacleSpringF("joint1_ctrl")

    # B) 自己給完整清單（根 → 尾，10 節就給 10 個）
    ts.thAddTentacleSpringF(controls=["joint1_ctrl", "new_ctrl9", ..., "joint2_ctrl"])

    ts.thGetTentacleSpringChainF("joint1_ctrl")   # 看它抓到哪條鏈
    ts.thGetTentacleSpringInfoF("joint1_ctrl")    # 看參數、tick 數、是否有烘焙
    ts.thBakeTentacleSpringF("joint1_ctrl", 1, 40)             # 烤到 BaseAnimation
    ts.thBakeTentacleSpringF("joint1_ctrl", 1, 40, layer=True) # 烤到獨立 anim layer
    ts.thClearTentacleSpringBakeF("joint1_ctrl")  # 只清掉本工具烤的影格
    ts.thRemoveTentacleSpringF("joint1_ctrl")     # 全部拆乾淨（含屬性、job、計時器）

參數（全部建在根部控制器的 Extra Attributes，會出現在 Channel Box）
------------------------------------------------------------------
    springEnabled     開關（關閉時回到靜止姿態並停止運算）
    springStiffness   彈簧硬度，越大回正越快、彎得越少（0.02–2，預設 0.5）
    springDamping     阻尼，越大越不彈（0.02–2，預設 0.35）
    springGain        拖尾強度，越大落後越多（0–1，預設 0.15）
    springTipWeight   末端權重：0＝每節一樣、1＝只有末端最明顯（0–1，預設 0.85）
    springMaxAngle    單節最大彎角（度，1–90，預設 45）
    springAxisMode    影響軸限制：free／x／y／z／xy／xz／yz，預設 free

    軸限制是在「該節的彎曲量」上作用：例如 ``springAxisMode="x"`` 表示只保留繞根局部
    X 軸的彎曲，其他兩個軸的旋轉歸零。

不做的事
--------
* 不改 rig 拓撲：不加關節、不改父子關係、不動既有節點的任何連線。只新增
  Extra Attributes 與一個 ``network`` 資料節點（移除時刪掉）。
* 不動使用者的動畫：安裝不寫任何 key；烘焙預設只寫「指定影格範圍」的控制器 rotate，
  偵測到範圍內已有 key 時直接拒絕（除非 ``overwrite=True`` 或 ``layer=True``）。
* 不 import ``rig``（維持可獨立 import）。
"""
import json
import math
import time

import maya.cmds as cmds
from maya.api import OpenMaya as om2

try:
    from .i18n import tr
except ImportError:  # pragma: no cover - 以頂層模組載入時
    from thRigToolsFiles.i18n import tr

__version__ = "1.2.6"

__all__ = [
    "thAddTentacleSpringF",
    "thRemoveTentacleSpringF",
    "thRemoveAllTentacleSpringsF",
    "thGetTentacleSpringInfoF",
    "thGetTentacleSpringChainF",
    "thBakeTentacleSpringF",
    "thClearTentacleSpringBakeF",
    "thResetTentacleSpringF",
    "thSetTentacleSpringEnabledF",
    "thGetTentacleSpringPresetsF",
    "thApplyTentacleSpringPresetF",
]

# ------------------------------------------------------------------ 常數

DATA_ATTR = "thSpringData"
DATA_SUFFIX = "_thSpring"
VERSION = 1

# (屬性名, 型別, 預設, 最小, 最大, 好讀名稱)
ROOT_ATTRS = [
    ("springEnabled", "bool", 1, None, None, "Spring Enabled"),
    ("springStiffness", "double", 0.5, 0.02, 2.0, "Spring Stiffness"),
    ("springDamping", "double", 0.35, 0.02, 2.0, "Spring Damping"),
    ("springGain", "double", 0.15, 0.0, 1.0, "Spring Gain"),
    ("springTipWeight", "double", 0.85, 0.0, 1.0, "Spring Tip Weight"),
    ("springMaxAngle", "double", 45.0, 1.0, 90.0, "Spring Max Angle"),
    ("springMaxSpeed", "double", 480.0, 60.0, 1440.0, "Spring Max Speed"),
    ("springAxisMode", "enum", 0, None, None, "Spring Axis Mode"),
]
ATTR_NAMES = [a[0] for a in ROOT_ATTRS]
MOTION_EPS_ROT = 0.5     # 判定「有動作」的旋轉門檻（度）
MOTION_EPS_MOVE = 0.01   # 判定「有動作」的位移門檻（單位）
AXIS_MODES = ["free", "x", "y", "z", "xy", "xz", "yz"]

#: 情境預設：(id, 顯示名稱, {屬性: 值})。
#: 只列可調的 6 個參數；`springEnabled` 與烘焙狀態不列入，套用時不會被打開或關掉。
#: 數值是在 10 節（每節 2 單位）測試鏈、24 fps、根部平移 0→14→0 的案例上量的，
#: 括號內是該案例的末端最大擺角／單格最大角速度，供挑選時參考：
#:   air  76° / 20°  、water 28° / 10°  、honey 20° / 3.8°
#:   space 67° / 30° 、taut 1.4° / 0.2°
SPRING_PRESETS = (
    ("air", 'spring.core.module.standard_air', {
        "springStiffness": 0.50, "springDamping": 0.35, "springGain": 0.15,
        "springTipWeight": 0.85, "springMaxAngle": 45.0, "springMaxSpeed": 480.0}),
    ("water", 'spring.core.module.underwater', {
        "springStiffness": 0.30, "springDamping": 1.20, "springGain": 0.20,
        "springTipWeight": 0.65, "springMaxAngle": 55.0, "springMaxSpeed": 240.0}),
    ("honey", 'spring.core.module.thick_liquid', {
        "springStiffness": 0.10, "springDamping": 1.80, "springGain": 0.45,
        "springTipWeight": 0.55, "springMaxAngle": 60.0, "springMaxSpeed": 90.0}),
    ("space", 'spring.core.module.zero_gravity', {
        "springStiffness": 0.40, "springDamping": 0.05, "springGain": 0.12,
        "springTipWeight": 0.80, "springMaxAngle": 45.0, "springMaxSpeed": 720.0}),
    ("taut", 'spring.core.module.stiff', {
        "springStiffness": 1.20, "springDamping": 1.00, "springGain": 0.12,
        "springTipWeight": 0.50, "springMaxAngle": 20.0, "springMaxSpeed": 480.0}),
)

_FPS = {"game": 15.0, "film": 24.0, "pal": 25.0, "ntsc": 30.0,
        "show": 48.0, "palf": 50.0, "ntscf": 60.0}

# 每個根控制器一份執行期狀態
S = {}


# ------------------------------------------------------------------ 小工具


def _shortNameF(node):
    return node.rsplit("|", 1)[-1].split(":")[-1]


_ROTATE_ORDERS = (
    om2.MEulerRotation.kXYZ,
    om2.MEulerRotation.kYZX,
    om2.MEulerRotation.kZXY,
    om2.MEulerRotation.kXZY,
    om2.MEulerRotation.kYXZ,
    om2.MEulerRotation.kZYX,
)


def _rotateOrderF(node):
    """節點自己的 rotateOrder（Maya 列舉 0..5 對應 OpenMaya 列舉）。"""
    try:
        index = int(cmds.getAttr(node + ".rotateOrder"))
    except Exception:
        index = 0
    return _ROTATE_ORDERS[index] if 0 <= index < len(_ROTATE_ORDERS) else _ROTATE_ORDERS[0]


def _eulerDegToQuatF(values, order):
    return om2.MEulerRotation(
        math.radians(float(values[0])),
        math.radians(float(values[1])),
        math.radians(float(values[2])),
        order).asQuaternion()


def _quatToEulerDegF(quat, order):
    euler = quat.asEulerRotation().reorder(order)
    return (math.degrees(euler.x), math.degrees(euler.y), math.degrees(euler.z))


def _undoStateF():
    """不 flush undo queue 的 undo 狀態查詢（state=True 會 flush 歷史）。"""
    try:
        return bool(cmds.undoInfo(q=True, stateWithoutFlush=True))
    except Exception:
        try:
            return bool(cmds.undoInfo(q=True, swf=True))
        except Exception:
            return True


def _matF(node):
    return om2.MMatrix(cmds.xform(node, q=True, ws=True, m=True))


def _quatF(matrix):
    try:
        return om2.MTransformationMatrix(matrix).rotation(asQuaternion=True)
    except Exception:
        return om2.MQuaternion(0.0, 0.0, 0.0, 1.0)


def _axisQuatF(a, b, maxDeg=45.0):
    """最小旋轉：把單位向量 a 轉到 b（不含扭轉），角度上限 maxDeg。"""
    a = a.normal()
    b = b.normal()
    dot = max(-1.0, min(1.0, a * b))
    axis = a ^ b
    if axis.length() < 1e-8:
        if dot > 0:
            return om2.MQuaternion(0.0, 0.0, 0.0, 1.0)
        axis = a ^ om2.MVector(0.0, 1.0, 0.0)
        if axis.length() < 1e-8:
            axis = a ^ om2.MVector(1.0, 0.0, 0.0)
    angle = min(math.atan2(axis.length(), dot), math.radians(maxDeg))
    axis = axis.normal()
    half = angle * 0.5
    scale = math.sin(half)
    return om2.MQuaternion(axis.x * scale, axis.y * scale, axis.z * scale,
                           math.cos(half))


def _fpsF():
    unit = cmds.currentUnit(q=True, time=True)
    return _FPS.get(unit, 24.0)


def _attrF(root, name, default=None):
    plug = root + "." + name
    if not cmds.objExists(plug):
        return default
    try:
        return cmds.getAttr(plug)
    except Exception:
        return default


def _isPlayingF():
    try:
        return bool(cmds.play(q=True, state=True))
    except Exception:
        return False


#: UI 模組注入的 QtCore provider（核心不直接 import PySide）；沒有 UI／Qt 時為 None。
_QT_PROVIDER = None


def _setQtProviderF(provider):
    """由 UI 注入回傳 QtCore 的 callable；核心本身不 import Qt/PySide。"""
    global _QT_PROVIDER
    _QT_PROVIDER = provider


def _qtF():
    """回傳 QtCore，沒有 UI 注入或沒有 Qt（mayapy／batch）就 None。"""
    provider = _QT_PROVIDER
    if provider is None:
        return None
    try:
        if cmds.about(batch=True):
            return None
    except Exception:
        return None
    try:
        qt = provider()
    except Exception:
        return None
    if qt is None:
        return None
    try:
        if qt.QCoreApplication.instance() is None:
            return None
    except Exception:
        return None
    return qt


def _isGroupF(name):
    short = _shortNameF(name)
    if "_grp" not in short:
        return False
    tail = short.rsplit("_grp", 1)[-1]
    return tail.isdigit()


# ------------------------------------------------------------------ 資料節點


def _readMetaF(node):
    if not cmds.objExists(node):
        return None
    if not cmds.attributeQuery(DATA_ATTR, n=node, ex=True):
        return None
    raw = cmds.getAttr("%s.%s" % (node, DATA_ATTR))
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def _writeMetaF(node, meta):
    if not cmds.attributeQuery(DATA_ATTR, n=node, ex=True):
        cmds.addAttr(node, ln=DATA_ATTR, dt="string")
    cmds.setAttr("%s.%s" % (node, DATA_ATTR),
                 json.dumps(meta, ensure_ascii=False), type="string")


def _uuidF(node):
    try:
        values = cmds.ls(node, uuid=True) or []
        return values[0] if values else None
    except Exception:
        return None


def _nodeByUuidF(value):
    if not value or not isinstance(value, str):
        return None
    try:
        found = cmds.ls(value, long=True) or []
        return found[0] if found else None
    except Exception:
        return None


def _dataNodeF(root):
    """找回這個根控制器的資料節點（重開場景、短名／完整路徑都能對到）。"""
    if not root or not cmds.objExists(root):
        return None
    rootLong = _resolveNodeF(root, strict=False)
    if not rootLong:
        return None
    rootUuid = _uuidF(rootLong)
    plugs = cmds.ls("*.%s" % DATA_ATTR) or []
    for plug in plugs:
        node = plug.split(".")[0]
        meta = _readMetaF(node)
        if not meta:
            continue
        if meta.get("rootUuid") and rootUuid and meta.get("rootUuid") == rootUuid:
            return node
        metaRoot = meta.get("root")
        if not metaRoot:
            continue
        metaRootLong = _resolveNodeF(metaRoot, strict=False)
        if metaRootLong == rootLong:
            return node
        # 舊資料沒有 rootUuid：meta 記的是短名而呼叫端給完整路徑時，用葉名比對
        if metaRootLong is None and _shortNameF(metaRoot) == _shortNameF(rootLong):
            return node
    return None


def _uniqueNodeF(base):
    name = base
    index = 1
    while cmds.objExists(name):
        name = "%s%d" % (base, index)
        index += 1
    return name


# ------------------------------------------------------------------ 鏈偵測


class _AmbiguousNameError(ValueError):
    """短名同時命中多個節點（名稱重複）時用的內部例外型別。"""


def _resolveNodeF(name, strict=True):
    """把短名或路徑解析成**唯一的完整路徑**（重複名稱時不再亂猜）。

    場景裡若有兩份同名 rig（`group1|…|new_ctrl9` 與 `group2|…|new_ctrl9`），
    短名會同時命中兩個節點；以前直接沿用短名會在 `listRelatives` 拋
    「More than one object matches name」。這裡一律回完整路徑，解析不到就
    strict 拋錯、非 strict 回 None。
    """
    if not name:
        return None
    try:
        matches = cmds.ls(name, long=True) or []
    except ValueError:
        # Maya 在短名重複時自己就會丟 "More than one object matches name"
        candidates = cmds.ls("*|%s" % _shortNameF(name), long=True) or []
        if strict:
            raise _AmbiguousNameError(
                "名稱重複，無法判斷是哪一個：%s\\n請在 Outliner 直接選取（含完整路徑）再安裝。\\n候選：%s"
                % (name, "、".join(candidates[:4]) or "（找不到）"))
        return None
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        short = _shortNameF(name)
        exact = [n for n in matches if _shortNameF(n) == short]
        if len(exact) == 1:
            return exact[0]
        if strict:
            raise _AmbiguousNameError(
                "名稱重複，無法判斷是哪一個：%s\\n請在 Outliner 選取（或用完整路徑／namespace）"
                "再安裝：%s" % (name, "、".join(matches[:4])))
        return None
    if strict:
        raise ValueError("找不到節點：%s" % name)
    return None


def _displayNameF(node):
    """對外顯示／當識別字用的名字：沒有同名衝突時用短名，有衝突時用完整路徑。"""
    if not node:
        return node
    short = _shortNameF(node)
    try:
        matches = cmds.ls(short, long=True) or []
    except Exception:
        matches = []
    return short if len(matches) == 1 else node


def _nextControlF(ctrl):
    """沿 ``<ctrl>_FP_joint1 → *_grp1 → *_grp2 → *_grp3 → 下一個控制器`` 找下一節（回完整路徑）。"""
    ctrl = _resolveNodeF(ctrl)
    joints = cmds.listRelatives(ctrl, children=True, type="joint", fullPath=True) or []
    if not joints:
        return None
    queue = [joints[0]]
    seen = set()
    while queue:
        node = queue.pop(0)
        if node in seen:
            continue
        seen.add(node)
        children = cmds.listRelatives(node, children=True, type="transform",
                                      fullPath=True) or []
        for child in children:
            if child in seen:
                continue
            if _isGroupF(child):
                queue.append(child)
                continue
            if cmds.listRelatives(child, shapes=True, fullPath=True):
                return _displayNameF(child)
            queue.append(child)
    return None


def _isAncestorF(ancestor, node):
    """``ancestor`` 是否為 ``node`` 的上層（含自身不算）。短名／完整路徑都吃。"""
    ancestorLong = _resolveNodeF(ancestor, strict=False) or ancestor
    current = _resolveNodeF(node, strict=False) or node
    for _ in range(256):
        parents = cmds.listRelatives(current, parent=True, fullPath=True) or []
        if not parents:
            return False
        current = parents[0]
        if current == ancestorLong:
            return True
    return False


def _validateChainF(chain):
    """檢查使用者給的控制器清單：重複、以及相鄰兩節是否真的一層接一層。

    只回傳警告字串，不拋錯——清單順序錯了仍然裝得上（數學是世界座標解算），
    但「一節控一節」的預期會不成立，所以一定要讓呼叫者看到。
    """
    warnings = []
    seen = []
    for ctrl in chain:
        if ctrl in seen:
            warnings.append(tr('spring.core.warning.duplicate_controller', p0=ctrl))
        seen.append(ctrl)
    if len(chain) > 1:
        for index in range(len(chain) - 1):
            parent, child = chain[index], chain[index + 1]
            if not _isAncestorF(parent, child):
                warnings.append(tr(
                    'spring.core.warning.chain_not_ancestor',
                    p0=index + 1, p1=parent, p2=index + 2, p3=child))
    return warnings


def thGetTentacleSpringChainF(rootCtrl):
    """從根控制器沿階層抓出整條控制器鏈（回傳含根，根 → 尾）。

    抓不到（例如控制器底下沒有 FP joint）時只回傳 ``[rootCtrl]``。
    """
    if not rootCtrl:
        raise ValueError("thGetTentacleSpringChainF 需要 rootCtrl")
    root = _resolveNodeF(rootCtrl)
    chain = [_displayNameF(root)]
    current = root
    while len(chain) < 200:
        nxt = _nextControlF(current)
        if not nxt or nxt in chain:
            break
        chain.append(_displayNameF(nxt))
        current = nxt
    return chain


# ------------------------------------------------------------------ 屬性


def _buildAttrsF(root, warnings=None):
    created = []
    for name, typ, default, low, high, nice in ROOT_ATTRS:
        if cmds.attributeQuery(name, n=root, ex=True):
            continue
        kwargs = {"ln": name, "k": True, "niceName": nice}
        if typ == "bool":
            kwargs.update({"at": "bool", "dv": int(default)})
        elif typ == "enum":
            kwargs.update({"at": "enum", "en": ":".join(AXIS_MODES),
                           "dv": int(default)})
        else:
            kwargs.update({"at": "double", "dv": float(default),
                           "min": float(low), "max": float(high)})
        cmds.addAttr(root, **kwargs)
        cmds.setAttr("%s.%s" % (root, name), default)
        created.append(name)
    return created


def _restoreFollowerRotationsF(root, state=None):
    """把控制器轉回安裝時的靜止局部旋轉。"""
    state = state or S.get(root) or {}
    meta = state.get("meta") or {}
    restRot = (meta.get("rest") or {}).get("localRot") or {}
    for node, values in restRot.items():
        if not cmds.objExists(node):
            continue
        try:
            if not cmds.getAttr(node + ".rotateX", lock=True):
                cmds.setAttr(node + ".rotate", float(values[0]),
                             float(values[1]), float(values[2]))
        except Exception:
            continue


# ------------------------------------------------------------------ 靜止姿態


def _matrixAtF(node, frame):
    """取「某一格」的世界矩陣，**不動時間軸**。

    以前是 `cmds.currentTime(frame)` 一格格掃，UI 一開就會看到模型被快轉，
    使用者以為工具在播動畫。`getAttr(worldMatrix, time=...)` 只做評估，
    時間軸與視圖都不動（實測 currentTime 前後相同）。
    """
    try:
        values = cmds.getAttr("%s.worldMatrix[0]" % node, time=float(frame))
        return om2.MMatrix(values)
    except Exception:
        return _matF(node)


def _rotationSpanF(node, start, end):
    """節點在範圍內的世界旋轉總變化量（度）；用來找真正的驅動來源。"""
    if not node or not cmds.objExists(node):
        return 0.0
    worst = 0.0
    base = None
    if int(end) < int(start):
        return 0.0
    step = max(1, int((int(end) - int(start)) / 24) or 1)
    frames = list(range(int(start), int(end) + 1, step))
    if frames and frames[-1] != int(end):
        frames.append(int(end))
    for frame in frames:
        quat = _quatF(_matrixAtF(node, frame))
        if base is None:
            base = quat
            continue
        delta = base.inverse() * quat
        worst = max(worst, math.degrees(2.0 * math.acos(
            max(-1.0, min(1.0, abs(delta.w))))))
    return worst


def _hasOwnAnimationF(node):
    """節點自己有沒有動畫曲線（rotate／translate／scale 任一）。"""
    if not node or not cmds.objExists(node):
        return False
    for attr in ("rotateX", "rotateY", "rotateZ", "translateX", "translateY",
                 "translateZ", "scaleX", "scaleY", "scaleZ"):
        plug = "%s.%s" % (node, attr)
        try:
            if cmds.listConnections(plug, type="animCurve"):
                return True
        except Exception:
            continue
    return False


def _motionSpanF(node, start, end):
    """節點在範圍內的世界矩陣實際變化（旋轉度數＋位移量）。

    只看世界矩陣，不看有沒有 key——這條 rig 的上層 grp 沒有 key、沒有連線，
    但被上層控制器帶動時世界矩陣會變。
    """
    if not node or not cmds.objExists(node):
        return {"rotationDeg": 0.0, "translate": 0.0}
    if int(end) < int(start):
        return {"rotationDeg": 0.0, "translate": 0.0}
    step = max(1, int((int(end) - int(start)) / 24) or 1)
    rotation = 0.0
    translation = 0.0
    baseMatrix = None
    baseQuat = None
    basePos = None
    frames = list(range(int(start), int(end) + 1, step))
    if frames and frames[-1] != int(end):
        frames.append(int(end))
    for frame in frames:
        matrix = _matrixAtF(node, frame)   # DG context：不動時間軸，畫面不會被快轉
        if baseMatrix is None:
            baseMatrix = matrix
            baseQuat = _quatF(matrix)
            basePos = om2.MVector(matrix[12], matrix[13], matrix[14])
            continue
        quat = _quatF(matrix)
        delta = baseQuat.inverse() * quat
        rotation = max(rotation, math.degrees(2.0 * math.acos(
            max(-1.0, min(1.0, abs(delta.w))))))
        position = om2.MVector(matrix[12], matrix[13], matrix[14])
        translation = max(translation, (position - basePos).length())
    return {"rotationDeg": round(rotation, 3), "translate": round(translation, 3)}


def _movesF(span):
    return span["rotationDeg"] > MOTION_EPS_ROT or span["translate"] > MOTION_EPS_MOVE


def _animatedAncestorNameF(node):
    """往上找第一個自己帶動畫曲線的上層（只用來寫人看得懂的說明）。"""
    parent = (cmds.listRelatives(node, parent=True, fullPath=True) or [None])[0]
    for _ in range(64):
        if not parent:
            return None
        if _hasOwnAnimationF(parent):
            return parent
        parent = (cmds.listRelatives(parent, parent=True, fullPath=True)
                  or [None])[0]
    return None


def thResolveTentacleSpringDriverF(chain, start=None, end=None):
    """決定驅動來源與寫入範圍（UI 不給輸入，全部自動）。

    判定順序（看世界矩陣實際變化，不看 key）：
    a. 第 1 節的 parent 有動作 → ``mode="ancestor"``，**N 節全部寫入**。
    b. 上層沒動、第 1 節自己有動作 → ``mode="self"``，只寫後 N-1 節。
    c. 都沒有動作 → ``mode="none"``，不寫任何 key。

    回傳 ``{"driver", "mode", "detail", "followers", "parent", "motion"}``；
    ``detail`` 是給狀態列看的人話（有動畫的上層名稱，或第 1 節自己）。
    """
    names = [_displayNameF(_resolveNodeF(c)) for c in (chain or []) if c]
    if not names:
        raise ValueError("請給至少一個控制器")
    frameStart = int(start if start is not None
                     else cmds.playbackOptions(q=True, min=True))
    frameEnd = int(end if end is not None
                   else cmds.playbackOptions(q=True, max=True))
    first = names[0]
    parent = (cmds.listRelatives(first, parent=True, fullPath=True) or [None])[0]
    parentMotion = _motionSpanF(parent, frameStart, frameEnd) if parent else {
        "rotationDeg": 0.0, "translate": 0.0}
    if parent and _movesF(parentMotion):
        detail = _displayNameF(_animatedAncestorNameF(first) or parent)
        return {"driver": _displayNameF(parent), "mode": "ancestor", "detail": detail,
                "parent": _displayNameF(parent), "followers": list(names),
                "motion": parentMotion, "start": frameStart, "end": frameEnd}
    ownMotion = _motionSpanF(first, frameStart, frameEnd)
    if _movesF(ownMotion):
        return {"driver": _displayNameF(first), "mode": "self", "detail": _displayNameF(first),
                "parent": _displayNameF(parent), "followers": names[1:],
                "motion": ownMotion, "start": frameStart, "end": frameEnd}
    return {"driver": _displayNameF(first), "mode": "none", "detail": None,
            "parent": _displayNameF(parent), "followers": [], "motion": ownMotion,
            "start": frameStart, "end": frameEnd}


def _pickDriverF(chain, start, end):
    """舊介面：回傳驅動節點名稱（內部用新的解析函式）。"""
    return thResolveTentacleSpringDriverF(chain, start, end)["driver"]


def _captureRestF(root, followers):
    rm = _matF(root)
    rq = _quatF(rm)
    rp = om2.MVector(rm[12], rm[13], rm[14])
    inv = rq.inverse()
    positions, matrices, parents, parentMatrices = [], [], [], []
    for follower in followers:
        matrix = _matF(follower)
        positions.append((om2.MVector(matrix[12], matrix[13], matrix[14]) - rp)
                         .rotateBy(inv))
        matrices.append([matrix[i] for i in range(16)])
        parentNames = cmds.listRelatives(follower, parent=True, fullPath=True) or []
        parents.append(parentNames[0] if parentNames else None)
        parentMatrices.append([_matF(parentNames[0])[i] for i in range(16)]
                              if parentNames else [matrix[i] for i in range(16)])
    if not positions:
        # 沒有 follower（例如整條鏈都沒有動作時先佔位）→ 給一個空但合法的靜止資料
        positions = [om2.MVector(0.0, 0.0, 0.0)]
    diffs = [positions[i + 1] - positions[i] for i in range(len(positions) - 1)]
    if diffs:
        diffs.append(diffs[-1])
    else:
        # 只有 1 個 follower：rest 方向用「驅動源→follower」在驅動源局部座標的方向，
        # 不要硬寫 (1,0,0)（會讓方向不是沿 X 的鏈彎錯軸）。
        single = positions[0]
        if single.length() > 1e-6:
            direction = single.normal()
        else:
            direction = om2.MVector(1.0, 0.0, 0.0)
        diffs.append(direction)
    inverseRoot = rm.inverse()
    rest = {
        "pos": [[p.x, p.y, p.z] for p in list(positions) + [positions[-1] + diffs[-1]]],
        "len": [d.length() for d in diffs],
        "dir": [[d.x, d.y, d.z] for d in [x.normal() for x in diffs]],
        "mat": [[(inverseRoot * om2.MMatrix(m))[i] for i in range(16)]
                for m in matrices],
        "parent": [[(inverseRoot * om2.MMatrix(m))[i] for i in range(16)]
                   for m in parentMatrices],
        "parentName": parents,
        "localRot": {},
    }
    for follower in followers:
        rot = cmds.getAttr(follower + ".rotate")[0]
        rest["localRot"][follower] = [float(rot[0]), float(rot[1]), float(rot[2])]
    return rest


def _stateFromMetaF(root, meta):
    rest = meta["rest"]
    restMat = [om2.MMatrix(m) for m in rest["mat"]]
    parentMat = [om2.MMatrix(m) for m in rest.get("parent") or rest["mat"]]
    relMat = []
    for index in range(len(restMat)):
        if index == 0:
            relMat.append(parentMat[0])
        else:
            relMat.append(restMat[index - 1].inverse() * parentMat[index])
    state = {
        "ready": True,
        "meta": meta,
        "driver": meta.get("driver") or meta.get("root"),
        "inert": (meta.get("driverMode") == "none"),
        "frozen": bool(meta.get("bake")),
        "restPos": [om2.MVector(*p) for p in rest["pos"]],
        "restLen": list(rest["len"]),
        "restDir": [om2.MVector(*d) for d in rest["dir"]],
        "restMat": restMat,
        "relMat": relMat,
        "followers": list(meta.get("followers") or []),
        "d": [], "dv": [], "Tprev": [],
        "last": time.perf_counter(),
        "lastFrame": None,
        "ticks": 0,
        "settled": True,
        "rootSig": None,
        "jobs": [],
        "fast": None,
        "watch": None,
        "baking": False,
        "enabledPrev": True,
        "lastLocal": {},
        "dataNode": None,
    }
    return state


def _resetSimF(root, restorePose=True):
    state = S.get(root)
    if not state:
        return
    driver = state.get("driver") or root
    rm = _matF(driver)
    rq = _quatF(rm)
    rp = om2.MVector(rm[12], rm[13], rm[14])
    if restorePose:
        # 回到靜止姿態（區域旋轉），避免上一次的殘留姿態被當成起始值
        restRot = (((state.get("meta") or {}).get("rest") or {})
                   .get("localRot") or {})
        for node, values in restRot.items():
            if not cmds.objExists(node):
                continue
            try:
                cmds.setAttr(node + ".rotate", float(values[0]),
                             float(values[1]), float(values[2]))
            except Exception:
                pass
    state["d"] = [om2.MVector(0.0, 0.0, 0.0) for _ in state["restPos"]]
    state["dv"] = [om2.MVector(0.0, 0.0, 0.0) for _ in state["restPos"]]
    state["lastLocal"] = {}
    for follower in state.get("followers") or []:
        if not cmds.objExists(follower):
            continue
        try:
            euler = cmds.getAttr(follower + ".rotate")[0]
            state["lastLocal"][follower] = _eulerDegToQuatF(
                euler, _rotateOrderF(follower))
        except Exception:
            continue
    state["Tprev"] = [(p.rotateBy(rq) + rp) for p in state["restPos"]]
    state["last"] = time.perf_counter()
    state["settled"] = True
    state["rootSig"] = _rootSignatureF(driver)
    state["lastFrame"] = None


# ------------------------------------------------------------------ 物理


def _stepF(root, dt):
    """推進一個時間步（dt 秒）。回傳是否真的有計算。"""
    state = S.get(root)
    if not state or not state["ready"]:
        return False
    if dt <= 0.0:
        return False
    if not state.get("followers"):
        return False   # 沒有動作來源（mode=none）時完全不寫場景
    if state.get("inert"):
        return False   # 安裝時就沒有動作來源：等使用者加了動畫再按「安裝 / 更新」
    if state.get("frozen"):
        return False   # 已經烘焙：播放由烘焙曲線負責，引擎不得再疊一層

    stiffness = max(0.02, _attrF(root, "springStiffness", 0.5))
    damping = max(0.02, _attrF(root, "springDamping", 0.35))
    gain = max(0.0, _attrF(root, "springGain", 0.15))
    tipWeight = min(1.0, max(0.0, _attrF(root, "springTipWeight", 0.85)))
    maxAngle = max(1.0, min(90.0, _attrF(root, "springMaxAngle", 45.0)))
    maxSpeed = max(30.0, min(1440.0, _attrF(root, "springMaxSpeed", 480.0)))
    axisIndex = int(_attrF(root, "springAxisMode", 0) or 0)
    axisMode = AXIS_MODES[axisIndex] if 0 <= axisIndex < len(AXIS_MODES) else "free"

    followers = state["followers"]
    restPos = state["restPos"]
    restLen = state["restLen"]
    restDir = state["restDir"]
    restMat = state["restMat"]
    relMat = state["relMat"]
    offsets = state["d"]
    velocities = state["dv"]
    previous = state["Tprev"]
    nPts = len(restPos)

    rm = _matF(state.get("driver") or root)
    rq = _quatF(rm)
    invq = rq.inverse()
    rp = om2.MVector(rm[12], rm[13], rm[14])

    targets, speeds = [], []
    for index in range(nPts):
        target = restPos[index].rotateBy(rq) + rp
        targets.append(target)
        speeds.append((target - previous[index]).rotateBy(invq) / max(dt, 1e-4))

    k = 400.0 * stiffness
    c = 20.0 * damping
    subSteps = 2
    h = dt / subSteps
    nLast = float(max(1, nPts - 1))
    for _ in range(subSteps):
        for index in range(nPts):
            ratio = index / nLast
            # 落後量往末端「加速累積」（平方分布）：等速平移時直鏈才會真的彎，
            # 線性分布只會讓整條鏈變成一條傾斜的直線（第一節吃光所有角度）。
            infl = (1.0 - tipWeight) + tipWeight * (ratio ** 2)
            targetOffset = speeds[index] * (-gain * infl)
            # 甩動／跳格時速度可能瞬間很大，夾住偏移量避免鏈條翻向。
            # 上限必須隨「這一節到根的距離」放大：同樣角速度下，越外側的點本來
            # 就該落後越多（速度 ∝ 半徑）。若固定用段長，末端幾節會全部頂到上限、
            # 偏移量變成同一個向量，那幾節就完全不轉（末端沒動畫）。
            sectionLen = restLen[min(index, len(restLen) - 1)]
            limit = 0.75 * sectionLen + 0.5 * restPos[index].length()
            if targetOffset.length() > limit:
                targetOffset = targetOffset.normal() * limit
            acc = (targetOffset - offsets[index]) * k - velocities[index] * c
            velocities[index] = velocities[index] + acc * h
            offsets[index] = offsets[index] + velocities[index] * h
            if offsets[index].length() > limit * 1.2:
                offsets[index] = offsets[index].normal() * (limit * 1.2)

    points = []
    prevPoint = None
    for index in range(nPts):
        point = (restPos[index] + offsets[index]).rotateBy(rq) + rp
        if prevPoint is None:
            points.append(point)
        else:
            delta = point - prevPoint
            length = delta.length()
            if length > 1e-6:
                points.append(prevPoint + delta * (restLen[index - 1] / length))
            else:
                points.append(prevPoint)
        prevPoint = points[-1]

    undoState = _undoStateF()
    try:
        cmds.undoInfo(swf=False)
    except Exception:
        undoState = None
    try:
        rootMatrix = rq.asMatrix()
        inverseRootMatrix = rq.inverse().asMatrix()
        previousWorld = None
        for index, follower in enumerate(followers):
            currentDir = (points[index + 1] - points[index]).normal()
            restDirection = restDir[index].rotateBy(rq)
            bendMatrix = _axisQuatF(restDirection, currentDir, maxAngle).asMatrix()
            if axisMode != "free":
                # 彎曲量先換到根局部座標過濾，再換回世界座標
                localBend = inverseRootMatrix * bendMatrix
                euler = om2.MTransformationMatrix(localBend).rotation()
                values = {"x": euler.x, "y": euler.y, "z": euler.z}
                for axis in "xyz":
                    if axis not in axisMode:
                        values[axis] = 0.0
                filtered = om2.MEulerRotation(values["x"], values["y"],
                                              values["z"], euler.order)
                bendMatrix = rootMatrix * filtered.asMatrix()
            rigidMatrix = rootMatrix * restMat[index]
            worldMatrix = bendMatrix * rigidMatrix
            # 父節點的世界旋轉由模擬自己推，不讀場景（避免 DG 快取落後）
            if index == 0:
                parentWorld = rootMatrix * relMat[0]
            else:
                parentWorld = previousWorld * relMat[index]
            localMatrix = parentWorld.inverse() * worldMatrix
            targetQuat = om2.MTransformationMatrix(localMatrix).rotation(
                asQuaternion=True)
            # 角速度上限：末端折疊時，幾何會在一格內翻 120 度以上（實測 f15 128 度），
            # 依每秒上限把這一格的最大轉量夾住，寧可慢一點也不要瞬間抽動。
            store = state.setdefault("lastLocal", {})
            previousQuat = store.get(follower)
            if previousQuat is not None:
                dot = abs(previousQuat.x * targetQuat.x
                          + previousQuat.y * targetQuat.y
                          + previousQuat.z * targetQuat.z
                          + previousQuat.w * targetQuat.w)
                swing = 2.0 * math.acos(min(1.0, dot))
                stepLimit = math.radians(maxSpeed * dt)
                if swing > stepLimit and swing > 1e-9:
                    targetQuat = om2.MQuaternion.slerp(
                        previousQuat, targetQuat, stepLimit / swing)
            store[follower] = targetQuat
            # 依 follower 自己的 rotateOrder 轉成歐拉角，非 XYZ 控制器才不會寫錯
            localEuler = targetQuat.asEulerRotation().reorder(_rotateOrderF(follower))
            cmds.setAttr(follower + ".rotate",
                         math.degrees(localEuler.x),
                         math.degrees(localEuler.y),
                         math.degrees(localEuler.z))
            previousWorld = worldMatrix
    finally:
        if undoState is not None:
            try:
                cmds.undoInfo(swf=undoState)
            except Exception:
                pass

    state["Tprev"] = targets
    state["ticks"] += 1
    state["settled"] = (all(v.length() < 0.05 for v in velocities)
                        and all(x.length() < 0.002 for x in offsets))
    return True


def _rootSignatureF(root):
    matrix = _matF(root)
    values = (round(matrix[12], 5), round(matrix[13], 5), round(matrix[14], 5))
    values += tuple(round(matrix[i], 5) for i in (0, 1, 2, 4, 5, 6, 8, 9, 10))
    return values


def _tickF(root):
    """由計時器／scriptJob 呼叫的即時 tick。"""
    state = S.get(root)
    if not state or not state["ready"] or state["baking"]:
        return
    if not cmds.objExists(root):
        _teardownF(root, removeData=False)
        return

    if not _attrF(root, "springEnabled", 1):
        # 已烘焙時姿態由 key 決定：這裡再還原靜止姿態只會造成單格抽動，
        # 下一格 key 又蓋回來（實測 69.52° → 0 → 69.52°）。
        if state.get("enabledPrev") and not state.get("frozen"):
            _restoreFollowerRotationsF(root, state)
        state["enabledPrev"] = False
        state["settled"] = True
        _stopFastF(root)
        return
    state["enabledPrev"] = True

    if state.get("inert"):
        # 安裝時沒有動作來源：只要驅動節點的世界矩陣一變（使用者開始做動畫），
        # 就重新判定一次；判定到動作才解除 inert。
        driver = state.get("driver") or root
        signature = _rootSignatureF(driver)
        if signature == state.get("inertSig"):
            return
        state["inertSig"] = signature
        meta = state.get("meta") or {}
        start = int(cmds.playbackOptions(q=True, min=True))
        end = int(cmds.playbackOptions(q=True, max=True))
        info = _refreshDriverF(root, meta, start, end)
        state = S.get(root) or state
        if not info or info.get("mode") == "none" or state.get("inert"):
            return

    signature = _rootSignatureF(state.get("driver") or root)
    if state["settled"] and signature == state.get("rootSig"):
        _stopFastF(root)
        return
    state["rootSig"] = signature

    now = time.perf_counter()
    frame = cmds.currentTime(q=True)
    lastFrame = state["lastFrame"]
    if lastFrame is None:
        state["lastFrame"] = frame
        state["last"] = now
        return

    delta = frame - lastFrame
    if abs(delta) < 1e-4:
        if _isPlayingF():
            # 播放中不做「同格拖曳」推進：播放只認影格變化，
            # 這樣每一格固定 1/fps，與烘焙逐幀一致（不受計時器抖動影響）。
            return
        elapsed = now - state["last"]
        if elapsed < 1.0 / 240.0:
            return
        elapsed = min(elapsed, 1.0 / 25.0)
        state["last"] = now
        state["lastFrame"] = frame
        _stepF(root, elapsed)
    else:
        steps = int(round(delta))
        if steps <= 0 or abs(delta - steps) > 0.01 or steps > 5:
            # 往回拖或跳格：從這一格重新開始
            _resetSimF(root)
            state["lastFrame"] = frame
            state["last"] = now
            return
        frameTime = 1.0 / _fpsF()
        if steps == 1:
            _stepF(root, frameTime)
        elif _isPlayingF():
            # 播放中掉格：用實際經過時間一次補上（不改場景時間，避免打斷播放）
            _stepF(root, steps * frameTime)
        else:
            # 拖時間滑桿跳格：逐格補算，結果與烘焙一致
            for offset in range(1, steps + 1):
                cmds.currentTime(lastFrame + offset)
                _stepF(root, frameTime)
            cmds.currentTime(frame)
        state["lastFrame"] = frame
        state["last"] = now

    if state["settled"] and not _isPlayingF():
        _stopFastF(root)


# ------------------------------------------------------------------ 引擎（Qt 計時器）


def _startFastF(root):
    state = S.get(root)
    if not state:
        return
    timer = state.get("fast")
    if timer is not None:
        if not timer.isActive():
            timer.start()
        return
    qt = _qtF()
    if qt is None:
        return
    timer = qt.QTimer()
    timer.setInterval(16)
    try:
        timer.setTimerType(qt.Qt.PreciseTimer)
    except Exception:
        pass
    timer.timeout.connect(lambda: _timerTickF(root))
    state["fast"] = timer
    timer.start()


def _timerTickF(root):
    """Qt 計時器回呼：例外不能讓計時器靜默卡死。"""
    try:
        _tickF(root)
    except Exception:
        import traceback
        state = S.get(root)
        if state is not None:
            state["lastError"] = traceback.format_exc()
        _stopFastF(root)


def _stopFastF(root):
    state = S.get(root)
    if not state:
        return
    timer = state.get("fast")
    if timer is not None and timer.isActive():
        timer.stop()


def _watchTickF(root):
    state = S.get(root)
    if not state:
        return
    if not cmds.objExists(root) or not cmds.attributeQuery("springEnabled", n=root, ex=True):
        _teardownF(root, removeData=False)
        return
    if not state["ready"] or state["baking"]:
        return
    if _isPlayingF():
        _startFastF(root)


def _ensureEngineF(root):
    state = S.get(root)
    if not state:
        return {"timers": False, "jobs": []}
    jobs = []
    if cmds.about(batch=True):
        # mayapy／batch：沒有事件迴圈，scriptJob 也不會觸發。
        # 由呼叫端手動推進（_tickF），或直接烘焙。
        state["jobs"] = []
        return {"timers": False, "jobs": [], "batch": True}
    for plug, callback in (
            (root + ".translate", lambda *a: _wakeF(root)),
            (root + ".rotate", lambda *a: _wakeF(root)),
            (root + ".scale", lambda *a: _wakeF(root)),
            (root + ".springEnabled", lambda *a: _wakeF(root)),
    ):
        if not cmds.objExists(plug):
            continue
        jobs.append(cmds.scriptJob(attributeChange=[plug, callback],
                                   killWithScene=True))
    jobs.append(cmds.scriptJob(event=["timeChanged", lambda *a: _wakeF(root)],
                               killWithScene=True))
    state["jobs"] = jobs

    qt = _qtF()
    if qt is not None:
        watch = qt.QTimer()
        watch.setInterval(100)
        watch.timeout.connect(lambda: _watchTickF(root))
        state["watch"] = watch
        watch.start()
        return {"timers": True, "jobs": jobs}

    # 沒有 Qt：只剩 scriptJob，播放期間不會 tick（會回報給使用者）
    return {"timers": False, "jobs": jobs}


def _wakeF(root):
    state = S.get(root)
    if not state or not state["ready"] or state["baking"]:
        return
    _startFastF(root)
    if state.get("fast") is None:
        # 沒有 Qt 計時器時，直接算一次
        _tickF(root)


def _ensureLiveStateF(root, meta=None, reset=False):
    """S 沒有 live state（重開場景／S.clear）時，從 data node 的 meta 重建。"""
    if not root or not cmds.objExists(root):
        return None
    state = S.get(root)
    if state and state.get("ready"):
        dataNode = state.get("dataNode")
        if not dataNode or cmds.objExists(dataNode):
            if meta is not None:
                state["meta"] = meta
            return state
        _teardownF(root, removeData=False)
    node = _dataNodeF(root)
    if meta is None and node:
        meta = _readMetaF(node)
    if not meta:
        return None
    fresh = _stateFromMetaF(root, meta)
    fresh["dataNode"] = node
    S[root] = fresh
    _resetSimF(root, restorePose=bool(reset))
    _ensureEngineF(root)
    return S.get(root)


def _teardownF(root, removeData=False):
    state = S.pop(root, None)
    if not state:
        return
    state["ready"] = False
    for job in state.get("jobs") or []:
        try:
            if cmds.scriptJob(exists=job):
                cmds.scriptJob(kill=job, force=True)
        except Exception:
            pass
    for key in ("fast", "watch"):
        timer = state.get(key)
        if timer is None:
            continue
        try:
            timer.stop()
            timer.deleteLater()
        except Exception:
            pass
        state[key] = None
    if removeData:
        node = state.get("dataNode") or _dataNodeF(root)
        if node and cmds.objExists(node):
            cmds.delete(node)


# ------------------------------------------------------------------ 安裝／移除


def _resolveRootF(rootCtrl):
    if rootCtrl:
        roots = [rootCtrl]
    else:
        selection = cmds.ls(selection=True, long=True) or []
        roots = selection[:1]
    if not roots:
        raise ValueError("請指定根部控制器（rootCtrl），或先選一個控制器")
    root = _displayNameF(_resolveNodeF(roots[0]))
    return root


def _installedRootsF():
    """目前有安裝紀錄的根：記憶體狀態 + 場景裡的 ``*_thSpring`` 資料節點。

    記憶體狀態可能是舊場景留下來的（換場景／重開檔案後 S 還在），所以只算
    「節點還在、且屬性還在」的那些根。
    """
    roots = []
    seenPaths = set()
    for root in list(S.keys()):
        state = S.get(root)
        if (not cmds.objExists(root)
                or not cmds.attributeQuery("springEnabled", n=root, ex=True)):
            # 場景切換／根被刪：別留著計時器与 scriptJob
            _teardownF(root, removeData=False)
            continue
        dataNode = (state or {}).get("dataNode")
        if dataNode and not cmds.objExists(dataNode):
            _teardownF(root, removeData=False)
            continue
        path = _resolveNodeF(root, strict=False) or root
        if path in seenPaths:
            continue
        seenPaths.add(path)
        roots.append(root)
    for node in cmds.ls("*" + DATA_SUFFIX + "*", type="network", long=False) or []:
        meta = _readMetaF(node) or {}
        root = _nodeByUuidF(meta.get("rootUuid")) or meta.get("root")
        if not root or not cmds.objExists(root):
            continue
        path = _resolveNodeF(root, strict=False) or root
        if path in seenPaths:
            continue
        seenPaths.add(path)
        roots.append(_displayNameF(_resolveNodeF(root, strict=False) or root))
    return roots


def _canonicalInstalledRootF(name):
    """把使用者給的名字（完整路徑／唯一短名／鏈上任一節）解析成安裝的根。"""
    if not name:
        return None
    if not cmds.objExists(name):
        return None
    # 重名短名在這裡直接丟清楚錯誤，不要亂挑
    targetLong = _resolveNodeF(name, strict=True)
    targetUuid = _uuidF(targetLong)

    def matchesF(nodeName):
        if not nodeName or not cmds.objExists(nodeName):
            return False
        longName = _resolveNodeF(nodeName, strict=False)
        if longName and targetLong and longName == targetLong:
            return True
        nodeUuid = _uuidF(nodeName) if longName else None
        return bool(nodeUuid and targetUuid and nodeUuid == targetUuid)

    def matchesMetaF(meta):
        if not meta:
            return False
        if targetUuid:
            if meta.get("rootUuid") and meta.get("rootUuid") == targetUuid:
                return True
            if targetUuid in [u for u in (meta.get("chainUuids") or []) if u]:
                return True
            if targetUuid in [u for u in (meta.get("followerUuids") or []) if u]:
                return True
        root = meta.get("root")
        if root and matchesF(root):
            return True
        return any(matchesF(c) for c in (meta.get("chain") or []))

    def resolveRootNameF(meta, fallback):
        uuidRoot = _nodeByUuidF(meta.get("rootUuid"))
        if uuidRoot:
            return _displayNameF(uuidRoot)
        return fallback

    # 先查記憶體狀態（含 meta 的 chain）
    for root, state in list(S.items()):
        meta = state.get("meta") or {}
        if not cmds.objExists(root) and not meta:
            continue
        if matchesMetaF(meta) or matchesF(root):
            liveRoot = _nodeByUuidF(meta.get("rootUuid")) or root
            if liveRoot and cmds.objExists(liveRoot):
                return _displayNameF(_resolveNodeF(liveRoot, strict=False) or liveRoot)
            return root
    # 再查場景裡的 data node
    for node in cmds.ls("*" + DATA_SUFFIX + "*", type="network", long=False) or []:
        meta = _readMetaF(node) or {}
        if matchesMetaF(meta):
            root = meta.get("root")
            if root and not cmds.objExists(root):
                root = None
            root = resolveRootNameF(meta, root or targetLong)
            if root and cmds.objExists(root):
                return root
    return None


def _findInstalledRootF(name):
    """把「根、或鏈上任何一節」對到真正安裝的根；找不到回 ``None``。"""
    if not name:
        return None
    return _canonicalInstalledRootF(name)


def _resolveInstalledRootF(name, strict=False):
    """使用者給的名字可能是根，也可能是鏈上任何一節（例如 joint1_ctrl 的鏈尾）。

    一律對到真正的根，避免「明明裝了卻說沒安裝」。
    """
    root = _findInstalledRootF(name)
    if root:
        return root
    if not strict:
        return None
    roots = _installedRootsF()
    if roots:
        raise RuntimeError("這條鏈還沒安裝跟隨模擬：%s；目前安裝的根是 %s，"
                           "請用該根（或它鏈上的任何一節）呼叫"
                           % (name, "、".join(roots)))
    raise RuntimeError("這條鏈還沒安裝跟隨模擬：%s；場景裡沒有安裝紀錄，"
                       "請先 thAddTentacleSpringF(...)" % name)


def thAddTentacleSpringF(rootCtrl=None, controls=None, replace=True,
                         recaptureRest=False, driver="auto", **overrides):
    """把跟隨模擬掛到一條控制器鏈上（可重複呼叫，不會重複加東西）。

    參數
    ----
    rootCtrl: 根部控制器名稱（屬性的家）。省略時取目前選取的第一個物件。
    controls: 完整控制器清單（根 → 尾）。省略時沿階層自動抓。
    driver: 驅動來源。``"auto"``（預設）＝第一個控制器有旋轉就用它，否則往上找
            有動畫的上層；也可以直接給節點名。
    replace: 已安裝時重新接上引擎（預設 True）；False 則直接回報已存在。
    recaptureRest: True 會用目前姿態重新擷取靜止姿態。
    **overrides: 直接覆寫參數，例如 ``springGain=0.3``。

    回傳 dict（``ok``、``chain``、``followers``、``attrs``、``jobs``、``timers`` …）。
    """
    if not rootCtrl and controls:
        # 只給清單時，清單第一個就當根（README 的用法）
        rootCtrl = list(controls)[0]
    root = _resolveRootF(rootCtrl)
    warnings = []
    if controls:
        # 一律換成完整路徑：場景有同名節點（複製整組 rig）時，短名會在
        # listRelatives / setAttr 撞「More than one object matches name」。
        chain = [_displayNameF(_resolveNodeF(c)) for c in controls]
        if chain and chain[0] != root:
            chain = [root] + [c for c in chain if c != root]
        warnings.extend(_validateChainF(chain))
        deduped = []
        for ctrl in chain:
            if ctrl not in deduped:
                deduped.append(ctrl)
        chain = deduped
    else:
        chain = thGetTentacleSpringChainF(root)
    missing = [c for c in chain if not cmds.objExists(c)]
    if missing:
        raise ValueError("這些控制器不存在：%s" % missing)
    if len(chain) < 2:
        raise ValueError("鏈上只有 %s，抓不到後續控制器；請用 controls= 直接給清單"
                         % root)
    # 驅動來源自動判定（看世界矩陣實際變化）：上層有動 → N 節全寫；只有自己動 → 寫後 N-1。
    mode = "self"
    detail = root
    motion = {"rotationDeg": 0.0, "translate": 0.0}
    if driver in (None, "auto", "AUTO", True):
        resolution = thResolveTentacleSpringDriverF(chain)
        driver = resolution["driver"]
        mode = resolution["mode"]
        detail = resolution["detail"]
        motion = resolution["motion"]
        followers = list(resolution["followers"])
    elif not cmds.objExists(driver):
        warnings.append(tr('spring.core.warning.driver_missing_fallback',
                           p0=driver, p1=root))
        driver = root
        followers = chain[1:]
    else:
        mode = "self" if driver == chain[0] else "ancestor"
        followers = chain[1:] if driver == chain[0] else list(chain)
    if mode == "none":
        warnings.append(tr('spring.core.warning.no_motion_source'))
        # 沒有動作來源：圖仍然建立（方便事後直接按安裝/更新），但引擎保持 inert，
        # 不寫任何節點，避免「只有第一節在抖」被誤認成模擬效果。
        if not followers:
            followers = chain[1:]

    # 先驗證 overrides（型別／範圍）再碰場景：不能屬性建了一半才丟錯
    defs = dict((name, (typ, default, low, high))
                for name, typ, default, low, high, _nice in ROOT_ATTRS)
    overrideValues = {}
    for key, value in overrides.items():
        if key not in ATTR_NAMES:
            raise ValueError("不認得的參數 %r；可用：%s" % (key, ATTR_NAMES))
        typ, _default, low, high = defs[key]
        try:
            if typ == "bool":
                checked = 1 if int(float(value)) else 0
            elif typ == "enum":
                checked = int(round(float(value)))
                if not 0 <= checked < len(AXIS_MODES):
                    raise ValueError("枚舉超出範圍")
            else:
                checked = float(value)
                if checked < low or checked > high:
                    raise ValueError("超出範圍")
        except Exception:
            raise ValueError("參數 %s 的值不合法：%r" % (key, value))
        overrideValues[key] = checked

    node = _dataNodeF(root)
    metaOld = _readMetaF(node) if node else None
    if metaOld and not replace:
        return {"ok": True, "existing": True, "root": root, "chain": chain,
                "followers": followers, "dataNode": node}

    previous = S.get(root)
    attrsBefore = {}
    for name in ATTR_NAMES:
        if cmds.attributeQuery(name, n=root, ex=True):
            try:
                attrsBefore[name] = cmds.getAttr("%s.%s" % (root, name))
            except Exception:
                attrsBefore[name] = None
    nodeNew = None
    nodeExisted = bool(node)
    oldMetaJson = None
    if node and cmds.objExists(node) and cmds.attributeQuery(DATA_ATTR, n=node, ex=True):
        try:
            oldMetaJson = cmds.getAttr("%s.%s" % (node, DATA_ATTR))
        except Exception:
            oldMetaJson = None
    created = []
    meta = (json.loads(json.dumps(metaOld)) if metaOld else {
        "version": VERSION,
        "root": root,
        "createdAttrs": [],
        "createdAt": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    engine = {"timers": False, "jobs": []}
    try:
        created = _buildAttrsF(root, warnings)
        meta.setdefault("createdAttrs", [])
        for name in created:
            if name not in meta["createdAttrs"]:
                meta["createdAttrs"].append(name)
        for key, value in overrideValues.items():
            if not cmds.attributeQuery(key, n=root, ex=True):
                raise ValueError("控制器上沒有 %s" % key)
            cmds.setAttr("%s.%s" % (root, key), value)

        if node is None:
            node = cmds.createNode("network",
                                   name=_uniqueNodeF(_shortNameF(root) + DATA_SUFFIX))
            nodeNew = node
            cmds.addAttr(node, ln=DATA_ATTR, dt="string")
            try:
                cmds.setAttr(node + ".isHistoricallyInteresting", 0)
            except Exception:
                pass

        recaptureNeeded = bool(
            not meta.get("bake") and (
                recaptureRest or not meta.get("rest") or meta.get("chain") != chain
                or meta.get("driver") != driver))
        if recaptureNeeded:
            if not recaptureRest and meta.get("rest"):
                # 重抓 rest 前先把目前的模擬變形還原成舊 rest，避免把變形當新 rest
                oldLocal = (meta["rest"].get("localRot") or {})
                for nodeName, values in oldLocal.items():
                    if not cmds.objExists(nodeName):
                        continue
                    try:
                        cmds.setAttr(nodeName + ".rotate", float(values[0]),
                                     float(values[1]), float(values[2]))
                    except Exception:
                        pass
            meta["rest"] = _captureRestF(driver, followers)
        meta["chain"] = list(chain)
        meta["followers"] = list(followers)
        meta["driver"] = driver
        meta["driverMode"] = mode
        meta["driverDetail"] = detail
        meta["driverMotion"] = dict(motion)
        meta["toolVersion"] = __version__
        meta["version"] = VERSION
        meta["name"] = _shortNameF(node)
        meta["root"] = root
        meta["rootUuid"] = _uuidF(root)
        meta["chainUuids"] = [_uuidF(c) for c in chain]
        meta["followerUuids"] = [_uuidF(c) for c in followers]
        _writeMetaF(node, meta)

        if previous:
            _teardownF(root, removeData=False)
        state = _stateFromMetaF(root, meta)
        state["dataNode"] = node
        S[root] = state
        _resetSimF(root)
        engine = _ensureEngineF(root)
    except Exception:
        # 回滾：這次新建的屬性／資料節點清掉；既有屬性值還原
        if nodeNew and cmds.objExists(nodeNew):
            try:
                cmds.delete(nodeNew)
            except Exception:
                pass
        elif nodeExisted and oldMetaJson is not None and cmds.objExists(node):
            try:
                cmds.setAttr("%s.%s" % (node, DATA_ATTR), oldMetaJson, type="string")
            except Exception:
                pass
        for name in ATTR_NAMES:
            if name in attrsBefore:
                if attrsBefore[name] is not None and cmds.attributeQuery(name, n=root, ex=True):
                    try:
                        cmds.setAttr("%s.%s" % (root, name), attrsBefore[name])
                    except Exception:
                        pass
            elif cmds.attributeQuery(name, n=root, ex=True):
                try:
                    cmds.deleteAttr("%s.%s" % (root, name))
                except Exception:
                    pass
        if previous:
            previous["ready"] = True
            S[root] = previous
        raise

    if not engine["timers"]:
        warnings.append(tr('spring.core.warning.no_qt_event_loop'))

    return {
        "ok": True,
        "driver": driver,
        "driverMode": mode,
        "driverDetail": detail,
        "version": __version__,
        "root": root,
        "chain": list(chain),
        "followers": list(followers),
        "attrs": {name: _attrF(root, name) for name in ATTR_NAMES},
        "createdAttrs": created,
        "dataNode": node,
        "jobs": engine["jobs"],
        "timers": engine["timers"],
        "warnings": warnings,
    }


def thResetTentacleSpringF(rootCtrl):
    """用目前姿態重新擷取靜止姿態（改完 rest pose 之後用）。"""
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else None
    if not meta:
        raise RuntimeError("這條鏈還沒安裝跟隨模擬：%s" % root)
    followers = meta["followers"]
    driver = meta.get("driver") or root
    # 與安裝／模擬一致：rest 是相對「驅動來源」的座標系，不是 root
    meta["rest"] = _captureRestF(driver, followers)
    _writeMetaF(node, meta)
    previous = S.get(root)
    fresh = _stateFromMetaF(root, meta)
    fresh["dataNode"] = node
    if previous:
        for key in ("jobs", "fast", "watch", "ticks", "settled", "enabledPrev",
                    "lastFrame", "last", "lastLocal"):
            fresh[key] = previous.get(key) if key in ("jobs", "fast", "watch") else fresh.get(key)
    S[root] = fresh
    if not previous:
        _ensureEngineF(root)
    _resetSimF(root)
    return {"ok": True, "root": root, "restCaptured": True}


def thSetTentacleSpringEnabledF(rootCtrl, enabled):
    """開關模擬（等同切換 ``springEnabled``）。

    三種情況的行為不同，回傳的 ``mode`` 會講清楚：

    * ``live``：還沒烘焙 → 直接開關即時模擬。
    * ``bake_layer``：烘焙在獨立 anim layer → 同時靜音／取消靜音那一層，
      這樣「烤完再關」才有畫面效果。
    * ``bake_base``：烘焙在 Base 層 → 只設定屬性；動作是 key，關不掉，
      要清烘焙才會消失（UI 會把開關停用並提示）。
    """
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    if not cmds.attributeQuery("springEnabled", n=root, ex=True):
        raise RuntimeError("控制器上沒有 springEnabled：%s" % root)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else {}
    _ensureLiveStateF(root, meta or None)
    bake = (meta or {}).get("bake") or {}
    layer = bake.get("layer")
    cmds.setAttr(root + ".springEnabled", 1 if enabled else 0)
    if layer and cmds.objExists(layer) and cmds.nodeType(layer) == "animLayer":
        cmds.animLayer(layer, edit=True, mute=not bool(enabled))
        return {"ok": True, "root": root, "enabled": bool(enabled),
                "mode": "bake_layer", "layer": layer}
    _wakeF(root)
    return {"ok": True, "root": root, "enabled": bool(enabled),
            "mode": "bake_base" if bake else "live"}


def thGetTentacleSpringPresetsF():
    """回傳情境預設清單（複本）：`[{"id", "label", "attrs"}, ...]`。

    UI 用這個建下拉；順序就是建議順序（由常見到大氣候情境）。
    """
    return [{"id": pid, "label": label, "attrs": dict(attrs)}
            for pid, label, attrs in SPRING_PRESETS]


def thApplyTentacleSpringPresetF(rootCtrl, presetId):
    """把一組情境預設寫進根部控制器的參數（不碰開關、不碰烘焙）。

    回傳 ``{"ok", "root", "preset", "label", "applied"}``；找不到 id 丟 ValueError。
    """
    wanted = None
    for pid, label, attrs in SPRING_PRESETS:
        if pid == presetId:
            wanted = (pid, label, attrs)
            break
    if wanted is None:
        raise ValueError("不認得的情境預設 %r；可用：%s"
                         % (presetId, "、".join(p for p, _l, _a in SPRING_PRESETS)))
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    applied = {}
    missing = []
    for name, value in wanted[2].items():
        if not cmds.attributeQuery(name, n=root, ex=True):
            missing.append(name)
            continue
        cmds.setAttr("%s.%s" % (root, name), value)
        applied[name] = value
    _ensureLiveStateF(root)
    _wakeF(root)
    return {"ok": True, "root": root, "preset": wanted[0], "label": wanted[1],
            "applied": applied, "missing": missing}


def thValidateTentacleSpringChainF(chain):
    """檢查使用者給的控制器清單；回傳警告字串清單（空＝沒問題）。

    檢查：節點是否存在、是否重複、相鄰兩節在階層上是不是「上一層 → 下一層」。
    UI 的「讀取選取」直接用它，避免把亂序或跨鏈的選取當成合法鏈。
    """
    names = list(chain or [])
    warnings = [c for c in names if not cmds.objExists(c)]
    if warnings:
        return [tr('spring.core.warning.missing_controllers',
                   p0="、".join(warnings))]
    return _validateChainF(names)


def thGetInstalledTentacleSpringRootsF():
    """回傳場景裡所有已安裝跟隨模擬的根（根 → 尾的鏈可再用 thGetTentacleSpringInfoF 取）。"""
    return list(_installedRootsF())


def thGetTentacleSpringInfoF(rootCtrl=None):
    """回報目前安裝狀態；沒安裝回傳 ``None``。"""
    try:
        root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    except _AmbiguousNameError:
        raise
    except ValueError:
        return None
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else None
    if not meta:
        return None
    # 重開場景／S 被清空時，讀 info 就把 live state 與引擎（batch 只有狀態）重建
    state = _ensureLiveStateF(root, meta)
    info = {
        "root": root,
        "driver": meta.get("driver") or root,
        "driverMode": meta.get("driverMode") or "self",
        "driverDetail": meta.get("driverDetail"),
        "version": meta.get("version"),
        "version_tool": __version__,
        "version_install": meta.get("toolVersion"),
        "chain": list(meta.get("chain") or []),
        "followers": list(meta.get("followers") or []),
        "dataNode": node,
        "attrs": {name: _attrF(root, name) for name in ATTR_NAMES
                  if cmds.attributeQuery(name, n=root, ex=True)},
        "createdAttrs": list(meta.get("createdAttrs") or []),
        "bake": dict(meta.get("bake") or {}),
        "engine": {
            "ready": bool(state and state["ready"]),
            "ticks": state["ticks"] if state else 0,
            "settled": state["settled"] if state else True,
            "jobs": list(state.get("jobs") or []) if state else [],
            "fastTimer": bool(state and state.get("fast")
                              and state["fast"].isActive()),
            "watchTimer": bool(state and state.get("watch")
                               and state["watch"].isActive()),
            "baking": bool(state and state["baking"]),
        },
        "lastError": (state or {}).get("lastError"),
    }
    return info


# ------------------------------------------------------------------ 烘焙


def _channelKeysF(node, channel):
    """回傳某個通道既有的 key：[(time, value), ...]。"""
    times = cmds.keyframe(node, at=channel, q=True, timeChange=True) or []
    result = []
    for value in times:
        try:
            evaluated = cmds.keyframe(node, at=channel, q=True, eval=True,
                                      time=(value, value))
        except Exception:
            evaluated = None
        if evaluated is None:
            evaluated = cmds.keyframe(node, at=channel, q=True, valueChange=True,
                                      time=(value, value))
        if not evaluated:
            continue
        result.append((float(value), float(evaluated[0])))
    return result


def _refreshDriverF(root, meta, start, end):
    """烘焙前重新判定驅動源；變了就把靜止姿態改拍到新的參考節點。

    使用者常常「先安裝、後做動畫」，所以安裝當下判定為「沒有動作」是正常的；
    真正的判定在烘焙前做一次，這樣兩種順序都能用。
    """
    chain = list(meta.get("chain") or [])
    if not chain:
        return None
    info = thResolveTentacleSpringDriverF(chain, start, end)
    followers = list(info["followers"]) or chain[1:]
    modeChanged = info["mode"] != meta.get("driverMode")
    driverChanged = info["driver"] != meta.get("driver")
    meta["followers"] = followers
    meta["driverMode"] = info["mode"]
    meta["driverDetail"] = info["detail"]
    meta["driverMotion"] = dict(info["motion"])
    if not driverChanged:
        # 只是判定結果變了（例如先安裝、後做動畫）：不重拍靜止姿態，避免蓋掉使用者現在的 pose
        if modeChanged:
            st = S.get(root)
            if st is not None:
                st["meta"] = meta
                st["followers"] = followers
                st["inert"] = (info["mode"] == "none")
            # S 空時（重開場景）也要從 data node 找回並寫回 meta
            node = ((st.get("dataNode") if st else None) or _dataNodeF(root))
            if node and cmds.objExists(node):
                meta["driver"] = info["driver"]
                _writeMetaF(node, meta)
            return info
        return info
    state = S.get(root)
    restRot = ((meta.get("rest") or {}).get("localRot") or {})
    current = cmds.currentTime(q=True)
    wasBaking = bool(state and state.get("baking"))
    if state is not None:
        state["baking"] = True      # 撥時間的過程中不要讓計時器再 tick
    try:
        cmds.currentTime(int(start))
        for node, values in restRot.items():
            if cmds.objExists(node):
                try:
                    cmds.setAttr(node + ".rotate", float(values[0]),
                                 float(values[1]), float(values[2]))
                except Exception:
                    pass
        followers = list(info["followers"])
        if not followers:
            followers = chain[1:]
        meta["rest"] = _captureRestF(info["driver"] or chain[0], followers)
        meta["followers"] = followers
        meta["driver"] = info["driver"]
        meta["driverMode"] = info["mode"]
        meta["driverDetail"] = info["detail"]
        meta["driverMotion"] = dict(info["motion"])
        node = ((state.get("dataNode") if state else None) or _dataNodeF(root))
        if node and cmds.objExists(node):
            _writeMetaF(node, meta)
        if state is not None:
            fresh = _stateFromMetaF(root, meta)
            fresh["dataNode"] = node
            for key in ("jobs", "fast", "watch", "ticks", "settled",
                        "enabledPrev"):
                fresh[key] = state.get(key)
            S[root] = fresh
            _resetSimF(root)
    finally:
        cmds.currentTime(current)
        if state is not None:
            state["baking"] = wasBaking
    return info


def _driverCheckF(root, start, end):
    """烘焙前檢查根在範圍內有沒有旋轉（順便暫停 tick，免得來回撥時間觸發模擬）。"""
    state = S.get(root)
    wasBaking = bool(state and state.get("baking"))
    if state is not None:
        state["baking"] = True
    try:
        return thCheckTentacleSpringDriverF(root, start, end)
    finally:
        if state is not None:
            state["baking"] = wasBaking


def _keysInRangeF(keys, start, end):
    return [(t, v) for (t, v) in keys if start - 1e-6 <= t <= end + 1e-6]


def thCheckTentacleSpringDriverF(rootCtrl=None, start=None, end=None):
    """檢查「驅動源」在指定範圍內到底有沒有動（根不轉就沒有二次動態）。

    回傳 ``{"root", "start", "end", "rotationDeg", "translate", "drives": bool,
    "animatedAncestors": [...]}``。``animatedAncestors`` 是根的上層裡有 key 的節點，
    用來提示「你的動畫其實打在更上面」。
    """
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else {}
    state = _ensureLiveStateF(root, meta or None) or S.get(root) or {}
    if not meta:
        meta = state.get("meta") or {}
    driver = meta.get("driver") or root
    frameStart = int(start if start is not None
                     else cmds.playbackOptions(q=True, min=True))
    frameEnd = int(end if end is not None
                   else cmds.playbackOptions(q=True, max=True))
    if frameEnd < frameStart:
        raise ValueError("影格範圍不對：%s → %s" % (frameStart, frameEnd))
    step = max(1, int((frameEnd - frameStart) / 24) or 1)
    frames = list(range(frameStart, frameEnd + 1, step))
    if frames[-1] != frameEnd:
        frames.append(frameEnd)
    matrices = [_matrixAtF(driver, frame) for frame in frames]   # 不動時間軸
    rotation = 0.0
    translation = 0.0
    first = matrices[0]
    baseQuat = _quatF(first)
    basePos = om2.MVector(first[12], first[13], first[14])
    for matrix in matrices[1:]:
        quat = _quatF(matrix)
        delta = baseQuat.inverse() * quat
        rotation = max(rotation, math.degrees(2.0 * math.acos(
            max(-1.0, min(1.0, abs(delta.w))))))
        position = om2.MVector(matrix[12], matrix[13], matrix[14])
        translation = max(translation, (position - basePos).length())
    ancestors = []
    parent = (cmds.listRelatives(root, parent=True, fullPath=True) or [None])[0]
    for _ in range(64):
        if not parent:
            break
        count = 0
        try:
            count = int(cmds.keyframe(parent, q=True, keyframeCount=True) or 0)
        except Exception:
            count = 0
        if count:
            ancestors.append(_displayNameF(parent))
        parent = (cmds.listRelatives(parent, parent=True, fullPath=True)
                  or [None])[0]
    return {"root": root,
            "driver": driver,
            "mode": meta.get("driverMode") or ("self" if driver == root else "ancestor"),
            "detail": meta.get("driverDetail"),
            "start": frameStart,
            "end": frameEnd,
            "rotationDeg": round(rotation, 3),
            "translate": round(translation, 3),
            "drives": (rotation > MOTION_EPS_ROT
                       or translation > MOTION_EPS_MOVE),
            "animatedAncestors": ancestors}


def _unwrapSeriesF(series):
    """把 ``[(frame, [rx, ry, rz]), ...]`` 接成連續的歐拉角。

    矩陣分解出來的歐拉角會在 ±180 換支（+179 → −179），播起來像同一格
    轉了 358 度。這裡只換成等價角度（加減 360 的整數倍），姿態完全不變。
    """
    if not series:
        return series
    previous = list(series[0][1])
    result = [(series[0][0], list(previous))]
    for frame, values in series[1:]:
        adjusted = []
        for axis, value in enumerate(values):
            while value - previous[axis] > 180.0:
                value -= 360.0
            while value - previous[axis] < -180.0:
                value += 360.0
            adjusted.append(value)
        previous = adjusted
        result.append((frame, adjusted))
    return result


def _simulateRangeF(root, start, end):
    """從 start 靜止姿態模擬到 end，回傳 {控制器: [(frame, [rx, ry, rz]), ...]}。

    第一格不推進（等同即時模式在該格只記錄起始姿態），之後每格固定 1/fps，
    與即時 tick 的步進完全相同。
    """
    state = S[root]
    followers = state["followers"]
    frameTime = 1.0 / _fpsF()
    cmds.currentTime(int(start))
    _resetSimF(root)
    data = {follower: [] for follower in followers}
    for frame in range(int(start), int(end) + 1):
        if frame != int(start):
            cmds.currentTime(frame)
            _stepF(root, frameTime)
        for follower in followers:
            rot = cmds.getAttr(follower + ".rotate")[0]
            data[follower].append((frame, [float(rot[0]), float(rot[1]),
                                           float(rot[2])]))
    for follower in followers:
        data[follower] = _unwrapSeriesF(data[follower])
    return data


def thBakeTentacleSpringF(rootCtrl=None, start=None, end=None, layer=False,
                          overwrite=False, layerName=None):
    """把即時模擬烘成關鍵影格（只寫 rotateX／rotateY／rotateZ）。

    參數
    ----
    start／end: 影格範圍，省略時用播放範圍。
    layer: True 會把 key 寫進一個新的 anim layer（``<root>_springBake``），
           Base 層的既有動畫完全不受影響；清除時刪掉那一層即可。
    overwrite: Base 層在範圍內已有 key 時，預設**拒絕**；True 會先記錄舊 key，
           清除時一併還原。
    """
    if rootCtrl is None:
        raise ValueError("thBakeTentacleSpringF 需要 rootCtrl")
    root = _resolveInstalledRootF(rootCtrl, strict=True)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else None
    if not meta:
        raise RuntimeError("這條鏈還沒安裝跟隨模擬：%s" % root)
    frameStart = int(start if start is not None
                     else cmds.playbackOptions(q=True, min=True))
    frameEnd = int(end if end is not None
                   else cmds.playbackOptions(q=True, max=True))
    if frameEnd < frameStart:
        raise ValueError("影格範圍不對：%s → %s" % (frameStart, frameEnd))

    if meta.get("bake"):
        return {"ok": False, "reason": "bake_exists",
                "message": tr('spring.core.message.bake_exists'),
                "bake": dict(meta["bake"])}

    # 重開場景／S 空時先重建 live state（batch 不建 timer）
    state = _ensureLiveStateF(root, meta)
    meta = (state or {}).get("meta") or meta
    driver = _refreshDriverF(root, meta, frameStart, frameEnd)
    if driver is not None and driver["mode"] == "none":
        return {"ok": False, "reason": "driver_static",
                "message": tr('spring.core.message.driver_static_range',
                               p0=frameStart, p1=frameEnd),
                "driver": driver}
    driver = _driverCheckF(root, frameStart, frameEnd)
    if not driver["drives"]:
        hint = ""
        if driver["animatedAncestors"]:
            hint = tr('spring.core.message.animation_on_ancestor_hint',
                      p0="、".join(driver["animatedAncestors"]), p1=root)
        return {"ok": False, "reason": "driver_static",
                "message": tr('spring.core.message.root_no_motion',
                               p0=root, p1=frameStart, p2=frameEnd,
                               p3=driver["rotationDeg"], p4=hint),
                "driver": driver}

    state = _ensureLiveStateF(root, meta) or S.get(root) or _stateFromMetaF(root, meta)
    S.setdefault(root, state)
    state["meta"] = meta
    followers = state["followers"]
    channels = {}
    conflicts = {}
    for follower in followers:
        for axis in ("rotateX", "rotateY", "rotateZ"):
            keys = _channelKeysF(follower, axis)
            channels[(follower, axis)] = keys
            hits = _keysInRangeF(keys, frameStart, frameEnd)
            if hits:
                conflicts.setdefault(follower, {})[axis] = hits

    if conflicts and not layer and not overwrite:
        return {"ok": False, "reason": "existing_keys",
                "message": tr('spring.core.message.existing_keys_conflict',
                               p0=frameStart, p1=frameEnd,
                               p2=", ".join(sorted(conflicts))),
                "conflicts": sorted(conflicts)}

    undoOpened = False
    try:
        cmds.undoInfo(openChunk=True, chunkName="TentacleSpringBake")
        undoOpened = True
    except Exception:
        undoOpened = False
    state["baking"] = True
    _stopFastF(root)
    current = cmds.currentTime(q=True)
    preBake = {follower: {axis: cmds.getAttr("%s.%s" % (follower, axis))
                          for axis in ("rotateX", "rotateY", "rotateZ")}
               for follower in followers}
    layerCreated = None
    bake = None
    try:
        try:
            if layer:
                name = layerName or ("%s_springBake" % _shortNameF(root))
                if cmds.objExists(name):
                    kind = cmds.nodeType(name)
                    if kind == "animLayer":
                        raise RuntimeError("anim layer 已存在：%s，請先清除" % name)
                    raise RuntimeError(
                        "節點名稱 %s 已被非動畫層節點（%s）佔用，"
                        "請用 layerName= 指定別的名字" % (name, kind))
                layerCreated = cmds.animLayer(
                    name, override=True,
                    attribute=["%s.rotate" % follower for follower in followers])
                if isinstance(layerCreated, (list, tuple)):
                    layerCreated = layerCreated[0]
            data = _simulateRangeF(root, frameStart, frameEnd)
            for follower in followers:
                for frame, rot in data[follower]:
                    for axis, value in zip(("rotateX", "rotateY", "rotateZ"), rot):
                        kwargs = {"at": axis, "t": frame, "v": value}
                        if layerCreated:
                            kwargs["animLayer"] = layerCreated
                        cmds.setKeyframe(follower, **kwargs)
            bake = {
                "layer": layerCreated,
                "start": frameStart,
                "end": frameEnd,
                "frames": frameEnd - frameStart + 1,
                "followers": list(followers),
                "previous": {follower: {axis: [list(k) for k in channels[(follower, axis)]]
                                        for axis in ("rotateX", "rotateY", "rotateZ")}
                             for follower in followers},
                "restore": preBake,
                "bakedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                "version": __version__,
            }
            meta["bake"] = bake
            _writeMetaF(node, meta)
        except Exception:
            # 失敗清理：刪掉本次建立的 anim layer；Base 還原範圍內原 key 與姿態
            meta.pop("bake", None)
            try:
                if node and cmds.objExists(node):
                    _writeMetaF(node, meta)
            except Exception:
                pass
            if layerCreated and cmds.objExists(layerCreated):
                try:
                    if cmds.nodeType(layerCreated) == "animLayer":
                        cmds.delete(layerCreated)
                except Exception:
                    pass
            elif not layer:
                for follower in followers:
                    for axis in ("rotateX", "rotateY", "rotateZ"):
                        plug = "%s.%s" % (follower, axis)
                        if not cmds.objExists(plug):
                            continue
                        try:
                            cmds.cutKey(follower, at=axis,
                                        t=(frameStart, frameEnd))
                        except Exception:
                            pass
                        for keyTime, value in channels[(follower, axis)]:
                            if frameStart - 1e-6 <= keyTime <= frameEnd + 1e-6:
                                try:
                                    cmds.setKeyframe(follower, at=axis,
                                                     t=keyTime, v=value)
                                except Exception:
                                    pass
                for follower, perAxis in preBake.items():
                    if not cmds.objExists(follower):
                        continue
                    try:
                        cmds.setAttr(follower + ".rotate",
                                     float(perAxis["rotateX"]),
                                     float(perAxis["rotateY"]),
                                     float(perAxis["rotateZ"]))
                    except Exception:
                        pass
            raise
        finally:
            state["baking"] = False
            try:
                cmds.currentTime(current)
            except Exception:
                pass
    finally:
        if undoOpened:
            try:
                cmds.undoInfo(closeChunk=True)
            except Exception:
                pass

    state["meta"] = meta
    state["frozen"] = True          # 播放交給烘焙曲線，引擎不疊加
    _resetSimF(root)
    return {"ok": True, "root": root, "start": frameStart, "end": frameEnd,
            "frames": bake["frames"], "layer": layerCreated,
            "followers": len(followers)}


def thClearTentacleSpringBakeF(rootCtrl=None):
    """清掉本工具烤出來的關鍵影格，還原烘焙前的數值（含動畫層）。"""
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else None
    if not meta or not meta.get("bake"):
        return {"ok": True, "root": root, "cleared": False,
                "message": tr('spring.core.message.no_bake_result')}
    bake = meta["bake"]
    removedLayer = None
    layer = bake.get("layer")
    layerMissing = False
    if layer:
        # 烘在 anim layer：layer 被使用者手動刪掉時不可誤切 Base key
        if cmds.objExists(layer) and cmds.nodeType(layer) == "animLayer":
            cmds.delete(layer)
            removedLayer = layer
        else:
            layerMissing = True
    else:
        for follower in bake.get("followers") or []:
            for axis in ("rotateX", "rotateY", "rotateZ"):
                plug = "%s.%s" % (follower, axis)
                if not cmds.objExists(plug):
                    continue
                try:
                    cmds.cutKey(follower, at=axis,
                                t=(bake["start"], bake["end"]))
                except Exception:
                    pass
        # 還原烘焙前的 key（若有）
        for follower, perAxis in (bake.get("previous") or {}).items():
            for axis, keys in perAxis.items():
                for keyTime, value in keys:
                    if bake["start"] - 1e-6 <= keyTime <= bake["end"] + 1e-6:
                        try:
                            cmds.setKeyframe(follower, at=axis, t=keyTime,
                                             v=value)
                        except Exception:
                            pass

    for follower, perAxis in (bake.get("restore") or {}).items():
        if not cmds.objExists(follower):
            continue
        try:
            cmds.setAttr(follower + ".rotate",
                         float(perAxis["rotateX"]), float(perAxis["rotateY"]),
                         float(perAxis["rotateZ"]))
        except Exception:
            pass

    meta.pop("bake", None)
    _writeMetaF(node, meta)
    state = _ensureLiveStateF(root, meta) or S.get(root)
    if state:
        state["meta"] = meta
        state["frozen"] = False
        _resetSimF(root, restorePose=False)
    message = (tr('spring.core.message.anim_layer_missing', p0=layer)
               if layerMissing else "")
    return {"ok": True, "root": root, "cleared": True, "layer": removedLayer,
            "layerMissing": layerMissing, "message": message}


def thRemoveAllTentacleSpringsF(clearBake=True):
    """把場景裡**所有**觸手跟隨安裝都拆掉（給「移除全部」按鈕與批次清理用）。

    逐個呼叫 :func:`thRemoveTentacleSpringF`，一個失敗不影響其他；
    回傳拆了哪些、哪個失敗、以及拆完還剩幾套。
    """
    roots = list(thGetInstalledTentacleSpringRootsF())
    removed, failed = [], []
    for root in roots:
        try:
            result = thRemoveTentacleSpringF(root, clearBake=clearBake)
            removed.append({"root": result.get("root") or root,
                            "attrs": len(result.get("attrs") or []),
                            "clearedBake": bool(result.get("clearedBake"))})
        except Exception as exc:
            failed.append({"root": root, "error": str(exc)})
    remaining = list(thGetInstalledTentacleSpringRootsF())
    return {"ok": not failed, "count": len(removed), "removed": removed,
            "failed": failed, "remaining": remaining}


def thRemoveTentacleSpringF(rootCtrl=None, clearBake=True):
    """把本工具加的東西全部拆掉：屬性、資料節點、scriptJob、計時器、烘焙 key。"""
    root = _resolveInstalledRootF(rootCtrl) or _resolveRootF(rootCtrl)
    node = _dataNodeF(root)
    meta = _readMetaF(node) if node else None
    if not meta:
        _teardownF(root, removeData=True)
        return {"ok": True, "root": root, "removed": False,
                "message": tr('spring.core.message.not_installed')}

    cleared = None
    if clearBake and meta.get("bake"):
        cleared = thClearTentacleSpringBakeF(root)
        meta = _readMetaF(node) or meta

    state = S.get(root)
    if not state:
        state = _stateFromMetaF(root, meta)
        state["meta"] = meta
        S[root] = state
    _teardownF(root, removeData=False)

    _restoreFollowerRotationsF(root, {"meta": meta})

    removedAttrs = []
    for name in reversed(meta.get("createdAttrs") or []):
        try:
            if cmds.attributeQuery(name, n=root, ex=True):
                cmds.deleteAttr("%s.%s" % (root, name))
                removedAttrs.append(name)
        except Exception:
            pass
    if node and cmds.objExists(node):
        cmds.delete(node)
    S.pop(root, None)
    return {"ok": True, "root": root, "removed": True,
            "attrs": removedAttrs, "dataNode": node,
            "clearedBake": bool(cleared and cleared.get("cleared"))}
















