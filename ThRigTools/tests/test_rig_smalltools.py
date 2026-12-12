# -*- coding:utf-8 -*-
"""Slice 3：時間／影格換算與 rotate order 的行為契約（重構後仍須成立）。

期望值是 2026-12-12 以 mayapy 2024＋本切片前的程式實測（負數、小數、
超大值、fps 預設都原樣釘住）。UI 只收集參數，算式與字串組裝由抽出的
static 方法負責，這裡直接測那層。
"""
import contextlib
import io
import os
import sys
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

F2T = rig.ThFrameToTime
PANEL = rig.ThUiToolBoxRotateOrder


def captureF(func, *args, **kwargs):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = func(*args, **kwargs)
    return ret, buf.getvalue()


class TestTimeToFrame(unittest.TestCase):
    def test_regression_outputs(self):
        cases = [
            ((0, 0, 0, 0), '0'),
            ((1.0, 24), '151200.0'),   # hour 是 float，整串算式跟著變 float
            ((1, 24), '151200'),
            ((0, 0, 0, -5), '-5'),
            ((0, 0, -1), '-30'),
            ((0, 0, 1, 0, 24), '24'),
            ((0, 0, 1, 0, 0), '0'),
            ((0, 0, 0.5), '15.0'),
            ((0, 0, 1, 0, 23.976), '23.976'),
            ((0, 0, 1, 2, 30, 4), '36'),
            ((1000, 0, 0, 0), '108000000'),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                ret, out = captureF(rig.thTimeToFrameF, *args)
                self.assertIsNone(ret, '維持回傳 None（不改簽名／回傳值）')
                self.assertEqual(out, expected, '輸入 %r → 期望 %r' % (args, expected))

    def test_defaults_and_keywords(self):
        self.assertEqual(captureF(rig.thTimeToFrameF)[1], '0')
        self.assertEqual(captureF(rig.thTimeToFrameF, hour=2, minute=3,
                                  second=4, frame=5)[1], '221525')
        self.assertEqual(F2T.timeToFrameF(0, 0, 1), 30, 'fps 未給時預設 30')
        self.assertEqual(F2T.timeToFrameF(hour=1.0, minute=24), 151200.0)


class TestFrameToTime(unittest.TestCase):
    def test_regression_outputs(self):
        cases = [
            ((0,), '0:0:0:0\n'),
            ((1,), '0:0:0:1\n'),
            ((29,), '0:0:0:29\n'),
            ((30,), '0:0:1:0\n'),
            ((59,), '0:0:1:29\n'),
            ((60,), '0:0:2:0\n'),
            ((3599,), '0:1:59:29\n'),
            ((3600,), '0:2:0:0\n'),
            ((151200,), '1:24:0:0\n'),
            ((24, 24), '0:0:1:0\n'),
            ((-1,), '0:0:0:29\n'),
            ((-31,), '0:0:-1:29\n'),
            ((1.5,), '0:0:0:1.5\n'),
            ((10000000,), '92:35:33:10\n'),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                ret, out = captureF(F2T().toTimeF, *args)
                self.assertIsNone(ret)
                self.assertEqual(out, expected, '輸入 %r → 期望 %r' % (args, expected))

    def test_parts_and_format_are_pure(self):
        self.assertEqual(F2T.frameToPartsF(151200), [1, 24, 0, 0])
        self.assertEqual(F2T.frameToPartsF(3599), [0, 1, 59, 29])
        self.assertEqual(F2T.formatFrameTimeF(151200), '1:24:0:0')
        self.assertEqual(F2T.formatFrameTimeF(30), '0:0:1:0', 'fps 未給時預設 30')
        self.assertEqual(F2T.formatFrameTimeF(-31), '0:0:-1:29')
        self.assertNotIn('\n', F2T.formatFrameTimeF(1))

    def test_round_trip_consistency(self):
        self.assertEqual(F2T.timeToFrameF(1, 24), 151200)
        self.assertEqual(F2T.formatFrameTimeF(F2T.timeToFrameF(1, 24)), '1:24:0:0')
        self.assertEqual(F2T.formatFrameTimeF(F2T.timeToFrameF(0, 0, 2, 0, 24), 24),
                         '0:0:2:0')


class _SceneTestCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)


class TestRotateOrder(_SceneTestCase):
    LABELS = [['xyz', 0], ['yzx', 1], ['zxy', 2], ['xzy', 3], ['yxz', 4], ['zyx', 5]]

    def test_label_enum_mapping_and_maya_enum(self):
        for label, enum in self.LABELS:
            self.assertEqual(PANEL.rotateOrderEnumF(label), enum)
            self.assertEqual(PANEL.rotateOrderLabelF(enum), label)
        self.assertEqual(
            cmds.attributeQuery('rotateOrder', node='persp', listEnum=True)[0].split(':'),
            [label for label, _enum in self.LABELS],
            'Maya 的 rotateOrder enum 順序應與面板字串一致')
        for bad in ('XYZ', '', 'wzy'):
            with self.assertRaises(ValueError):
                PANEL.rotateOrderEnumF(bad)
        with self.assertRaises(ValueError):
            PANEL.rotateOrderLabelF(6)

    def test_apply_to_selection_and_single_undo(self):
        cubeA = h.polyCubeF('cubeA')
        cubeB = h.polyCubeF('cubeB')
        cmds.select([cubeA, cubeB])
        self.assertEqual(PANEL.applyRotateOrderF(cmds.ls(sl=True),
                                                 PANEL.rotateOrderEnumF('zxy')), [])
        h.assertAttrsF([cubeA, cubeB], ['rotateOrder'], [2, 2], message='套用後 ')
        cmds.undo()
        h.assertAttrsF([cubeA, cubeB], ['rotateOrder'], [0, 0], message='一次 undo 後 ')

    def test_shape_reports_error_and_keeps_other_objects(self):
        cube = h.polyCubeF('pCube')
        shape = cmds.listRelatives(cube, s=True)[0]
        errors = PANEL.applyRotateOrderF([cube, shape], 5)
        self.assertEqual([e[0] for e in errors], [shape], '只回報套不上的 shape')
        h.assertAttrsF([cube], ['rotateOrder'], [5], message='transform 仍套用 ')
        cmds.undo()
        h.assertAttrsF([cube], ['rotateOrder'], [0], message='undo 後 ')
        self.assertEqual(PANEL.applyRotateOrderF([], 0), [], '空選取回空清單')


if __name__ == '__main__':
    unittest.main(verbosity=2)
