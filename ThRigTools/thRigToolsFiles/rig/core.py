# -*- coding:utf-8 -*-
"""rig 核心：Language／QSS／Function／Class／VL scale／main。

原 rig.py 第 165-14807 行與 31217-31260 行原封搬入，未改任何一行。
GUI 請見 rig/ui/，對外入口請見 rig/__init__.py。
"""
from ._boot import *  # noqa: F401,F403

# ————————————————————————————————————————————————————————————————————————————————
# Language

class ThLanguage:
    """
    語言類別。
    包含語言設定的功能。
    """

    _translator = None
    lang = 'zh_TW'

    @classmethod
    def setLanguageF(cls, lang):
        """設置並載入語言檔"""
        cls.lang = lang
        # 如果已經有安裝過翻譯器，先移除
        if cls._translator:
            QtWidgets.QApplication.removeTranslator(cls._translator)
        # 如果是中文(預設語言)，就不需要載入翻譯檔，直接返回
        if lang == 'zh_TW':
            print("[Language] 使用預設中文介面")
            return
        #
        cls._translator = QtCore.QTranslator()
        #
        langPath = thGetResourcePathF('files', 'languages', f'{lang}.qm')
        #
        if cls._translator.load(langPath):
            QtWidgets.QApplication.installTranslator(cls._translator)
            print(f"[Language] 成功載入語言: {langPath}")
        else:
            print(f"[Language] 載入失敗或找不到語言檔: {langPath}")

    @classmethod
    def tr(cls, tx, context="ThLanguage"):
        """調用 Qt 標準翻譯介面"""
        return QtCore.QCoreApplication.translate(context, tx)


# ————————————————————————————————————————————————————————————————————————————————
# QSS

class ThUiConfig:
    """
    GUI 設定類別。
    包含 GUI 大小、QSS 設定的功能。
    """

    pxSize = 1

    # 屬性列標籤（ThUiFieldLabel）的預設欄寬；實際像素＝此值 * pxSize。
    # 表單式版面（ThUiFormLayout）由 Qt 依最寬標籤自動決定，這裡只管手排的列。
    fieldLabelWidth = 56

    @classmethod
    def setPxSizeF(cls, pxSize=1):
        """設定像素大小"""
        cls.pxSize = pxSize

    @classmethod
    def getQss(cls):
        data = f'''
/********** QSlider **********/
QSlider::groove:horizontal {{
    height: {3 * ThUiConfig.pxSize}px;
    background: rgb(50,50,50);
    margin: 0px 0px;
}}
QSlider::handle:horizontal {{
    background: rgb(100,100,100);
    width: {8 * ThUiConfig.pxSize}px;
    margin: {-6 * ThUiConfig.pxSize}px 0px;
    border-radius: {3 * ThUiConfig.pxSize}px; /* 圓角半徑，設置為寬度或高度的一半 */
}}
QSlider::handle:horizontal:hover {{
    color: rgb(222,222,222);
    background: rgb(80,125,135);
}}
QSlider::handle:horizontal:disabled {{
    background: rgb(70,70,70);
}}
QSlider::sub-page:horizontal:disabled {{
    background: rgb(80,80,80);
}}
QSlider::add-page:horizontal {{
    background: rgb(50,50,50);
}}
QSlider::sub-page:horizontal {{
    background: rgb(140,80,80);
}}

/********** QHeaderView **********/
QHeaderView::section {{
    background-color: rgb(70,70,70); /* 標題背景色 */
    color: rgb(230,190,140); /* 標題文字顏色 */
    border: 1px solid rgb(50,50,50); /* 邊框顏色 */
    font-weight: bold; /* 標題加粗 */
    padding: 1px; /* 內邊距 */
    padding-left: 4px; /* 單元格文字向右偏移 */
}}

/********** QTreeWidget **********/
QTreeWidget {{
    background-color: rgb(40,40,40); /* 標題背景色 */
    outline: none; /* 去除點擊或選擇時的預設白線外框 */
}}
QTreeWidget::item {{
    border-right: 1px solid rgb(80,80,80); /* 設定列之間的直線 */
    border-bottom: 1px solid rgb(80,80,80); /* 設定行之間的橫線 */
    padding: {2 * ThUiConfig.pxSize}px; /* 設定單元格的內邊距 */
}}
QTreeWidget::item:selected {{
    background-color: rgb(80,125,135); /* 選擇狀態綠色背景 */
}}
QTreeWidget::item:hover {{
    background-color: rgb(80,125,135); /* 選擇狀態綠色背景 */
}}
/* 當項目被標記為父節點（類別欄位）時的樣式 */
QTreeWidget::item:has-children {{
    color: rgb(180,222,200);
}}
QTreeWidget::item:has-children:hover {{
    background-color: rgb(80,100,111);
}}
QTreeWidget::item:has-children:selected {{
    background-color: rgb(80,100,111);
}}

/********** QTreeView **********/
QTreeView::indicator {{
    margin-right: {8 * ThUiConfig.pxSize}px;
    min-height: {11 * ThUiConfig.pxSize}px;
    padding-left: {1 * ThUiConfig.pxSize}px;
    padding-right: {1 * ThUiConfig.pxSize}px;
    image: transparent;
    width: {9 * ThUiConfig.pxSize}px;
    height: {9 * ThUiConfig.pxSize}px;
    border-radius: {5 * ThUiConfig.pxSize}px;
}}
QTreeView::indicator:unchecked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(30,30,30);
}}
QTreeView::indicator:checked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(30,30,30);
    background: rgb(100,160,170);
}}
QTreeView::indicator:checked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(100,160,170);
}}
QTreeView::indicator:checked:pressed {{
    background: rgb(70,50,50);
    border: {1 * ThUiConfig.pxSize}px solid rgb(140,80,80);
}}
QTreeView::indicator:unchecked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(150,150,150);
}}
QTreeView::indicator:unchecked:pressed {{
    background: rgb(45,60,70);
    border: {1 * ThUiConfig.pxSize}px solid rgb(80,140,115);
}}
QTreeView::indicator:!enabled {{
    color: rgb(120,120,120);
}}

/********** QMainWindow **********/
QMainWindow {{
    background: rgb(50,50,50);
}}

/********** QMessageBox **********/
QMessageBox QPushButton {{
    min-width: {50 * ThUiConfig.pxSize}px;
}}

/********** QScrollBar **********/
QScrollBar {{
    background: rgb(50,50,50);
    border-radius: {8 * ThUiConfig.pxSize}px;
}}
QScrollBar:horizontal {{
    height: {15 * ThUiConfig.pxSize}px;
    margin: -{1 * ThUiConfig.pxSize}px;
}}
QScrollBar:vertical {{
    width: {15 * ThUiConfig.pxSize}px;
    margin: -{1 * ThUiConfig.pxSize}px;
}}
QScrollBar::handle:horizontal, 
QScrollBar::handle:vertical {{
    background: rgb(90,90,90);
    border: {1 * ThUiConfig.pxSize}px solid rgb(50,50,50);
    border-radius: {4 * ThUiConfig.pxSize}px;
    margin: {2 * ThUiConfig.pxSize}px;
    min-height: {30 * ThUiConfig.pxSize}px;
}}
QScrollBar::add-line, 
QScrollBar::sub-line {{
    width: 0px;
    height: 0px;
}} 
QScrollBar::add-page:vertical, 
QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal, 
QScrollBar::sub-page:horizontal {{
     background: none;
}}

/********** QProgressBar **********/
QProgressBar {{
    background: rgb(40,40,40);
    max-height: {15 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    border-radius: {4 * ThUiConfig.pxSize}px;
    text-align: center;
}}
QProgressBar::chunk {{
    background: rgb(165,53,53);
    margin: {3 * ThUiConfig.pxSize}px;
}}

/********** QDialog **********/
QDialog {{
    background: rgb(50,50,50);
}}

/********** QWidget **********/
QWidget#mainWidget1 {{
    background: rgb(55,60,65);
}}
QWidget#mainWidget2 {{
    background: qlineargradient(
        x1: 0, y1: 0, x2: 0, y2: 1, 
        stop: 0 rgb(75,80,85), 
        stop: 1 rgb(55,60,65));
}}

/********** QScrollArea **********/
QScrollArea {{
    border: none;
    background: transparent;
}}

/********** QSpinBox **********/
QSpinBox {{
    border-radius: {4 * ThUiConfig.pxSize}px;
    min-width: {20 * ThUiConfig.pxSize}px;
    min-height: {20 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(40,40,40);
}}
QSpinBox#sizeSpinBox_30 {{
    min-width: {30 * ThUiConfig.pxSize}px;
    max-width: {30 * ThUiConfig.pxSize}px;
}}

/********** QDoubleSpinBox **********/
QDoubleSpinBox {{
    border-radius: {4 * ThUiConfig.pxSize}px;
    min-width: {20 * ThUiConfig.pxSize}px;
    min-height: {20 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(40,40,40);
}}

/********** 停用（setEnabled(False)）**********/
/* 沒掛工具／參數區被關掉時，數值框、下拉、按鈕、滑桿一起轉灰，
   否則「看起來還能按」；底色比啟用時亮一階但要低對比，字轉灰。 */
QSpinBox:disabled, 
QDoubleSpinBox:disabled {{
    background: rgb(60,60,60);
    border: {1 * ThUiConfig.pxSize}px solid rgb(55,55,55);
    color: rgb(120,120,120);
}}

/********** QCheckBox **********/
QCheckBox {{
    min-height: {20 * ThUiConfig.pxSize}px;
    padding-left: {4 * ThUiConfig.pxSize}px;
    padding-right: {4 * ThUiConfig.pxSize}px;
}}
QCheckBox::indicator {{
    image: transparent;
    width: {9 * ThUiConfig.pxSize}px;
    height: {9 * ThUiConfig.pxSize}px;
    border-radius: {5 * ThUiConfig.pxSize}px;
}}
QCheckBox::indicator:unchecked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(30,30,30);
}}
QCheckBox::indicator:checked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(30,30,30);
    background: rgb(100,160,170);
}}
QCheckBox::indicator:checked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(100,160,170);
}}
QCheckBox::indicator:checked:pressed {{
    background: rgb(70,50,50);
    border: {1 * ThUiConfig.pxSize}px solid rgb(140,80,80);
}}
QCheckBox::indicator:unchecked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(150,150,150);
}}
QCheckBox::indicator:unchecked:pressed {{
    background: rgb(45,60,70);
    border: {1 * ThUiConfig.pxSize}px solid rgb(80,140,115);
}}
QCheckBox:!enabled {{
    color: rgb(120,120,120);
}}
QCheckBox::indicator:disabled {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(60,60,60);
    background: rgb(50,50,50);
}}

/********** QRadioButton **********/
QRadioButton {{
    min-height: {20 * ThUiConfig.pxSize}px;
    padding-left: {4 * ThUiConfig.pxSize}px;
    padding-right: {4 * ThUiConfig.pxSize}px;
}}
QRadioButton::indicator {{
    image: none;
    width: {9 * ThUiConfig.pxSize}px;
    height: {9 * ThUiConfig.pxSize}px;
    border-radius: {5 * ThUiConfig.pxSize}px;
}}
QRadioButton::indicator:unchecked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(30,30,30);
}}
QRadioButton::indicator:checked {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(30,30,30);
    background: rgb(100,160,170);
}}
QRadioButton::indicator:checked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(100,160,170);
}}
QRadioButton::indicator:unchecked:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(150,150,150);
}}
QRadioButton:!enabled {{
    color: rgb(120,120,120);
}}

/********** QComboBox **********/
QComboBox#thQComboBox {{
    min-width: {50 * ThUiConfig.pxSize}px;
    height: {20 * ThUiConfig.pxSize}px;
    border-radius: {4 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(40,40,40);
    padding-left: {4 * ThUiConfig.pxSize}px;
    padding-right: -10px;
    outline: 0px;
}}
QComboBox#thQComboBox:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(150,150,150);
}}
QComboBox#thQComboBox:on {{
    background: rgb(90,40,40);
}}
QComboBox#thQComboBox:disabled {{
    background: rgb(60,60,60);
    border: {1 * ThUiConfig.pxSize}px solid rgb(55,55,55);
    color: rgb(120,120,120);
}}
QComboBox#thQComboBox::drop-down {{
    background: transparent;
}}
QComboBox#thQComboBox QAbstractItemView::item {{
    height: {20 * ThUiConfig.pxSize}px;
    margin: 0px;
}}

/********** QFontComboBox **********/
QFontComboBox {{
    min-width: {50 * ThUiConfig.pxSize}px;
    height: {20 * ThUiConfig.pxSize}px;
    border-radius: {4 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    background: rgb(40,40,40);
}}
QFontComboBox::drop-down {{
    width: {30 * ThUiConfig.pxSize}px;
    background: rgb(100,100,100);
    border-top-right-radius: {2 * ThUiConfig.pxSize}px;
    border-bottom-right-radius: {2 * ThUiConfig.pxSize}px;
}}
QFontComboBox::drop-down:hover {{
    background: rgb(80,125,135);
}}
QFontComboBox:hover {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(150,150,150);
}}
QFontComboBox:on {{
    background: rgb(40,40,40);
}}

/********** QListView **********/
QListView {{
    border-radius: {4 * ThUiConfig.pxSize}px;
    border: {2 * ThUiConfig.pxSize}px solid rgb(150,150,150);
    background: rgb(40,40,40);
    outline: 0px;
}}
QListView::item:selected {{
    background: rgb(80,125,135);
    border-radius: {4 * ThUiConfig.pxSize}px;
    outline: 0px;
}}
QListView::item:hover {{
    background: rgb(80,125,135);
    border-radius: {4 * ThUiConfig.pxSize}px;
}}

/********** QFrame **********/
QFrame#spLine {{
    border-style: solid;
    border-width: 1px;
    border-color: rgb(60,55,55);
    background: rgb(100,100,100);
}}
QFrame#frameGrp {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(120,120,120);
    border-radius: {4 * ThUiConfig.pxSize}px;
    background: rgb(60,55,55);
}}

/********** QGroupBox **********/
QGroupBox {{
    border: {1 * ThUiConfig.pxSize}px solid rgb(120,120,120);
    border-radius: {4 * ThUiConfig.pxSize}px;
    margin-top: {17 * ThUiConfig.pxSize}px;
    background: rgb(60,55,55);
}}
QGroupBox::title {{
    color: rgb(240,210,160);
    background: transparent;
    left: 0px;
    top: -{17 * ThUiConfig.pxSize}px;
    subcontrol-origin: border;
    subcontrol-position: top center;
    padding-left: {10 * ThUiConfig.pxSize}px;
    padding-right: {10 * ThUiConfig.pxSize}px;
}}

/********** QPushButton **********/
QPushButton {{
    background: rgb(95,95,95);
    border-radius: {4 * ThUiConfig.pxSize}px;
    padding: {3 * ThUiConfig.pxSize}px;
}}
QPushButton:hover {{
    color: rgb(222,222,222);
    background: rgb(80,125,135);
}}
QPushButton:pressed {{
    background: rgb(70,50,50);
}}
QPushButton:disabled {{
    background: rgb(70,70,70);
    color: rgb(120,120,120);
}}
QPushButton:disabled:hover {{
    background: rgb(70,70,70);
    color: rgb(120,120,120);
}}
QPushButton#sizeBtn_10 {{
    min-width: {10 * ThUiConfig.pxSize}px;
    max-width: {10 * ThUiConfig.pxSize}px;
}}
QPushButton#sizeBtn_20 {{
    min-width: {20 * ThUiConfig.pxSize}px;
    max-width: {20 * ThUiConfig.pxSize}px;
}}
QPushButton#sizeBtn_25 {{
    min-width: {25 * ThUiConfig.pxSize}px;
    max-width: {25 * ThUiConfig.pxSize}px;
}}
QPushButton#sizeBtn_45 {{
    min-width: {45 * ThUiConfig.pxSize}px;
    max-width: {45 * ThUiConfig.pxSize}px;
}}
QPushButton#sizeBtn_60 {{
    min-width: {60 * ThUiConfig.pxSize}px;
    max-width: {60 * ThUiConfig.pxSize}px;
}}
QPushButton#foldButton:hover {{
    background: rgb(80,80,80);
}}
QPushButton#foldButton:pressed {{
    background: rgb(50,50,50);
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
}}
QPushButton#foldButton[check=true] {{
    background: rgb(50,50,50);
}}
QPushButton#modeButton:hover {{
    background: rgb(90,40,40);
}}
QPushButton#modeButton[check=true] {{
    background: rgb(210,100,50);
}}
QPushButton#funcListButton {{
    text-align: left;
    padding-left: {4 * ThUiConfig.pxSize}px;
    min-width: {200 * ThUiConfig.pxSize}px;
}}
QPushButton#toolButton {{
    text-align: left;
    padding-left: {4 * ThUiConfig.pxSize}px;
    color: rgb(255,160,100);
    background: rgb(10,10,10);
}}
QPushButton#toolButton:pressed {{
    background: rgb(0,0,0);
}}
QPushButton#toolButton:hover {{
    color: rgb(255,200,150);
    background: rgb(0,0,0);
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
}}
QPushButton#toolButton:pressed {{
    background: rgb(0,0,0);
    border: {1 * ThUiConfig.pxSize}px solid rgb(140,80,80);
}}
QPushButton#copyButton, 
QPushButton#helpButton, 
QPushButton#demoButton {{
    width: {12 * ThUiConfig.pxSize}px;
    color: transparent;
    background: transparent;
}}
QPushButton#copyButton:hover {{
    color: rgb(200,200,200);
    background: rgb(180,80,80);
}}
QPushButton#copyButton:pressed {{
    background: rgb(70,50,50);
    border: {1 * ThUiConfig.pxSize}px solid rgb(140,80,80);
}}
QPushButton#helpButton:pressed, 
QPushButton#demoButton:pressed {{
    border: none;
}}
QPushButton#helpButton[check=true], 
QPushButton#demoButton[check=true] {{
    color: rgb(210,85,0);
}}
QPushButton#helpButton:hover[check=true], 
QPushButton#demoButton:hover[check=true] {{
    color: rgb(200,200,200);
    background: rgb(180,80,80);
}}
QPushButton#helpButton:pressed[check=true], 
QPushButton#demoButton:pressed[check=true] {{
    background: rgb(70,50,50);
    border: {1 * ThUiConfig.pxSize}px solid rgb(140,80,80);
}}

/********** QLineEdit **********/
QLineEdit {{
    border-radius: {4 * ThUiConfig.pxSize}px;
    min-height: {20 * ThUiConfig.pxSize}px;
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
}}
QLineEdit:enabled {{
    background: rgb(40,40,40);
}}
QLineEdit:!enabled {{
    background: rgb(70,70,70);
    color: rgb(140,200,110);
}}
QLineEdit:read-only {{
    background: rgb(70,70,70);
    color: rgb(140,200,110);
}}

/********** QLabel **********/
QLabel {{
    padding-left: {1 * ThUiConfig.pxSize}px;
    padding-right: {1 * ThUiConfig.pxSize}px;
    background: transparent;
    color: rgb(230,190,140);
}}
QLabel#annotation {{
    color: rgb(255,110,110);
}}
/* 屬性列標籤：右對齊＋冒號，欄寬由 ThUiFieldLabel 設，這裡只留與欄位的間隙 */
QLabel#fieldLabel {{
    color: rgb(230,190,140);
    padding-right: {3 * ThUiConfig.pxSize}px;
}}
/* 參數列被停用時（例如沒掛波動）標籤跟著變灰，不然看起來像還能按 */
QLabel:disabled {{
    color: rgb(130,130,130);
}}
/* #fieldLabel 是 id 選擇器，權重比上面的 QLabel:disabled 高，要另外寫一條，
   否則停用時欄位標籤還是奶油色。 */
QLabel#fieldLabel:disabled, 
QLabel#annotation:disabled {{
    color: rgb(130,130,130);
}}

/********** QListWidget **********/
QListWidget {{
    background: rgb(40,40,40);
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    border-radius: {4 * ThUiConfig.pxSize}px;
    outline: 0px;
}}
QListWidget::item {{
    color: rgb(222,222,222);
    height: {20 * ThUiConfig.pxSize}px;
    outline: 0px;
}}
QListWidget::item:selected {{
    color: rgb(222,222,222);
    background: rgb(80,125,135);
    border-radius: {4 * ThUiConfig.pxSize}px;
}}

/********** QPlainTextEdit **********/
QPlainTextEdit {{
    background: rgb(40,40,40);
    border: {1 * ThUiConfig.pxSize}px solid rgb(65,65,65);
    border-radius: {4 * ThUiConfig.pxSize}px;
}}

/********** ALL text color **********/
QCheckBox, 
QComboBox, 
QListWidget, 
QPushButton, 
QTreeWidget,
QRadioButton, 
QPlainTextEdit, 
QComboBox QAbstractItemView{{
    color: rgb(222,222,222);
}}
QSpinBox, 
QLineEdit, 
QDoubleSpinBox {{
    color: rgb(150,200,210);
}}

/********** ALL font **********/
QLabel, 
QSpinBox, 
QCheckBox, 
QListView,
QGroupBox, 
QLineEdit, 
QListWidget, 
QPushButton, 
QRadioButton, 
QPlainTextEdit, 
QDoubleSpinBox, 
QComboBox#thQComboBox {{
    font-size: {12 * ThUiConfig.pxSize}px;
    font-weight: Light;
    font-family: Noto Sans TC;
}}

/********** ALL selection-background-color **********/
QLineEdit, 
QComboBox, 
QScrollArea, 
QListWidget, 
QDoubleSpinBox, 
QPlainTextEdit,
QSpinBox QAbstractItemView {{
    selection-background-color: rgb(80,125,135);
}}

/********** QSplitter **********/
QSplitter {{
    background: transparent;
}}
QSplitter::handle:vertical {{
    margin: {2 * ThUiConfig.pxSize}px;
    background: qlineargradient(
        x1: 0, y1: 0, x2: 1, y2: 0,
        stop: 0 transparent,
        stop: 0.5 rgb(100,100,100),
        stop: 1 transparent);
}}
QSplitter::handle:vertical:hover {{
    margin: {2 * ThUiConfig.pxSize}px;
    background: qlineargradient(
        x1: 0, y1: 0, x2: 1, y2: 0,
        stop: 0 transparent,
        stop: 0.5 rgb(120,120,120),
        stop: 1 transparent);
}}
QSplitter::handle:horizontal {{
    margin: {2 * ThUiConfig.pxSize}px;
    background: qlineargradient(
        x1: 0, y1: 0, x2: 0, y2: 1,
        stop: 0 transparent, 
        stop: 0.5 rgb(100,100,100), 
        stop: 1 transparent);
}}
QSplitter::handle:horizontal:hover {{
    margin: {2 * ThUiConfig.pxSize}px;
    background: qlineargradient(
        x1: 0, y1: 0, x2: 0, y2: 1,
        stop: 0 transparent, 
        stop: 0.5 rgb(120,120,120),
        stop: 1 transparent);
}}

/********** QPlainTextEdit **********/
QPlainTextEdit#pteLog {{
    color: rgb(140,200,110);
}}
QTableWidget {{
    gridline-color: rgb(70,70,70);
    selection-background-color: rgb(80,125,135);        
    background-color: rgb(50,50,50);
    alternate-background-color: rgb(45,45,45);
    color: rgb(150,200,210);
}}
QHeaderView::section {{
    font-weight: normal;
    padding: {2 * ThUiConfig.pxSize}px;
    height: {20 * ThUiConfig.pxSize}px;
    background-color: rgb(70,70,70);
}}
'''
        return data


# ————————————————————————————————————————————————————————————————————————————————
# Function

def thUnlockDefaultNodesF():
    nodes = ['defaultTextureList1', 'renderPartition', 'defaultShaderList1', 'defaultLightList1']
    for node in nodes:
        try:
            cmds.lockNode(node, l=False, lockUnpublished=False)
            print(f"[解鎖] {node}")
        except Exception as e:
            print(f"[跳過] {node}: {e}")


def thSwapPositionsF(sourceObj, targetObj):
    """交換位置"""
    sourceObjData = cmds.xform(sourceObj, q=True, ws=True, m=True)
    targetObjData = cmds.xform(targetObj, q=True, ws=True, m=True)
    cmds.xform(sourceObj, ws=True, m=targetObjData)
    cmds.xform(targetObj, ws=True, m=sourceObjData)


def thCopyAndConnectAttributesF(sourceObj, attrList, targetObj):
    """
    將來源物件的屬性列表添加到目標物件，並用新增的屬性連接來源屬性。
    """
    for attr in attrList:
        sourceAttr = f"{sourceObj}.{attr}"
        targetAttr = f"{targetObj}.{attr}"
        # 確保來源屬性存在
        if not cmds.objExists(sourceAttr):
            print(f"[警告] 屬性不存在: {sourceAttr}")
            continue
        # 支援類型: 常見數值與布林
        attrType = cmds.getAttr(sourceAttr, type=True)
        if attrType not in ['double', 'float', 'long', 'short', 'byte', 'bool']:
            print(f"[跳過] 不支援的屬性類型: {sourceAttr} ({attrType})")
            continue
        # 嘗試取得 min, max, defaultValue
        minVal = None
        maxVal = None
        defaultVal = 0.0 if attrType != 'bool' else False
        #
        if cmds.attributeQuery(attr, node=sourceObj, minExists=True):
            minVal = cmds.attributeQuery(attr, node=sourceObj, min=True)[0]
        if cmds.attributeQuery(attr, node=sourceObj, maxExists=True):
            maxVal = cmds.attributeQuery(attr, node=sourceObj, max=True)[0]
        #
        try:
            defaultVal = cmds.getAttr(sourceAttr)
        except:
            defaultVal = 0.0 if attrType != 'bool' else False
        # 若 target 沒有此屬性，建立新屬性
        if not cmds.objExists(targetAttr):
            addKwargs = {
                'longName': attr,
                'keyable': True
            }
            if attrType == 'bool':
                addKwargs['attributeType'] = 'bool'
                addKwargs['defaultValue'] = defaultVal
            else:
                addKwargs['attributeType'] = attrType
                addKwargs['defaultValue'] = defaultVal
                if minVal is not None:
                    addKwargs['min'] = minVal
                if maxVal is not None:
                    addKwargs['max'] = maxVal
            #
            try:
                cmds.addAttr(targetObj, **addKwargs)
            except Exception as e:
                print(f"[錯誤] 新增屬性失敗: {targetAttr} ({str(e)})")
                continue
        # 建立連接
        try:
            if not cmds.isConnected(targetAttr, sourceAttr):
                cmds.connectAttr(targetAttr, sourceAttr, force=True)
                cmds.setAttr(sourceAttr, lock=True)
        except Exception as e:
            print(f"[錯誤] 無法連接 {targetAttr} 到 {sourceAttr}：{e}")


