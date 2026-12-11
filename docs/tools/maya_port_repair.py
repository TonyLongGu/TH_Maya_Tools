# -*- coding: utf-8 -*-
r"""修 Maya 的 commandPort（7001 連得上但不回應、或重開撞 10048 時用）。

為什麼會壞
----------
Maya 的 Python commandPort 用一條處理執行緒收指令。只要有一條指令「不回來」
（開檔、對話框、`QApplication.processEvents()` 造成的巢狀事件迴圈、無窮迴圈），
那條執行緒就卡死，但 socket 還綁在 process 上 → 外面看到 LISTENING、連上去沒回應；
想重開同一個埠會得到 10048（位址已被占用）。

⚠️ 不要在 Maya 裡面「自己連自己」來偵測埠
----------------------------------------
指令本身就跑在那條處理執行緒上，從裡面連自己再等回覆＝自己等自己 → 一定逾時，
會把正常的埠誤判成壞的（我踩過：把 7001 關掉、還連開 7002–7009 八個埠）。

⚠️ 也**不要透過 commandPort 來 close/open commandPort**
------------------------------------------------------
實際測過：從 7002 送指令去關/開 7001，成功救回 7001，但**送出指令的那個埠（7002）
會跟著卡死**（在處理執行緒裡操作 commandPort，等於在自己的迴圈裡拆自己的地基）。
所以：
* 最好的做法是在 **Maya 的 Script Editor** 直接跑這支（主執行緒，不會卡任何埠）。
* 只能遠端修時，就用「另一條備用埠」去修主埠，並接受備用埠在那次操作後失效；
  下次 Maya 啟動時 `userSetup.py` 會把兩條都重建。
所以這支腳本在 Maya 內**只做「關掉再開」**，不做探測；探測一律由外面做。

怎麼用（在 Maya 的 Script Editor 貼）
------------------------------------
    import runpy
    runpy.run_path(r'<repo>/docs/tools/maya_port_repair.py',
                   run_name='__main__')

流程：用**同一個名字**（`127.0.0.1:7001`，與 userSetup 一致）close → open，
印出 `PORT_REPAIR {...}`；成敗由外面的探測確認（例如 MCP 的 add_session）。

參數
----
    thRepairPortF(port=7001, reopen=True)

回傳 dict：`{"port", "closed", "reopened", "notes"}`。
"""

import json
import sys


def thRepairPortF(port=7001, reopen=True):
    """在 Maya 內關掉並重開同一個 commandPort（不做自我探測，避免死鎖）。"""
    import maya.cmds as cmds

    name = "127.0.0.1:%d" % port
    result = {"port": port, "name": name, "closed": False, "reopened": False,
              "notes": []}

    try:
        cmds.commandPort(name=name, close=True)
        result["closed"] = True
    except Exception as exc:
        result["notes"].append("close 失敗：%s" % exc)

    if not reopen:
        return result

    try:
        cmds.commandPort(name=name, sourceType="python")
        result["reopened"] = True
    except Exception as exc:
        result["notes"].append("open 失敗：%s" % exc)
        result["notes"].append(
            "若訊息含 10048，表示舊 socket 還沒放掉：等 2 秒再跑一次；"
            "仍失敗就改開 127.0.0.1:7011（外面改用 7011 連）")
    return result


def main():
    result = thRepairPortF()
    print("PORT_REPAIR " + json.dumps(result, ensure_ascii=False))
    return result


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        print("PORT_REPAIR " + json.dumps(
            {"error": traceback.format_exc()[-800:]}, ensure_ascii=False))
        sys.exit(1)
