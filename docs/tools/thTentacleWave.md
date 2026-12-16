# 觸手波動 thTentacleWave

在 FK 控制器鏈上掛一條正弦波表達式，讓整條鏈像觸手／水草一樣起伏。

* 模組：`ThRigTools\thRigToolsFiles\thTentacleWave.py`
* 測試：`ThRigTools\tests\test_tentacle_wave.py`
* 進入點：`thAddTentacleWaveF()`／`thRemoveTentacleWaveF()`／`thGetTentacleWaveInfoF()`

## 為什麼是「轉群組」而不是「移動群組」

控制器外層有 `_grp1／_grp2／_grp3` 三層零位移群組，且鏈是巢狀的：
上一顆 ctrl 底下接 FP joint，再接到下一顆的 `_grp1`。所以：

| 做法 | 結果 | 適合 |
|---|---|---|
| 轉 `_grp3.rotateZ`（預設） | 下面整段跟著轉，角度累積成平滑弧線，關節真的在彎 | 觸手、尾巴、繩索、水草 |
| 移 `_grp3.translateY` | 每節平行位移，段與段之間被拉扯（剪切），關節沒轉 | 漂浮位移等特殊效果 |

## 軸要跟鏈垂直

`axis` 指的是**群組自己的局部軸**，不是世界軸。這條觸手範例的鏈沿局部
**X** 延伸（每節 `translateX = 2`，根群組 `_grp1` 再轉 90° 對到世界 -Z），
所以：

* `rotateX` = 沿鏈軸扭轉 → **看起來完全不動**（工具會直接擋下並給建議）
* `rotateZ` = 上下起伏（世界 Y）
* `rotateY` = 左右擺動（世界 X）
* `axis="yz"` = 畫圓

**不給 axis 就自動挑**：工具量出鏈沿哪個軸延伸（`chainAxis`），再選「繞著轉
會讓尾端往世界 Y 擺」的那一個（範例場景會自動選到 `z`）。選到跟鏈平行的軸會
丟 `ValueError` 並列出可用的兩個軸；真要扭轉請給 `checkAxis=False`。

## 根控制器上的屬性

全部參數集中在根控制器（範例是 `joint1_ctrl`），Channel Box 直接改／打 key。
分成「層」（layer），**預設 2 層、最多 4 層**，每層各自算一條波、可以疊加：

| 第 1 層 | 預設 | 上下限 | 意思 |
|---|---|---|---|
| `waveEnable` | 1.0 | 0–1 | 總開關（關掉兩層都停） |
| `waveAmp` | 8.0 | 0–90 | 每節最大旋轉角度（度） |
| `waveLength` | 自動＝鏈長 | 0.01–1000 | 一輪波佔多少場景單位 |
| `wavePhase` | 0.0 | **完全沒有**（無硬限、無軟限） | **唯一動態來源**：這個值變、波形才變 |
| `waveDirection` | 1（reverse，2026-11-13 起） | enum `forward:reverse` | 反轉相位正負號＝波沿鏈跑的方向相反；key 一律往正加 |
| `waveTipGain` | 1.0 | 0–4 | 振幅沿鏈遞增的次方（1＝根部 0、尾端最大） |
| `waveStart` | 0.0 | 0–1 | 波動從鏈上百分之幾開始（0＝根部） |
| `waveEnd` | 1.0 | 0–1 | 波動到鏈上百分之幾為止（1＝到尾端；**調小＝尾部不動**） |
| `waveAxis` | 0（vertical） | enum | 這層落在哪個軸：0＝vertical、1＝side、2＝both |

| 第 2 層 | 預設 | 上下限 | 意思 |
|---|---|---|---|
| `wave2Enable` | 0.0 | 0–1 | 第 2 層開關 |
| `wave2Amp` | 6.0 | 0–90 | 同上 |
| `wave2Length` | 自動＝鏈長 | 0.01–1000 | 同上 |
| `wave2Phase` | **90.0** | **完全沒有** | 預設就領先第 1 層 90°，兩層一開就是圓 |
| `wave2TipGain` | 1.0 | 0–4 | 同上 |
| `wave2Axis` | 1（side） | enum | 0＝vertical、1＝side、2＝both |

enum 標籤一律用 ASCII（`vertical:side:both`），不用中文：Maya 會把標籤寫進 `.ma`，
中文標籤在 cp950 主控台、非 UTF-8 的批次腳本或別的工具讀寫時容易變亂碼；實際存的
值一直是整數 0／1／2，所以改標籤不影響既有場景的數值。

單層公式（第 i 節，`u = 累積距離 / 全長`）：