def thGetSoftSelectWeightDataF():
    """獲取軟選擇權重"""
    richSel = om2.MGlobal.getRichSelection()
    richSelList = richSel.getSelection()
    path, component = richSelList.getComponent(0)
    componentFn = om2.MFnSingleIndexedComponent(component)
    # 獲取值
    idList = []
    idListData = []
    size = componentFn.getCompleteData()
    for i in range(0, size):
        weight = componentFn.weight(i)
        idList.append(componentFn.element(i))
        idListData.append(weight.influence)
    return [idList, idListData]


def thSortByHierarchyF(objs=None, autoSelect=True):
    """
    根據父層級對物件重新排序，層級越淺（越外層）越優先排列。
    參數：
    - objs: 要排序的物件列表（若為 None 則使用當前選取項目）。
    - autoSelect: 是否在排序後自動選取這些物件。
    回傳：
    - 排序後的物件列表。
    """
    # 若未指定物件，則使用當前選取
    if objs is None:
        objs = cmds.ls(selection=True, long=True)
    else:
        objs = cmds.ls(objs, long=True)  # 轉為完整路徑以避免同名物件混淆
    #
    if not objs:
        cmds.warning("請先選取控制器或指定物件列表。")
        return []

    # 計算每個物件的層級深度（由 root 至當前的階層數）
    def getDepthF(obj):
        parents = cmds.listRelatives(obj, fullPath=True, parent=True)
        depth = 0
        while parents:
            depth += 1
            parents = cmds.listRelatives(parents[0], fullPath=True, parent=True)
        return depth

    # 根據層級深度排序
    sortedObjs = sorted(objs, key=getDepthF)
    # 是否重新選取排序後的物件
    if autoSelect:
        cmds.select(sortedObjs, replace=True)
    #
    return sortedObjs


def thGetFullNamespaceF(objName):
    """分析命名空間"""
    if ':' not in objName:
        return ''
    namespaceParts = objName.split(':')[:-1]  # 移除最末端名稱（通常是物件名稱）
    return ':'.join(namespaceParts)


def thSetRendAttr():
    """設定算圖屬性"""
    selectList = cmds.ls(sl=True)
    setAttrDict = {
        'castsShadows': 1,
        'receiveShadows': 1,
        'holdOut': 0,
        'motionBlur': 1,
        'primaryVisibility': 1,
        'smoothShading': 1,
        'visibleInReflections': 1,
        'visibleInRefractions': 1,
        'doubleSided': 1,
    }
    for _s in selectList:
        sShapeList = cmds.listRelatives(_s, s=True, f=True)
        for _ss in sShapeList:
            for _attr, _value in setAttrDict.items():
                cmds.setAttr('{}.{}'.format(_ss, _attr), _value)


def thPrintUserScriptNodesF():
    userScriptNodes = [n for n in cmds.ls(type='script') if not n.startswith(('sceneConfiguration', 'uiConfiguration'))]
    print("自訂的 scriptNode：", userScriptNodes)


def thFlattenModelToUvF():
    selected = cmds.ls(selection=True)
    if not selected:
        cmds.warning("請選擇一個 polygon 模型")
        return
    #
    transformNode = selected[0]
    shapeNodes = cmds.listRelatives(transformNode, shapes=True, type='mesh', fullPath=True)
    if not shapeNodes:
        cmds.warning("找不到 mesh 形狀")
        return
    #
    meshShape = shapeNodes[0]
    vertexCount = cmds.polyEvaluate(meshShape, vertex=True)
    #
    for i in range(vertexCount):
        # 將頂點轉換成 UV
        uvComponents = cmds.polyListComponentConversion(f'{transformNode}.vtx[{i}]', fromVertex=True, toUV=True)
        if not uvComponents:
            continue
        #
        uvComponents = cmds.filterExpand(uvComponents, selectionMask=35)
        if not uvComponents:
            continue
        #
        uvCoord = cmds.polyEditUV(uvComponents[0], query=True)
        if not uvCoord:
            continue
        #
        u = uvCoord[0]
        v = uvCoord[1]
        # 將頂點移動到對應的 UV 平面位置（Z 設為 0）
        cmds.move(u, v, 0, '%s.vtx[%d]' % (transformNode, i), absolute=True, worldSpace=True)
    #
    print("模型已根據 UV 攤平成幾何形狀")


def thClearCgAbBlastPanelOptChangeCallbackF():
    for modelPanel in cmds.getPanel(typ="modelPanel"):
        # Get callback of the model editor
        callback = cmds.modelEditor(modelPanel, query=True, editorChanged=True)
        # If the callback is the erroneous `CgAbBlastPanelOptChangeCallback`
        if callback == "CgAbBlastPanelOptChangeCallback":
            # Remove the callbacks from the editor
            cmds.modelEditor(modelPanel, edit=True, editorChanged="")


def copyCurveShapeF(sourceCtrl, targetCtrl):
    """
    將 sourceCtrl 的曲線形狀頂點座標（世界座標）複製到 targetCtrl。
    :param sourceCtrl: 來源控制器名稱（如 "ctrlA"）
    :param targetCtrl: 目標控制器名稱（如 "ctrlB"）
    """
    sourceShapes = cmds.listRelatives(sourceCtrl, shapes=True, fullPath=True)
    targetShapes = cmds.listRelatives(targetCtrl, shapes=True, fullPath=True)
    if not sourceShapes:
        cmds.warning(f"{sourceCtrl} 沒有找到曲線形狀！")
        return
    if not targetShapes:
        cmds.warning(f"{targetCtrl} 沒有找到曲線形狀！")
        return
    #
    sourceShape = sourceShapes[0]
    targetShape = targetShapes[0]
    #
    sourceCvs = cmds.ls(f"{sourceShape}.cv[*]", fl=True)
    targetCvs = cmds.ls(f"{targetShape}.cv[*]", fl=True)
    if len(sourceCvs) != len(targetCvs):
        cmds.warning(f"{sourceCtrl} 和 {targetCtrl} 的曲線 CV 數量不同，無法複製！")
        return
    #
    for i in range(len(sourceCvs)):
        pos = cmds.pointPosition(sourceCvs[i], world=True)
        cmds.move(pos[0], pos[1], pos[2], targetCvs[i], absolute=True)


def thSelectSkinVtxF(selectList=None):
    """選擇受選定網格上的指定關節影響的頂點"""
    doSelectList = selectList if selectList else cmds.ls(sl=True)
    objTypeList = thTypeF(doSelectList)
    # 分離 mesh 和 joint 類型的物件
    meshList = [obj for obj, objType in zip(doSelectList, objTypeList) if objType == 'mesh']
    jointList = [obj for obj, objType in zip(doSelectList, objTypeList) if objType == 'joint']
    # 無 mesh 或 joint 時直接結束
    if not meshList or not jointList:
        return
    # 查找與 mesh 關聯的 skinCluster
    skinNodeList = thFindSkinNodeF(meshList)
    if not skinNodeList:
        return
    selectedVerts = set()
    cmds.select(cl=True)
    for skinNode in skinNodeList:
        # 查詢與 skinCluster 連接的 joints
        joints = cmds.skinCluster(skinNode, query=True, influence=True)
        # 僅選擇影響在 jointList 中的 joints
        for joint in jointList:
            if joint in joints:
                cmds.skinCluster(skinNode, e=True, selectInfluenceVerts=joint)
                selectedVerts.update(cmds.ls(sl=True))
    # 選擇所有符合條件的頂點
    if selectedVerts:
        rue = list(selectedVerts)
        cmds.select(rue, r=True)
        return rue
    else:
        return None


def thGetSelectedAnimLayerF():
    # 獲取所有動畫層
    allAnimLayers = cmds.ls(type='animLayer')
    # 選擇當前選擇的物體的動畫層
    selectedLayers = []
    for layer in allAnimLayers:
        if cmds.animLayer(layer, q=True, selected=True):
            selectedLayers.append(layer)
    if selectedLayers:
        return selectedLayers
    else:
        return None


def thCreateProximityWrapF(sourceList, targetList):
    """proximityWrap 變形器"""
    deformer = cmds.deformer(targetList, type='proximityWrap')[0]
    #
    cmds.setAttr(f'{deformer}.maxDrivers', 5)
    cmds.setAttr(f'{deformer}.falloffScale', 3)
    cmds.setAttr(f'{deformer}.smoothInfluences', 0)
    cmds.setAttr(f'{deformer}.smoothNormals', 0)
    #
    proximityInterface = node_interface.NodeInterface(deformer)
    sourceShapeList = [cmds.listRelatives(x, f=True, s=True)[0] for x in sourceList]
    proximityInterface.addDrivers(sourceShapeList)
    return deformer


def thInteractivePlaybackF():
    """交互式撥放工具"""
    if cmds.play(q=True, st=True):
        cmds.play(st=False)
    else:
        cmds.InteractivePlayback()


def thGetObjAnimRangeF__old(objectList=None):
    """讀取場景或指定物件的動畫長度"""
    # 查找動畫節點
    keyNodeList = []
    animCurveTypes = ['animCurveTA', 'animCurveTU', 'animCurveTL']
    if objectList:
        historyNodes = cmds.listHistory(objectList, leaf=False) or []
        keyNodeList = [node for node in set(historyNodes) if cmds.nodeType(node) in animCurveTypes]
    else:
        keyNodeList = cmds.ls(type=animCurveTypes)
    #
    if not keyNodeList:
        return [0, 1]  # 如果沒有找到動畫節點，返回預設範圍
    # 查詢所有關鍵幀的最小和最大時間
    minTime, maxTime = float('inf'), float('-inf')
    for keyNode in keyNodeList:
        keyTimes = cmds.keyframe(keyNode, q=True, timeChange=True)
        if keyTimes:  # 避免空的 keyframe 查詢
            minTime = min(minTime, keyTimes[0])
            maxTime = max(maxTime, keyTimes[-1])
    # 如果沒有有效範圍，設置為最小長度 1
    if minTime == maxTime:
        maxTime = minTime + 1
    #
    return [int(minTime), int(maxTime)]


def thGetObjAnimRangeF(objectList=None):
    """讀取場景或指定物件的動畫 key 時間範圍"""
    #
    animCurveTypes = [
        'animCurveTA',
        'animCurveTL',
        'animCurveTU',
        'animCurveTT',
        'animCurveUA'
    ]
    #
    keyNodeSet = set()
    # 收集 animCurve 節點
    if objectList:
        for obj in objectList:
            # 找出該物件所有被 animCurve 驅動的屬性
            connections = cmds.listConnections(
                obj, s=True, d=False, type='animCurve') or []
            #
            for node in connections:
                if cmds.nodeType(node) in animCurveTypes:
                    keyNodeSet.add(node)
    else:
        keyNodeSet = set(cmds.ls(type=animCurveTypes) or [])
    #
    if not keyNodeSet:
        # 沒有任何動畫 key，回傳最小安全範圍
        return [0, 1]
    #
    minTime = float('inf')
    maxTime = float('-inf')
    # 計算所有 key 的時間範圍
    for keyNode in keyNodeSet:
        keyTimes = cmds.keyframe(
            keyNode,
            q=True,
            timeChange=True
        )
        #
        if not keyTimes:
            continue
        #
        minTime = min(minTime, min(keyTimes))
        maxTime = max(maxTime, max(keyTimes))
    #
    if minTime == float('inf') or maxTime == float('-inf'):
        return [0, 1]
    #
    if minTime == maxTime:
        maxTime = minTime + 1
    #
    return [int(minTime), int(maxTime)]


def thListToMelF(list_):
    """Python list to mel list"""
    listStr = str(list_)
    listStr = listStr.replace('u\'', '"')
    listStr = listStr.replace('\'', '"')
    listStr = listStr.replace('[', '{')
    listStr = listStr.replace(']', '}')
    return listStr


def thGetMainChannelBoxF():
    attrs = cmds.channelBox('mainChannelBox', q=True, sma=True)
    if attrs is None:
        attrs = cmds.channelBox('mainChannelBox', q=True, soa=True)
    if attrs is None:
        attrs = cmds.channelBox('mainChannelBox', q=True, ssa=True)
    if attrs is None:
        attrs = cmds.channelBox('mainChannelBox', q=True, sha=True)
    return attrs


def thGetVtxDataF(mesh, doRound=0, space='object'):
    """獲取頂點位置"""
    appSpace = {'object': om2.MSpace.kObject, 'world': om2.MSpace.kWorld}
    meshList = om2.MSelectionList().add(mesh)
    meshDagPath = meshList.getDagPath(0)
    fnMesh = om2.MFnMesh(meshDagPath)
    pointList = fnMesh.getPoints(appSpace[space])
    weightList = [list(n)[:3] for n in pointList]
    # 四捨五入
    if doRound:
        doRoundF = lambda x: [round(n, doRound) for n in x]
        weightList = [doRoundF(n) for n in weightList]
    return weightList


def thAttributeExistsF(obj, attr):
    return cmds.attributeQuery(attr, node=obj, exists=True)


def thAssignNSolverF(objList):
    """創建解算器"""
    for n in objList:
        cmds.select(n, r=True)
        mel.eval('assignNSolver ""')


def thSelCreateNonlinearF(list, type):
    """創建 nonlinear"""
    nodeList = []
    melDict = {
        'bend': 'cmds.nonLinear("{}", type="bend")', 'flare': 'cmds.nonLinear("{}", type="flare")',
        'sine': 'cmds.nonLinear("{}", type="sine")',
        'squash': 'cmds.nonLinear("{}", type="squash")',
        'twist': 'cmds.nonLinear("{}", type="twist")', 'wave': 'cmds.nonLinear("{}", type="wave")',
        'cluster': 'cmds.cluster("{}", rel=True)',
        'lattice': 'cmds.lattice("{}", objectCentered=True)'}
    for n in list:
        nodeList.extend(eval(melDict[type].format(n)))
    cmds.select(nodeList, r=True)


def thReAnimAttrAppF():
    """指定屬性移出動畫層"""
    selectList = cmds.ls(sl=True)
    attrList = thGetMainChannelBoxF()
    if not attrList or not selectList:
        return
    animLayerList = cmds.ls(type='animLayer')
    for n in selectList:
        for attr in attrList:
            for animLayer in animLayerList:
                cmds.animLayer(animLayer, e=True, ra='{}.{}'.format(n, attr))


def thTimeToFrameF(hour=0, minute=0, second=0, frame=0, fps=30, addFrame=0):
    """時間換算影格"""
    from .core_anim import ThFrameToTime
    sys.stdout.write(str(ThFrameToTime.timeToFrameF(
        hour, minute, second, frame, fps, addFrame)))


def thBatchSetKeyToFrameF(selectList=None, attrList=None, startTime=0):
    selectList = selectList if selectList else cmds.ls(sl=True)
    attrList = attrList if attrList else thGetMainChannelBoxF()
    for n in selectList:
        for ii, nn in enumerate(attrList):
            try:
                cmds.setKeyframe('{}.{}'.format(n, nn), time=(ii - 1) + startTime, value=0)
                cmds.setKeyframe('{}.{}'.format(n, nn), time=ii + startTime, value=1)
                cmds.setKeyframe('{}.{}'.format(n, nn), time=(ii + 1) + startTime, value=0)
            except:
                pass


def thAdsorptionAndConstrainF(list_, mode='parent', isScale=True):
    """吸附並約束"""
    thEditPivotF(list_[:-1], list_[-1])
    if mode == 'parent':
        for n in list_[:-1]:
            cmds.parentConstraint([list_[-1], n], mo=True, weight=1)
    elif mode == 'point':
        for n in list_[:-1]:
            cmds.pointConstraint([list_[-1], n], offset=[0, 0, 0], weight=1)
    if isScale:
        for n in list_[:-1]:
            cmds.scaleConstraint([list_[-1], n], offset=[1, 1, 1], weight=1)


def thDuplicateWithoutChildrenF(nodes, label='', keepShapes=True):
    """複製不帶子層級之物件"""
    if not nodes:
        return []
    duplicates = []
    for obj in nodes:
        dup = cmds.duplicate(obj, n='{}{}'.format(label, obj), rc=True)[0]
        children = cmds.listRelatives(dup, fullPath=True)
        if children:
            if keepShapes:
                children = list(set(children) - set(cmds.ls(children, shapes=True, long=True)))
            if children:
                cmds.delete(children)
        duplicates.append(dup)
    if duplicates:
        cmds.select(duplicates, r=True)
    return duplicates


def thFollowObjAnimF(inObjList, outObj, mode=1, ifT=True, ifR=True, start=None, end=None):
    """對位並 KEY"""
    # 獲取時間範圍
    if not start is None and not end is None:
        range_ = (end - start)
        #
        doRange = abs(range_)
        doMode = 1 if range_ > 1 else -1
        doStart = start
        #
        cmds.currentTime(start)
    else:
        doRange = 1
        doMode = mode
        doStart = cmds.currentTime(q=True)
    # 複製控制器
    mainGrp = cmds.group(em=True)
    locList = cmds.duplicate(inObjList, rr=True, po=True, rc=True)
    thLockHiddenAttrF(locList, lock=False)
    locGrpList = [cmds.group(x, r=True) for x in locList]
    cmds.parent(locGrpList, mainGrp)
    for n in locList:
        cmds.parentConstraint(outObj, n, mo=True, weight=1, dr=True)
    #
    for i in range(doRange):
        cmds.currentTime(doStart + ((i + 1) * doMode))
        for ii, loc in enumerate(locList):
            if ifT:
                cmds.xform(inObjList[ii], wd=True, t=cmds.xform(loc, q=True, wd=True, t=True))
            if ifR:
                cmds.xform(inObjList[ii], wd=True, ro=cmds.xform(loc, q=True, wd=True, ro=True))
        cmds.setKeyframe(inObjList, breakdown=0, hierarchy='none', controlPoints=0, shape=0)
    # 刪除
    cmds.delete(mainGrp)
    cmds.select(inObjList + [outObj], r=True)


def thFaceToCamF(obj):
    """選擇面向攝影機的面"""
    # 得到最小角度的餘弦值
    minAngle = 180
    angleScalar = mel.eval('sind({})'.format(minAngle))
    # 獲取對象的面孔列表
    faces = cmds.polyInfo(obj, fn=True)
    # 激活相機和視圖軸
    cameraName = cmds.lookThru(cmds.paneLayout('viewPanes', q=True, activePane=True), q=True)
    cameraMatrix = cmds.xform(cameraName, q=True, m=True, ws=True)
    camAx = [0, 0, 1]
    camAxis = mel.eval(
        'pointMatrixMult({{{}}}, {{{}}})'.format(str(camAx)[1:-1], str(cameraMatrix)[1:-1]))
    facesSelected = []
    index = 0
    #
    for face in faces:
        # 獲取面部編號
        buffer = [n for n in face[:-1].split(' ') if n]
        faceNum = int(buffer[1][:-1])
        # 獲取每張臉的局部法線向量
        axis = [float(buffer[2]), float(buffer[3]), float(buffer[4])]
        # 將局部法線與對象矩陣結合起來得到，在世界空間中正常
        transform = cmds.xform(obj, q=True, m=True, ws=True)
        worldAxis = mel.eval(
            'pointMatrixMult({{{}}}, {{{}}})'.format(str(axis)[1:-1], str(transform)[1:-1]))
        # 查找具有相機Z軸的點積的最大值的法線
        dotProd = mel.eval(
            'dotProduct({{{}}}, {{{}}}, 1)'.format(str(worldAxis)[1:-1], str(camAxis)[1:-1]))
        #
        if dotProd > angleScalar:
            facesSelected.append(faceNum)
    doSelect = ['{}.f[{}]'.format(obj, n) for n in facesSelected]
    cmds.select(doSelect, r=True)


def thPivotToWorldF(list_):
    """軸心到世界中心"""
    cmds.xform(list_, ws=True, a=True, rp=[0, 0, 0])
    cmds.xform(list_, ws=True, a=True, sp=[0, 0, 0])


def thPrintUseNucleusF():
    """打印使用的解算器名稱"""
    selectList = cmds.ls(sl=True)
    if not selectList:
        return
    shapeList = cmds.listRelatives(selectList, f=True, s=True)
    nucleusList = []
    for n in shapeList:
        nucleus = cmds.listConnections(n + '.currentState', s=False)
        if nucleus:
            nucleusList.append(nucleus[0])
    nucleusList = list(set(nucleusList))
    sys.stdout.write(str(nucleusList))


def thDeleteNotNucleusF():
    """刪除未使用的解算器"""
    delList = []
    nucleusList = cmds.ls(type='nucleus')
    for n in nucleusList:
        objs = cmds.listConnections(n + '.startFrame', s=False)
        if not objs:
            delList.append(n)
    if delList:
        cmds.delete(delList)


def thSetPaintWeightFreeF(list_):
    """關閉選擇物件權重限制"""
    skinNodeList = thFindSkinNodeF(list_)
    for skinNode in skinNodeList:
        cmds.setAttr(skinNode + '.maintainMaxInfluences', 0)


def thFilterNameListF(list_, str_, mode='yes'):
    """篩選指定字符物件"""
    newList = []
    if mode == 'yes':
        for n in list_:
            if str_ in n:
                newList.append(n)
    elif mode == 'no':
        for n in list_:
            if not str_ in n:
                newList.append(n)
    return newList


def thGetPolyUvPosF(vertexList):
    """get vertex uv pos"""
    # 將選擇的 vertexList 轉為 uv
    uvList = []
    uvListPos = []
    for n in vertexList:
        uv = cmds.polyListComponentConversion(n, fvf=True, tuv=True, vfa=True)[0]
        uvPos = cmds.polyEditUV(uv, q=True)
        uvList.append(uv)
        uvListPos.append(uvPos)
    return [uvList, uvListPos]


def thPlayBlastF(start, end):
    cmds.playblast(
        format='image', sequenceTime=0, clearCache=1, viewer=1, showOrnaments=1, fp=4, percent=97,
        compression='maya', quality=100, st=start, et=end)


def thFilterTransformMoveF(round_=3):
    """篩選有數值的 transform"""
    selectList = cmds.ls(sl=True)
    if not selectList:
        return
    findList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
    findData = [0, 0, 0, 0, 0, 0, 1, 1, 1]
    newList = []
    for n in selectList:
        for ii, nn in enumerate(findList):
            data = cmds.getAttr('{}.{}'.format(n, nn))
            data = round(data, round_)
            if data != findData[ii]:
                newList.append(n)
                break
    cmds.select(newList, r=True)
    return newList


def thBatchSetKeyF(list_, attr, value, startFrame, addFeame):
    """批量 set key"""
    isAddFeame = addFeame
    for i, n in enumerate(list_):
        for ii, nn in enumerate(list_):
            isValue = value if i == ii else 0
            cmds.setKeyframe(
                nn, time=startFrame + i + isAddFeame, at=attr, value=isValue, itt='linear',
                ott='linear')
        isAddFeame += addFeame


def thAverageDataF(dataList, max_=1.0):
    """回傳列表數值加總為 1 的比例數值"""
    # 檢查空列表情況
    if not dataList:
        return []
    totalSum = sum(dataList)
    dataLength = len(dataList)
    # 如果總和為 0，返回平均分配的數值
    if totalSum == 0:
        return [max_ / dataLength] * dataLength
    # 正常情況下按比例縮放
    scalingFactor = max_ / totalSum
    return [value * scalingFactor for value in dataList]


def thScaleValueRangeF(list_, max_):
    """縮放列表區間"""
    maxValue = max(list_)
    scale = max_ / maxValue
    return [i * scale for i in list_]


def thFindVtxSameF(objs):
    """篩選出相同的 mesh"""
    result = []
    mainData = thGetVtxDataF(objs[-1], 3)
    for n in objs[:-1]:
        if thGetVtxDataF(n, 3) == mainData:
            result.append(n)
    result.append(objs[-1])
    return result


def thFindLayerObjF(layer):
    """返回 animLayer 中的物件"""
    attrs = cmds.animLayer(layer, q=True, attribute=True)
    objs = set([attr.split('.')[0] for attr in attrs])
    return objs


def thFindJointConnectMeshF(jointList):
    """
    Get all meshes associated with the skinClusters influenced by the given joints.

    :param jointList: List of joint names
    :return: List of mesh names influenced by the skinClusters of the given joints
    """
    if not isinstance(jointList, list):
        raise ValueError("Input must be a list of joint names.")
    # Initialize an empty set to store unique meshes
    meshList = []
    for joint in jointList:
        if not cmds.objExists(joint):
            continue
        # Find skinClusters connected to the joint
        skinClusters = cmds.listConnections(joint, type="skinCluster")
        if not skinClusters:
            continue
        #
        skinClusters = list(set(skinClusters))
        for skinCluster in skinClusters:
            # Find geometry connected to the skinCluster
            geometryList = cmds.skinCluster(skinCluster, query=True, geometry=True)
            if geometryList:
                for geometryItem in geometryList:
                    # Ensure it is a mesh
                    if cmds.nodeType(geometryItem) == "mesh":
                        mesh = cmds.listRelatives(geometryItem, ap=True, f=True)[0]
                        if mesh:
                            meshList.append(mesh)
    return list(set(meshList))


def thFindSkinJointF(objs):
    """回傳連接 skin 的 joint.
    :type objs: list
    """
    jointList = []
    for n in objs:
        try:
            list_ = cmds.skinCluster(n, q=True, inf=True)
            jointList.extend(list_)
        except:
            pass
    return jointList or None


def thFindSkinNodeF(objs, isAppendNone=False):
    """Find skin node.
    :param objs: list of objects to check for skin clusters
    :param isAppendNone: whether to append None if no skin cluster is found
    :type objs: list
    :type isAppendNone: bool
    :return: list of found skin nodes or None if not found
    """
    # Remove duplicate object names and get only the base object names without components
    uniqueObjs = list({obj.split('.')[0] for obj in objs})
    #
    skinNodeList = []
    for obj in uniqueObjs:
        try:
            node = mel.eval(f'findRelatedSkinCluster {obj}')
            if node:
                skinNodeList.append(node)
            else:
                if isAppendNone:
                    skinNodeList.append(None)
        except RuntimeError:
            if isAppendNone:
                skinNodeList.append(None)
    return skinNodeList


