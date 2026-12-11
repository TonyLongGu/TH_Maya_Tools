# -*- coding:utf-8 -*-
"""FK 控制器選取（fk_select.thSelectFkChainF）的行為測試。

測試資料由 ``fk_select_cases``（開發用的案例產生器）建 14 組；預期結果
一律從案例的 ``fkts_ctrl_names``（建立順序）推導，不從被測函式的圖推導。
"""

import unittest

import maya.cmds as cmds

import thRigToolsFiles.fk_select as fk
import thRigToolsFiles.fk_select_cases as cases


def _short(name):
    return name.split(":")[-1]


def _shortSet(names):
    return set(_short(n) for n in names)


class TestFkSelectChain(unittest.TestCase):
    CASES = None

    @classmethod
    def setUpClass(cls):
        cases.thBuildFkSelectTestCasesF()
        cls.CASES = {}
        for root in cmds.ls("FKTS_*", assemblies=True) or []:
            caseId = cmds.getAttr(root + ".fkts_case")
            cls.CASES[caseId] = {
                "root": root,
                "ctrl": cmds.getAttr(root + ".fkts_ctrl_names").split(","),
                "relation": cmds.getAttr(root + ".fkts_relation"),
            }

    @classmethod
    def tearDownClass(cls):
        cases.thRemoveFkSelectTestCasesF()

    # -- helpers ------------------------------------------------------

    def _run(self, first, second, stopAtBranch=None):
        cmds.select([first, second], r=True)
        if stopAtBranch is None:
            return fk.thSelectFkChainF()
        return fk.thSelectFkChainF(stopAtBranch=stopAtBranch)

    def _selected(self):
        return _shortSet(cmds.ls(selection=True) or [])

    def _expect(self, caseId, names):
        return _shortSet(names)

    # -- 往下：從頭選到尾 ------------------------------------------------

    def test_down_selects_whole_chain(self):
        for caseId in ("01", "02", "03", "04", "05", "06", "09", "11", "12", "14"):
            with self.subTest(case=caseId):
                ctrl = self.CASES[caseId]["ctrl"]
                info = self._run(ctrl[0], ctrl[1])
                self.assertEqual(info["direction"], "down")
                self.assertEqual(self._selected(), self._expect(caseId, ctrl))

    def test_up_selects_whole_chain(self):
        for caseId in ("01", "02", "03", "04", "05", "06", "09", "11", "12", "14"):
            with self.subTest(case=caseId):
                ctrl = self.CASES[caseId]["ctrl"]
                info = self._run(ctrl[-1], ctrl[-2])
                self.assertEqual(info["direction"], "up")
                self.assertEqual(self._selected(), self._expect(caseId, ctrl))

    # -- 只選方向那一半 --------------------------------------------------

    def test_down_from_middle_stops_above(self):
        ctrl = self.CASES["01"]["ctrl"]
        info = self._run(ctrl[2], ctrl[3])          # ctrl_03 → ctrl_04
        self.assertEqual(info["direction"], "down")
        self.assertEqual(self._selected(), self._expect("01", ctrl[2:]))

    def test_up_from_middle_stops_below(self):
        ctrl = self.CASES["01"]["ctrl"]
        info = self._run(ctrl[4], ctrl[3])          # ctrl_05 → ctrl_04
        self.assertEqual(info["direction"], "up")
        self.assertEqual(self._selected(), self._expect("01", ctrl[:5]))

    # -- 三種關係都要吃得下 ----------------------------------------------

    def test_constraint_chain_is_followed(self):
        ctrl = self.CASES["04"]["ctrl"]
        info = self._run(ctrl[0], ctrl[1])
        self.assertEqual(self._selected(), self._expect("04", ctrl))

    def test_offset_parent_matrix_chain_is_followed(self):
        ctrl = self.CASES["05"]["ctrl"]
        info = self._run(ctrl[-1], ctrl[-2])
        self.assertEqual(info["direction"], "up")
        self.assertEqual(self._selected(), self._expect("05", ctrl))

    def test_mixed_chain_is_followed(self):
        ctrl = self.CASES["06"]["ctrl"]
        info = self._run(ctrl[0], ctrl[1])
        self.assertEqual(self._selected(), self._expect("06", ctrl))

    # -- 例外與邊界 ------------------------------------------------------

    def test_flat_group_has_no_fk_relation(self):
        ctrl = self.CASES["07"]["ctrl"]
        cmds.select([ctrl[0], ctrl[1]], r=True)
        with self.assertRaises(ValueError):
            fk.thSelectFkChainF()

    def test_requires_exactly_two_controls(self):
        ctrl = self.CASES["01"]["ctrl"]
        cmds.select([ctrl[0]], r=True)
        with self.assertRaises(RuntimeError):
            fk.thSelectFkChainF()
        cmds.select([ctrl[0], ctrl[1], ctrl[2]], r=True)
        with self.assertRaises(RuntimeError):
            fk.thSelectFkChainF()

    def test_unrelated_controls_raise(self):
        a = self.CASES["01"]["ctrl"][0]
        b = self.CASES["02"]["ctrl"][0]
        cmds.select([a, b], r=True)
        with self.assertRaises(ValueError):
            fk.thSelectFkChainF()

    def test_branch_tree_down(self):
        ctrl = self.CASES["08"]["ctrl"]
        info = self._run(ctrl[0], ctrl[1])
        self.assertEqual(info["direction"], "down")
        self.assertEqual(self._selected(), self._expect("08", ctrl))

    def test_branch_tree_up_stops_before_fork_by_default(self):
        ctrl = self.CASES["08"]["ctrl"]
        # 預設 stopAtBranch=True：手指尖往上，遇到「手掌有 3 個子控制器」就停
        info = self._run(ctrl[6], ctrl[3])
        self.assertEqual(info["direction"], "up")
        self.assertEqual(self._selected(),
                         self._expect("08", [ctrl[6], ctrl[3]]))

    def test_branch_tree_up_can_cross_fork_when_asked(self):
        ctrl = self.CASES["08"]["ctrl"]
        info = self._run(ctrl[6], ctrl[3], stopAtBranch=False)
        self.assertEqual(self._selected(),
                         self._expect("08", [ctrl[6], ctrl[3], ctrl[2],
                                             ctrl[1], ctrl[0]]))
        # 另一根指節（index 5）往上，不該混到 index 6
        info = self._run(ctrl[5], ctrl[2], stopAtBranch=False)
        self.assertEqual(self._selected(),
                         self._expect("08", [ctrl[5], ctrl[2], ctrl[1], ctrl[0]]))

    def test_body_branch_is_not_crossed_by_default(self):
        """手臂鏈掛在身體控制器下時，往上選不可以把身體選進來。"""
        body = cmds.circle(n="T_BODY", ch=False, nr=(0, 0, 1))[0]
        armA = []
        armB = []
        try:
            cmds.xform(body, ws=True, t=(0, 0, 60))
            prev = body
            for i in range(2):
                c = cmds.circle(n="T_ARM_A_%02d" % (i + 1), ch=False,
                                nr=(0, 0, 1))[0]
                cmds.xform(c, ws=True, t=(0, 0, 58 - i * 2))
                cmds.parent(c, prev, r=False)
                armA.append(c)
                prev = c
            c = cmds.circle(n="T_ARM_B_01", ch=False, nr=(0, 0, 1))[0]
            cmds.xform(c, ws=True, t=(3, 0, 60))
            cmds.parent(c, body, r=False)
            armB.append(c)

            cmds.select([armA[1], armA[0]], r=True)
            info = fk.thSelectFkChainF()          # 預設 stopAtBranch=True
            self.assertEqual(info["direction"], "up")
            self.assertEqual(self._selected(), _shortSet(armA))

            cmds.select([armA[1], armA[0]], r=True)
            fk.thSelectFkChainF(stopAtBranch=False)
            self.assertEqual(self._selected(), _shortSet(armA + [body]))
        finally:
            cmds.delete(armA + armB + [body])

    def test_dual_chain_does_not_cross(self):
        ctrl = self.CASES["10"]["ctrl"]
        left, right = ctrl[:7], ctrl[7:]
        info = self._run(left[0], left[1])
        self.assertTrue(self._selected().issubset(self._expect("10", left)))
        self.assertEqual(self._selected(), self._expect("10", left))
        info = self._run(right[-1], right[-2])
        self.assertEqual(info["direction"], "up")
        self.assertEqual(self._selected(), self._expect("10", right))

    def test_ik_controls_are_not_in_fk_chain(self):
        ctrl = self.CASES["13"]["ctrl"]
        fkCtrls = ctrl[:7]
        info = self._run(fkCtrls[0], fkCtrls[1])
        self.assertEqual(self._selected(), self._expect("13", fkCtrls))

    def test_hidden_and_locked_controls_are_included(self):
        ctrl = self.CASES["11"]["ctrl"]
        self._run(ctrl[0], ctrl[1])
        selected = self._selected()
        self.assertIn(_short(ctrl[2]), selected)     # 隱藏
        self.assertIn(_short(ctrl[4]), selected)     # 鎖定

    def test_namespaced_controls(self):
        ctrl = self.CASES["12"]["ctrl"]
        self._run(ctrl[0], ctrl[1])
        self.assertEqual(self._selected(), self._expect("12", ctrl))
        self.assertTrue(cmds.objExists("charA:FKTS_12_ctrl_01"))

    # -- 骨架 / FP 關節不可被當成控制器 ----------------------------------

    def test_skeleton_and_fp_joints_are_not_controls(self):
        for node in ("FKTS_01_ctrl_01_FP_joint1", "FKTS_01_skel_01",
                     "FKTS_01_skel_04"):
            with self.subTest(node=node):
                self.assertFalse(fk.thIsFkControlF(node))
        self.assertTrue(fk.thIsFkControlF("FKTS_01_ctrl_04"))
        # joint 型控制器（案例 11 第 4 顆）要算控制器
        self.assertTrue(fk.thIsFkControlF("FKTS_11_ctrl_04"))

    def test_result_contains_no_joints(self):
        ctrl = self.CASES["01"]["ctrl"]
        self._run(ctrl[0], ctrl[1])
        for node in cmds.ls(selection=True) or []:
            self.assertNotEqual(cmds.nodeType(node), "joint", node)


if __name__ == "__main__":
    unittest.main(verbosity=2)