```
角度_i = waveAmp × u^waveTipGain × sin(2π × 距離_i / waveLength + wavePhase)
```

兩層就是兩個這樣的角度相加，各落到自己選的軸上。根部 `u = 0` 永遠不動。

## 多層（2 到 4 層）

第 3、4 層的做法跟第 2 層完全一樣，只是屬性換成 `wave3*`／`wave4*`：

| 屬性 | 型別 | 意思 |
|---|---|---|
| `waveLayerCount` | long，2–4，預設 2 | 同時作用幾層。**舊場景沒有這個屬性 → 視為 2 層**，行為與加多層之前完全相同 |
| `wave3Enable`／`wave4Enable` | double，0–1，預設 **0** | 第 3／4 層開關（預設關，要自己開） |
| `wave3Amp`／`wave4Amp` | double，0–90，預設 6 | 同第 2 層 |
| `wave3Length`／`wave4Length` | double，0.01–1000，自動＝鏈長 | 同上 |
| `wave3Phase`／`wave4Phase` | double，**無上下限**，預設 90 | 同上 |
| `wave3TipGain`／`wave4TipGain` | double，0–4，預設 1 | 同上 |
| `wave3Axis`／`wave4Axis` | enum `vertical:side:both`，預設 1（side） | 同上 |

**按需建立**：屬性表是資料驅動的（模組裡的 `MAX_LAYERS = 4` ＋ `LAYER_FIELDS` 迴圈），
只有實際用到的層才會 `addAttr`。所以預設 2 層的場景，根控制器上仍然是原本那 15 個屬性，
一個都沒多。要拉到 6 層是改 `MAX_LAYERS` 一個常數，不是重做整張表。

**改層數不要拆掉重掛**（拆掉會刪屬性、連動畫曲線一起掉）。用這個函式：

```python
import thRigToolsFiles.thTentacleWave as tw
tw.thSetWaveLayersF('ctrl', 4)        # 開到 4 層，順便就地重建表達式
tw.thSetWaveLayersF('ctrl', 2)        # 降回 2 層
tw.thSetWaveLayersF('ctrl', 3, rebuild=False)   # 只改層數與屬性，稍後自己 rebuild
```

也可以直接 `setAttr ctrl.waveLayerCount 4` 之後跑 `thRebuildTentacleWaveF('ctrl')`，
效果一樣（重建一律以根控制器上的 `waveLayerCount` 為準）。

**降層的語意（4 → 2）**

* 第 3、4 層**完全沒有 key** ⇒ 整層屬性（`wave3*`／`wave4*` 與三軸、`AxisMode`）
  直接刪掉，Channel Box 回到 2 層的長相；再開回 3／4 層時用預設值重建
* 任何一個屬性**有 key** ⇒ 整層保留（`deleteAttr` 會連動畫曲線一起刪），只把
  `Enable` 與 `Amp` 歸 0、不參與運算；動畫曲線原封不動
* 保留層的 `Length`／`Phase`／`TipGain`／`Axis` 不動——那是調好的波形設定
* 表達式改成 2 層的文字（不會多算第 3／4 層）
* 回傳多三個欄位：`pruned`（刪掉的屬性名）、`prunedLayers`／`keptLayers`（層號）
* `rebuild=False` 時**不刪屬性**（表達式還指著舊層），要清掉就用預設的 `rebuild=True`

**表達式逐字相容**：2 層時產生的文字與加多層之前**逐位元相同**（版本註解也一樣），
`tests/test_tentacle_wave.py` 用固定的 sha256 釘住這件事，改壞就轉紅。
所以舊場景不可能因為這次擴充而改變。

## 三軸：每軸獨立振幅／相位（`wave*AxisMode`）

原本每層只能挑一個軸（`waveAxis` 的 vertical／side／both）。三軸模式讓**同一層**
在 X／Y／Z 各有自己的振幅與相位，三個軸同時擺。

| 屬性 | 型別 | 意思 |
|---|---|---|
| `waveAxisMode`／`wave2AxisMode`… | enum `legacy:tri`，預設 `legacy` | legacy＝整層沿用 `wave*Axis`；tri＝三軸各自 |
| `waveAmpX`／`Y`／`Z` | double，0–90，預設 0 | 這一軸的振幅（0＝這一軸不動） |
| `wavePhaseX`／`Y`／`Z` | double，**無上下限**，預設 0 | 這一軸的相位（打 key 就在這裡打） |

`Length`／`TipGain`／`Enable`／`Direction` 仍是一層共用，`wave*Axis` 在三軸模式下不參與運算。

