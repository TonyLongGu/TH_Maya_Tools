# 工具 UI 版型規範（ThRigTools）

> 2026-11-12 訂定。目的：同一個外掛裡的工具視窗長得一樣，新工具不必再自己想版面。
> 舊工具已經符合這份規範的不用動；新工具、或動到版面時照這份做。
> 新增工具的完整流程、檔案結構、可複製骨架與交付關卡見
> [docs/NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md)。

## 1. 屬性列＝標籤＋欄位

一列屬性的長相固定三件事：

| 項目 | 規則 |
|---|---|
| 對齊 | 標籤**靠右**，貼著右邊的欄位 |
| 冒號 | 標籤結尾**一個半形冒號** `:`（全形 `：` 不用，跟現有字串一致） |
| 欄寬 | 同一組裡的標籤共用一個欄寬，欄位從同一條線開始 |

理由：這個外掛一百多個表單版面（`ThUiFormLayout`）本來就是右對齊加冒號；手排的列
跟著同一套，工具之間才不會一個靠左一個靠右。

## 2. 表單式版面：`ThUiFormLayout`

大多數工具用這個（`rig/ui/widgets.py`）：

```python
layout = ThUiFormLayout()          # 已經設好右對齊＋欄位自動長寬
layout.setWidget(index, QtWidgets.QFormLayout.LabelRole, label)
layout.setWidget(index, QtWidgets.QFormLayout.FieldRole, widget)
```

* 標籤文字**自己寫冒號**（`ui.toolboxes_3.rotate_order.select_obj_apply` 這類語意 key 的
  譯文可含冒號），因為字串是翻譯單位，冒號留在詞條裡翻譯時才看得到完整語意。
* 一列要塞多個控件（數值框＋勾選＋按鈕）時，`FieldRole` 放一個 `QHBoxLayout`。

## 3. 手排的列：`ThUiFieldLabel`

像「滑桿列」「讀取欄」這種不是表單的列，標籤用 `ThUiFieldLabel`，不要再用
`QtWidgets.QLabel(...)` 加 `setMinimumWidth(...)`：

```python
label = ThUiFieldLabel(tr_key='spring.ui.tentacle_spring.root_controller')
row.addWidget(label)
```

它會自動：右對齊、補冒號、套 `ThUiConfig.fieldLabelWidth`（預設 56，乘 `pxSize`）。

* 文字已經有冒號就不重複補，所以舊字串直接搬過來也不會變成 `::`。
* 要換成左對齊或去掉冒號，改類別屬性 `ThUiFieldLabel.alignment`／`.colon` 一處生效。
* **欄寬不要自己寫死**：同一組的標籤交給下面的欄寬對齊，否則「尖端增益:」這種
  4 個字的一定會比「振幅:」寬，冒號就歪掉。

### 欄寬怎麼對齊（重要）

寫死 56 不夠：換字型、換語言、字串長度一變，寬的那個就會把冒號推出去。
`thTentacleWaveUI.py` 的 `_alignFieldLabelsF()` 是正確做法，新工具照抄：

```python
def _alignFieldLabelsF(self):
    labels = self.findChildren(ThUiFieldLabel)
    width = 0
    for label in labels:
        metrics = label.fontMetrics()
        width = max(width, metrics.horizontalAdvance(label.text()))
    width = max(width, ThUiConfig.fieldLabelWidth * ThUiConfig.pxSize)
    width += 3 * ThUiConfig.pxSize        # QSS 的 padding-right
    for label in labels:
        label.setFixedWidth(width)
```

三個重點：

1. **用標籤自己的字型量**（`label.fontMetrics()`），不是工具箱的字型，也不是寫死像素。
2. **等 QSS 的字型套上再量**：QSS 的 `font-size: 12px` 要等第一次顯示（polish）
   才生效，所以在 `showEvent` 量；在 `__init__` 量會量到 Maya 預設字型而偏小。
3. **隱藏的列也一起量**（第 3、4 層），不然展開時欄寬會跳。

表單式版面不用做這件事：`ThUiFormLayout` 由 Qt 依最寬標籤自動決定欄寬。

### 狀態訊息顏色（2026-11-14 使用者定案）

兩支觸手工具共用一組顏色，不要各自發明：

| 訊息類型 | 顏色 | 例子 |
|---|---|---|
| 一般提示／成功 | `rgb(150,200,170)` 綠 | 尚未烘焙、尚未判定、已套用預設、已讀取 10 節 |
| 失敗 | `rgb(220,150,140)` 淡紅 | 讀取失敗、找不到控制器、烘焙被拒 |

* 全域 QSS 把 `QLabel#annotation` 固定成紅的，所以**每一條狀態文字都要自己指定顏色**，
  否則「尚未烘焙」看起來像報錯。
