# -*- coding:utf-8 -*-
"""Slice 14：LiveLink／ARKit「收包 → 解析 → 套到 ctrl」的行為契約。

期望值是 2026-12-12 以 mayapy 2024 實測本切片前的封包格式與 ctrl 對應：
41 bytes 標頭＋4 bytes big-endian 名稱長度＋名稱＋17 bytes＋61 個 big-endian
float；`_bsDict` 是 Apple ARKit 的 61 通道順序（0–51 表情、52–60 頭／眼）。
測試不連 iPhone、不需要真的開關連線：壞包用假 payload，socket 只測生命週期。
"""
import os
import socket
import struct
import sys
import threading
import time
import unittest

import maya.cmds as cmds

import thRigToolsFiles.rig as rig

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
if TESTS_DIR not in sys.path:
    sys.path.insert(0, TESTS_DIR)
import rig_harness as h  # noqa: E402

LL = rig.ThLiveLinkFace
ATTR_LIST = rig.ThEditArkit.attrTongueList

# 測試會改到的 class 參數；每個 test 結束都要還原，避免污染其他測試。
STATE_KEYS = (
    'namespace', 'isApp', 'port', 'th', 'serverSocket', 'callbackId',
    'isTongue', 'appAttrList', 'ctrlHead', 'headPitchAxis', 'headYawAxis',
    'headRollAxis', 'headPitchDir', 'headYawDir', 'headRollDir', 'headScale',
    'arkitData', 'expression', 'doExpression', 'animData', 'startExpression',
    'endExpression', 'ignoreExpressionValue')


def payloadF(values, name=b'Test iPhone'):
    """組一包模擬的 LiveLink Face UDP payload（格式同真機）。"""
    if len(values) != 61:
        raise ValueError('payload 固定 61 個 float')
    return (b'\x00' * 41 + struct.pack('!i', len(name)) + name
            + b'\x00' * 17 + struct.pack('!61f', *values))


def channelValuesF(scale=128.0):
    """61 個互不相同的通道值；/128 在 float32 可精確表示。"""
    return [i / scale for i in range(61)]


def readerThreadsF():
    """目前存活的 LiveLink 讀包執行緒。"""
    return [t for t in threading.enumerate() if t.name == LL.__name__]