def thFindBlendShapeNodeF(mesh):
    """找連接模型的 blendShape node"""
    if not mesh:
        return
    hisList = cmds.listHistory(mesh)
    blendNode = []
    for n in hisList:
        if not cmds.objExists(n):
            continue
        #
        try:
            if cmds.nodeType(n) == 'blendShape':
                blendNode.append(n)
        except:
            pass
    '''
    blendNode = []
    # Get all the shape nodes under the specified model
    shapeNodes = cmds.listRelatives(mesh, shapes=True, fullPath=True)
    if shapeNodes:
        for shapeNode in shapeNodes:
            # List all the connections to the shape node
            connections = cmds.listConnections(shapeNode, source=True, destination=False, plugs=True)
            if connections:
                for connection in connections:
                    # Check if the connection is a blendShape output
                    if '.outputGeometry' in connection:
                        blendShapeNode = connection.split('.')[0]
                        if cmds.nodeType(blendShapeNode) == 'blendShape':
                            blendNode.append(blendShapeNode)
    # Remove duplicates
    blendNode = list(set(blendNode))
    '''
    return blendNode


def thKeyTangentModeF(mode):
    """更改 set key tangent"""
    cmds.keyTangent(g=True, itt=mode)
    cmds.keyTangent(g=True, ott=mode)
    sys.stdout.write(ThLanguage.tr('設定 key 模式: {}').format(mode))


def thSwitchJointScaleAttrF(joints):
    """設置 joint scale 屬性"""
    data = cmds.getAttr(joints[0] + '.segmentScaleCompensate')
    setData = 0 if data else 1
    for j in joints:
        cmds.setAttr(j + '.segmentScaleCompensate', setData)
    sys.stdout.write('set: {}'.format(setData))


def thResetBindPoseF():
    """重設 skin bind pose"""
    dagPoseList = cmds.ls(typ='dagPose')
    if dagPoseList:
        cmds.delete(dagPoseList)
    cmds.dagPose(save=True, bindPose=True)


def thFromPythonPrintSelectF():
    """以 python 語法打印當前選擇物件"""
    selecyList = cmds.ls(sl=True, fl=True)
    print('-' * 40 + '  Python  ' + '-' * 40)
    text = '''
import maya.cmds as cmds
reName = ''  # 移除指定字符
addName = ''  # 添加命名空間
notExistsList = []  # 找不到的名稱
newList = []  # 新列表
selecyList = {}
doList = [n.replace(reName,'') for n in selecyList] if reName else selecyList
doList = [addName+n for n in doList] if addName else doList
for n in doList:
    if cmds.objExists(n):
        newList.append(n)
    else:
        notExistsList.append(n)
cmds.select(newList, r=True)
if notExistsList:
    print('not find: {{}}'.format(notExistsList))
'''
    text = text.format(selecyList)
    print(text)
    print('-' * 40 + '  Python  ' + '-' * 40)
    #
    cb = QtWidgets.QApplication.clipboard()
    cb.setText(text)


def thIntegrationListF(list1, list2, quantity):
    """隨機抽樣並整合兩個列表"""
    if not len(list1) == len(list2):
        return
    indexList = range(len(list1))
    indexRand = random.sample(indexList, quantity)
    indexOther = list(set(indexList) - set(indexRand))
    #
    newList1 = [list1[i] for i in indexRand]
    newList2 = [list2[i] for i in indexOther]
    combineList = newList1 + newList2
    cmds.select(combineList, r=True)


def thDeleteRepeatMaterialF(print_=True):
    """刪除重複的材質球.
    - 本功能適用於 reference or import
    - 執行會套用最新材質，刪除舊材質
    - 場景中不要存在多個 namespase
    - 執行完成後，請自行刪除 namespase
    """
    materials = cmds.ls(type=['phong', 'lambert', 'blinn', 'phongE'])
    deleteList = []
    splitNamespaseList = []
    namespaseList = []
    noNamespaseList = []
    for n in materials:
        if ':' in n:
            splitNamespaseList.append(n.split(':')[1])
            namespaseList.append(n)
        else:
            noNamespaseList.append(n)
    for n in noNamespaseList:
        if n in splitNamespaseList:
            index = splitNamespaseList.index(n)
            # 指定材質
            cmds.hyperShade(o=n)
            sel = cmds.ls(sl=True)
            sg = cmds.listConnections(namespaseList[index], type='shadingEngine')[0]
            cmds.sets(sel, e=True, fe=sg)
            #
            deleteList.append(n)
            cmds.delete(n)
    if print_:
        sys.stdout.write('delete: {}'.format(str(deleteList)))
    return deleteList


def thSelectAnimLayerF(select):
    """選擇動畫層"""
    root = cmds.animLayer(q=True, r=True)
    layers = cmds.ls(typ='animLayer')
    layerList = [l for l in layers if l != root]
    for layer in cmds.ls(typ='animLayer'):
        if layer != select:
            mel.eval('animLayerEditorOnSelect("{}", 0)'.format(layer))
        else:
            mel.eval('animLayerEditorOnSelect("{}", 1)'.format(layer))
    cmds.animLayer(forceUIRefresh=True)


def thVertexCreateLocF(vtxList, name='followCv', conRotateObj=''):
    """頂點創建 follow locator"""
    if not cmds.objExists('def'):
        cmds.group(em=True, n='def')
    if not cmds.objExists('vtxToLoc_grp'):
        cmds.group(em=True, n='vtxToLoc_grp')
        cmds.group(em=True, n='vtxToLocCv_grp')
        cmds.group(em=True, n='vtxToLocCtrl_grp')
        cmds.hide('vtxToLocCv_grp')
        cmds.parent(
            'vtxToLocCv_grp', 'vtxToLocCtrl_grp', 'vtxToLoc_grp')
        cmds.parent('vtxToLoc_grp', 'def')
    if not cmds.objExists(name + '_vtxToLocLoc_grp'):
        cmds.group(em=True, n=name + '_vtxToLocLoc_grp')
        cmds.parent(name + '_vtxToLocLoc_grp', 'vtxToLocCtrl_grp')
    if conRotateObj:
        if not cmds.objExists('{}_vtxToLocRotate_{}'.format(name, conRotateObj)):
            cmds.group(em=True, n='{}_vtxToLocRotate_{}'.format(name, conRotateObj))
            cmds.group(
                '{}_vtxToLocRotate_{}'.format(name, conRotateObj),
                n='{}_vtxToLocRotate_{}_grp'.format(name, conRotateObj))
            ThAdsorptionObj(
                ['{}_vtxToLocRotate_{}_grp'.format(name, conRotateObj)], conRotateObj)
            cmds.orientConstraint(
                [conRotateObj, '{}_vtxToLocRotate_{}'.format(name, conRotateObj)], mo=True,
                weight=1)
            cmds.parent(
                '{}_vtxToLocRotate_{}_grp'.format(name, conRotateObj), 'vtxToLocCtrl_grp')
    # create
    locList = []
    for index, n in enumerate(vtxList, 1):
        edges = cmds.polyListComponentConversion(n, fvf=True, te=True, vfa=True)
        edgesList = cmds.filterExpand(edges, ex=1, sm=32)
        cv = cmds.polyToCurve(edgesList[0], form=2, degree=3)
        cv0 = cmds.rename(cv[0], name + '_vtxToLoc_cv#')
        cv1 = cmds.rename(cv[1], name + '_vtxToLocEdge_cv#')
        cmds.select(cl=True)
        locator = cmds.spaceLocator(p=[0, 0, 0], n=name + '_vtxToLoc_loc#')[0]
        locList.append(locator)
        cmds.createNode('pointOnCurveInfo')
        poitInfo = cmds.createNode(
            'pointOnCurveInfo', n='{}_vtxToLocLoc_info{}'.format(name, index))
        cmds.connectAttr(cv0 + '.worldSpace', poitInfo + '.inputCurve', f=True)
        getPosition = cmds.getAttr(poitInfo + '.position')[0]
        getMove = cmds.pointPosition(n)
        for ii in range(3):
            ifMove = round(getMove[ii], 2) == round(getPosition[ii], 2)
            if not ifMove:
                cmds.setAttr(poitInfo + '.parameter', 1)
                break
        cmds.connectAttr(poitInfo + '.position', locator + '.translate', f=True)
        if conRotateObj:
            cmds.connectAttr(
                '{}_vtxToLocRotate_{}.r'.format(name, conRotateObj), locator + '.r', f=True)
        cmds.parent(locator, name + '_vtxToLocLoc_grp')
        cmds.parent(cv0, 'vtxToLocCv_grp')
    cmds.select(locList, r=True)
    return locList


def thDisconnectHairNucleusF(hairSysList):
    """斷開 hair sys 與 nucleus 連接"""
    # 找 shpae node
    hairSysShapeList = cmds.listRelatives(hairSysList, f=True, s=True)
    for hair in hairSysShapeList:
        # 找被連接
        inAttr = cmds.connectionInfo(hair + '.startFrame', sfd=True)
        cmds.disconnectAttr(inAttr, hair + '.startFrame')
        inAttr = cmds.connectionInfo(hair + '.nextState', sfd=True)
        cmds.disconnectAttr(inAttr, hair + '.nextState')
        # 找連接
        outAttrs = cmds.connectionInfo(hair + '.startState', dfs=True)
        for attr in outAttrs:
            cmds.disconnectAttr(hair + '.startState', attr)
        outAttrs = cmds.connectionInfo(hair + '.currentState', dfs=True)
        for attr in outAttrs:
            cmds.disconnectAttr(hair + '.currentState', attr)


def thBatchOffsetF(objList, conAttr, objFollow, onOff=True, reverse=False, offsetForLen=True):
    """
    批次為多個物件建立 drivenKeyframe，根據控制器屬性 objFollow 偏移啟用。

    參數說明：
    - objList: 目標物件列表。
    - conAttr: 每個物件要被控制的屬性（不含物件名）。
    - objFollow: 控制的 driver 屬性（完整名，如 control.attr）。
    - onOff: 控制是否開啟（True 開，False 關）。
    - reverse: 是否反轉物件順序。
    - offsetForLen: 若為 True，將 offset 平均分配至 10；若為 False，每次 offset = 1。
    """
    if reverse:
        objList = list(reversed(objList))
    #
    valStart, valEnd = (0, 1) if onOff else (1, 0)
    total = len(objList)
    if total == 0:
        cmds.warning("objList 為空")
        return
    # 初始 driven keyframe 設定
    cmds.setAttr(objFollow, 0)
    for obj in objList:
        attrFull = f"{obj}.{conAttr}"
        cmds.setAttr(attrFull, valStart)
        cmds.setDrivenKeyframe(attrFull, cd=objFollow, itt='linear', ott='linear')
    # 計算 offset 邏輯
    keyAttrs = [f"{obj}.{conAttr}" for obj in objList]
    #
    for i, obj in enumerate(objList):
        drivenAttr = f"{obj}.{conAttr}"
        if offsetForLen:
            # 分佈於 0~10 區間
            offset = (i + 1) * (10.0 / total) if i < total - 1 else 10.0
        else:
            offset = i + 1  # 每次遞增 1，從 1 開始
        #
        cmds.setAttr(objFollow, offset)
        cmds.setAttr(drivenAttr, valEnd)
        cmds.setDrivenKeyframe(keyAttrs, cd=objFollow, itt='linear', ott='linear')


def thCopyAndAlignF(objs, main, ifAgainst=False):
    """複製並對齊"""
    newList = []
    for obj in objs:
        new = cmds.duplicate(main, rr=True, rc=True)[0]
        if ifAgainst:
            ThAdsorptionObj([new], obj, 'tr')
        newList.append(new)
    cmds.delete(main)
    cmds.select(newList, r=True)


def thEditPivotF(objs, main):
    """編輯軸心"""
    pivot = cmds.xform(main, q=True, ws=True, rp=True)
    for obj in objs:
        cmds.xform(obj, ws=True, a=True, rp=[pivot[0], pivot[1], pivot[2]])
        cmds.xform(obj, ws=True, a=True, sp=[pivot[0], pivot[1], pivot[2]])
    cmds.select(objs, r=True)


def thVtxJointF(vertexList):
    """頂點創建 joint"""
    for vertex in vertexList:
        coordinate = cmds.xform(vertex, q=True, ws=True, t=True)
        cmds.select(cl=True)
        joint = cmds.joint()
        cmds.xform(joint, t=coordinate)


def thCreateTxtF(
    txt, objs, size=1, font='Noto Sans TC', isCenterPivot=False, rotate=(0, 0, 0),
    isOverrideDisplayType=True):
    """創建說明文字"""
    list_ = []
    for obj in objs:
        # 創建
        node = cmds.textCurves(f=font, t=txt, n=obj, ch=False)
        # 命名 grp
        newName = cmds.rename(node[0], f'{obj}_txt_grp#')
        list_.append(newName)
        # 刪除子 grp
        children = cmds.listRelatives(newName, c=True, typ='transform')
        cmds.ungroup(children)
        # 命名 curve
        children = cmds.listRelatives(newName, c=True, typ='transform')
        for c in children:
            cmds.rename(c, f'{obj}_txt#')
        # template
        cmds.setAttr(f'{newName}.overrideEnabled', 1)
        if isOverrideDisplayType:
            cmds.setAttr(f'{newName}.overrideDisplayType', 2)
        else:
            cmds.setAttr(f'{newName}.overrideDisplayType', 1)
        # center pivot
        if isCenterPivot:
            cmds.xform(newName, cp=True)
        # rotate
        cmds.rotate(rotate[0], rotate[1], rotate[2], newName, r=False, os=True, fo=True)
        # 對位
        ThAdsorptionObj([newName], obj, 't')
        # scale
        cmds.setAttr(f'{newName}.s', size, size, size)
        # parent
        cmds.parent(newName, obj)
    cmds.select(list_, r=True)
    return list_


def thSetShapeAttrF(objs, attr, data=None):
    """設定 shape attr"""
    try:
        shapeList = cmds.listRelatives(objs, f=True, s=True)
        #
        if not data is None:
            doData = data
        else:
            doData = 0 if cmds.getAttr(f'{shapeList[0]}.{attr}') else 1
        #
        for shape in shapeList:
            cmds.setAttr(f'{shape}.{attr}', doData)
    except:
        pass


def thDataTransferF(
    refList, newList, clear=True, addUp=False, addUpScale=False, scaleList=None,
    scaleValue=None):
    """數值傳遞"""
    attrs = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz']
    # get
    data0 = []
    for n in refList:
        data1 = []
        for attr in attrs:
            data1.append(cmds.getAttr('{}.{}'.format(n, attr)))
        data0.append(data1)
    # scale
    if scaleList:
        defData = [0, 0, 0, 0, 0, 0, 1, 1, 1]
        for i, n in enumerate(refList):
            if not n in scaleList:
                continue
            for ii, attr in enumerate(attrs):
                data0[i][ii] = ((data0[i][ii] - defData[ii]) * scaleValue) + defData[ii]
    # add
    if addUp:
        addAttr = attrs if addUpScale else attrs[:6]
        for i, n in enumerate(newList):
            for ii, attr in enumerate(addAttr):
                data = cmds.getAttr('{}.{}'.format(n, attr))
                data0[i][ii] += data
    # set
    for i, n in enumerate(newList):
        for ii, attr in enumerate(attrs):
            cmds.setAttr('{}.{}'.format(n, attr), data0[i][ii])  # clear
    if clear:
        stratData = [0, 0, 0, 0, 0, 0, 1, 1, 1]
        for n in refList:
            for ii, attr in enumerate(attrs):
                cmds.setAttr('{}.{}'.format(n, attr), stratData[ii])


def thDeleteDrivenKeyF(objs):
    """刪除 driven key"""
    type = ['animCurveUA', 'animCurveUL', 'animCurveUU']
    for obj in objs:
        list_ = cmds.listConnections(obj)
        for n in list_:
            for t in type:
                if cmds.nodeType(n) == t:
                    cmds.delete(n)
                    break


def thDynOutlinerF(objs, main, rename=True):
    """歸納力學物件"""
    if not objs or not main:
        return
    # 獲取標籤名
    label = main.replace('_dyn_grp', '')
    # 獲取物件類別列表
    objTypes = thTypeF(objs)
    # 定義列表
    types = [['hairSystem'], ['nCloth'], ['nucleus'], ['nRigid'], ['mesh'],
        ['airField', 'dragField', 'gravityField', 'newtonField', 'radialField',
            'turbulenceField', 'uniformField', 'vortexField']]
    tx = ['hairSystem', 'nCloth', 'nucleus', 'nRigid', 'mesh', 'field']

    def _typeIndexF(objType):
        """物件類別 → types 的索引；不認得就回 None（歸到 other）。"""
        for i, typeList in enumerate(types):
            if objType in typeList:
                return i
        return None

    def _parentF(obj, grp):
        """已在同一個 grp 下就跳過，重跑不會因 parent 到自己人而報錯。"""
        parents = cmds.listRelatives(obj, parent=True, fullPath=True) or []
        grpLong = cmds.ls(grp, long=True)
        if parents and grpLong and parents[0] == grpLong[0]:
            return
        cmds.parent(obj, grp)

    # 創建基本 grp
    if not cmds.objExists('dyn'):
        cmds.group(em=True, n='dyn')
    if not cmds.objExists(label + '_dyn_grp'):
        cmds.group(em=True, n=label + '_dyn_grp')
        cmds.parent(label + '_dyn_grp', 'dyn')
    # 進入物件循環
    for i, obj in enumerate(objs):
        # 物件屬於 types 列表中的多少索引直
        inbex = _typeIndexF(objTypes[i])
        # 如果找不到索引值就定義為 'other' 類別
        typ = 'other' if inbex is None else tx[inbex]
        grp = '{}_dyn_{}_grp'.format(label, typ)
        # 創建 grp
        if not cmds.objExists(grp):
            cmds.group(em=True, n=grp)
            cmds.parent(grp, label + '_dyn_grp')
        # rename and parent
        nName = obj
        if rename:
            nName = cmds.rename(
                obj, '{}_dyn_{}#'.format(label, objTypes[i]))
        _parentF(nName, grp)


def thFieldTurbulenceF(meshList, ctrl, dynNode, name='object'):
    """假風場"""
    if not meshList:
        return
    # 創建假風場
    field = cmds.turbulence(
        n=name + '_turbulenceField#', pos=[0, 0, 0], m=5, att=1, f=1, phaseX=0, phaseY=0, phaseZ=0,
        noiseLevel=0, noiseRatio=0.707, mxd=1, vsh='none', vex=0, vof=[0, 0, 0], vsw=360, tsr=0.5)[
        0]
    dynNodeShape = cmds.listRelatives(dynNode, s=True)[0]
    cmds.connectDynamic(dynNodeShape, f=field)
    cmds.setAttr(field + '.attenuation', 0)
    cmds.setAttr(field + '.useMaxDistance', 0)
    # 添加屬性
    cmds.addAttr(ctrl, k=True, ln='field', at='enum', en='------:------:')
    cmds.setAttr(ctrl + '.field', e=True, channelBox=True)
    cmds.addAttr(ctrl, k=True, ln='magnitude_', at='double', dv=5)
    cmds.addAttr(ctrl, k=True, ln='frequency_', at='double', dv=1)
    cmds.addAttr(ctrl, k=True, ln='field_wind_X', at='double', dv=1)
    cmds.addAttr(ctrl, k=True, ln='field_wind_Y', at='double', dv=0)
    cmds.addAttr(ctrl, k=True, ln='field_wind_Z', at='double', dv=0)
    # ex
    ex = ''
    ex += '{0}.magnitude = {1}.magnitude_;\n'
    ex += '{0}.frequency = {1}.frequency_;\n'
    ex += '{0}.tx = frame * {1}.field_wind_X;\n'
    ex += '{0}.ty = frame * {1}.field_wind_Y;\n'
    ex += '{0}.tz = frame * {1}.field_wind_Z;'
    ex = ex.format(field, ctrl)
    cmds.expression(n='{}_dynField_EX#'.format(name), s=ex)


def thGrpParentF(objs, reverse=False, layout_=0, select=True, ret=False, isFreeParent=False):
    """物件 parent to group.
    :return: str
        頂級父物件
    """
    if reverse:
        objs = objs[::-1]
    grp = objs[:-1]
    obj = objs[1:]
    #
    for i, g in enumerate(grp):
        # 找父層級
        father = g
        for ii in range(layout_):
            father = cmds.listRelatives(father, ap=True)[0]
        #
        if isFreeParent:
            ThFreeParent(obj[i], [father])
        else:
            cmds.parent([father, obj[i]])
    #
    if select:
        cmds.select(objs, r=True)
    #
    if ret:
        father = objs[-1]
        for i in range(layout_):
            father = cmds.listRelatives(father, ap=True)[0]
        return father


def thCvToFollowLocF(cvList, quantity, name='obj'):
    """曲線上創建跟隨 locator"""
    locList = []

    def app(cv, quantity, name):
        locList = []
        # 判斷是否為閉合曲線
        shape = cmds.listRelatives(cv, f=True, s=True)[0]
        open = cmds.getAttr(shape + '.form')
        openClose = 0 if open else 1
        maxVertex = cmds.getAttr(shape + '.maxValue')
        addTime = maxVertex / (quantity - openClose)
        #
        add = 0
        for i in range(quantity):
            # 創建曲線測量結點
            poci = cmds.createNode(
                'pointOnCurveInfo', n='{}_pointOnCurveInfo{}'.format(name, i + 1))
            # 設置位置
            cmds.setAttr(poci + '.parameter', add)
            # 關聯 curve
            cmds.connectAttr(shape + '.worldSpace[0]', poci + '.inputCurve')
            # 創建 locator
            loc = cmds.spaceLocator(n='{}_locator{}'.format(name, i + 1))[0]
            locList.append(loc)
            # 關聯 locator
            cmds.connectAttr(poci + '.position', loc + '.translate')
            #
            add += addTime
            if add > maxVertex:
                add = maxVertex
        return locList

    #
    for i, n in enumerate(cvList, 1):
        locList.extend(app(n, quantity, '{}{}'.format(name, i)))
    cmds.select(locList, r=True)
    return locList


def thSetNoAniF(objs):
    """設置不動"""
    if not cmds.objExists('def'):
        cmds.group(em=True, n='def')
    grpList = thLocatorGrpF(objs, 'nAnim')
    sys_ = cmds.group(em=True, n='thNoAnimObjSys#')
    cmds.parent(sys_, 'def')
    for i, n in enumerate(objs):
        cGrp1 = cmds.group(em=True, n='nLoc_{}1'.format(grpList[i]))
        cGrp2 = cmds.group(cGrp1, n='nLoc_{}2'.format(grpList[i]))
        cmds.parent(cGrp2, sys_)
        cmds.parentConstraint([sys_, cGrp1], mo=True, weight=1)
        cmds.connectAttr('{}.t'.format(n), '{}.t'.format(cGrp2))
        cmds.connectAttr('{}.r'.format(n), '{}.r'.format(cGrp2))
        cmds.connectAttr('{}.t'.format(cGrp1), '{}.t'.format(grpList[i]))
        cmds.connectAttr('{}.r'.format(cGrp1), '{}.r'.format(grpList[i]))


def thDelNamespaceF():
    # 取得所有命名空間（包含巢狀）
    allNamespaces = cmds.namespaceInfo(recurse=True, listOnlyNamespaces=True) or []
    # Maya 的預設命名空間，這些不能移除
    defaultNamespaces = ['UI', 'shared']
    # 過濾出自訂命名空間
    customNamespaces = [ns for ns in allNamespaces if ns not in defaultNamespaces]
    # 反向排序，從最深層的命名空間開始處理
    for namespace in sorted(customNamespaces, reverse=True):
        try:
            print(f"Merging and removing namespace: {namespace}")
            cmds.namespace(removeNamespace=namespace, mergeNamespaceWithRoot=True)
        except Exception as error:
            print(f"Failed to remove namespace {namespace}: {error}")


def thDelUnknownF():
    """刪除未知節點"""
    nodes = cmds.ls(typ='unknown')
    for n in nodes:
        if cmds.lockNode(n, q=True, l=True):
            cmds.lockNode(n, l=False)
    if nodes:
        cmds.delete(nodes)


def thRandDataF(objs, attrList, min_, max_):
    """隨機數值"""
    for obj in objs:
        for attr in attrList:
            data = random.uniform(min_, max_)
            cmds.setAttr(obj + '.' + attr, data)


def thSoftToClusterF():
    selection = cmds.ls(sl=True)
    sel = selection[0].split('.')
    richSel = om2.MGlobal.getRichSelection()
    richSelList = richSel.getSelection()
    path, component = richSelList.getComponent(0)
    componentFn = om2.MFnSingleIndexedComponent(component)
    cluster = cmds.cluster(rel=True)
    clusterSet = cmds.listConnections(cluster, type='objectSet')
    cmds.select(selection[0], r=True)
    for i in range(0, componentFn.getCompleteData()):
        weight = componentFn.weight(i)
        v = componentFn.element(i)
        w = weight.influence
        vtx = (sel[0] + '.vtx[%d]') % v
        cmds.sets(vtx, add=clusterSet[0])
        cmds.percent(cluster[0], vtx, v=w)
    cmds.select(cluster)


def thTypeF(objs):
    """回傳物件 type"""
    typeList = []
    for obj in objs:
        # 尋找子層級中的 dag
        shapes = cmds.listRelatives(obj, s=True, f=True)
        # 如果沒有 dag，就判斷物件類別
        if shapes:
            typeList.append(cmds.nodeType(shapes[0]))
        else:
            typeList.append(cmds.nodeType(obj))
    return typeList


def thClearStrF(list_, str_):
    """清除指定字符"""
    renamedList = []
    for n in list_:
        # 只對短名取代：`grp|obj` 相對路徑直接代換會把 `|` 帶進新名稱。
        leaf = n.split('|')[-1]
        newName = leaf.replace(str_, '')
        if newName != leaf:
            renamedList.append(cmds.ls(cmds.rename(n, newName), long=True)[0])
        else:
            renamedList.append(cmds.ls(n, long=True)[0])
    rdn = ThRemoveDuplicateNames(renamedList)
    rdn.doRenameF()
    cmds.select(rdn.newObjs or renamedList, r=True)


def thJointDrawStyleF(joints):
    """joint 的 displat style"""
    appDict = {0: 2, 2: 0}
    # joint list
    if not joints:
        joints = cmds.ls(type='joint')
    #
    if joints:
        data = cmds.getAttr(joints[0] + '.drawStyle')
        for j in joints:
            cmds.setAttr(j + '.drawStyle', appDict[data])


def thGetMouseCoordinatesF():
    """讀取滑鼠座標"""

    class POINT(Structure):
        _fields_ = [("x", c_long), ("y", c_long)]

    pt = POINT()
    windll.user32.GetCursorPos(byref(pt))
    return [pt.x, pt.y]


def thSelectJointVtxF(joints, mesh):
    """選擇與骨骼連接的 vertex"""
    # get joints skin node
    skinNode = thFindSkinNodeF([mesh])[0]
    #
    vtxList = []
    for j in joints:
        cmds.select(cl=True)
        cmds.skinCluster(skinNode, e=True, siv=j)
        vtxList.extend(cmds.ls(sl=True, fl=True))
    cmds.select(list(set(vtxList)), r=True)


