# -*- coding:utf-8 -*-
"""Maya GUI 啟動、Qt 綁定與舊系統訊息介面。"""
import datetime
import io
import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from functools import partial, wraps

from ._progress_api import _useProgressF
from ._ui_exports import GUI_EXPORTS as _GUI_EXPORTS
from ._boot import ThI18n, thGetResourcePathF, tr
from .. import th_theme as _th_theme
from ..preferences import readPreferencesF, writePreferenceF
from ..i18n import (
    bindText,
    setKeyText,
    bindCallback,
    unbindWidget,
    addTrItem,
    addLabelItem,
    isTrKeyF,
    setItemKeyText,
    registerTrWidget,
    thTrWidgetF,
    thTrLabelF,
    thTrGroupBoxF,
    thTrCheckBoxF,
    thTrRadioButtonF,
    thTrListItemF,
)

import maya.OpenMayaUI as omui
from maya.app.general.mayaMixin import MayaQWidgetDockableMixin

try:
    from PySide6 import QtGui, QtCore, QtWidgets
    from shiboken6 import wrapInstance  # 將Qt的C++對象包裝成Python對象
except ImportError:  # pragma: no cover - Maya 2024 及以前
    from PySide2 import QtGui, QtCore, QtWidgets
    from shiboken2 import wrapInstance


__all__ = _GUI_EXPORTS['._host_ui']


class ThUiConfig:
    """
    GUI 設定類別。
    包含 GUI 大小、QSS 設定的功能。
    """

    pxSize = 1
    defaultFontSize = 12
    minFontSize = 10
    maxFontSize = 20
    fontSize = defaultFontSize
    fontPreferenceKey = 'Font Size'

    # 屬性列標籤（ThUiFieldLabel）的預設欄寬；實際像素＝此值 * pxSize。
    # 表單式版面（ThUiFormLayout）由 Qt 依最寬標籤自動決定，這裡只管手排的列。
    fieldLabelWidth = 56

    @classmethod
    def setPxSizeF(cls, pxSize=1):
        """設定像素大小"""
        cls.pxSize = pxSize

    #: 新元件的尺寸一律走這裡：值＝UI Size 1 的設計 px，回傳目前倍率的整數 px。
    #: ``pxSize = 1`` 時與原值相同，版面逐像素不變。
    @classmethod
    def pxF(cls, value):
        return int(round(float(value) * cls.pxSize))

    @classmethod
    def getQss(cls):
        # 外觀只有一份：thRigToolsFiles/files/style/th_theme.qss（縮放倍率 1）。
        # 原本這 15 KB 的 f-string 原封搬過去，這裡只依全域 pxSize 換算。
        return _th_theme.build(cls.pxSize, cls.fontSize)

    @classmethod
    def textWidthF(cls, widget, width):
        """維持設計欄寬，大字時讓數值欄有空間放入完整文字。"""
        width = cls.pxF(width)
        if cls.fontSize > cls.defaultFontSize:
            return max(width, widget.sizeHint().width())
        return width

    @classmethod
    def normalizeFontSizeF(cls, value):
        if type(value) is not int:
            return cls.defaultFontSize
        return max(cls.minFontSize, min(cls.maxFontSize, value))

    @classmethod
    def setFontSizeF(cls, value, persist=True):
        from .ui import text_size

        value = cls.normalizeFontSizeF(value)
        if value == cls.fontSize:
            return True
        if persist:
            try:
                writePreferenceF(ThI18n.instance().preferencesPath(), cls.fontPreferenceKey, value)
            except (OSError, ValueError) as exc:
                sys.stderr.write(f'[ThRigTools] {exc}\n')
                return False
            ThInitUi.preferences[cls.fontPreferenceKey] = value
        cls.fontSize = value
        text_size.refreshWindowsF(cls.getQss())
        return True

    @classmethod
    def getPalette(cls):
        """深色主題的 QPalette（給 QSS 蓋不到的原生控件）。"""
        return _th_theme.palette()

    @classmethod
    def applyThemeF(cls, widget, *, shortcuts=False):
        """把 QSS ＋ QPalette 套到自建視窗；不要傳 None（Maya 共用 QApplication）。"""
        from .ui import text_size

        _th_theme.apply(widget, cls.pxSize, cls.fontSize)
        text_size.registerWindowF(widget, shortcuts=shortcuts)
        return widget


def thGetParentMainWindowF():
    """獲取主要框架名稱"""
    pointer = omui.MQtUtil.mainWindow()
    return wrapInstance(int(pointer), QtWidgets.QMainWindow)


class _UiPreferenceSignals(QtCore.QObject):
    uiSizeSaved = QtCore.Signal()


