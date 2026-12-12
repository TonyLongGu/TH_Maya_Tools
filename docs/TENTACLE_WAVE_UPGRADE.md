# 觸手波動 C1／C2 技術方案（C 階段 0）

> 2026-11-12。本文件只做設計，**沒有改任何程式**。
> 基準：HEAD `898e1c9`、`ThRigTools/thRigToolsFiles/thTentacleWave.py`（891 行）、
> `thTentacleWaveUI.py`（954 行）、`tests/test_tentacle_wave.py`、`tests/test_tentacle_wave_ui.py`。
> 硬條件：`wave*`／`wave2*` 的屬性名、型別、已打的 key 不得失效；載入舊 `.ma` 的行為與現在一致。
>
> **實作狀態（2026-11-12）**：C2 已完成（commit `12a086a`）。C1 甲案（多層，上限 4 層）已完成、
> 留在工作區待驗收。實作與本文件的差異：屬性表改成資料驅動（`MAX_LAYERS` 常數＋`LAYER_FIELDS`
> 迴圈，`_attrDefsF(n)` 產生 1..n 層），降層由新的 `thSetWaveLayersF()` 負責（不刪屬性、只把
> `Enable`／`Amp` 歸零），另外 rebuild 遇到沒有 `_grp3` 的鏈會退回 meta 的控制器清單而不是報錯。
> 同日修正 C2 缺陷：meta 增加 `targetKind`（`control`／`group`／`wave`），rebuild 與改層數
> **沿用原本的驅動目標**，不再從 `thGetWaveChainF` 的 `_grp3` 反推（舊 meta 以「groups 是否
> 等於 controls」反推，仍可讀）。
> 三軸（C3）已實作：每層 `wave*AxisMode`（0＝legacy、1＝三軸），三軸層改用
> `wave*AmpX/Y/Z`＋`wave*PhaseX/Y/Z`（按需建立），切回 legacy 後表達式逐位元回到原樣。

---

## 0. 結論與建議順序

**先 C2（免重跑），再 C1（多層）。** 理由有三個，順序反過來會多做一次白工：

1. C2 的 `rebuild` 是 C1 的前置。C1 要加第 3／4 層的屬性，屬性一增減就牽動「重建」這件事；
   沒有 rebuild，C1 每次調層數都得走「拆掉重掛」的破壞性路徑。
2. C2 是使用者真正會痛的點（改鏈就要重做、還會掉 key），3 小時內可交付、可驗收。
3. C1 會動到 UI（層數控制與第 3／4 層面板），要 L3 截圖；放後面可以單獨出證據包。

另外本輪讀碼發現一件**比預期更關鍵**的事（見 §3）：**掉 key 的兇手不是表達式，是拆除函式把屬性刪掉**。
所以 C2 比原估更省，但它的實作重點在「不要走那條刪除路徑」，不是「重建表達式」。

---

## 1. 現在的表達式怎麼產生

**是，建立時對鏈上每一節各寫幾行，而且把幾何量寫死成常數。**

流程（`thAddTentacleWaveF`，L629–819）：

| 步驟 | 位置 | 做什麼 |
|---|---|---|
| 找鏈 | L666–670 → `thGetWaveChainF` L360–417 | 從 `rootCtrl` 沿 hierarchy 往下：控制器 → 它的 `joint` 子節點 → 往下第一個有 shape 的 transform（＝下一顆控制器）→ 重複。**每一節必須有 `<控制器名>_grp3`**，找不到就停（L393–396），不猜命名。上限 512 節（防環）。 |
| 量距離 | L709–712 | `_chainDistancesF` 用**世界座標**算累積距離，`chainLength` = 全長。注意這一步在動 DAG（建群組）之前做。 |
| 決定軸 | L719–729 | `_chainAxisF` 找鏈的延伸軸；`axis=None` 時 `_autoAxisF` 挑「與鏈垂直、適合上下擺」的軸；`checkAxis=True` 時擋下「軸與鏈平行」（沿鏈軸轉＝扭轉，看不出波）。 |
| 寫表達式 | L436–546 | 逐節產生文字：每一節寫 `float $mNN`（頭尾淡出窗口）＋每層每軸一條 `plug = ... sin(2π·d/len + phase) ...`。**`u` 與 `distance` 是建立當下算好、以 6 位小數寫進字串的常數**。 |
| 寫屬性 | L738 → `_ensureAttrsF` L552–604 | 在 `rootCtrl` 上補齊 15 個 `wave*`／`wave2*` 屬性（見 §2）。 |
| 寫 meta | L789–800 | 在表達式節點上加 `thWaveMeta`（JSON string）：`root／mode／channel／axis／chainAxis／controls／groups／created／driven`。 |