def waitForF(predicate, timeout=3.0, interval=0.02):
    """輪詢 predicate 直到成立；逾時回傳 False。"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if predicate():
            return True
        time.sleep(interval)
    return predicate()


def faceCtrlValuesF():
    """讀回 52 個表情 ctrl 的 tx（順序同 ATTR_LIST）。"""
    return {n: cmds.getAttr(n + '_ARKIT_ctrl.tx') for n in ATTR_LIST}


class _LiveLinkCase(unittest.TestCase):
    def setUp(self):
        h.newSceneF()
        self.addCleanup(cmds.file, new=True, force=True)
        self._state = {k: getattr(LL, k) for k in STATE_KEYS}
        self.addCleanup(self._restoreF)
        self.addCleanup(self._teardownF)

    def _teardownF(self):
        """測試中途失敗也不留執行緒與 timeChanged 回調。"""
        if LL.callbackId:
            try:
                rig.om2.MMessage.removeCallback(LL.callbackId)
            except Exception:  # noqa: BLE001 回調可能已被 Maya 清掉
                pass
            LL.callbackId = None
        LL._stopThreadF()

    def _restoreF(self):
        LL._stopThreadF()
        for key, value in self._state.items():
            setattr(LL, key, value)

    def setupApplyF(self, isTongue=True):
        """建立 ARKit rig，並把套用函式需要的參數設成固定值。"""
        h.arkitRigF()
        LL.namespace = ''
        LL.isTongue = isTongue
        LL.appAttrList = ATTR_LIST if isTongue else rig.ThEditArkit.attrList
        LL.expression = []
        LL.doExpression = []
        LL.animData = {}
        LL.ctrlHead = None
        return LL.appAttrList


class TestParsePacket(_LiveLinkCase):
    def test_parses_61_big_endian_floats(self):
        values = channelValuesF()
        parsed = LL.parsePacketF(payloadF(values))
        self.assertIsNotNone(parsed)
        self.assertEqual(len(parsed), 61)
        for got, expected in zip(parsed, values):
            self.assertAlmostEqual(got, expected, places=6)

    def test_name_length_sets_data_offset(self):
        values = channelValuesF()
        short = LL.parsePacketF(payloadF(values, b''))
        long = LL.parsePacketF(payloadF(values, b'A' * 40))
        self.assertEqual(tuple(short), tuple(long))
        self.assertAlmostEqual(short[0], values[0], places=6)

    def test_truncated_packet_returns_none(self):
        payload = payloadF(channelValuesF(), b'Device')
        dataStart = 45 + len(b'Device') + 17
        for cut in (0, 40, 44, 45, dataStart, dataStart + 1, dataStart + 243):
            self.assertIsNone(LL.parsePacketF(payload[:cut]), 'cut={}'.format(cut))

    def test_negative_name_length_returns_none(self):
        payload = bytearray(payloadF(channelValuesF()))
        payload[41:45] = struct.pack('!i', -1)
        self.assertIsNone(LL.parsePacketF(bytes(payload)))

    def test_trailing_bytes_are_ignored(self):
        """多收幾個 bytes 不該讓整包被丟掉（原本會 unpack 失敗斷線）。"""
        payload = payloadF(channelValuesF()) + b'\x00\x01'
        parsed = LL.parsePacketF(payload)
        self.assertIsNotNone(parsed)
        self.assertAlmostEqual(parsed[60], 60 / 128.0, places=6)


class TestChannelMap(_LiveLinkCase):
    def test_bs_dict_is_apple_arkit_order(self):
        self.assertEqual(len(LL._bsDict), 61)
        self.assertEqual(sorted(LL._bsDict.values()), list(range(61)))
        self.assertEqual(LL._bsDict['eyeBlinkLeft'], 0)
        self.assertEqual(LL._bsDict['jawOpen'], 17)
        self.assertEqual(LL._bsDict['tongueOut'], 51)
        self.assertEqual(LL._bsDict['headYaw'], 52)
        self.assertEqual(LL._bsDict['headPitch'], 53)
        self.assertEqual(LL._bsDict['headRoll'], 54)
        self.assertEqual(LL._bsDict['rightEyeRoll'], 60)

    def test_every_face_attr_has_a_channel(self):
        missing = [n for n in ATTR_LIST if n not in LL._bsDict]
        self.assertEqual(missing, [])
        for name in ATTR_LIST:
            self.assertIn(LL._bsDict[name], range(52))


class TestApplyArkitData(_LiveLinkCase):
    def test_all_face_ctrls_receive_mapped_values(self):
        attrs = self.setupApplyF()
        values = channelValuesF(100.0)
        LL.applyArkitDataF(values)
        got = faceCtrlValuesF()
        for name in attrs:
            self.assertAlmostEqual(got[name], values[LL._bsDict[name]], places=6,
                                   msg='{}.tx'.format(name))
        # 固定幾個通道（不從 _bsDict 推），對應表改壞時才抓得到
        self.assertAlmostEqual(got['eyeBlinkLeft'], values[0], places=6)
        self.assertAlmostEqual(got['jawOpen'], values[17], places=6)
        self.assertAlmostEqual(got['mouthSmileLeft'], values[23], places=6)
        self.assertAlmostEqual(got['tongueOut'], values[51], places=6)

    def test_without_tongue_only_attr_list_is_set(self):
        attrs = self.setupApplyF(isTongue=False)
        values = channelValuesF(100.0)
        LL.applyArkitDataF(values)
        self.assertNotIn('tongueOut', attrs)
        got = faceCtrlValuesF()
        for name in attrs:
            self.assertAlmostEqual(got[name], values[LL._bsDict[name]], places=6)
        # 舌頭 ctrl 仍存在，但不該被這條路徑改到
        self.assertEqual(cmds.getAttr('tongueOut_ARKIT_ctrl.tx'), 0.0)

    def test_head_ctrl_uses_axis_dir_and_scale(self):
        self.setupApplyF()
        head = cmds.spaceLocator(name='liveLinkHead_ctrl')[0]
        LL.ctrlHead = head
        LL.headPitchAxis, LL.headYawAxis, LL.headRollAxis = 'x', 'y', 'z'
        LL.headPitchDir, LL.headYawDir, LL.headRollDir = -45, -45, -45
        LL.headScale = 1.2
        values = channelValuesF(100.0)
        values[LL._bsDict['headPitch']] = 0.5
        values[LL._bsDict['headYaw']] = 0.25
        values[LL._bsDict['headRoll']] = 0.125
        bsData, headData = LL.applyArkitDataF(values)
        self.assertEqual(sorted(headData), [head + '.rx', head + '.ry', head + '.rz'])
        self.assertAlmostEqual(cmds.getAttr(head + '.rx'), 0.5 * (-45 * 1.2), places=6)
        self.assertAlmostEqual(cmds.getAttr(head + '.ry'), 0.25 * (-45 * 1.2), places=6)
        self.assertAlmostEqual(cmds.getAttr(head + '.rz'), 0.125 * (-45 * 1.2), places=6)
        self.assertAlmostEqual(bsData['headPitch'], 0.5, places=6)

    def test_expression_offset_is_applied(self):
        self.setupApplyF()
        # jawOpen 依 mouthSmileLeft 到達 0.5 後最多加 0.25
        LL.doExpression = [[['jawOpen', 0.25], [['mouthSmileLeft', 0.5, 1.0]]]]
        values = [0.0] * 61
        values[LL._bsDict['jawOpen']] = 0.1
        values[LL._bsDict['mouthSmileLeft']] = 0.5
        bsData, _headData = LL.applyArkitDataF(values)
        self.assertAlmostEqual(bsData['jawOpen'], 0.35, places=6)
        self.assertAlmostEqual(cmds.getAttr('jawOpen_ARKIT_ctrl.tx'), 0.35, places=6)

    def test_set_anim_records_face_and_head_at_current_time(self):
        self.setupApplyF()
        head = cmds.spaceLocator(name='liveLinkHead_ctrl')[0]
        LL.ctrlHead = head
        LL.arkitData = tuple(channelValuesF(100.0))
        cmds.currentTime(7)
        LL.setAnimF()
        record = LL.animData[7]
        self.assertAlmostEqual(record['face']['jawOpen'],
                               LL.arkitData[LL._bsDict['jawOpen']], places=6)
        self.assertIn(head + '.rx', record['head'])
        # applyArkitDataF 自己不記時間軸
        LL.animData = {}
        LL.applyArkitDataF(LL.arkitData)
        self.assertEqual(LL.animData, {})


class TestStartStop(_LiveLinkCase):
    def test_missing_rig_only_warns(self):
        before = h.sceneSnapshotF()
        with h.captureMayaOutputF() as cap:
            started = LL.appF(22222, '', 1, True)
        self.assertFalse(started)
        self.assertFalse(LL.isApp)
        self.assertIsNone(LL.th)
        self.assertIsNone(LL.serverSocket)
        self.assertEqual(readerThreadsF(), [])
        self.assertEqual(h.sceneSnapshotF(), before, '沒有 ARKit rig 時不該改場景')
        # cmdFileOutput 以本機編碼寫入，這裡只確認真的有 warning（中文在 cp950 會變亂碼）
        self.assertIn('Warning', cap['text'])

    def test_duplicate_start_keeps_one_reader(self):
        LL.port = 0
        self.assertTrue(LL._startThreadF())
        first = LL.th
        self.assertTrue(first.is_alive())
        self.assertTrue(LL._startThreadF())
        self.assertIsNot(LL.th, first)
        self.assertFalse(first.is_alive(), '第二次 start 要收掉第一條執行緒')
        self.assertEqual(len(readerThreadsF()), 1)
        self.assertTrue(LL.isApp)
        self.assertTrue(LL.th.daemon)

    def test_stop_is_reentrant(self):
        LL.port = 0
        self.assertTrue(LL._startThreadF())
        LL._stopThreadF()
        self.assertEqual(readerThreadsF(), [])
        self.assertIsNone(LL.serverSocket)
        self.assertFalse(LL.isApp)
        LL._stopThreadF()  # 第二次不該拋錯
        self.assertEqual(readerThreadsF(), [])

    def test_stop_does_not_hang(self):
        LL.port = 0
        self.assertTrue(LL._startThreadF())
        startedAt = time.time()
        LL._stopThreadF()
        self.assertLess(time.time() - startedAt, LL._joinTimeoutSec + 0.5,
                        'stop 不該等滿 socket timeout')
        self.assertEqual(readerThreadsF(), [])

    def test_reads_udp_packet_into_arkit_data(self):
        LL.port = 0
        self.assertTrue(LL._startThreadF())
        port = LL.serverSocket.getsockname()[1]
        values = channelValuesF()
        sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sender.sendto(payloadF(values), ('127.0.0.1', port))
        finally:
            sender.close()
        self.assertTrue(waitForF(lambda: tuple(LL.arkitData) == tuple(
            struct.unpack('!61f', struct.pack('!61f', *values)))))
        self.assertTrue(LL.isApp)

    def test_bad_packet_does_not_kill_reader(self):
        LL.port = 0
        self.assertTrue(LL._startThreadF())
        port = LL.serverSocket.getsockname()[1]
        values = channelValuesF()
        sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sender.sendto(b'\x00' * 10, ('127.0.0.1', port))  # 壞包
            time.sleep(0.2)  # 讓壞包被處理；讀包執行緒若死掉這裡就會變 0
            self.assertEqual(len(readerThreadsF()), 1)
            sender.sendto(payloadF(values), ('127.0.0.1', port))
        finally:
            sender.close()
        expected = struct.unpack('!61f', struct.pack('!61f', *values))
        self.assertTrue(waitForF(lambda: tuple(LL.arkitData) == expected),
                        '壞包之後仍要能收到下一包')


class TestAppWithRig(_LiveLinkCase):
    def test_port_in_use_returns_false(self):
        h.arkitRigF()
        blocker = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            if not hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
                self.skipTest('此平台無法獨佔 UDP port')
            blocker.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            blocker.bind(('', 0))
        except OSError:
            blocker.close()
            self.skipTest('無法獨佔 UDP port')
        try:
            LL.port = blocker.getsockname()[1]
            with h.captureMayaOutputF() as cap:
                started = LL.appF(None, '', 1, True)
            self.assertFalse(started)
            self.assertFalse(LL.isApp)
            self.assertIsNone(LL.th)
            self.assertIsNone(LL.serverSocket)
            self.assertEqual(readerThreadsF(), [])
            self.assertIn('Warning', cap['text'])
        finally:
            blocker.close()

    def test_app_then_end_without_iphone(self):
        h.arkitRigF()
        LL.port = 0
        LL.expression = []  # 這條測 socket→ctrl 的值，不疊加表達式
        self.assertTrue(LL.appF(None, '', 1, True))
        self.assertTrue(LL.isApp)
        self.assertEqual(len(readerThreadsF()), 1)
        port = LL.serverSocket.getsockname()[1]
        sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sender.sendto(payloadF([0.5] * 61), ('127.0.0.1', port))
        finally:
            sender.close()
        self.assertTrue(waitForF(lambda: tuple(LL.arkitData) == (0.5,) * 61))
        LL.setAnimF()
        self.assertAlmostEqual(cmds.getAttr('jawOpen_ARKIT_ctrl.tx'), 0.5, places=6)
        # 重複 start（公開入口）也不能留下第二條執行緒
        self.assertTrue(LL.appF(None, '', 1, True))
        self.assertEqual(len(readerThreadsF()), 1, '重複 start 只能有一條讀包執行緒')
        port = LL.serverSocket.getsockname()[1]
        sender = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sender.sendto(payloadF([0.25] * 61), ('127.0.0.1', port))
        finally:
            sender.close()
        self.assertTrue(waitForF(lambda: tuple(LL.arkitData) == (0.25,) * 61),
                        '重啟後的 socket 仍要收到資料')
        LL.endF()
        self.assertFalse(LL.isApp)
        self.assertIsNone(LL.th)
        self.assertIsNone(LL.serverSocket)
        self.assertIsNone(LL.callbackId)
        self.assertEqual(readerThreadsF(), [])


if __name__ == '__main__':
    unittest.main()
