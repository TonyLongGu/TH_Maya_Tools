# -*- coding:utf-8 -*-
"""蒙皮權重檔純資料層（不 import maya／Qt，可用一般 Python 測試）。

職責：
  * 權重資料驗證（joint 名稱、weights 長度、頂點數、數值範圍）
  * 新版 JSON 格式與舊版 `{mesh: [joints, weights]}` 格式的讀寫（雙向相容）
  * 匯入前依名稱改寫 mesh／joint 名稱
  * 將檔案權重由來源 joint 順序展開到目標 influence 順序
  * 判斷權重總和是否偏離 1（決定是否需要 Maya 正規化）

新版檔案格式（version 2）：
    {
      "format": "th_skin_weight",
      "version": 2,
      "meshes": {
        "<mesh>": {
          "joints": ["joint1", ...],
          "weights": [w00, w01, ..., w10, ...],   # vertex-major 扁平排列
          "vertexCount": 12,
          "influenceCount": 3,
          "skinSettings": {"maxInfluences": 5, "dropoffRate": 4.0, ...}
        }
      }
    }

舊版檔案（沒有 format／version）仍可讀：
    {"<mesh>": [["joint1", ...], [w00, ...]]}
"""
import json
import math
from dataclasses import dataclass, field, replace

__version__ = '1.0'

FORMAT_NAME = 'th_skin_weight'
FORMAT_VERSION = 2

#: 單一權重允許的浮點邊界誤差（超出 0..1 但在此範圍會夾回 0..1）
WEIGHT_VALUE_TOLERANCE = 1e-6
#: 每個頂點權重總和與 1 的最大容許誤差；超過才需要正規化
NORMALIZE_TOLERANCE = 1e-4

__all__ = [
    'FORMAT_NAME',
    'FORMAT_VERSION',
    'WEIGHT_VALUE_TOLERANCE',
    'NORMALIZE_TOLERANCE',
    'SkinWeightError',
    'SkinWeightValidationError',
    'SkinWeightFormatError',
    'SkinWeightRecord',
    'validateSkinWeightDataF',
    'weightsNeedNormalizationF',
    'expandWeightsToInfluencesF',
    'decodeWeightFileDataF',
    'encodeWeightFileDataF',
    'encodeWeightFileTextF',
    'loadWeightFileF',
    'saveWeightFileF',
    'rewriteWeightNamesF',
]


class SkinWeightError(ValueError):
    """權重檔／權重資料錯誤基底類別。"""


class SkinWeightValidationError(SkinWeightError):
    """權重資料內容不合法（長度、數值、joint 名稱等）。"""


class SkinWeightFormatError(SkinWeightError):
    """JSON 檔案格式不合法或版本不支援。"""


