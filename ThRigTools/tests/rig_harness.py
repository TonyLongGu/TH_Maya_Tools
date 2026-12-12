# -*- coding:utf-8 -*-
"""rig 場景回歸 harness（Slice 0）。

每個 test 自己呼叫 newSceneF()，不要依賴前一個 test 留下的場景。
只依賴 maya.cmds，不 import rig；讓 harness 可用在任何 XxxF 函數上。
undo 相關 helper 會在單一 undo chunk 內執行動作，等同 UI 的 thDoUndoF 包裝；
這樣 cmds.undo() 一次就能還原整個動作。
"""
import contextlib
import copy
import json
import os
import tempfile

import maya.cmds as cmds

DEFAULT_START_FRAME = 1
DEFAULT_END_FRAME = 40


def newSceneF(startFrame=DEFAULT_START_FRAME, endFrame=DEFAULT_END_FRAME):
    """開新場景，並固定 playback 範圍（min/max/ast/aet）。"""
    cmds.file(new=True, force=True)
    cmds.playbackOptions(min=startFrame, max=endFrame,
                         ast=startFrame, aet=endFrame)


def polyCubeF(name='pCube', **kwargs):
    """建立 polyCube，回傳 transform 短名。"""
    return cmds.polyCube(name=name, **kwargs)[0]


def mirrorPairF(name='ctrl', translate=(0.0, 0.0, 0.0), rotate=(0.0, 0.0, 0.0),
                scale=(1.0, 1.0, 1.0), axial='x'):
    """建立互為軸向鏡像的一對 locator（鏡像工具的初始 pose fixture）。

    right 位置只取負軸向、旋轉取負另外兩軸、scale 同 left；公式寫在這裡不呼叫 rig。
    """
    index = 'xyz'.index(axial)
    left = cmds.spaceLocator(name=name + '_L')[0]
    right = cmds.spaceLocator(name=name + '_R')[0]
    rightT = list(translate)
    rightT[index] = -rightT[index]
    rightR = list(rotate)
    for i in range(3):
        if i != index:
            rightR[i] = -rightR[i]
    for obj, (t, r, s) in ((left, (translate, rotate, scale)),
                           (right, (rightT, rightR, scale))):
        cmds.setAttr(obj + '.t', *t)
        cmds.setAttr(obj + '.r', *r)
        cmds.setAttr(obj + '.s', *s)
    return left, right


def jointChainF(count=3, spacing=1.0, prefix='j'):
    """建立沿 +X 等距的 joint 鏈，回傳 [joint1, joint2, ...]。"""
    if count < 1:
        return []
    cmds.select(clear=True)
    joints = []
    for i in range(count):
        joints.append(cmds.joint(name='{}{}'.format(prefix, i + 1),
                                 position=(i * spacing, 0.0, 0.0)))
    return joints


def ikSplineRigF(joints, **kwargs):
    """建立 ThIKElasticity 並執行 createF；預設值同 UI 面板。

    放在函式內 import rig，讓 harness 其餘 helper 仍只依賴 maya.cmds。
    """
    import thRigToolsFiles.rig as rig
    params = dict(
        name='ik', size=1.0, ctrlQuantity=3, color=13, useTwistAttr=True,
        createTwistCtrl=False, createElasticity=True, createFkIk=False,
        createScale=False, constrainObjects=True, parentCtrl=False,
        parentCtrlOther=False, hairSystem=False, jointLenIsCtrl=False)
    params.update(kwargs)
    ike = rig.ThIKElasticity(joints=list(joints), **params)
    ike.createF()
    return ike


def ikHandleSolverF(handle):
    """回傳 ikHandle 的 solver 名稱（ikRPSolver／ikSplineSolver…）。"""
    if isinstance(handle, (list, tuple)):
        handle = handle[0]
    return cmds.ikHandle(handle, q=True, solver=True)