* 「場景安裝是舊版、請按安裝 / 更新」這種升級說明是提示，不要整行轉紅
  （`thTentacleSpringUI._checkVersionF` 2026-11-14 修）。
* 驅動來源、烘焙狀態這類唯讀標籤同樣套這條規則。
* **狀態訊息放在「鏈」group box 之外**（2026-11-14 使用者定案）：與觸手跟隨面板
  一致，排在「鏈」與「第 1 層」之間；留在群組框裡會被邊框框住、看起來像在講
  清單本身，可用寬度也少了群組內距（`thTentacleWaveUI._statusSectionF`）。
* **唯讀狀態行一律「標籤：內容」單行、左對齊、同一個顏色**（2026-11-14 使用者定案）：
  `驅動來源：沒有動作來源（不寫 key、不能烘焙）`。不要做成「奶油色標籤＋綠色內容」
  的兩欄，右對齊的標籤會跟下面整行左對齊的狀態訊息錯開，兩種顏色也難讀。

### 操作回饋：print 與 `thGetSysMessageF` 的邊界（2026-12-17 查證）

一次性工具（按一下對目前選取做一次操作，例如髮片轉曲線、CV 點平滑、XGen guide
校正）**不建立狀態列、結果框或日誌控件**，一律用 `_printF` 把訊息 `print` 到
Maya Script Editor，固定加工具前綴 `[th<Name>]`；成功／失敗／空選取都要印出可讀
訊息（key 來自三語 catalog）。場景安裝型（Spring／Wave）才使用狀態列，規則見下方
「狀態訊息顏色」。

```python
TOOL_LOG_PREFIX = '[thNewTool]'

def _printF(self, text):
    """一次性工具的回饋一律 print 到 Maya Script Editor，加工具前綴。"""
    lines = str(text or '').splitlines() or ['']
    for line in lines:
        print('%s %s' % (TOOL_LOG_PREFIX, line) if line else TOOL_LOG_PREFIX)
```

框架確實有 decorator `thGetSysMessageF`（`rig/_boot.py:107`），但它是舊
`ThUiMain` 工具箱方法專用，**不是新工具 UI 的回饋層**：

| 情境 | 是否有效 | 說明 |
|---|---|---|
| 舊 `rig/ui/toolboxes_*` 方法（`@thGetSysMessageF`） | 有效 | 捕捉 print／stdout，寫進 `ThUiMain.instanceCls.log`（主視窗底部日誌框）；例外被吞掉並把 traceback 寫進日誌 |
| 新工具 `th<Name>UI.py`（含嵌入 `ThUiMain`） | 不適用 | UI 模組 globals 沒有 `ThUiMain`，decorator 找不到目標 UI；新工具維持 print 到 Script Editor |
| `ThUiOther` 獨立視窗 | 不適用 | 沒有 `.log` 控件，訊息無處可寫 |
| 背景執行緒／計時器 | 不適用 | `redirect_stdout` 是 process-global，只適合同步單執行緒操作 |

因此新工具**不要套 `@thGetSysMessageF`，也不要自己加日誌框／狀態列假裝接到 UI**；
若主人要讓新工具輸出進主視窗或獨立視窗日誌，需先擴充框架 decorator 並經主人確認。
完整調查與正確用法示例見 [NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md) §5。

### 停用時要整列停用（標籤才會變灰）

`ThUiFieldLabel` 的灰色靠 QSS `QLabel#fieldLabel:disabled`，只有**標籤自己**
被停用才生效：

* 控制項與標籤包在同一列的（`_SliderRow`、「軸向」／「軸模式」那種標籤＋下拉）
  → 對那一列 `setEnabled(False)`，不要只停用列裡的下拉。
* 只停下拉的結果：欄位變灰、標籤還是奶油色，看起來像還能按
  （`thTentacleWaveUI` 2026-11-13 修的就是這個）。
* 本來就可以在「還沒掛載」時操作的控制（根控制器、主彎曲軸）**不要**跟著停用。

### 清單與列表高度滑桿

* 清單（`ThUiListWidget`）的高度滑桿一律放在清單**下方**（2026-11-13 使用者定案，
  原本主工具在上、觸手波動在下，統一成下方）：`rig/ui/toolboxes_1.py` 的
  「列表工具/ 選擇集」、`toolboxes_4.py` 的標籤列表、`thTentacleWaveUI` 的「鏈」都照這個排。
* 點清單的一節＝在場景選取那個節點（`cmds.select(node, r=True)`）；清單顯示短名，
  完整節點名存在 item 的 `UserRole`，選取要用完整名字。
* **鏈的三顆按鈕也放在滑桿下方**（2026-11-14 使用者定案）：順序固定
  **讀取選取 → 補齊下游 → 選取鏈**，三顆同寬。不要放回清單上方。
  `補齊下游` 是原本的「抓命名鏈」，改名後不要再出現舊字。

