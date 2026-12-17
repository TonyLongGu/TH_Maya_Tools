# -*- coding:utf-8 -*-
r"""
觸手波動（tentacle wave）──可獨立 import 的工具模組（UI 另見 thTentacleWaveUI.py）。

用途
----
在一條 FK 控制器鏈上掛一條「波動表達式」，讓整條鏈像觸手／水草一樣上下起伏：

  * 振幅從根部 0 漸增到尾端（根部不動、尾端擺最大），可調增益
  * 波長（一輪波佔多少場景單位）、速度（每秒幾輪）、相位偏移可調
  * 全部參數集中在**根控制器**的 6 個自訂屬性上，可直接在 Channel Box 上打
    關鍵影格或設驅動鍵

做法
----
每個控制器外面有一層群組（例如 ``joint1_ctrl_grp3``），對「群組的 rotate
或 translate」寫入正弦值。因為群組是 FK 巢狀（上一顆的 ctrl 底下接著下一顆
的 grp1），群組轉一點、下面全部跟著轉 → 累積成平滑彎曲，這才是觸手的形變。

  * ``channel="rotate"``（預設）＝關節彎曲，皮膚不會被拉扯，觸手該用這個
  * ``channel="translate"``＝整段平移，鏈上的關節被推著走，看起來像滑動/剪切，
    只適合少數特殊效果（例如整條平移的漂浮）

兩層波動（螺旋）
----------------
rotate 模式會同時驅動兩個互相垂直的軸，每層用 ``waveAxis``／``wave2Axis``
選要落在哪一軸（0＝垂直、1＝側向、2＝兩軸同相），所以：

  * 只開第 1 層＝單向上下擺（原本的效果）
  * 兩層同頻率、相位差 90°（第 2 層預設就是 90°）＝每節繞著鏈軸畫圓，
    配合沿鏈的相位差就是螺旋／盤繞
  * 兩層同軸＝振幅相加（可做雙倍或拍頻）；波長／速度給不同值＝花式變化

兩層的屬性各自獨立（``wave*`` 與 ``wave2*``），``waveEnable`` 是總開關。
``waveStart``／``waveEnd`` 是 0–1 的權重窗口，指「波動涵蓋鏈的哪一段」，
``waveEnd`` 調小就是「尾部那一段不再自己擺」。translate 模式維持單層。

播放方向：``waveDirection``（enum ``forward:reverse``）把相位的正負號反過來，
波沿鏈跑的方向就相反。**打 key 一律往正的方向加**（0→360），要反向只要切這個
屬性，不必把動畫曲線改成負值。

建立時的主彎曲軸：``axis="x"/"y"/"z"`` 指定「垂直」用哪個群組局部軸（第二軸會
自動補成與鏈垂直的另一個）。控制器不是沿 X 串（例如沿 Y）時**一定要指定**，
否則自動量測會挑到沿鏈的軸＝只會扭轉。

兩種類型的掛法（``mode``）：

  * ``mode="direct"``＝表達式直接驅動群組（或控制器）本身。最少節點，但被驅動
    的那個 rotate／translate 通道從此歸表達式管，不能再手動打關鍵影格
    （``waveEnable`` 可以暫時關掉波動）。
  * ``mode="layer"``＝在每顆控制器**上方**插一個 ``<ctrl>_wave`` 群組，表達式只
    驅動它。控制器完全保留手動調整與打 key 的空間。``createGroup=True`` 就會走
    這條（工具會自己建群組），正式綁定建議用這個。

用法（Maya Script Editor）
--------------------------
    import os
    import sys
    # 本檔在 <repo>\ThRigTools\thRigToolsFiles\，由 __file__ 推回 ThRigTools
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    import thRigToolsFiles.thTentacleWave as tw

    # A) 自己給控制器清單（順序＝根 → 尾），順便自動建群組
    info = tw.thAddTentacleWaveF(
        controls=["joint1_ctrl", "new_ctrl9", "new_ctrl8", ...],
        createGroup=True)

    # B) 直接吃目前選取（先點根、再點下一顆；也可用有序選取）
    tw.thAddTentacleWaveF(controls=tw.thGetSelectedChainF(), createGroup=True)

    # C) 靠命名慣例自動抓鏈（需要 <ctrl>_grp3）
    info = tw.thAddTentacleWaveF("joint1_ctrl")

    # D) 直接指定既有群組（不建新節點）
    info = tw.thAddTentacleWaveF(groups=["joint1_ctrl_grp3", "new_ctrl9_grp3", ...])

    tw.thGetTentacleWaveInfoF("joint1_ctrl")   # 查目前掛了什麼
    tw.thRemoveTentacleWaveF("joint1_ctrl")    # 拆掉，還原成乾淨狀態

  * ``axis``：``"x"``／``"y"``／``"z"``／``"xy"``／``"xz"``／``"yz"``，指群組自己的
    局部軸。不給就自動挑「尾端往世界 Y 擺」的那一個（會先量出鏈沿哪個軸延伸，
    選到跟鏈平行的軸直接報錯，因為那只會扭轉）。``"xy"`` 之類的雙軸＝畫圓。
    translate 模式下 ``"y"``＝沿 Y 平移。
  * ``createGroup``：True 就在每顆控制器上方建 ``<ctrl>_wave``（撞名自動加序號），
    表達式裝在群組上；False 就直接驅動控制器。UI 上的「自動建立群組」勾選框就是
    這個參數。
  * 其餘可覆寫的預設值見 ``thAddTentacleWaveF`` 的參數。

公開介面（`__all__`）
--------------------
  thAddTentacleWaveF(rootCtrl=None, controls=None, groups=None, ...) -> dict
  thRemoveTentacleWaveF(rootCtrl) -> bool                         完全拆除
  thGetTentacleWaveInfoF(rootCtrl) -> dict|None                   查目前設定
  thGetWaveChainF(rootCtrl, grpSuffix="_grp3") -> dict            靠命名慣例抓群組鏈
  thGetSelectedChainF(ordered=True) -> list                       把目前選取變成控制器清單
  thBuildWaveExpressionF(...) -> str                              只產生表達式字串

不做的事
--------
  * 這個模組本身不含 UI；介面在 ``thTentacleWaveUI.py``（獨立視窗＋可併進 ThUiMain
    的 toolbox），shelf 入口是主工具 ``install.py``（「動畫」分頁）。
  * 不刪／不改使用者原本的關鍵影格；拆除後通道回到可手動編輯
  * 不動骨架、不加約束、不改控制器形狀（尾端釘點功能已移除）

reference 與命名空間
--------------------
  * **同一個場景可以掛很多條鏈**：每條鏈在**自己的根控制器**上放一組 wave* 屬性，
    表達式名稱是 ``（命名空間）thTentacleWave_<根控制器>``，互不共用變數。
  * **同名角色 import 兩次**（不同命名空間）沒問題：表達式與 ``_wave`` 群組都留在
    各自的命名空間，拆掉其中一份不會動到另一份。
  * **reference 進來的節點不能掛**：Maya 的 reference 節點唯讀，wave* 屬性加不上。
    工具會擋下來並列出節點；請在原始 rig 檔掛好再 reference，或 import 後再掛。

測試在 ``tests/test_tentacle_wave.py`` 與 ``tests/test_tentacle_wave_ui.py``。
完整說明：docs\tools\thTentacleWave.md、docs\tools\thTentacleWaveUI.md
"""

import json
import math
import time

import maya.cmds as cmds

try:
    from .i18n import tr
except ImportError:  # pragma: no cover - 以頂層模組載入時
    from thRigToolsFiles.i18n import tr

__all__ = [
    "thAddTentacleWaveF",
    "thRemoveTentacleWaveF",
    "thGetTentacleWaveInfoF",
    "thGetWaveChainF",
    "thGetSelectedChainF",
    "thResolveWaveGroupsF",
    "thBuildWaveExpressionF",
    "thRebuildTentacleWaveF",
    "thSetWaveLayersF",
    "thSetWaveTriModeF",
    "thBakeTentacleWaveF",
    "thClearTentacleWaveBakeF",
    "thKeyTentacleWavePhaseF",
    "thGetInstalledTentacleWaveRootsF",
    "thRemoveAllTentacleWavesF",
]

# 根控制器上的自訂屬性。**資料驅動**：層數上限只要改 MAX_LAYERS，
# 第 1..MAX 層的屬性由 LAYER_FIELDS 迴圈產生（第 3 層以後按需建立）。
MAX_LAYERS = 4
MIN_LAYERS = 2

# 每層的欄位：(後綴, 第 1 層預設, 第 2 層以後預設, 最小, 最大, 型別, enum)
# 預設值給 None 代表「自動＝鏈長」。
LAYER_FIELDS = (
    ("Enable",  1.0,  0.0,  0.0,  1.0,    "double", None),
    ("Amp",     8.0,  6.0,  0.0,  90.0,   "double", None),
    ("Length",  None, None, 0.01, 1000.0, "double", None),
    ("Phase",   0.0,  90.0, None, None,   "double", None),
    ("TipGain", 1.0,  1.0,  0.0,  4.0,    "double", None),
    ("Axis",    0,    1,    None, None,   "enum", "vertical:side:both"),
)

# 只屬於第 1 層、但實際是「整條鏈共用」的三個屬性；順序照舊版插在 Phase 之後。
SHARED_FIELDS = (
    # 播放方向預設「反向」(1)：2026-11-13 使用者定案（正向仍可切）
    ("Direction", 1, None, None, "enum", "forward:reverse"),
    ("Start", 0.0, 0.0, 1.0, "double", None),
    ("End", 1.0, 0.0, 1.0, "double", None),
)

# 軟範圍（只影響 Channel Box 的拖拉手感，不夾數值）；Phase 刻意沒有軟範圍。
_SOFT_BY_FIELD = {"Amp": (0.0, 45.0), "Length": (0.1, 50.0), "TipGain": (0.0, 3.0)}


def _layerPrefixF(layer):
    """第 1 層是 ``wave``，其餘是 ``wave2``／``wave3``…（舊名字一個字都不改）。"""
    return "wave" if layer == 1 else "wave%d" % layer


def _layerAttrsF(layer):
    """回傳第 ``layer`` 層的屬性定義，順序與舊版一致。

    第 1 層：Enable／Amp／Length／Phase／Direction／TipGain／Start／End／Axis
    其餘層：Enable／Amp／Length／Phase／TipGain／Axis
    """
    prefix = _layerPrefixF(layer)
    first = layer == 1
    shared = {"wave" + name: ("wave" + name, default, low, high, attrType, enumText)
              for name, default, low, high, attrType, enumText in SHARED_FIELDS}
    out = []
    for suffix, default1, defaultN, low, high, attrType, enumText in LAYER_FIELDS:
        if first and suffix == "TipGain":
            out.append(shared["waveDirection"])
        out.append((prefix + suffix,
                    default1 if first else defaultN,
                    low, high, attrType, enumText))
        if first and suffix == "TipGain":
            out.append(shared["waveStart"])
            out.append(shared["waveEnd"])
    return out


def _attrDefsF(layerCount=MAX_LAYERS):
    """第 1..layerCount 層的完整屬性表（不含軟範圍）。"""
    out = []
    for layer in range(1, max(MIN_LAYERS, min(int(layerCount), MAX_LAYERS)) + 1):
        out.extend(_layerAttrsF(layer))
    return out


# 相容常數：舊版就是這 15 個（層 1＋層 2），既有程式與測試都還在用它。
WAVE_ATTRS = tuple(_attrDefsF(MIN_LAYERS))
# 全表（1..MAX_LAYERS）：刪除與參數白名單用這個，才含 wave3*／wave4*。
WAVE_ATTRS_ALL = tuple(_attrDefsF(MAX_LAYERS))

SOFT_LIMITS = {}
for _layer in range(1, MAX_LAYERS + 1):
    for _suffix, _key in (("Amp", "Amp"), ("Length", "Length"), ("TipGain", "TipGain")):
        SOFT_LIMITS[_layerPrefixF(_layer) + _suffix] = _SOFT_BY_FIELD[_key]
del _layer, _suffix, _key

WAVE_ATTR_NAMES = tuple(attr[0] for attr in WAVE_ATTRS)
ALL_ATTR_NAMES = tuple(attr[0] for attr in WAVE_ATTRS_ALL)
LAYER_COUNT_ATTR = "waveLayerCount"

# ------------------------------------------------------------------ 三軸模式（C3）
# 每層可選「整層 legacy」（沿用 wave*Axis 的 3 選 1）或「三軸各自」：
# tri 層改成 X／Y／Z 各有自己的振幅與相位，三軸同時驅動。
# 這些屬性**按需建立**：只有切到 tri 的層才有（與 wave3*／wave4* 一樣）。
TRI_SUFFIXES = ("AmpX", "AmpY", "AmpZ", "PhaseX", "PhaseY", "PhaseZ")
AXIS_MODE_SUFFIX = "AxisMode"


def _layerTriAttrsF(layer):
    """第 ``layer`` 層的三軸屬性：AmpX／AmpY／AmpZ、PhaseX／PhaseY／PhaseZ。"""
    prefix = _layerPrefixF(layer)
    out = [(prefix + "Amp" + axis, 0.0, 0.0, 90.0, "double", None)
           for axis in "XYZ"]
    out += [(prefix + "Phase" + axis, 0.0, None, None, "double", None)
            for axis in "XYZ"]
    return out


def _axisModeAttrF(layer):
    """第 ``layer`` 層的模式開關：enum 0＝legacy（整層一個軸）、1＝tri（三軸各自）。"""
    return (_layerPrefixF(layer) + AXIS_MODE_SUFFIX, 0, None, None, "enum",
            "legacy:tri")


def _triAttrDefsF(layerCount=MAX_LAYERS):
    out = []
    for layer in range(1, layerCount + 1):
        out.extend(_layerTriAttrsF(layer))
    return out


TRI_ATTR_NAMES = tuple(attr[0] for attr in _triAttrDefsF(MAX_LAYERS))
AXIS_MODE_NAMES = tuple(_axisModeAttrF(layer)[0]
                        for layer in range(1, MAX_LAYERS + 1))
ALL_ATTR_NAMES = (tuple(attr[0] for attr in WAVE_ATTRS_ALL)
                  + TRI_ATTR_NAMES + AXIS_MODE_NAMES)

# 舊版本留下、現在已不用的屬性；重掛或拆除時一起清掉
LEGACY_ATTRS = ("waveTipPin", "waveSpeed", "wave2Speed")

EXPR_PREFIX = "thTentacleWave_"
META_ATTR = "thWaveMeta"

# 版本（UI 標題會顯示；載到舊版時一眼看得出來）
__version__ = "1.4.2"

_AXIS_CHANNELS = {
    "rotate": {"x": ("rotateX",), "y": ("rotateY",), "z": ("rotateZ",),
               "xy": ("rotateX", "rotateY"), "xz": ("rotateX", "rotateZ"),
               "yz": ("rotateY", "rotateZ")},
    "translate": {"x": ("translateX",), "y": ("translateY",), "z": ("translateZ",),
                  "xy": ("translateX", "translateY"), "xz": ("translateX", "translateZ"),
                  "yz": ("translateY", "translateZ")},
}

_CHANNEL_LABEL = {"rotate": "rotate", "translate": "translate"}


# ------------------------------------------------------------------ 小工具


def _shortNameF(node):
    return node.split(":")[-1]


def _leafNameF(node):
    """去掉 DAG 路徑與命名空間後的葉名（顯示用）。"""
    return node.rsplit("|", 1)[-1].split(":")[-1]


def _resolveNodeF(node, strict=True):
    """把短名或路徑解析成唯一參照；同名時明確報錯，不亂挑。"""
    if not node:
        return None
    # 先問「有沒有這顆」：名稱含非法字元時 cmds.ls 會丟 Syntax error，
    # 那不是「歧義」，只是「找不到」，這裡先擋掉才不會洩漏 Maya 的原始錯誤。
    try:
        exists = cmds.objExists(node)
    except (ValueError, RuntimeError):
        exists = False
    if not exists:
        if strict:
            raise ValueError("找不到節點：%s" % node)
        return None
    if ":" in node or "|" in node:
        # 已帶 namespace 或完整路徑：本身就是唯一參照
        matches = cmds.ls(node, long=True) or []
        if len(matches) == 1:
            return matches[0]
        if strict:
            raise ValueError("找不到節點：%s" % node)
        return None
    try:
        matches = cmds.ls(node, long=True) or []
    except ValueError:
        matches = cmds.ls("*|%s" % node, long=True) or []
    if len(matches) == 1:
        return matches[0]
    if len(matches) > 1:
        if strict:
            raise ValueError(
                "名稱重複，無法判斷是哪一個：%s\\n請在 Outliner 選取（或改用完整路徑／namespace）：%s"
                % (node, "、".join(matches[:4])))
        return None
    if strict:
        raise ValueError("找不到節點：%s" % node)
    return None


