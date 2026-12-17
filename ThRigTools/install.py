# -*- coding:utf-8 -*-

import os
import sys
import maya.cmds as cmds
import maya.mel as mel

# ————————————————————————————————————————————————————————————————————————————————
# global

# 主工具 + 五支內建工具的核心／UI 模組（清除 sys.modules 與父套件屬性用）
_TH_INTERNAL_TOOLS = (
    'thRigToolsFiles.i18n',
    'thRigToolsFiles.thHairCard2Curve',
    'thRigToolsFiles.thHairCard2CurveUI',
    'thRigToolsFiles.thCurveCVSmooth',
    'thRigToolsFiles.thCurveCVSmoothUI',
    'thRigToolsFiles.thXGenGuideFix',
    'thRigToolsFiles.thXGenGuideFixUI',
    'thRigToolsFiles.thTimeFrameConvert',
    'thRigToolsFiles.thTimeFrameConvertUI',
    'thRigToolsFiles.thTentacleSpring',
    'thRigToolsFiles.thTentacleSpringUI',
    'thRigToolsFiles.thTentacleWave',
    'thRigToolsFiles.thTentacleWaveUI',
)


def _resolveToolsPathF():
    """回傳 ThRigTools 絕對路徑（正斜線）；無 __file__ 時驗證 cwd 真的是 repo。"""
    try:
        installFile = os.path.abspath(__file__)
    except NameError:  # 貼進 Script Editor 執行時沒有 __file__，退回目前工作目錄
        installFile = os.path.join(os.path.abspath(os.getcwd()), 'install.py')
    toolsPath = os.path.dirname(installFile)
    marker = os.path.join(toolsPath, 'thRigToolsFiles', 'rig', '__init__.py')
    if not os.path.isfile(marker):
        raise IOError(
            '[TH RIG TOOLS] 找不到工具資料夾：%s（缺少 %s）。'
            '若在 Script Editor 以 exec 執行，請先將工作目錄切到 <repo>/ThRigTools，'
            '或以 __file__ 指定 install.py 的完整路徑。'
            % (toolsPath.replace('\\', '/'), marker.replace('\\', '/')))
    return toolsPath.replace('\\', '/')


TH_TOOLS_FILE_PATH = _resolveToolsPathF()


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


def _closeOldWindowsF():
    """安全關閉舊主視窗與獨立工具視窗；任何關閉錯誤都不中斷重新載入。"""
    for attr in ('thMainUiInstance', 'thLogoUiInstance'):
        if hasattr(cmds, attr):
            try:
                instance = getattr(cmds, attr)
                instance.close()
                instance.deleteLater()
            except Exception:
                pass
    # 主工具現在內嵌五支工具：先關掉舊獨立視窗（不動 shelf 按鈕）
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
                                           'Hair Card 2 Curve', 'Curve CV Smooth',
                                           'XGen Guide Fix', 'Time Frame Convert'))):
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


def _clearTranslationsF():
    """在刪除模組前，先把記憶體中的 i18n 狀態重設回預設並清掉綁定。"""
    try:
        i18nModule = sys.modules.get('thRigToolsFiles.i18n')
        if i18nModule is not None:
            i18nModule.ThI18n.resetInstanceF()
            clearBindingsF = getattr(i18nModule, 'clearBindingsF', None)
            if callable(clearBindingsF):
                clearBindingsF()
    except Exception as e:
        print(f"清理語言失敗: {e}")


def _clearModuleCacheF():
    """強制清除主工具與五支內建工具的核心／UI 模組與父套件殘留屬性。"""
    for mod in list(sys.modules.keys()):
        if mod.startswith('thRigToolsFiles.rig'):
            sys.modules.pop(mod, None)
            continue
        for _prefix in _TH_INTERNAL_TOOLS:
            if mod == _prefix or mod.startswith(_prefix + '.'):
                sys.modules.pop(mod, None)
                break
    # 父套件上的舊模組屬性也清掉（避免 from . import 拿到舊模組）
    try:
        _pkg = __import__('thRigToolsFiles')
        for _fullName in _TH_INTERNAL_TOOLS + ('rig',):
            _mod = _fullName.rsplit('.', 1)[-1] if '.' in _fullName else _fullName
            if getattr(_pkg, _mod, None) is not None:
                delattr(_pkg, _mod)
    except Exception:
        pass