**按需建立**：只有切到三軸的那一層才會長出 `AxisMode` 與 6 個屬性；預設 2 層的舊場景
一個屬性都不會多。

```python
import thRigToolsFiles.thTentacleWave as tw
tw.thSetWaveTriModeF('ctrl', 1)            # 第 1 層三軸（就地重建，不掉 key）
tw.thSetWaveTriModeF('ctrl', 1, False)     # 切回整層；三軸屬性留著，值不動
tw.thAddTentacleWaveF(controls=chain, layers=3, tri=[3])   # 建立時直接指定第 3 層三軸
```

三軸層也可以在 Channel Box 直接改參數；**改完 `wave*AxisMode` 要按一次
`thRebuildTentacleWaveF`**（UI 有「重建」按鈕），因為模式是寫進表達式裡的。

**相容性**：沒有任何一層是三軸時，表達式與加三軸之前**逐位元相同**；把某一層切回
legacy 再重建，文字也回到原樣（屬性留著，只是不參與運算）。
**限制**：三軸只支援 `rotate` 通道；`translate` 是單軸的，指定 tri 會直接報錯。

**切過去時會先補一組振幅**（2026-11-14）：三軸振幅的預設值是 0，只切模式不動它們的話
相位轉多少都乘上 0、畫面完全不動（使用者回報「按預覽沒效果」就是這個）。所以
`thSetWaveTriModeF(..., enabled=True)` 在三軸振幅**全部還是 0** 時，會把 legacy 的
`wave*Amp` 複製到表達式原本驅動的那幾軸（`wave*Axis` 命中的 vert／side），回傳的
`seededAmps` 就是補了哪些。已經有任何一軸非 0 就不動使用者的值。

## 烘焙（把波動寫成 key）

表達式是即時運算的，**FBX／遊戲引擎帶不走**；要交付或關掉工具時就把結果烤成關鍵影格。

```python
tw.thBakeTentacleWaveF('ctrl', 1, 120)                    # 烤到 Base 層
tw.thBakeTentacleWaveF('ctrl', 1, 120, layer=True)        # 烤到獨立 anim layer（<根>_waveBake）
tw.thClearTentacleWaveBakeF('ctrl')                       # 清掉、表達式接回來
```

**先有相位動畫才有東西可以烤**：波動只有相位是動畫來源（表達式沒有時間項），相位沒有
key 時每一格姿態都一樣，烘焙會回 `reason="static"` 並拒絕——按了看起來像沒反應
（2026-11-14 使用者回報）。要一鍵產生相位動畫：

```python
tw.thKeyTentacleWavePhaseF('ctrl', 1, 120)        # 每層從現在的值走 360°
tw.thKeyTentacleWavePhaseF('ctrl', 1, 120, turns=2)   # 兩圈
tw.thKeyTentacleWavePhaseF('ctrl', 1, 120, degreesPerFrame=15)   # 照「度／格」算（UI 預覽速度）
```

**速度怎麼給**：`degreesPerFrame` 就是面板的「預覽速度」，總角度＝速度 ×（結束格 − 起始格），
所以預覽看到多快、烘出來就多快（2026-11-14 使用者要求）。`turns` 則是固定走幾圈，跟範圍
長短無關。24 fps 時 15°/格 ≈ 1 秒一圈（360°）；6°/格 在 60 格內只走 360° 的六成左右。

每層從**自己現在的值**開始（層間相位差不會被抹掉）；三軸層的 X／Y／Z 各打一組。
打完按播放看波形，滿意再烘焙。

* **寫在哪**：表達式驅動的每一顆節點（layer 模式＝`<ctrl>_wave` 群組；direct 模式＝
  控制器本身）的 `rotateX／Y／Z`，每一格一個 key。
* **表達式會被暫停**：表達式每個評估週期都直接覆寫那些通道，不暫停就看不到 key。
  暫停＝把表達式內容改成一行註解（節點與 meta 留著），清除烘焙時把原文逐位元接回去。
* **拒絕的情況**：範圍內已經是靜止的（相位沒有 key，烤出來只會是一條水平線）回
  `reason="static"`；範圍內驅動通道已有別人的 key → `reason="existing_keys"`
  （勾 anim layer 或先自行處理）；已經有一份烘焙 → `reason="bake_exists"`。
* **清除**：刪掉本工具烤的 key（anim layer 整層刪）、還原烘焙前的通道值、接回表達式。
* **烘焙後按「移除」會被擋**：key 寫在 `<ctrl>_wave` 群組上，拆群組等於把 key 一起刪掉，
  所以要先「清除烘焙」；「移除全部」是明確的整批拆掉，會連同烘焙 key 一起清。