def _displayNameF(node):
    """唯一時回短名（含 namespace），重複時回完整路徑（表達式也吃）。"""
    if not node:
        return node
    short = node.rsplit("|", 1)[-1]          # 保留 namespace 的葉名
    try:
        matches = cmds.ls(short, long=True) or []
    except ValueError:
        return node
    return short if len(matches) == 1 else node


def _fullNameF(node):
    """補成場景中的完整名字（含命名空間）；找不到就原樣回傳。"""
    if not node:
        return node
    matches = cmds.ls(node) or []
    return matches[0] if matches else node


def _nodeNameF(node):
    """節點名稱（含命名空間、可當新節點名字用）：DAG 路徑的最後一段。"""
    return _fullNameF(node).replace("|", "_")


def _exprNameF(rootCtrl):
    # 含命名空間：同名角色 import 兩次時，兩個命名空間各自一個表達式，不會互相覆蓋。
    # 命名空間要放在名字前面（rig3:thTentacleWave_xxx），不能塞在名字中間。
    full = _fullNameF(rootCtrl).replace("|", "_")
    if ":" in full:
        namespace, name = full.rsplit(":", 1)
        return "%s:%s%s" % (namespace, EXPR_PREFIX, name)
    return EXPR_PREFIX + full


def _findExprF(rootCtrl):
    """找回這個根的表達式：先照命名規則，找不到再用 UUID 掃（layer 模式會改根的路徑）。"""
    if not rootCtrl:
        raise ValueError("需要 rootCtrl（根控制器名稱）")
    name = _exprNameF(rootCtrl)
    meta = _readMetaF(name)
    if meta:
        return name, meta
    target = _uuidF(_resolveNodeF(rootCtrl, strict=False) or rootCtrl)
    if target:
        for node in cmds.ls(type="expression") or []:
            found = _readMetaF(node)
            if found and found.get("rootUuid") == target:
                return node, found
    return name, None


def _asListF(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    return list(value)


def _worldPosF(node):
    return cmds.xform(node, q=True, ws=True, t=True)


def _distanceF(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3)))


def _chainDistancesF(nodes):
    """沿節點世界座標的累積距離（第一節為 0）。"""
    positions = [_worldPosF(node) for node in nodes]
    distances = [0.0]
    for index in range(1, len(positions)):
        distances.append(distances[-1] + _distanceF(positions[index],
                                                    positions[index - 1]))
    return distances


def _uniqueNameF(base):
    """場景中沒有同名節點就原樣回傳，否則加流水號。

    用 ``cmds.ls`` 而不是 ``cmds.objExists``：同名節點分屬兩個父層時
    ``objExists`` 會因歧義出錯，``ls`` 只回清單。
    """
    if not (cmds.ls(base, long=True) or []):
        return base
    index = 1
    while cmds.ls("%s%d" % (base, index), long=True) or []:
        index += 1
    return "%s%d" % (base, index)


def _referencedNodesF(nodes):
    """回傳清單中「來自 reference」的節點（沒被 reference 的回空 list）。"""
    result = []
    for node in nodes:
        try:
            if cmds.referenceQuery(node, isNodeReferenced=True):
                result.append(node)
        except (RuntimeError, ValueError):
            continue
    return result


def _chainAxisF(groups):
    """判斷這條鏈在群組的父空間裡沿哪個局部軸延伸（x／y／z，軸對齊才算）。

    做法：把這個群組與下一顆群組的世界座標轉進父空間，相減取方向；最大分量
    超過 0.9 才認定是軸對齊，否則回 None（歪斜的鏈不給建議）。
    """
    if len(groups) < 2:
        return None
    group = groups[0]
    parents = cmds.listRelatives(group, p=True, fullPath=True)
    if parents and cmds.attributeQuery("worldInverseMatrix", n=parents[0], ex=True):
        inverse = cmds.getAttr(parents[0] + ".worldInverseMatrix")
    else:
        # 根群組在世界層：父空間就是世界，用單位矩陣，不要直接放棄判定
        inverse = [1.0, 0.0, 0.0, 0.0,
                   0.0, 1.0, 0.0, 0.0,
                   0.0, 0.0, 1.0, 0.0,
                   0.0, 0.0, 0.0, 1.0]
    start = cmds.xform(group, q=True, ws=True, t=True)
    end = cmds.xform(groups[1], q=True, ws=True, t=True)

    def _toLocalF(point):
        return [sum(point[r] * inverse[r * 4 + c] for r in range(3)) for c in range(3)]

    localStart = _toLocalF(start)
    localEnd = _toLocalF(end)
    direction = [localEnd[i] - localStart[i] for i in range(3)]
    length = math.sqrt(sum(d * d for d in direction))
    if length < 1e-6:
        return None
    direction = [d / length for d in direction]
    biggest = max(range(3), key=lambda i: abs(direction[i]))
    if abs(direction[biggest]) < 0.9:
        return None
    return "xyz"[biggest]


def _worldAxisOfF(group, axis):
    """群組的某個局部軸在世界座標的方向（用父節點世界矩陣的列）。"""
    parents = cmds.listRelatives(group, p=True, fullPath=True)
    if parents:
        matrix = cmds.getAttr(parents[0] + ".worldMatrix")
    else:
        matrix = [1.0, 0.0, 0.0, 0.0,
                  0.0, 1.0, 0.0, 0.0,
                  0.0, 0.0, 1.0, 0.0,
                  0.0, 0.0, 0.0, 1.0]
    row = "xyz".index(axis)
    vector = [matrix[row * 4], matrix[row * 4 + 1], matrix[row * 4 + 2]]
    length = math.sqrt(sum(v * v for v in vector))
    if length < 1e-6:
        return None
    return [v / length for v in vector]


def _autoAxisF(groups, chainAxis):
    """自動挑「上下起伏」的旋轉軸。

    取鏈的方向 r，繞 A 轉時尾端速度 ≈ A × r；要讓它往世界 Y 擺，A 就取
    ``r × Y``，再找跟這個方向最貼近的局部軸。
    """
    if not chainAxis or len(groups) < 2:
        return "x"
    candidates = [a for a in "xyz" if a != chainAxis]
    start = cmds.xform(groups[0], q=True, ws=True, t=True)
    end = cmds.xform(groups[-1], q=True, ws=True, t=True)
    direction = [end[i] - start[i] for i in range(3)]
    length = math.sqrt(sum(d * d for d in direction))
    if length < 1e-6:
        return candidates[0]
    direction = [d / length for d in direction]
    # A = r × Y
    desired = [direction[1] * 0.0 - direction[2] * 1.0,
               direction[2] * 0.0 - direction[0] * 0.0,
               direction[0] * 1.0 - direction[1] * 0.0]
    best, bestDot = None, -1.0
    for candidate in candidates:
        worldAxis = _worldAxisOfF(groups[0], candidate)
        if not worldAxis:
            continue
        dot = abs(sum(worldAxis[i] * desired[i] for i in range(3)))
        if dot > bestDot:
            best, bestDot = candidate, dot
    return best or candidates[0]


# ------------------------------------------------------------------ 抓鏈


def thGetSelectedChainF(ordered=True):
    """回傳目前選取的 transform／joint（預設依點選順序），可直接丟給 ``controls=``。

    點選順序就是根的順序：先點根控制器、再點下一顆。沒有有序選取時退回一般選取。
    """
    nodes = []
    if ordered:
        nodes = cmds.ls(orderedSelection=True, long=True) or []
    if len(nodes) < 2:
        nodes = cmds.ls(selection=True, long=True) or []
    return [_displayNameF(n) for n in nodes
            if cmds.nodeType(n) in ("transform", "joint")]


def thGetWaveChainF(rootCtrl, grpSuffix="_grp3"):
    """從根控制器沿 FK 層級往下，抓出每一節要驅動的群組。

    走法：控制器 → 子關節（FP joint）→ 往下第一個 transform（下一顆的 grp1）
    → 一路往下找到「有 shape 的 transform」＝下一顆控制器，重複。群組名稱取
    ``<控制器名> + grpSuffix``，找不到就 raise（不猜別人的命名）。

    回傳 dict：root／controls／groups／distances（累積距離）／total。
    """
    if not cmds.objExists(rootCtrl):
        raise ValueError("找不到節點：%s" % rootCtrl)

    rootLong = _resolveNodeF(rootCtrl)
    controls = [_displayNameF(rootLong)]
    current = rootLong
    guard = 0
    while guard < 512:
        guard += 1
        joints = [n for n in (cmds.listRelatives(current, c=True, type="joint",
                                                fullPath=True) or [])]
        if not joints:
            break
        # 下一顆控制器：從 FP joint 往下，第一個帶 shape 的 transform
        found = None
        stack = list(cmds.listRelatives(joints[0], c=True, type="transform",
                                        fullPath=True) or [])
        while stack and not found:
            node = stack.pop(0)
            shapes = [s for s in (cmds.listRelatives(node, s=True, fullPath=True) or [])
                      if cmds.nodeType(s) != "joint"]
            if shapes:
                found = node
                break
            stack.extend(cmds.listRelatives(node, c=True, type="transform",
                                            fullPath=True) or [])
        if not found or _displayNameF(found) in controls:
            break
        parent = (cmds.listRelatives(found, parent=True, fullPath=True) or [None])[0]
        hasGroup = bool(parent and _leafNameF(parent) == _leafNameF(found) + grpSuffix)
        if not (hasGroup or cmds.objExists(found + grpSuffix)
                or cmds.objExists(_nodeNameF(found) + grpSuffix)
                or cmds.objExists(_shortNameF(found) + grpSuffix)):
            break
        controls.append(_displayNameF(found))
        current = found

    groups = []
    for ctrl in controls:
        ctrlLong = _resolveNodeF(ctrl)
        parent = (cmds.listRelatives(ctrlLong, parent=True, fullPath=True) or [None])[0]
        if parent and _leafNameF(parent) == _leafNameF(ctrlLong) + grpSuffix:
            groups.append(_displayNameF(parent))
            continue
        candidates = [ctrlLong + grpSuffix,
                      _nodeNameF(ctrlLong) + grpSuffix,
                      _shortNameF(ctrlLong) + grpSuffix]
        group = next((g for g in candidates if cmds.objExists(g)), None)
        if group is None:
            raise ValueError("找不到 %s 的群組（%s）" % (ctrl, grpSuffix))
        groups.append(_displayNameF(group))

    positions = [_worldPosF(g) for g in groups]
    distances = [0.0]
    for i in range(1, len(positions)):
        distances.append(distances[-1] + _distanceF(positions[i], positions[i - 1]))
    total = distances[-1] if distances else 0.0

    return {"root": rootCtrl, "controls": controls, "groups": groups,
            "distances": distances, "total": total}


# ------------------------------------------------------------------ 表達式


def _wavePlugNamesF(channel, axis, chainAxis=None):
    """回傳這條波動實際會驅動的通道名稱（rotate 兩層會用到兩個軸）。"""
    if channel == "translate":
        return _AXIS_CHANNELS["translate"][axis]
    vert = axis[0]
    candidates = [a for a in "xyz" if a != vert]
    if chainAxis in candidates:
        candidates.remove(chainAxis)
    if not candidates:
        raise ValueError("找不到與鏈垂直的第二個軸，無法做雙層波動")
    return ("rotate" + vert.upper(), "rotate" + candidates[0].upper())


def _drivenPlugsF(channel, axis, chainAxis=None, triLayers=()):
    """這條波動實際會寫哪些通道；有 tri 層時 rotate 三個軸都寫。"""
    if channel == "rotate" and triLayers:
        return ("rotateX", "rotateY", "rotateZ")
    return _wavePlugNamesF(channel, axis, chainAxis)


def _varLineF(name, expr):
    """表達式裡的一行變數宣告；``%-7s`` 是為了與舊版逐字相同（$amp 補 3 個空白）。"""
    return "float %-7s= %s" % (name, expr)


def _resolveLayerCountF(rootCtrl, layerCount=None):
    """這次要用幾層：明確給就照給的，否則讀 ``waveLayerCount``，沒有就是 2 層。"""
    if layerCount is None:
        layerCount = MIN_LAYERS
        if rootCtrl and cmds.objExists(rootCtrl) \
                and cmds.attributeQuery(LAYER_COUNT_ATTR, n=rootCtrl, ex=True):
            layerCount = cmds.getAttr("%s.%s" % (rootCtrl, LAYER_COUNT_ATTR))
    return max(MIN_LAYERS, min(int(round(float(layerCount))), MAX_LAYERS))


def _resolveTriLayersF(rootCtrl, layerCount, triLayers=None):
    """這次哪幾層跑三軸：明確給就照給的，否則讀場景上的 ``wave*AxisMode``。"""
    if triLayers is not None:
        picked = sorted(set(int(n) for n in triLayers))
    else:
        picked = []
        if rootCtrl and cmds.objExists(rootCtrl):
            for layer in range(1, layerCount + 1):
                name = _layerPrefixF(layer) + AXIS_MODE_SUFFIX
                if not cmds.attributeQuery(name, n=rootCtrl, ex=True):
                    continue
                if int(round(float(cmds.getAttr("%s.%s" % (rootCtrl, name))))) == 1:
                    picked.append(layer)
    return [n for n in picked if 1 <= n <= layerCount]


