# -*- coding:utf-8 -*-
"""髮片轉曲線 UI 安裝檔（Maya 2024–2027）。

怎麼用
------
1. 把整個 ``ThRigTools`` 資料夾放到要用的電腦上（路徑不拘）。
2. 用滑鼠把這個 ``install_hairCard2Curve.py`` **拖進 Maya 視窗**，或直接拉進
   Script Editor 執行。
3. 目前 shelf 分頁會多一顆 ``HairCard2Curve`` 按鈕，按下去就是髮片轉曲線視窗。

移除
----
執行::

    import sys
    sys.path.insert(0, r"<ThRigTools 路徑>")
    import install_hairCard2Curve as inst
    inst.thRemoveMenusF()

或在 Script Editor 直接跑本檔的 ``thRemoveMenusF()``。

注意
----
* 只加／刪 shelf 按鈕，不動場景、不改 install.py 等既有安裝檔。
* 這支工具不需要 ThUiMain；轉換本身是場景操作（建群組、建曲線），
  按鈕只是開視窗。
"""

import os

import maya.cmds as cmds
import maya.mel as mel

SHELF_LABEL = 'HairCard2Curve'
SHELF_ANNOTATION = 'Hair Card 2 Curve'
SHELF_OVERLAY = 'HC'

try:
    # 拖進 Maya 或從檔案執行時都有 __file__
    TH_TOOLS_FILE_PATH = os.path.dirname(os.path.abspath(__file__))
except NameError:  # pragma: no cover - 貼進 Script Editor 時才會走到
    TH_TOOLS_FILE_PATH = os.path.abspath(os.getcwd())

TH_TOOLS_FILE_PATH = TH_TOOLS_FILE_PATH.replace('\\', '/')
UI_MODULE = 'thRigToolsFiles.thHairCard2CurveUI'
CORE_MODULE = 'thRigToolsFiles.thHairCard2Curve'


def thGetIconPathF():
    """工具的 shelf 圖示；找不到就回空字串（Maya 會用預設圖示）。"""
    path = '%s/thRigToolsFiles/files/icons/icon.png' % TH_TOOLS_FILE_PATH
    return path if os.path.exists(path) else ''


def thGetCommandF():
    """shelf 按鈕要執行的 Python：清掉舊模組實例、重開視窗。"""
    return '''\
import sys
TOOLS = r"{tools}"
if TOOLS not in sys.path:
    sys.path.insert(0, TOOLS)
import maya.cmds as cmds
# 1) 先關掉所有髮片轉曲線視窗（含舊版模組開的），避免重載後還看到舊介面
try:
    from PySide6 import QtWidgets as _qt
except ImportError:
    from PySide2 import QtWidgets as _qt
_app = _qt.QApplication.instance()
if _app is not None:
    for _w in list(_app.topLevelWidgets()):
        try:
            if _w.windowTitle().startswith('Hair Card 2 Curve'):
                _w.close()
                _w.deleteLater()
        except Exception:
            pass
# 2) 連**核心模組**一起清：只清 UI 的話，核心還是快取裡的舊版（改程式卻沒生效就是這樣）
for _name in [n for n in list(sys.modules)
              if n == "{module}" or n.startswith("{module}.")
              or n == "{core}" or n.startswith("{core}.")]:
    sys.modules.pop(_name, None)
# 3) 父套件上的舊屬性也要清：sys.modules 刪了、但 thRigToolsFiles 上還掛著舊模組時，
#    UI 的「from . import 核心」會拿到舊的那一份（實測：印出的版本是新的、UI 跑舊核心）
try:
    _pkg = __import__('thRigToolsFiles')
    for _mod in ("{module}", "{core}"):
        _attr = _mod.rsplit('.', 1)[-1]
        if getattr(_pkg, _attr, None) is not None:
            delattr(_pkg, _attr)
except Exception:
    pass
import {module} as h2cUi
import {core} as _h2c
print('[HairCard2Curve] 已載入 v%s（%s）' % (getattr(_h2c, '__version__', '?'), _h2c.__file__))
cmds.thHairCard2CurveUi = h2cUi.thShowHairCard2CurveWindowF()
'''.format(tools=TH_TOOLS_FILE_PATH, module=UI_MODULE, core=CORE_MODULE)


def thCheckFilesF():
    """安裝前檢查檔案在不在；缺檔就丟 IOError，不要裝一半。"""
    required = [
        'thRigToolsFiles/thHairCard2CurveUI.py',
        'thRigToolsFiles/thHairCard2Curve.py',
        'thRigToolsFiles/rig/ui/widgets.py',
    ]
    missing = [name for name in required
               if not os.path.exists('%s/%s' % (TH_TOOLS_FILE_PATH, name))]
    if missing:
        raise IOError('ThRigTools 檔案不完整，缺少：%s\n目前路徑：%s' % (
            ', '.join(missing), TH_TOOLS_FILE_PATH))
    return True


def _findShelfButtonsF():
    """回傳目前所有分頁裡、annotation 相同的 shelfButton。"""
    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    found = []
    for tab in cmds.tabLayout(shelf, q=True, childArray=True) or []:
        for child in cmds.shelfLayout(tab, q=True, childArray=True) or []:
            try:
                if cmds.objectType(child) != 'shelfButton':
                    continue
                if cmds.shelfButton(child, q=True, annotation=True) == SHELF_ANNOTATION:
                    found.append(child)
            except RuntimeError:
                continue
    return found


def thAddMenusF():
    """在目前 shelf 分頁加一顆按鈕；重複執行會先移除舊的再加，不會疊。"""
    thCheckFilesF()
    for old in _findShelfButtonsF():
        cmds.deleteUI(old)

    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    parent = cmds.tabLayout(shelf, query=True, selectTab=True)
    kwargs = dict(
        command=thGetCommandF(),
        annotation=SHELF_ANNOTATION,
        sourceType='Python',
        imageOverlayLabel=SHELF_OVERLAY,
        parent=parent,
        label=SHELF_LABEL)
    icon = thGetIconPathF()
    if icon:
        kwargs['image'] = icon
        kwargs['image1'] = icon
    cmds.shelfButton(**kwargs)
    print('[HairCard2Curve] 已安裝：shelf 按鈕「%s」→ %s' % (SHELF_LABEL, parent))
    print('[HairCard2Curve] 工具路徑：%s' % TH_TOOLS_FILE_PATH)
    return True


def thRemoveMenusF():
    """移除所有 HairCard2Curve shelf 按鈕；回傳刪掉幾顆。"""
    buttons = _findShelfButtonsF()
    for button in buttons:
        cmds.deleteUI(button)
    print('[HairCard2Curve] 已移除 %d 顆 shelf 按鈕。' % len(buttons))
    return len(buttons)


def onMayaDroppedPythonFile(*args, **kwargs):
    """拖檔進 Maya 視窗時的入口（Maya 2017 Update 3 以後支援）。"""
    thAddMenusF()


if __name__ == '__main__':
    thAddMenusF()