**每節寫死哪些東西**：`u`（正規化距離）、`distance`（實際弧長）、要驅動的 plug 名稱、以及頭尾窗口的 fade 常數 `$fade = 0.12`。
鏈長一變，**所有節的 `u` 都要重算**，所以整個表達式字串必須重寫——這正是「鏈改了要重掛」的來源。

補充（規格上很重要）：
- 表達式**沒有 time 項**，動態只由 `wavePhase`／`wave2Phase` 的 key 驅動（播放時不會自己動）。
- 兩層波是**在同一行程式裡相加**後寫給同一個 plug（L536–544），不是兩條表達式。
- `translate` 模式只有單層（L466–497）。

---

## 2. 屬性建在哪裡、哪些絕對不能動

**全部建在 `rootCtrl`（根控制器）上**，共 15 個（`WAVE_ATTRS` L132–148），另外 `SOFT_LIMITS` L152–159 設軟範圍：

| 層 | 屬性 | 型別 | 備註 |
|---|---|---|---|
| 共用 | `waveEnable` | double | 總開關；第 2 層的實際強度＝`waveEnable × wave2Enable`（L520） |
| 共用 | `waveDirection` | enum `forward:reverse` | 整條鏈反向 |
| 共用 | `waveStart`／`waveEnd` | double 0–1 | 作用窗口，靠 `$mNN` 淡出 |
| 第 1 層 | `waveAmp`／`waveLength`／`wavePhase`／`waveTipGain`／`waveAxis` | double ×4＋enum | `waveLength` 預設＝鏈長 |
| 第 2 層 | `wave2Enable`／`wave2Amp`／`wave2Length`／`wave2Phase`／`wave2TipGain`／`wave2Axis` | double ×5＋enum | |

**哪些是 key 的宿主**：全部都是 `k=True` 的可 key 屬性；實務上會打 key 的是 **`wavePhase`／`wave2Phase`**（動態來源），有時也 key `waveAmp`／`wave2Amp`。
**rebuild 時絕對不能動的是**：這 15 個屬性（存在與否、型別、min/max/soft、enum 字串）、以及它們身上的動畫曲線與 connections。

`_ensureAttrsF` 的危險點（L575–581）：屬性存在但**型別／上下限／enum 跟現在定義不一致**時，它會 `deleteAttr` 再重建，值雖然沿用（L579–581），但**動畫曲線會一起消失**。
所以「升級後第一次載入舊場景」也要小心：如果舊場景的 `wavePhase` 還帶上下限（`_ensureAttrsF` 的 docstring 說升級後才變成可無限延伸，見 L555–556），升級後再跑一次 add 就會踩到這條。

`LEGACY_ATTRS`（L164：`waveTipPin`／`waveSpeed`／`wave2Speed`）是舊版殘留，拆除時一併刪（L740–742、L886–889）。

---

## 3. C2 方案：只換表達式、不動屬性

### 3.1 現在重掛為什麼會掉 key（實測讀碼，先講清楚）

`thAddTentacleWaveF(replace=True)`（預設）在 L731–736 先呼叫 `thRemoveTentacleWaveF`，而它在 **L885–889**：

```python
for name in WAVE_ATTR_NAMES + LEGACY_ATTRS:
    if cmds.attributeQuery(name, n=rootCtrl, ex=True):
        cmds.deleteAttr("%s.%s" % (rootCtrl, name))
```

`deleteAttr` 會把該屬性的**所有動畫曲線一起刪掉**（Maya 行為）。所以：
**掉 key 的原因＝拆除函式刪屬性**，不是表達式本身。這也解釋了為什麼「同一條鏈只改參數」不會掉 key（`_ensureAttrsF` 對沒變的屬性會 `continue`，L575–578）。

### 3.2 方案：新增 `thRebuildTentacleWaveF()`，走「非破壞」路徑

**能不能做到「只換表達式文字、不動屬性與連線」？可以，而且不難。** 具體步驟：