def ikCurvePointsF(curve):
    """回傳 curve 每個 CV 的座標 tuple（小數 4 位）；curve 形狀比對用。"""
    shape = cmds.listRelatives(curve, s=True)[0]
    return [tuple(round(v, 4) for v in cmds.xform(cv, q=True, t=True))
            for cv in cmds.ls(shape + '.cv[*]', fl=True)]


FACE_JSON_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    'thRigToolsFiles', 'files', 'json')

# ThCreateFaceCtrl 會用到的資料 key（不含 select／mirror／zipper 等給 UI 的欄位）。
FACE_JOINT_KEYS = (
    'main', 'upMain', 'dnMain', 'mainEye', 'upMainEyeA', 'dnMainEyeA',
    'upMainEyeB', 'dnMainEyeB', 'mainEyebrow', 'mainNose', 'upTeeth', 'dnTeeth')
FACE_JOINT_LIST_KEYS = (
    'cEyeA', 'cEyeB', 'cEyebrows', 'dnEyeA', 'dnEyeB', 'eyebrows',
    'dnMainCheek', 'mainCheek', 'noses', 'upNoses', 'upOralCavity',
    'dnOralCavity', 'tongues', 'upEyeA', 'upEyeB')


def faceJointDataF(style='faceJoint_mj5'):
    """讀 return faceJoint_*.json 的原始資料（不經 rig，讓測試可當 fixture）。"""
    with open(os.path.join(FACE_JSON_DIR, style + '.json'), 'r',
              encoding='utf-8') as f:
        return json.load(f)


def faceJointRigF(data=None, withJawCtrl=True):
    """建立 ThCreateFaceCtrl 需要的最小臉部 joint 組，回傳使用的 data。

    只建 ctrl 會讀到的 key；每個 L_ joint 自動建鏡像 R_ joint（ThCreateFaceCtrl
    的 _ctrlF 會同時建立左右 ctrl，缺 R_ 會在建到一半時失敗）。
    位置只依建立順序固定，讓 ctrl 對位可預期；不代表真實臉型。
    """
    data = faceJointDataF() if data is None else data
    if withJawCtrl and not cmds.objExists(data['jawCtrl']):
        cmds.spaceLocator(name=data['jawCtrl'])
    counter = [0]

    def makeJoint(name):
        index = counter[0]
        counter[0] += 1
        if cmds.objExists(name):
            return
        position = (float(index % 5) - 2.0, float(index % 3), 0.5 * index)
        cmds.select(clear=True)
        cmds.joint(name=name, position=position)
        if 'L_' in name:
            mirror = name.replace('L_', 'R_', 1)
            if not cmds.objExists(mirror):
                cmds.select(clear=True)
                cmds.joint(name=mirror, position=(-position[0], position[1],
                                                  position[2]))

    for key in FACE_JOINT_KEYS:
        makeJoint(data[key])
    for key in FACE_JOINT_LIST_KEYS:
        for name in data[key]:
            makeJoint(name)
    return data


def faceCreateF(data=None):
    """建立 ThCreateFaceCtrl；先套用 data（同 UI importJointF 的 deepcopy 行為）。"""
    import thRigToolsFiles.rig as rig
    rig.ThCreateFaceCtrl.data = copy.deepcopy(
        faceJointDataF() if data is None else data)
    return rig.ThCreateFaceCtrl()


def arkitRigF():
    """建立 LiveLink／ARKit 測試用的 ARKIT_ctrl_grp 與 52 個表情 ctrl。

    回傳 ctrl 短名清單（順序同 ThEditArkit.attrTongueList）；不含頭部 ctrl。
    """
    import thRigToolsFiles.rig as rig
    rig.ThEditArkitAnimation().ctrlF()
    return [n + '_ARKIT_ctrl' for n in rig.ThEditArkit.attrTongueList]