### 按鈕命名要統一（2026-11-14 使用者定案）

同一個功能在每個工具都用**同一個字**，不要一個工具叫「清空」、另一個叫「重置」；
使用者會在兩個面板之間切換，兩套說法只會讓人選錯。現行對照表：

| 功能 | 固定用字 | 不要用 |
|---|---|---|
| 只把面板清回預設（清單、參數、狀態列），**不動場景** | `重置` | 清空、重設、清除 |
| 重掃場景裡已安裝的效果（不把目前選取當成安裝） | `重新掃描` | ↻ 圖示、刷新、重讀 |
| 拆掉場景裡**所有**安裝（不動控制器／骨架） | `移除全部` | 全部移除、清除安裝 |
| 拆掉目前這套 | `移除` | 拆除、刪除安裝 |
| 把設定寫到場景（第一次是建立、之後是更新） | `安裝 / 更新`；純套用一組數值用 `套用` | 執行、套用全部 |

實作用模組常數釘住（`thTentacleWaveUI.LABEL_RESET` / `LABEL_RESCAN` /
`LABEL_REMOVE_ALL`），`tests/test_tentacle_wave_ui.py` 會比對字串，改名就會轉紅。
新面板照這張表取名；表上沒有的功能先問，不要自己發明第三種說法。

### 數值框寬度要統一

滑桿後面那個數值框（`ThUiDoubleSpinBox`／`QSpinBox`）同一區塊內**固定同一個寬度**
（`thTentacleSpringUI` 用 58px），不然 `0.28` 和 `1440` 會讓右緣參差不齊。
做法與標籤相同：在 `showEvent` 一起算，`setMinimumWidth`＋`setMaximumWidth` 同時設。

標籤太長時**不要**讓它把滑桿壓短：把單位搬到 tooltip（例如「角速度上限」＋
tooltip 寫度／秒），標籤文字留在 4–6 個字以內。

## 4. 預設樣式（`files/style/th_theme.qss`，由 `thRigToolsFiles/th_theme.py` 產生）

主題只有一份原稿：`ThRigTools/thRigToolsFiles/files/style/th_theme.qss`——就是**縮放倍率 1**
的樣子（134 條規則、154 個 px 值），顏色與數值不要在這裡以外的地方改。
`ThRigTools/thRigToolsFiles/th_theme.py` 只 import PySide（PySide6，退回 PySide2）與標準庫，
**不 import maya**，負責讀檔、換算：

| 呼叫 | 結果 |
|---|---|
| `th_theme.build(1)` | 與改版前 `ThUiConfig.getQss()` 逐字元相同（`tests/fixtures/qss_scale1.txt` 釘住） |
| `th_theme.build(2)` | 每個 px ×2；顏色、規則順序、`rgb(...)`／`stop: 0`／`0px` 全部不動 |
| `th_theme.palette()` | 深色 `QPalette`：Window `rgb(50,50,50)`、Base `rgb(40,40,40)`、Text `rgb(222,222,222)`、Highlight `rgb(80,125,135)`… |
| `th_theme.apply(widget, scale)` | 等於 `widget.setStyleSheet(th_theme.build(scale))` ＋ `widget.setPalette(th_theme.palette())` |

主工具走同一條路：`ThUiConfig.getQss()` 就是 `th_theme.build(ThUiConfig.pxSize)`，
所以 `preferences.json` 的 `UI Size` 行為不變。換算只認 `-?數字px`，四捨五入到整數。

**只套在自己建立的頂層視窗**（`ThUiMain`、`ThUiOther`、`ThUiProgressBar`、
`thShowTentacleWaveWindowF` 開的視窗）。Maya 的 QApplication 是共用的，
**絕對不要**呼叫 `QApplication.setStyleSheet`／`QApplication.setPalette`——那會改到主人
整套 Maya 介面；`th_theme.apply(None)` 會直接報錯提醒。

### UI Size（`pxSize`）換算規則

`preferences.json` 的 `UI Size` 存進 `ThUiConfig.pxSize`。**新增元件的尺寸一律乘
`pxSize`**，寫法用 `ThUiConfig.pxF(設計值)`：

```python
self.setMinimumHeight(ThUiConfig.pxF(60))     # 1 倍 60px、2 倍 120px
self.resize(ThUiConfig.pxF(300), ThUiConfig.pxF(500))
```

* `pxF(值)` 在 `pxSize = 1` 時等於原值，所以舊版面逐像素不變；不要直接寫 `60`。
* 清單高度滑桿的語意是「滑桿值＝幾 px（在倍率 1 時）」，實際高度＝值 × `pxSize`
  （`ThUiListWidget.setHeightFromSliderF()`）。