def thGetMaterialF(objs):
    """
    讀取指定物件的材質球名稱（支援多物件與防呆）
    :param objs: 物件或物件清單
    :return: 去重後的材質球名稱 list
    """
    if not objs:
        return []
    # 確保是 list（支援單一物件傳入）
    if isinstance(objs, str):
        objs = [objs]
    #
    materials = []
    #
    for obj in objs:
        # 取得 shape 節點
        shapes = cmds.listRelatives(obj, shapes=True, fullPath=True) or []
        for shape in shapes:
            # 檢查 intermediateObject 屬性是否為 0 (非中繼物件)
            isIntermediate = cmds.getAttr(shape + ".intermediateObject")
            if isIntermediate:
                continue
            # 取得 shadingEngine
            sgList = cmds.listConnections(shape, type='shadingEngine') or []
            for sg in sgList:
                # 取得材質球
                shader = cmds.connectionInfo(f'{sg}.surfaceShader', sourceFromDestination=True)
                if shader:
                    mat = shader.split('.')[0]
                    if cmds.objExists(mat):
                        materials.append(mat)
    # 去重後回傳
    return list(set(materials))


def thUseSelMaterialF(objs):
    """套用最後選擇模型之材質"""
    shape = cmds.listRelatives(objs[-1], s=True)
    sg = cmds.listConnections(shape, type='shadingEngine')[0]
    for obj in objs[:-1]:
        cmds.sets(obj, e=True, forceElement=sg)


def thBatchEnableF(objFollow, objOffset, objList, conAttr, segmentation=None):
    """控制物件屬性依序以 0 至 1 數值啟動.
    :type objFollow: str 控制跟隨的屬性
    :type objOffset: str 控制偏移的屬性
    :type objList: list 物件列表
    :type conAttr: str 被控制的屬性
    :type segmentation: int
    """
    # 計算累加值
    add = 10.0 / segmentation if segmentation else 10.0 / len(objList)
    max = add
    min = 0
    for i, obj in enumerate(objList):
        # max offset 加減節點
        maxPma = cmds.createNode('plusMinusAverage', n=obj + '_follow_max_PMA#')
        cmds.setAttr(maxPma + '.operation', 1)
        cmds.setAttr(maxPma + '.input1D[0]', max)
        cmds.connectAttr(objOffset, maxPma + '.input1D[1]')
        # min offset 加減節點
        minPma = cmds.createNode('plusMinusAverage', n=obj + '_follow_min_PMA#')
        cmds.setAttr(minPma + '.operation', 2)
        cmds.setAttr(minPma + '.input1D[0]', min)
        cmds.connectAttr(objOffset, minPma + '.input1D[1]')
        # 限制 offset max
        maxSr = cmds.createNode('setRange', n=obj + '_follow_max_SR#')
        cmds.connectAttr(maxPma + '.output1D', maxSr + '.valueX')
        cmds.setAttr(maxSr + '.oldMaxX', 10)
        cmds.setAttr(maxSr + '.oldMinX', 0)
        cmds.setAttr(maxSr + '.maxX', 10)
        cmds.setAttr(maxSr + '.minX', 0)
        # 限制 offset min
        minSr = cmds.createNode('setRange', n=obj + '_follow_min_SR#')
        cmds.connectAttr(minPma + '.output1D', minSr + '.valueX')
        cmds.setAttr(minSr + '.oldMaxX', 10)
        cmds.setAttr(minSr + '.oldMinX', 0)
        cmds.setAttr(minSr + '.maxX', 10)
        cmds.setAttr(minSr + '.minX', 0)
        # 將輸出結果限制在 0 ~ 1
        sr = cmds.createNode('setRange', n=obj + '_follow_SR#')
        cmds.connectAttr(objFollow, sr + '.valueX')
        cmds.connectAttr(maxSr + '.outValueX', sr + '.oldMaxX')
        cmds.connectAttr(minSr + '.outValueX', sr + '.oldMinX')
        cmds.setAttr(sr + '.maxX', 1)
        cmds.setAttr(sr + '.minX', 0)
        cmds.connectAttr(sr + '.outValueX', obj + '.' + conAttr)
        #
        min += add
        max += add


def thOpenPathF(mode):
    """打開該檔資料夾.
    :type mode: str
        'file' | 'temp' | 'default'
    """
    path = None
    if mode == 'file':
        path = os.path.dirname(cmds.file(q=True, sn=True))
    elif mode == 'temp':
        path = mel.eval('getenv TMPDIR')
    elif mode == 'default':
        path = cmds.workspace(q=True, rd=True)
    os.startfile(path)


def thBatchRenameF(objs, name, changeChildren=False):
    """批量重新命名
    :type objs: list
    :type name: str
    :type changeChildren: bool
    """
    newName = []
    if not changeChildren:
        for obj in objs:
            newName.append(cmds.rename(obj, name + '#'))
    else:
        groups = []
        for obj in objs:
            rootLong = cmds.ls(obj, long=True)[0]
            nodes = [rootLong] + (cmds.listRelatives(rootLong, ad=True, f=True) or [])
            nodes = sorted(set(nodes), key=lambda p: p.count('|'), reverse=True)
            entries = []
            groupIndex = len(groups)
            for i, node in enumerate(nodes):
                depth = node.count('|')
                tempName = cmds.rename(
                    node, '__thBatchRename_{}_{}__'.format(groupIndex, i))
                entries.append((depth, tempName))
            entries.sort(key=lambda item: item[0])
            groups.append(entries)
        index1 = 1
        for entries in groups:
            for _depth, tempName in entries:
                newName.append(
                    cmds.rename(tempName, '{}{}_#'.format(name, index1)))
            index1 += 1
    return newName


def thSelCreateJointF(objs):
    """依據選擇物件中心創建 joint"""
    cl = cmds.cluster(objs)[1]
    cmds.select(cl=True)
    jo = cmds.joint()
    ThAdsorptionObj([jo], cl, 't')
    cmds.delete(cl)
    return jo


def thMirrorJointF(joints, axial, renameName=None, automaticRe=True):
    """鏡像 joint"""
    newJoint = []
    lLift = ['left', 'left_', '_left', 'L_', '_L', 'Left', 'Left_', '_Left']
    rList = ['right', 'right_', '_right', 'R_', '_R', 'Right', 'Right_', '_Right']
    axialData = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}
    #
    combineLrList = [lLift, rList]

    #
    def getRenameNameF(joint):
        """自動替換名稱"""
        if not automaticRe:
            return renameName if renameName else ['', '']
        #
        for lrListId, lrList in enumerate(combineLrList):
            for lrId, lr in enumerate(lrList):
                if lr in joint:
                    return [lr, combineLrList[1 - lrListId][lrId]]
        return renameName if renameName else ['', '']

    #
    for joint in joints:
        doRenameName = getRenameNameF(joint)
        mirroredJoint = cmds.mirrorJoint(
            joint, mb=True,
            myz=axialData[axial][0], mxz=axialData[axial][1],
            mxy=axialData[axial][2], sr=doRenameName)[0]
        newJoint.append(mirroredJoint)
    #
    cmds.select(newJoint, r=True)
    return newJoint


def thWeightToCtrlF(mainObj, obj, vlSize=1):
    """以少數控制多數.
    :type mainObj: list
    :type obj: list
    :type vlSize: float
    """
    # 創建 vl
    vlCls = ThVtxLocator(
        objs=obj, name='WTC', ifVl=True, vlSize=vlSize)
    vlCls.createVlAndFollicleF()
    # constrain obj
    for i, follicle in enumerate(vlCls.follicleList):
        cmds.parentConstraint([follicle, obj[i]], mo=True, weight=1)
    # 在 mainObj 底下創建 joint
    jointList = []
    for n in mainObj:
        cmds.select(cl=True)
        joint_ = cmds.joint(n=n + '_WTC_joint#')
        # 對位
        ThAdsorptionObj([joint_], n, 'tr')
        #
        jointList.append(joint_)
        cmds.parent(joint_, n)
    # skin
    cmds.skinCluster(jointList, vlCls.vl, mi=5, dr=4.0, tsb=True)
    cmds.hide(jointList)
    # 統一 weight
    vlCls.uniteWightF([vlCls.vl])
    return jointList


def thRemoveStrNumF(str_, isClearHyphen=True):
    """去掉字符字尾數字.
    :return: list
        [新的字串, 去掉的字符]
    """
    # 去掉數字
    tx = str_
    index = re.search(r'\d*$', tx).start()
    tx = tx[:index]
    if isClearHyphen:
        # 去掉 '_'
        index = re.search(r'_*$', tx).start()
        tx = tx[:index]
    return [tx, str_[index:]]


def thLocatorGrpF(objs, name=None):
    """創建與物件相同軸向的 grp"""
    newGrpList = []
    for obj in objs:
        # 取得新名稱
        # 獲取去掉尾數的字串
        removeNum = thRemoveStrNumF(obj)
        # 新名稱
        newName = None
        # 字尾是否名為 '_grp'
        if re.search(r'_*[Gg]rp$', removeNum[0]):
            newName = removeNum[0] + '#'
        else:
            newName = removeNum[0] + removeNum[1] + '_grp#'
        # 是否增加前綴
        if name:
            if not re.search(r'^' + name, newName):
                newName = '{}_{}'.format(name, newName)
        # 取得物件父層級名稱
        father = cmds.listRelatives(obj, p=True, f=True)
        # 創建空 grp
        newGrp = cmds.group(em=True, n=newName)
        # grp 對位
        ThAdsorptionObj([newGrp], obj)
        # parent
        if father:
            cmds.parent(newGrp, father[0])
            # freeze
            cmds.makeIdentity(
                newGrp, apply=True, t=True, r=True, s=True, n=False, pn=True)
        cmds.parent(obj, newGrp)
        newGrpList.append(newGrp)
    return newGrpList


def thObjForObjSkinF(obj1, obj2):
    """依據物件 skin 物件"""
    # 物件1 的 joint
    joints = thGetSkinJointF([obj1])
    #
    cmds.skinCluster(joints, obj2, mi=5, dr=4.0, tsb=True)


def thDefSineSwirlRigF(obj):
    """Sine 變形器設定漩渦 rig effects.
    :type obj: str
    """
    # create def
    sineNode1 = cmds.nonLinear(obj, type='sine', n='def_swirl_sine#')
    sineNode2 = cmds.nonLinear(obj, type='sine', n='def_swirl_sine#')
    # set attr
    cmds.setAttr(sineNode1[0] + '.dropoff', 1)
    cmds.setAttr(sineNode1[0] + '.amplitude', .6)
    cmds.setAttr(sineNode1[0] + '.wavelength', .5)
    cmds.setAttr(sineNode2[0] + '.offset', .13)
    mainGrp = cmds.group([sineNode1[1], sineNode2[1]], n='def_swirl_sine_grp#')
    cmds.group([sineNode1[1], sineNode2[1]], n='def_swirl_sine_grp#')
    cmds.rotate(0, 0, 0, sineNode1[1])
    cmds.rotate(0, 90, 0, sineNode2[1])
    cmds.rotate(90, 0, 0, mainGrp)
    # connect
    cmds.connectAttr(
        sineNode1[0] + '.amplitude', sineNode2[0] + '.amplitude')
    cmds.connectAttr(
        sineNode1[0] + '.wavelength', sineNode2[0] + '.wavelength')
    cmds.connectAttr(
        sineNode1[0] + '.dropoff', sineNode2[0] + '.dropoff')
    cmds.select(mainGrp, r=True)


def thCtrlDefaultPoseF(objs, setAttrList=None):
    """物件回到初始值"""
    data = {'tx': 0, 'ty': 0, 'tz': 0, 'rx': 0, 'ry': 0, 'rz': 0, 'sx': 1, 'sy': 1, 'sz': 1}
    setAttrList = setAttrList if setAttrList else list(data.keys())
    for obj in objs:
        for attr in setAttrList:
            if not attr in data:
                continue
            try:
                cmds.setAttr(obj + '.' + attr, data[attr])
            except:
                pass


def thDeleteConstrainNodeF(objs):
    """刪除 constrain node"""
    typeList = [
        'pointConstraint', 'aimConstraint', 'orientConstraint', 'scaleConstraint',
        'parentConstraint', 'pointOnPolyConstraint', 'tangentConstraint',
        'normalConstraint']
    # 刪除連接到該物件的 constrain
    for obj in objs:
        for type in typeList:
            node = eval('cmds.' + type + '(obj, q=True)')
            if node:
                cmds.delete(node)
    # 刪除層級底下的 constrain node
    node = cmds.listRelatives(objs, typ=typeList, c=True, f=True)
    if node:
        cmds.delete(node)


def thReplaceCurveShapeF(objs):
    """替換 curve shape.
    :type objs: list
        [被替換的, 主要的 shape]
    """
    # 最後選擇物件的 shape
    for obj in objs[:-1]:
        # 複製基礎 curve
        new = cmds.duplicate(objs[-1], n='th_copy_shape#', rr=True)
        # 獲取基礎 curve shape
        newShape = cmds.listRelatives(new, s=True)
        # 獲取被取代 curve shape
        inShape = cmds.listRelatives(obj, s=True, f=True)
        cmds.parent(newShape, obj, r=True, s=True)
        # 刪除
        cmds.delete(new, inShape)
        cmds.rename(newShape, obj + 'Shape')
    cmds.select(objs[:-1])


def thReverseConnectF(sel, ctrlAttr, conAttr):
    """一對多控制 0 與 1 切換數值.
    :type sel: list
    :type ctrlAttr: list (ctrl, attr)
    :type conAttr: str
    """
    # 創建 node
    pma = cmds.createNode('plusMinusAverage', n=ctrlAttr[0] + '_' + ctrlAttr[1] + '_conPMA#')
    cmds.setAttr(pma + '.operation', 2)
    cmds.setAttr(pma + '.input1D[0]', 1)
    # 關聯
    cmds.connectAttr(ctrlAttr[0] + '.' + ctrlAttr[1], pma + '.input1D[1]')
    for n in sel:
        cmds.connectAttr(pma + '.output1D', n + '.' + conAttr)


def thGetSkinJointF(mesh):
    """讀取 skin 的 joint.
    :type mesh: list
    """
    jointList = []
    for n in mesh:
        pass
        skin = thFindSkinNodeF([n])[0]
        joint = cmds.skinCluster(skin, q=True, wi=True)
        jointList.extend(joint)
    return jointList


def thSetCtrlColorF(objs, color):
    """設定控制器 color.
    :type objs: list
    :type color: int
    """
    # 找物件的 shape nnode
    shape = cmds.listRelatives(objs, f=True, s=True)
    if color:
        for n in shape:
            cmds.setAttr(n + '.overrideEnabled', 1)
            cmds.setAttr(n + '.overrideColor', color)
    else:
        for n in shape:
            cmds.setAttr(n + '.overrideEnabled', 0)


def thMyControllerF(
    name=None, style='circle', axial='y', scale=1.0, color=0, lockHideAttr=(0, 0, 0, 0)):
    """Create my style controller.
    :type name: str
    :type style: str
        'square' | 'cube' | 'cones' |
        'circle' | 'ball' | 'x' | 'locator' | 'joint'
        'grp' | 'handles'
    :type axial: str
        'x' | 'y' | 'z'
    """
    # dict
    applyDict = {
        'square': '''\
curve -d 1 -p -1 0 -1 -p 1 0 -1 -p 1 0 1 
    -p -1 0 1 -p -1 0 -1 -k 0 -k 1 -k 2 -k 3 -k 4''',
        'cube': '''\
curve -d 1 -p -0.5 0.5 0.5 -p -0.5 0.5 -0.5 
    -p 0.5 0.5 -0.5 -p 0.5 0.5 0.5 -p -0.5 0.5 0.5 
    -p -0.5 -0.5 0.5 -p 0.5 -0.5 0.5 -p 0.5 0.5 0.5 
    -p 0.5 -0.5 0.5 -p 0.5 -0.5 -0.5 -p 0.5 0.5 -0.5 
    -p 0.5 -0.5 -0.5 -p -0.5 -0.5 -0.5 -p -0.5 0.5 -0.5 
    -p -0.5 -0.5 -0.5 -p -0.5 -0.5 0.5 -k 0 -k 1 -k 2 -k 3 
    -k 4 -k 5 -k 6 -k 7 -k 8 -k 9 -k 10 -k 11 -k 12 
    -k 13 -k 14 -k 15''',
        'cones': '''\
curve -d 1 -p 0 0.625442 0 -p 0.5 0 0.5 -p -0.5 0 0.5 
    -p 0 0.625442 0 -p -0.5 0 -0.5 -p 0.5 0 -0.5 -p 0 0.625442 0 
    -p 0.5 0 0.5 -p 0.5 0 -0.5 -p 0 -0.625442 0 -p 0.5 0 0.5 
    -p 0 -0.625442 0 -p -0.5 0 0.5 -p -0.5 0 -0.5 -p 0 -0.625442 0 
    -p 0.5 0 -0.5 -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7 -k 8 
    -k 9 -k 10 -k 11 -k 12 -k 13 -k 14 -k 15''',
        'circle': '''\
circle -c 0 0 0 -nr 0 1 0 -sw 360 -r 1 -d 3 
    -ut 0 -tol 0.01 -s 8 -ch 0''',
        'ball': '''\
curve -d 1 -p 0 1 0 -p 0 0.866025 0.5 -p 0 0.5 0.866025 
    -p 0 0 1 -p 0 -0.5 0.866025 -p 0 -0.866025 0.5 -p 0 -1 0 
    -p 0 -0.866025 -0.5 -p 0 -0.5 -0.866025 -p 0 0 -1 
    -p 0 0.5 -0.866025 -p 0 0.866025 -0.5 -p 0 1 0 
    -p -0.5 0.866025 0 -p -0.866025 0.5 0 -p -1 0 0 
    -p -0.866025 -0.5 0 -p -0.5 -0.866025 0 -p 0 -1 0 
    -p 0.5 -0.866025 0 -p 0.866025 -0.5 0 -p 1 0 0 
    -p 0.866025 0.5 0 -p 0.5 0.866025 0 -p 0 1 0 -p 0.5 0.866025 0 
    -p 0.866025 0.5 0 -p 1 0 0 -p 0.866025 0 -0.5 -p 0.5 0 -0.866025 
    -p 0 0 -1 -p -0.5 0 -0.866025 -p -0.866025 0 -0.5 -p -1 0 0 
    -p -0.866025 0 0.5 -p -0.5 0 0.866025 -p 0 0 1 -p 0.5 0 0.866025 
    -p 0.866025 0 0.5 -p 1 0 0 -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 
    -k 7 -k 8 -k 9 -k 10 -k 11 -k 12 -k 13 -k 14 -k 15 -k 16 -k 17 
    -k 18 -k 19 -k 20 -k 21 -k 22 -k 23 -k 24 -k 25 -k 26 -k 27 
    -k 28 -k 29 -k 30 -k 31 -k 32 -k 33 -k 34 -k 35 -k 36 -k 37 
    -k 38 -k 39''',
        'x': '''\
curve -d 1 -p -1 0 0 -p 0 0 0 -p 1 0 0 -p 0 0 0 
    -p 0 0 -1 -p 0 0 0 -p 0 0 1 -p 0 0 0 -p 0 1 0 -p 0 0 0 
    -p 0 -1 0 -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7 -k 8 -k 9 -k 10''',
        'locator': 'spaceLocator -p 0 0 0',
        'joint': 'select -cl; joint()',
        'triangle': '''\
curve -d 1 -p -0.866025 0 -0.75 -p 0.866025 0 -0.75 
    -p -5.96046e-008 0 0.75 -p -0.866025 0 -0.75 -k 0 -k 1 -k 2 -k 3''',
        'arrow': '''\
curve -d 1 -p -1.40243 0 0 -p -0.925056 0 0.346896 
    -p -0.925056 0 0.115632 -p -0.115632 0 0.115632 -p 
    -0.115632 0 0.925056 -p -0.346896 0 0.925056 
    -p 0 0 1.40243 -p 0.346896 0 0.925056 -p 0.115632 0 0.925056 
    -p 0.115632 0 0.115632 -p 0.925056 0 0.115632 
    -p 0.925056 0 0.346896 -p 1.40243 0 0 -p 0.925056 0 
    -0.346896 -p 0.925056 0 -0.115632 -p 0.115632 0 
    -0.115632 -p 0.115632 0 -0.925056 -p 0.346896 0 
    -0.925056 -p 0 0 -1.40243 -p -0.346896 0 -0.925056 
    -p -0.115632 0 -0.925056 -p -0.115632 0 -0.115632 
    -p -0.925056 0 -0.115632 -p -0.925056 0 -0.346896 
    -p -1.40243 0 0 -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 
    -k 7 -k 8 -k 9 -k 10 -k 11 -k 12 -k 13 -k 14 -k 15 
    -k 16 -k 17 -k 18 -k 19 -k 20 -k 21 -k 22 -k 23 -k 24''',
        'angle1': '''\
curve -d 1 -p 0 0 3.335615 -p -0.667123 0 2.001369 
    -p -2.001369 0 2.001369 
    -p -2.001369 0 0.667123 -p -3.335615 0 0 -p -2.001369 0 -0.667123 
    -p -2.001369 0 -2.001369 -p -0.667123 0 -2.001369 -p 0 0 -3.335615 
    -p 0.667123 0 -2.001369 -p 2.001369 0 -2.001369 
    -p 2.001369 0 -0.667123 
    -p 3.335615 0 0 -p 2.001369 0 0.667123 -p 2.001369 0 2.001369 
    -p 0.667123 0 2.001369 -p 0 0 3.335615 
    -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7 -k 8 
    -k 9 -k 10 -k 11 -k 12 -k 13 -k 14 -k 15 -k 16''',
        'angle2': '''\
curve -d 1 -p -0.361582 0 -2.61372 -p 0.351251 0 -2.61372 
    -p 0.885875 0 -0.903955 -p 2.61372 0 -0.361582 
    -p 2.61372 0 0.361582 -p 0.885875 0 0.903955 
    -p 0.351251 0 2.61372 -p -0.361582 0 2.61372 
    -p -0.896206 0 0.903955 -p -2.61372 0 0.361582 
    -p -2.61372 0 -0.361582 -p -0.896206 0 -0.903955 
    -p -0.361582 0 -2.61372 
    -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 -k 7 -k 8 -k 9 
    -k 10 -k 11 -k 12''',
        'angle3': '''\
curve -d 1 -p -0.999557 0 0.333186 -p -0.999557 0 -0.333186 
    -p -0.333186 0 -0.333186 -p -0.333186 0 -0.999557 
    -p 0.333186 0 -0.999557 -p 0.333186 0 -0.333186 
    -p 0.999557 0 -0.333186 -p 0.999557 0 0.333186 
    -p 0.333186 0 0.333186 -p 0.333186 0 0.999557 
    -p -0.333186 0 0.999557 -p -0.333186 0 0.333186 
    -p -0.999557 0 0.333186 
    -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 
    -k 7 -k 8 -k 9 -k 10 -k 11 -k 12''',
        'grp': 'group -em',
        'handles': '''\
curve -d 1 -p 1.5 0 0 -p 2 0.5 0 -p 2.5 0 0 -p 2 -0.5 0 
    -p 1.5 0 0 -p 0 0 0 -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 ;''',
        'hexagon': '''\
curve -d 1 -p -0.5 0 -0.866026 -p -1 0 -1.49012e-07 
    -p -0.5 0 0.866025 -p 0.5 0 0.866025 -p 1 0 0 
    -p 0.5 0 -0.866025 -p -0.5 0 -0.866026 
    -k 0 -k 1 -k 2 -k 3 -k 4 -k 5 -k 6 ;'''}
    # create
    ctrl = mel.eval(applyDict[style])
    if isinstance(ctrl, list):
        ctrl = ctrl[0]
    # rotate
    rotateDict = {
        'x': 'cmds.setAttr(ctrl+".r", 0, 0, 90)', 'z': 'cmds.setAttr(ctrl+".r", 90, 0, 0)'}
    if axial != 'y':
        exec(rotateDict[axial])
    # scale
    if scale != 1.0:
        cmds.setAttr(ctrl + '.s', scale, scale, scale)
    if axial != 'y' or scale != 1.0:
        cmds.makeIdentity(ctrl, apply=True, t=1, r=1, s=1, n=0, pn=1)
    # color
    if color and style != 'joint':
        thSetCtrlColorF([ctrl], color)
    # name
    if not name is None:
        if cmds.objExists(name):
            ctrl = cmds.rename(ctrl, name + '_#')
        else:
            ctrl = cmds.rename(ctrl, name)
    # 隱藏並鎖定屬性
    thLockHiddenAttrF([ctrl], lockHideAttr)
    return ctrl


def thObjectCurveF(objs, isRebuild=True, isDelObj=False, isReCoordinate=True):
    """依據物件創建 curve.
    :type objs: list
    :type isDelObj: bool
    :rtype: str
    """
    # 讀取物件座標
    xyz = []
    for obj in objs:
        xyz.append(cmds.xform(obj, q=True, ws=True, t=True))
    # 創建 curve
    cv = cmds.curve(d=1, p=xyz)
    # 重建曲線需求參數
    data = len(objs) - 1
    if isRebuild:
        # 是否 smooth curve
        cmds.rebuildCurve(
            cv, ch=False, rpo=True, rt=False, end=True, kr=False, kcp=False, kep=True, kt=False,
            s=data, d=3, tol=0.01)
        # 重新設定座標
        if isReCoordinate:
            for i, n in enumerate(objs):
                cmds.xform('{}.ep[{}]'.format(cv, i), ws=True, t=xyz[i])
    # 是否刪除物件
    if isDelObj:
        cmds.delete(objs)
    cmds.select(cv, r=True)
    return cv


def thLockHiddenAttrF(objs, trsv=(1, 1, 1, 1), lock=True):
    """鎖定並隱藏屬性.
    :type objs: list
    :type trsv: list
        [bool, bool, bool, bool]
    :type lock: bool
    """
    if sum(trsv):
        reverse = 0 if lock else 1
        attr = [['tx', 'ty', 'tz'], ['rx', 'ry', 'rz'], ['sx', 'sy', 'sz'], ['v']]
        for obj in objs:
            for i, n in enumerate(trsv):
                if not n:
                    continue
                for nn in attr[i]:
                    cmds.setAttr(f'{obj}.{nn}', lock=lock)
                    cmds.setAttr(f'{obj}.{nn}', keyable=reverse)


# ————————————————————————————————————————————————————————————————————————————————
# Class