def drivenKeyCurvesF(driverPlug):
    """回傳由 driverPlug 驅動的 animCurve 節點（排序後）。"""
    out = []
    for node in cmds.ls(type='animCurve', long=True) or []:
        if not cmds.attributeQuery('input', node=node, exists=True):
            continue
        sources = cmds.listConnections(
            node + '.input', s=True, d=False, plugs=True) or []
        if driverPlug in sources:
            out.append(node)
    return sorted(out)



def skinClusterF(mesh, joints, **kwargs):
    """建立 skinCluster（預設用工具現行參數 mi=5／dr=4.0／tsb=True）。"""
    params = dict(mi=5, dr=4.0, tsb=True)
    params.update(kwargs)
    return cmds.skinCluster(joints, mesh, **params)[0]


def skinNodeF(mesh):
    """回傳 mesh 的 skinCluster 節點；沒有 skin 時回傳 None。"""
    for node in cmds.listHistory(mesh, pruneDagObjects=True) or []:
        if cmds.nodeType(node) == 'skinCluster':
            return node
    return None


def skinWeightsF(mesh):
    """回傳每個 vertex 的 {influence: weight}；沒有 skin 時回傳 None。

    用 skinPercent 查詢而不是 weightList.weights：Maya 會把 0 權重壓縮，
    weightList 的長度不一定等於 influence 數。
    """
    node = skinNodeF(mesh)
    if not node:
        return None
    influences = cmds.skinCluster(node, q=True, inf=True)
    out = []
    for i, _vtx in enumerate(cmds.ls(mesh + '.vtx[*]', fl=True)):
        weights = cmds.skinPercent(
            node, '%s.vtx[%d]' % (mesh, i), q=True, v=True)
        out.append(dict(zip(influences, weights)))
    return out


def setVertexWeightF(mesh, index, weights):
    """把單一 vertex 的權重設成 weights（{joint: value}，其餘歸零）。"""
    node = skinNodeF(mesh)
    cmds.skinPercent(node, '%s.vtx[%d]' % (mesh, index),
                     tv=[(joint, value) for joint, value in weights.items()])


def setAllSkinWeightsF(mesh, weights):
    """把 mesh 每個 vertex 都設成同一組 {joint: value} 權重。"""
    count = len(cmds.ls(mesh + '.vtx[*]', fl=True))
    for i in range(count):
        setVertexWeightF(mesh, i, weights)


def gradientSkinF(mesh, joints):
    """給測試用的三種權重梯度，讓每個 vertex 的 influence 不盡相同。"""
    patterns = [{joints[0]: 0.7, joints[1]: 0.2, joints[2]: 0.1},
                {joints[0]: 0.1, joints[1]: 0.7, joints[2]: 0.2},
                {joints[0]: 0.2, joints[1]: 0.1, joints[2]: 0.7}]
    count = len(cmds.ls(mesh + '.vtx[*]', fl=True))
    for i in range(count):
        setVertexWeightF(mesh, i, patterns[i % 3])


def assertSkinWeightsCloseF(mesh, expected, delta=1e-4, message=''):
    """斷言 mesh 每個 vertex 的權重與 expected（skinWeightsF 格式）相符。"""
    got = skinWeightsF(mesh)
    if got is None:
        raise AssertionError('{}物件沒有 skinCluster：{}'.format(message, mesh))
    if len(got) != len(expected):
        raise AssertionError('{}vertex 數不符：{} vs {}'
                             .format(message, len(got), len(expected)))
    for i, (g, e) in enumerate(zip(got, expected)):
        if set(g) != set(e):
            raise AssertionError('{}vtx[{}] influence 不符：{} vs {}'
                                 .format(message, i, sorted(g), sorted(e)))
        for joint in e:
            if abs(g[joint] - e[joint]) > delta:
                raise AssertionError(
                    '{}vtx[{}].{} 權重不符：got={} expected={}'
                    .format(message, i, joint, g[joint], e[joint]))


