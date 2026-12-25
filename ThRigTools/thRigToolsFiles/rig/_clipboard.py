# -*- coding:utf-8 -*-
"""Optional text clipboard for the legacy tools that print Maya snippets."""


def _copyToClipboardF(text):
    import maya.cmds as cmds

    if cmds.about(batch=True):
        return
    try:
        from PySide6 import QtWidgets
    except ImportError:  # Maya 2024
        from PySide2 import QtWidgets
    clipboard = QtWidgets.QApplication.clipboard()
    if clipboard is not None:
        clipboard.setText(text)