class ThEditNormals:

    @staticmethod
    def hasLockedNormals(obj):
        # 取得所有 vertexFace
        vtxFaceList = cmds.ls(obj + ".vtxFace[*][*]", fl=True)
        if not vtxFaceList:
            return False
        #
        result = cmds.polyNormalPerVertex(vtxFaceList, q=True, fn=True)
        #
        return any(result)

    @staticmethod
    def unLockNormals(obj):
        isLockNm = __class__.hasLockedNormals(obj)
        if isLockNm:
            cmds.polyNormalPerVertex(obj, ufn=True)
            cmds.polySoftEdge(obj, a=180, ch=True)


class ThFreeParent:
    def __init__(self, father, objectList):
        """子物件不受父物件縮放影響"""
        self.father = father
        # 確保 objectList 永遠是 list 格式
        self.objectList = objectList if isinstance(objectList, list) else [objectList]
        #
        self.fpJoint = None
        # 使用 fullPath=True 避免同名物件衝突
        jointList = cmds.listRelatives(self.father, ad=False, type='joint', fullPath=True)
        #
        if jointList:
            for j in jointList:
                # 取得短名稱進行比對
                shortName = j.split('|')[-1]
                if '_FP_' in shortName:
                    self.fpJoint = j
                    break
            else:
                self.createJointF()
        else:
            self.createJointF()
        # 執行 parent 前過濾，避免重複 parent 導致警告
        currentChildren = cmds.listRelatives(self.fpJoint, children=True, fullPath=True) or []
        targetsToParent = [obj for obj in self.objectList if cmds.ls(obj, l=True)[0] not in currentChildren]
        #
        if targetsToParent:
            cmds.parent(targetsToParent, self.fpJoint)

    def createJointF(self):
        """創建用於抵消縮放的 joint"""
        # 紀錄原始選取狀態
        originalSelection = cmds.ls(sl=True)
        # 取得不帶路徑的名稱作為命名基礎
        baseName = self.father.split('|')[-1]
        cmds.select(cl=True)
        # 創建 Joint 並設定屬性
        self.fpJoint = cmds.joint(n=f'{baseName}_FP_joint#')
        # 複製位姿
        fatherMatrix = cmds.xform(self.father, q=True, ws=True, m=True)
        cmds.xform(self.fpJoint, ws=True, m=fatherMatrix)
        # 層級歸屬
        cmds.parent(self.fpJoint, self.father)
        # 凍結變換但保留位姿，pn=True 確保子層級不被影響
        cmds.makeIdentity(self.fpJoint, apply=True, t=True, r=True, s=True, n=False, pn=True)
        # 關鍵：連結 inverseScale 抵消縮放
        if not cmds.isConnected(f'{self.father}.scale', f'{self.fpJoint}.inverseScale'):
            cmds.connectAttr(f'{self.father}.scale', f'{self.fpJoint}.inverseScale', f=True)
        # 設置繪製樣式為 None (隱藏 Joint 骨頭外觀)
        cmds.setAttr(f'{self.fpJoint}.drawStyle', 2)
        # 恢復原始選取
        if originalSelection:
            cmds.select(originalSelection)


class ThMatrixSetPose:
    objList = []
    dataDict = {}

    @classmethod
    def getF(cls, objList, worldSpace=True):
        """
        儲存物件的 transform 矩陣
        :param objList: 要儲存的物件清單
        :param worldSpace: 是否使用世界空間（預設 True）
        """
        cls.objList = thSortByHierarchyF(objList)
        cls.dataDict = {}  # 清除舊資料

        for obj in cls.objList:
            if not cmds.objExists(obj):
                print(f"⚠️ 物件不存在，跳過: {obj}")
                continue
            try:
                matrix = cmds.xform(obj, q=True, m=True, ws=worldSpace)
                cls.dataDict[obj] = matrix
            except Exception as e:
                print(f"❌ 無法取得矩陣：{obj}，錯誤：{e}")

    @classmethod
    def setF(cls, worldSpace=True):
        """
        套用先前儲存的 transform 矩陣
        :param worldSpace: 是否使用世界空間（預設 True）
        """
        if not cls.dataDict:
            print("⚠️ 尚未儲存任何矩陣")
            return

        for obj, matrix in cls.dataDict.items():
            if not cmds.objExists(obj):
                print(f"⚠️ 物件不存在，跳過: {obj}")
                continue
            try:
                cmds.xform(obj, m=matrix, ws=worldSpace)
            except Exception as e:
                print(f"❌ 套用矩陣失敗：{obj}，錯誤：{e}")


class ThDeformEdit:
    @staticmethod
    def getFfdF(latticeTransform):
        """取得 FFD Deformer 節點"""
        latticeShape = cmds.listRelatives(latticeTransform, s=True)
        if not latticeShape:
            return None
        connections = cmds.listConnections(latticeShape[0], type='ffd')
        if connections:
            return connections[0]
        return None

    @staticmethod
    def connFfdGeoF(latticeTransformList, geometryList, mode='add'):
        """添加 Geometry 到 FFD"""
        for la in latticeTransformList:
            ffd = __class__.getFfdF(la)
            if not ffd:
                continue
            for g in geometryList:
                if mode == 'add':
                    cmds.deformer(ffd, e=True, g=g)
                else:
                    cmds.deformer(ffd, e=True, rm=True, g=g)

    @staticmethod
    def selConnFfdGeoF(selectList, mode='add'):
        selTypeList = thTypeF(selectList)
        meshLisst = [s for s, st in zip(selectList, selTypeList) if st == 'mesh']
        latticeList = [s for s, st in zip(selectList, selTypeList) if st == 'lattice']
        #
        __class__.connFfdGeoF(latticeList, meshLisst, mode)


class ThAttrTypeConverter:
    @staticmethod
    def convertAttributesF(objList, attrList, toType='int'):
        """
        將指定屬性轉換類型。支援 float <-> int 轉換。
        - objName: 物件名稱
        - attrList: 屬性名稱列表 (list of str)
        - toType: 'int' or 'float'
        """
        for obj in objList:
            for attr in attrList:
                ThAttrTypeConverter._convertSingleAttributeF(obj, attr, toType)

    @staticmethod
    def _convertSingleAttributeF(obj, attrName, toType):
        fullAttr = f"{obj}.{attrName}"
        #
        if not cmds.objExists(fullAttr):
            print(f"[錯誤] 屬性不存在: {fullAttr}")
            return
        #
        currentType = cmds.getAttr(fullAttr, type=True)
        if toType == 'int' and currentType not in ['float', 'double']:
            print(f"[跳過] {fullAttr} 不是 float/double，無需轉換為 int")
            return
        if toType == 'float' and currentType not in ['long', 'short', 'byte', 'int']:
            print(f"[跳過] {fullAttr} 不是整數型別，無需轉換為 float")
            return
        # 儲存值與限制
        try:
            currentVal = cmds.getAttr(fullAttr)
        except:
            currentVal = 0
        #
        minVal = maxVal = None
        if cmds.attributeQuery(attrName, node=obj, minExists=True):
            minVal = cmds.attributeQuery(attrName, node=obj, min=True)[0]
        if cmds.attributeQuery(attrName, node=obj, maxExists=True):
            maxVal = cmds.attributeQuery(attrName, node=obj, max=True)[0]
        # 儲存連接
        sourceConn = cmds.listConnections(fullAttr, s=True, d=False, p=True) or []
        destConn = cmds.listConnections(fullAttr, s=False, d=True, p=True) or []
        # 刪除原屬性
        try:
            cmds.deleteAttr(fullAttr)
        except Exception as e:
            print(f"[錯誤] 刪除屬性失敗: {e}")
            return
        # 設定目標類型
        if toType == 'int':
            newAttrType = 'long'
            newValue = int(currentVal)
        else:
            newAttrType = 'float'
            newValue = float(currentVal)
        # 建立新屬性
        addKwargs = {
            'longName': attrName,
            'attributeType': newAttrType,
            'keyable': True,
            'defaultValue': newValue
        }
        if minVal is not None:
            addKwargs['min'] = minVal
        if maxVal is not None:
            addKwargs['max'] = maxVal
        #
        try:
            cmds.addAttr(obj, **addKwargs)
            cmds.setAttr(fullAttr, newValue)
        except Exception as e:
            print(f"[錯誤] 建立新屬性失敗: {e}")
            return
        # 還原連接
        for src in sourceConn:
            try:
                cmds.connectAttr(src, fullAttr, force=True)
            except Exception as e:
                print(f"[警告] 無法從 {src} 連接到 {fullAttr}: {e}")
        #
        for dst in destConn:
            try:
                cmds.connectAttr(fullAttr, dst, force=True)
            except Exception as e:
                print(f"[警告] 無法從 {fullAttr} 連接到 {dst}: {e}")
        #
        print(f"[完成] 已將 {fullAttr} 轉為 {newAttrType}")


class ThVlSysSkinDrivenConstraint:
    def __init__(self, mesh, objList, conMode='scale'):
        self.mesh = mesh
        self.objList = objList
        self.conMode = conMode
        #
        self.skinCluster = self.getSkinClusterF(mesh)
        #
        if not self.skinCluster:
            raise RuntimeError(f"找不到 skinCluster，請確認 mesh 是否已綁定權重: {mesh}")
        #
        self.influenceJoints = cmds.skinCluster(self.skinCluster, q=True, inf=True)
        self.constraintData = {}

    def getSkinClusterF(self, mesh):
        """取得指定 mesh 的 skinCluster"""
        history = cmds.listHistory(mesh)
        skinClusters = cmds.ls(history, type='skinCluster')
        return skinClusters[0] if skinClusters else None

    def getVertexWeightsF(self, vertexIndex):
        """取得指定頂點的 skin weights 資訊"""
        weightDict = {}
        for joint in self.influenceJoints:
            weight = cmds.skinPercent(
                self.skinCluster,
                f'{self.mesh}.vtx[{vertexIndex}]',
                transform=joint,
                q=True
            )
            if weight > 0.0:
                weightDict[joint] = weight
        return weightDict

    def applyConstraintsF(self):
        """建立 constraint 並使用 expression 控制其權重"""
        vertexIdList = [(i * 3) + 2 for i in range(len(self.objList))]
        #
        for vertexId, obj in zip(vertexIdList, self.objList):
            weightData = self.getVertexWeightsF(vertexId)
            if not weightData:
                continue
            # 建立 parentConstraint
            jointList = list(weightData.keys())
            constraintDrivers = jointList + [obj]
            if self.conMode == 'scale':
                constraintNode = cmds.scaleConstraint(constraintDrivers, mo=True)[0]
            elif self.conMode == 'parent':
                constraintNode = cmds.parentConstraint(constraintDrivers, mo=True)[0]
            elif self.conMode == 'point':
                constraintNode = cmds.pointConstraint(constraintDrivers, mo=True)[0]
            elif self.conMode == 'rotate':
                constraintNode = cmds.orientConstraint(constraintDrivers, mo=True)[0]
            #
            self.constraintData[constraintNode] = jointList
            # 建立 expression 控制 constraint 權重
            expressionStr = f"// 自動生成權重表達式 for {constraintNode}\n"
            sumWeight = 0
            for i, joint in enumerate(jointList[:-1]):
                attr = f'{constraintNode}.{joint}W{i}'
                weight = round(weightData[joint], 3)
                expressionStr += f'{attr} = {weight};\n'
                sumWeight += weight
            else:
                attr = f'{constraintNode}.{jointList[-1]}W{i + 1}'
                expressionStr += f'{attr} = {1 - sumWeight};\n'
            # 建立 Maya expression
            cmds.expression(
                name=f'exp_{obj}_{vertexId}#',
                s=expressionStr
            )


class ThSetDeltaMushWeight:

    def setWeightF(self):
        """依據軟選擇設定 DeltaMush 權重"""
        sels = cmds.ls(sl=True)
        if not sels:
            return
        # 獲取 deltaMush 列表
        selMdl = sels[0].split('.')[0]
        historyNodes = cmds.listHistory(selMdl) or []
        deltaMushList = [x for x in historyNodes if cmds.nodeType(x) == "deltaMush"]
        if not deltaMushList:
            return
        # 獲取軟選擇權重
        softIdList, softWeightList = thGetSoftSelectWeightDataF()
        softWeightList = [1 - x for x in softWeightList]
        # 設定權重
        for dm in deltaMushList:
            for id, w in zip(softIdList, softWeightList):
                attr = f"{dm}.weightList[0].weights[{id}]"
                cmds.setAttr(attr, w)
        #
        cmds.select(selMdl, r=True)

    def backF(self):
        sels = cmds.ls(sl=True)
        if not sels:
            return
        #
        for s in sels:
            historyNodes = cmds.listHistory(sels) or []
            deltaMushList = [x for x in historyNodes if cmds.nodeType(x) == "deltaMush"]
            # 獲取 poly 頂點數量
            vertexCount = cmds.polyEvaluate(s, vertex=True)
            # 設定權重
            for dm in deltaMushList:
                for i in range(vertexCount):
                    attr = f"{dm}.weightList[0].weights[{i}]"
                    cmds.setAttr(attr, 1)


class ThGetObjLayoutVis:
    def __init__(self, groupNameList):
        """
        初始化類別，可接受單一 group 或 group 名稱列表
        :param groupNameList: str 或 list，群組名稱或群組名稱列表
        """
        self.groupNameList = groupNameList
        self.visibleModels = []
        self.rootJoints = set()

    def getAllParentsF(self, nodeName):
        """回傳指定物件所有父層級 (由最近到最上層)"""
        parentsList = []
        #
        current = nodeName
        while True:
            parent = cmds.listRelatives(current, fullPath=True, parent=True)
            if not parent:
                break
            #
            parentNode = parent[0]
            parentsList.append(parentNode)
            current = parentNode
        #
        return parentsList

    def getRangeTimeeVisModeListF(self, range_=None):
        # 判斷時間
        if range_ is None:
            staet = int(cmds.playbackOptions(q=True, min=True))
            end = int(cmds.playbackOptions(q=True, max=True))
            range_ = [staet, end]
        rangeLen = abs(range_[1] - range_[0])
        # 獲取物件與父物件
        meshDict = {}
        meshList = self.getActiveMeshTransformsF(self.groupNameList)
        for _m in meshList:
            meshDict[_m] = self.getAllParentsF(_m)
        # 循環時間判斷物件是否顯示
        doMeshSet = set()
        for _i in range(rangeLen + 1):
            cmds.currentTime(range_[0] + _i)
            for _m, _fs in meshDict.items():
                isVis = all([cmds.getAttr(f'{x}.v') for x in _fs] + [cmds.getAttr(f'{_m}.v')])
                if isVis:
                    doMeshSet.add(_m)
        return list(doMeshSet)

    def getVisibleModelsAndRootJointsF(self):
        """
        執行主邏輯，回傳可見模型與根骨骼列表
        :return: [模型列表, 根骨骼列表]
        """
        for group in self.groupNameList:
            allDescendants = cmds.listRelatives(group, allDescendents=True, fullPath=True) or []
            allTransforms = [node for node in allDescendants if cmds.nodeType(node) == "transform"]
            #
            for transform in allTransforms:
                # 檢查是否顯示於場景中
                if not cmds.getAttr(transform + ".visibility"):
                    continue
                if not self.isVisibleInHierarchyF(transform):
                    continue
                # 檢查是否為可渲染模型
                shapes = cmds.listRelatives(transform, shapes=True, fullPath=True) or []
                if not shapes:
                    continue
                #
                validShape = any(cmds.nodeType(shape) in ["mesh", "nurbsSurface"] for shape in shapes)
                if not validShape:
                    continue
                #
                self.visibleModels.append(transform)
                # 檢查 skinCluster 並找出骨骼
                for shape in shapes:
                    historyNodes = cmds.listHistory(shape) or []
                    skinClusters = [node for node in historyNodes if cmds.nodeType(node) == "skinCluster"]
                    for skinCluster in skinClusters:
                        joints = cmds.skinCluster(skinCluster, query=True, influence=True) or []
                        for joint in joints:
                            parent = cmds.listRelatives(joint, parent=True, fullPath=True)
                            if not parent or cmds.nodeType(parent[0]) != "joint":
                                self.rootJoints.add(joint)
        #
        return [cmds.ls(self.visibleModels), list(self.rootJoints)]

    def isVisibleInHierarchyF(self, nodeName):
        """
        檢查節點與其所有父層是否皆為可見
        :param nodeName: str, 要檢查的節點名稱
        :return: bool
        """
        current = nodeName
        while current:
            if not cmds.getAttr(current + ".visibility"):
                return False
            current = cmds.listRelatives(current, parent=True, fullPath=True)
            current = current[0] if current else None
        return True

    def getActiveMeshTransformsF(self, rootNodeList=None):
        """獲取層級下所以有顯示的模型"""
        rootNodeList = rootNodeList or self.groupNameList
        # 檢查輸入是否為列表，如果不是則轉換為列表以方便統一處理
        if not isinstance(rootNodeList, list):
            rootNodeList = [rootNodeList]
        #
        activeTransforms = []
        #
        for rootNode in rootNodeList:
            # 獲取該節點層級下所有的 mesh 節點
            allMeshShapes = cmds.listRelatives(rootNode, allDescendents=True, type="mesh", fullPath=True)
            #
            if not allMeshShapes:
                continue
            #
            for shape in allMeshShapes:
                # 檢查 intermediateObject 屬性是否為 0 (非中繼物件)
                isIntermediate = cmds.getAttr(shape + ".intermediateObject")
                #
                if not isIntermediate:
                    # 獲取該 shape 的父位階 (Transform 節點)
                    parentTransform = cmds.listRelatives(shape, parent=True, fullPath=True)
                    #
                    if parentTransform:
                        activeTransforms.append(parentTransform[0])
        # 使用 set 移除重複項並回傳列表
        return list(set(activeTransforms))


class ThSnapVerticesToNearest:
    targetPositions = None
    step_ = False

    @classmethod
    def stepSnapVerticesToNearestF(cls):
        if cls.step_ == False:
            cls.getSelectedVertexPositionsF()
            cls.step_ = True
            print('step1: Get selected vertex positions!')
        else:
            cls.snapVerticesToNearestF()
            cls.step_ = False
            print('step2: Snap vertices to nearest!')

    @classmethod
    def getSelectedVertexPositionsF(cls):
        # 將當前選擇的物件轉換為頂點選擇
        cmds.select(cmds.polyListComponentConversion(tv=True))  # 將當前選擇轉換為頂點
        # 獲取當前選擇的頂點物件
        sel = om2.MGlobal.getActiveSelectionList()
        iterSel = om2.MItSelectionList(sel, om2.MFn.kMeshVertComponent)  # 遍歷頂點選擇
        vertexPositions = []
        while not iterSel.isDone():
            # 取得 DAG 路徑與頂點的 component
            dagPath, component = iterSel.getComponent()
            # 取得 MFnMesh 物件
            vertexIter = om2.MItMeshVertex(dagPath, component)
            while not vertexIter.isDone():
                # 獲取頂點座標
                vertexPosition = vertexIter.position(om2.MSpace.kWorld)  # 世界座標系統下的頂點座標
                vertexCoord = [vertexPosition.x, vertexPosition.y, vertexPosition.z]
                # 保存頂點座標
                vertexPositions.append(vertexCoord)
                vertexIter.next()
            iterSel.next()
        cls.targetPositions = vertexPositions
        return vertexPositions

    @classmethod
    def snapVerticesToNearestF(cls):
        if cls.targetPositions is None:
            return
        # 將當前選擇的物件轉換為頂點選擇
        cmds.select(cmds.polyListComponentConversion(tv=True))  # 將當前選擇轉換為頂點
        # 獲取當前選擇的頂點物件
        sel = om2.MGlobal.getActiveSelectionList()
        iterSel = om2.MItSelectionList(sel, om2.MFn.kMeshVertComponent)  # 遍歷頂點選擇
        while not iterSel.isDone():
            # 取得 DAG 路徑與頂點的 component
            dagPath, component = iterSel.getComponent()
            # 取得 MFnMesh 物件
            meshFn = om2.MFnMesh(dagPath)
            # 迭代每個選中的頂點
            vertexIter = om2.MItMeshVertex(dagPath, component)
            while not vertexIter.isDone():
                # 獲取當前頂點的世界座標
                vertexPosition = vertexIter.position(om2.MSpace.kWorld)
                vertexCoord = [vertexPosition.x, vertexPosition.y, vertexPosition.z]
                # 計算與每個目標座標的距離，並找到最近的目標座標
                closestPosition = None
                minDistance = float('inf')
                for target_pos in cls.targetPositions:
                    dist = math.sqrt(
                        (vertexCoord[0] - target_pos[0]) ** 2 +
                        (vertexCoord[1] - target_pos[1]) ** 2 +
                        (vertexCoord[2] - target_pos[2]) ** 2)
                    if dist < minDistance:
                        minDistance = dist
                        closestPosition = target_pos
                # 如果找到了最近的座標，將頂點移動到該位置
                if closestPosition:
                    meshFn.setPoint(vertexIter.index(), om2.MPoint(closestPosition), om2.MSpace.kWorld)
                vertexIter.next()
            iterSel.next()


class ThCopyPointNormal:
    vertexInfo = None
    _step = False

    @classmethod
    def copySelectedVertexInfoF(cls):
        if cls._step == False:
            cls.getSelectedVertexInfoF()
            cls._step = True
            print('step1: Get selected vertex info!')
        else:
            cls.setSelectedVertexNormalsF()
            cls._step = False
            print('step2: Set selected vertex normals!')

    @classmethod
    def getSelectedVertexInfoF(cls):
        # 先將當前選擇的物件轉換為頂點選擇
        cmds.select(cmds.polyListComponentConversion(tv=True))  # 將當前選擇轉換為頂點
        # 獲取當前頂點選擇的物件
        sel = om2.MGlobal.getActiveSelectionList()
        iterSel = om2.MItSelectionList(sel, om2.MFn.kMeshVertComponent)  # 遍歷頂點選擇
        vertexInfo = []
        while not iterSel.isDone():
            # 取得 DAG 路徑與頂點的 component
            dagPath, component = iterSel.getComponent()
            # 取得 MFnMesh 物件
            meshFn = om2.MFnMesh(dagPath)
            # 迭代每個頂點
            vertexIter = om2.MItMeshVertex(dagPath, component)
            while not vertexIter.isDone():
                # 獲取頂點座標
                vertexPosition = vertexIter.position(om2.MSpace.kWorld)  # 世界座標系統下的頂點座標
                vertexCoord = [vertexPosition.x, vertexPosition.y, vertexPosition.z]
                # 獲取頂點法線
                vertexNormal = vertexIter.getNormal(om2.MSpace.kWorld)  # 世界座標系統下的法線
                normalCoord = [vertexNormal.x, vertexNormal.y, vertexNormal.z]
                # 添加頂點的座標與法線到結果列表中
                vertexInfo.append([vertexCoord, normalCoord])
                vertexIter.next()
            iterSel.next()
        cls.vertexInfo = vertexInfo
        return vertexInfo

    @classmethod
    def setSelectedVertexNormalsF(cls, round_=3):
        # 先將當前選擇的物件轉換為頂點選擇
        cmds.select(cmds.polyListComponentConversion(tv=True))  # 將當前選擇轉換為頂點
        # 獲取當前選擇的頂點物件
        sel = om2.MGlobal.getActiveSelectionList()
        iterSel = om2.MItSelectionList(sel, om2.MFn.kMeshVertComponent)  # 遍歷頂點選擇
        while not iterSel.isDone():
            # 取得 DAG 路徑與頂點的 component
            dagPath, component = iterSel.getComponent()
            # 取得 MFnMesh 物件
            meshFn = om2.MFnMesh(dagPath)
            # 保存需要更新的頂點索引與法線數據
            vertexIndices = []
            vertexNormals = []
            # 遍歷選中的頂點
            vertexIter = om2.MItMeshVertex(dagPath, component)
            while not vertexIter.isDone():
                # 獲取當前頂點的世界座標
                vertexPosition = vertexIter.position(om2.MSpace.kWorld)
                vertexCoord = [vertexPosition.x, vertexPosition.y, vertexPosition.z]
                # 在資料中尋找匹配的座標
                for coord, normal in cls.vertexInfo:
                    if (round(vertexCoord[0], round_) == round(coord[0], round_) and
                            round(vertexCoord[1], round_) == round(coord[1], round_) and
                            round(vertexCoord[2], round_) == round(coord[2], round_)):
                        # 如果找到匹配的座標，則準備更新該頂點的法線
                        normalVector = om2.MVector(normal)
                        vertexIndices.append(vertexIter.index())
                        vertexNormals.append(normalVector)
                        break  # 找到匹配後，停止對該頂點的進一步比較
                vertexIter.next()
            # 使用 MFnMesh 設置頂點法線
            if vertexIndices:
                meshFn.setVertexNormals(vertexNormals, vertexIndices, om2.MSpace.kWorld)
            iterSel.next()

    def copyMeshVertexInfoF(self):
        selectList = cmds.ls(selection=True, dag=True, type='mesh')  # 獲取當前選中的 mesh
        if not selectList:
            return
        self.getMeshVertexInfoF([selectList[-1]])
        self.setMeshVertexNormalsF(selectList[:-1])

    def getMeshVertexInfoF(self, meshList=None):
        meshList = meshList if meshList else cmds.ls(selection=True, dag=True, type='mesh')  # 獲取當前選中的 mesh
        if not meshList:
            raise ValueError("No mesh selected!")
        vertexInfo = []
        for _mesh in meshList:
            # 獲取選中的物件的 MObject
            selectionList = om2.MSelectionList()
            selectionList.add(_mesh)
            dagPath = selectionList.getDagPath(0)
            # 取得 MFnMesh 物件
            meshFn = om2.MFnMesh(dagPath)
            # 獲取頂點位置與法線
            for i in range(meshFn.numVertices):
                # 取得頂點座標
                vertexPosition = meshFn.getPoint(i, om2.MSpace.kWorld)  # 世界座標系統下的頂點座標
                vertexCoord = [vertexPosition.x, vertexPosition.y, vertexPosition.z]
                # 取得頂點法線
                vertexNormal = meshFn.getVertexNormal(i, om2.MSpace.kWorld)  # 世界座標系統下的法線
                normalCoord = [vertexNormal.x, vertexNormal.y, vertexNormal.z]
                # 將座標和法線資訊加入列表
                vertexInfo.append([vertexCoord, normalCoord])
        self.vertexInfo = vertexInfo
        return vertexInfo

    def setMeshVertexNormalsF(self, meshList=None, vertexData=None, round_=3):
        meshList = meshList if meshList else cmds.ls(selection=True, dag=True, type='mesh')  # 獲取當前選中的 mesh
        vertexData = vertexData if vertexData else self.vertexInfo
        # 確認模型存在
        for _mesh in meshList:
            if not cmds.objExists(_mesh):
                raise ValueError(f"Mesh {_mesh} does not exist.")
            # 獲取選中的 mesh 的 MObject
            selectionList = om2.MSelectionList()
            selectionList.add(_mesh)
            dagPath = selectionList.getDagPath(0)
            # 取得 MFnMesh 物件
            meshFn = om2.MFnMesh(dagPath)
            # 獲取 mesh 的所有頂點座標
            allVertexPositions = meshFn.getPoints(om2.MSpace.kWorld)
            # 需要設置的頂點索引與對應的法線列表
            vertexIndices = []
            vertexNormals = []
            # 比對每個頂點的座標
            for i, vertexPosition in enumerate(allVertexPositions):
                for coord, normal in vertexData:
                    # 如果座標匹配
                    if (round(vertexPosition.x, round_) == round(coord[0], round_) and
                            round(vertexPosition.y, round_) == round(coord[1], round_) and
                            round(vertexPosition.z, round_) == round(coord[2], round_)):
                        # 記錄頂點索引與對應的法線
                        vertexIndices.append(i)
                        vertexNormals.append(om2.MVector(normal))
            # 如果找到匹配的頂點，設置法線
            if vertexIndices:
                # 設置頂點法線
                meshFn.setVertexNormals(vertexNormals, vertexIndices, om2.MSpace.kWorld)