def thBuildWaveExpressionF(rootCtrl, groups, axis=None, channel="rotate",
                           distances=None, chainAxis=None, layerCount=None,
                           triLayers=None):
    """只產生表達式字串（不碰場景）。

    ``distances`` 是各群組沿鏈的累積距離；不給就用世界座標現算。振幅隨
    ``u = 距離 / 全長`` 以 ``waveTipGain`` 次方遞增，所以根部（u=0）永遠不動。

    rotate 模式會同時寫兩個互相垂直的軸：每一層各自用 ``wave*Axis`` 選要落在哪個軸
    （0＝垂直、1＝側向、2＝兩個都吃），所以兩層同長度、相位差 90° 時就是螺旋。
    translate 模式維持單層。

    ``layerCount``：1..MAX_LAYERS 層。**不給就讀 root 上的 ``waveLayerCount``，
    沒有這個屬性時固定 2 層**——2 層產生的字串與舊版逐位元相同（測試釘住這件事）。

    ``triLayers``：要跑「三軸各自」的層（1 起算）。``None``＝讀 root 上的
    ``wave*AxisMode``；那些層改用 ``wave*AmpX/Y/Z``＋``wave*PhaseX/Y/Z``，三個軸同時驅動。
    空集合時輸出的字串與加三軸之前逐位元相同。
    """
    if channel not in _AXIS_CHANNELS:
        raise ValueError("channel 只能是 rotate 或 translate")
    if channel == "translate" and triLayers:
        raise ValueError("三軸（tri）模式只支援 rotate 通道；translate 是單軸的")

    groups = list(groups)
    if not groups:
        raise ValueError("沒有群組可以驅動")

    if distances is None:
        distances = _chainDistancesF(groups)
    total = distances[-1] if distances else 0.0

    root = rootCtrl
    lines = [
        "// thTentacleWave : %d nodes, channel=%s, axis=%s, root=%s"
        % (len(groups), channel, axis or "auto", root),
        "// generated by thRigToolsFiles.thTentacleWave.thAddTentacleWaveF()",
        "// edit the wave* attributes on %s, not this script" % root,
    ]

    if channel == "translate":
        if axis not in _AXIS_CHANNELS["translate"]:
            raise ValueError("axis 只能是 %s"
                             % "/".join(sorted(_AXIS_CHANNELS["translate"])))
        plugs = _AXIS_CHANNELS["translate"][axis]
        lines += [
            "float $amp  = %s.waveAmp;" % root,
            "float $len  = max(%s.waveLength, 0.001);" % root,
            "float $gain = max(%s.waveTipGain, 0.0);" % root,
            "float $ph   = %s.wavePhase * 0.017453292519943295;" % root,
        "float $dir  = (%s.waveDirection == 1) ? -1.0 : 1.0;" % root,
            "float $on   = %s.waveEnable;" % root,
            "float $ws   = min(max(%s.waveStart, 0.0), 1.0);" % root,
            "float $we   = min(max(%s.waveEnd, 0.0), 1.0);" % root,
            "float $fade = 0.12;",
        ]
        for index, group in enumerate(groups):
            distance = distances[index]
            u = (distance / total) if total > 0.0 else 0.0
            lines.append("// %02d u=%.6f d=%.4f" % (index, u, distance))
            lines.append(
                "float $m%02d = min(max((%.6f - $ws) / $fade + 1.0, 0.0), 1.0)"
                " * min(max(($we + $fade - %.6f) / $fade, 0.0), 1.0);"
                % (index, u, u))
            for slot, plug in enumerate(plugs):
                phaseOffset = 1.5707963267948966 if slot else 0.0
                lines.append(
                    "%s.%s = $on * $amp * pow(%.9f, $gain) * "
                    "sin(6.283185307179586 * (%.6f / $len) + $ph * $dir + %.7f)"
                    " * $m%02d;"
                    % (group, plug, u, distance, phaseOffset, index))
        return "\n".join(lines) + "\n"

    if axis is None:
        axis = _autoAxisF(groups, chainAxis)
    vertPlug, sidePlug = _wavePlugNamesF(channel, axis, chainAxis)

    layerCount = _resolveLayerCountF(rootCtrl, layerCount)
    triLayers = _resolveTriLayersF(rootCtrl, layerCount, triLayers)
    if triLayers and channel != "rotate":
        raise ValueError("三軸（tri）模式只支援 rotate 通道；translate 是單軸的")
    lines += [
        "// " + "  ".join("layer %d (%s*)" % (layer, _layerPrefixF(layer))
                          for layer in range(1, layerCount + 1))
        + "  axis: 0=vert 1=side 2=both",
        "// no time term: pose is driven ONLY by wavePhase / wave2Phase",
        # 第 1 層：en → amp → len → gain → dir → ph → ax → mv → ms（舊版就是這個順序）
        _varLineF("$en", "%s.waveEnable;" % root),
        _varLineF("$amp", "%s.waveAmp;" % root),
        _varLineF("$len", "max(%s.waveLength, 0.001);" % root),
        _varLineF("$gain", "max(%s.waveTipGain, 0.0);" % root),
        _varLineF("$dir", "(%s.waveDirection == 1) ? -1.0 : 1.0;" % root),
        _varLineF("$ph", "%s.wavePhase * 0.017453292519943295 * $dir;" % root),
        _varLineF("$ax", "%s.waveAxis;" % root),
        _varLineF("$mv", "($ax != 1.0) ? 1.0 : 0.0;"),
        _varLineF("$ms", "($ax != 0.0) ? 1.0 : 0.0;"),
    ]
    # 第 2 層以後：amp → len → gain → ph → ax → en → mv → ms
    for layer in range(2, layerCount + 1):
        suffix = str(layer)
        prefix = _layerPrefixF(layer)
        lines += [
            _varLineF("$amp" + suffix, "%s.%sAmp;" % (root, prefix)),
            _varLineF("$len" + suffix, "max(%s.%sLength, 0.001);" % (root, prefix)),
            _varLineF("$gain" + suffix, "max(%s.%sTipGain, 0.0);" % (root, prefix)),
            _varLineF("$ph" + suffix,
                      "%s.%sPhase * 0.017453292519943295 * $dir;" % (root, prefix)),
            _varLineF("$ax" + suffix, "%s.%sAxis;" % (root, prefix)),
            _varLineF("$en" + suffix, "$en * %s.%sEnable;" % (root, prefix)),
            _varLineF("$mv" + suffix, "($ax%s != 1.0) ? 1.0 : 0.0;" % suffix),
            _varLineF("$ms" + suffix, "($ax%s != 0.0) ? 1.0 : 0.0;" % suffix),
        ]
    if triLayers:
        lines.append("// tri layers (per-axis amp/phase): "
                     + " ".join(str(n) for n in triLayers))
        for layer in triLayers:
            suffix = "" if layer == 1 else str(layer)
            prefix = _layerPrefixF(layer)
            for axisName in "XYZ":
                lines.append(_varLineF(
                    "$amp%s%s" % (suffix, axisName),
                    "%s.%sAmp%s;" % (root, prefix, axisName)))
                lines.append(_varLineF(
                    "$ph%s%s" % (suffix, axisName),
                    "%s.%sPhase%s * 0.017453292519943295 * $dir;"
                    % (root, prefix, axisName)))
    lines += [
        _varLineF("$ws", "min(max(%s.waveStart, 0.0), 1.0);" % root),
        _varLineF("$we", "min(max(%s.waveEnd, 0.0), 1.0);" % root),
        _varLineF("$fade", "0.12;"),
    ]

    if not triLayers:
        for index, group in enumerate(groups):
            distance = distances[index]
            u = (distance / total) if total > 0.0 else 0.0
            lines.append("// %02d u=%.6f d=%.4f" % (index, u, distance))
            lines.append(
                "float $m%02d = min(max((%.6f - $ws) / $fade + 1.0, 0.0), 1.0)"
                " * min(max(($we + $fade - %.6f) / $fade, 0.0), 1.0);"
                % (index, u, u))
            for plug, maskKey in ((vertPlug, "mv"), (sidePlug, "ms")):
                terms = []
                for layer in range(1, layerCount + 1):
                    suffix = "" if layer == 1 else str(layer)
                    terms.append(
                        ("$en%s * $amp%s * pow(%.9f, $gain%s) * "
                         "sin(6.283185307179586 * (%.6f / $len%s) + $ph%s) * $%s%s")
                        % (suffix, suffix, u, suffix, distance, suffix, suffix,
                           maskKey, suffix))
                lines.append("%s.%s = (%s) * $m%02d;"
                             % (group, plug, " + ".join(terms), index))
        return "\n".join(lines) + "\n"

    # 三軸模式：X／Y／Z 三個通道都寫。tri 層用自己那一軸的振幅／相位，
    # legacy 層照原本的遮罩落在原本那兩個軸上（第三個軸不貢獻）。
    maskByPlug = {vertPlug: "mv", sidePlug: "ms"}
    for index, group in enumerate(groups):
        distance = distances[index]
        u = (distance / total) if total > 0.0 else 0.0
        lines.append("// %02d u=%.6f d=%.4f" % (index, u, distance))
        lines.append(
            "float $m%02d = min(max((%.6f - $ws) / $fade + 1.0, 0.0), 1.0)"
            " * min(max(($we + $fade - %.6f) / $fade, 0.0), 1.0);"
            % (index, u, u))
        for axisName in "XYZ":
            plug = "rotate" + axisName
            terms = []
            for layer in range(1, layerCount + 1):
                suffix = "" if layer == 1 else str(layer)
                if layer in triLayers:
                    terms.append(
                        ("$en%s * $amp%s%s * pow(%.9f, $gain%s) * "
                         "sin(6.283185307179586 * (%.6f / $len%s) + $ph%s%s)")
                        % (suffix, suffix, axisName, u, suffix, distance, suffix,
                           suffix, axisName))
                else:
                    maskKey = maskByPlug.get(plug)
                    if maskKey is None:
                        continue
                    terms.append(
                        ("$en%s * $amp%s * pow(%.9f, $gain%s) * "
                         "sin(6.283185307179586 * (%.6f / $len%s) + $ph%s) * $%s%s")
                        % (suffix, suffix, u, suffix, distance, suffix, suffix,
                           maskKey, suffix))
            if not terms:
                continue
            lines.append("%s.%s = (%s) * $m%02d;"
                         % (group, plug, " + ".join(terms), index))

    return "\n".join(lines) + "\n"


# ------------------------------------------------------------------ 屬性


def _ensureLayerCountAttrF(rootCtrl, layers=None):
    """補上／設定 ``waveLayerCount``，回傳實際層數（2..MAX_LAYERS）。

    舊場景沒有這個屬性：不主動補（讀的時候視為 2 層），只有要調層數或重建時才建立，
    這樣「舊檔開起來的屬性清單」也維持原樣。
    """
    exists = cmds.attributeQuery(LAYER_COUNT_ATTR, n=rootCtrl, ex=True)
    if layers is None:
        return _resolveLayerCountF(rootCtrl)
    layers = max(MIN_LAYERS, min(int(layers), MAX_LAYERS))
    if not exists:
        cmds.addAttr(rootCtrl, ln=LAYER_COUNT_ATTR, at="long", dv=MIN_LAYERS,
                     min=MIN_LAYERS, max=MAX_LAYERS, k=True,
                     nn="%s（2–%d）" % (LAYER_COUNT_ATTR, MAX_LAYERS))
    cmds.setAttr("%s.%s" % (rootCtrl, LAYER_COUNT_ATTR), layers)
    return layers


def _muteExtraLayersF(rootCtrl, layerCount, warnings=None):
    """把多出來的層關掉：``Enable`` 與 ``Amp`` 歸 0。

    降層時沒 key 的層屬性已經被 ``_pruneExtraLayersF`` 刪掉，這裡只剩「有 key、
    整層保留」的層：只動這兩個「讓這層產生動作」的參數（有 key 的不動），
    ``Length``／``Phase``／``TipGain``／``Axis`` 是使用者調好的波形設定，不碰。
    """
    for layer in range(layerCount + 1, MAX_LAYERS + 1):
        prefix = _layerPrefixF(layer)
        for suffix in ("Enable", "Amp"):
            name = prefix + suffix
            if not cmds.attributeQuery(name, n=rootCtrl, ex=True):
                continue
            plug = "%s.%s" % (rootCtrl, name)
            if cmds.keyframe(plug, q=True):
                if warnings is not None:
                    warnings.append(tr('wave.core.warning.attr_keyed_retained',
                                       p0=plug))
                continue
            try:
                cmds.setAttr(plug, 0.0)
            except RuntimeError:
                pass


def _layerAttrNamesF(layer):
    """第 ``layer`` 層會用到的全部屬性名（legacy 六個＋三軸六個＋AxisMode）。

    第 1 層的共用屬性（Direction／Start／End）不在這裡，降層也永遠不會動到第 1 層。
    """
    prefix = _layerPrefixF(layer)
    names = [prefix + suffix for suffix, *_ in LAYER_FIELDS]
    names.append(prefix + AXIS_MODE_SUFFIX)
    names.extend(prefix + suffix for suffix in TRI_SUFFIXES)
    return names


def _pruneExtraLayersF(rootCtrl, layerCount, warnings=None):
    """降層時刪掉用不到的層屬性，讓 Channel Box 不要堆一整排 ``wave3*``／``wave4*``。

    **整層只要有一個 key 就整層保留**：``deleteAttr`` 會連動畫曲線一起刪，
    所以先逐屬性問 ``keyframe``；有 key 的層留著（只是不參與表達式），
    沒 key 的層才刪。回傳 ``{"pruned", "prunedLayers", "keptLayers"}``。
    """
    pruned = []
    prunedLayers = []
    keptLayers = []
    for layer in range(layerCount + 1, MAX_LAYERS + 1):
        names = [name for name in _layerAttrNamesF(layer)
                 if cmds.attributeQuery(name, n=rootCtrl, ex=True)]
        if not names:
            continue
        keyed = [name for name in names
                 if cmds.keyframe("%s.%s" % (rootCtrl, name), q=True)]
        if keyed:
            keptLayers.append(layer)
            if warnings is not None:
                warnings.append(tr('wave.core.warning.layer_keyed_retained',
                                   p0=layer, p1="、".join(keyed)))
            continue
        for name in names:
            cmds.deleteAttr("%s.%s" % (rootCtrl, name))
            pruned.append(name)
        prunedLayers.append(layer)
    return {"pruned": pruned, "prunedLayers": prunedLayers,
            "keptLayers": keptLayers}


def _highestLayerInOverridesF(overrides):
    """overrides 裡用到最高的層數（wave2Amp → 2；wave4Phase → 4）。

    三軸的 ``wave3AmpX``、``wave2AxisMode`` 也算在該層。
    """
    suffixes = tuple(suffix for suffix, *_ in LAYER_FIELDS) + TRI_SUFFIXES \
        + (AXIS_MODE_SUFFIX,)
    high = 1
    for key in overrides or {}:
        for layer in range(MAX_LAYERS, 0, -1):
            prefix = _layerPrefixF(layer)
            if any(key == prefix + suffix for suffix in suffixes):
                high = max(high, layer)
                break
    return high


def _ensureAttrsF(rootCtrl, overrides=None, chainLength=None,
                  deleteOnMismatch=True, warnings=None, layerCount=None,
                  triLayers=()):
    """在根控制器上補齊 wave* 屬性（只補到實際用到的層數）。

    已存在但型別／限制（min／max）跟現在定義不同時，預設會刪掉重建，這樣「原本有上下限
    的 wavePhase」升級後就變成可無限延伸。值會沿用目前的值。

    ``deleteOnMismatch=False``（rebuild 用）：**絕不刪屬性**，形狀不符只記一筆 warning。
    這是「重建不掉 key」的關鍵——`deleteAttr` 會連動畫曲線一起刪。
    ``layerCount``：只確保 1..layerCount 層的屬性（第 3、4 層按需建立）。
    ``triLayers``：這幾層要三軸，順便確保 ``wave*AxisMode`` 與 X／Y／Z 的振幅／相位。
    """
    overrides = overrides or {}
    added = []
    defs = list(_attrDefsF(layerCount if layerCount is not None else MAX_LAYERS))
    for layer in sorted(set(int(n) for n in (triLayers or ()))):
        defs.append(_axisModeAttrF(layer))
        defs.extend(_layerTriAttrsF(layer))
    for name, default, low, high, attrType, enumText in defs:
        exists = cmds.attributeQuery(name, n=rootCtrl, ex=True)
        if exists:
            hasMin = cmds.attributeQuery(name, n=rootCtrl, minExists=True)
            hasMax = cmds.attributeQuery(name, n=rootCtrl, maxExists=True)
            sameType = cmds.getAttr("%s.%s" % (rootCtrl, name), type=True) == attrType
            sameEnum = True
            if enumText:
                currentEnum = (cmds.attributeQuery(name, n=rootCtrl, listEnum=True)
                               or [""])[0]
                sameEnum = currentEnum == enumText
            sameSoft = True
            if name in SOFT_LIMITS:
                sameSoft = (cmds.attributeQuery(name, n=rootCtrl, softMinExists=True)
                            and cmds.attributeQuery(name, n=rootCtrl, softMaxExists=True))
            if (sameType and sameEnum and sameSoft
                    and (low is not None) == hasMin
                    and (high is not None) == hasMax):
                continue
            if not deleteOnMismatch:
                if warnings is not None:
                    warnings.append(tr('wave.core.warning.attr_shape_mismatch',
                                       p0=rootCtrl, p1=name))
                continue
            # 有動畫曲線的屬性不能 deleteAttr（會連 key 一起刪）：寧可保留舊形狀
            try:
                if cmds.keyframe("%s.%s" % (rootCtrl, name), q=True):
                    if warnings is not None:
                        warnings.append(tr('wave.core.warning.attr_keyed_shape_retained',
                                           p0=rootCtrl, p1=name))
                    continue
            except Exception:
                pass
            current = cmds.getAttr("%s.%s" % (rootCtrl, name))
            cmds.deleteAttr("%s.%s" % (rootCtrl, name))
            value = overrides.get(name, current)
        else:
            if name in overrides:
                value = overrides[name]
            elif default is None:
                value = chainLength if chainLength else 8.0
            else:
                value = default
        kwargs = {"ln": name, "at": attrType, "dv": value, "k": True}
        if enumText:
            kwargs["en"] = enumText
        if low is not None:
            kwargs["min"] = low
        if high is not None:
            kwargs["max"] = high
        if name in SOFT_LIMITS:
            kwargs["softMinValue"], kwargs["softMaxValue"] = SOFT_LIMITS[name]
        cmds.addAttr(rootCtrl, **kwargs)
        cmds.setAttr("%s.%s" % (rootCtrl, name), value)
        added.append(name)
    for key, value in overrides.items():
        if key in ALL_ATTR_NAMES and cmds.attributeQuery(key, n=rootCtrl, ex=True):
            cmds.setAttr("%s.%s" % (rootCtrl, key), value)
    return added


