# -*- coding:utf-8 -*-
"""TimeFrameConvert 純核心測試（純 Python，不需要 Maya／Qt）。

覆蓋合法值（沿用舊回歸案例）、負數／小數／大數邊界、錯誤訊息、三語 key
所用 placeholder，以及新核心不輸出 stdout、不依賴 stdio 的回傳契約。
舊 rig facade（``rig.thTimeToFrameF``／``rig.ThFrameToTime``）的相容行為由
``test_rig_smalltools.py``、``test_behaviors.py`` 繼續鎖定。
"""
import contextlib
import io
import os
import sys
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
TH_TOOLS_DIR = os.path.dirname(TESTS_DIR)
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

import thRigToolsFiles.thTimeFrameConvert as tfc  # noqa: E402
from thRigToolsFiles.i18n import tr  # noqa: E402


def callWithoutStdoutF(func, *args, **kwargs):
    """呼叫 func 並回傳 (回傳值, stdout 內容)。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = func(*args, **kwargs)
    return ret, buf.getvalue()


class TestCoreModuleContract(unittest.TestCase):

    def test_public_api_and_docstring(self):
        self.assertIsInstance(tfc.__version__, str)
        self.assertTrue(tfc.__version__.strip())
        for name in ('thTimeToFrameF', 'thTimeToFrameResultF', 'thFrameToTimeF'):
            self.assertIn(name, tfc.__all__)
            self.assertTrue(callable(getattr(tfc, name)))
        doc = tfc.__doc__ or ''
        for token in ('用途', '用法', '不做的事'):
            self.assertIn(token, doc)
        self.assertEqual(tfc.DEFAULT_FPS, 30)


class TestTimeToFrameCore(unittest.TestCase):

    def test_valid_values_match_legacy_regression(self):
        cases = [
            ((0, 0, 0, 0), 0),
            ((1.0, 24), 151200.0),
            ((1, 24), 151200),
            ((0, 0, 0, -5), -5),
            ((0, 0, -1), -30),
            ((0, 0, 1, 0, 24), 24),
            ((0, 0, 0.5), 15.0),
            ((0, 0, 1, 0, 23.976), 23.976),
            ((0, 0, 1, 2, 30, 4), 36),
            ((1000, 0, 0, 0), 108000000),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                value, out = callWithoutStdoutF(tfc.thTimeToFrameF, *args)
                self.assertEqual(value, expected)
                self.assertEqual(type(value), type(expected),
                                 'int／float 型別要與舊算式一致')
                self.assertEqual(out, '', '新核心不可輸出 stdout')

    def test_keywords_and_defaults(self):
        self.assertEqual(callWithoutStdoutF(tfc.thTimeToFrameF)[0], 0)
        self.assertEqual(
            callWithoutStdoutF(
                tfc.thTimeToFrameF, hour=2, minute=3, second=4, frame=5)[0],
            221525)

    def test_result_dict_ok(self):
        result, out = callWithoutStdoutF(
            tfc.thTimeToFrameResultF, hour=1, minute=24, second=0, frame=0,
            fps=30, addFrame=4)
        self.assertEqual(out, '')
        self.assertEqual(result['status'], 'ok')
        self.assertTrue(result['ok'])
        self.assertEqual(result['frame'], 151204)
        self.assertEqual(result['text'], '151204')
        self.assertEqual(result['fps'], 30)
        self.assertEqual(result['add_frame'], 4)
        self.assertEqual(result['parts'], [1, 24, 0, 0])
        self.assertEqual(
            result['message'],
            tr('time_frame_convert.core.message.time_to_frame_fmt',
               p0='1:24:0:0', p1=30, p2=4, p3=151204))

    def test_invalid_fps_returns_error_dict_without_stdout(self):
        for fps in (0, 0.0, -30, '30', None, float('nan'), float('inf'), True):
            with self.subTest(fps=fps):
                result, out = callWithoutStdoutF(
                    tfc.thTimeToFrameResultF, hour=1, fps=fps)
                self.assertEqual(out, '')
                self.assertFalse(result['ok'])
                self.assertEqual(result['status'], 'invalid_fps')
                self.assertIsNone(result['frame'])
                self.assertEqual(result['text'], '')
                self.assertEqual(result['parts'], [])
                self.assertEqual(
                    result['message'],
                    tr('time_frame_convert.core.error.invalid_fps_fmt', p0=fps))

    def test_thTimeToFrameF_raises_value_error_with_message(self):
        with self.assertRaises(ValueError) as ctx:
            callWithoutStdoutF(tfc.thTimeToFrameF, hour=1, fps=0)
        self.assertEqual(
            str(ctx.exception),
            tr('time_frame_convert.core.error.invalid_fps_fmt', p0=0))
        with self.assertRaises(ValueError) as ctx:
            callWithoutStdoutF(tfc.thTimeToFrameF, minute='x')
        self.assertEqual(
            str(ctx.exception),
            tr('time_frame_convert.core.error.invalid_time_part_fmt',
               p0='minute', p1='x'))

    def test_invalid_time_parts_report_field_name(self):
        badValues = ('x', None, float('nan'), float('inf'), True)
        for fieldName in ('hour', 'minute', 'second', 'frame', 'addFrame'):
            for bad in badValues:
                kwargs = dict(hour=0, minute=0, second=0, frame=0,
                              fps=30, addFrame=0)
                kwargs[fieldName] = bad
                with self.subTest(field=fieldName, value=bad):
                    result, out = callWithoutStdoutF(
                        tfc.thTimeToFrameResultF, **kwargs)
                    self.assertEqual(out, '')
                    self.assertFalse(result['ok'])
                    self.assertEqual(result['status'], 'invalid_time_part')
                    self.assertIsNone(result['frame'])
                    self.assertEqual(result['parts'], [])
                    self.assertEqual(result['text'], '')
                    self.assertEqual(
                        result['message'],
                        tr('time_frame_convert.core.error.invalid_time_part_fmt',
                           p0=fieldName, p1=bad))
                    with self.assertRaises(ValueError):
                        tfc.thTimeToFrameF(**kwargs)


class TestFrameToTimeCore(unittest.TestCase):

    def test_valid_values_match_legacy_regression(self):
        cases = [
            ((0,), [0, 0, 0, 0], '0:0:0:0'),
            ((1,), [0, 0, 0, 1], '0:0:0:1'),
            ((29,), [0, 0, 0, 29], '0:0:0:29'),
            ((30,), [0, 0, 1, 0], '0:0:1:0'),
            ((59,), [0, 0, 1, 29], '0:0:1:29'),
            ((60,), [0, 0, 2, 0], '0:0:2:0'),
            ((3599,), [0, 1, 59, 29], '0:1:59:29'),
            ((3600,), [0, 2, 0, 0], '0:2:0:0'),
            ((151200,), [1, 24, 0, 0], '1:24:0:0'),
            ((24, 24), [0, 0, 1, 0], '0:0:1:0'),
            ((-1,), [0, 0, 0, 29], '0:0:0:29'),
            ((-31,), [0, 0, -1, 29], '0:0:-1:29'),
            ((1.5,), [0, 0, 0, 1.5], '0:0:0:1.5'),
            ((10000000,), [92, 35, 33, 10], '92:35:33:10'),
        ]
        for args, parts, text in cases:
            with self.subTest(args=args):
                result, out = callWithoutStdoutF(tfc.thFrameToTimeF, *args)
                self.assertEqual(out, '', '新核心不可輸出 stdout')
                self.assertEqual(result['status'], 'ok')
                self.assertTrue(result['ok'])
                self.assertEqual(result['parts'], parts)
                self.assertEqual(result['text'], text)
                self.assertEqual(result['frame'], args[0])
                self.assertEqual(result['fps'], args[1] if len(args) > 1 else 30)

    def test_result_message_and_defaults(self):
        result = callWithoutStdoutF(tfc.thFrameToTimeF, 30)[0]
        self.assertEqual(
            result['message'],
            tr('time_frame_convert.core.message.frame_to_time_fmt',
               p0=30, p1=30, p2='0:0:1:0'))
        self.assertNotIn('\n', callWithoutStdoutF(tfc.thFrameToTimeF, 1)[0]['text'])

    def test_round_trip_consistency(self):
        frame = tfc.thTimeToFrameF(1, 24)
        result = callWithoutStdoutF(tfc.thFrameToTimeF, frame)[0]
        self.assertEqual(result['text'], '1:24:0:0')
        frames24 = tfc.thTimeToFrameF(0, 0, 2, 0, 24)
        self.assertEqual(
            callWithoutStdoutF(tfc.thFrameToTimeF, frames24, 24)[0]['text'],
            '0:0:2:0')

    def test_invalid_frame_returns_error_dict(self):
        for frame in ('abc', None, float('nan'), float('inf'), True):
            with self.subTest(frame=frame):
                result, out = callWithoutStdoutF(
                    tfc.thFrameToTimeF, frame, 30)
                self.assertEqual(out, '')
                self.assertFalse(result['ok'])
                self.assertEqual(result['status'], 'invalid_frame')
                self.assertTrue(result['frame'] is frame or result['frame'] == frame)
                self.assertEqual(result['parts'], [])
                self.assertEqual(result['text'], '')
                self.assertEqual(
                    result['message'],
                    tr('time_frame_convert.core.error.invalid_frame_fmt',
                       p0=frame))

    def test_invalid_fps_returns_error_dict(self):
        for fps in (0, 0.0, -24, '30', None, float('nan'), float('inf'), True):
            with self.subTest(fps=fps):
                result, out = callWithoutStdoutF(
                    tfc.thFrameToTimeF, 30, fps)
                self.assertEqual(out, '')
                self.assertFalse(result['ok'])
                self.assertEqual(result['status'], 'invalid_fps')
                self.assertEqual(result['frame'], 30)
                self.assertEqual(result['parts'], [])
                self.assertEqual(result['text'], '')
                self.assertEqual(
                    result['message'],
                    tr('time_frame_convert.core.error.invalid_fps_fmt', p0=fps))


if __name__ == '__main__':
    unittest.main(verbosity=2)