* 平移通道（`channel="translate"`）一樣可以烤，只是三軸不適用。

## 播放方向（waveDirection）

`waveDirection` 只有兩個值：`forward`（0）與 `reverse`（1，**2026-11-13 起新掛的預設值**）。
它把相位的正負號反過來（`sin(θ + phase)` → `sin(θ − phase)`），波沿鏈跑的方向就相反。
已經存在的場景不動：屬性值是多少就還是多少，只有新建的屬性和「清空」後的預設顯示是反向。

**動畫曲線不用改**：一樣是 0 格 `wavePhase=0`、60 格 `wavePhase=360`，要反向只要
把 `waveDirection` 設 1。兩層共用同一個方向。舊場景缺這個屬性時，UI 第一次切換方向
會自動重掛一次補上（屬性值沿用）。

## 建立時的彎曲軸（axis）

`thAddTentacleWaveF(..., axis="y")` 指定「垂直」要用群組的哪個局部軸；第二個軸
（side）由工具自動補成與鏈方向垂直的另一個。控制器不一定沿 X 串：

| 鏈沿哪一軸 | 可用的垂直／側向 | 說明 |
|---|---|---|
| X | Y、Z | 原本的自動判定就會挑對 |
| Y | X、Z | 一定要指定 `axis="x"` 或 `axis="z"`，否則自動只會挑到沿鏈的軸（扭轉） |
| Z | X、Y | 同上 |

指定到與鏈平行的軸會直接報錯（沿鏈軸轉＝扭轉，看不出波動）。UI 的「主彎曲軸」
下拉就是這個參數；建立後狀態列會回報「鏈軸 x／彎曲軸 z」。

## 多條鏈、命名空間、reference

* **多條鏈**：每條鏈把 wave* 屬性放在自己的根控制器上，表達式名稱是
  `thTentacleWave_<根控制器>`（有命名空間時是 `ns:thTentacleWave_<根控制器>`），
  彼此沒有共用變數，可以同時掛很多條、各自調參數。
* **同名角色 import 兩次**：不同命名空間會各自產生自己的表達式與 `_wave` 群組，
  拆掉其中一份不影響另一份。
* **場景裡有葉名完全相同的兩份 rig（沒有命名空間）**：抓鏈、表達式、**layer 模式建立
  `_wave` 群組**全部改用 **UUID** 定位（Maya 表達式也接受完整 DAG 路徑）。實測：只裝在
  group2 → 10 個 `_wave` 群組只出現在 group2、group1 一個都沒有；`wavePhase=90` 時
  group2 的群組轉 0.68／0.31／1.33°，group1 全 0；移除後群組 0、表達式 0、屬性 0、
  控制器回到原本的 `_grp3` 底下。以前這種場景會在 `listRelatives` 丟
  `More than one object matches name`。
* **layer 安裝後拿到的路徑是「現在有效」的**：插了 `_wave` 群組之後，控制器與根的路徑
  都變了；`thAddTentacleWaveF` 回傳的 `root`／`controls`、以及寫進 `thWaveMeta` 的
  路徑，一律用 UUID 換成當下的路徑。UI 就是拿 `controls[0]` 當根去查狀態與按移除，
  回傳舊路徑會讓面板誤判「未掛載」、按移除靜默失敗。
* **`_wave` 群組命名**：`<控制器葉名>_wave`（保留命名空間），撞名自動加序號
  `_wave1`。不再把整條 DAG 路徑塞進名字。
* **移除＝兩種模式一致**：表達式、`_wave` 群組、`wave*` 屬性全部刪掉。要保留參數
  重裝的話請先記下數值（或先打 key 在獨立 anim layer 上）。節點改過名、或路徑被
  群組搬過也拆得掉（meta 存 `rootUuid`／`controlUuids`）；真的找不到節點會**明確報錯**，
  不再靜默回 False。
* **reference 的節點不能掛**：Maya 的 reference 節點唯讀，wave* 屬性加不上去。
  工具會擋下並列出節點，請在原始 rig 檔掛好再 reference，或 import 後再掛。

## 動態只由 wavePhase 控制（不再跟時間跑）

**公式裡沒有 `time`**，所以播放動畫時波形完全不動；要動就是**對 `wavePhase`
打 key**（或拖它）。`waveSpeed` 這個屬性已經移除——它原本只是乘時間用的，
現在沒有意義。

`wavePhase` 是**度**，改 360° 剛好一整輪（看起來跟 0 一樣）：