1. `rootCtrl` → `exprName = _exprNameF(rootCtrl)`；`meta = _readMetaF(exprName)`。沒有 meta 就報錯（不猜）。
2. 用 meta 裡的 `controls`（若當初是 `groups=` 進來的就用 `groups`）**重新走一次 `thGetWaveChainF`**，拿到**現在**的鏈：
   - 用 `controls[0]` 當起點重走，會自動吃到「加長／減節」的結果；
   - 長度 <2 或找不到 `_grp3` 就停手並回報（不半途改場景）。
3. 重算 `distances`、`chainAxis`、`axis`（沿用 meta 的 `axis`；若鏈方向變了且與 axis 平行，警告但不自動改）。
4. **只刪表達式節點**（`cmds.delete(exprName)`），重新產生文字、重新建立表達式、重寫 meta。
5. **完全不呼叫 `_ensureAttrsF` 的刪除分支**：
   - 缺的屬性可以補（例如舊場景缺 `waveDirection`，補上預設值＝現行行為）；
   - **已存在的屬性一律不動**，型別/限制不一致時只記一筆 warning，不重建。
6. `layer` 模式：鏈若變長，補插新的 `<ctrl>_wave` 群組並記進 meta `created`；鏈變短，把被移除那節的群組還原父層（比照 `thRemoveTentacleWaveF` L844–872 的做法）。
7. 被移除節點的 driven plug：照 L874–883 的規則歸零，但**有 key 或已接線的不動**。

**保留什麼**：15 個屬性與其型別／限制、所有動畫曲線、driven plug 上的 key、`created` 群組的父子關係。
**重建什麼**：表達式節點（文字＋meta）、driven plug 清單、新節點的 `_wave` 群組。

### 3.3 替代方案與代價（如果某天做不到非破壞）

若某次變更**必須改屬性形状**（例如新增第 3 層的 `wave3*`、或把 `waveAxis` 換語意），就無法只換文字。那時的替代做法是「**搬家式的遷移**」：

- 讀出舊屬性值 → 記下每個有 key 的 plug 的 keyframe 清單（`cmds.keyframe(plug, q=True, timeChange=True, valueChange=True)`）；
- 改屬性形状 → **把曲線重打回去**（`cmds.setKeyframe` 逐 key）；
- 代價：多約 40–60 行遷移碼、要多一組「key 數量與值逐點比對」的測試、undo 會變兩段。
- 這個方案只在 C1 真的需要動既有屬性形狀時才用；**只要堅持「既有屬性不動、新層用新名字」，就不需要它**（見 §4）。

### 3.4 對外介面

```python
thRebuildTentacleWaveF(rootCtrl=None) -> dict
# 回傳：root / expression / groups / controls / addedGroups / removedGroups / driven / warnings
```

- 加進 `__all__`（目前 6 個名字，見 L121–128）。
- UI 加一顆「重建（Re-build）」按鈕屬**選用**，不放進 C2 的必交範圍（見 §6）。

---

## 4. C1 多層：第 3 層以上怎麼加

**建議：固定上限 4 層 ＋ 一個 `waveLayerCount` 屬性（int，預設 2），第 3／4 層的屬性「按需建立」。**

理由（不是偏好，是風險考量）：

| 選項 | 為什麼不用／用 |
|---|---|
| 動態、無上限 | 屬性數量與 UI 都要跟著數量長；undo、key、preset、測試都會變成「不確定形狀」，這在一個已驗收的公司版權工具上是負債。 |
| 固定 2 層（現況） | 就是現在的限制。 |
| **固定上限 4 層（建議）** | 覆蓋「三股以上交纏」的需求並留一層餘裕；屬性表有限、可完整測試；第 5 層真的出現再改上限（那時是新版號的事）。 |

**命名與相容**：

- 第 1 層＝`wave*`（9 個）、第 2 層＝`wave2*`（6 個），**名字、型別、預設值一個字都不改**。
- 第 3 層＝`wave3*`、第 4 層＝`wave4*`，欄位與第 2 層相同（`Enable/Amp/Length/Phase/TipGain/Axis`）。
- `waveLayerCount` 新屬性：`at="long"`，`min=2`、`max=4`、預設 2。**舊場景沒有這個屬性 → 讀不到時視為 2**（不用補屬性也能運作；要讓使用者調才補上）。
- 第 3／4 層屬性只在 `waveLayerCount >= 3/4` 時建立；關掉層數**不刪**屬性（值是 0），避免刪屬性＝掉 key 的老問題。這一條要寫進文件。
- 表達式改成「for 每層」產生，文字順序：先 1、2 層（與現在相同的行序），再 3、4 層 → **舊場景生成的字串可以做到與現在逐字相同**（見 §7 的驗收）。