def _isNumberF(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _isIntF(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _validateSkinSettingsF(skinSettings):
    if skinSettings is None:
        return {}
    if not isinstance(skinSettings, dict):
        raise SkinWeightValidationError('skinSettings must be an object')
    out = {}
    for key, value in skinSettings.items():
        if not isinstance(key, str) or not key:
            raise SkinWeightValidationError('skinSettings keys must be non-empty strings')
        if key == 'maxInfluences':
            if not _isIntF(value) or value < 1:
                raise SkinWeightValidationError('skinSettings.maxInfluences must be a positive integer')
            out[key] = value
        elif key == 'dropoffRate':
            if not _isNumberF(value) or not math.isfinite(float(value)):
                raise SkinWeightValidationError('skinSettings.dropoffRate must be a finite number')
            out[key] = float(value)
        elif key in ('maintainMaxInfluences', 'normalizeWeights', 'skinningMethod'):
            if isinstance(value, bool):
                out[key] = value
            elif _isNumberF(value) and math.isfinite(float(value)):
                out[key] = value if isinstance(value, int) else float(value)
            else:
                raise SkinWeightValidationError(
                    'skinSettings.%s must be a number or boolean' % key)
        elif value is None or isinstance(value, (str, bool, int)):
            out[key] = value
        elif isinstance(value, float):
            if not math.isfinite(value):
                raise SkinWeightValidationError(
                    'skinSettings.%s must be finite' % key)
            out[key] = value
        else:
            raise SkinWeightValidationError(
                'skinSettings.%s has unsupported value type' % key)
    return out


@dataclass
class SkinWeightRecord:
    """單一 mesh 的權重資料（純資料，不含 Maya 物件）。"""

    mesh: str
    joints: list
    weights: list
    vertexCount: int
    skinSettings: dict = field(default_factory=dict)

    @property
    def influenceCount(self):
        return len(self.joints)

    def needsNormalizationF(self, tolerance=NORMALIZE_TOLERANCE):
        return weightsNeedNormalizationF(
            len(self.joints), self.weights, tolerance=tolerance)

    def toDictF(self):
        return {
            'joints': list(self.joints),
            'weights': list(self.weights),
            'vertexCount': self.vertexCount,
            'influenceCount': len(self.joints),
            'skinSettings': dict(self.skinSettings),
        }


def validateSkinWeightDataF(
        mesh, joints, weights, vertexCount=None, skinSettings=None):
    """驗證單一 mesh 權重資料並回傳 ``SkinWeightRecord``；不合法丟例外。"""
    if not isinstance(mesh, str) or not mesh:
        raise SkinWeightValidationError('mesh name must be a non-empty string')
    if not isinstance(joints, (list, tuple)) or not joints:
        raise SkinWeightValidationError('%s: joints must be a non-empty list' % mesh)
    cleanJoints = []
    seen = set()
    for index, joint in enumerate(joints):
        if not isinstance(joint, str) or not joint:
            raise SkinWeightValidationError(
                '%s: joints[%d] must be a non-empty string' % (mesh, index))
        if joint in seen:
            raise SkinWeightValidationError(
                '%s: duplicate joint name %r' % (mesh, joint))
        seen.add(joint)
        cleanJoints.append(joint)

    if not isinstance(weights, (list, tuple)):
        raise SkinWeightValidationError('%s: weights must be a list' % mesh)
    jointCount = len(cleanJoints)
    if not weights:
        raise SkinWeightValidationError('%s: weights must not be empty' % mesh)
    if len(weights) % jointCount != 0:
        raise SkinWeightValidationError(
            '%s: weights length %d is not divisible by joint count %d'
            % (mesh, len(weights), jointCount))

    cleanWeights = []
    for index, value in enumerate(weights):
        if not _isNumberF(value):
            raise SkinWeightValidationError(
                '%s: weights[%d] is not a number' % (mesh, index))
        number = float(value)
        if not math.isfinite(number):
            raise SkinWeightValidationError(
                '%s: weights[%d] must be finite' % (mesh, index))
        if number < -WEIGHT_VALUE_TOLERANCE or number > 1.0 + WEIGHT_VALUE_TOLERANCE:
            raise SkinWeightValidationError(
                '%s: weights[%d]=%r is outside 0..1' % (mesh, index, value))
        if number < 0.0:
            number = 0.0
        elif number > 1.0:
            number = 1.0
        cleanWeights.append(number)

    derivedVertexCount = len(cleanWeights) // jointCount
    if vertexCount is None:
        finalVertexCount = derivedVertexCount
    else:
        if not _isIntF(vertexCount) or vertexCount < 1:
            raise SkinWeightValidationError(
                '%s: vertexCount must be a positive integer' % mesh)
        if vertexCount != derivedVertexCount:
            raise SkinWeightValidationError(
                '%s: vertexCount %d does not match weights/joints (%d)'
                % (mesh, vertexCount, derivedVertexCount))
        finalVertexCount = vertexCount

    return SkinWeightRecord(
        mesh=mesh,
        joints=cleanJoints,
        weights=cleanWeights,
        vertexCount=finalVertexCount,
        skinSettings=_validateSkinSettingsF(skinSettings),
    )


def weightsNeedNormalizationF(influenceCount, weights, tolerance=NORMALIZE_TOLERANCE):
    """檢查任一頂點的權重總和是否偏離 1（超過 tolerance）。"""
    if not _isIntF(influenceCount) or influenceCount < 1:
        raise SkinWeightValidationError('influenceCount must be a positive integer')
    weights = list(weights)
    if len(weights) % influenceCount != 0:
        raise SkinWeightValidationError(
            'weights length %d is not divisible by influence count %d'
            % (len(weights), influenceCount))
    if not weights:
        return False
    iterator = iter(weights)
    for chunk in zip(*([iterator] * influenceCount)):
        if abs(math.fsum(chunk) - 1.0) > tolerance:
            return True
    return False


def expandWeightsToInfluencesF(
        sourceJoints, weights, targetJoints, vertexCount=None):
    """把來源 joint 順序的扁平權重展開成目標 influence 順序。

    * 目標多出的 influence 補 0
    * 來源有但目標沒有的 joint 明確報錯
    """
    sourceJoints = list(sourceJoints)
    targetJoints = list(targetJoints)
    weights = list(weights)
    if not sourceJoints:
        raise SkinWeightValidationError('sourceJoints must not be empty')
    if not targetJoints:
        raise SkinWeightValidationError('targetJoints must not be empty')
    if len(set(sourceJoints)) != len(sourceJoints):
        raise SkinWeightValidationError('sourceJoints contains duplicate names')
    if len(set(targetJoints)) != len(targetJoints):
        raise SkinWeightValidationError('targetJoints contains duplicate names')
    sourceCount = len(sourceJoints)
    targetCount = len(targetJoints)
    if len(weights) % sourceCount != 0:
        raise SkinWeightValidationError(
            'weights length %d is not divisible by source joint count %d'
            % (len(weights), sourceCount))
    derivedVertexCount = len(weights) // sourceCount
    if vertexCount is not None and vertexCount != derivedVertexCount:
        raise SkinWeightValidationError(
            'vertexCount %d does not match weights/source joints (%d)'
            % (vertexCount, derivedVertexCount))
    targetIndex = {joint: index for index, joint in enumerate(targetJoints)}
    missing = [joint for joint in sourceJoints if joint not in targetIndex]
    if missing:
        raise SkinWeightValidationError(
            'target influences are missing joints: %s' % ', '.join(missing))
    if (sourceJoints == targetJoints):
        return [float(value) for value in weights]
    expanded = [0.0] * (derivedVertexCount * targetCount)
    for sourceIndex, joint in enumerate(sourceJoints):
        targetIndexValue = targetIndex[joint]
        expanded[targetIndexValue::targetCount] = [
            float(value) for value in weights[sourceIndex::sourceCount]]
    return expanded


def _recordFromValueF(mesh, value):
    if isinstance(value, SkinWeightRecord):
        record = value
        if record.mesh != mesh:
            return replace(record, mesh=mesh)
        return record
    if isinstance(value, dict):
        if 'joints' not in value or 'weights' not in value:
            raise SkinWeightFormatError(
                '%s: record must contain joints and weights' % mesh)
        return validateSkinWeightDataF(
            mesh, value['joints'], value['weights'],
            vertexCount=value.get('vertexCount'),
            skinSettings=value.get('skinSettings'))
    if isinstance(value, (list, tuple)) and len(value) == 2:
        return validateSkinWeightDataF(mesh, value[0], value[1])
    raise SkinWeightFormatError(
        '%s: record must be a SkinWeightRecord, object, or [joints, weights]' % mesh)


def _decodeV2F(raw):
    fmt = raw.get('format')
    if fmt != FORMAT_NAME:
        raise SkinWeightFormatError('unsupported skin weight format: %r' % (fmt,))
    version = raw.get('version')
    if not _isIntF(version):
        raise SkinWeightFormatError('version must be an integer')
    if version != FORMAT_VERSION:
        raise SkinWeightFormatError('unsupported skin weight version: %r' % (version,))
    meshes = raw.get('meshes')
    if not isinstance(meshes, dict) or not meshes:
        raise SkinWeightFormatError('meshes must be a non-empty object')
    records = {}
    for mesh, payload in meshes.items():
        if not isinstance(mesh, str) or not mesh:
            raise SkinWeightFormatError('mesh name must be a non-empty string')
        if not isinstance(payload, dict):
            raise SkinWeightFormatError('%s: record must be an object' % mesh)
        if 'joints' not in payload or 'weights' not in payload:
            raise SkinWeightFormatError(
                '%s: record must contain joints and weights' % mesh)
        if 'vertexCount' not in payload:
            raise SkinWeightFormatError(
                '%s: version 2 record must contain vertexCount' % mesh)
        try:
            record = validateSkinWeightDataF(
                mesh, payload['joints'], payload['weights'],
                vertexCount=payload['vertexCount'],
                skinSettings=payload.get('skinSettings'))
        except SkinWeightValidationError as exc:
            raise SkinWeightFormatError(str(exc)) from exc
        if 'influenceCount' in payload:
            influenceCount = payload['influenceCount']
            if (not _isIntF(influenceCount)
                    or influenceCount != len(record.joints)):
                raise SkinWeightFormatError(
                    '%s: influenceCount does not match joints length' % mesh)
        records[mesh] = record
    return records


def _decodeLegacyF(raw):
    records = {}
    for mesh, payload in raw.items():
        if not isinstance(mesh, str) or not mesh:
            raise SkinWeightFormatError('mesh name must be a non-empty string')
        if not isinstance(payload, (list, tuple)) or len(payload) != 2:
            raise SkinWeightFormatError(
                '%s: legacy record must be [joints, weights]' % mesh)
        try:
            record = validateSkinWeightDataF(mesh, payload[0], payload[1])
        except SkinWeightValidationError as exc:
            raise SkinWeightFormatError(str(exc)) from exc
        records[mesh] = record
    if not records:
        raise SkinWeightFormatError('weight file contains no mesh data')
    return records


def decodeWeightFileDataF(raw):
    """把 JSON 載入後的原始 dict 解碼成 ``{mesh: SkinWeightRecord}``。"""
    if not isinstance(raw, dict):
        raise SkinWeightFormatError('top-level JSON must be an object')
    if not raw:
        raise SkinWeightFormatError('weight file contains no mesh data')
    if 'format' in raw or ('version' in raw and 'meshes' in raw):
        return _decodeV2F(raw)
    return _decodeLegacyF(raw)


def encodeWeightFileDataF(records):
    """把 ``{mesh: SkinWeightRecord}`` 或 record 清單編碼成新版 dict。"""
    if isinstance(records, dict):
        items = records.items()
    else:
        items = []
        for record in records:
            if not isinstance(record, SkinWeightRecord):
                raise SkinWeightFormatError('record list must contain SkinWeightRecord')
            items.append((record.mesh, record))
    meshes = {}
    for mesh, value in items:
        try:
            record = _recordFromValueF(mesh, value)
        except SkinWeightValidationError as exc:
            raise SkinWeightFormatError(str(exc)) from exc
        meshes[record.mesh] = record.toDictF()
    if not meshes:
        raise SkinWeightFormatError('cannot encode empty weight data')
    return {
        'format': FORMAT_NAME,
        'version': FORMAT_VERSION,
        'meshes': meshes,
    }


def encodeWeightFileTextF(records):
    """編碼成緊湊、保留非 ASCII 字元的 UTF-8 JSON 文字。"""
    return json.dumps(
        encodeWeightFileDataF(records),
        ensure_ascii=False,
        separators=(',', ':')) + '\n'


def loadWeightFileF(path):
    """以 UTF-8 讀取 JSON 權重檔並驗證，回傳 ``{mesh: SkinWeightRecord}``。"""
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            raw = json.load(handle)
    except json.JSONDecodeError as exc:
        raise SkinWeightFormatError('invalid JSON: %s' % exc) from exc
    except UnicodeError as exc:
        raise SkinWeightFormatError('file is not valid UTF-8: %s' % exc) from exc
    return decodeWeightFileDataF(raw)


def saveWeightFileF(path, records):
    """以 UTF-8 寫入新版 JSON 權重檔。"""
    text = encodeWeightFileTextF(records)
    with open(path, 'w', encoding='utf-8', newline='\n') as handle:
        handle.write(text)


def _rewriteNameF(name, startAdd, endAdd, inpReplace, outReplace):
    result = '%s%s%s' % (startAdd or '', name, endAdd or '')
    return result.replace(inpReplace or '', outReplace or '')


def rewriteWeightNamesF(
        records,
        mdlStartAdd=None, mdlEndAdd=None, mdlInpReplace=None, mdlOutReplace=None,
        jointStartAdd=None, jointEndAdd=None, jointInpReplace=None, jointOutReplace=None):
    """依欄位改寫 mesh／joint 名稱（與舊匯入修改欄位順序一致）。"""
    rewritten = {}
    for mesh, value in records.items():
        if isinstance(value, SkinWeightRecord):
            record = value
            joints = list(record.joints)
            weights = list(record.weights)
            vertexCount = record.vertexCount
            skinSettings = dict(record.skinSettings)
        else:
            record = _recordFromValueF(mesh, value)
            joints = list(record.joints)
            weights = list(record.weights)
            vertexCount = record.vertexCount
            skinSettings = dict(record.skinSettings)
        newMesh = _rewriteNameF(mesh, mdlStartAdd, mdlEndAdd, mdlInpReplace, mdlOutReplace)
        newJoints = [
            _rewriteNameF(joint, jointStartAdd, jointEndAdd, jointInpReplace, jointOutReplace)
            for joint in joints
        ]
        if not newMesh:
            raise SkinWeightValidationError('mesh name became empty after rename')
        if any(not joint for joint in newJoints):
            raise SkinWeightValidationError(
                '%s: joint name became empty after rename' % newMesh)
        if len(set(newJoints)) != len(newJoints):
            raise SkinWeightValidationError(
                '%s: duplicate joint names after rename' % newMesh)
        rewritten[newMesh] = SkinWeightRecord(
            mesh=newMesh,
            joints=newJoints,
            weights=weights,
            vertexCount=vertexCount,
            skinSettings=skinSettings,
        )
    return rewritten