| 改多少 | 波形位移 | 尖端實測位移 |
|---|---|---|
| 5° | 波長的 1.4% | ≈0.10 |
| 30° | 8% | ≈0.59 |
| 90° | 四分之一輪 | ≈1.19（很明顯） |
| 360° | 一整輪 | 回到原樣 |

所以「拖一點點覺得沒動」是正常的——要拖到 90 以上才看得出來。

**拖拉手感**：`waveAmp`／`waveLength` 有**軟性範圍**（amp 0–45、length 0.1–50）讓滑桿
好拖，但都沒有硬限制；`wavePhase`／`wave2Phase` 則是**完全沒有限制**（連軟範圍都
沒有），要打 1440、2880 一路延伸都行。

## 尾端釘點（已移除）

`thAddTipPinF`／`thRemoveTipPinF`／`waveTipPin` 這一組**已從模組移除**（使用者決定
不要這個功能）。原因：它是點約束，只釘住尖端、FK 中間那幾節不會跟著彎；試過
「每節掛權重 0→1」的軟性版本，實測整條鏈會塌向目標（子節點先繼承父位移、再被
自己的約束拉一次），不可用。要「整條軟性地彎過去抓東西」需要 soft IK，那是另一
套做法（IK handle ＋ pole vector ＋ IK/FK 切換），不在本模組範圍。

## 尾部不動（waveStart／waveEnd）

兩個 0–1 的權重，指「波動涵蓋鏈的哪一段」，邊界各有 12% 的淡出：

| 設定 | 效果 |
|---|---|
| `waveStart` 0／`waveEnd` 1（預設） | 整條都波 |
| `waveEnd` 0.6 | 60% 之後不再自己擺（實測最後 3 節 0.00°，中段照擺） |
| `waveStart` 0.6 | 只擺後 40%，前半段固定 |
| 兩者都調 | 只有中段波（頭尾都定住） |

**要分清楚兩件事**：這個權重鎖的是「那一段自己不再轉」，不是「那個點在世界座標
不動」。FK 是加法鏈，前面每一節在擺，尾端就會被帶著走——實測 `waveEnd=0.6` 時
尾端世界位置仍移動 1.82 單位（全開時 1.37）。要真的把尾端釘在世界某個點，得在
尾端加約束（point／parent constraint 到 locator）或用 IK，那是另一種做法。

## 為什麼這樣設計（螺旋怎麼來）

* 一個軸的 sine 只能前後擺，永遠是「平面波浪」。
* 兩個互相垂直的軸、**同樣的波長、相位差 90°**，每一節的轉動就變成繞著鏈軸畫圓；
  再配上沿鏈的相位差（`waveLength`），整條鏈就是一條**螺旋／盤繞**的動態。
* 所以不是加「螺旋」這個特殊選項，而是給**兩組獨立可調的波**：
  疊加規則固定，能不能變螺旋由參數決定。

| 組合 | 結果 |
|---|---|
| 第 2 層關（預設） | 單向上下擺（原本的效果） |
| 第 2 層開、軸＝側向、相位 90° | 螺旋／繞圈 |
| 兩層同軸 | 振幅相加（可做雙倍、或不同相位做拍頻） |
| 第 2 層波長＝第 1 層一半 | 螺旋＋沿路的二倍頻小擺（花式） |
| 第 2 層相位與第 1 層差更多 | 螺旋扭得更緊／更鬆 |

實測（你的場景，10 節、全長 18、amp 8）：

| 設定 | 尾端世界座標範圍 |
|---|---|
| 只有第 1 層 | Y −1.19 ~ +1.19，X 恆 0 |
| 第 1 層切側向 | X −1.19 ~ +1.19，Y 恆 0 |
| 兩層 90°（螺旋） | X／Y 都 ±1.17，半徑 1.16~1.17（正圓） |
| `waveAxis=2` ＋第 2 層側向 | Y ±1.63、X ±1.17（疊加） |

## 用法