**UI**：`thTentacleWaveUI.py` 的 `LAYER_SPECS`（L98）／`LAYER2_SPECS`（L105）是寫死的，要加 `LAYER3_SPECS`／`LAYER4_SPECS`，並在上面加一個「層數 2–4」的數值框；預設 2＝畫面與現在完全一樣。

---

## 5. 三軸：怎麼讓每層獨立三軸，又對舊場景最安全

**現況**：`waveAxis` 是 enum `vertical:side:both`（0/1/2），再由 `_wavePlugNamesF`（L423–433）把「vertical」映射成 `axis[0]`、「side」映射成另一個與鏈垂直的軸；值 2＝兩個都吃。所以「軸」其實是**兩個互相垂直的通道**，不是三個。

**最安全的做法：不改 `waveAxis` 的語意，改成「選配的第二模式」。**

- 新增每層一個 `wave*AxisMode`：`0 = legacy（預設，走現在的 enum 行為）`、`1 = tri（三軸各自獨立）`。舊場景沒有這個屬性 → 視為 0，**表達式與現在一字不差**。
- `tri` 模式下，每層新增 6 個屬性：`wave*XAmp`／`wave*XPhase`／`wave*YAmp`／`wave*YPhase`／`wave*ZAmp`／`wave*ZPhase`（第 1 層＝`waveXAmp`…，第 3 層＝`wave3XAmp`…），只在 mode=1 時建立。
- 為什麼不把 `both` 拆成兩個倍率（`waveVertScale`／`waveSideScale`）就好？那只能調**振幅比例**，不能給「x 與 y 各自不同相位」——而獨立相位才是三軸真正的用途（例如 x 慢、y 快、z 微微抖）。若只想省工，倍率版是 1.5h 的折衷，但它不解決「相位獨立」，我不建議當成最終解。

**風險**：tri 模式讓每層屬性從 6 個變 12 個，UI 面板會多一倍；因此建議 **tri 模式排 C3、且選配**（見 §6），C1 只做多層。

---

## 6. 分階段、要改哪些檔、估時

| 階段 | 內容 | 檔案 | 估時 | UI | 級別 |
|---|---|---|---|---|---|
| **C2** | `thRebuildTentacleWaveF`＋`thRemoveTentacleWaveF(keepAttrs=)`＋缺屬性補齊但不重建 | `thTentacleWave.py`（約 +90／−15）、`tests/test_tentacle_wave.py`（+10 測試）、`docs/tools/thTentacleWave.md`（+1 節）、`IMPORTABLE_TOOLBOX.md` 一列（若對外函式增加） | **2.5–3.5h** | 不必（選用按鈕 +0.5h） | L2；若加 UI 按鈕則 L3 |
| **C1** | 4 層上限、`waveLayerCount`、`wave3*`／`wave4*` 按需建立、表達式多層迴圈、rebuild 支援多層 | `thTentacleWave.py`（約 +120）、`thTentacleWaveUI.py`（+LAYER3/4 SPECS＋層數控制，約 +80）、`tests/test_tentacle_wave.py`／`test_tentacle_wave_ui.py`（+12 測試）、`docs/tools/thTentacleWave.md`、`docs/tools/thTentacleWaveUI.md` | **4–5h** | **要** | L3（面板多一顆層數控制） |
| **C3（選配）** | `wave*AxisMode=1` 三軸獨立（每層 +6 屬性） | `thTentacleWave.py`（約 +90）、UI（每層多一組三軸面板，約 +120）、測試 +8 | **3–4h** | 要 | L3 |

合計 C2＋C1＝**6.5–8.5h**（與原估 4–8h 上限相當，超出部分來自 UI 與測試），C1／C2／C3 可分批交付、每批獨立可驗。

**風險**（依嚴重度）：