def namesF(objs):
    """回傳每個物件的短名（long name 的最後一段）；物件不存在時該項為 None。"""
    out = []
    for obj in objs:
        if obj and cmds.objExists(obj):
            hits = cmds.ls(obj, long=True)
            out.append(hits[0].rsplit('|', 1)[-1] if hits else None)
        else:
            out.append(None)
    return out


def assertAttrsF(objs, attrs, expected, delta=1e-6, message=''):
    """斷言 obj.attr 的值等於 expected；數字用 delta，其餘用 ==。"""
    pairs = [(o, a) for o in objs for a in attrs]
    got = []
    for obj, attr in pairs:
        try:
            got.append(cmds.getAttr('{}.{}'.format(obj, attr)))
        except (RuntimeError, ValueError):
            got.append(None)
    if len(got) != len(expected):
        raise AssertionError('{}筆數不符：got={} expected={}'
                             .format(message, got, expected))
    for (obj, attr), g, e in zip(pairs, got, expected):
        if isinstance(g, (int, float)) and isinstance(e, (int, float)):
            if abs(g - e) > delta:
                raise AssertionError('{}{}.{} 值不符：got={} expected={}'
                                     .format(message, obj, attr, g, e))
        elif g != e:
            raise AssertionError('{}{}.{} 值不符：got={!r} expected={!r}'
                                 .format(message, obj, attr, g, e))
    return got


def snapshotNamesF(objs=None):
    """回傳排序後的 long name 清單；objs 為 None 時取全場景 transform。

    long name 含完整 DAG 路徑，適合在動作前後比對「名稱是否回到原狀」。
    """
    if objs is None:
        found = cmds.ls(type='transform', long=True)
    else:
        found = cmds.ls(list(objs), long=True)
    return sorted(found or [])


def sceneSnapshotF():
    """回傳排序後的 (long name, nodeType)，含 shape／constraint 等所有節點。"""
    out = []
    for n in cmds.ls(long=True) or []:
        out.append((n, cmds.nodeType(n)))
    return sorted(out)


def parentChainF(obj):
    """回傳 obj 往上的父層短名清單（不含 obj 自己，最靠近 obj 的在前）。"""
    out = []
    hits = cmds.ls(obj, long=True) or []
    node = hits[0] if hits else None
    while node:
        parents = cmds.listRelatives(node, parent=True, fullPath=True) or []
        if not parents:
            break
        node = parents[0]
        out.append(node.rsplit('|', 1)[-1])
    return out


def worldTransformF(obj):
    """回傳 (world translate, world rotate) 兩個 list；用於對位斷言。"""
    return (cmds.xform(obj, q=True, worldSpace=True, translation=True),
            cmds.xform(obj, q=True, worldSpace=True, rotation=True))



def assertUniqueNamesF(objs, message=''):
    """斷言短名存在且彼此唯一，回傳短名清單。"""
    names = namesF(objs)
    missing = [obj for obj, name in zip(objs, names) if name is None]
    if missing:
        raise AssertionError('{}物件不存在：{}'.format(message, missing))
    if len(set(names)) != len(names):
        raise AssertionError('{}短名不唯一：{}'.format(message, names))
    return names


def moveVertexF(mesh, index, delta):
    """把 mesh 的單一 vertex 往 delta 移動（relative）。"""
    cmds.select('%s.vtx[%d]' % (mesh, index))
    cmds.move(delta[0], delta[1], delta[2], relative=True)


def meshPointsF(mesh, space='world'):
    """回傳每個 vertex 的座標 tuple（小數 4 位）；幾何比對用。"""
    out = []
    for i in range(len(cmds.ls(mesh + '.vtx[*]', fl=True))):
        out.append(tuple(round(v, 4) for v in cmds.xform(
            '%s.vtx[%d]' % (mesh, i), q=True,
            worldSpace=(space == 'world'), translation=True)))
    return out