```python
import sys
sys.path.insert(0, r"<repo>\ThRigTools")
import thRigToolsFiles.thTentacleWave as tw

# 1) 自己給控制器清單（順序＝根 → 尾）＋自動在控制器上方建群組
info = tw.thAddTentacleWaveF(
    controls=["joint1_ctrl", "new_ctrl9", "new_ctrl8", "new_ctrl7"],
    createGroup=True, waveAmp=8.0, wavePhase=0.0)

# 1b) 兩層疊加做螺旋（第 2 層預設就在側向、相位 90°）
info = tw.thAddTentacleWaveF(controls=[...], createGroup=True,
                             waveAmp=8.0, wave2Enable=1.0, wave2Amp=8.0)

# 2) 直接吃目前選取（先點根、再點下一顆；有序選取更好）
tw.thAddTentacleWaveF(controls=tw.thGetSelectedChainF(), createGroup=True)

# 3) 靠命名慣例自動抓鏈（群組要叫 <ctrl>_grp3）
tw.thAddTentacleWaveF("joint1_ctrl")

# 4) 直接指定既有群組（不建新節點，表達式裝在群組上）
tw.thAddTentacleWaveF(groups=["joint1_ctrl_grp3", "new_ctrl9_grp3"])

# 5) 查／拆
tw.thGetTentacleWaveInfoF("joint1_ctrl")
tw.thRemoveTentacleWaveF("joint1_ctrl")     # 群組、屬性、表達式全部還原

# 6) 場景裡有幾套？（UI「場景中已安裝的效果」的資料來源）
tw.thGetInstalledTentacleWaveRootsF()       # 完整路徑清單，排序後
tw.thRemoveAllTentacleWavesF()              # 一次全拆；回傳 count/failed/remaining
```

`thGetInstalledTentacleWaveRootsF()` 掃的是表達式上的 `thWaveMeta`，再用
`rootUuid` 找回**現在**的根——layer 模式搬過路徑、節點改過名都認得；同一個根
只回一次，根已經被刪掉的殘留表達式不列入。`thRemoveAllTentacleWavesF()` 逐套
呼叫 `thRemoveTentacleWaveF()`，一套失敗不影響其他，回傳 `count`／`failed`／
`remaining`（正常是空的）。

改完檔案要 `importlib.reload(tw)`。

## 三種掛法

| 入口 | 表達式裝在 | 控制器還能打 key | 節點數 |
|---|---|---|---|
| `controls=[...], createGroup=True` | 新群組 `<ctrl>_wave` | ✓ | 每節 +1 |
| `controls=[...], createGroup=False` | 控制器本身 | — | 不變 |
| `groups=[...]` | 你給的群組 | ✓（控制器在群組底下） | 不變 |

`createGroup=True` 建的是**零位移群組**，插在控制器與它原本的父節點之間：控制器
的世界位置、局部數值、既有關鍵影格全部不動，波動只加在新群組上，兩者互不干擾
（實測：控制器手動轉 20°，波動照樣疊加）。名稱撞名自動加序號（`_wave1`）。
拆除時把控制器接回原本的父節點並刪掉群組。

## 範例（使用者場景實測）

10 節、每節 2 單位、全長 18，`controls` 清單 ＋ `createGroup=True`：

| 設定 | 尾端世界 Y 擺幅 |
|---|---|
| amp 8 / len 自動 18 | **±1.18（目前樣本）** |
| amp 8 / len 24 | ±2.06（波長拉長，S 更誇張） |
| amp 10 / len 24 | ±2.57 |
| amp 5 / len 12 | ±0.07（太細，看不出來） |

`waveLength` 太短、鏈又長時，相鄰節相位差接近半個波，正負互相抵消，尾端反而
不動。看不到波動時**先把 waveLength 加到接近或大於鏈長**。

## 不做的事／已知限制

* 這個模組本身沒有 UI；介面在 `thTentacleWaveUI.py`（獨立小視窗＋可併進
  `ThUiMain` 的 toolbox），shelf 按鈕由主工具 `install.py` 安裝（「動畫」分頁）
* UI 的「▶ 預覽相位」會同時轉動**目前層數的每一層**相位（三軸層轉 `PhaseX/Y/Z`），
  停止後還原、不留 key；參數區停用時走共用 QSS 的 `:disabled` 灰色
* 不刪使用者原本的關鍵影格；拆除後有動畫曲線的通道保持原值
* 表達式**不含 `time`**：播放不會動，動畫完全靠 key `wavePhase`（`waveSpeed` 已移除）
* `controls` 的清單順序就是根 → 尾，工具不自動排序；不確定就依點選順序（
  `thGetSelectedChainF()`）或先點根再點下一顆
* `groups` 模式只吃 DAG 父子鏈；約束型（非父子）鏈要自己確認驅動關係
* `createGroup=True` 會新增節點（每節一個 `_wave` 群組），不想動場景結構就用
  `createGroup=False` 或給 `groups`

## 增減控制器免重跑（`thRebuildTentacleWaveF`）

鏈加了一節、減了一節之後，波跟不上時跑一次重建，**不用拆掉重掛、也不會掉已打的 key**。