class ThSetTestPoseAnim:
    def __init__(self, objList, attrDataList=None, sleep=10):
        attrDataList = attrDataList if attrDataList else [['rx', 90], ['ry', 90], ['rz', 90]]
        frame = cmds.currentTime(q=True)
        for obj in objList:
            for attrData in attrDataList:
                cmds.setKeyframe(
                    obj, time=frame, at=attrData[0], value=0, itt='linear', ott='linear')
                frame += sleep
                cmds.setKeyframe(
                    obj, time=frame, at=attrData[0], value=attrData[1], itt='linear', ott='linear')
                frame += sleep
                cmds.setKeyframe(
                    obj, time=frame, at=attrData[0], value=0, itt='linear', ott='linear')
                frame += sleep
                cmds.setKeyframe(
                    obj, time=frame, at=attrData[0], value=attrData[1] * -1, itt='linear',
                    ott='linear')
                frame += sleep
                cmds.setKeyframe(
                    obj, time=frame, at=attrData[0], value=0, itt='linear', ott='linear')


class ThCreateInBetweenAttr:
    """創建 in between 屬性"""

    def __init__(self, list_=None, attrList=None):
        self.list_ = list_ if list_ else cmds.ls(sl=True)
        self.attrList = attrList if attrList else thGetMainChannelBoxF()

    def softF(self):
        if not self.list_ or not self.attrList:
            return
        ex = ''
        for n in self.list_:
            for attr in self.attrList:
                addAttr = '{}_inb'.format(attr)
                addOffsetAttr1 = '{}_inb_offset1'.format(attr)
                addOffsetAttr2 = '{}_inb_offset2'.format(attr)
                floatValue1 = '{}_inb_floatValue1'.format(attr)
                floatValue2 = '{}_inb_floatValue2'.format(attr)
                cmds.addAttr(n, ln=addAttr, k=True, at='double', dv=0)
                cmds.addAttr(n, ln=addOffsetAttr1, k=True, at='double', min=0, max=10, dv=0)
                cmds.addAttr(n, ln=addOffsetAttr2, k=True, at='double', min=0, max=10, dv=0)
                cmds.addAttr(n, ln=floatValue1, k=True, at='double', min=0, max=1, dv=0)
                cmds.addAttr(n, ln=floatValue2, k=True, at='double', min=0, max=1, dv=0)
                #
                dsl = ThDistanceSoftLocator(
                    objs=[n], name='{}_{}'.format(n, attr), modeSoft='pipe')
                #
                ex += '{soft}.follow = {n}.{attr} * 10;\n'.format(
                    soft=dsl.softNode[0][1], n=n, attr=attr)
                #
                cmds.connectAttr(
                    '{}.{}'.format(n, addOffsetAttr1), '{}.offset1'.format(dsl.softNode[0][1]))
                cmds.connectAttr(
                    '{}.{}'.format(n, addOffsetAttr2), '{}.offset2'.format(dsl.softNode[0][1]))
                cmds.connectAttr(
                    '{}.{}'.format(n, floatValue1), '{}.floatValue1'.format(dsl.softNode[0][1]))
                cmds.connectAttr(
                    '{}.{}'.format(n, floatValue2), '{}.floatValue2'.format(dsl.softNode[0][1]))
                cmds.connectAttr('{}.ty'.format(dsl.locatorList[0]), '{}.{}'.format(n, addAttr))
        cmds.expression(n='InBetweenAttr_EX#', s=ex)
        cmds.select(self.list_, r=True)

    def exF(self):
        if not self.list_ or not self.attrList:
            return
        ex = ''
        exf = '{0}.{1} = clamp(0, 1, sin((({0}.{2} * {0}.{3}) + (1 - {0}.{3}) / 2) * 3.14159));\n'
        for n in self.list_:
            for attr in self.attrList:
                addAttr = '{}_inb'.format(attr)
                addOffsetAttr = '{}_inb_offset'.format(attr)
                cmds.addAttr(n, ln=addAttr, k=True, at='double', dv=0)
                cmds.addAttr(n, ln=addOffsetAttr, k=True, at='double', min=1, dv=1)
                ex += exf.format(n, addAttr, attr, addOffsetAttr)
        cmds.expression(n='InBetweenAttr_EX#', s=ex)
        cmds.select(self.list_, r=True)


class ThDefToBlendShape:
    """把 nonLinear / cluster 變形器轉換成 blendShape 控制（前置未蒙皮的複製品）

    流程（每個模型）：
    1. 複製兩個不帶歷史的模型：<名稱>_nonLinear_<版號> / <名稱>_cluster_<版號>
    2. nonLinear 鏈改接到 nonLinear 複製品、cluster 鏈改接到 cluster 複製品
    3. 原模型脫離這兩條鏈（保留 tweak 與 skinCluster）
    4. 以這兩個複製品為 target 建立 blendShape（預設權重 1、envelope 1）
    5. blendShape 排序到 skinCluster 之前

    參數：
        meshList：要處理的模型，預設取目前選取
        ifNonLinear / ifCluster：是否轉換該類變形器
        ifWeightOn：是否把 target 權重設為 1（預設開啟）
        ifReorderBeforeSkin：是否把 blendShape 排到 skinCluster 之前
        ifHideTarget：是否隱藏兩個複製品（target 為未蒙皮形狀，通常建議隱藏）
        bsSuffix：blendShape 節點名稱後綴
        nameRuleF：自訂命名函式，簽名為 nameRuleF(mesh) -> (nonLinear 名稱, cluster 名稱)
        tol：驗證用的頂點位移容許值
    """

    def __init__(
            self, meshList=None, ifNonLinear=True, ifCluster=True, ifWeightOn=True,
            ifReorderBeforeSkin=True, ifHideTarget=False, bsSuffix='_blendShape',
            nameRuleF=None, tol=0.001):
        self.meshList = meshList if meshList else (cmds.ls(sl=True, long=True) or [])
        self.ifNonLinear = ifNonLinear
        self.ifCluster = ifCluster
        self.ifWeightOn = ifWeightOn
        self.ifReorderBeforeSkin = ifReorderBeforeSkin
        self.ifHideTarget = ifHideTarget
        self.bsSuffix = bsSuffix
        self.nameRuleF = nameRuleF if nameRuleF else self._nameRuleF
        self.tol = tol
        #
        self.resultList = []

    # ————————————————————————————————————————————————————————————————————————————

    @thDoUndoF
    def applyF(self):
        """執行轉換，回傳每個模型的結果 dict 列表"""
        self.resultList = []
        for mesh in self.meshList:
            self.resultList.append(self._convertF(mesh))
        self._reportF()
        return self.resultList

    # ————————————————————————————————————————————————————————————————————————————
    # 內部工具

    def _nameRuleF(self, mesh):
        """命名規則：<基底>_nonLinear_<版號> / <基底>_cluster_<版號>，不符版號格式時接在名稱後"""
        name = mesh.split('|')[-1]
        match = re.match(r'^(.*)_(vl\d+)$', name)
        if match:
            return ('{}_nonLinear_{}'.format(match.group(1), match.group(2)),
                    '{}_cluster_{}'.format(match.group(1), match.group(2)))
        return '{}_nonLinear'.format(name), '{}_cluster'.format(name)

    def _shapeF(self, mesh):
        """取得非 intermediate 的 mesh shape"""
        for shape in (cmds.listRelatives(mesh, c=True, f=True, type='shape') or []):
            if cmds.nodeType(shape) == 'mesh' and not cmds.getAttr(
                    shape + '.intermediateObject'):
                return shape
        return None

    def _histF(self, shape):
        """取得模型的變形鏈"""
        return cmds.listHistory(shape, pruneDagObjects=True, interestLevel=1) or []

    def _posListF(self, shape):
        """取得世界座標頂點位置"""
        return thGetVtxDataF(shape, space='world')

    def _maxDeltaF(self, posListA, posListB):
        """比較兩組頂點位置的最大位移"""
        if not posListA or not posListB or len(posListA) != len(posListB):
            return None
        maxDelta = 0.0
        for a, b in zip(posListA, posListB):
            delta = math.sqrt(sum((b[i] - a[i]) ** 2 for i in range(3)))
            if delta > maxDelta:
                maxDelta = delta
        return round(maxDelta, 8)

    def _dupF(self, mesh, name):
        """複製模型（不帶變形器歷史）"""
        try:
            return cmds.duplicate(
                mesh, name=name, upstreamNodes=False, inputConnections=False)[0]
        except TypeError:
            return cmds.duplicate(mesh, name=name, inputConnections=False)[0]

    def _rewireF(self, src, dst, rewiredList):
        """重新接線並記錄原始來源，供失敗回滾"""
        oldList = cmds.listConnections(dst, s=True, d=False, plugs=True) or []
        cmds.connectAttr(src, dst, force=True)
        rewiredList.append((dst, oldList))
        return oldList

    def _baseSrcF(self, clusterList, waveList):
        """推算 base 幾何來源：cluster 鏈最上游的輸入，其次 nonLinear 鏈最上游"""
        nodeList = []
        if clusterList:
            nodeList.append(clusterList[-1])
        if waveList:
            nodeList.append(waveList[-1])
        for node in nodeList:
            srcList = cmds.listConnections(
                node + '.input[0].inputGeometry', s=True, d=False, plugs=True)
            if srcList:
                return srcList[0]
        return None

    def _targetsF(self, mesh, clusterList, waveList, baseSrc, result,
                  createdList, rewiredList):
        """建立兩個複製品，並把 nonLinear / cluster 鏈接到對應複製品

        createdList / rewiredList 由呼叫端傳入，失敗時才能完整回滾
        回傳：targetList
        """
        targetList = []
        nlName, clName = self.nameRuleF(mesh)
        #
        if waveList:
            if cmds.objExists(nlName):
                raise RuntimeError('{} 已存在'.format(nlName))
            nlDup = self._dupF(mesh, nlName)
            createdList.append(nlDup)
            targetList.append(nlDup)
            nlShape = self._shapeF(nlDup)
            # nonLinear 鏈改吃 base，末端輸出餵複製品
            self._rewireF(baseSrc, waveList[-1] + '.input[0].inputGeometry',
                          rewiredList)
            self._rewireF(waveList[0] + '.outputGeometry[0]',
                          nlShape + '.inMesh', rewiredList)
            result['nlDup'] = nlDup
        #
        if clusterList:
            if cmds.objExists(clName):
                raise RuntimeError('{} 已存在'.format(clName))
            clDup = self._dupF(mesh, clName)
            createdList.append(clDup)
            targetList.append(clDup)
            clShape = self._shapeF(clDup)
            # cluster 鏈末端輸出餵複製品（cluster 鏈本身仍吃 base）
            self._rewireF(clusterList[0] + '.outputGeometry[0]',
                          clShape + '.inMesh', rewiredList)
            result['clDup'] = clDup
        #
        return targetList

    def _rebuildF(self, shape, baseSrc, tweak, skin, rewiredList):
        """原模型脫離 nonLinear / cluster 鏈：base -> tweak -> skin"""
        if tweak:
            self._rewireF(baseSrc, tweak + '.input[0].inputGeometry', rewiredList)
        if skin:
            self._rewireF((tweak + '.outputGeometry[0]') if tweak else baseSrc,
                          skin + '.input[0].inputGeometry', rewiredList)
        if not tweak and not skin:
            self._rewireF(baseSrc, shape + '.inMesh', rewiredList)

    def _blendShapeF(self, mesh, shape, targetList, skin, result, createdList, posList):
        """建立 blendShape、設定權重、排序到 skinCluster 之前並驗證"""
        bsName = mesh.split('|')[-1] + self.bsSuffix
        bs = cmds.blendShape(*(targetList + [mesh]), name=bsName)[0]
        createdList.insert(0, bs)
        result['blendShape'] = bs
        # 權重
        weightDict = {}
        aliasList = cmds.aliasAttr(bs, q=True) or []
        for i in range(0, len(aliasList) - 1, 2):
            alias, attr = aliasList[i], aliasList[i + 1]
            if not str(attr).startswith('weight['):
                continue
            if self.ifWeightOn:
                cmds.setAttr('{}.{}'.format(bs, alias), 1.0)
            weightDict[alias] = cmds.getAttr('{}.{}'.format(bs, alias))
        if self.ifWeightOn:
            if not weightDict:  # alias 取不到時直接設 weight[i]
                for i in range(len(targetList)):
                    plug = '{}.weight[{}]'.format(bs, i)
                    cmds.setAttr(plug, 1.0)
                    weightDict['weight[{}]'.format(i)] = cmds.getAttr(plug)
            cmds.setAttr(bs + '.envelope', 1.0)
        result['weights'] = weightDict
        result['envelope'] = cmds.getAttr(bs + '.envelope')
        # 排序：blendShape 到 skinCluster 之前
        if skin and self.ifReorderBeforeSkin:
            cmds.reorderDeformers(skin, bs, mesh)
        # 隱藏複製品（其為未蒙皮形狀）
        if self.ifHideTarget:
            for node in targetList:
                cmds.setAttr(node + '.visibility', 0)
        # 驗證
        afterList = self._histF(shape)
        typeList = [cmds.nodeType(n) for n in afterList]
        idxDict = {n: i for i, n in enumerate(afterList)}
        result['chainAfter'] = afterList
        result['bsBeforeSkin'] = (
            idxDict.get(bs, -1) > idxDict.get(skin, 1 << 30)) if skin else None
        result['maxVtxDelta'] = self._maxDeltaF(posList, self._posListF(shape))
        #
        delta = result['maxVtxDelta']
        isClean = 'cluster' not in typeList and 'nonLinear' not in typeList
        isOrder = result['bsBeforeSkin'] in (True, None)
        isShape = delta is not None and delta <= self.tol
        result['status'] = 'done' if (isClean and isOrder and isShape) else 'check'
        return result

    def _rollbackF(self, createdList, rewiredList):
        """失敗回滾：刪除新建節點，並還原接線"""
        for node in createdList:
            if cmds.objExists(node):
                cmds.delete(node)
        for dst, oldList in reversed(rewiredList):
            for node in (cmds.listConnections(dst, s=True, d=False, plugs=True) or []):
                cmds.disconnectAttr(node, dst)
            for node in oldList:
                cmds.connectAttr(node, dst, force=True)

    def _convertF(self, mesh):
        """單一模型轉換；失敗只回滾此模型"""
        mesh = mesh.split('.')[0]
        result = {'mesh': mesh, 'status': 'skip', 'reason': None, 'error': None,
                  'maxVtxDelta': None, 'bsBeforeSkin': None, 'targetList': [],
                  'createdList': [], 'rewiredList': []}
        shape = self._shapeF(mesh)
        if not shape:
            result['reason'] = '非 mesh 模型'
            return result
        #
        hisList = self._histF(shape)
        clusterList = [n for n in hisList if cmds.nodeType(n) == 'cluster']
        waveList = [n for n in hisList if cmds.nodeType(n) == 'nonLinear']
        tweakList = [n for n in hisList if cmds.nodeType(n) == 'tweak']
        skinList = [n for n in hisList if cmds.nodeType(n) == 'skinCluster']
        tweak = tweakList[0] if tweakList else None
        skin = skinList[0] if skinList else None
        result.update(clusterCount=len(clusterList), nonLinearCount=len(waveList),
                      tweak=tweak, skin=skin, chainBefore=hisList)
        #
        useCluster = bool(self.ifCluster and clusterList)
        useWave = bool(self.ifNonLinear and waveList)
        if not useCluster and not useWave:
            result['reason'] = '沒有可轉換的 nonLinear / cluster'
            return result
        #
        nlName, clName = self.nameRuleF(mesh)
        if useWave and cmds.objExists(nlName):
            result['reason'] = '{} 已存在'.format(nlName)
            return result
        if useCluster and cmds.objExists(clName):
            result['reason'] = '{} 已存在'.format(clName)
            return result
        #
        baseSrc = self._baseSrcF(clusterList if useCluster else [],
                                 waveList if useWave else [])
        if not baseSrc:
            result['reason'] = '找不到 base 幾何來源'
            return result
        result['baseSrc'] = baseSrc
        #
        createdList = []
        rewiredList = []
        result['createdList'] = createdList
        result['rewiredList'] = rewiredList
        try:
            posList = self._posListF(shape)
            targetList = self._targetsF(
                mesh, clusterList if useCluster else [], waveList if useWave else [],
                baseSrc, result, createdList, rewiredList)
            result['targetList'] = targetList
            self._rebuildF(shape, baseSrc, tweak, skin, rewiredList)
            self._blendShapeF(mesh, shape, targetList, skin, result, createdList,
                              posList)
        except Exception:
            result['status'] = 'error'
            result['error'] = traceback.format_exc()
            self._rollbackF(result.get('createdList') or [],
                            result.get('rewiredList') or [])
        return result

    def _reportF(self):
        """輸出結果摘要"""
        for r in self.resultList:
            if r['status'] == 'done':
                print('{}：完成（target={}，maxVtxDelta={}）'.format(
                    r['mesh'], r.get('targetList'), r.get('maxVtxDelta')))
            elif r['status'] == 'skip':
                print('{}：略過（{}）'.format(r['mesh'], r.get('reason')))
            else:
                print('{}：{}'.format(r['mesh'], r['status']))
                if r.get('error'):
                    print(r['error'])


def thDefToBlendShapeF(meshList=None, **kwargs):
    """將 nonLinear / cluster 變形器轉為 blendShape 控制（UI 直接呼叫用）"""
    return ThDefToBlendShape(meshList, **kwargs).applyF()


class ThJointLayoutGrp:
    """依據子骨骼數量創建歸納群組"""

    def __init__(self, type='joint', objList=None):
        self.type = type
        self.objList = objList if objList else cmds.ls(sl=True)
        for n in self.objList:
            objLen = len(cmds.listRelatives(n, ad=True, f=True, type=self.type))
            grpName = '_{}LayGrp_{}'.format(self.type, objLen)
            if not cmds.objExists(grpName):
                cmds.group(n=grpName, em=True)
            cmds.parent(n, grpName)
        cmds.select(cl=True)


class ThSplitAttrData:
    """分割屬性權重"""

    def __init__(self, objList=None, attrList=None, mode='+'):
        self.objList = objList if objList else cmds.ls(sl=True)
        self.attrList = attrList if attrList else thGetMainChannelBoxF()
        self.mode = mode
        #
        ex = ''
        for obj in self.objList:
            for attr in self.attrList:
                defaultVal = cmds.getAttr('{}.{}'.format(obj, attr))
                addAttr1 = attr + '_1'
                addAttr2 = None
                # 嘗試取得 min, max, defaultValue
                minVal = None
                maxVal = None
                #
                if cmds.attributeQuery(attr, node=obj, minExists=True):
                    minVal = cmds.attributeQuery(attr, node=obj, min=True)[0]
                if cmds.attributeQuery(attr, node=obj, maxExists=True):
                    maxVal = cmds.attributeQuery(attr, node=obj, max=True)[0]
                # 若 target 沒有此屬性，建立新屬性
                targetAttr = f'{obj}.{addAttr1}'
                if not cmds.objExists(targetAttr):
                    addKwargs = {
                        'longName': addAttr1,
                        'keyable': True}
                    #
                    addKwargs['attributeType'] = 'double'
                    addKwargs['defaultValue'] = defaultVal
                    if minVal is not None:
                        addKwargs['min'] = minVal
                    if maxVal is not None:
                        addKwargs['max'] = maxVal
                    #
                    try:
                        cmds.addAttr(obj, **addKwargs)
                    except Exception as e:
                        print(f"[錯誤] 新增屬性失敗: {targetAttr} ({str(e)})")
                        continue
                #
                if self.mode == '+':
                    addAttr2 = attr + '_2'
                    cmds.addAttr(obj, ln=addAttr2, k=True, at='double', dv=0)
                else:
                    addAttr2 = '{}_weight'.format(attr)
                    cmds.addAttr(obj, ln=addAttr2, k=True, at='double', min=0, max=1, dv=1)
                ex += '{0}.{1} = {0}.{4} {2} {0}.{3};\n'.format(
                    obj, attr, self.mode, addAttr2, addAttr1)
        cmds.expression(n='splitAttr_EX#', s=ex)
        cmds.select(self.objList, r=True)


class ThDelNoneConGrp:
    """清理層級下無作用的 group"""

    def __init__(self, list_):
        self.list_ = list_
        # 篩選類別
        grpList = cmds.listRelatives(list_, f=0, ad=True)
        grpTypeList = thTypeF(grpList)
        grpList = [grp for i, grp in enumerate(grpList) if grpTypeList[i] == 'transform']
        # 篩選作用
        grpList = [grp for grp in grpList if len(cmds.listHistory(grp, leaf=True)) <= 1]
        # 篩選初始值
        attrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
        attrDataList = [0, 0, 0, 0, 0, 0, 1, 1, 1]
        ungroupList = []
        for grp in grpList:
            for i, attr in enumerate(attrList):
                if cmds.getAttr('{}.{}'.format(grp, attr)) != attrDataList[i]:
                    break
            else:
                try:
                    cmds.ungroup(grp)
                    ungroupList.append(grp)
                except:
                    continue
        sys.stdout.write(ThLanguage.tr('刪除了: {} 個物件').format(len(ungroupList)))


class ThSelectIsTypeCtrl:
    def __init__(self, list_, base):
        self.list_ = list_
        self.base = base
        #
        maxValue = cmds.getAttr('{}.maxValue'.format(self.base))
        shape = cmds.listRelatives(self.base, f=True, s=True)[0]
        color = cmds.getAttr('{}.overrideColor'.format(shape))
        result = []
        for n in self.list_:
            cMaxValue = cmds.getAttr('{}.maxValue'.format(n))
            cShape = cmds.listRelatives(n, f=True, s=True)[0]
            cColor = cmds.getAttr('{}.overrideColor'.format(cShape))
            if cMaxValue == maxValue and cColor == color:
                result.append(n)
        if result:
            cmds.select(result + [self.base], r=True)
        else:
            cmds.select(cl=True)


class ThDuplicateObjConGrpWeight:
    """物件變換屬性添加權重設定"""

    def __init__(self, objList, attrList=('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz')):
        newCtrlList = []
        for obj in objList:
            newCtrl = cmds.duplicate(obj, po=True, n='W_{}'.format(obj))[0]
            newCtrlList.append(newCtrl)
            father = cmds.listRelatives(obj, ap=True)
            child = cmds.listRelatives(obj, c=True, type='transform')
            cmds.parent(child, newCtrl)
            ex = ''
            for attr in attrList:
                wAttr = 'weight_{}'.format(attr)
                cmds.addAttr(newCtrl, ln=wAttr, at='double', k=True, dv=1)
                ex1 = '{newCtrl}.{attr} = {obj}.{attr} * {newCtrl}.{wAttr};\n'
                ex1 = ex1.format(newCtrl=newCtrl, attr=attr, obj=obj, wAttr=wAttr)
                ex += ex1
            cmds.expression(n='{}_scaleAttr_EX#'.format(obj), s=ex)
        cmds.select(newCtrlList, r=True)


class ThSwitchSkinAll:
    """設定所有 skin 節點屬性"""
    envelope = 1
    attr = None

    def __init__(self, attr='envelope'):
        #
        nodeList = cmds.ls(typ='skinCluster')
        if not nodeList:
            return
        if ThSwitchSkinAll.attr == attr:
            ThSwitchSkinAll.envelope = 1 if ThSwitchSkinAll.envelope == 0 else 0
        else:
            ThSwitchSkinAll.attr = attr
            ThSwitchSkinAll.envelope = 0
        errorList = []
        for node in nodeList:
            try:
                cmds.setAttr('{}.{}'.format(node, attr), ThSwitchSkinAll.envelope)
            except:
                errorList.append(node)
                continue
        if errorList:
            cmds.select(errorList, r=True)
        sys.stdout.write(
            ThLanguage.tr('設定 "{}" 屬性值為: {}, 無法執行的物件數量為: {}').format(
                attr, ThSwitchSkinAll.envelope, len(errorList)))


class ThSetListAttrDataToSelect:
    def __init__(self):
        """先選擇節點最後加選控制器列表"""
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        attrList = cmds.listAttr(
            selectList[-1], m=True, k=True, r=True, se=True, v=True, w=True, c=True)
        data = {}
        for attr in attrList:
            try:
                data[attr] = cmds.getAttr('{}.{}'.format(selectList[-1], attr))
            except:
                pass
        for obj in selectList[:-1]:
            for attr, value in data.items():
                try:
                    cmds.setAttr('{}.{}'.format(obj, attr), value)
                except:
                    pass


class ThSetHIKAttr:
    @staticmethod
    def setArmIkF():
        dataList = [0, 1, 1, 1, 1]
        for n in ['Left', 'Right']:
            for nn in ['Arm', 'ForeArm']:
                for iii, nnn in enumerate(dataList, 1):
                    cmds.setAttr('HIKproperties1.ParamLeaf{}{}Roll{}'.format(n, nn, iii), nnn)
                    cmds.setAttr('HIKproperties1.ParamLeaf{}{}Roll{}'.format(n, nn, iii), nnn)


class ThBatchReference:
    """批量 reference"""

    def __init__(self):
        path = cmds.file(q=True, sn=True) or 'D:/'
        fileList = cmds.fileDialog2(startingDirectory=path, fm=4, okc='Select File List')
        if not fileList:
            return
        for file in fileList:
            refName = os.path.splitext(os.path.split(file)[1])[0]
            cmds.file(file, r=True, iv=True, gl=True, mnc=False, ns=refName)