1. **舊場景的 `wavePhase` 若還帶上下限**，升級後第一次跑 add 會踩到 `_ensureAttrsF` 的刪除分支 → 掉 key。緩解：C2 順便把「屬性形狀不符時**不刪**、只警告」寫成預設；若要重建形狀，必須先做曲線快照（§3.3）。
2. **`layer` 模式的 `_wave` 群組**：鏈加長時要正確插新群組、鏈減短時要把控制器還原父層。這塊已有現成邏輯可抄（L844–872），但**父子關係錯了外觀會整個歪**，要有明確的迴歸測試。
3. **表達式字串變長**（4 層 × N 節）可能撞到 MEL 表達式長度或效能；實測基準：目前 6 節 × 2 層 ≈ 30 行。4 層 × 20 節 ≈ 120 行，應該還行，但要在驗收時量一次「改參數到畫面更新」的延遲。
4. **`u` 常數是建立時寫死的**——這是「免重跑」的根本限制：rebuild 只能在使用者觸發時做，不能自動跟隨 DAG。若要做到全自動，得改成「表達式讀節點清單再自己算距離」，那是另一個量級（估 8–12h，且表達式要能取世界座標，MEL 端不現實）。**本方案不做全自動**。

---

## 7. 舊場景相容怎麼驗（可重跑）

**原則：先做「文字級」證明，再做「數值級」證明，最後才做人眼。**

### 7.1 準備（腳本放 `%TEMP%`，不進 repo）

1. 建小場景 `%TEMP%\tw_compat\base.ma`：6 節 FK 鏈（`ctrl1 → fpJoint → ctrl2 …`），每節都有 `<ctrl>_grp3`；這是 `thGetWaveChainF` 認得的結構（可參考 `tests/test_tentacle_wave.py` 的建鏈方式，不要另創命名）。
2. 用**升級前**的程式掛一次 wave（`thAddTentacleWaveF(rootCtrl='ctrl1')`），key `wavePhase` 在第 1／24／48 格＝0／45／90，存檔。
3. 對這個「舊場景樣本」做基準快照（JSON）：
   - 每節在 1／24／48 格的 `rotateX`／`rotateY`／`rotateZ`（6 位小數）；
   - 第 6 節的世界座標；
   - `cmds.keyframe` 清單（plug 名＋每條曲線的 key 數＋時間點）；
   - 屬性清單與型別／min／max（`attributeQuery`）。

### 7.2 升級後要驗的四件事

| # | 驗什麼 | 判準 |
|---|---|---|
| A | **表達式文字**：同一條鏈、同一組屬性值，新版 `thBuildWaveExpressionF` 產生的字串 | 與 HEAD 版**逐字相同**（只允許版本註解行不同）。這是最強的一條，代表舊場景的畫面不可能變。 |
| B | **舊檔開起來的數值**：開 `base.ma`，不呼叫任何 add，直接讀 1／24／48 格 | 與 §7.1 快照逐值相同（6 位小數）、世界座標相同 |
| C | **key 還在**：對 `base.ma` 跑一次 `thRebuildTentacleWaveF('ctrl1')` | `wavePhase` 的 3 個 key 值與時間點不變、`waveAmp` 等未動；driven plug 清單更新但值不變 |
| D | **鏈變更**：複製一份，加一節（`ctrl7`）與刪一節（`ctrl6`），各自 rebuild | 加：driven 變多、舊 key 不動、新節有波；刪：少的那節不再被驅動且歸零（有 key 的不歸零）、無殘留表達式引用 |

另外三個一定要寫進測試的邊界：
- **沒有 meta 的舊表達式**（手工改過）→ `thRebuildTentacleWaveF` 要報錯而不是亂拆。
- **reference 進來的鏈** → 沿用 L680–687 的擋法，重建也要擋。
- **同一個角色 import 兩次**（不同 namespace）→ 兩條表達式各自重建，不互相覆蓋（`_exprNameF` 已處理，見 L201–208）。

### 7.3 逐張人眼（L3）

C1 多一顆「層數」與第 3／4 層面板 → 用既有的 `docs/tools/l3_smoke_tw_ui.py` 擴充一張「4 層展開」截圖即可，不必新開證據包工具。

---

## 8. 給秘書的驗收建議（不代替裁決）

- C2：L2（契約測試＋重建前後的數值比對＋A 項逐字相同）。
- C1：L3（UI 多一顆控制＋4 層面板截圖），並要求 §7.2 的 A／B／C 三項都過。
- C3（若做）：L3。

## 9. 我要在實作前確認的一件事

「第 3 層以上」要幾層才好用，我只能憑 4 層上限推測。若之後要 6 層以上，屬性表與 UI 會再長一次，建議現在就決定上限（4 或 6），免得做兩次。