```python
import thRigToolsFiles.thTentacleWave as tw
tw.thRebuildTentacleWaveF('ctrl')                 # 從 meta 記的根控制器重走一次 hierarchy
tw.thAddTentacleWaveF('ctrl', rebuild=True)       # 同一段程式的另一種入口
```

**什麼時候用**：控制器數量變了（加長、減節、換父層導致 hierarchy 走法改變）。
參數（`waveAmp` 那些）不用重設——它們原封不動。

**它動了什麼**

| 動作 | 說明 |
|---|---|
| 刪掉並重建 expression 節點 | 文字＋`thWaveMeta`；新文字用**現在的**鏈長重算每節的 `u` 與距離 |
| 依 `waveLayerCount` 重算層數 | 層數變多就補第 3／4 層的屬性與表達式項；變少就照「降層」規則處理 |
| `layer` 模式補插／還原 `_wave` 群組 | 新節自動包一層、被移掉的節還原原本父節點（群組空了才刪） |
| 補上「原本缺少」的 `wave*` 屬性 | 只補缺的，用現在的定義 |
| 把「不在新 driven 清單裡」的舊通道歸零 | 只在**沒有 key、也沒有接線**時才歸零 |

**它絕對不動什麼**

* **驅動目標**：`direct` 模式原本驅動誰就還是誰——給 `controls=` 建的驅動控制器本身，
  自動抓鏈建的驅動鏈上的 `_grp3`；`layer` 模式還是原本的 `<ctrl>_wave` 群組。
  重建只看 meta 記的 `targetKind`（`control`／`group`／`wave`），**不從 hierarchy 反推**，
  所以波形不會從控制器搬到它的父群組
* 已建立的那幾層屬性（預設 2 層＝15 個）的名字、型別、min/max、enum、軟範圍（形狀不符只回 warning）
* 這些屬性上的**動畫曲線**——`wavePhase`／`wave2Phase` 的 key 數量、時間點、值都不變
* 其他節點的值與連線

`targetKind` 是 C2 之後補的欄位（舊 meta 沒有）：讀舊 meta 時用「`groups` 是否等於
`controls`」反推——相等就是 `control`（驅動控制器本身），不相等就是 `group`（驅動 `_grp3`）。
所以同一條鏈重建後，表達式文字**逐位元相同**（節點名稱也沿用 meta 記的原字串）。

為什麼做得到：掉 key 的兇手是 `deleteAttr`（舊的拆除函式 `thRemoveTentacleWaveF`
會刪屬性，Maya 連動畫曲線一起刪）。重建完全不呼叫那條路徑，只換表達式節點。

**不做／限制**

* `rebuild=True` 不能同時改參數（要改參數就重掛，重掛會重建屬性、key 會消失）
* 沒有 `thWaveMeta` 的表達式（手改過、或更舊版本建的）會**明確報錯**，不會瞎猜；
  這時只能用 `thRemoveTentacleWaveF()` 拆除後重掛
* reference 進來的鏈一樣擋
* `groups` 模式（沒有控制器清單）只能沿用原本的群組，無法自動跟隨 DAG
* 鏈上沒有 `<ctrl>_grp3`（例如直接選一排 transform 掛波）時走不了 hierarchy：
  重建會**沿用 meta 記的控制器清單**並回一筆 warning，鏈若真的增減了要自己給 `controls=`
* 重建是**手動觸發**：表達式裡的 `u`／距離是產生時寫死的常數，不會自己跟著 DAG 變

## 自驗

```
mayapy ThRigTools\tests\run_tests.py
```