class ThPrintSetMatrixData:

    def __init__(self):
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        #
        selectList = thSortByHierarchyF(selectList)  # 排序
        dataDict = {}
        for n in selectList:
            dataDict[n] = cmds.xform(n, q=True, ws=True, m=True)
        #
        print('-' * 40 + '  Python  ' + '-' * 40)
        text = '''
import maya.cmds as cmds
reName = ''  # 移除指定字符
addName = ''  # 添加命名空間
dataDict = {}
doDataDict = {{k.replace(reName,''):v for k, v in dataDict.items()}} if reName else dataDict
doDataDict = {{addName+k:v for k, v in doDataDict.items()}} if addName else doDataDict
for k, v in doDataDict.items():
    try:
        cmds.xform(k, ws=True, m=v)
    except:
        pass
cmds.select(list(doDataDict.keys()), r=True)
'''
        text = text.format(dataDict)
        print(text)
        print('-' * 40 + '  Python  ' + '-' * 40)
        #
        cb = QtWidgets.QApplication.clipboard()
        cb.setText(text)


class ThPrintSetAttrData:
    """打印設定物件屬性數值"""

    def __init__(self, useAttrList=('tx', 'ty', 'tz', 'rx', 'ry', 'rz', 'sx', 'sy', 'sz')):
        self.useAttrList = useAttrList
        #
        selectList = cmds.ls(sl=True)
        if not selectList:
            return
        dataDict = {}
        for n in selectList:
            # 獲取使用屬性
            attrList = []
            if self.useAttrList:
                attrList = self.useAttrList
            else:
                attrList = cmds.listAttr(
                    n, m=True, k=True, r=True, se=True, v=True, w=True, c=True) or []
            # 獲取值
            for attr in attrList:
                objAttr = '{}.{}'.format(n, attr)
                dataDict[objAttr] = cmds.getAttr(objAttr)
        #
        print('-' * 40 + '  Python  ' + '-' * 40)
        text = '''
import maya.cmds as cmds
reName = ''  # 移除指定字符
addName = ''  # 添加命名空間
dataDict = {}
doDataDict = {{k.replace(reName,''):v for k, v in dataDict.items()}} if reName else dataDict
doDataDict = {{addName+k:v for k, v in doDataDict.items()}} if addName else doDataDict
for k, v in doDataDict.items():
    try:
        cmds.setAttr(k, v)
    except:
        pass
cmds.select([n.split('.')[0] for n in doDataDict.keys()], r=True)
'''
        text = text.format(dataDict)
        print(text)
        print('-' * 40 + '  Python  ' + '-' * 40)
        #
        cb = QtWidgets.QApplication.clipboard()
        cb.setText(text)


# ————————————————————————————————————————————————————————————————————————————————
# VL scale cluster