* `ThUiMain` 在 `pxSize > 1` 時會依最長按鈕的 `sizeHint` 把最小寬度／視窗寬度撐開
  （`_fitWidthF()`），並用 `_syncContentWidthF()` 同步捲動區內容與長按鈕的最小寬度；
  避免「先 640、後來才撐到 1031」時內容圖層沒跟著寬、字仍被裁。1 倍完全不調整。
* 內距、間距、分隔線粗細、視窗初始／最小尺寸都算尺寸，一樣要乘。
* QSS 的 `font-size`、`padding`、`height` 由 `build(pxSize)` 自動換算，不要另外乘。

### 這些 QSS 沒覆蓋到的控件

2026-12-13 在 Maya 2027 深色介面實測，補了以下會冒出系統亮色的地方；顏色全部沿用
上面既有調色盤：

| 選擇器 | 作用 |
|---|---|
| `QAbstractScrollArea::corner` | 捲軸交角的小方塊，底色 `rgb(50,50,50)` |
| `QTableWidget::item`／`QTableView::item` | 表格列內距、文字色、`:hover`／`:selected` 選取色 |
| `QTableCornerButton::section` | 表格左上角（列標題與欄標題交會） |
| `QMessageBox`／`QMessageBox QLabel` | 訊息框底色與標籤色、內距 |

**QToolTip 維持 Maya／系統樣式，這是刻意的**：tooltip 是全域的，只能靠
`QApplication.setStyleSheet` 改，而那會連主人整套 Maya 介面一起改；不值得為了一個
提示框動全域設定。

### 在別的工具裡重用（不需要 Maya）

三段都可以直接貼，選一個符合你情況的：

```python
# 1) 自己的 PySide 程式：把 thRigToolsFiles 加進 sys.path，一行套上去
import sys
sys.path.insert(0, r"<...>\ThRigTools")       # thRigToolsFiles 的上一層
from thRigToolsFiles import th_theme

th_theme.apply(self)                          # 1 倍，跟主工具一模一樣
th_theme.apply(self, 1.5)                     # 1.5 倍
# self 換成你自己的頂層視窗；不要傳 None（會去改共用的 QApplication）
```

```python
# 2) Maya 裡的新工具／工具箱分頁：跟著主視窗的全域倍率走
from thRigToolsFiles.rig.core import ThUiConfig

ThUiConfig.applyThemeF(self)                  # QSS ＋ palette，與主視窗同一個倍率
```

```python
# 3) 只想要這份外觀、不想裝整套：把 th_theme.py 與 files/style/th_theme.qss
#    照原相對位置複製進自己的套件，路徑由 __file__ 推算，不必改程式
import th_theme

myWindow.setStyleSheet(th_theme.build(1))     # 只要字串時用 build()，自己套在自建視窗
```

### 這些樣式管到什麼

| 選擇器 | 作用 |
|---|---|
| `QLabel` | 標籤基本色 `rgb(230,190,140)`、透明底 |
| `QLabel#fieldLabel` | 屬性列標籤（`ThUiFieldLabel` 自動套 objectName），與欄位留 3px 間隙 |
| `QLabel#annotation` | 說明文字（紅字），用 `ThUiLabelAnnotation` |
| `QLabel:disabled` | 列被停用時標籤變灰 `rgb(130,130,130)`，避免「看起來還能按」 |
| `QLabel#fieldLabel:disabled` | 同上，但 id 選擇器權重較高，必須另寫一條，否則欄位標籤還是奶油色 |
| `QPushButton:disabled` | 停用按鈕底色 `rgb(70,70,70)`、字 `rgb(120,120,120)`；`:hover` 也壓住 |
| `ThUiAppPushButton.DISABLED_QSS` | 這顆按鈕自己 `setStyleSheet`，會蓋掉視窗的 QSS，所以停用灰色在它自己的樣式裡也有一份 |
| `QComboBox#thQComboBox:disabled` | 停用下拉底色 `rgb(60,60,60)`、灰字、暗邊框 |
| `QSpinBox:disabled`／`QDoubleSpinBox:disabled` | 停用數值框同上 |
| `QSlider::handle:horizontal:disabled`／`::sub-page:horizontal:disabled` | 停用滑桿把手與已填段變灰 |
| `QCheckBox::indicator:disabled` | 停用勾選框變暗 |

顏色、間距都走 QSS；**不要在工具裡寫 `setStyleSheet('color: ...')` 蓋掉版型**，
只有狀態色（例如狀態列紅／綠）例外。不指定字重（Qt 的 `Light` 這類關鍵字不生效，
數字字重會讓 2024/Qt5 與 2025+/Qt6 不一致）；要調字重先確認兩個版本的實際結果。