def _readMetaF(exprNode):
    if not cmds.objExists(exprNode):
        return None
    if not cmds.attributeQuery(META_ATTR, n=exprNode, ex=True):
        return None
    raw = cmds.getAttr("%s.%s" % (exprNode, META_ATTR))
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return None


def _writeMetaF(exprNode, meta):
    if not cmds.attributeQuery(META_ATTR, n=exprNode, ex=True):
        cmds.addAttr(exprNode, ln=META_ATTR, dt="string")
    cmds.setAttr("%s.%s" % (exprNode, META_ATTR), json.dumps(meta, ensure_ascii=False),
                 type="string")


# ------------------------------------------------------------------ 掛上


def _parseTriF(tri, layerCount):
    """``tri=`` 參數 → 層號清單（1 起算）；"all"＝所有作用的層。"""
    if tri is None:
        return []
    if isinstance(tri, str):
        if tri.strip().lower() != "all":
            raise ValueError("tri 只接受層號、層號清單或 'all'，收到 %r" % tri)
        return list(range(1, layerCount + 1))
    if isinstance(tri, int):
        picked = [tri]
    else:
        picked = [int(n) for n in tri]
    picked = sorted(set(picked))
    bad = [n for n in picked if not 1 <= n <= layerCount]
    if bad:
        raise ValueError("tri 指定了不存在的層：%s（目前 %d 層）"
                         % (bad, layerCount))
    return picked


def _writeExpressionTextF(exprName, text, oldText=None):
    """把 expression 的文字寫成 ``text``；既有節點用 edit，新節點才建立。

    建立／修改失敗時會盡量還原 ``oldText``，避免舊表達式消失後只剩半套場景。
    回傳實際的 expression 節點名稱。
    """
    existed = bool(cmds.objExists(exprName))
    if existed and oldText is None:
        try:
            oldText = cmds.expression(exprName, q=True, s=True) or ""
        except Exception:
            oldText = ""
    try:
        if existed:
            cmds.expression(exprName, e=True, s=text)
        else:
            cmds.expression(n=exprName, s=text, ae=True)
        found = cmds.ls(exprName, type="expression") or []
        if not found:
            raise RuntimeError(
                "表達式沒有建立成功（%s），請檢查節點名稱是否含非法字元" % exprName)
        return found[0]
    except Exception:
        if existed and oldText:
            try:
                cmds.expression(exprName, e=True, s=oldText)
            except Exception:
                pass
        raise


def _cleanupNewInstallF(rootCtrl, preAttrs, createdGroups, exprName=None):
    """新增安裝中途失敗時，把這次建立的屬性／群組／表達式收乾淨。"""
    if exprName and cmds.objExists(exprName):
        try:
            cmds.delete(exprName)
        except Exception:
            pass
    for waveGroup, info in list((createdGroups or {}).items()):
        try:
            if cmds.objExists(waveGroup):
                _unwrapWaveGroupF(waveGroup, info)
        except Exception:
            pass
    if rootCtrl and cmds.objExists(rootCtrl):
        for name in list(ALL_ATTR_NAMES) + list(LEGACY_ATTRS) + [LAYER_COUNT_ATTR]:
            if name in preAttrs:
                continue
            try:
                if cmds.attributeQuery(name, n=rootCtrl, ex=True):
                    cmds.deleteAttr("%s.%s" % (rootCtrl, name))
            except Exception:
                pass


def _snapshotAttrValuesF(rootCtrl):
    """呼叫前快照所有 wave* 屬性的存在與目前值（rollback 用）。"""
    snapshot = {}
    for name in list(ALL_ATTR_NAMES) + list(LEGACY_ATTRS) + [LAYER_COUNT_ATTR]:
        exists = cmds.attributeQuery(name, n=rootCtrl, ex=True)
        value = None
        if exists:
            try:
                value = cmds.getAttr("%s.%s" % (rootCtrl, name))
            except Exception:
                value = None
        snapshot[name] = (exists, value)
    return snapshot


def _restoreAttrValuesF(rootCtrl, snapshot):
    """把屬性值／存在狀態還原到快照；這次新建的屬性刪掉。"""
    if not rootCtrl or not cmds.objExists(rootCtrl) or not snapshot:
        return
    for name, (existed, value) in snapshot.items():
        try:
            plug = "%s.%s" % (rootCtrl, name)
            if existed:
                if value is not None and cmds.attributeQuery(name, n=rootCtrl, ex=True):
                    cmds.setAttr(plug, value)
            elif cmds.attributeQuery(name, n=rootCtrl, ex=True):
                keyed = False
                try:
                    keyed = bool(cmds.keyframe(plug, q=True))
                except Exception:
                    keyed = False
                if not keyed:
                    cmds.deleteAttr(plug)
        except Exception:
            pass


def _restoreCreatedGroupsF(oldCreated, groupSuffix="_wave"):
    """replace 失敗且舊 _wave 群組已拆時，依 meta 把群組接回去（盡量沿用原名）。"""
    restored = {}
    for oldGroup, info in (oldCreated or {}).items():
        info = dict(info or {})
        if cmds.objExists(oldGroup):
            restored[oldGroup] = info
            continue
        ctrl = _byUuidF(info.get("ctrlUuid") or info.get("ctrl"))
        if not ctrl or not cmds.objExists(ctrl):
            continue
        parent = _byUuidF(info.get("parent")) if info.get("parent") else None
        host = parent if parent and cmds.objExists(parent) else None
        try:
            waveGroup, parentRef = _wrapCtrlWithWaveGroupF(ctrl, host, groupSuffix)
        except Exception:
            continue
        oldLeaf = oldGroup.rsplit("|", 1)[-1]
        try:
            if waveGroup.rsplit("|", 1)[-1] != oldLeaf:
                waveGroup = cmds.rename(waveGroup, oldLeaf)
        except Exception:
            pass
        key = oldGroup if cmds.objExists(oldGroup) else waveGroup
        info.update({"ctrl": ctrl, "parent": parentRef})
        restored[key] = info
    return restored


def _zeroStaleDrivenF(oldMeta, driven):
    """replace 後舊 driven 清單裡不再驅動的通道歸零（有 key 或接線的不動）。"""
    if not oldMeta:
        return
    for path in _asListF(oldMeta.get("driven")):
        if path in driven or not cmds.objExists(path):
            continue
        try:
            if cmds.listConnections(path, s=True, d=False):
                continue
            if cmds.keyframe(path, q=True):
                continue
            cmds.setAttr(path, 0.0)
        except Exception:
            pass


