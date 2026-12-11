# FK 控制器選取工具 — 測試案例與選取邏輯

對應程式：`ThRigTools/thRigToolsFiles/fk_select.py`（工具本體）
案例產生器：`ThRigTools/thRigToolsFiles/fk_select_cases.py`（開發驗證用）
工具用法：`docs/tools/fk_select.md`
場景副本：`<測試場景>\select_ctrl_fkts.ma`（原始 `select_ctrl.ma` 未被覆蓋）

## 怎麼重建案例

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.fk_select_cases as cases
report = cases.thBuildFkSelectTestCasesF()   # 會先刪掉自己建過的案例再重建
```

回傳報告同時寫到 `%TEMP%\fkts_build_report.json`。刪除只認根節點的 `fkts_generated=1`，不會動 `group1`。

## 每組的固定結構

沿用 `group1` 的規則：

```
<case root>
├ <控制器鏈>  ctrl → ctrl_FP_joint1 → 下一個 ctrl 的中繼 group …
└ <骨架>      skel_01(7) 真骨架，parentConstraint + scaleConstraint 跟隨對應 FP 關節
```

控制器曲線是 2×2 的 XY 平面方框（法線 +Z），與 `group1` 的控制器同型。骨骼間距 2.0。

## 案例表

| # | 根節點 | 控制器關係 | 每層中繼 group | 控制器 | 骨架 | 這組在測什麼 |
|---|---|---|---|---|---|---|
| 01 | `FKTS_01_Parent_3grp` | parent | 3,3,3,3,3,3,3 | 7 | 7 | 基準組，等於 `group1` 的典型三層中繼 group |
| 02 | `FKTS_02_Parent_0grp` | parent | 0×7 | 7 | 7 | 控制器直接掛在上一根骨骼下，沒有中繼 group |
| 03 | `FKTS_03_Parent_VarGrp` | parent | 0,1,2,3,5,1,0 | 7 | 7 | 同一條鏈裡中繼 group 數不一致 |
| 04 | `FKTS_04_Constraint` | parentConstraint | 1×7 | 7 | 7 | 控制器互為兄弟，層級關係只存在於約束節點 |
| 05 | `FKTS_05_Connect_OPM` | offsetParentMatrix 連線 | 1×7 | 7 | 7 | 關係是 `multMatrix` → `offsetParentMatrix` 的屬性連線 |
| 06 | `FKTS_06_Mixed` | 混合 | 2,0,1,0,2,1,0 | 7 | 7 | 同一條鏈前面 parent、中間約束、後面連線 |
| 07 | `FKTS_07_Flat` | 無 | 0×7 | 7 | 7 | 7 顆控制器同一個群組、彼此完全無關 |
| 08 | `FKTS_08_Branch` | parent | 2×7 | 7 | 7 | 分叉樹（1 主幹 + 3 指節 + 1 指尖） |
| 09 | `FKTS_09_RandomNames` | parent | 1,2,1,0,3,1,2 | 7 | 7 | 亂數名（`kx8f2`、`Q7`、`_ctrl`…），中繼 group 也叫 `*_ctrl` |
| 10 | `FKTS_10_DualChain` | 左 parent／右約束 | 2×7（兩側） | 14 | 14 | 一個角色群組下兩條鏈，左右不可互串 |
| 11 | `FKTS_11_HiddenLocked` | parent | 1×7 | 7 | 7 | 隱藏、鎖定、displayType=reference、locator 型與 joint 型控制器 + 誘餌 locator |
| 12 | `FKTS_12_Namespace` | parent | 2×7 | 7 | 7 | 控制器在 `charA:` 命名空間內 |
| 13 | `FKTS_13_IkFk` | parent（FK）+ IK | 1×7 | 10（FK 7＋IK 3） | 7 | FK 鏈旁邊有 IK handle、pole vector、IK/FK 切換控制器 |
| 14 | `FKTS_14_Deep_8grp` | parent | 8×7 | 7 | 7 | 每層 8 個中繼 group 的深層嵌套 |

## 根節點上的答案屬性

| 屬性 | 型別 | 內容 |
|---|---|---|
| `fkts_generated` | long | 1（重建時的刪除依據） |
| `fkts_case` | string | 案例編號 `01`…`14` |
| `fkts_relation` | string | `parent` / `constraint` / `connect` / `mixed` / `flat` / `dual` / `ikfk` |
| `fkts_expected` | long | 從這個根節點選，應該選到的控制器總數 |
| `fkts_expected_skel` | long | 這個案例的骨架關節數（不該被當成控制器） |
| `fkts_expected_fk` | long | 只有案例 13 有：FK 控制器數 7 |
| `fkts_ctrl_names` | string | 預期控制器完整名稱，逗號分隔 |

案例 11 另有一顆 `FKTS_11_decoy_NOT_A_CTRL`，不屬於控制器。

## 選取工具（`thSelectFkChainF`）

```python
import thRigToolsFiles.fk_select as fk
fk.thSelectFkChainF()                  # 用目前選取的兩顆控制器
fk.thGetFkChainF(a, b)                 # 不選取，只取結果 dict
```

- **方向**：先選的那顆是起點。第二顆在它下面 → 往尾端全選；在它上面 → 往根端全選。
- **關係**：parent、parentConstraint、offsetParentMatrix 連線都算同一條 FK 鏈；純 group 中繼會自動跳過。
- **排除**：骨架關節（被約束驅動）、FP 關節（父節點是控制器）、沒有形狀的中繼 group。
- **分叉**：`stopAtBranch=True`（預設）往上遇到「有兩個以上控制器子節點」的節點就停住，
  避免手臂鏈選到身體控制器；要跨越分叉傳 `False`。
- **錯誤**：選取不是剛好兩顆、兩顆沒有 FK 關係、或跨不同頂層群組 → raise。

對應測試：`ThRigTools/tests/test_fk_select.py`（20 個；run_tests.py 全套 34 個）。\n\n完整 API 與限制：docs/tools/fk_select.md。
