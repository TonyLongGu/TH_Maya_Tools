# -*- coding:utf-8 -*-
"""舊進度窗與核心進度介面的 Maya GUI 轉接。"""
from contextlib import contextmanager, suppress
from types import SimpleNamespace

from .._boot import *  # noqa: F401,F403
from .._host_ui import *  # noqa: F401,F403
from .._host_ui import _activeMainClassF
from .widgets import ThUiFormLayout

class ThUiProgressBar(QtWidgets.QDialog):
    """進度條"""

    def __init__(self, size, parent=None):
        # 處理動態父級視窗
        if parent is None:
            parent = thGetParentMainWindowF()
        #
        super().__init__(parent)
        mainWindow = getattr(_activeMainClassF(), 'instanceCls', None)
        self.mainProgressBar = getattr(mainWindow, 'progressBar', None)
        self._finished = False
        self._updateMainProgress(0)
        #
        self.setWindowTitle('Progress')
        #
        width = ThUiConfig.pxF(15)
        for i in range(size):
            width += ThUiConfig.pxF(20)
        self.resize(ThUiConfig.pxF(500), width)
        #
        self.layout1 = QtWidgets.QVBoxLayout()
        self.layout1.setContentsMargins(
            ThUiConfig.pxF(10), ThUiConfig.pxF(10),
            ThUiConfig.pxF(10), ThUiConfig.pxF(10))
        self.layout1.setSpacing(2 * ThUiConfig.pxSize)
        self.setLayout(self.layout1)
        #
        self.progressList = []
        self.addProgressF(size)
        #
        ThUiConfig.applyThemeF(self)
        #
        QtWidgets.QApplication.processEvents()

    def show(self):
        if self.mainProgressBar is None:
            super().show()

    def _updateMainProgress(self, val):
        if self.mainProgressBar is not None:
            try:
                bar = self.mainProgressBar
                bar.setValue(int(val))
                timer = getattr(bar, '_thResetTimer', None)
                if timer is not None:
                    timer.stop()
            except RuntimeError:
                self.mainProgressBar = None

    def _finishF(self, completed):
        if self._finished:
            return
        self._finished = True
        self._updateMainProgress(100 if completed else 0)
        bar = self.mainProgressBar
        if completed and bar is not None:
            timer = getattr(bar, '_thResetTimer', None)
            if timer is None:
                timer = QtCore.QTimer(bar)
                timer.setSingleShot(True)
                timer.timeout.connect(partial(bar.setValue, 0))
                bar._thResetTimer = timer
            timer.start(600)

    def addProgressF(self, size):
        fIndex = -1
        layout2 = ThUiFormLayout()
        layout2.setContentsMargins(0, 0, 0, 0)
        layout2.setSpacing(ThUiConfig.pxF(6))
        self.layout1.addLayout(layout2)
        #
        for i in range(size):
            fIndex += 1
            label = QtWidgets.QLabel()
            layout2.setWidget(fIndex, QtWidgets.QFormLayout.LabelRole, label)
            #
            progressBar = QtWidgets.QProgressBar()
            progressBar.setValue(0)
            layout2.setWidget(fIndex, QtWidgets.QFormLayout.FieldRole, progressBar)
            #
            self.progressList.append([label, progressBar])

    def setStratF(self, index, label, max):
        if label:
            self.progressList[index][0].setText('{}: '.format(label))
        self.progressList[index][1].setMaximum(max)
        self.progressList[index][1].setValue(0)
        if index == 0:
            self._updateMainProgress(0)
        QtWidgets.QApplication.processEvents()

    def setFrameF(self, index, label=None):
        if label:
            self.progressList[index][0].setText('{}: '.format(label))
        value = self.progressList[index][1].value() + 1
        self.progressList[index][1].setValue(value)
        maximum = self.progressList[index][1].maximum()
        if value > maximum:
            if index != 0:
                self.progressList[index][1].setValue(1)

        if maximum > 0:
            totalStages = len(self.progressList)
            if totalStages == 1:
                pct = int((value / maximum) * 100)
            else:
                stageProgress = value / maximum
                pct = int(((index + stageProgress) / totalStages) * 100)
            self._updateMainProgress(min(pct, 100))
        QtWidgets.QApplication.processEvents()

    def close(self):
        self._finishF(True)
        super().close()

    def closeEvent(self, event):
        self._finishF(True)
        time.sleep(.2)  # 這行會執行
        super().closeEvent(event)


@contextmanager
def _presentProgressF(size):
    dialog = ThUiProgressBar(size)
    try:
        dialog.show()
        yield SimpleNamespace(start=dialog.setStratF, step=dialog.setFrameF)
    except BaseException:
        with suppress(RuntimeError):
            dialog._finishF(False)
        raise
    finally:
        with suppress(RuntimeError):
            dialog.close()
            dialog.deleteLater()

