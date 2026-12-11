# fk_select — FK 控制器鏈選取（可 import，無 UI）

沿 FK 層級，把跟目前兩顆選取控制器同一條鏈、同一方向的控制器一次選起來。
已經做成獨立模組，不掛 UI、不改安裝腳本，直接 import 就能用。

| 項目 | 值 |
|---|---|
| 模組 | `thRigToolsFiles.fk_select` |
| 檔案 | `ThRigTools\thRigToolsFiles\fk_select.py`（328 行） |
| 進入點 | `thSelectFkChainF()`、`thGetFkChainF()` |
| UI | 無（沒 shelf 按鈕、沒接 `ThUiMain`） |
| 案例產生器 | `thRigToolsFiles/fk_select_cases.py`（開發驗證用，不屬本模組） |
| 測試 | `ThRigTools\tests\test_fk_select.py`（20 個；全套 34 個） |

## 載入

Maya Script Editor：

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.fk_select as fk
```

已經載入過、檔案又改過時要重載：

```python
import importlib, thRigToolsFiles.fk_select as fk
importlib.reload(fk)
```

## 用法一：直接對場景選取動手（最常用）

```python
# 先點起點控制器，再加選方向上的第二顆，然後執行
info = fk.thSelectFkChainF()
print(info["direction"], len(info["controls"]))
```

- 先選「起點」→ 第二顆在它下層 → **往尾端**全選。
- 先選「尾端」→ 第二顆在它上層 → **往根端**全選。
- 執行後場景選取會換成整條鏈（`controls` 的內容），並回傳結果 dict。

## 用法二：只查不動選取

```python
info = fk.thGetFkChainF("L_hand_ctrl", "L_arm_ctrl")
```

回傳值（兩種用法相同）：

| key | 內容 |
|---|---|
| `direction` | `"down"`（往尾端）或 `"up"`（往根端） |
| `start` | 先選的起點控制器 |
| `aim` | 用來判斷方向的第二顆 |
| `scope` | 兩顆共同所屬的最頂層 transform（不會跨出這個範圍） |
| `controls` | 該方向上的控制器，已依層級排序（`up` 時由尾往根） |

## 判定規則

- **方向**：只看第二顆在起點的上面還是下面，不看位移、不看命名。
- **關係**：DAG 父子、`parentConstraint`、`offsetParentMatrix` 連線三種都算同一條 FK 鏈
  （會穿過 `multMatrix` 這類工具節點找驅動端）。所以 parent 型、約束型、OPM 連線型綁法都通。
- **跳過中繼**：沒有形狀的純 group 自動穿過，不會停在 group 上。
- **只選控制器**：骨架關節（被約束／OPM 驅動）、FP 關節（父節點是控制器）、
  無形狀 group 都不算控制器；`locator`、`joint` 型控制器只要符合規則仍算。
- **分叉**：`stopAtBranch=True`（預設）往根端走時，遇到「有兩個以上控制器子節點」的節點就停住，
  避免從手臂選到身體控制器；要一路選到底傳 `stopAtBranch=False`。
- **範圍**：兩顆必須在同一個頂層 transform 底下，不會跨角色。

## 會 raise 的情況

| 情況 | 例外 |
|---|---|
| 選取不是剛好兩顆 | `RuntimeError` |
| 節點不存在、或不是控制器 | `ValueError` |
| 兩顆是同一顆 | `ValueError` |
| 兩顆沒有 FK 關係（不同鏈、扁平群組） | `ValueError` |
| 兩顆不在同一頂層群組下 | `ValueError` |

## 已知限制

1. 分叉判定只看「父層有 2 個以上控制器子節點」。角色只有單線（例如身體只掛一條手臂）時不會觸發，
   仍會一路往根端選。
2. 手臂鏈頂端若還有單一子節點的肩膀控制器，預設會一起選到肩膀（它不構成兩個子節點的分叉）。
3. IK handle、pole vector、IK/FK 切換控制器不在 FK 鏈上，不會被選進來。它們若有曲線形狀，
   `thIsFkControlF()` 仍會視為控制器（與其他控制器混選時因為沒有層級關係而 raise），
   但不會被鏈選取拉進來。
4. 每次執行都重建一次關係圖（14 組案例實測 0.6 秒內）；大角色尚未做效能測試。
5. 除了變更選取，不會修改場景。

## 驗證方式

```powershell
$env:MAYA_SKIP_USERSETUP_PY="1"
& mayapy ThRigTools\tests\run_tests.py
```

預期結尾：`SUMMARY  tests=34 ok=34 fail=0 error=0 skip=0  status=PASS`、exit 0。

## 為什麼放在這裡

- **程式**：`thRigToolsFiles\` 是既有的單檔模組層（`dd.py`、`removed_tool.py` 同層），
  Maya 的 `sys.path` 已含 `ThRigTools`，不必改三支安裝腳本、不必動 `ThUiMain`。
- **案例產生器拆到 `fk_select_cases.py`**：14 組測試場景是驗證資產，不是功能，
  留在公開模組裡會讓工具多扛 700 行與 `json`／`os` 依賴。公開模組維持 328 行。
- **文件**：`docs\tools\`（工具說明）＋ `docs\FK_SELECT_TESTCASES.md`（案例規格）。
- **之後要接 UI**：`ThUiMain` 加一顆按鈕、按鈕內呼叫 `thSelectFkChainF()` 即可，模組本身不用改。
