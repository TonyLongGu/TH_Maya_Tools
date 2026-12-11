# -*- coding:utf-8 -*-
"""行為測試：只挑不碰場景的純函數（字串／時間／列表轉換）。

27 個 assert，每個都寫明「輸入 → 期望值」。
已知 bug（thTimeToFrameF 的 TypeError）已於 2026-11-09 修好，改為驗實際輸出的回歸測試。
"""
import contextlib
import io
import unittest

import thRigToolsFiles.rig as rig


class TestListToMel(unittest.TestCase):
    def test_list_to_mel(self):
        self.assertEqual(rig.thListToMelF(['a', 'b']), '{"a", "b"}',
                         "輸入 ['a','b'] → 期望 '{\"a\", \"b\"}'")
        self.assertEqual(rig.thListToMelF([]), '{}',
                         '輸入 [] → 期望 {}')
        self.assertEqual(rig.thListToMelF([1, 2]), '{1, 2}',
                         '輸入 [1,2] → 期望 {1, 2}')
        self.assertEqual(rig.thListToMelF(['a']), '{"a"}',
                         "輸入 ['a'] → 期望 '{\"a\"}'")


class TestFilterNameList(unittest.TestCase):
    def test_filter_name_list(self):
        data = ['a', 'b', 'ab']
        self.assertEqual(rig.thFilterNameListF(data, 'a'), ['a', 'ab'],
                         "輸入 (['a','b','ab'], 'a') → 期望 ['a','ab']")
        self.assertEqual(rig.thFilterNameListF(data, 'a', mode='no'), ['b'],
                         "輸入 (['a','b','ab'], 'a', 'no') → 期望 ['b']")
        self.assertEqual(rig.thFilterNameListF(['a'], 'zz'), [],
                         "輸入 (['a'], 'zz') → 期望 []")
        self.assertEqual(rig.thFilterNameListF([], 'a'), [],
                         '輸入 ([], "a") → 期望 []')


class TestAverageData(unittest.TestCase):
    def test_average_data(self):
        self.assertEqual(rig.thAverageDataF([1, 3]), [0.25, 0.75],
                         '輸入 [1,3] → 期望 [0.25, 0.75]（比例和為 1）')
        self.assertEqual(rig.thAverageDataF([0, 0]), [0.5, 0.5],
                         '輸入 [0,0]（總和 0）→ 期望 [0.5, 0.5]（平均分配）')
        self.assertEqual(rig.thAverageDataF([]), [],
                         '輸入 [] → 期望 []')
        self.assertEqual(rig.thAverageDataF([1, 1], 2), [1.0, 1.0],
                         '輸入 ([1,1], 2) → 期望 [1.0, 1.0]（max_=2 時等分）')


class TestScaleValueRange(unittest.TestCase):
    def test_scale_value_range(self):
        self.assertEqual(rig.thScaleValueRangeF([1, 2, 4], 8), [2, 4, 8],
                         '輸入 ([1,2,4], 8) → 期望 [2, 4, 8]（最大值縮到 8）')
        self.assertEqual(rig.thScaleValueRangeF([5, 10], 10), [5.0, 10.0],
                         '輸入 ([5,10], 10) → 期望 [5.0, 10.0]')
        self.assertEqual(rig.thScaleValueRangeF([0.5, 1.0], 1.0), [0.5, 1.0],
                         '輸入 ([0.5,1.0], 1.0) → 期望 [0.5, 1.0]')


class TestRemoveStrNum(unittest.TestCase):
    def test_remove_str_num(self):
        self.assertEqual(rig.thRemoveStrNumF('abc_123'), ['abc', '_123'],
                         "輸入 'abc_123' -> 期望 ['abc', '_123']（第二項是實際去掉的字元，含底線）")
        self.assertEqual(rig.thRemoveStrNumF('joint1', isClearHyphen=False), ['joint', '1'],
                         "輸入 ('joint1', isClearHyphen=False) -> 期望 ['joint', '1']")
        self.assertEqual(rig.thRemoveStrNumF('abc_'), ['abc', '_'],
                         "輸入 'abc_' -> 期望 ['abc', '_']")
        self.assertEqual(rig.thRemoveStrNumF('abc_def_12'), ['abc_def', '_12'],
                         "輸入 'abc_def_12' -> 期望 ['abc_def', '_12']")


class TestFullNamespace(unittest.TestCase):
    def test_full_namespace(self):
        self.assertEqual(rig.thGetFullNamespaceF('a:b:c'), 'a:b',
                         "輸入 'a:b:c' → 期望 'a:b'（去掉最末端物件名）")
        self.assertEqual(rig.thGetFullNamespaceF('abc'), '',
                         "輸入 'abc'（無 namespace）→ 期望 ''")
        self.assertEqual(rig.thGetFullNamespaceF('a:b'), 'a',
                         "輸入 'a:b' → 期望 'a'")


class TestPointInTri(unittest.TestCase):
    TRI = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    def test_point_in_triangle(self):
        self.assertTrue(rig._thVlScalePointInTriF((0.25, 0.25), self.TRI),
                        '輸入 (0.25,0.25) 於三角形 → 期望 True（在內）')
        self.assertFalse(rig._thVlScalePointInTriF((0.9, 0.9), self.TRI),
                         '輸入 (0.9,0.9) 於三角形 → 期望 False（在外）')
        self.assertTrue(rig._thVlScalePointInTriF((0.0, 0.0), self.TRI),
                        '輸入頂點 (0,0) → 期望 True（邊界算在內）')


class TestTimeToFrame(unittest.TestCase):
    def test_time_to_frame_output(self):
        """回歸測試（原被 skip 的 TestKnownBug）：core.py:1172 修好後驗實際輸出。

        thTimeToFrameF(hour=1.0, minute=24) → (1.0*60 + 24) * 60 * 30 = 151200.0；
        hour 傳 float，整條算式都是 float，str() 會印成 '151200.0' 而不是 '151200'。
        斷言用實際算出的字串，不假設整數化；函式仍維持回傳 None。
        """
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ret = rig.thTimeToFrameF(1.0, 24)
        self.assertIsNone(ret, '維持回傳 None（不改簽名／不改回傳值）')
        self.assertEqual(buf.getvalue(), '151200.0',
                         '1 小時 24 分、fps 30 → 151200 影格（float 表示）')


if __name__ == '__main__':
    unittest.main(verbosity=2)