def thReloadToolsF():
    """關舊窗 → 清翻譯 → 清模組快取 → 從磁碟重載 rig → 開新的主工具視窗。"""
    if not os.path.exists(TH_TOOLS_FILE_PATH):
        raise IOError(f'Cannot find: {TH_TOOLS_FILE_PATH}')
    if TH_TOOLS_FILE_PATH not in sys.path:
        sys.path.insert(0, TH_TOOLS_FILE_PATH)
    _closeOldWindowsF()
    _clearTranslationsF()
    _clearModuleCacheF()
    try:
        import thRigToolsFiles.rig as rigModule
    except Exception as e:
        print(f'[TH RIG TOOLS] 重新載入失敗：{e}')
        raise
    print('[TH RIG TOOLS] 已載入 %s（mtime %s）' % (
        rigModule.__file__,
        __import__('os').path.getmtime(rigModule.__file__)))
    # 顯示 UI
    rigModule.ThInitUi.initDataF()
    # 將視窗實例動態註冊到 cmds 模組屬性上，避免被 GC 回收
    cmds.thMainUiInstance = rigModule.ThUiMain()
    cmds.thMainUiInstance.show()
    #
    cmds.thLogoUiInstance = rigModule.ThUiLogoShow()
    cmds.thLogoUiInstance.show()


def thAddMenusF():
    iconPath = f'{TH_TOOLS_FILE_PATH}/thRigToolsFiles/files/icons/icon.png'
    # 重複執行不會疊按鈕：先把同一支工具的舊按鈕刪掉（用命令內容辨識，不會動到別支）
    for _old in _findShelfButtonsF('thRigToolsFiles.rig'):
        cmds.deleteUI(_old)
    command = f'''\
import os
import sys
# thRigToolsFiles.rig (marker used by install.py shelf-button dedupe)
TH_TOOLS_FILE_PATH = '{TH_TOOLS_FILE_PATH}'
TH_TOOLS_INSTALL_FILE = TH_TOOLS_FILE_PATH + '/install.py'
#
if not os.path.exists(TH_TOOLS_FILE_PATH):
    raise IOError(f'Cannot find: {{TH_TOOLS_FILE_PATH}}')
if not os.path.isfile(TH_TOOLS_INSTALL_FILE):
    raise IOError(f'Cannot find: {{TH_TOOLS_INSTALL_FILE}}')
if TH_TOOLS_FILE_PATH not in sys.path:
    sys.path.insert(0, TH_TOOLS_FILE_PATH)
# 每次都從磁碟重新讀 install.py，不依賴 sys.modules 裡可能過期的 install/helper 模組
with open(TH_TOOLS_INSTALL_FILE, encoding='utf-8') as _thInstallFile:
    _thInstallSource = _thInstallFile.read()
_thInstallNamespace = {{'__name__': '_thRigToolsShelfReload',
                       '__file__': TH_TOOLS_INSTALL_FILE}}
exec(compile(_thInstallSource, TH_TOOLS_INSTALL_FILE, 'exec'), _thInstallNamespace)
_thInstallNamespace['thReloadToolsF']()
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


_TH_INSTALL_RAN = False


def thInstallF():
    """更新 shelf 按鈕並立即重新載入工具；同一次執行內只跑一次，避免拖放重複觸發。"""
    global _TH_INSTALL_RAN
    if _TH_INSTALL_RAN:
        return
    _TH_INSTALL_RAN = True
    thAddMenusF()
    thReloadToolsF()


def onMayaDroppedPythonFile(*args, **kwargs):
    """僅從 Maya 2017 Update 3 開始支持此功能"""
    thInstallF()


# ————————————————————————————————————————————————————————————————————————————————
# apply

_TH_INSTALL_RAN = False

if __name__ == '__main__':
    thInstallF()