def assertMeshPointsCloseF(mesh, expected, delta=1e-4, message=''):
    """斷言 mesh 每個 vertex 座標都等於 expected（meshPointsF 格式）。"""
    got = meshPointsF(mesh)
    if len(got) != len(expected):
        raise AssertionError('{}vertex 數不符：{} vs {}'
                             .format(message, len(got), len(expected)))
    for i, (g, e) in enumerate(zip(got, expected)):
        for a, b in zip(g, e):
            if abs(a - b) > delta:
                raise AssertionError('{}vtx[{}] 座標不符：got={} expected={}'
                                     .format(message, i, g, e))


def follicleTransformsF():
    """回傳場景中所有 follicle transform 的 long name（排序）。"""
    out = []
    for shape in cmds.ls(type='follicle', long=True) or []:
        out.extend(cmds.listRelatives(shape, parent=True, fullPath=True) or [])
    return sorted(out)


def follicleParameterF(follicle, axis):
    """回傳 follicle 的 parameterU／parameterV（axis 傳 'u' 或 'v'）。"""
    shape = cmds.listRelatives(follicle, shapes=True, fullPath=True)[0]
    return cmds.getAttr(shape + '.parameter' + axis.upper())


def assertPointsCloseF(got, expected, delta=1e-3, message=''):
    """斷言兩組座標 list 逐點相符（預設容許平滑造成的 1e-3 誤差）。"""
    if len(got) != len(expected):
        raise AssertionError('{}點數不符：got={} expected={}'
                             .format(message, len(got), len(expected)))
    for i, (g, e) in enumerate(zip(got, expected)):
        for a, b in zip(g, e):
            if abs(a - b) > delta:
                raise AssertionError('{}第 {} 點座標不符：got={} expected={}'
                                     .format(message, i, g, e))


# 每個 target 依名稱移動固定的 vertex，讓各 target 的差異可辨識。
TARGET_OFFSETS = {
    'targetA': [(0, (0.0, 0.5, 0.0)), (1, (0.0, 0.5, 0.0))],
    'targetB': [(2, (0.0, 0.0, 0.3))],
    'targetC': [(3, (0.2, 0.0, 0.0))],
    'targetD': [(4, (0.0, 0.0, 0.4))],
}


def duplicateTargetF(base, name):
    """複製 base 當 target（同工具 rr/rc 參數），並依名稱位移。"""
    target = cmds.duplicate(base, rr=True, rc=True, name=name)[0]
    for index, delta in TARGET_OFFSETS.get(name, []):
        moveVertexF(target, index, delta)
    return target


def blendShapeSceneF(names=('targetA', 'targetB')):
    """建立 base cube 與指定 target，回傳 (base, targets)。"""
    base = polyCubeF('base')
    return base, [duplicateTargetF(base, name) for name in names]


def wrapSceneF(targetNames=('targetA', 'targetB'), newNames=('newA', 'newB')):
    """建立 wrap 工具 fixture：body＋BS targets＋要匹配的輸出模型。

    target 先建、body 最後建，符合工具既有慣例；回傳 (body, bs, targets, newObjs)。
    """
    body = polyCubeF('body')
    targets = [duplicateTargetF(body, name) for name in targetNames]
    bs = cmds.blendShape(targets + [body], automatic=True)[0]
    for name in targetNames:
        cmds.setAttr('{}.{}'.format(bs, name), 0)
    newObjs = []
    for i, name in enumerate(newNames):
        mesh = cmds.duplicate(body, rr=True, rc=True, name=name)[0]
        moveVertexF(mesh, i + 3, (0.3 + i, 0.0, 0.0))
        newObjs.append(mesh)
    return body, bs, targets, newObjs


def deformerNodesF(mesh, nodeTypes=('blendShape', 'wrap', 'skinCluster')):
    """回傳直接輸出到 mesh shape 的 deformer 節點（不追 target 的歷史）。"""
    out = []
    for shape in cmds.listRelatives(mesh, shapes=True, fullPath=True) or []:
        for node in cmds.listConnections(shape + '.inMesh', s=True, d=False) or []:
            if cmds.nodeType(node) in nodeTypes:
                out.append(node)
    return out