def _thVlScalePointInTriF(point, tri, eps=1e-6):
    """判斷 UV 點是否在三角形內（用於 follicle UV 反查面）"""
    def sign(a, b, c):
        return (a[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (a[1] - c[1])

    d1 = sign(point, tri[0], tri[1])
    d2 = sign(point, tri[1], tri[2])
    d3 = sign(point, tri[2], tri[0])
    negative = (d1 < -eps) or (d2 < -eps) or (d3 < -eps)
    positive = (d1 > eps) or (d2 > eps) or (d3 > eps)
    return not (negative and positive)


def _thVlScaleLiveShapeF(obj):
    """取得物件的 live shape（過濾 intermediateObject）"""
    shapes = cmds.listRelatives(obj, c=True, s=True, f=True) or []
    for shape in shapes:
        if cmds.nodeType(shape) == 'mesh' and not cmds.getAttr(shape + '.intermediateObject'):
            return shape
    return None


def _thVlScaleVtxSetsF(shape):
    """每 3 個頂點一組（對應 vl 的三角面），回傳頂點 id 群組"""
    vtxSize = cmds.polyEvaluate(shape, v=True)
    return [list(range(i, i + 3)) for i in range(0, vtxSize - vtxSize % 3, 3)]


def _thVlScaleFaceDataF(shape):
    """收集每個面的 UV、頂點 id 與世界座標中心"""
    faceUv, faceVerts, faceCenter = {}, {}, {}
    for faceIndex in range(cmds.polyEvaluate(shape, f=True)):
        face = f'{shape}.f[{faceIndex}]'
        verts = cmds.ls(cmds.polyListComponentConversion(face, toVertex=True), flatten=True) or []
        faceVerts[faceIndex] = sorted(int(v.split('[')[-1].rstrip(']')) for v in verts)
        uvs = cmds.ls(cmds.polyListComponentConversion(face, toUV=True), flatten=True) or []
        faceUv[faceIndex] = [list(cmds.polyEditUV(uv, q=True)) for uv in uvs]
        points = [cmds.pointPosition(f'{shape}.vtx[{i}]', w=True) for i in faceVerts[faceIndex]]
        faceCenter[faceIndex] = [sum(p[k] for p in points) / len(points) for k in range(3)]
    return faceUv, faceVerts, faceCenter


def _thVlScaleFollicleListF(shape):
    """取得連到模型的 follicle，回傳 [(follicle transform, follicle shape), ...]"""
    nodes = cmds.listConnections(shape + '.outMesh', s=False, d=True, type='follicle') or []
    list_ = []
    for node in nodes:
        if cmds.nodeType(node) == 'follicle':
            follicleShape = node
            transform = (cmds.listRelatives(node, p=True, f=True) or [node])[0]
        else:
            follicleShapes = cmds.listRelatives(node, c=True, s=True, type='follicle') or []
            if not follicleShapes:
                continue
            follicleShape = follicleShapes[0]
            transform = node
        if transform not in [x[0] for x in list_]:
            list_.append((transform, follicleShape))
    return list_


def _thVlScaleReorderF(mesh, clusterList):
    """
    把 cluster 排序到 skinCluster / blendShape 之前。
    reorderDeformers(A, B, mesh) 的結果是 A 排在 B 之後（history 索引越小越晚執行），
    因此以 skinCluster / blendShape 為 A、cluster 為 B，cluster 就會先變形。
    :type mesh: str
    :type clusterList: list[str]
    """
    targets = []
    for node in (cmds.listHistory(mesh, pruneDagObjects=True, interestLevel=1) or []):
        if cmds.nodeType(node) in ['skinCluster', 'blendShape'] and node not in targets:
            targets.append(node)
    if not targets:
        return []
    for clusterNode in clusterList:
        for target in targets:
            try:
                cmds.reorderDeformers(target, clusterNode, mesh)
            except Exception as err:
                cmds.warning(f'{clusterNode}: {err}')
    return targets


def thCreateVlScaleClusterF(vls=None, scaleValue=1.0, parentGrp='vl_grp', ifReorder=True):
    """
    選擇的 vl 模型建立 scale cluster（每 3 個頂點一組），軸心吸附 follicle 並排序變形器。
    vl 為 ThVtxLocator 產生的三角面模型，每 3 個頂點對應一個 follicle，流程如下:
    1. 取得 live shape，依頂點順序每 3 個一組
    2. 每組建立 cluster
    3. 以 follicle 的 parameterU/V 反查面，再由該面取得頂點群組對應 cluster，
       並將軸心吸附到 follicle（同 thEditPivotF）
    4. 群組為 <vl>_scaleCluster_grp 並 parent 到 vl_grp
    5. 新增 scaleCluster 屬性，連動所有 handle 的 sx/sy/sz
    6. 將 cluster 排序到 skinCluster / blendShape 之前
    :type vls: list[str] | str
    :param scaleValue: scaleCluster 屬性預設值（1.0 為原始大小，避免變形暴衝）
    :param parentGrp: cluster 群組的 parent 目標，找不到就保持在世界層
    :param ifReorder: 是否將 cluster 排序到 skinCluster / blendShape 之前
    :return: 建立的 cluster handle transform 列表
    """
    objs = vls if vls else (cmds.ls(sl=True) or [])
    if isinstance(objs, str):
        objs = [objs]
    if not objs:
        cmds.warning(ThLanguage.tr('請選擇 vl 模型'))
        return []
    clusterList = []
    for obj in objs:
        shape = obj if cmds.nodeType(obj) == 'mesh' else _thVlScaleLiveShapeF(obj)
        if not shape:
            cmds.warning(f'{obj}: {ThLanguage.tr("找不到 live mesh")}')
            continue
        vl = (cmds.listRelatives(shape, p=True, f=True) or [shape])[0]
        vlName = vl.split('|')[-1]
        # 避免重複建立（不刪除既有節點）
        exists = cmds.ls(f'{vlName}_vlCluster*') or []
        if exists:
            cmds.warning(f'{vlName}: {ThLanguage.tr("已存在 vlCluster，請先確認")} -> {exists}')
            continue
        # 每 3 個頂點一組
        vtxSets = _thVlScaleVtxSetsF(shape)
        leftover = cmds.polyEvaluate(shape, v=True) % 3
        if not vtxSets:
            cmds.warning(f'{vlName}: {ThLanguage.tr("頂點數不足，無法建立 cluster")}')
            continue
        if leftover:
            cmds.warning(
                f'{vlName}: {ThLanguage.tr("頂點數不是 3 的倍數，已忽略最後 {} 個頂點").format(leftover)}')
        # 建立 cluster
        handles, nodes = [], []
        for ids in vtxSets:
            vtxPaths = [f'{vl}.vtx[{i}]' for i in ids]
            res = cmds.cluster(vtxPaths, n=f'{vlName}_vlCluster#')
            nodes.append(res[0])
            handles.append(res[1])
        # 軸心吸附 follicle（UV 反查面 -> 面頂點群組 -> cluster）
        faceUv, faceVerts, faceCenter = _thVlScaleFaceDataF(shape)
        follicleData = _thVlScaleFollicleListF(shape)
        usedGroups, usedFollicles = [], []
        for follicle, follicleShape in follicleData:
            u = cmds.getAttr(follicleShape + '.parameterU')
            v = cmds.getAttr(follicleShape + '.parameterV')
            faceIndex = None
            for fi, tri in faceUv.items():
                if len(tri) >= 3 and _thVlScalePointInTriF((u, v), tri[:3]):
                    faceIndex = fi
                    break
            if faceIndex is None:
                # UV 落空時改用最近的面的中心
                world = cmds.xform(follicle, q=True, ws=True, rp=True)
                faceIndex = min(
                    faceCenter,
                    key=lambda fi: sum((world[k] - faceCenter[fi][k]) ** 2 for k in range(3)))
            verts = faceVerts[faceIndex]
            groupIndex = verts[0] // 3 if verts else None
            if groupIndex is None or groupIndex >= len(handles) or groupIndex in usedGroups:
                continue
            usedGroups.append(groupIndex)
            usedFollicles.append(follicle)
            thEditPivotF([handles[groupIndex]], follicle)
        # UV 重疊等原因未對應到的 cluster，改用最近的未使用 follicle 補位
        restFollicles = [x for x in follicleData if x[0] not in usedFollicles]
        for groupIndex in [i for i in range(len(handles)) if i not in usedGroups]:
            if not restFollicles:
                break
            points = [cmds.pointPosition(f'{vl}.vtx[{i}]', w=True) for i in vtxSets[groupIndex]]
            center = [sum(p[k] for p in points) / len(points) for k in range(3)]
            nearest, nearestDist = None, None
            for follicle, _ in restFollicles:
                world = cmds.xform(follicle, q=True, ws=True, rp=True)
                distance = sum((center[k] - world[k]) ** 2 for k in range(3))
                if nearestDist is None or distance < nearestDist:
                    nearest, nearestDist = follicle, distance
            thEditPivotF([handles[groupIndex]], nearest)
            usedGroups.append(groupIndex)
            restFollicles = [x for x in restFollicles if x[0] != nearest]
        if len(usedGroups) != len(handles):
            cmds.warning(
                f'{vlName}: {ThLanguage.tr("僅對應到 {} / {} 個 cluster 的 follicle").format(len(usedGroups), len(handles))}')
        # 群組
        grp = cmds.group(handles, n=f'{vlName}_scaleCluster_grp')
        if parentGrp and cmds.objExists(parentGrp):
            cmds.parent(grp, parentGrp)
        # scaleCluster 屬性
        if not cmds.attributeQuery('scaleCluster', node=grp, exists=True):
            cmds.addAttr(grp, k=True, ln='scaleCluster', at='double', dv=scaleValue)
        cmds.setAttr(grp + '.scaleCluster', scaleValue)
        for handle in handles:
            for attr in ['sx', 'sy', 'sz']:
                cmds.connectAttr(grp + '.scaleCluster', f'{handle}.{attr}', f=True)
        # 排序變形器
        if ifReorder:
            _thVlScaleReorderF(vl, nodes)
        print(f'{vlName}: {ThLanguage.tr("建立 cluster 完成，共")} {len(handles)}')
        clusterList.extend(handles)
    if clusterList:
        cmds.select(clusterList, r=True)
    return clusterList


class ThAimCtrl:
    def __init__(self, locator, father=None, name='eye', ctrlAim='z', ctrlOffset=5, ctrlSize=1):
        """創建 eye 控制器.
        :type locator: str
        :type father: str
        """
        self.locator = locator
        self.father = father
        self.name = name
        self.ctrlAim = ctrlAim
        self.ctrlOffset = ctrlOffset
        self.ctrlSize = ctrlSize
        #
        self.defMainGrp = None  # 主要並行器 grp
        self.ctrlMainGrp = None  # 主要控制器 grp
        self.aimMainGrp = None
        self.aimMainConGrp = None  # 受父物件約束的 grp
        self.ikJoint = []
        self.ik = None
        self.ctrl = None
        self.fkCtrl = None

    def createF(self):
        # 創建 group
        self._createGrpF()
        # 創建 joint
        self._createJointF()
        # 創建 IK
        self.ik = cmds.ikHandle(
            n=self.name + '_aimSys_ik#', sj=self.ikJoint[0], ee=self.ikJoint[1], sol='ikSCsolver')
        cmds.hide(self.ik[0])
        # 創建控制器
        self._createCtrlF()
        # 創件參考線
        self._createTextCvF()
        # 是否受父物件約束
        self._isConstrainF()
        #
        cmds.select(self.ctrl)

    def _createGrpF(self):
        """創建 grp"""
        if not cmds.objExists('def'):
            cmds.group(em=True, n='def')
        #
        if not cmds.objExists('def_aimSys_grp'):
            cmds.group(em=True, n='def_aimSys_grp')
            cmds.parent('def_aimSys_grp', 'def')
        self.defMainGrp = cmds.group(em=True, n=self.name + '_def_aimSys_grp#')
        cmds.parent(self.defMainGrp, 'def_aimSys_grp')
        #
        if not cmds.objExists('aimSys_ctrl_grp'):
            cmds.group(em=True, n='aimSys_ctrl_grp')
        self.ctrlMainGrp = cmds.group(em=True, n=self.name + '_aimSys_ctrl_grp#')
        cmds.parent(self.ctrlMainGrp, 'aimSys_ctrl_grp')

    def _createJointF(self):
        """創建 joint"""
        cmds.select(cl=True)
        self.ikJoint.append(cmds.joint(n=self.name + '_aimSys_ik_joint1_#'))
        self.ikJoint.append(cmds.joint(n=self.name + '_aimSys_ik_joint2_#'))
        # 對位
        ThAdsorptionObj([self.ikJoint[0]], self.locator, ifFreeze=True)
        # 設定第二根 joint 位移
        data = cmds.getAttr(self.ikJoint[1] + '.t' + self.ctrlAim)
        cmds.setAttr(self.ikJoint[1] + '.t' + self.ctrlAim, data + self.ctrlOffset)

    def _createCtrlF(self):
        """創建控制器"""
        cto = ThCtrlToObject(
            objList=[self.ik[0]], name=self.name + '_aim', ctrlStyle='ball', ctrlMethod='parent',
            ctrlSize=self.ctrlSize / 2, ctrlColor=22, grpLayout=3, ifCreateMainGrp=False,
            lockHideAttr=[0, 0, 1, 1])
        cto.createF()
        # 保存控制器名稱
        self.ctrl = cto.newCtrlList[0]
        # 保存 main grp 名稱
        self.aimMainGrp = cto.newCtrlGrpList
        # 保存手約束的 grp 名稱
        self.aimMainConGrp = cto.grpLayoutList[0][1]
        # parent joint
        cmds.parent(self.aimMainGrp, self.ctrlMainGrp)
        #
        # 創建 fk 控制器
        cto = ThCtrlToObject(
            objList=[self.ikJoint[0]], name=self.name + '_fk', ctrlStyle='circle',
            ctrlMethod='not', ctrlSize=self.ctrlSize, ctrlColor=18, grpLayout=2,
            ifCreateMainGrp=False, ctrlAxial=self.ctrlAim, lockHideAttr=[0, 1, 0, 1])
        cto.createF()
        # 保存控制器名稱
        self.fkCtrl = cto.newCtrlList[0]
        # 形狀偏移
        ThEditCvShape([self.fkCtrl]).moveF(self.ctrlAim, self.ctrlOffset / 3)
        # parent 到主要 grp 中
        cmds.parent(self.ikJoint[0], self.fkCtrl)
        cmds.parent(cto.newCtrlGrpList[0], self.ctrlMainGrp)
        # 如果有父物件就約束
        if self.father:
            cmds.parentConstraint([self.father, cto.grpLayoutList[0][1]], mo=True, w=1)

    def _createTextCvF(self):
        """創建參考線"""
        testCv = thObjectCurveF(self.ikJoint, False)
        testCv = cmds.rename(testCv, self.name + '_aimSys_test_cv#')
        cmds.parent(testCv, self.defMainGrp)
        # - skin
        # 創建 joint
        cmds.select(cl=True)
        joint1 = cmds.joint(n=self.name + '_aimSys_test_joint1_#')
        cmds.select(cl=True)
        joint2 = cmds.joint(n=self.name + '_aimSys_test_joint2_#')
        cmds.hide([joint1, joint2])
        # 對位
        ThAdsorptionObj([joint1], self.ikJoint[0])
        ThAdsorptionObj([joint2], self.ikJoint[1])
        cmds.parent(joint1, self.fkCtrl)
        cmds.parent(joint2, self.ctrl)
        cmds.skinCluster([joint1, joint2, testCv], mi=1, dr=2, tsb=True)
        cmds.setAttr(testCv + '.template', 1)

    def _isConstrainF(self):
        """是否受父物件約束"""
        if self.father:
            # attr func
            attrs = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
            conAttr = []
            for attr in attrs:
                conAttr.append('{}.{}'.format(self.aimMainConGrp, attr))
            # constrain
            cmds.parentConstraint(
                [self.father, self.aimMainConGrp], mo=True, w=1)
            cmds.setDrivenKeyframe(
                conAttr, cd=self.aimMainConGrp + '.v', itt='linear', ott='linear')
            # add attr
            cmds.addAttr(self.ctrl, k=True, ln='add_attr', at='enum', en='------:------:')
            cmds.setAttr(self.ctrl + '.add_attr', e=True, channelBox=True)
            cmds.addAttr(self.ctrl, min=0, max=1, dv=1, ln='follow', at='double', k=True)
            # connect attr
            cmds.connectAttr(self.ctrl + '.follow', self.aimMainConGrp + '.blendParent1')

    def combineCtrlF(self, objs, name, father):
        """合併控制器
        :type objs: list
        :type name: str
        :type father: str
        """
        # 獲取選擇物件的父群組
        objsFather = cmds.listRelatives(objs, p=True)
        # 創建控制器
        ctrl = thMyControllerF(
            name=name + '_ctrl', style='x', axial=self.ctrlAim, scale=self.ctrlSize, color=13,
            lockHideAttr=[0, 1, 1, 1])
        ctrlGrp1 = cmds.group(ctrl, n=ctrl + '_grp#')
        ctrlGrp2 = cmds.group(ctrl, n=ctrl + '_grp#')
        # 對位
        conObj = copy.copy(objs)
        conObj.append(ctrlGrp1)
        constrain_ = cmds.parentConstraint(conObj, w=1)
        cmds.delete(constrain_)
        # 新控制器 連接 選擇物件 grp
        for obj in objsFather:
            cmds.connectAttr(ctrl + '.t', obj + '.t')
        # 回傳有 follow 屬性的控制器列表
        ifFollowAttrCtrl = []
        for obj in objs:
            if cmds.listAttr(obj, m=True, st='follow'):
                ifFollowAttrCtrl.append(obj)
        # 如果有父物件 或 控制器有 follow 屬性
        # 就在主要控制器上添加 follow 屬性
        if ifFollowAttrCtrl or father:
            cmds.addAttr(ctrl, k=True, ln='add_attr', at='enum', en='------:------:')
            cmds.setAttr(ctrl + '.add_attr', e=True, channelBox=True)
            cmds.addAttr(ctrl, min=0, max=1, dv=1, ln='follow', at='double', k=True)
        # 主要控制器 連接 選擇物件 follow 屬性
        for followAttrCtrl in ifFollowAttrCtrl:
            cmds.connectAttr(ctrl + '.follow', followAttrCtrl + '.follow')
            # 隱藏選擇物件 follow 屬性
            cmds.setAttr(followAttrCtrl + '.add_attr', lock=True, keyable=False, channelBox=False)
            cmds.setAttr(followAttrCtrl + '.follow', lock=True, keyable=False, channelBox=False)
        # 如果有父物件就控制
        if father:
            # attr func
            attrs = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
            conAttr = []
            for attr in attrs:
                conAttr.append('{}.{}'.format(ctrlGrp2, attr))
            #
            cmds.parentConstraint([father, ctrlGrp2], mo=True, w=1)
            cmds.setDrivenKeyframe(
                conAttr, cd=ctrlGrp2 + '.v', itt='linear', ott='linear')
            # connect attr
            cmds.connectAttr(ctrl + '.follow', ctrlGrp2 + '.blendParent1')
        cmds.parent(ctrlGrp1, 'aimSys_ctrl_grp')
        cmds.select(ctrl)


class ThCtrlToObject:
    def __init__(
        self, objList=None, name='obj', ctrlStyle='circle', ctrlAxial='y',
        ctrlMethod='constrain', rigTRS=(1, 1, 1), ifUseConstrainScale=False,
        lockHideAttr=(0, 0, 0, 1), ctrlSize=1.0, ctrlColor=18, grpLayout=2,
        ifCreateMainGrp=True, adsorptionMode='tr', ifParent=False, ifUseObjName=False,
        replaceStr=None, suffix='_ctrl', ifWeight=False):
        """依據選擇物件創建控制器.
        :type ctrlAxial: str
            'x' | 'y' | 'z'
        :type ctrlMethod: str
            'None' | 'parent' | 'constrain' | 'connect'
        :type rigTRS: list
            [bool, bool, bool]
        :type lockHideAttr: list
            [bool, bool, bool, bool]
        :type adsorptionMode: str
            'tr' | 't' | 'r'
        """
        self.objList = objList
        self.name = name
        self.ctrlStyle = ctrlStyle
        self.ctrlAxial = ctrlAxial
        self.ctrlMethod = ctrlMethod
        self.rigTRS = rigTRS
        self.ifUseConstrainScale = ifUseConstrainScale
        self.lockHideAttr = lockHideAttr
        self.ctrlSize = ctrlSize
        self.ctrlColor = ctrlColor
        self.grpLayout = grpLayout
        self.ifCreateMainGrp = ifCreateMainGrp
        self.adsorptionMode = adsorptionMode
        self.ifParent = ifParent
        self.ifUseObjName = ifUseObjName
        self.replaceStr = replaceStr
        self.suffix = suffix
        self.ifWeight = ifWeight
        #
        self.newName = None  # 新物件名稱
        self.newCtrlList = []  # 控制器名稱列表
        self.newCtrlGrpList = []  # 控制器 grp 名稱列表
        self.mainGrp = None  # 主要 grp 名稱(如果有創建)
        self.grpLayoutList = []  # grp 的層級層級，用於 parent，型態 [[object[goup],...],...]

    def createF(self, objList=None):
        if not objList is None:
            self.objList = objList
        self.objList = list(self.objList or [])
        # 空選取：不建立任何東西（UI 也會先擋，這裡讓直接呼叫時不炸 IndexError）
        if not self.objList:
            self.newName = []
            self.newCtrlList = []
            self.newCtrlGrpList = []
            self.grpLayoutList = []
            self.mainGrp = None
            return [self.newCtrlList, self.newCtrlGrpList]
        # 建立前先確認都是可建立控制器的 transform，避免中途失敗留下半套節點
        self._checkObjListF()
        # 產生命名列表
        self._nameF()
        # 創建控制器
        self._ctrlF()
        # 控制物件
        self._controlF()
        # 創建主要 grp
        self._mainGrpF()
        # 是否將控制器 parent
        if self.ifParent:
            self.ctrlParentF()
        return [self.newCtrlList, self.newCtrlGrpList]

    def _checkObjListF(self):
        """確認 objList 每個名稱都有 transform 的 rotateOrder（排除 shape／component）。"""
        invalid = []
        for n in self.objList:
            try:
                valid = bool(cmds.objExists(n)) and bool(
                    cmds.attributeQuery('rotateOrder', node=n, exists=True))
            except (RuntimeError, ValueError):
                valid = False
            if not valid:
                invalid.append(str(n))
        if invalid:
            raise ValueError(
                'ctrl objects 只接受 transform，無法建立：{}'.format(', '.join(invalid)))

    @staticmethod
    def batchCreateF(
        doObjList, isExcludeLastBone=False, **kwargs):
        #
        for obj in doObjList:
            childList = cmds.listRelatives(obj, ad=True, type='joint')
            childList = childList[1:] if isExcludeLastBone else childList
            childList.append(obj)
            childList = childList[::-1]
            #
            kwargs['objList'] = childList
            cto = __class__(**kwargs)
            cto.createF()

    @staticmethod
    def _ctrlNameF(name, objName, index, ifUseObjName=False,
                   replaceStr=None, suffix='_ctrl'):
        """回傳單一控制器名稱；index 從 1 起算。"""
        if not ifUseObjName:
            return '{}{}{}'.format(name, suffix, index)
        # 是否去除指定名稱，找不到替換名稱就直接加上 suffix
        if replaceStr:
            newName = objName.replace(replaceStr, suffix)
            return objName + suffix if newName == objName else newName
        return objName + suffix

    def _nameF(self):
        """產生命名列表"""
        self.newName = []
        for i, n in enumerate(self.objList, 1):
            self.newName.append(self._ctrlNameF(
                self.name, n, i, self.ifUseObjName, self.replaceStr, self.suffix))

    def _createCtrlF(self, name):
        """建立單一控制器曲線。"""
        return thMyControllerF(
            name=name,
            style=self.ctrlStyle,
            axial=self.ctrlAxial,
            scale=self.ctrlSize,
            color=self.ctrlColor)

    def _createCtrlGrpF(self, ctrl):
        """建立控制器的巢狀 group，回傳 [外層, ..., 內層]；grpLayout=0 回 [ctrl]。"""
        if not self.grpLayout:
            return [ctrl]
        newGrpList = []
        for _i in range(self.grpLayout):
            newGrpList.append(thLocatorGrpF([ctrl])[0])
        return newGrpList

    def _alignCtrlF(self, ctrl, ctrlGrp, obj):
        """讓控制器與物件對齊（rotate order 與位置）。"""
        cmds.setAttr(f'{ctrl}.rotateOrder', cmds.getAttr(f'{obj}.rotateOrder'))
        ThAdsorptionObj([ctrlGrp], obj, self.adsorptionMode)

    def _ctrlF(self):
        self.newCtrlList = []
        self.newCtrlGrpList = []
        self.grpLayoutList = []
        #
        for i, n in enumerate(self.objList):
            # 創建控制器
            ctrl = self._createCtrlF(self.newName[i])
            # 自身 grp（外層在前，ctrl 的直屬父層是最後一個）
            newGrpList = self._createCtrlGrpF(ctrl)
            ctrlGrp1 = newGrpList[0]
            # 保存名稱
            self.newCtrlList.append(ctrl)
            self.newCtrlGrpList.append(ctrlGrp1)
            self.grpLayoutList.append(newGrpList)
            # 讀取物件 axial 並設置控制器
            self._alignCtrlF(ctrl, ctrlGrp1, n)
        # 隱藏並鎖定屬性
        thLockHiddenAttrF(self.newCtrlList, self.lockHideAttr)

    def _controlF(self):
        """控制物件"""
        tmc = ThMultipleControl(self.newCtrlList, self.objList)
        if self.ctrlMethod == 'parent':
            tmc.appParentF()
        elif self.ctrlMethod == 'connect':
            tmc.appConnectF(self.rigTRS)
        elif self.ctrlMethod == 'constrain':
            tmc.appConstrainF(self.rigTRS, self.ifUseConstrainScale)
            #
            if self.ifWeight:
                cmds.addAttr(
                    self.newCtrlList[0],
                    ln='conWeight', k=True, at='double',
                    min=0, max=1, dv=1)
                #
                if self.rigTRS[0] and self.rigTRS[1]:
                    keyAttrList = ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']
                    connectAttr = 'blendParent1'
                elif self.rigTRS[0]:
                    keyAttrList = ['tx', 'ty', 'tz']
                    connectAttr = 'blendPoint1'
                elif self.rigTRS[1]:
                    keyAttrList = ['rx', 'ry', 'rz']
                    connectAttr = 'blendOrient1'
                #
                cmds.setDrivenKeyframe(
                    [f'{x}.{xx}' for x in self.objList for xx in keyAttrList],
                    cd=f'{self.newCtrlList[0]}.conWeight',
                    itt='linear', ott='linear')
                #
                for n in self.objList:
                    cmds.connectAttr(
                        f'{self.newCtrlList[0]}.conWeight',
                        f'{n}.{connectAttr}')

    @staticmethod
    def _mainGrpNameF(ctrlName):
        """主要 group 名稱：控制器名去掉尾數後加 _main_grp#。"""
        return thRemoveStrNumF(ctrlName)[0] + '_main_grp#'

    def _mainGrpF(self):
        """創件主要 grp"""
        # 創建主要 group
        if not self.ifCreateMainGrp:
            return
        self.mainGrp = cmds.group(n=self._mainGrpNameF(self.newName[0]), em=True)
        #
        cmds.parent(self.newCtrlGrpList, self.mainGrp)

    def ctrlParentF(self):
        thGrpParentF(self.newCtrlList, True, self.grpLayout, isFreeParent=True)


class ThMultipleControl:
    def __init__(self, ctrlList, objs):
        """多個控制多個.
        :type ctrlList: list
        :type objs: list
        """
        self.ctrlList = ctrlList
        self.objs = objs

    def appParentF(self):
        """parent"""
        for i, ctrl in enumerate(self.ctrlList):
            cmds.parent(self.objs[i], ctrl)

    def appConnectF(self, useTrsBool):
        """connect.
        :type useTrsBool: list
            [bool, bool, bool]
        """
        attrList = []
        for i, attr in enumerate(['t', 'r', 's']):
            if useTrsBool[i]:
                attrList.append(attr)
        #
        for i, ctrl in enumerate(self.ctrlList):
            for attr in attrList:
                cmds.connectAttr(f'{ctrl}.{attr}', f'{self.objs[i]}.{attr}')

    def appConstrainF(self, useTrsBool, isConnScale=False):
        """constrain.
        :type useTrsBool: list
            [bool, bool, bool]
        """
        for obj, ctrl in zip(self.objs, self.ctrlList):
            if useTrsBool[0] and useTrsBool[1]:
                cmds.parentConstraint([ctrl, obj], mo=True, weight=1)
            elif useTrsBool[0]:
                cmds.pointConstraint([ctrl, obj], mo=True, weight=1)
            elif useTrsBool[1]:
                cmds.orientConstraint([ctrl, obj], offset=[0, 0, 0], weight=1)
            #
            if useTrsBool[2]:
                if isConnScale:
                    cmds.connectAttr(f'{ctrl}.s', f'{obj}.s', f=True)
                else:
                    cmds.scaleConstraint([ctrl, obj], offset=[1, 1, 1], weight=1)


class ThAnimKeyChangeType:
    def __init__(self, objs, mainCtrlAttr, keyAttrs, startTime, endTime):
        """動畫轉 driven key.
        :type objs: list
        :type mainCtrlAttr: str
        :type keyAttrs: list
        :type startTime: int
        :type endTime: int
        """
        self.objs = objs
        self.mainCtrlAttr = mainCtrlAttr
        self.keyAttrs = keyAttrs
        self.startTime = startTime
        self.endTime = endTime
        #
        self.totalTimr = None  # 時間總長
        self.inKeyAttrDict = {}  # 有 key 的 attr
        self.frameDataDict = {}  # 保存每個時間上的物件屬性數據

    def toDrivenKeyF(self):
        # 清理 key
        cmds.delete(self.objs, sc=True, uac=False, hi=False, cp=False, s=False)
        # 時間總長
        self.totalTimr = int(self.endTime - self.startTime)
        # 篩選有 key 的屬性
        animNodeList = self._getKeyAttrsF()
        # 保存數據
        self._saveFrameDataF()
        # 刪除所有 key
        cmds.delete(animNodeList)
        # 設置 key
        self._setKeyF()
        #
        cmds.select(self.mainCtrlAttr.split('.')[0])

    def _getKeyAttrsF(self):
        """找每個物件中有設置 key 的 attr
            {obj: [attr,...],...}
        """
        animNodeList = []
        for obj in self.objs:
            # 如果沒有輸入要轉 key 的屬性
            # 就搜尋該物件屬性列表
            attrList = []
            if self.keyAttrs:
                attrList = self.keyAttrs
            else:
                attrList = cmds.listAttr(obj, k=True, u=True, m=True)
            # 篩選有 key 的屬性
            attr_ = []
            for attr in attrList:
                keyNode = cmds.listConnections(obj + '.' + attr, c=False)
                if keyNode:
                    type = cmds.nodeType(keyNode[0])
                    if type == 'animCurveTA' or type == 'animCurveTL' or type == 'animCurveTU':
                        attr_.append(attr)
                        animNodeList.append(keyNode[0])
            if attr_:
                self.inKeyAttrDict[obj] = attr_
        return animNodeList

    def _saveFrameDataF(self):
        """保存每個時間上的物件屬性數據.
            {frame: {obj: {attr: data, ...}, ...}, ...}
        """
        for frame in range(self.totalTimr):
            # 設置 frame
            offset = self.startTime + frame
            cmds.currentTime(offset)
            # 保存數據
            objAttrData = {}
            for obj in self.inKeyAttrDict:
                attrData = {}
                for attr in self.inKeyAttrDict[obj]:
                    attrData[attr] = cmds.getAttr(obj + '.' + attr)
                objAttrData[obj] = attrData
            self.frameDataDict[offset] = objAttrData

    def _setKeyF(self):
        """設定 DrivenKey"""
        # key attr list
        keyAttrList = []
        for obj in self.inKeyAttrDict:
            for attr in self.inKeyAttrDict[obj]:
                keyAttrList.append(obj + '.' + attr)
        #
        for frame in self.frameDataDict:
            # 設定控制參數
            cmds.setAttr(self.mainCtrlAttr, frame)
            # 設定物件參數
            for obj in self.frameDataDict[frame]:
                for attr in self.frameDataDict[frame][obj]:
                    cmds.setAttr(obj + '.' + attr, self.frameDataDict[frame][obj][attr])
            #
            cmds.setDrivenKeyframe(
                keyAttrList, cd=self.mainCtrlAttr, itt='linear', ott='linear')


class ThSaveObjsAttrData:
    def __init__(self, objs=None, attrList=None, data=None):
        """保存物件屬性及數據"""
        self.objs = objs
        self.attrList = attrList if attrList else []
        self.data = data if data else []
        # 如果輸入的 data 是 dict 就轉為 list（舊版資料格式）
        if type(data) is dict:
            dataList = []
            for key, values in data.items():
                dataValue = []
                for attr, value in values.items():
                    dataValue.append([attr, value])
                dataList.append([key, dataValue])
            self.data = dataList

    def saveF(self):
        for obj in self.objs:
            # 讀取物件屬性列表
            if not self.attrList:
                doAttrList = cmds.listAttr(
                    obj, m=True, k=True, r=True, se=True, v=True, w=True, c=True, u=True)
            else:
                doAttrList = self.attrList
            # 如果屬性列表為空就跳過循環
            if not doAttrList:
                continue
            # 循環屬性列表
            dataAttr = []
            for attr in doAttrList:
                # message 等沒有資料值的屬性（或物件已不存在）無法 getAttr，跳過
                try:
                    value = cmds.getAttr('{}.{}'.format(obj, attr))
                except (RuntimeError, ValueError):
                    continue
                dataAttr.append([attr, value])
            dataAttr = dataAttr if dataAttr else None
            self.data.append([obj, dataAttr])

    def redoSaveF(self):
        """回到保存數據；回傳無法還原的 [[obj, attr, 原因], ...]。"""
        errorList = []
        for obj, attrValue in self.data:
            if attrValue is None:
                continue
            for attr, value in attrValue:
                try:
                    self._setAttrF(obj, attr, value)
                except RuntimeError as err:
                    errorList.append([obj, attr, str(err)])
        if errorList:
            cmds.warning('無法還原下列屬性: {}'.format(errorList))
        return errorList

    @staticmethod
    def _setAttrF(obj, attr, value):
        """str 用 type='string'；compound 攤平成多參數，其餘直接設定。"""
        nodeAttr = '{}.{}'.format(obj, attr)
        if isinstance(value, str):
            cmds.setAttr(nodeAttr, value, type='string')
        elif (isinstance(value, (list, tuple)) and value
                and isinstance(value[0], (list, tuple))):
            cmds.setAttr(nodeAttr, *value[0])
        else:
            cmds.setAttr(nodeAttr, value)

    @staticmethod
    def toNotesF(data):
        """選擇集資料（dict）轉 notes 字串；與舊版 str(dict) 逐字相同。"""
        return str(data)

    @staticmethod
    def toDataListF(saveData):
        """單一選擇集存檔資料正規化為 list；支援舊版 dict 形狀。"""
        if isinstance(saveData, dict):
            return [[obj, [[attr, value] for attr, value in (values or {}).items()]]
                    for obj, values in saveData.items()]
        if not isinstance(saveData, (list, tuple)):
            raise ValueError('選擇集資料格式錯誤（應為 list 或 dict）：{!r}'.format(saveData))
        dataList = []
        for item in saveData:
            if not isinstance(item, (list, tuple)) or len(item) != 2:
                raise ValueError('選擇集單筆資料格式錯誤（應為 [物件, 屬性]）：{!r}'.format(item))
            dataList.append([item[0], item[1]])
        return dataList

    @staticmethod
    def fromNotesF(notesText):
        """notes 字串轉回選擇集 dict；只接受 Python literal，並相容舊格式。"""
        import ast
        if notesText is None or not str(notesText).strip():
            return {}
        try:
            data = ast.literal_eval(notesText)
        except (ValueError, SyntaxError) as err:
            raise ValueError('選擇集資料無法解析（不是 Python literal）：{}'.format(err))
        if not isinstance(data, dict):
            raise ValueError('選擇集資料格式錯誤（應為 dict）：{!r}'.format(data))
        setsData = {}
        for key, value in data.items():
            if isinstance(key, bool) or not isinstance(key, int):
                raise ValueError('選擇集 ID 格式錯誤（應為 int）：{!r}'.format(key))
            if not isinstance(value, (list, tuple)) or len(value) != 2:
                raise ValueError('選擇集資料格式錯誤（應為 [資料, 標籤]）：{!r}'.format(value))
            setsData[key] = [ThSaveObjsAttrData.toDataListF(value[0]), value[1]]
        return setsData

    @staticmethod
    def saveToNodeF(sysName, data):
        """把選擇集資料寫入 sysName.notes；節點或 notes 屬性不存在時建立。"""
        if not cmds.objExists(sysName):
            cmds.group(em=True, n=sysName)
        if not cmds.attributeQuery('notes', node=sysName, exists=True):
            cmds.addAttr(sysName, sn='nts', ln='notes', dt='string')
        cmds.setAttr(
            sysName + '.notes', ThSaveObjsAttrData.toNotesF(data), type='string')

    @staticmethod
    def loadFromNodeF(sysName):
        """讀回 sysName.notes 的選擇集資料；節點或屬性不存在時回傳 {}。"""
        if not sysName or not cmds.objExists(sysName):
            return {}
        if not cmds.attributeQuery('notes', node=sysName, exists=True):
            return {}
        return ThSaveObjsAttrData.fromNotesF(cmds.getAttr(sysName + '.notes'))


class ThDistanceSoftLocator:
    def __init__(
        self, objs, name='th', createSoft=True, quantitySoft=1, modeSoft='zipper', default=0,
        connAttr=None, excludeEnd=False):
        """依據距離創建 soft locator.
        :type objs: list
        :type name: str
        :type createSoft: bool
        :type quantitySoft: int
        :type modeSoft: str  'zipper' | 'pipe'
        :type default: int
        :type connAttr: list  [attr] | None
        :type excludeEnd: bool  是否排除列表最後一個物件
        """
        self.objs = objs  # 選擇物件列表
        self.name = name  # 命名
        self.createSoft = createSoft  # 是否創建 soft
        self.quantitySoft = quantitySoft  # 創建 soft 數量
        self.modeSoft = modeSoft  # 創建模式
        self.default = default  # 初始值
        self.connAttr = connAttr  # 與物件連接
        self.excludeEnd = excludeEnd
        self.ifGetDis = True if len(objs) > 1 else False
        # app
        self.createF()

    def createF(self):
        # 創建主要 group
        self._createGrpF()
        # 讀取距離
        self._getDistanceF()
        # 創建 curve
        self._createCurveF()
        # 創建 locator
        self._creatrLocatorF()
        # 創建 soft
        if self.createSoft:
            self._createSoftF()
        # 是否連接控制器
        if self.connAttr:
            self._connectF()
        # 設置初始值
        cmds.setAttr(self.curve + '.ty', self.default)

    def _getDistanceF(self):
        """測量每個物件之間的距離."""
        self.lenList = []
        if self.ifGetDis:
            # 創建距離測量結點
            dds = cmds.createNode('distanceDimShape')
            ddsTr = cmds.listRelatives(dds, p=True, f=True)
            xyz = cmds.xform(self.objs[0], q=True, ws=True, t=True)
            cmds.setAttr(dds + '.startPoint', xyz[0], xyz[1], xyz[2])
            # 讀取距離
            for i in range(1, len(self.objs)):
                xyz = cmds.xform(self.objs[i], q=True, ws=True, t=True)
                if i % 2:
                    cmds.setAttr(dds + '.endPoint', xyz[0], xyz[1], xyz[2])
                else:
                    cmds.setAttr(dds + '.startPoint', xyz[0], xyz[1], xyz[2])
                #
                distance = cmds.getAttr(dds + '.distance')
                self.lenList.append(distance)
            cmds.delete(ddsTr)

    def _createGrpF(self):
        """創建主要 group"""
        if not cmds.objExists('def'):
            cmds.group(em=True, n='def')
        if not cmds.objExists('DSL_system_grp'):
            cmds.group(em=True, n='DSL_system_grp')
            cmds.parent('DSL_system_grp', 'def')
            cmds.hide('DSL_system_grp')
        self.mainGrp = cmds.group(n=self.name + '_DSL_grp#', em=True)
        cmds.parent(self.mainGrp, 'DSL_system_grp')

    def _createCurveF(self):
        """創建 curve"""
        # 計算總長度
        max = sum(self.lenList)
        # 加上總長度
        allLenList = copy.copy(self.lenList)
        if self.ifGetDis:
            allLenList.insert(0, max)
            allLenList.append(max)
        else:
            allLenList = [1, 1]
        # 轉換疊加長度
        addAllLenList = []
        add = 0
        for n in allLenList:
            add += n
            addAllLenList.append(add)
        # 產生座標列表
        move_ = [[n, 0, 0] for n in addAllLenList]
        # 增加初始座標
        move_.insert(0, [0, 0, 0])
        # create curve
        self.curve = cmds.curve(d=1, p=move_, n=self.name + '_DSL_curve#')
        self.curveShape = cmds.listRelatives(self.curve, ad=True)[0]
        #
        cmds.parent(self.curve, self.mainGrp)
        # 計算總長度
        self.maxAll = max * 3 if self.ifGetDis else 2

    def _creatrLocatorF(self):
        """創建 locator"""
        loGrp = cmds.group(n=self.name + '_DSL_locator_grp#', em=True)
        cmds.parent(loGrp, self.mainGrp)
        # 是否排除列表最後一個物件
        appLen = len(self.objs) if self.excludeEnd else len(self.objs) + 1
        self.locatorList = []
        for i in range(1, appLen):
            # 創建曲線測量結點
            poci = cmds.createNode(
                'pointOnCurveInfo', n='{0}_pointOnCurveInfo{1}_#'.format(self.name, i))
            # 設置位置
            cmds.setAttr(poci + '.parameter', i)
            # 關聯 curve
            cmds.connectAttr(self.curveShape + '.worldSpace[0]', poci + '.inputCurve')
            # 創建 locator
            lo = cmds.spaceLocator(n='{0}_DSL_locator{1}_#'.format(self.name, i))[0]
            self.locatorList.append(lo)
            # 關聯 locator
            cmds.connectAttr(poci + '.position', lo + '.translate')
            #
            cmds.parent(lo, loGrp)

    def _createSoftF(self):
        """創建 soft"""
        self.softNode = []
        for i in range(self.quantitySoft):
            self.softNode.append(cmds.softMod(self.curve, n=self.name + '_DSL_soft#'))
            cmds.parent(self.softNode[i][1], self.mainGrp)
            # 設定 soft 軸心
            cmds.setAttr(self.softNode[i][1] + '.scalePivot', 0, 0, 0)
            cmds.setAttr(self.softNode[i][1] + '.rotatePivot', 0, 0, 0)
            # 設定權重軸心
            cmds.setAttr(self.softNode[i][0] + '.falloffCenter', 0, 0, 0)
            # 設定顯示軸心
            cmds.setAttr(self.softNode[i][1] + 'Shape.origin', 0, 0, 0)
            # 設置最大影響範圍
            cmds.setAttr(self.softNode[i][0] + '.falloffRadius', self.maxAll)
        #
        for i in range(self.quantitySoft):
            # 添加屬性
            cmds.addAttr(self.softNode[i][1], ln='follow', at='double', min=0, max=10, dv=0, k=True)
            cmds.addAttr(
                self.softNode[i][1], ln='offset1', at='double', min=0, max=10, dv=0, k=True)
            cmds.addAttr(
                self.softNode[i][1], ln='offset2', at='double', min=0, max=10, dv=0, k=True)
            cmds.addAttr(
                self.softNode[i][1], ln='floatValue1', at='double', min=0, max=1, dv=1, k=True)
            cmds.addAttr(
                self.softNode[i][1], ln='floatValue2', at='double', min=0, max=1, dv=0, k=True)
            moveDataStart = 0.6667 if self.ifGetDis else .5
            moveDataEnd = 0.16665 if self.ifGetDis else .25
            ex = '''\
{node}.falloffCurve[0].falloffCurve_Position = clamp(0, 1, ((({ctrl}.follow / 10) * {start}) + {end}) - ({end} * (1 - ({ctrl}.offset1 / 10.2))));
{node}.falloffCurve[1].falloffCurve_Position = clamp(0, 1, ((({ctrl}.follow / 10) * {start}) + {end}) + ({end} * (1 - ({ctrl}.offset2 / 10.2))));
'''
            ex = ex.format(
                node=self.softNode[i][0], ctrl=self.softNode[i][1], start=moveDataStart,
                end=moveDataEnd)
            cmds.expression(s=ex, n=self.name + '_DSL_EX#')
            #
            cmds.connectAttr(
                self.softNode[i][1] + '.floatValue1',
                self.softNode[i][0] + '.falloffCurve[0].falloffCurve_FloatValue')
            cmds.connectAttr(
                self.softNode[i][1] + '.floatValue2',
                self.softNode[i][0] + '.falloffCurve[1].falloffCurve_FloatValue')
            # 設定 soft ty follow
            cmds.setAttr(self.softNode[i][1] + '.ty', 1)
            if self.modeSoft == 'pipe':
                ex = '{} = ({}/2)+({}/2)'.format(
                    self.softNode[i][0] + '.falloffCurve[2].falloffCurve_Position',
                    self.softNode[i][0] + '.falloffCurve[0].falloffCurve_Position',
                    self.softNode[i][0] + '.falloffCurve[1].falloffCurve_Position')
                cmds.expression(s=ex, n=self.name + '_DSL_EX#')
                #
                cmds.setAttr(self.softNode[i][0] + '.falloffCurve[2].falloffCurve_Interp', 2)
                cmds.setAttr(self.softNode[i][0] + '.falloffCurve[2].falloffCurve_FloatValue', 1)
                #
                cmds.setAttr(self.softNode[i][1] + '.floatValue1', 0)
        cmds.select([n[1] for n in self.softNode], r=True)

    def _connectF(self):
        """與控制器連接"""
        for i, lo in enumerate(self.locatorList):
            for attr in self.connAttr:
                cmds.connectAttr(lo + '.ty', f'{self.objs[i]}.{attr}')


class ThCurveCreateJoint:
    def __init__(
        self, curve, quantity, name='new', isAdsorption=False, isParent=True,
        tangentAim=(0, 1, 0)):
        """依據 curve create joint.
        :type curve: list
        :type name: str
        :type quantity: int
        :type isAdsorption: bool
        :type isParent: bool
        :rtype: list
        """
        self.curve = curve
        self.quantity = quantity
        self.name = name
        self.isAdsorption = isAdsorption
        self.isParent = isParent
        self.tangentAim = tangentAim
        #
        self.jointListAll = []
        #
        self.createF()

    def createF(self):
        for n in self.curve:
            self.jointListAll.extend(self._ikhF(n))
        cmds.select(self.jointListAll, r=True)
        return self.jointListAll

    def _ikhF(self, curve):
        # 創建 ikh
        cmds.select(cl=True)
        ikhJoint1 = cmds.joint()
        ikhJoint2 = cmds.joint(p=[.5, 0, 0])
        cmds.ikHandle(
            sol='ikSplineSolver', ccv=False, pcv=False, n="cc_ikSplineSolver", sj=ikhJoint1,
            ee=ikhJoint2, c=curve)
        # 判斷是否為閉合曲線
        open = cmds.getAttr(curve + '.form')
        openClose = 0 if open else 1
        # 查找最大值
        maxVertex = cmds.getAttr(curve + '.maxValue')
        addTime = maxVertex / (self.quantity - openClose)
        # 複製 joint
        time = 0
        jointList = []
        for i in range(self.quantity):
            # 設置 offset
            cmds.setAttr('cc_ikSplineSolver.offset', time)
            # 讀取位置
            xyz = cmds.xform(ikhJoint1, q=True, ws=True, t=True)
            # 創建 joint
            cmds.select(cl=True)
            newJoint = cmds.joint(n=self.name + '_joint#', p=xyz)
            time += addTime
            jointList.append(newJoint)
        # 是否 吸附曲線
        if self.isAdsorption:
            ThAdsorptionObj(
                objs=jointList, main=curve, mode='tangent', ifFreeze=True,
                tangentAim=self.tangentAim)
        # 是否 parent
        if self.isParent:
            thGrpParentF(jointList, False)
        # 刪除 ikh
        cmds.delete(ikhJoint1)
        return jointList



# ————————————————————————————————————————————————————————————————————————————————
# main

def thGetParentMainWindowF():
    """獲取主要框架名稱"""
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QtWidgets.QMainWindow)


class ThInitUi:
    preferences = {}  # 給預設值，避免未定義

    @staticmethod
    def highDpF():
        # 這些屬性建議在 QApplication 建立前設定
        # 雖然 Qt6 預設開啟 (AA_UseHighDpiPixmaps 已被棄用且預設為 True)，
        # 但手動指定 PassThrough 政策仍是好的做法
        if hasattr(QtCore.Qt, 'HighDpiScaleFactorRoundingPolicy'):
            QtWidgets.QApplication.setHighDpiScaleFactorRoundingPolicy(
                QtCore.Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)

    @classmethod
    def _loadPreferencesF(cls):
        path = thGetResourcePathF('files', 'json', 'preferences.json')
        if os.path.isfile(path):
            with open(path, 'r', encoding='utf-8') as file:
                cls.preferences = json.load(file)
        else:
            # 處理找不到檔案的情況，例如給預設值
            cls.preferences = {'UI Size': 1, 'Lang': 'zh_TW'}

    @classmethod
    def initDataF(cls):
        # 加載字形
        QtGui.QFontDatabase.addApplicationFont(
            thGetResourcePathF('files', 'font', 'NotoSansTC-VF.ttf'))
        # 加載偏好設定
        cls._loadPreferencesF()
        # 設定 UI 大小
        ThUiConfig.setPxSizeF(cls.preferences['UI Size'])
        # 設定語言
        ThLanguage.setLanguageF(cls.preferences['Lang'])