def thAddTentacleWaveF(rootCtrl=None, controls=None, groups=None, axis=None,
                       channel="rotate", mode=None, createGroup=False,
                       groupSuffix="_wave", replace=True, checkAxis=True,
                       rebuild=False, layers=None, tri=None, **overrides):
    """在一條 FK 控制器鏈上掛觸手波動表達式。

    ``createGroup=True`` 會在控制器上方插 ``<ctrl>_wave`` 群組（layer 模式）；
    ``createGroup=False`` 直接驅動控制器／``groups``（direct 模式）。已存在安裝且
    ``replace=True`` 時會依這次的 ``createGroup``／``mode`` **切換模式**：direct→layer
    補包群組、layer→direct 拆掉舊群組並回到 ``_grp3``／控制器目標；既有屬性值、
    相位 key、層數、tri 與 groupSuffix／axis 都保留，失敗時回滾。
    """
    controls = _asListF(controls)
    groups = _asListF(groups)

    if rebuild:
        if overrides:
            raise ValueError(
                "rebuild=True 不能同時改參數（那會動到屬性、讓 key 失效）：%s"
                % ", ".join(sorted(overrides)))
        target = rootCtrl or (controls[0] if controls else (groups[0] if groups else None))
        return thRebuildTentacleWaveF(rootCtrl=target, controls=controls or None)

    earlyExprName, earlyMeta = (None, None)
    if rootCtrl:
        try:
            earlyExprName, earlyMeta = _findExprF(rootCtrl)
        except Exception:
            earlyMeta = None

    if not controls and not groups:
        if earlyMeta:
            # 既有安裝：用 meta 的 UUID 找回目前路徑（layer 模式根被搬進 _wave）
            controls = [n for n in (_byUuidF(u) for u in _asListF(earlyMeta.get("controlUuids")))
                        if n and cmds.objExists(n)]
            if not controls:
                controls = [n for n in (_fullNameF(x) for x in _asListF(earlyMeta.get("controls")))
                            if n and cmds.objExists(n)]
            if earlyMeta.get("targetKind") == "group":
                groups = [n for n in (_fullNameF(x) for x in _asListF(earlyMeta.get("groups")))
                          if n and cmds.objExists(n)]
        else:
            if not rootCtrl:
                raise ValueError("至少給 rootCtrl／controls／groups 其中一個")
            chain = thGetWaveChainF(rootCtrl)
            controls, groups = chain["controls"], chain["groups"]

    if earlyMeta and earlyMeta.get("bake"):
        bake = earlyMeta["bake"]
        raise RuntimeError(
            "這條鏈有一份烘焙結果（%s–%s）：請先 thClearTentacleWaveBakeF 清掉，"
            "再重新套用" % (bake.get("start"), bake.get("end")))

    # 先解析成完整路徑：同名場景傳短名（例如 "ctrl0"）一定歧義，
    # 在這裡擋下來並列候選，不要讓後面的 cmds 丟出看不懂的 Maya 錯誤。
    controls = [_resolveNodeF(node) for node in controls]
    groups = [_resolveNodeF(node) for node in groups]
    for node in controls + groups:
        if cmds.nodeType(node) not in ("transform", "joint"):
            raise ValueError("不是 transform／joint：%s" % node)

    referenced = _referencedNodesF(controls + groups)
    if referenced:
        raise ValueError(
            "這些控制器／群組來自 reference，不能掛波動：%s\n"
            "Maya 的 reference 節點是唯讀的，wave* 屬性加不上去。做法："
            "①在原始 rig 檔掛好波動再 reference；②或把角色 import 進場景後再掛；"
            "③真的要在本地場景控制，只能先解除 reference（unreference／import）。"
            % ", ".join(referenced))

    controls = [_displayNameF(n) for n in controls]
    groups = [_displayNameF(n) for n in groups]
    if rootCtrl:
        live = _resolveNodeF(rootCtrl, strict=False)
        if live:
            rootCtrl = _displayNameF(live)
        elif earlyMeta:
            rootCtrl = _displayNameF(_byUuidF(earlyMeta.get("rootUuid")) or rootCtrl)

    if len(controls or groups) < 2:
        raise ValueError("至少要兩節才有波動")

    if mode is None:
        mode = "layer" if (controls and createGroup) else "direct"
    if mode not in ("direct", "layer"):
        raise ValueError("mode 只能是 direct／layer，或留 None 自動判斷")

    unknown = sorted(set(overrides) - set(ALL_ATTR_NAMES))
    if unknown:
        raise ValueError("不認得的參數：%s（可用：%s）" % (
            ", ".join(unknown), ", ".join(WAVE_ATTR_NAMES)))

    chainNodes = controls or groups
    distances = _chainDistancesF(chainNodes)
    chainLength = distances[-1] if distances else 0.0

    if not rootCtrl:
        rootCtrl = controls[0] if controls else groups[0]
    if not cmds.objExists(rootCtrl):
        raise ValueError("找不到節點：%s" % rootCtrl)

    if earlyMeta and earlyMeta.get("channel") in _AXIS_CHANNELS:
        channel = earlyMeta["channel"]

    chainAxis = _chainAxisF(chainNodes)
    if axis is None:
        oldAxis = (earlyMeta or {}).get("axis")
        if oldAxis in _AXIS_CHANNELS[channel]:
            axis = oldAxis
        else:
            axis = _autoAxisF(chainNodes, chainAxis)
    if axis not in _AXIS_CHANNELS[channel]:
        raise ValueError("axis 只能是 %s" % "/".join(sorted(_AXIS_CHANNELS[channel])))
    if checkAxis and chainAxis and chainAxis in axis:
        remaining = sorted(set("xyz") - {chainAxis})
        raise ValueError(
            "axis='%s' 跟鏈的方向平行（沿鏈軸轉＝扭轉，看不出波動）。"
            "這條鏈沿 %s 延伸，改用 axis='%s' 或 '%s'（要繞過檢查給 checkAxis=False）"
            % (axis, chainAxis.upper(), remaining[0], remaining[1]))

    if layers is not None:
        requested = max(MIN_LAYERS, min(int(layers), MAX_LAYERS))
    elif rootCtrl and cmds.attributeQuery(LAYER_COUNT_ATTR, n=rootCtrl, ex=True):
        requested = _resolveLayerCountF(rootCtrl)
    elif earlyMeta and earlyMeta.get("layers"):
        requested = max(MIN_LAYERS, min(int(earlyMeta["layers"]), MAX_LAYERS))
    else:
        requested = MIN_LAYERS
    highest = _highestLayerInOverridesF(overrides)
    if highest > requested:
        raise ValueError(
            "overrides 用到第 %d 層的屬性，但層數是 %d。"
            "先給 layers=%d（或把 %s 調到 %d）再設定這些參數。"
            % (highest, requested, highest, LAYER_COUNT_ATTR, highest))

    if tri is not None:
        triLayers = _parseTriF(tri, requested)
    else:
        triLayers = _resolveTriLayersF(rootCtrl, requested) if rootCtrl else []
        if not triLayers and earlyMeta:
            triLayers = sorted(set(int(n) for n in _asListF(earlyMeta.get("tri"))
                                   if 1 <= int(n) <= requested))
    for key, value in overrides.items():
        if key in AXIS_MODE_NAMES:
            layerNo = AXIS_MODE_NAMES.index(key) + 1
            if int(round(float(value))) == 1:
                triLayers = sorted(set(triLayers) | {layerNo})
            else:
                triLayers = [n for n in triLayers if n != layerNo]
    triLayers = [n for n in triLayers if 1 <= n <= requested]
    if triLayers and channel != "rotate":
        raise ValueError("三軸（tri）模式只支援 rotate 通道；translate 是單軸的")

    rootUuid = _uuidF(_resolveNodeF(rootCtrl, strict=False) or rootCtrl)
    ctrlUuids = [_uuidF(_resolveNodeF(c, strict=False) or c) for c in controls]

    exprName = earlyExprName if earlyMeta else _exprNameF(rootCtrl)
    if cmds.objExists(exprName) and not earlyMeta:
        if not replace:
            raise RuntimeError("已經有波動表達式：%s" % exprName)
        cmds.delete(exprName)
    if earlyMeta and not replace:
        raise RuntimeError("已經有波動表達式：%s" % exprName)
    replacing = bool(earlyMeta)
    oldMode = (earlyMeta or {}).get("mode") or "direct"
    oldCreated = dict((earlyMeta or {}).get("created") or {}) if replacing else {}
    modeSwitch = bool(replacing and oldMode != mode)

    if mode == "direct":
        _targets = list(controls) if (controls and not groups) else list(groups)
        _plugs = _drivenPlugsF(channel, axis, chainAxis, triLayers)
        _conflicts = []
        for _node in _targets:
            for _plug in _plugs:
                _full = "%s.%s" % (_node, _plug)
                try:
                    _hasKey = int(cmds.keyframe(_full, q=True, keyframeCount=True) or 0) > 0
                    _sources = cmds.listConnections(_full, s=True, d=False) or []
                    if replacing and earlyMeta and _full in _asListF(earlyMeta.get("driven")):
                        _sources = []
                    elif replacing and earlyExprName:
                        _sources = [s for s in _sources if s != earlyExprName]
                    _hasConn = bool(_sources)
                except Exception:
                    continue
                if _hasKey or _hasConn:
                    _conflicts.append(_full)
        if _conflicts:
            raise RuntimeError(
                "這些屬性已經有 keyframe 或連線，表達式不能接管（先清掉那些 key 再試）：\n%s"
                % "\n".join(_conflicts[:6]))

    attrSnapshot = _snapshotAttrValuesF(rootCtrl)
    preAttrs = set(name for name, (exists, _v) in attrSnapshot.items() if exists)
    previousLayerAttr = _resolveLayerCountF(rootCtrl)
    oldExprText = ""
    if replacing and cmds.objExists(exprName):
        try:
            oldExprText = cmds.expression(exprName, q=True, s=True) or ""
        except Exception:
            oldExprText = ""

    effectiveSuffix = ((earlyMeta or {}).get("groupSuffix")
                       if replacing and groupSuffix == "_wave" else groupSuffix) or "_wave"
    created = {}
    pendingOldRemovals = []
    oldGroupsUnwrapped = False
    coreDone = False
    try:
        if layers is not None or (requested != MIN_LAYERS
                                   and not cmds.attributeQuery(LAYER_COUNT_ATTR, n=rootCtrl, ex=True)):
            layerCount = _ensureLayerCountAttrF(rootCtrl, requested)
        else:
            layerCount = requested

        added = _ensureAttrsF(rootCtrl, overrides, chainLength=chainLength,
                              deleteOnMismatch=(not replacing),
                              layerCount=layerCount, triLayers=triLayers)
        for layer in range(1, layerCount + 1):
            name = _layerPrefixF(layer) + AXIS_MODE_SUFFIX
            if cmds.attributeQuery(name, n=rootCtrl, ex=True):
                cmds.setAttr("%s.%s" % (rootCtrl, name),
                             1 if layer in triLayers else 0)

        # -- layer：在控制器上方插一層專用群組，控制器保持乾淨
        if mode == "layer":
            if controls:
                existingCreated = oldCreated if (replacing and oldMode == "layer") else {}
                ctrlToGroup = {}
                for waveGroup, info in existingCreated.items():
                    ctrlU = (info or {}).get("ctrlUuid") or (info or {}).get("ctrl")
                    ctrlP = _byUuidF(ctrlU)
                    if ctrlP and cmds.objExists(ctrlP) and cmds.objExists(waveGroup):
                        ctrlToGroup[_uuidF(ctrlP) or ctrlP] = (waveGroup, info)
                for idx, ctrl in enumerate(controls):
                    ctrlUuidNow = (ctrlUuids[idx] if idx < len(ctrlUuids) and ctrlUuids[idx]
                                   else _uuidF(_resolveNodeF(ctrl, strict=False) or ctrl))
                    ctrlPath = _byUuidF(ctrlUuidNow) if ctrlUuidNow else ctrl
                    ctrlPath = _resolveNodeF(ctrlPath, strict=False) or ctrlPath
                    ctrlUuidNow = _uuidF(ctrlPath) or ctrlUuidNow or ctrlPath
                    found = ctrlToGroup.pop(ctrlUuidNow, None)
                    if found:
                        waveGroup, info = found
                        created[waveGroup] = info
                        continue
                    waveGroup, parent = _wrapCtrlWithWaveGroupF(
                        ctrlPath, None, effectiveSuffix)
                    created[waveGroup] = {"ctrl": ctrlPath, "ctrlUuid": ctrlUuidNow,
                                          "parent": parent}
                for _u, (waveGroup, info) in ctrlToGroup.items():
                    if cmds.objExists(waveGroup):
                        pendingOldRemovals.append((waveGroup, info))
            else:
                hosts = []
                for group in groups:
                    kids = [c for c in (cmds.listRelatives(group, c=True, type="transform",
                                                           fullPath=True) or [])
                            if [s for s in (cmds.listRelatives(c, s=True, fullPath=True) or [])
                                if cmds.nodeType(s) != "joint"]]
                    if not kids:
                        raise RuntimeError("無法判斷 %s 底下的控制器，layer 模式不適用" % group)
                    kidPath = _resolveNodeF(kids[0], strict=False) or kids[0]
                    groupPath = _resolveNodeF(group, strict=False) or group
                    hosts.append((_uuidF(kidPath) or kidPath, _uuidF(groupPath) or groupPath))
                for ctrl, host in hosts:
                    ctrlPath = _byUuidF(ctrl)
                    ctrlPath = _resolveNodeF(ctrlPath, strict=False) or ctrlPath
                    ctrlUuid = _uuidF(ctrlPath) or ctrl
                    hostPath = _byUuidF(host) if host else None
                    waveGroup, parent = _wrapCtrlWithWaveGroupF(ctrlPath, hostPath, effectiveSuffix)
                    created[waveGroup] = {"ctrl": ctrlPath, "ctrlUuid": ctrlUuid,
                                          "parent": parent}
            groups = list(created.keys())
            rootCtrl = _displayNameF(_byUuidF(rootUuid) or rootCtrl)
            controls = [n for n in (_displayNameF(_byUuidF(u)) for u in ctrlUuids) if n]
        elif mode == "direct":
            if modeSwitch and oldMode == "layer":
                # 先用無害註解斷開舊表達式（否則刪 _wave 群組會連 expression 一起刪）
                _writeExpressionTextF(exprName, "// switching in progress\n",
                                      oldText=oldExprText if replacing else None)
                oldGroupsUnwrapped = True
                for waveGroup, info in list(oldCreated.items()):
                    if cmds.objExists(waveGroup):
                        try:
                            _unwrapWaveGroupF(waveGroup, info)
                        except Exception:
                            pass
                controls = [n for n in (_displayNameF(_byUuidF(u)) for u in ctrlUuids)
                            if n and cmds.objExists(n)]
                rootCtrl = _displayNameF(_byUuidF(rootUuid) or rootCtrl)
                liveGroups = []
                for group in groups:
                    resolved = _resolveNodeF(group, strict=False)
                    if resolved and cmds.objExists(resolved):
                        liveGroups.append(_displayNameF(resolved))
                groups = liveGroups
            if controls and not groups:
                groups = list(controls)

        if mode == "layer":
            targetKind = "wave"
        elif [_fullNameF(g) for g in groups] == [_fullNameF(c) for c in controls]:
            targetKind = "control"
        else:
            targetKind = "group"

        exprText = thBuildWaveExpressionF(rootCtrl, groups, axis=axis, channel=channel,
                                          distances=distances, chainAxis=chainAxis,
                                          layerCount=layerCount, triLayers=triLayers)
        exprNode = _writeExpressionTextF(exprName, exprText,
                                         oldText=oldExprText if replacing else None)

        plugs = _drivenPlugsF(channel, axis, chainAxis, triLayers)
        driven = []
        for group in groups:
            for plug in plugs:
                driven.append("%s.%s" % (group, plug))

        meta = {
            "root": rootCtrl,
            "rootUuid": _uuidF(_resolveNodeF(rootCtrl, strict=False) or rootCtrl),
            "mode": mode,
            "channel": channel,
            "axis": axis,
            "chainAxis": chainAxis,
            "controls": controls,
            "controlUuids": ctrlUuids,
            "groups": groups,
            "targetKind": targetKind,
            "created": created if mode == "layer" else {},
            "driven": driven,
            "groupSuffix": effectiveSuffix,
            "layers": layerCount,
            "tri": triLayers,
            "toolVersion": __version__,
        }
        _writeMetaF(exprNode, meta)
        coreDone = True

        # ---- 成功後的收尾（失敗時這些都還沒動，rollback 不會弄丟東西） ----
        try:
            if layers is not None and replacing and layerCount < previousLayerAttr:
                _pruneExtraLayersF(rootCtrl, layerCount)
            _muteExtraLayersF(rootCtrl, layerCount)
            for legacy in LEGACY_ATTRS:
                if cmds.attributeQuery(legacy, n=rootCtrl, ex=True):
                    plug = "%s.%s" % (rootCtrl, legacy)
                    if not cmds.keyframe(plug, q=True):
                        cmds.deleteAttr(plug)
            for waveGroup, info in pendingOldRemovals:
                if cmds.objExists(waveGroup):
                    try:
                        _unwrapWaveGroupF(waveGroup, info)
                    except Exception:
                        pass
            _zeroStaleDrivenF(earlyMeta, driven)
        except Exception:
            pass

        return {
            "root": rootCtrl,
            "expression": exprNode,
            "controls": controls,
            "groups": groups,
            "created": list(created.keys()) if mode == "layer" else [],
            "driven": driven,
            "mode": mode,
            "targetKind": targetKind,
            "channel": channel,
            "axis": axis,
            "chainAxis": chainAxis,
            "layers": layerCount,
            "tri": triLayers,
            "added": added,
        }
    finally:
        if not coreDone:
            if replacing:
                # 先把表達式改成無害註解，斷開對本次新群組／舊群組的引用，
                # 否則拆群組會連 expression 一起被 Maya 刪掉
                if cmds.objExists(exprName):
                    try:
                        cmds.expression(exprName, e=True,
                                        s="// thTentacleWave rollback\n")
                    except Exception:
                        pass
                if oldGroupsUnwrapped:
                    try:
                        _restoreCreatedGroupsF(oldCreated, effectiveSuffix)
                    except Exception:
                        pass
                for waveGroup, info in list(created.items()):
                    if waveGroup in oldCreated:
                        continue
                    if cmds.objExists(waveGroup):
                        try:
                            _unwrapWaveGroupF(waveGroup, info)
                        except Exception:
                            pass
                if cmds.objExists(exprName):
                    try:
                        cmds.expression(exprName, e=True, s=oldExprText)
                    except Exception:
                        pass
                    try:
                        _writeMetaF(exprName, earlyMeta)
                    except Exception:
                        pass
                liveRoot = _byUuidF(rootUuid) or rootCtrl
                liveRoot = _resolveNodeF(liveRoot, strict=False) or liveRoot
                _restoreAttrValuesF(liveRoot, attrSnapshot)
            else:
                _cleanupNewInstallF(rootCtrl, preAttrs, created,
                                    exprName if cmds.objExists(exprName) else None)
                liveRoot = _byUuidF(rootUuid) or rootCtrl
                liveRoot = _resolveNodeF(liveRoot, strict=False) or liveRoot
                _restoreAttrValuesF(liveRoot, attrSnapshot)


# ------------------------------------------------------------------ 重建（不掉 key）

def _grp3OfF(ctrl, grpSuffix="_grp3"):
    """控制器對應的鏈群組（``<名稱>_grp3``）；找不到回 None。同名場景只認父層那一顆。"""
    ctrlLong = _resolveNodeF(ctrl, strict=False) or ctrl
    parent = (cmds.listRelatives(ctrlLong, parent=True, fullPath=True) or [None])[0]
    if parent and _leafNameF(parent) == _leafNameF(ctrlLong) + grpSuffix:
        return _displayNameF(parent)
    # layer 模式控制器被包進 <ctrl>_wave，_grp3 是它的祖父
    if parent:
        grand = (cmds.listRelatives(parent, parent=True, fullPath=True) or [None])[0]
        if grand and _leafNameF(grand) == _leafNameF(ctrlLong) + grpSuffix:
            return _displayNameF(grand)
    for name in (_nodeNameF(ctrlLong) + grpSuffix, ctrlLong + grpSuffix):
        if cmds.objExists(name):
            return _displayNameF(name)
    short = _shortNameF(ctrlLong) + grpSuffix
    try:
        if len(cmds.ls(short, long=True) or []) == 1:
            return short
    except ValueError:
        return None
    return None


def _uuidF(node):
    """節點 UUID（改階層或改名後仍能找回同一顆）。"""
    try:
        values = cmds.ls(node, uuid=True) or []
        return values[0] if values else None
    except Exception:
        return None


def _byUuidF(value):
    """UUID → 目前路徑；不是 UUID 或找不到就原樣回傳。"""
    if not value or not isinstance(value, str):
        return value
    try:
        found = cmds.ls(value, long=True) or []
        return found[0] if found else value
    except Exception:
        return value


def thResolveWaveGroupsF(controls, grpSuffix="_grp3"):
    """依控制器清單（任意選取順序）找回每一節對應的 ``<ctrl>_grp3`` 群組。

    找不到任何一節就丟 ValueError；順序與傳入的 controls 一致。
    """
    controls = _asListF(controls)
    if not controls:
        raise ValueError("需要控制器清單")
    groups = []
    for ctrl in controls:
        group = _grp3OfF(ctrl, grpSuffix)
        if group is None:
            raise ValueError("找不到 %s 的群組（%s）" % (ctrl, grpSuffix))
        groups.append(group)
    return groups


def _wrapCtrlWithWaveGroupF(ctrl, host, groupSuffix):
    """在控制器上方插一層 ``<ctrl><groupSuffix>`` 群組，回傳 (群組名, 原父節點 UUID)。

    ``ctrl``／``host`` 都接受**路徑或 UUID**。建群組會改 DAG 路徑，所以呼叫端
    一律傳 UUID，才不會在第二節之後拿到失效的長路徑（同名場景尤其明顯）。
    """
    ctrlPath = _byUuidF(ctrl)
    ctrlPath = _resolveNodeF(ctrlPath, strict=False) or ctrlPath
    if not ctrlPath or not cmds.objExists(ctrlPath):
        raise ValueError("找不到控制器（UUID 或路徑）：%s" % ctrl)
    hostPath = _byUuidF(host) if host else None
    if hostPath and not cmds.objExists(hostPath):
        hostPath = None
    parentLong = [hostPath] if hostPath else (
        cmds.listRelatives(ctrlPath, p=True, fullPath=True) or [None])
    # 名字用「葉名＋後綴」（保留命名空間）：同名 rig 各掛一條時，群組名不會
    # 變成整條路徑接起來的長字串；撞名由 _uniqueNameF 加序號。
    name = _uniqueNameF(ctrlPath.rsplit("|", 1)[-1] + groupSuffix)
    waveGroup = cmds.createNode("transform", n=name)
    if parentLong and parentLong[0]:
        cmds.parent(waveGroup, parentLong[0], relative=True)
    cmds.parent(ctrlPath, waveGroup, relative=True)
    parentRef = _uuidF(parentLong[0]) if parentLong and parentLong[0] else None
    return waveGroup, parentRef


def _unwrapWaveGroupF(waveGroup, info):
    """把控制器接回原本的父節點，群組空了就刪掉。回傳是否真的處理到。"""
    if not cmds.objExists(waveGroup):
        return False
    ctrl = (info or {}).get("ctrlUuid") or (info or {}).get("ctrl")
    ctrlPath = _byUuidF(ctrl) if ctrl else None
    if ctrlPath and cmds.objExists(ctrlPath):
        parent = (info or {}).get("parent")
        parentPath = _byUuidF(parent) if parent else None
        if parentPath and cmds.objExists(parentPath):
            cmds.parent(ctrlPath, parentPath, relative=True)
        elif parentPath:
            fallback = cmds.listRelatives(waveGroup, p=True, fullPath=True) or [None]
            if fallback[0]:
                cmds.parent(ctrlPath, fallback[0], relative=True)
            else:
                cmds.parent(ctrlPath, world=True)
        else:
            # 原本在世界層：要明講 world=True，傳 None 在 Maya 會誤判目標
            cmds.parent(ctrlPath, world=True)
    if cmds.objExists(waveGroup) and not cmds.listRelatives(waveGroup, c=True):
        cmds.delete(waveGroup)
    return True


