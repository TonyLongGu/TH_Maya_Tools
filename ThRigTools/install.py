# -*- coding:utf-8 -*-

import os
import maya.cmds as cmds
import maya.mel as mel

# ————————————————————————————————————————————————————————————————————————————————
# global

# 獲取腳本路徑
try:
    TH_TOOLS_FILE_PATH = os.path.dirname(os.path.abspath(__file__))
except NameError:  # 貼進 Script Editor 執行時沒有 __file__，退回目前工作目錄
    TH_TOOLS_FILE_PATH = os.path.abspath(os.getcwd())
finally:
    TH_TOOLS_FILE_PATH = TH_TOOLS_FILE_PATH.replace('\\', '/')


# ————————————————————————————————————————————————————————————————————————————————
# func

def _findShelfButtonsF(marker='thRigToolsFiles.rig'):
    """回傳 command 內含 marker 的 shelfButton（用命令字串辨識，避免誤刪別支工具）。"""
    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    found = []
    for tab in cmds.tabLayout(shelf, q=True, childArray=True) or []:
        for child in cmds.shelfLayout(tab, q=True, childArray=True) or []:
            try:
                if cmds.objectType(child) != 'shelfButton':
                    continue
                command = cmds.shelfButton(child, q=True, command=True) or ''
                if marker in command:
                    found.append(child)
            except RuntimeError:
                continue
    return found


def thAddMenusF():
    iconPath = f'{TH_TOOLS_FILE_PATH}/thRigToolsFiles/files/icons/icon.png'
    # 重複執行不會疊按鈕：先把同一支工具的舊按鈕刪掉（用命令內容辨識，不會動到別支）
    for _old in _findShelfButtonsF('thRigToolsFiles.rig'):
        cmds.deleteUI(_old)
    command = f'''\
import os
import sys
import maya.cmds as cmds
#
TH_TOOLS_FILE_PATH = '{TH_TOOLS_FILE_PATH}'
# 加入路徑
if not os.path.exists(TH_TOOLS_FILE_PATH):
    raise IOError(f'Cannot find: {{TH_TOOLS_FILE_PATH}}')
#
if TH_TOOLS_FILE_PATH not in sys.path:
    sys.path.insert(0, TH_TOOLS_FILE_PATH)
# 透過 Maya 的 MQtUtil 或內建指令來確保舊視窗存在時將其安全刪除，此處改用預防 GC 閃退的持久化清理
if hasattr(cmds, "thMainUiInstance"):
    try:
        cmds.thMainUiInstance.close()
        cmds.thMainUiInstance.deleteLater()
    except:
        pass
#
if hasattr(cmds, "thLogoUiInstance"):
    try:
        cmds.thLogoUiInstance.close()
        cmds.thLogoUiInstance.deleteLater()
    except:
        pass
# 主工具現在內嵌三支外部工具：先關掉舊獨立視窗（不動 shelf 按鈕）
try:
    from PySide6 import QtWidgets as _qt
except ImportError:
    try:
        from PySide2 import QtWidgets as _qt
    except ImportError:
        _qt = None
if _qt is not None:
    _app = _qt.QApplication.instance()
    if _app is not None and hasattr(_app, 'topLevelWidgets'):
        for _w in list(_app.topLevelWidgets()):
            try:
                _title = _w.windowTitle() or ''
                if (_title.startswith(('Tentacle Wave', 'Tentacle Spring',
                                       'Hair Card 2 Curve', 'Curve CV Smooth'))):
                    # 觸手波動正在預覽時先停掉，避免關掉後計時器還在寫場景
                    try:
                        if hasattr(_w, 'toolBox') and hasattr(_w.toolBox, '_stopPreviewF'):
                            _w.toolBox._stopPreviewF(refresh=False)
                    except Exception:
                        pass
                    _w.close()
                    _w.deleteLater()
            except Exception:
                pass
# 在刪除模組前，先清理 QApplication 中的翻譯器
if 'thRigToolsFiles.rig' in sys.modules:
    try:
        sys.modules['thRigToolsFiles.rig'].ThLanguage.setLanguageF('zh_TW')
    except Exception as e:
        print(f"清理語言失敗: {{e}}")
# 強制清除模組（主工具 + 四支內建工具的核心／UI）
for mod in list(sys.modules.keys()):
    if (mod.startswith('thRigToolsFiles.rig')
            or mod in ('thRigToolsFiles.thHairCard2Curve',
                       'thRigToolsFiles.thHairCard2CurveUI',
                       'thRigToolsFiles.thCurveCVSmooth',
                       'thRigToolsFiles.thCurveCVSmoothUI',
                       'thRigToolsFiles.thTentacleSpring',
                       'thRigToolsFiles.thTentacleSpringUI',
                       'thRigToolsFiles.thTentacleWave',
                       'thRigToolsFiles.thTentacleWaveUI')
            or mod.startswith(('thRigToolsFiles.thHairCard2Curve.',
                               'thRigToolsFiles.thHairCard2CurveUI.',
                               'thRigToolsFiles.thCurveCVSmooth.',
                               'thRigToolsFiles.thCurveCVSmoothUI.',
                               'thRigToolsFiles.thTentacleSpringUI.',
                               'thRigToolsFiles.thTentacleWaveUI.'))):
        sys.modules.pop(mod, None)
# 父套件上的舊模組屬性也清掉（避免 from . import 拿到舊模組）
try:
    _pkg = __import__('thRigToolsFiles')
    for _mod in ('thHairCard2Curve', 'thHairCard2CurveUI',
                 'thCurveCVSmooth', 'thCurveCVSmoothUI',
                 'thTentacleSpring', 'thTentacleSpringUI',
                 'thTentacleWave', 'thTentacleWaveUI'):
        if getattr(_pkg, _mod, None) is not None:
            delattr(_pkg, _mod)
except Exception:
    pass
# 重新載入
import thRigToolsFiles.rig
print('[TH RIG TOOLS] 已載入 %s（mtime %s）' % (thRigToolsFiles.rig.__file__,
      __import__('os').path.getmtime(thRigToolsFiles.rig.__file__)))
# 顯示 UI
thRigToolsFiles.rig.ThInitUi.initDataF()
# 將視窗實例動態註冊到 cmds 模組屬性上，避免被 GC 回收
cmds.thMainUiInstance = thRigToolsFiles.rig.ThUiMain()
cmds.thMainUiInstance.show()
#
cmds.thLogoUiInstance = thRigToolsFiles.rig.ThUiLogoShow()
cmds.thLogoUiInstance.show()
'''
    shelf = mel.eval('$gShelfTopLevel=$gShelfTopLevel')
    parent = cmds.tabLayout(shelf, query=True, selectTab=True)
    cmds.shelfButton(
        command=command,
        annotation='TH RIG TOOLS',
        sourceType='Python',
        imageOverlayLabel='',
        image=iconPath,
        image1=iconPath,
        parent=parent)


def onMayaDroppedPythonFile(*args, **kwargs):
    """僅從 Maya 2017 Update 3 開始支持此功能"""
    thAddMenusF()


# ————————————————————————————————————————————————————————————————————————————————
# apply
if __name__ == '__main__':
    thAddMenusF()