`test_tentacle_wave.py` 覆蓋：抓鏈、控制器清單＋自動建群組、不建群組直接驅動、
名稱撞名加序號、選取轉清單、屬性與連線、數值對公式、**播放（時間）不會改變波形**、
根部不動、振幅線性、`waveEnable`、`wavePhase` 無硬限也無軟限且 ±360 等於原波形、
舊屬性自動換新（`waveSpeed`／`waveTipPin` 會被清掉）、
兩層各自選軸、單層關閉不影響另一軸、兩層 90° 時尾端畫圓（螺旋）、雙軸同相、
總開關同時蓋掉兩層、enum 屬性、尾部鎖定窗口、起始窗口、軟性範圍不夾值、
translate 模式、layer 還原、拆除還原（含根控制器在世界層的情況）、平行軸擋下、
**指定主彎曲軸**、**播放方向反向（正負號相反）**、**兩條鏈互不影響**、
**同名角色兩個命名空間各自獨立**、**reference 節點被擋下**、錯誤參數、
**rebuild 只換表達式（屬性與 key 不動、0 次 deleteAttr）**、**rebuild 加節／減節**、
**layer 模式 rebuild 補群組**、**無 meta／無表達式／reference 時重建要報錯**、
**多層（`MAX_LAYERS` 資料驅動、2 層表達式 sha256 與舊版逐位元相同、只建 2 層屬性、
4 層各自作用、層數 clamp、override 指向不存在的層要先擋、降層保 key、改層數後 rebuild、
`rebuild=False`、拆除清乾淨、沒有 `_grp3` 時退回 meta 的控制器清單）**、
**驅動目標不變（direct 重建／2→4→2 表達式逐位元相同、driven 不出現 `_grp3`、layer 模式
仍是 `_wave` 群組）**、**layer 回傳的路徑全部存在（UI 拿 controls[0] 查得到、按移除拆得乾淨）、
兩種模式移除後都是 0 表達式／0 群組／0 屬性、`_wave` 群組名稱不再塞整條路徑、
同名兩份 rig 各裝一條互不影響、短名歧義時明確報錯、改名後仍找得到並拆得掉**。
UI 的契約測試在 `test_tentacle_wave_ui.py`（不開視窗，只釘名字與資料）。

## 版本與「載到舊版」自檢

* 核心模組有 `__version__`（目前 **1.4.2**），視窗標題是 `Tentacle Wave v<版本>`。
  按完主工具 shelf 按鈕後 Script Editor 會印 `[TentacleWave] 已載入 1.4.2（<路徑>）`。
* 標題版本 ≠ 磁碟版本時，UI 會**關掉舊視窗重建**（不再重用舊視窗）。
* 主工具 `install.py` 的 shelf 按鈕（以及現在拖一次／執行 `install.py` 就會立即跑的重新載入流程）除了清 `sys.modules`，還會清 **`thRigToolsFiles` 套件上的舊模組屬性**：
  只清 `sys.modules` 時，UI 的 `from . import thTentacleWave as tw` 會拿到父套件上
  **舊的那一份**——實測過「印出的版本是新的、UI 卻跑舊核心」。這是第四種「載到
  舊版」機制，2026-11-13 修掉並用 live Maya 驗證。

## 變更記錄（近版）

* **1.4.2**（2026-11-14，使用者要求）：「建立相位動畫」改吃面板的**預覽速度**
  （度／格）：總角度＝速度 × 格數，預覽看到多快、烘出來就多快
  （`thKeyTentacleWavePhaseF(..., degreesPerFrame=15)`）；速度 0 會明確報錯。
* **1.4.1**（2026-11-14，使用者回報「按烘焙沒效果」）：
  ① 新增 `thKeyTentacleWavePhaseF()`／UI 的「建立相位動畫」按鈕：一鍵替每層相位
  打 0°→360°（三軸層 X／Y／Z 各一組、保留層間相位差），解決「相位沒 key 就沒有
  東西可烤」的落差。
  ② 烘焙被拒時，原因同時寫在按鈕旁那一行（淡紅），不再只有狀態列一行。
* **1.4.0**（2026-11-14，使用者要求）：
  ① 新增烘焙：`thBakeTentacleWaveF()`／`thClearTentacleWaveBakeF()`，把波動寫成
  `rotate` key（可烤到獨立 anim layer），烘焙時暫停表達式、清除時接回。
  ② 切到三軸時三軸振幅若全是 0，用 legacy 振幅補上（`seededAmps`），否則相位轉了
  也不動——這是使用者「按預覽沒效果」的根因。
  ③ UI：新增「烘焙」區塊；「鏈」群組標題改成與觸手跟隨一致的「控制器（依選取順序）」；
  預覽在所有振幅都是 0 時直接提示。
* **1.3.1**（2026-11-14，使用者要求）：狀態訊息移出「鏈」群組框、改掛在面板主
  layout（與觸手跟隨一致），不再被群組邊框框住、可用寬度不再扣群組內距。
  版面契約測試 `test_status_label_sits_outside_chain_group`。
* **1.3.0**（2026-11-14，使用者要求）：新增 `thGetInstalledTentacleWaveRootsF()`
  與 `thRemoveAllTentacleWavesF()`，給 UI 的「場景中已安裝的效果」面板用。
  身分一律用 `rootUuid` 追（不破壞「同名兩份 rig」那條硬規則），回傳與 UI 儲存
  的都是完整路徑，短名只出現在畫面文字。證據見
  `docs/tools/l3_smoke_tw_installed.py`（24 項 PASS，含「場景有他人安裝就跳過移除全部」）。