def thRebuildTentacleWaveF(rootCtrl=None, controls=None):
    """用「現在的鏈」重建表達式：**不動屬性、不掉已打的 key**。

    什麼時候用：觸手／尾巴的控制器加了或減了一節，波跟不上時跑一次。

    動什麼：
      * 刪掉並重建 expression 節點（文字＋``thWaveMeta``）；
      * ``layer`` 模式：新節補插 ``_wave`` 群組、被移掉的節還原原本的父節點。

    不動什麼：
      * ``rootCtrl`` 上的 ``wave*``／``wave2*`` 屬性（名字、型別、上下限、enum）——
        ``_ensureAttrsF`` 以 ``deleteOnMismatch=False`` 呼叫，形狀不符只回 warning；
      * 這些屬性上的動畫曲線（``wavePhase``／``wave2Phase`` 的 key 原封不動）；
      * 沒有被移除的節點的值與連線。

    參數
    ----
    rootCtrl: 參數所在的控制器；不給就用 ``controls[0]``。
    controls: 明確指定「現在的鏈」；不給就從 meta 記的根控制器重走一次 hierarchy，
              所以加長／減節都會自動吃到。

    回傳 dict：root／expression／controls／groups／mode／channel／axis／chainAxis／
    driven／addedAttrs／addedGroups／removedGroups／warnings。
    """
    controls = _asListF(controls)
    if not rootCtrl and controls:
        rootCtrl = controls[0]
    if not rootCtrl:
        raise ValueError("thRebuildTentacleWaveF 需要 rootCtrl（或給 controls 的第一顆）")
    if not cmds.objExists(rootCtrl):
        raise ValueError("找不到節點：%s" % rootCtrl)
    rootCtrl = _fullNameF(rootCtrl)

    exprName, meta = _findExprF(rootCtrl)
    if not cmds.objExists(exprName):
        raise ValueError("%s 上沒有觸手波動表達式（找不到 %s），沒有東西可以重建"
                         % (rootCtrl, exprName))

    if not meta:
        raise ValueError(
            "表達式 %s 沒有 thWaveMeta（可能是手動改過、或是更舊的版本建立的），"
            "重建會猜錯要驅動哪些節點，所以停手。\n"
            "做法：thRemoveTentacleWaveF('%s') 拆掉之後再 thAddTentacleWaveF(...) 重掛；"
            "注意重掛會重建屬性，原本打在 wave* 上的 key 會消失。"
            % (exprName, rootCtrl))

    if meta.get("bake"):
        bake = meta["bake"]
        raise RuntimeError(
            "這條鏈有一份烘焙結果（%s–%s）：請先 thClearTentacleWaveBakeF 清掉，"
            "才能重建（否則烘焙的 key 與 meta 會不一致）"
            % (bake.get("start"), bake.get("end")))

    warnings = []
    channel = meta.get("channel") or "rotate"
    if channel not in _AXIS_CHANNELS:
        warnings.append(tr('wave.core.warning.unknown_channel', p0=channel))
        channel = "rotate"
    axis = meta.get("axis")
    chainAxis = meta.get("chainAxis")
    mode = meta.get("mode") or "direct"
    layerCount = _resolveLayerCountF(rootCtrl)
    # meta 沒有存 groupSuffix：新補的節點只能用預設後綴（既有節點不受影響）
    groupSuffix = meta.get("groupSuffix") or "_wave"
    oldControls = [_fullNameF(n) for n in _asListF(meta.get("controls"))]
    oldGroups = [_fullNameF(n) for n in _asListF(meta.get("groups"))]
    created = dict(meta.get("created") or {})

    # 驅動目標的種類：control＝控制器本身、group＝鏈的 _grp3、wave＝<ctrl>_wave 群組。
    # 舊 meta 沒這個欄位，用「groups 是否等於 controls」反推（不影響讀舊場景）。
    targetKind = meta.get("targetKind")
    if targetKind not in ("control", "group", "wave"):
        if mode == "layer":
            targetKind = "wave"
        elif oldControls and oldGroups \
                and [_fullNameF(n) for n in oldGroups] == oldControls:
            targetKind = "control"
        else:
            targetKind = "group"

    # ---- 1. 現在的鏈 -------------------------------------------------
    chainTargets = {}
    if controls:
        controlsNow = [_fullNameF(n) for n in controls]
    elif oldControls:
        start = oldControls[0]
        if not cmds.objExists(start):
            raise ValueError("原本的根控制器 %s 已經不在場景裡，無法重建" % start)
        try:
            chain = thGetWaveChainF(start)
        except ValueError:
            # 這條鏈沒有 ``_grp3``（例如直接選一排 transform），走不了 hierarchy：
            # 沿用 meta 記的控制器清單，並說清楚「鏈有增減要自己給 controls」。
            controlsNow = [n for n in oldControls if cmds.objExists(n)]
            warnings.append(tr(
                'wave.core.warning.no_grp3_fallback', p0=len(controlsNow)))
        else:
            controlsNow = chain["controls"]
            chainTargets = dict((_fullNameF(c), g)
                                for c, g in zip(chain["controls"], chain["groups"]))
    else:
        controlsNow = []          # groups 模式：沒有控制器清單可走

    referenced = _referencedNodesF(controlsNow or oldGroups)
    if referenced:
        raise ValueError("這些節點來自 reference，不能重建波動（唯讀）：%s"
                         % ", ".join(referenced))

    # 先把身分記成 UUID：下面插群組會改路徑，最後要換回「現在」的路徑寫進 meta
    controlUuidsNow = [_uuidF(_resolveNodeF(c, strict=False) or c) for c in controlsNow]
    rootUuidNow = _uuidF(_resolveNodeF(rootCtrl, strict=False) or rootCtrl)

    # ---- 2. 要驅動的節點（**一律沿用原本的目標種類**） ------------------
    # direct：驅動控制器本身（meta.groups 記的就是控制器，與 controls 一致）
    # layer ：驅動原本的 <ctrl>_wave 群組
    # 不從 thGetWaveChainF 的 groups 反推——那是鏈的 _grp3，不是驅動目標。
    addedGroups, removedGroups = [], []
    pendingRemovals = []
    if mode == "layer" and controlsNow:
        def _ctrlKeyF(node):
            return _uuidF(_resolveNodeF(node, strict=False) or node) or node
        ctrlToGroup = {}
        for waveGroup, info in created.items():
            ctrl = _byUuidF((info or {}).get("ctrlUuid") or (info or {}).get("ctrl"))
            if ctrl and cmds.objExists(ctrl) and cmds.objExists(waveGroup):
                ctrlToGroup[_ctrlKeyF(ctrl)] = waveGroup
        groupsNow = []
        for ctrl in controlsNow:
            # 前面插過群組會改後面幾節的路徑，每次都用 UUID 換回目前路徑
            ctrlPath = _resolveNodeF(ctrl, strict=False) or ctrl
            key = _ctrlKeyF(ctrlPath)
            waveGroup = ctrlToGroup.get(key)
            if waveGroup is None:
                waveGroup, parent = _wrapCtrlWithWaveGroupF(ctrlPath, None, groupSuffix)
                created[waveGroup] = {"ctrl": ctrlPath, "ctrlUuid": key,
                                      "parent": parent}
                ctrlToGroup[key] = waveGroup
                addedGroups.append(waveGroup)
            groupsNow.append(_fullNameF(waveGroup))
        keep = set(_ctrlKeyF(ctrl) for ctrl in controlsNow)
        for waveGroup, info in list(created.items()):
            ctrl = _byUuidF((info or {}).get("ctrlUuid") or (info or {}).get("ctrl") or "")
            if ctrl and cmds.objExists(ctrl) and _ctrlKeyF(ctrl) not in keep \
                    and cmds.objExists(waveGroup):
                # 先不拆：等新表達式與 meta 都成功才移除，失敗才能完整回滾
                pendingRemovals.append((waveGroup, info))
                created.pop(waveGroup, None)
    elif targetKind == "control" and controlsNow:
        # 目標就是控制器本身；名稱優先沿用 meta 記的那串，重建後文字才逐位元相同
        oldByFull = dict((_fullNameF(n), n) for n in oldGroups if cmds.objExists(n))
        groupsNow = [oldByFull.get(_fullNameF(ctrl), ctrl) for ctrl in controlsNow]
    elif targetKind == "group" and controlsNow:
        # 目標是鏈上的 <ctrl>_grp3：沿用 meta 記的字串，新節才去場景找
        oldTargetByCtrl = dict(zip(oldControls, oldGroups))
        groupsNow = []
        for ctrl in controlsNow:
            full = _fullNameF(ctrl)
            target = oldTargetByCtrl.get(full) or chainTargets.get(full)
            if target is None or not cmds.objExists(target):
                target = _grp3OfF(ctrl)
            if target is None:
                raise ValueError(
                    "找不到 %s 的 _grp3 群組，重建會驅動錯節點，所以停手（沒有動任何東西）"
                    % ctrl)
            groupsNow.append(target)
    else:
        groupsNow = [g for g in oldGroups if cmds.objExists(g)]

    if len(groupsNow) < 2:
        raise ValueError("現在的鏈只剩 %d 節，至少要兩節才有波動（沒有動任何東西）"
                         % len(groupsNow))

    # ---- 3. 距離與文字（先在記憶體算好，成功才動場景） ------------------
    chainNodes = controlsNow or groupsNow
    distances = _chainDistancesF(chainNodes)
    total = distances[-1] if distances else 0.0
    chainAxisNow = _chainAxisF(chainNodes)
    if chainAxis and chainAxisNow and chainAxisNow != chainAxis:
        warnings.append(tr('wave.core.warning.axis_direction_changed',
                           p0=chainAxis.upper(), p1=chainAxisNow.upper()))

    # 三軸：以場景上的 wave*AxisMode 為準（使用者可能在 Channel Box 直接改）
    triLayers = _resolveTriLayersF(rootCtrl, layerCount)

    exprText = thBuildWaveExpressionF(rootCtrl, groupsNow, axis=axis, channel=channel,
                                      distances=distances, chainAxis=chainAxis,
                                      layerCount=layerCount, triLayers=triLayers)
    addedAttrs = _ensureAttrsF(rootCtrl, None, chainLength=total,
                               deleteOnMismatch=False, warnings=warnings,
                               layerCount=layerCount, triLayers=triLayers)
    if addedAttrs:
        warnings.append(tr('wave.core.message.added_missing_attrs',
                           p0=", ".join(addedAttrs)))

    # ---- 4. 就地更新表達式（先保留舊字串；失敗一定還原，不再先 delete） ----
    oldExprText = cmds.expression(exprName, q=True, s=True) or ""
    try:
        exprNode = _writeExpressionTextF(exprName, exprText, oldText=oldExprText)

        plugs = _drivenPlugsF(channel, axis, chainAxis, triLayers)
        driven = ["%s.%s" % (group, plug) for group in groupsNow for plug in plugs]

        # 重建後路徑可能又變了（新插的群組）；meta 一律寫現在有效的路徑＋UUID
        controlsNow = [n for n in (_displayNameF(_byUuidF(u)) for u in controlUuidsNow)
                       if n and cmds.objExists(n)] or controlsNow
        rootCtrl = _displayNameF(_byUuidF(rootUuidNow) or rootCtrl)

        newMeta = {
            "root": rootCtrl,
            "rootUuid": _uuidF(_resolveNodeF(rootCtrl, strict=False) or rootCtrl),
            "mode": mode,
            "channel": channel,
            "axis": axis,
            "chainAxis": chainAxis,
            "controls": controlsNow,
            "controlUuids": [_uuidF(_resolveNodeF(c, strict=False) or c) for c in controlsNow],
            "groups": groupsNow,
            "targetKind": targetKind,
            "created": created,
            "driven": driven,
            "groupSuffix": groupSuffix,
            "layers": layerCount,
            "tri": triLayers,
            "toolVersion": __version__,
        }
        _writeMetaF(exprNode, newMeta)
    except Exception:
        # 先把表達式還原成舊字串（斷開新群組的引用，否則拆新群組會刪到 expression），
        # 再拆本次新包的 _wave 群組，最後還原舊 meta
        try:
            if cmds.objExists(exprName):
                cmds.expression(exprName, e=True, s=oldExprText)
        except Exception:
            pass
        for waveGroup in addedGroups:
            info = created.get(waveGroup) or {}
            if cmds.objExists(waveGroup):
                try:
                    _unwrapWaveGroupF(waveGroup, info)
                except Exception:
                    pass
        try:
            if cmds.objExists(exprName):
                _writeMetaF(exprName, meta)
        except Exception:
            pass
        raise

    # 成功後才移除被移出鏈的舊 _wave 群組（新表達式已不再驅動它們）
    for waveGroup, info in pendingRemovals:
        if cmds.objExists(waveGroup):
            try:
                if _unwrapWaveGroupF(waveGroup, info):
                    removedGroups.append(waveGroup)
            except Exception:
                pass

    # 不在新 driven 清單裡的舊通道：歸零，但有 key 或已接線的不動
    for path in [p for p in _asListF(meta.get("driven")) if p not in driven]:
        if not cmds.objExists(path):
            continue
        if cmds.listConnections(path, s=True, d=False):
            continue
        if cmds.keyframe(path, q=True):
            continue
        try:
            cmds.setAttr(path, 0.0)
        except RuntimeError:
            pass

    return {
        "root": rootCtrl,
        "expression": exprNode,
        "controls": controlsNow,
        "groups": groupsNow,
        "targetKind": targetKind,
        "mode": mode,
        "channel": channel,
        "axis": axis,
        "chainAxis": chainAxis,
        "driven": driven,
        "layers": layerCount,
        "tri": triLayers,
        "addedAttrs": addedAttrs,
        "addedGroups": addedGroups,
        "removedGroups": removedGroups,
        "warnings": warnings,
    }


def thSetWaveLayersF(rootCtrl, layers, rebuild=True):
    """改層數但不拆表達式：多開的層補屬性、降掉的層清掉沒用到的屬性。

    **已打的 key 一律保留**：降層時第 3、4 層只要**完全沒有 key**，屬性整層刪掉
    （Channel Box 保持乾淨）；有任何一個屬性打了 key 就整層保留（刪屬性會連動畫
    曲線一起刪），只把 Enable／Amp 歸 0、不參與運算。改完預設自動 rebuild 一次，
    讓表達式文字跟著新的層數走。想自己控制時機就給 ``rebuild=False``——那種情況
    **不刪屬性**（表達式還指著舊層），要清掉就再呼叫一次（預設 rebuild=True）。

    回傳：{"root"／"layers"／"addedAttrs"／"expression"／"pruned"／
    "prunedLayers"／"keptLayers"／"warnings"}（rebuild=False 時 expression 為 None）。
    """
    if not rootCtrl or not cmds.objExists(rootCtrl):
        raise ValueError("找不到節點：%s" % rootCtrl)
    rootCtrl = _fullNameF(rootCtrl)
    _exprName, _meta = _findExprF(rootCtrl)
    if (_meta or {}).get("bake"):
        bake = _meta["bake"]
        raise RuntimeError(
            "這條鏈有一份烘焙結果（%s–%s）：請先 thClearTentacleWaveBakeF 清掉，"
            "才能改層數" % (bake.get("start"), bake.get("end")))
    previous = _resolveLayerCountF(rootCtrl)
    count = _ensureLayerCountAttrF(rootCtrl, layers)
    warnings = []
    pruned = {"pruned": [], "prunedLayers": [], "keptLayers": []}
    # 只在會一起重建表達式時才刪屬性：rebuild=False 的話表達式還指著舊層，
    # 先刪會讓表達式暫時失效。
    if rebuild and count < previous:
        pruned = _pruneExtraLayersF(rootCtrl, count, warnings)
    _muteExtraLayersF(rootCtrl, count, warnings)
    out = {"root": rootCtrl, "layers": count, "expression": None,
           "addedAttrs": [], "warnings": warnings,
           "pruned": pruned["pruned"],
           "prunedLayers": pruned["prunedLayers"],
           "keptLayers": pruned["keptLayers"]}
    if rebuild:
        info = thRebuildTentacleWaveF(rootCtrl)
        out["expression"] = info["expression"]
        out["addedAttrs"] = info["addedAttrs"]
        out["warnings"] = warnings + list(info.get("warnings") or [])
    return out


def _legacyLayerAxisDefaultF(layer):
    """該層 legacy ``wave*Axis`` 的預設值（0 vertical／1 side／2 both）。"""
    for suffix, default1, defaultN, _low, _high, _type, _enum in LAYER_FIELDS:
        if suffix == "Axis":
            return default1 if layer == 1 else defaultN
    return 0


def _legacyLayerAxesF(rootCtrl, layer, meta):
    """legacy 模式這一層實際驅動哪幾個 rotate 軸（X／Y／Z 字母）。"""
    axis = str((meta or {}).get("axis") or "x")
    vert = axis[0].upper() if axis and axis[0] in "xyz" else "X"
    chainAxis = (meta or {}).get("chainAxis")
    candidates = [a for a in "xyz" if a != vert.lower()]
    if chainAxis in candidates and len(candidates) > 1:
        candidates.remove(chainAxis)
    side = candidates[0].upper() if candidates else ("Y" if vert != "Y" else "Z")
    prefix = _layerPrefixF(layer)
    axisAttr = prefix + "Axis"
    if cmds.attributeQuery(axisAttr, n=rootCtrl, ex=True):
        mode = int(round(float(cmds.getAttr("%s.%s" % (rootCtrl, axisAttr)))))
    else:
        mode = _legacyLayerAxisDefaultF(layer)
    if mode == 0:
        return [vert]
    if mode == 1:
        return [side]
    return sorted(set([vert, side]))