class ThInitUi:
    preferences = {}  # 給預設值，避免未定義
    preferenceSignals = _UiPreferenceSignals()

    @classmethod
    def savedUiSizeF(cls):
        return cls.preferences.get('UI Size', 1)

    @classmethod
    def saveUiSizeF(cls, value):
        """儲存下一次開窗的倍率，保留目前生效的 pxSize。"""
        if value == cls.savedUiSizeF():
            return False
        writePreferenceF(ThI18n.instance().preferencesPath(), 'UI Size', value)
        cls.preferences['UI Size'] = value
        cls.preferenceSignals.uiSizeSaved.emit()
        return True

    @classmethod
    def _loadPreferencesF(cls):
        try:
            data = readPreferencesF(ThI18n.instance().preferencesPath())
        except (OSError, ValueError) as exc:
            sys.stderr.write(f'[ThRigTools] {exc}\n')
            data = {}
        cls.preferences = {'UI Size': 1, 'Lang': 'zh_TW', **data}
        scale = cls.preferences['UI Size']
        if type(scale) is not int or scale < 1:
            cls.preferences['UI Size'] = 1

    @classmethod
    def initDataF(cls):
        # 加載字形
        QtGui.QFontDatabase.addApplicationFont(
            thGetResourcePathF('files', 'font', 'NotoSansTC-VF.ttf'))
        # 加載偏好設定
        cls._loadPreferencesF()
        # 設定 UI 大小
        ThUiConfig.setPxSizeF(cls.preferences['UI Size'])
        ThUiConfig.setFontSizeF(cls.preferences.get(ThUiConfig.fontPreferenceKey), persist=False)
        # 設定語言（啟動時不重寫偏好檔；偏好設定 UI 切換時才會 persist）
        ThI18n.instance().setLanguage(cls.preferences['Lang'], persist=False)


def _activeMainClassF():
    mainModule = sys.modules.get(f'{__package__}.ui.main')
    return getattr(mainModule, 'ThUiMain', None)


def _guiProgressPresenterF(size):
    from .ui.progress import _presentProgressF

    return _presentProgressF(size)


def _withUiProgressF(func):
    @wraps(func)
    def wrapperF(*args, **kwargs):
        with _useProgressF(_guiProgressPresenterF):
            return func(*args, **kwargs)

    return wrapperF


def thGetSysMessageF(func=None, *, uiName='ThUiMain'):
    if func is None:
        return partial(thGetSysMessageF, uiName=uiName)

    runWithProgress = _withUiProgressF(func)

    @wraps(func)
    def wrapperF(*args, **kwargs):
        outStdout = io.StringIO()
        htmlText = None
        ret = None
        try:
            with redirect_stdout(outStdout), redirect_stderr(outStdout):
                ret = runWithProgress(*args, **kwargs)
        except Exception:
            errTrace = traceback.format_exc()
            htmlText = f'<span style="color: rgb(255,70,70); white-space: pre-wrap;">{errTrace}</span>'
            # raise  # 若需要對外拋出錯誤可以取消註解這行
        else:
            stdoutMessage = outStdout.getvalue().rstrip('\n')
            if stdoutMessage:
                htmlText = f'<span style="color: rgb(140,200,110); white-space: pre-wrap;">{stdoutMessage}</span>'
        #
        if not htmlText:
            successText = tr('rig.boot.message.execution_complete', p0=func.__name__)
            htmlText = f'<span style="color: rgb(140,200,110);">{successText}</span>'
        #
        currentTime = datetime.datetime.now().strftime("%H:%M:%S")
        htmlText = f'<span style="color: rgb(200,200,200);">[{currentTime}]: </span>{htmlText}'
        #
        try:
            # 優先從函數所在的 globals 中尋找 UI 類別 (這對於在不同環境中執行動態腳本最可靠)
            targetUi = func.__globals__.get(uiName)
            # 如果 globals 找不到，再嘗試從 sys.modules 中尋找 (處理跨模組調用)
            if not targetUi:
                targetModule = sys.modules.get(func.__module__)
                if targetModule and hasattr(targetModule, uiName):
                    targetUi = getattr(targetModule, uiName)
            #
            if targetUi is None and uiName == 'ThUiMain':
                targetUi = _activeMainClassF()
            if targetUi and hasattr(targetUi, 'instanceCls') and targetUi.instanceCls:
                targetUi.instanceCls.log.appendHtml(htmlText)
                scrollBar = targetUi.instanceCls.log.verticalScrollBar()
                scrollBar.setValue(scrollBar.maximum())
            else:
                if not targetUi and uiName != 'ThUiMain':
                    print(f"{tr('rig.boot.message.log_error_specified_ui_name_not_found_in')}{uiName}")
                # else: UI 未開啟，不輸出錯誤
        except Exception as exceptionErr:
            print(f"{tr('rig.boot.message.log_error')}{exceptionErr}")
        #
        return ret

    return wrapperF
