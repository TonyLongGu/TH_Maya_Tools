# -*- coding:utf-8 -*-
r"""時間／影格換算（TimeFrameConvert）純核心。

用途
----
把「時：分：秒：影格」與總影格數互換，供 ``thTimeFrameConvertUI.py`` 與其他
程式直接呼叫。換算公式與舊版 ``ThFrameToTime``／``thTimeToFrameF`` 相同：
``frame = (((hour * 60 + minute) * 60) + second) * fps + frame + addFrame``；
影格轉時間回傳 ``[hour, minute, second, 餘格]``。

用法
----
Script Editor（Python）::

    import sys
    sys.path.insert(0, r"<repo>\ThRigTools")
    import thRigToolsFiles.thTimeFrameConvert as tfc

    tfc.thTimeToFrameF(hour=1, minute=24)           # -> 151200
    result = tfc.thTimeToFrameResultF(hour=1, minute=24)
    result['status'], result['frame'], result['message']

    result = tfc.thFrameToTimeF(151200)             # fps 預設 30
    result['status'], result['parts'], result['text']
    # text = '1:24:0:0'；parts = [1, 24, 0, 0]

不做的事
--------
* 不輸出 stdout：新核心只回傳數值或可測試的結果 dict（含 ``status``／
  ``ok``／``message``）；舊 rig 介面的 stdout 行為留在原本的 facade。
* 不 import ``rig``／Qt，也不操作 Maya 場景、不新增節點、不改歷史。
* 不改舊 facade 的邊界行為（負數、小數、fps 預設 30 等）；本模組的公開入口會
  驗證有限數值與 ``fps > 0``，舊 facade 則呼叫內部的逐字相容換算函式。
"""

from __future__ import annotations

import math

try:  # 以套件成員載入（建議）
    from .i18n import tr
except ImportError:  # 以頂層模組載入（sys.path 指到 thRigToolsFiles）
    from thRigToolsFiles.i18n import tr

__version__ = "1.0"

#: 兩邊換算共用的預設 FPS
DEFAULT_FPS = 30

__all__ = [
    'thTimeToFrameF',
    'thTimeToFrameResultF',
    'thFrameToTimeF',
    'DEFAULT_FPS',
]


# ---------------------------------------------------------------- 內部換算（逐字相容舊版）

def _timeToFrameValueF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0):
    """舊版 ``ThFrameToTime.timeToFrameF`` 的逐字換算（不驗證、不輸出）。

    int／float 混用時回傳型別與舊版相同（例如 hour=1.0 會得到 151200.0）。
    """
    minute = (hour * 60) + minute
    second = (minute * 60) + second
    frame = (second * fps) + frame
    return frame + addFrame


def _framePartsValueF(frame, fps=30):
    """舊版 ``ThFrameToTime.frameToPartsF`` 的逐字換算（不驗證、不輸出）。"""
    # 餘
    key = frame % fps
    # 秒
    second = int(frame / fps)
    # 分
    minute = 0
    if second >= 60:
        minute = int(second / 60)
        second = second % 60
    # 時
    hour = 0
    if minute >= 60:
        hour = int(minute / 60)
        minute = minute % 60
    return [hour, minute, second, key]


def _formatFrameTimeValueF(frame, fps=30):
    """舊版 ``ThFrameToTime.formatFrameTimeF`` 的逐字格式（不含換行）。"""
    return '{}:{}:{}:{}'.format(*_framePartsValueF(frame, fps))


# ---------------------------------------------------------------- 驗證