## 5. i18n（集中式 service＋語意 key catalog，即時切換）

舊 `.ts/.qm`／`ThLanguage.tr('中文原文')`／`QTranslator` 路線已完整移除，
改用 `thRigToolsFiles/i18n/`：

* **catalog**：`thRigToolsFiles/files/languages/{zh_TW,zh_CN,en}.json`（UTF-8）。
  key 是語意 ID（例如 `ui.toolboxes_2.rename.batch_rename`），不再用中文原文當 key；
  繁體中文也是正式 locale。值支援 named placeholder（`{p0}`、`{ratio:.2f}`）。
* **service**：`ThI18n`（`thRigToolsFiles/i18n/service.py`）提供
  `languageChanged` signal、`tr(key, **params)`、`setLanguage(lang)`（先驗證並原子寫回
  `preferences.json`，UTF-8；載入／寫入失敗時維持舊語系、不發 signal 並回傳 False，
  不會出現記憶體與 UI 半套狀態）與缺 key 警告／fallback（目前語系 → zh_TW → key）。
  切換語言不再需要重新啟動工具或重載模組；偏好設定的語言 radio 在失敗時會還原勾選。
* **placeholder**：catalog 與呼叫端一律使用 named placeholder（`{p0}`、`{count}`、
  `{ratio:.2f}`、`{name!r}`），**不可**再用舊式 `%s`/`%d`、`{}`、`{!r}` 或在
  `tr(...)` 外面接 `.format()`／`%`。`validateCatalogsF()` 會拒絕舊式 placeholder 並檢查
  三語 placeholder 集合一致；`validateSourcePlaceholdersF()`（`ui_i18n_check.py` 預設
  會跑）會掃原始碼字面 key，抓缺參數、多參數、參數名打錯與未知 key。
* **UI 綁定**（`thRigToolsFiles/i18n/binding.py`）：
  * 靜態文字：`ThUiAppPushButton(tr_key=...)`、`thTrLabelF` / `thTrGroupBoxF` /
    `thTrCheckBoxF`、`bindText(widget, key, prop, **params)`；`setKeyText` 可覆寫同一
    widget/property 的最新 key/params（狀態改變時使用），重複綁定不會重複接
    `destroyed`。
  * 狀態相依／版面重算：`bindCallback(owner, callback)`（owner weakref＋destroyed 自動
    解除；bound method 以 `WeakMethod` 持有，不阻止 owner 被 GC；普通 function／lambda
    不可捕獲 owner 形成強參照）。`ThUiOther` 關閉時會 `deleteLater`，不留殘留 callback。
  * combo/list item：`addTrItem` / `addLabelItem` / `setItemKeyText`，key/params 存在
    item data，切換時依 index 更新文字，不動 userData 與 currentIndex。
  * widget 都以 weakref 持有，destroyed 時自動解除，不需手動清理。
* **語意 key 規則**：
  * Python 原始碼不可再出現 `ThLanguage.tr('中文')` 或使用者可見中文硬寫；
    UI 文字一律走 `tr('key')` / `tr_key='key'` / 綁定 API。
  * 不再用譯文當邏輯 key（例如 main 的 mode 按鈕用 `common/skin/ctrl/anim` 穩定 id，
    combo 以 `userData` 或 index 判斷，不用 `currentText()`）。
  * 「固定標籤的冒號留在翻譯詞條裡；動態文字才在程式附加」原則不變；
    `ThUiFieldLabel` 仍會對沒有冒號的詞條自動補冒號（`:`／`：`）。

### 檢查工具

```
python docs/tools/ui_i18n_check.py          # 檢查三語 key／placeholder／冒號一致性
python ThRigTools/tests/test_i18n.py        # 純 Python service／binding／catalog 測試
```

`ui_i18n_check.py` 驗證：三語系 key 集合一致、譯文非空、key 命名合法、
只允許 named placeholder（拒絕 `%s`／`{}`／`{!r}`）、placeholder 集合三語一致、
呼叫端字面 key 的參數不缺不多、冒號（半形 `:`／全形 `：`）結尾三語一致。

### 新增字串

1. 在 `zh_TW.json`、`zh_CN.json`、`en.json` 加上同名語意 key（建議
   `<範圍>.<工具>.<用途>`，例：`wave.ui.tentacle_wave.bake`）。
2. placeholder 用 named 形式（`{count}`／`{p0}`），三語系 placeholder 需一致；
   格式化時直接呼叫 `tr('key', count=n)`，不要在 `tr(...)` 外面接 `.format()`／`%`。
3. 狀態相依文字用 `setKeyText`／`bindCallback`，不要只存格式化後字串。
4. 執行 `python docs/tools/ui_i18n_check.py` 與測試。

## 6. 新工具檢查表