def _seedTriAmpsF(rootCtrl, layer):
    """切到三軸時，用 legacy 的實際軸向與振幅／相位補一組三軸值。

    legacy 層的 ``wave*Axis``（0＝垂直、1＝側向、2＝兩者）只驅動對應的
    rotate 軸；這裡依 meta 記錄的彎曲軸與 chainAxis 算出真正的軸，不再無差別
    把所有被驅動軸都補滿。振幅全 0 時才補振幅；三軸相位也全 0 時才把 legacy
    相位遷移到補上的軸，保留原本的相位差與運動方向。

    三軸已經有任何非 0 振幅就完全不動，使用者調過的值不會被蓋掉。
    回傳補了哪些 Amp 屬性名。
    """
    prefix = _layerPrefixF(layer)
    names = [prefix + "Amp" + axis for axis in "XYZ"]
    if not all(cmds.attributeQuery(n, n=rootCtrl, ex=True) for n in names):
        return []
    if any(abs(float(cmds.getAttr("%s.%s" % (rootCtrl, n)))) > 1e-9 for n in names):
        return []
    legacyAmp = prefix + "Amp"
    if not cmds.attributeQuery(legacyAmp, n=rootCtrl, ex=True):
        return []
    amp = float(cmds.getAttr("%s.%s" % (rootCtrl, legacyAmp)))
    if abs(amp) <= 1e-9:
        return []
    _exprName, meta = _findExprF(rootCtrl)
    axes = _legacyLayerAxesF(rootCtrl, layer, meta)

    phaseNames = [prefix + "Phase" + axis for axis in "XYZ"]
    seedPhase = (all(cmds.attributeQuery(n, n=rootCtrl, ex=True) for n in phaseNames)
                 and all(abs(float(cmds.getAttr("%s.%s" % (rootCtrl, n)))) <= 1e-9
                         for n in phaseNames))
    legacyPhase = 0.0
    legacyPhaseAttr = prefix + "Phase"
    if seedPhase and cmds.attributeQuery(legacyPhaseAttr, n=rootCtrl, ex=True):
        legacyPhase = float(cmds.getAttr("%s.%s" % (rootCtrl, legacyPhaseAttr)))

    seeded = []
    for axis in axes:
        name = prefix + "Amp" + axis
        cmds.setAttr("%s.%s" % (rootCtrl, name), amp)
        seeded.append(name)
        if seedPhase:
            phaseName = prefix + "Phase" + axis
            cmds.setAttr("%s.%s" % (rootCtrl, phaseName), legacyPhase)
    return seeded


def thSetWaveTriModeF(rootCtrl, layer, enabled=True, rebuild=True):
    """把第 ``layer`` 層切成「三軸各自」（每軸自己的振幅／相位）或切回整層模式。

    **就地改，不拆波動、不掉 key**：只補該層需要的 ``wave*AxisMode`` 與
    ``wave*AmpX/Y/Z``、``wave*PhaseX/Y/Z``（切回 legacy 也不刪），再重建表達式。
    改完預設自動 rebuild；要自己控制時機給 ``rebuild=False``（記得之後手動 rebuild，
    否則表達式還是舊的）。

    切成三軸時若三軸振幅都還是 0，會先用 legacy 的振幅補上 legacy 軸向那幾軸
    （見 :func:`_seedTriAmpsF`），否則切過去畫面不會動。

    回傳：{"root"／"layer"／"enabled"／"addedAttrs"／"seededAmps"／"expression"／"tri"／"warnings"}。
    """
    if not rootCtrl or not cmds.objExists(rootCtrl):
        raise ValueError("找不到節點：%s" % rootCtrl)
    rootCtrl = _fullNameF(rootCtrl)
    try:
        layer = int(layer)
    except (TypeError, ValueError):
        raise ValueError("layer 要是 1..%d 的整數，收到 %r" % (MAX_LAYERS, layer))
    if not 1 <= layer <= MAX_LAYERS:
        raise ValueError("layer 只支援 1..%d，收到 %d" % (MAX_LAYERS, layer))
    count = _resolveLayerCountF(rootCtrl)
    if layer > count:
        raise ValueError("第 %d 層現在沒有作用（層數 %d）；先 thSetWaveLayersF(%r, %d)"
                         % (layer, count, rootCtrl, layer))

    _exprName, meta = _findExprF(rootCtrl)
    if meta and meta.get("bake"):
        bake = meta["bake"]
        raise RuntimeError(
            "這條鏈有一份烘焙結果（%s–%s）：請先 thClearTentacleWaveBakeF 清掉，"
            "才能切換軸模式" % (bake.get("start"), bake.get("end")))
    channel = (meta or {}).get("channel") or "rotate"
    if enabled and channel == "translate":
        raise ValueError("三軸（tri）模式只支援 rotate 通道；translate 是單軸的")

    prefix = _layerPrefixF(layer)
    modeName = prefix + AXIS_MODE_SUFFIX
    # 先快照這層的三軸／模式屬性：任何一步失敗就還原，不留半套
    snapshot = {}
    for name in [modeName] + [prefix + s for s in TRI_SUFFIXES]:
        exists = cmds.attributeQuery(name, n=rootCtrl, ex=True)
        snapshot[name] = (exists,
                          cmds.getAttr("%s.%s" % (rootCtrl, name)) if exists else None)
    warnings = []
    try:
        triLayers = [layer] if enabled else []
        addedAttrs = _ensureAttrsF(rootCtrl, None, deleteOnMismatch=False,
                                   warnings=warnings, layerCount=count,
                                   triLayers=triLayers)
        if enabled or cmds.attributeQuery(modeName, n=rootCtrl, ex=True):
            cmds.setAttr("%s.%s" % (rootCtrl, modeName), 1 if enabled else 0)
        seeded = _seedTriAmpsF(rootCtrl, layer) if enabled else []
        out = {"root": rootCtrl, "layer": layer, "enabled": bool(enabled),
               "tri": _resolveTriLayersF(rootCtrl, count), "seededAmps": seeded,
               "addedAttrs": addedAttrs, "expression": None, "warnings": warnings}
        if rebuild:
            info = thRebuildTentacleWaveF(rootCtrl)
            out["expression"] = info["expression"]
            out["tri"] = info["tri"]
            out["addedAttrs"] = addedAttrs + list(info.get("addedAttrs") or [])
            out["warnings"] = warnings + list(info.get("warnings") or [])
        return out
    except Exception:
        for name, (exists, value) in snapshot.items():
            try:
                if exists:
                    if not rebuild and name not in tuple(prefix + s for s in TRI_SUFFIXES) \
                            and name != modeName:
                        continue
                    if cmds.attributeQuery(name, n=rootCtrl, ex=True):
                        cmds.setAttr("%s.%s" % (rootCtrl, name), value)
                elif cmds.attributeQuery(name, n=rootCtrl, ex=True):
                    keyed = False
                    try:
                        keyed = bool(cmds.keyframe("%s.%s" % (rootCtrl, name), q=True))
                    except Exception:
                        keyed = False
                    if not keyed:
                        cmds.deleteAttr("%s.%s" % (rootCtrl, name))
            except Exception:
                pass
        raise


# ------------------------------------------------------------------ 查詢／拆除


# ------------------------------------------------------------------ 烘焙

def _bakeTargetsF(meta):
    """烘焙要寫 key 的節點：表達式實際驅動的節點（layer 模式＝``_wave`` 群組）。"""
    targets = []
    for name in (meta.get("created") or {}):
        path = _resolveNodeF(name, strict=False) or name
        if cmds.objExists(path):
            targets.append(path)
    if targets:
        return targets
    for name in _asListF(meta.get("groups")):
        path = _resolveNodeF(name, strict=False) or name
        if cmds.objExists(path) and path not in targets:
            targets.append(path)
    if targets:
        return targets
    for uuid in _asListF(meta.get("controlUuids")):
        path = _byUuidF(uuid)
        if path and cmds.objExists(path):
            targets.append(path)
    return targets


def _channelKeyTimesF(node, axis):
    """``node.axis`` 上現有的 key 時間（量不到回空 list）。"""
    try:
        times = cmds.keyframe(node, at=axis, q=True, timeChange=True) or []
    except Exception:
        return []
    return [float(t) for t in times]


def _phaseAttrNamesF(rootCtrl, layers):
    """第 1..N 層實際存在的相位屬性（三軸層抓 X／Y／Z，legacy 抓 Phase）。"""
    out = []
    for layer in range(1, int(layers) + 1):
        prefix = _layerPrefixF(layer)
        modeAttr = prefix + AXIS_MODE_SUFFIX
        tri = (cmds.attributeQuery(modeAttr, n=rootCtrl, ex=True)
               and int(round(float(cmds.getAttr("%s.%s" % (rootCtrl, modeAttr))))) == 1)
        names = ([prefix + "Phase" + axis for axis in "XYZ"] if tri
                 else [prefix + "Phase"])
        for name in names:
            if cmds.attributeQuery(name, n=rootCtrl, ex=True):
                out.append(name)
    return out


def thKeyTentacleWavePhaseF(rootCtrl=None, start=None, end=None, turns=1.0,
                            degreesPerFrame=None):
    """在 ``start``–``end`` 之間替每一層的相位打兩個 key（從現在的值往前轉）。

    為什麼需要這支：波動的動作**只**來自相位（表達式沒有時間項），沒有相位 key
    就等於一張靜止的姿勢——烘焙會被「靜止」擋下，看起來像按了沒反應
    （2026-11-14 使用者回報）。先打相位動畫再烘焙，才有東西可以烤。

    速度兩種給法（``degreesPerFrame`` 優先）：
      * ``degreesPerFrame=15``：照「度／格」算，總角度＝速度 ×（結束格－起始格）。
        UI 的「預覽速度」就是這個值，所以預覽看到多快、烘出來就多快。
      * ``turns=1.0``（預設）：固定走幾圈（1 圈＝360°），跟範圍長短無關。

    每一層從**自己現在的值**開始（層與層之間的相位差不會被抹掉）；三軸層的
    X／Y／Z 各自打。
    """
    exprName, meta = _findExprF(rootCtrl)
    if not meta:
        raise RuntimeError("這條鏈還沒掛波動：%s" % rootCtrl)
    root = _byUuidF(meta.get("rootUuid")) or meta.get("root") or rootCtrl
    frameStart = int(start if start is not None
                     else cmds.playbackOptions(q=True, min=True))
    frameEnd = int(end if end is not None
                   else cmds.playbackOptions(q=True, max=True))
    if frameEnd <= frameStart:
        raise ValueError("影格範圍不對：%s → %s（相位動畫至少要兩格）"
                         % (frameStart, frameEnd))
    if degreesPerFrame is not None:
        swing = float(degreesPerFrame) * float(frameEnd - frameStart)
    else:
        swing = 360.0 * float(turns)
    if abs(swing) < 1e-9:
        raise ValueError("速度是 0，相位不會動（degreesPerFrame 或 turns 要給非 0）")
    layerCount = int(round(float(cmds.getAttr("%s.%s" % (root, LAYER_COUNT_ATTR))
                                 if cmds.attributeQuery(LAYER_COUNT_ATTR, n=root, ex=True)
                                 else MIN_LAYERS)))
    attrs = _phaseAttrNamesF(root, layerCount)
    if not attrs:
        raise RuntimeError("找不到可打 key 的相位屬性：%s" % root)
    current = cmds.currentTime(q=True)
    keyed = []
    try:
        for name in attrs:
            plug = "%s.%s" % (root, name)
            base = float(cmds.getAttr(plug))
            cmds.setKeyframe(root, at=name, t=frameStart, v=base)
            cmds.setKeyframe(root, at=name, t=frameEnd, v=base + swing)
            keyed.append(name)
    finally:
        cmds.currentTime(current, update=False)
    return {"ok": True, "root": _displayNameF(root), "start": frameStart,
            "end": frameEnd, "attrs": keyed, "turns": float(turns),
            "swing": swing, "degreesPerFrame": degreesPerFrame,
            "frames": frameEnd - frameStart}