def _isFiniteNumberF(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def _isValidFpsF(fps):
    return _isFiniteNumberF(fps) and fps > 0


def _invalidFpsMessageF(fps):
    return tr('time_frame_convert.core.error.invalid_fps_fmt', p0=fps)


def _invalidFrameMessageF(frame):
    return tr('time_frame_convert.core.error.invalid_frame_fmt', p0=frame)


def _invalidTimePartMessageF(name, value):
    return tr('time_frame_convert.core.error.invalid_time_part_fmt',
              p0=name, p1=value)


# ---------------------------------------------------------------- 公開 API

def thTimeToFrameF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0):
    """時間換算成影格數（純計算，不輸出 stdout）。

    回傳與舊版相同算式的數值（int／float 依輸入型別決定）。輸入非有限數值、
    或 ``fps <= 0`` 時丟 ``ValueError``（訊息來自三語 catalog）。
    """
    values = {
        'hour': hour, 'minute': minute, 'second': second,
        'frame': frame, 'fps': fps, 'addFrame': addFrame,
    }
    if not _isValidFpsF(fps):
        raise ValueError(_invalidFpsMessageF(fps))
    for name in ('hour', 'minute', 'second', 'frame', 'addFrame'):
        value = values[name]
        if not _isFiniteNumberF(value):
            raise ValueError(_invalidTimePartMessageF(name, value))
    return _timeToFrameValueF(hour, minute, second, frame, fps, addFrame)


def thTimeToFrameResultF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0):
    """時間換算成影格數的結果 dict（不丟例外、不輸出 stdout）。

    回傳 dict：
      ``status``  ``'ok'``／``'invalid_fps'``／``'invalid_time_part'``
      ``ok``      bool
      ``frame``   換算後影格數（失敗時 ``None``）
      ``text``    ``str(frame)``（失敗時 ``''``）
      ``fps``     傳入的 fps
      ``add_frame`` 傳入的加格數
      ``parts``   原始時間參數 ``[hour, minute, second, frame]``（失敗時 ``[]``）
      ``message`` 三語訊息（成功：時間→影格結果；失敗：錯誤原因）
    """
    if not _isValidFpsF(fps):
        return {
            'status': 'invalid_fps', 'ok': False, 'frame': None, 'text': '',
            'fps': fps, 'add_frame': addFrame, 'parts': [],
            'message': _invalidFpsMessageF(fps),
        }
    values = (
        ('hour', hour), ('minute', minute), ('second', second),
        ('frame', frame), ('addFrame', addFrame),
    )
    for name, value in values:
        if not _isFiniteNumberF(value):
            return {
                'status': 'invalid_time_part', 'ok': False, 'frame': None,
                'text': '', 'fps': fps, 'add_frame': addFrame, 'parts': [],
                'message': _invalidTimePartMessageF(name, value),
            }
    frameValue = _timeToFrameValueF(
        hour, minute, second, frame, fps, addFrame)
    timeText = '{}:{}:{}:{}'.format(hour, minute, second, frame)
    return {
        'status': 'ok',
        'ok': True,
        'frame': frameValue,
        'text': str(frameValue),
        'fps': fps,
        'add_frame': addFrame,
        'parts': [hour, minute, second, frame],
        'message': tr(
            'time_frame_convert.core.message.time_to_frame_fmt',
            p0=timeText, p1=fps, p2=addFrame, p3=frameValue),
    }


def thFrameToTimeF(frame, fps=30):
    """影格數換算成時間的結果 dict（不丟例外、不輸出 stdout）。

    回傳 dict：
      ``status``  ``'ok'``／``'invalid_frame'``／``'invalid_fps'``
      ``ok``      bool
      ``frame``   傳入的影格數
      ``fps``     傳入的 fps
      ``parts``   ``[hour, minute, second, 餘格]``（失敗時 ``[]``）
      ``text``    ``'時:分:秒:餘格'``（失敗時 ``''``）
      ``message`` 三語訊息（成功：影格→時間結果；失敗：錯誤原因）
    """
    if not _isFiniteNumberF(frame):
        return {
            'status': 'invalid_frame', 'ok': False, 'frame': frame,
            'fps': fps, 'parts': [], 'text': '',
            'message': _invalidFrameMessageF(frame),
        }
    if not _isValidFpsF(fps):
        return {
            'status': 'invalid_fps', 'ok': False, 'frame': frame,
            'fps': fps, 'parts': [], 'text': '',
            'message': _invalidFpsMessageF(fps),
        }
    parts = _framePartsValueF(frame, fps)
    text = _formatFrameTimeValueF(frame, fps)
    return {
        'status': 'ok',
        'ok': True,
        'frame': frame,
        'fps': fps,
        'parts': parts,
        'text': text,
        'message': tr(
            'time_frame_convert.core.message.frame_to_time_fmt',
            p0=frame, p1=fps, p2=text),
    }