> 這張表只管版型；檔案結構、原型→升格流程、模板（`docs/templates/new_tool/`）、
> 靜態檢查與完整交付關卡見 [docs/NEW_TOOL_GUIDE.md](NEW_TOOL_GUIDE.md)。

- [ ] 版面用 `ThUiFormLayout`；手排列的標籤用 `ThUiFieldLabel`
- [ ] 標籤都靠右、結尾一個冒號
- [ ] 手排列有跑 `_alignFieldLabelsF()`（量測欄寬，不寫死）
- [ ] 沒自己寫顏色／字級
- [ ] 新元件的寬高、內距走 `ThUiConfig.pxF()`（`UI Size = 2` 會跟著放大）
- [ ] 列被停用時看得出變灰（整列 `setEnabled(False)`，不是只停用欄位）
- [ ] 清單高度滑桿放在清單下方；點清單一節＝在場景選取
- [ ] 一次性工具不新增狀態列／結果框／日誌控件，操作回饋用 `print`＋`[th<Name>]` 前綴（`@thGetSysMessageF` 只限舊 `ThUiMain` 工具箱方法，見 §3）
- [ ] 開發期預設直接開啟 UI 檔在 Script Editor 執行整份檔案（direct-run；尾端 dev run 呼叫共用 `thDevRunUiF`→`thDevRunF`），不需要安裝檔；只有例外要把個別 UI 做成獨立安裝檔分享給別人或需要 dev shelf 按鈕時，才用 `ThRigTools/dev/install_<Name>.py` 薄 wrapper 呼叫共用 `ThRigTools/dev/thDevInstall.py`（另建 `DEV <WINDOW_TITLE>` 按鈕、只開 `ThUiOther` 原型窗）；不碰正式 `TH RIG TOOLS` 按鈕／共用 `install.py`，升格後（若有建 wrapper）刪 wrapper 並跑 `thDevUninstallF`
- [ ] 動到翻譯字串後跑 `mayapy docs/tools/ui_i18n_check.py`

## 7. 變更紀錄

* 2026-11-12 初版。新增 `ThUiFieldLabel`、`ThUiConfig.fieldLabelWidth`、
  `QLabel#fieldLabel` 與 `QLabel:disabled` 兩條 QSS；`thTentacleWaveUI.py` 的
  8 個手排標籤改用它（原本靠左、無冒號）。
* 2026-11-12 修正欄寬：原本寫死 56，`尖端增益:` 較寬會把冒號推歪；改成
  `showEvent` 用實際字型量最寬的標籤（含隱藏列），55 個標籤同寬、冒號同一 x。
  另新增 `docs/tools/ui_i18n_check.py`（冒號一致性檢查／修正）。
* 2026-11-12 重出 `.qm`（lrelease 6.10.3，783 條全 finished）；`en.qm` 反映
  `en.ts` 的 2 條冒號修正。另修 `toolboxes_5.py` 唯一沒有冒號的表單標籤
  （`輸出模型列表` → `輸出模型列表:`，沿用既有 `out models:` 譯文）→ 293／293。
* 2026-11-12 補齊「停用」樣式：`QPushButton`／`QComboBox`／`QSpinBox`／
  `QDoubleSpinBox`／`QSlider`／`QCheckBox` 的 `:disabled`，以及
  `QLabel#fieldLabel:disabled`（id 選擇器權重較高，沒補就還是奶油色）。
  `ThUiAppPushButton` 自己 `setStyleSheet`，另加 `DISABLED_QSS`。
* 2026-11-13 版面統一：`thTentacleWaveUI` 的列表高度滑桿改到清單**下方**（同日
  使用者定案：全專案統一下方，主工具「列表工具/ 選擇集」、標籤列表一起改，
  測試在 `tests/test_ui_layout.py`）；「軸向」「軸模式」改成
  整列停用，未掛載時標籤也變灰（QSS 早就有了，缺的是把標籤一起停用）；鏈清單點一下
  ＝在場景選取那一節；觸手波動的「主彎曲軸」移到「根控制器」正下方。
  翻譯：新增 3 條（897 條），`en.qm`／`zh_CN.qm` 用 lrelease 6.10.3 重出。
* 2026-12-13 修正 UI 縮放與 QSS 字重：`ThUiAppPushButton` 不再把全域
  `ThUiConfig.pxSize` 重設成 1，`preferences.json` 的 `UI Size` 從主視窗路徑真的
  生效（`main.py` 先建按鈕、後 `getQss()` 也沒問題）；刪除無效的
  `font-weight: Light`（不指定字重、維持 Qt 預設 400，避免 Qt5／Qt6 不一致）；
  合併重複的 `QHeaderView::section`；刪除從未被呼叫、在 Maya 內也無效的
  `ThInitUi.highDpF()`。測試：`tests/test_ui_theme_px.py`。
