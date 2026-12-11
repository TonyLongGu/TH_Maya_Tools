"""
在 Maya 中啟動 MCP 伺服器 (開啟 Command Port) 的 Python 腳本。
預設連線埠 (Port) 為 7002。

AI 代理提示詞: 我已執行了，請測試看看是否連線成功。
"""


import maya.cmds as cmds

def startMcp(portNumber=7002):
    portAddress = f"127.0.0.1:{portNumber}"
    if not cmds.commandPort(portAddress, query=True):
        cmds.commandPort(name=portAddress, sourceType="python", echoOutput=False)
        print(f"Maya CommandPort 成功於 {portAddress} 開啟")
    else:
        print(f"Maya CommandPort 已經在 {portAddress} 開啟")

if __name__ == "__main__":
    startMcp()