def meshVisibilityF(mesh):
    """回傳 mesh 第一個 shape 的 visibility；沒有 shape 時回傳 None。"""
    shapes = cmds.listRelatives(mesh, shapes=True, fullPath=True) or []
    return bool(cmds.getAttr(shapes[0] + '.visibility')) if shapes else None


def childNamesF(obj):
    """回傳 obj 直屬子節點的短名（保持 DAG 順序）；obj 不存在時回傳 []。"""
    if not cmds.objExists(obj):
        return []
    children = cmds.listRelatives(obj, children=True, fullPath=True) or []
    return [n.rsplit('|', 1)[-1] for n in children]


@contextlib.contextmanager
def captureMayaOutputF():
    """擷取 Maya 命令／warning 的共用出口（mayapy 與 GUI 都是 cmdFileOutput）。

    GUI 的 C++ warning 不會進 Python 的 stdout/stderr 重導；cmdFileOutput 是
    Maya 兩邊都支援的 Script Editor 輸出入出口，才不用在 GUI 下 skip。
    用法：with captureMayaOutputF() as cap: ...；離開區塊後讀 cap['text']。
    """
    result = {}
    fd, path = tempfile.mkstemp(prefix='thrig_cmdout_', suffix='.txt')
    os.close(fd)
    wasOpen = cmds.cmdFileOutput(q=True, open=True)
    opened = wasOpen == -1
    if opened:
        cmds.cmdFileOutput(open=path)
    try:
        yield result
    finally:
        if opened:
            cmds.cmdFileOutput(close=True)
        try:
            if os.path.isfile(path):
                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    result['text'] = f.read()
                os.remove(path)
            else:
                result['text'] = ''
        except OSError:
            result['text'] = ''
    if not opened:
        # 已經有別的輸出導向，不能搶；讓呼叫端明確知道沒有抓到。
        result.setdefault('text', '')


def blendShapeNodeF(mesh):
    """回傳 mesh 歷史上第一個 blendShape 節點；沒有時 None。"""
    for node in cmds.listHistory(mesh) or []:
        if cmds.nodeType(node) == 'blendShape':
            return node
    return None


def blendShapeAliasF(node):
    """回傳 [(alias, weight index), ...]，順序同 aliasAttr。"""
    raw = cmds.aliasAttr(node, q=True) or []
    return [(raw[i], int(raw[i + 1][7:-1])) for i in range(0, len(raw), 2)]


def blendShapeWeightsF(node):
    """回傳 {alias: weight}。"""
    return dict((a, cmds.getAttr('{}.{}'.format(node, a)))
                for a, _i in blendShapeAliasF(node))


def blendShapeTargetF(node, index):
    """回傳某個 weight index 連接的 target shape plug；沒有時 None。"""
    plug = ('{}.inputTarget[0].inputTargetGroup[{}]'
            '.inputTargetItem[6000].inputGeomTarget'.format(node, index))
    conns = cmds.listConnections(plug, source=True, destination=False, plugs=True)
    return conns[0] if conns else None


def assertBlendShapeWeightsF(node, expected, delta=1e-6, message=''):
    """斷言 blendShape 的 alias→weight 與 expected 相同（含 alias 集合）。"""
    got = blendShapeWeightsF(node)
    if sorted(got) != sorted(expected):
        raise AssertionError('{}alias 不符：{} vs {}'
                             .format(message, sorted(got), sorted(expected)))
    for alias, value in expected.items():
        if abs(got[alias] - value) > delta:
            raise AssertionError('{}{}.{} 權重不符：got={} expected={}'
                                 .format(message, node, alias, got[alias], value))


def drivenKeyCtrlF(name='test_ctrl', attr='test'):
    """建立可 key 的自訂屬性 ctrl（locator），回傳 ctrl 短名。"""
    ctrl = cmds.spaceLocator(name=name)[0]
    cmds.addAttr(ctrl, ln=attr, at='double', k=True)
    return ctrl