def thBakeTentacleWaveF(rootCtrl=None, start=None, end=None, layer=False,
                        overwrite=False, layerName=None):
    """把波動的結果烘成 rotate 關鍵影格，並暫停表達式（純 key 動畫）。

    參數
    ----
    start／end: 影格範圍，省略時用播放範圍。
    layer: True 會把 key 寫進新的 anim layer（``<root>_waveBake``），
           Base 層的既有動畫不受影響；清除時整層刪掉。
    overwrite: Base 層在範圍內已有 key 時預設**拒絕**；True 會先記錄舊 key，
           清除時一併還原。

    為什麼要暫停表達式：表達式每個評估週期都會**直接覆寫**驅動通道
    （``group.rotate = ...``），所以只打 key 是看不到結果的。烘焙時把表達式
    改成一行註解（meta 留在同一顆節點上），清除烘焙再用存下來的原文還原。

    回傳：``{"ok", "start", "end", "frames", "layer", "targets", "expression"}``；
    失敗回 ``{"ok": False, "reason", "message"}``。
    """
    if rootCtrl is None:
        raise ValueError("thBakeTentacleWaveF 需要 rootCtrl")
    exprName, meta = _findExprF(rootCtrl)
    if not meta:
        raise RuntimeError("這條鏈還沒掛波動：%s" % rootCtrl)
    root = _byUuidF(meta.get("rootUuid")) or meta.get("root") or rootCtrl
    if meta.get("bake"):
        return {"ok": False, "reason": "bake_exists",
                "message": tr('wave.core.message.bake_exists'),
                "bake": dict(meta["bake"])}
    frameStart = int(start if start is not None
                     else cmds.playbackOptions(q=True, min=True))
    frameEnd = int(end if end is not None
                   else cmds.playbackOptions(q=True, max=True))
    if frameEnd < frameStart:
        raise ValueError("影格範圍不對：%s → %s" % (frameStart, frameEnd))

    targets = _bakeTargetsF(meta)
    if not targets:
        return {"ok": False, "reason": "no_targets",
                "message": tr('wave.core.message.no_bake_targets')}

    channels, conflicts = {}, {}
    for target in targets:
        for axis in ("rotateX", "rotateY", "rotateZ"):
            times = _channelKeyTimesF(target, axis)
            channels[(target, axis)] = [(t, cmds.getAttr("%s.%s" % (target, axis), t=t))
                                        for t in times]
            hits = [t for t in times if frameStart - 1e-6 <= t <= frameEnd + 1e-6]
            if hits:
                conflicts.setdefault(_shortNameF(target), {})[axis] = len(hits)
    if conflicts and not layer and not overwrite:
        return {"ok": False, "reason": "existing_keys",
                "message": tr('wave.core.message.existing_keys_conflict',
                               p0=frameStart, p1=frameEnd,
                               p2=", ".join(sorted(conflicts))),
                "conflicts": sorted(conflicts)}

    current = cmds.currentTime(q=True)
    restore = {}
    for target in targets:
        restore[target] = {
            "rotateX": float(cmds.getAttr(target + ".rotateX")),
            "rotateY": float(cmds.getAttr(target + ".rotateY")),
            "rotateZ": float(cmds.getAttr(target + ".rotateZ")),
        }

    samples = {}
    static = True
    firstPose = {}
    try:
        for frame in range(frameStart, frameEnd + 1):
            cmds.currentTime(frame, update=False)
            # 表達式要在每格重算：時間軸換了不算 dirty，不 dgdirty 會每格讀到同一個值
            cmds.dgdirty(a=True)
            for target in targets:
                pose = (float(cmds.getAttr(target + ".rotateX")),
                        float(cmds.getAttr(target + ".rotateY")),
                        float(cmds.getAttr(target + ".rotateZ")))
                samples.setdefault(target, []).append((frame, pose))
                if target not in firstPose:
                    firstPose[target] = pose
                elif static and pose != firstPose[target]:
                    static = False
    finally:
        cmds.currentTime(current, update=False)

    if static:
        return {"ok": False, "reason": "static",
                "message": tr('wave.core.message.static_no_bake',
                               p0=frameStart, p1=frameEnd)}

    layerCreated = None
    exprText = cmds.expression(exprName, q=True, s=True) or ""
    undoOpened = False
    try:
        cmds.undoInfo(openChunk=True, chunkName="TentacleWaveBake")
        undoOpened = True
    except Exception:
        undoOpened = False
    meta2 = dict(meta)
    try:
        try:
            if layer:
                name = layerName or ("%s_waveBake" % _leafNameF(root))
                if cmds.objExists(name):
                    kind = cmds.nodeType(name)
                    if kind == "animLayer":
                        raise RuntimeError("anim layer 已存在：%s，請先清除" % name)
                    raise RuntimeError(
                        "節點名稱 %s 已被非動畫層節點（%s）佔用，"
                        "請用 layerName= 指定別的名字" % (name, kind))
                layerCreated = cmds.animLayer(
                    name, override=True,
                    attribute=["%s.rotate" % target for target in targets])
                if isinstance(layerCreated, (list, tuple)):
                    layerCreated = layerCreated[0]
            for target, frames in samples.items():
                for frame, pose in frames:
                    for axis, value in zip(("rotateX", "rotateY", "rotateZ"), pose):
                        kwargs = {"at": axis, "t": frame, "v": value}
                        if layerCreated:
                            kwargs["animLayer"] = layerCreated
                        cmds.setKeyframe(target, **kwargs)
            # 表達式改成一行註解＝暫停（節點留著，meta 才不會一起消失）
            cmds.expression(exprName, e=True,
                            s="// paused by thBakeTentacleWaveF"
                              " (thClearTentacleWaveBakeF restores it)\n")
            meta2["bake"] = {
                "layer": layerCreated,
                "start": frameStart,
                "end": frameEnd,
                "frames": frameEnd - frameStart + 1,
                "targets": list(targets),
                "previous": {target: {axis: [list(pair) for pair in values]
                                     for axis, values in per.items()}
                             for target, per in
                             ((t, {a: channels[(t, a)]
                                   for a in ("rotateX", "rotateY", "rotateZ")})
                              for t in targets)},
                "restore": restore,
                "expression": exprText,
                "bakedAt": time.strftime("%Y-%m-%d %H:%M:%S"),
                "version": __version__,
            }
            _writeMetaF(exprName, meta2)
        except Exception:
            # 失敗清理：還原表達式與 meta、刪掉本次 anim layer，Base 則清掉
            # 本次寫入範圍的 key 並還原原本的 key／姿態
            try:
                if cmds.objExists(exprName):
                    cmds.expression(exprName, e=True, s=exprText)
                    _writeMetaF(exprName, meta)
            except Exception:
                pass
            if layerCreated and cmds.objExists(layerCreated):
                try:
                    if cmds.nodeType(layerCreated) == "animLayer":
                        cmds.delete(layerCreated)
                except Exception:
                    pass
            elif not layer:
                for target in targets:
                    for axis in ("rotateX", "rotateY", "rotateZ"):
                        if not cmds.objExists("%s.%s" % (target, axis)):
                            continue
                        try:
                            cmds.cutKey(target, at=axis,
                                        t=(frameStart, frameEnd))
                        except Exception:
                            pass
                        for keyTime, value in channels[(target, axis)]:
                            if frameStart - 1e-6 <= keyTime <= frameEnd + 1e-6:
                                try:
                                    cmds.setKeyframe(target, at=axis,
                                                     t=keyTime, v=value)
                                except Exception:
                                    pass
                for target, perAxis in restore.items():
                    if not cmds.objExists(target):
                        continue
                    try:
                        cmds.setAttr(target + ".rotate",
                                     float(perAxis["rotateX"]),
                                     float(perAxis["rotateY"]),
                                     float(perAxis["rotateZ"]))
                    except Exception:
                        pass
            raise
    finally:
        if undoOpened:
            try:
                cmds.undoInfo(closeChunk=True)
            except Exception:
                pass
    return {"ok": True, "root": _displayNameF(root), "start": frameStart,
            "end": frameEnd, "frames": frameEnd - frameStart + 1,
            "layer": layerCreated, "targets": len(targets),
            "expression": exprName}


def thClearTentacleWaveBakeF(rootCtrl=None):
    """清掉本工具烤出來的關鍵影格，還原烘焙前的數值與表達式。"""
    exprName, meta = _findExprF(rootCtrl)
    if not meta or not meta.get("bake"):
        return {"ok": True, "cleared": False,
                "message": tr('wave.core.message.no_bake_result')}
    bake = meta["bake"]
    removedLayer = None
    layer = bake.get("layer")
    layerMissing = False
    if layer:
        # 烘在 anim layer：layer 被手動刪除時不可誤砍 Base key
        if cmds.objExists(layer) and cmds.nodeType(layer) == "animLayer":
            cmds.delete(layer)
            removedLayer = layer
        else:
            layerMissing = True
    else:
        for target in bake.get("targets") or []:
            if not cmds.objExists(target):
                continue
            for axis in ("rotateX", "rotateY", "rotateZ"):
                try:
                    cmds.cutKey(target, at=axis, t=(bake["start"], bake["end"]))
                except Exception:
                    pass
        for target, perAxis in (bake.get("previous") or {}).items():
            for axis, keys in perAxis.items():
                for keyTime, value in keys:
                    if bake["start"] - 1e-6 <= keyTime <= bake["end"] + 1e-6:
                        try:
                            cmds.setKeyframe(target, at=axis, t=keyTime, v=value)
                        except Exception:
                            pass

    for target, perAxis in (bake.get("restore") or {}).items():
        if not cmds.objExists(target):
            continue
        try:
            cmds.setAttr(target + ".rotate",
                         float(perAxis["rotateX"]), float(perAxis["rotateY"]),
                         float(perAxis["rotateZ"]))
        except Exception:
            pass

    meta = dict(meta)
    meta.pop("bake", None)
    _writeMetaF(exprName, meta)
    text = bake.get("expression")
    if text and cmds.objExists(exprName):
        cmds.expression(exprName, e=True, s=text)
    message = (tr('wave.core.message.anim_layer_missing', p0=layer)
               if layerMissing else "")
    return {"ok": True, "cleared": True, "layer": removedLayer,
            "layerMissing": layerMissing, "message": message,
            "expression": exprName}


def thGetTentacleWaveInfoF(rootCtrl):
    """回傳目前掛在該根控制器上的波動設定；沒掛就回 None。

    節點改過名、或 layer 模式把根搬進 ``_wave`` 群組之後也找得回來
    （表達式用 ``rootUuid``、控制器用 ``controlUuids`` 對身分）；回傳的
    ``root``／``controls`` 一律是**現在有效**的路徑，UI 直接拿去選取與寫屬性。
    """
    exprName, meta = _findExprF(rootCtrl)
    if not meta:
        return None
    info = dict(meta)
    rootNow = _byUuidF(meta.get("rootUuid")) or meta.get("root") or rootCtrl
    if rootNow and cmds.objExists(rootNow):
        info["root"] = _displayNameF(rootNow)
    controlUuids = [u for u in _asListF(meta.get("controlUuids")) if u]
    if controlUuids:
        controls = [n for n in (_displayNameF(_byUuidF(u)) for u in controlUuids)
                    if n and cmds.objExists(n)]
        if controls:
            info["controls"] = controls
    info["expression"] = exprName
    return info


def thRemoveTentacleWaveF(rootCtrl, clearBake=False):
    """拆掉波動：刪表達式、還原階層、刪建立出來的群組與 ``wave*`` 屬性。

    ``direct`` 與 ``layer`` 兩種模式結果一致：表達式、自動建立的群組、
    ``wave*`` 屬性全部不留。節點身分用 UUID 追，所以傳舊路徑（layer 模式會改
    路徑）、或節點改過名都拆得掉。

    有一份烘焙結果時預設**擋下來**（烘焙的 key 寫在 ``_wave`` 群組上，拆群組會讓
    key 默默消失）；要整批拆掉給 ``clearBake=True``（UI 的「移除全部」就是這樣）。
    
    找不到節點時明確報錯（不再靜默回 False，讓使用者以為拆了）。
    """
    exprName, meta = _findExprF(rootCtrl)
    node = _resolveNodeF(rootCtrl, strict=False) or rootCtrl
    rootUuid = ((_uuidF(node) if node and cmds.objExists(node) else None)
                or (meta or {}).get("rootUuid"))

    if not cmds.objExists(exprName) and not meta and not cmds.objExists(node):
        raise ValueError(
            "找不到節點：%s（可能已經被改名或搬動）。請在 Outliner 選取那顆根控制器，"
            "用它現在的完整路徑再呼叫一次。" % rootCtrl)

    removed = False

    if (meta or {}).get("bake") and not clearBake:
        # 烘焙的 key 寫在 _wave 群組上，移除會連群組一起拆 → key 默默消失
        bake = meta["bake"]
        raise RuntimeError(
            "這條鏈有一份烘焙結果（%s–%s）。請先「清除烘焙」再移除，"
            "否則烤在 _wave 群組上的 key 會跟著群組一起被拆掉。"
            % (bake.get("start"), bake.get("end")))

    if cmds.objExists(exprName):
        cmds.delete(exprName)
        removed = True

    if meta:
        # layer 模式：把控制器接回原本的父節點，再刪 wave 群組
        for waveGroup, info in (meta.get("created") or {}).items():
            if not cmds.objExists(waveGroup):
                continue
            ctrl = (info or {}).get("ctrlUuid") or (info or {}).get("ctrl")
            ctrl = _byUuidF(ctrl)
            if ctrl and cmds.objExists(ctrl):
                parent = _byUuidF((info or {}).get("parent"))
                if parent and cmds.objExists(parent):
                    cmds.parent(ctrl, parent, relative=True)
                else:
                    # 原本在世界層：要明講 world=True，傳 None 在 Maya 會誤判目標
                    cmds.parent(ctrl, world=True)
            if cmds.objExists(waveGroup) and not cmds.listRelatives(waveGroup, c=True):
                cmds.delete(waveGroup)
        # 舊版 meta（只有 originalGroups）留著能拆
        for waveGroup, original in (meta.get("originalGroups") or {}).items():
            if not cmds.objExists(waveGroup):
                continue
            kids = cmds.listRelatives(waveGroup, c=True, type="transform") or []
            parent = cmds.listRelatives(waveGroup, p=True)
            for kid in kids:
                if parent and parent[0]:
                    cmds.parent(kid, parent[0], relative=True)
                else:
                    cmds.parent(kid, world=True)
            if cmds.objExists(waveGroup) and not cmds.listRelatives(waveGroup, c=True):
                cmds.delete(waveGroup)
        removed = True

    # 通道歸零（有動畫曲線的不動，交還給使用者）
    for plug in (meta or {}).get("driven") or []:
        if not cmds.objExists(plug) or cmds.listConnections(plug, s=True, d=False):
            continue
        if cmds.keyframe(plug, q=True):
            continue
        try:
            cmds.setAttr(plug, 0.0)
        except RuntimeError:
            pass

    # 屬性一律刪在「現在」的根控制器上：layer 模式剛把控制器接回原父層，
    # 傳進來的那串路徑（還在 _wave 裡）已經失效，照字串刪會靜默漏掉。
    rootPath = (_byUuidF(rootUuid) if rootUuid else None) or rootCtrl
    if not cmds.objExists(rootPath):
        rootPath = _resolveNodeF(rootCtrl, strict=False) or rootPath
    if rootPath and cmds.objExists(rootPath):
        for name in ALL_ATTR_NAMES + LEGACY_ATTRS + (LAYER_COUNT_ATTR,):
            if cmds.attributeQuery(name, n=rootPath, ex=True):
                cmds.deleteAttr("%s.%s" % (rootPath, name))
                removed = True

    return removed


def thGetInstalledTentacleWaveRootsF():
    """回傳場景裡所有已掛波動的根控制器（完整路徑、排序後）。

    掃描每個表達式節點上的 ``thWaveMeta``，再用 ``rootUuid`` 找回**現在**的根：
    layer 模式會把控制器搬進 ``_wave`` 群組、節點也可能改名，短名或舊路徑都
    靠不住（2026-11-13 命名硬規則：身分只認 UUID／完整路徑）。

    同一個根只回一次；根已被刪掉、只剩表達式的殘留不列入（那種請用
    :func:`thRemoveTentacleWaveF` 指定路徑拆，或按 UI 的「移除全部」）。
    """
    roots = []
    seen = set()
    for node in cmds.ls(type="expression") or []:
        meta = _readMetaF(node)
        if not meta:
            continue
        root = _byUuidF(meta.get("rootUuid")) or meta.get("root")
        if not root or not cmds.objExists(root):
            continue
        full = (cmds.ls(root, long=True) or [root])[0]
        if full in seen:
            continue
        seen.add(full)
        roots.append(full)
    return sorted(roots)


def _orphanWaveExpressionsF():
    """有 thWaveMeta、但根控制器已不在場景的殘留 expression。"""
    orphans = []
    for node in cmds.ls(type="expression") or []:
        meta = _readMetaF(node)
        if not meta:
            continue
        root = _byUuidF(meta.get("rootUuid")) or meta.get("root")
        if not root or not cmds.objExists(root):
            orphans.append((node, meta))
    return orphans


def _removeOrphanWaveExpressionF(exprNode, meta):
    """安全清掉孤立 expression（根已刪）：先接回仍存在的控制器、刪空群組，再刪表達式。"""
    for waveGroup, info in (meta.get("created") or {}).items():
        if not cmds.objExists(waveGroup):
            continue
        ctrl = (info or {}).get("ctrlUuid") or (info or {}).get("ctrl")
        ctrl = _byUuidF(ctrl) if ctrl else None
        if ctrl and cmds.objExists(ctrl):
            parent = _byUuidF((info or {}).get("parent"))
            try:
                if parent and cmds.objExists(parent):
                    cmds.parent(ctrl, parent, relative=True)
                else:
                    cmds.parent(ctrl, world=True)
            except Exception:
                pass
        try:
            if cmds.objExists(waveGroup) and not cmds.listRelatives(waveGroup, c=True):
                cmds.delete(waveGroup)
        except Exception:
            pass
    for plug in _asListF(meta.get("driven")):
        if not cmds.objExists(plug):
            continue
        if cmds.listConnections(plug, s=True, d=False):
            continue
        if cmds.keyframe(plug, q=True):
            continue
        try:
            cmds.setAttr(plug, 0.0)
        except RuntimeError:
            pass
    if cmds.objExists(exprNode):
        cmds.delete(exprNode)


def thRemoveAllTentacleWavesF():
    """把場景裡**所有**波動安裝都拆掉（給 UI 的「移除全部」與批次清理用）。

    逐個呼叫 :func:`thRemoveTentacleWaveF`，一個失敗不影響其他；根已被刪掉、
    只剩 expression 與 meta 的孤立安裝也會一併清掉。回傳拆了哪些、哪個失敗、
    以及拆完還剩幾套（正常是空的）。
    """
    roots = list(thGetInstalledTentacleWaveRootsF())
    removed, failed = [], []
    for root in roots:
        try:
            # 「移除全部」是明確的整批拆掉：連同烘焙 key 一起清（與觸手跟隨一致）
            ok = thRemoveTentacleWaveF(root, clearBake=True)
            removed.append({"root": root, "removed": bool(ok)})
        except Exception as exc:
            failed.append({"root": root, "error": str(exc)})
    # 根不見了的殘留 expression（scan 不會列進 installed roots）
    for exprNode, meta in _orphanWaveExpressionsF():
        try:
            _removeOrphanWaveExpressionF(exprNode, meta)
            removed.append({"root": meta.get("root") or exprNode,
                            "expression": exprNode, "removed": True,
                            "orphan": True})
        except Exception as exc:
            failed.append({"root": meta.get("root") or exprNode,
                           "error": str(exc)})
    remaining = list(thGetInstalledTentacleWaveRootsF())
    if _orphanWaveExpressionsF():
        failed.append({"root": "<orphan>",
                       "error": tr('wave.core.message.orphan_expression_cleanup_failed')})
    return {"ok": not failed, "count": len(removed), "removed": removed,
            "failed": failed, "remaining": remaining}