* 2026-12-13 QSS 抽成獨立主題檔：`rig/core.py` 裡 15 KB 的 f-string（127 條規則、
  151 個 px 值）原封搬成 `thRigToolsFiles/files/style/th_theme.qss`（數值不動），
  新增 `thRigToolsFiles/th_theme.py`（只吃 PySide 與標準庫，提供 `build(scale)`／
  `apply(widget, scale)`，路徑由 `__file__` 推算）；`ThUiConfig.getQss()` 改成
  `th_theme.build(ThUiConfig.pxSize)`，`build(1)` 與舊輸出逐字元相同（fixture
  `tests/fixtures/qss_scale1.txt`）。測試：`tests/test_theme_file.py`。
* 2026-12-13 主題第二片（B）：補 `QAbstractScrollArea::corner`、`QTableWidget`／
  `QTableView::item`、`QTableCornerButton::section`、`QMessageBox` 標籤等未覆蓋控件
  （顏色沿用既有調色盤）；`th_theme.palette()` 提供深色 `QPalette`，`apply()` 同時
  套 QSS 與 palette（只套自建視窗，不動 QApplication）；主視窗／獨立視窗／進度條的
  寫死尺寸（`resize(300,500)`、日誌 60、`setMinimumHeight(115/75/40)`、清單滑桿
  150/200/140 等）全部改走 `ThUiConfig.pxF()`，`UI Size = 2` 時版面與清單高度一起
  放大、`pxSize = 1` 逐像素不變。測試：`tests/test_ui_theme_px.py`。
* 2026-12-13 主題 B 第二輪：`ThUiMain._fitWidthF()` 撐寬後補
  `_syncContentWidthF()`，同步主捲動區內容與長按鈕的最小寬度；未 show／dock 尚未
  重排時手動跑一次內容幾何，修掉「視窗 1031、內容還停在 640」的截字。
  驗收腳本：`.smoke-evidence/theme2b/verify_640_to_1031.py`。
* 2026-12-15 三支外部工具（髮片轉曲線 →「通用」分頁；觸手跟隨／觸手波動 →
  「動畫」分頁，預設收起）整合進 `ThUiMain`，`install.py` 成為單一入口（一併清
  `rig` 與三支工具 UI／核心快取、父套件屬性與舊獨立視窗）；舊三支獨立安裝檔已於後續
  commit 移除，獨立視窗只保留 `thShow...WindowF()` 入口（`ThUiOther`）。三支 UI 統一
  狀態色模組常數（`STATUS_COLOR_OK`／`STATUS_COLOR_ERROR`）、
  狀態列改用 `ThUiLabelAnnotation`、內距 `4*pxSize`／間距 `2*pxSize`、數值框寬度
  走 `ThUiConfig.pxF()`（Wave 的 `SPIN_WIDTH` 不再於 import 時固化）、按鈕統一為
  「安裝 / 更新」、`QGroupBox` 不覆寫視窗 QSS；鏈清單 `UserRole` 存完整節點路徑、
  placeholder 顏色改由標準 palette；補齊三支 UI 與 `SPRING_PRESETS` 的 en／zh_CN
  翻譯（當時以 `.ts`／`.qm` 產出，2026-12-17 已全數改為 JSON catalog 並移除舊檔）
  並通過 `ui_i18n_check.py`。
* 2026-12-16 工具面板分區：CV 點平滑的「平滑選取／重置」與髮片轉曲線的
  「轉換選取／重置」移入各自既有的「平滑選項」／「轉換選項」`QGroupBox`
  （參數表下方），不另開同名框；說明文字留在框外。兩個框內於參數表與按鈕列
  之間各加一條 `ThUiSeparationLine('H')` 水平分隔線（比照鏡像工具、沿用
  `QFrame#spLine` 共用 QSS，左右對齊框內控件）；不新增小標題、不改按鈕功能。
  版面原則：工具列只有一個
  子工具列時不顯示多餘小標題（例如 `選擇: "指定" 物件`、`選擇: "序列" 物件`、
  `選擇: "相對" 頂點` 只保留 toolbox 展開標題，內部用無標題 `ThUiFrameGrp`），
  有多個子工具列或真正需要區分時才保留標題。新分區標題沿用既有
  語意 key 與三語 JSON catalog；測試：`test_curve_cv_smooth.py`、
  `test_haircard2curve.py`、`test_ui_layout.py`、`test_ui_panel_widths.py`。