def drivenKeySystemF(ctrlAttr, objects, attrList=('ty',), isGrp=True, isPrefix=True):
    """建立 ThDrivenKeySystem 並執行 appF；回傳該實例。"""
    import thRigToolsFiles.rig as rig
    dks = rig.ThDrivenKeySystem(
        ctrlAttr=ctrlAttr, objects=list(objects), attrList=list(attrList),
        isGrp=isGrp, isPrefix=isPrefix)
    dks.appF()
    return dks


def drivenKeyNotesF():
    """回傳 drivenKeySystem_data.notes 原始字串；資料節點不存在時 None。"""
    if not cmds.objExists('drivenKeySystem_data'):
        return None
    return cmds.getAttr('drivenKeySystem_data.notes')


def drivenKeyCurveF(obj, attr='translateY'):
    """回傳 obj.attr 的 driven key animCurve 節點；沒有時 None。"""
    curves = cmds.listConnections(
        '{}.{}'.format(obj, attr), type='animCurve', source=True, destination=False) or []
    return curves[0] if curves else None


def drivenKeyTimesValuesF(curve):
    """回傳 animCurve 的 (key 時間 list, key 值 list)。

    driven key 的「時間」其實是驅動屬性值，Maya 用 floatChange 查。
    """
    return (cmds.keyframe(curve, query=True, floatChange=True),
            cmds.keyframe(curve, query=True, valueChange=True))


DYN_CTRL_FONT = 'Noto Sans TC'


def dynCtrlF(type_, quantity=1, font=DYN_CTRL_FONT):
    """建立 ThDynamicsCtrl（ctrlF＋childrenCtrlF）；回傳實例。"""
    import thRigToolsFiles.rig as rig
    ctrl = rig.ThDynamicsCtrl(type_, font).createF(quantity)
    return ctrl


def nClothF(name='clothMesh'):
    """polyCube＋createNCloth；回傳 (mesh transform, nCloth shape)。"""
    import maya.mel as mel
    mesh = polyCubeF(name)
    cmds.select(mesh)
    mel.eval('createNCloth 0')
    node = [n for n in cmds.listHistory(mesh) or [] if cmds.nodeType(n) == 'nCloth']
    if not node:
        raise RuntimeError('createNCloth 沒有建立 nCloth 節點：%s' % mesh)
    return mesh, node[0]


def nucleusF(name='nucleus'):
    """空 transform＋nucleus shape；回傳 (transform, shape)。"""
    transform = cmds.createNode('transform', name=name)
    return transform, cmds.createNode('nucleus', name=name + 'Shape', parent=transform)


def hairSystemF(name='hair'):
    """空 transform＋hairSystem shape；回傳 (transform, shape)。"""
    transform = cmds.createNode('transform', name=name)
    return transform, cmds.createNode('hairSystem', name=name + 'Shape', parent=transform)


@contextlib.contextmanager
def undoChunkF():
    """把區塊內所有 cmds 操作收進同一個 undo chunk（等同 thDoUndoF）。"""
    cmds.undoInfo(openChunk=True)
    try:
        yield
    finally:
        cmds.undoInfo(closeChunk=True)


def assertUndoRestoresF(actionF, objs=None, message=''):
    """快照 → 在單一 undo chunk 內執行動作 → cmds.undo() → 比對名稱。

    objs 傳 None 時比對全場景 transform；否則比對指定物件（建議先轉 long name）。
    回傳動作前的快照，方便 test 進一步斷言。
    """
    before = snapshotNamesF(objs)
    with undoChunkF():
        actionF()
    cmds.undo()
    after = snapshotNamesF(objs)
    if before != after:
        raise AssertionError('{}undo 後名稱快照不一致\nbefore={}\nafter={}'
                             .format(message, before, after))
    return before
