"""在工具自己的 widget 上更新字級與文字相關尺寸。"""

import weakref
from functools import partial

from .._host_ui import QtCore, QtGui, QtWidgets, ThUiConfig, tr

try:
    from shiboken6 import isValid
except ImportError:
    from shiboken2 import isValid


_windows = weakref.WeakSet()


def ownedWidgetsF(root):
    """停靠的工具可以是 Maya 主窗的子元件，獨立子窗各自處理。"""
    yield root
    for child in root.children():
        if isinstance(child, QtWidgets.QWidget) and not child.isWindow():
            yield from ownedWidgetsF(child)


def changeSizeF(owner, step=None):
    current = ThUiConfig.fontSize
    value = ThUiConfig.defaultFontSize if step is None else current + step
    if not ThUiConfig.setFontSizeF(value):
        QtWidgets.QToolTip.showText(
            owner.mapToGlobal(owner.rect().center()), tr('ui.text_size.save_failed'), owner)


def _activateShortcutF(windowRef, step):
    window = windowRef()
    if window is not None and isValid(window):
        changeSizeF(window, step)


def registerWindowF(window, *, shortcuts):
    if window not in _windows:
        _windows.add(window)
        if shortcuts:
            shortcutClass = getattr(QtGui, 'QShortcut', None) or QtWidgets.QShortcut
            windowRef = weakref.ref(window)
            for sequence, step in (
                    ('Ctrl++', 1), ('Ctrl+=', 1), ('Ctrl+-', -1), ('Ctrl+0', None),
                    ('Ctrl+Num++', 1), ('Ctrl+Num+-', -1), ('Ctrl+Num+0', None)):
                shortcut = shortcutClass(QtGui.QKeySequence(sequence), window)
                shortcut.setContext(QtCore.Qt.WidgetWithChildrenShortcut)
                shortcut.setAutoRepeat(False)
                shortcut.activated.connect(partial(_activateShortcutF, windowRef, step))
    if ThUiConfig.fontSize != ThUiConfig.defaultFontSize:
        refreshGeometryF(window)


def refreshGeometryF(root):
    widgets = list(ownedWidgetsF(root))
    for widget in widgets:
        widget.ensurePolished()
    for widget in widgets:
        refresh = getattr(widget, 'refreshTextGeometryF', None)
        if refresh is not None:
            refresh()
    for widget in reversed(widgets):
        layout = QtWidgets.QWidget.layout(widget)
        if layout is not None:
            layout.invalidate()
            layout.activate()
    for widget in widgets:
        fit = getattr(widget, 'fitHeightF', None)
        if fit is not None:
            fit()
    root.updateGeometry()
    fitWindow = getattr(root, 'fitTextWindowF', None)
    if fitWindow is not None:
        fitWindow()


def refreshWindowsF(qss):
    windows = []
    scrollPositions = []
    for window in tuple(_windows):
        if not isValid(window):
            _windows.discard(window)
            continue
        windows.append(window)
        scrollPositions.extend(
            (bar, bar.value())
            for widget in ownedWidgetsF(window) if isinstance(widget, QtWidgets.QAbstractScrollArea)
            for bar in (widget.horizontalScrollBar(), widget.verticalScrollBar())
        )
    # 父視窗的 QSS 也可能重新 polish 獨立子窗，等樣式全套完才量固定尺寸。
    for window in windows:
        window.setStyleSheet(qss)
    for window in windows:
        refreshGeometryF(window)
    for bar, value in scrollPositions:
        bar.setValue(value)