* 2026-12-16 觸手跟隨面板：把框外的「安裝 / 更新、移除、重置」動作按鈕列移入
  「參數（存在根控制器上）」`QGroupBox` 底部，參數內容與按鈕列之間補一條
  `ThUiSeparationLine('H')`（沿用框架控件與 `QFrame#spLine` 共用 QSS，左右對齊框內
  控件）；不新增小標題、不改按鈕順序／tooltip／signal。「重新擷取靜止姿態」仍在
  框外。參數框不再整框停用（否則會把未安裝時仍可按的「安裝 / 更新」「重置」一起
  灰掉），改由逐項停用參數控件維持原本「未安裝時移除 disabled、參數與標籤變灰」
  的行為。測試：`test_tentacle_spring_ui.py`、`test_ui_layout.py`、
  `test_ui_panel_widths.py`。

* 2026-12-17 新增 XGen 曲線一鍵校正（`thXGenGuideFixUI.py`）：主工具「通用」分頁；
  「校正選項」框內表單＋手排 `ThUiFieldLabel`＋分隔線＋「校正並同步髮絲／重置」按鈕列，
  框外說明文字，print `[thXGenGuideFix]` 回饋（無狀態列）；補三語 catalog、
  `docs/tools/thXGenGuideFix.md`、寬度／installer／核心與 UI 契約測試。
* 2026-12-17 操作回饋規則補查證：確認 `thGetSysMessageF`（`rig/_boot.py:107`）
  存在但只適用舊 `ThUiMain` 工具箱方法的日誌框，`ThUiOther`／新工具 UI 無效；
  新工具維持 `print`＋`[th<Name>]` 到 Script Editor、不自建狀態列／日誌控件，
  邊界寫入 `NEW_TOOL_GUIDE.md` §5 與本檔 §3。
* 2026-12-17 i18n 全量遷移：移除 `.ts/.qm`、`ThLanguage`、`QTranslator` 與
  `ThQtTranslationManager`，改為 `thRigToolsFiles/i18n/` 集中式 `ThI18n` service、
  三語 `files/languages/*.json` 語意 key catalog、`bindText/setKeyText/bindCallback`
  與 combo/list item 綁定；偏好設定的語言 radio 即時切換（原子寫回 `preferences.json`），
  不需重開工具。所有工具箱（78 個嵌入主視窗＋2 個獨立）與 4 支外部工具 UI、
  `ThUiOther` 複製視窗、`thShow...WindowF()` 獨立視窗共用同一 service；狀態列／picker／bake 摘要等
  改存狀態＋key/params 或 callback 重算。新增 `tests/test_i18n.py` 與
  `test_ui_snapshot_gui.py` live-switch 驗證。
* 2026-12-17 新工具開發流程改為預設 direct-run、不新增安裝檔：在 Maya Script Editor
  `File > Open Script` 開啟 `thRigToolsFiles/th<Name>UI.py` 後執行整份檔案，尾端 dev run 段
  呼叫共用 `ThRigTools/dev/thDevInstall.py` 的 `thDevRunUiF`→`thDevRunF`（重載本工具核心／UI、
  必要時初始化 UI、關舊同標題 `ThUiOther` 原型窗）。確認通過才升格註冊 `main.py`／共用
  `install.py`。`ThRigTools/dev/install_<Name>.py` 薄 wrapper（模板
  `docs/templates/new_tool/install_dev.py`）降為例外路徑：只有要把個別 UI 做成獨立安裝檔
  分享給別人，或開發期需要自己的 `DEV <WINDOW_TITLE>` shelf 按鈕時才用，與 `thDevRunF` 共用
  同一 helper，可 `thDevUninstallF` 移除；升格前若有建 wrapper 才刪除。UI 版型與回饋規則不變，
  流程入口見 `NEW_TOOL_GUIDE.md`。
* 2026-12-18 偏好設定面板（`ThUiAuthorInformation`）：toolbox 標題改為「< 偏好設定 >」
  （英文 `< preferences >`、簡體 `< 偏好设定 >`），移除「作者簡介」與「權責說明」兩個
  `QGroupBox`／文字區塊與 `ThUiSplitter`，只保留 preferences（視窗大小、語言）與官方網站按鈕；
  清除三語 catalog 孤兒字串並更新 `tests/fixtures/ui_snapshot.json`。測試：
  `tests/test_ui_layout.py`、`tests/test_ui_snapshot_gui.py`。
* 2026-12-18 偏好設定面板續精簡（`ThUiAuthorInformation`）：移除「官方網站」按鈕與
  `ui.toolboxes_2.author_information.official_website` 三語 key，只保留 preferences
  （視窗大小、語言）；同步更新 `tests/fixtures/ui_snapshot.json` 與
  `tests/test_ui_layout.py`。另補齊 zh_TW／zh_CN catalog 仍與英文原文相同的可見字串
  （貼圖路徑切換器、清除 CgAbBlastPanelOptChangeCallback、打印使用者腳本節點、to new／
  to old 等），純 placeholder／格式（如 `{p0}`、`L -> R`、`FPS:`）保留。
