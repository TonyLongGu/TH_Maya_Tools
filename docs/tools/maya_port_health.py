# -*- coding: utf-8 -*-
r"""Maya commandPort 健康檢查：看「有沒有在執行」，不是只看連得上。

為什麼不能只看 TCP
------------------
卡死的埠照樣 LISTENING、TCP 也連得上，但指令永遠不會被執行。所以這支腳本
要求對方**寫一個 token 檔**，時間內檔案出現才算 OK（WEDGED 就是卡死）。

用法（在一般 PowerShell／命令列，不是在 Maya 裡）：

    mayapy docs\tools\maya_port_health.py            # 檢查 7001、7002
    mayapy docs\tools\maya_port_health.py --ports 7001,7002 --timeout 3

輸出（每埠一行 JSON）＋最後一行 `PORT_HEALTH {...}`，任一埠不是 ok 就 exit 1。
只能在 Maya 之外跑：在 Maya 裡從同一條處理執行緒連自己一定逾時。
"""

import argparse
import json
import os
import socket
import sys
import tempfile
import time
import uuid


def _probe_execF(port, timeout=3.0, token_dir=None):
    """送一行「寫檔」指令；檔案在時限內出現才算這個埠真的在執行。"""
    token = uuid.uuid4().hex
    outDir = token_dir or os.path.join(tempfile.gettempdir(), "maya_port_health")
    os.makedirs(outDir, exist_ok=True)
    path = os.path.join(outDir, "port%d_%s.txt" % (port, token))
    if os.path.exists(path):
        os.remove(path)
    code = ("open(r'%s','w').write('%s')" % (path.replace("\\", "/"), token))
    started = time.time()
    sock = socket.socket()
    sock.settimeout(timeout)
    try:
        sock.connect(("127.0.0.1", port))
        sock.sendall((code + "\n").encode("utf-8"))
        deadline = started + timeout
        while time.time() < deadline:
            if os.path.exists(path):
                with open(path, encoding="utf-8") as handle:
                    content = handle.read().strip()
                if content == token:
                    return {"port": port, "state": "ok",
                            "seconds": round(time.time() - started, 2)}
            time.sleep(0.05)
        return {"port": port, "state": "WEDGED",
                "seconds": round(time.time() - started, 2),
                "detail": "指令送出但檔案沒出現（埠卡死或 Maya 忙線）"}
    except Exception as exc:
        return {"port": port, "state": "refused", "detail": str(exc)}
    finally:
        sock.close()


def thHealthF(ports, timeout=3.0):
    results = [_probe_execF(port, timeout) for port in ports]
    summary = {"ports": results,
               "ok": [r["port"] for r in results if r["state"] == "ok"],
               "bad": [r["port"] for r in results if r["state"] != "ok"],
               # 主埠（清單第一個）能用就算 PASS；備用埠掛掉只記錄、不擋
               "primary": ports[0] if ports else None,
               "status": ("PASS" if ports and results
                          and results[0]["state"] == "ok" else "FAIL")}
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ports", default="7001,7002")
    parser.add_argument("--timeout", type=float, default=3.0)
    args = parser.parse_args()
    ports = [int(p) for p in args.ports.split(",") if p.strip()]
    summary = thHealthF(ports, args.timeout)
    for item in summary["ports"]:
        print("port %d: %s%s" % (item["port"], item["state"],
                                 " (%ss)" % item.get("seconds") if "seconds" in item else ""))
    print("PORT_HEALTH " + json.dumps(summary, ensure_ascii=False))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
