# -*- coding:utf-8 -*-
"""rig 資料層：節點自訂字串屬性（慣例 ``.notes``／短名 ``nts``）的共用讀寫。

舊版把 Python repr 字串存進 ``.notes``，再用 ``eval()`` 讀回。本模組改用
``ast.literal_eval``，只接受純 Python literal（dict／list／tuple／str／
int／float／bool／None）；寫入仍是 ``repr(data)``，與舊版 ``str(dict)``
逐字相同，不動任何既有存檔格式。

讀取失敗一律回 ``None``，不丟例外；壞掉（非空、但不是 literal）的內容會
另外發 Maya warning，呼叫端不會在不知情的情況下拿到錯誤資料。
"""
import ast

from ._boot import cmds, tr

__all__ = ['readNotesF', 'writeNotesF']


def readNotesF(node, attr='notes'):
    """讀取 ``node.attr`` 的 notes 資料。

    :return: 解析後的 Python 物件；節點不存在、屬性不存在、空字串或格式
        壞掉時回 ``None``。壞資料會發 warning，但不丟例外。
    """
    if not node or not cmds.objExists(node):
        return None
    if not cmds.attributeQuery(attr, node=node, exists=True):
        if not cmds.attributeQuery(attr, node=node, exists=True, shortName=True):
            return None
    text = cmds.getAttr('{}.{}'.format(node, attr))
    if text is None:
        return None
    if not isinstance(text, str):
        text = str(text)
    if not text.strip():
        return None
    try:
        return ast.literal_eval(text)
    except (ValueError, SyntaxError) as err:
        cmds.warning(
            tr('rig.core_data.message.readnotesf_is_not_a_valid_python_literal').format(
                node, attr, err, text[:120]))
        return None


def writeNotesF(node, data, attr='notes'):
    """把 ``data`` 以 ``repr`` 寫入 ``node.attr``。

    節點或屬性不存在時只發 warning 並回 ``False``，不建立節點、不丟例外。
    """
    if not node or not cmds.objExists(node):
        cmds.warning(tr('rig.core_data.message.writenotesf_node_does_not_exist_r').format(node))
        return False
    if not cmds.attributeQuery(attr, node=node, exists=True):
        if not cmds.attributeQuery(attr, node=node, exists=True, shortName=True):
            cmds.warning(tr('rig.core_data.message.writenotesf_attribute_does_not_exist').format(node, attr))
            return False
    cmds.setAttr('{}.{}'.format(node, attr), repr(data), type='string')
    return True
