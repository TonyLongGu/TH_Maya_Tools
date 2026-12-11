#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Maya 安裝解析器：找出這台機器上的 maya.exe / mayapy.exe，不需要 Maya 本體。

用法（在 repo 任何目錄都能跑，靠 __file__ 推導 repo 根）：

    python docs/tools/maya_env.py --check        # 印出偵測結果（JSON）
    python docs/tools/maya_env.py --list         # 只列已安裝版本
    python docs/tools/maya_env.py --mayapy       # 只印 mayapy 完整路徑（給 .bat 用）
    python docs/tools/maya_env.py --maya         # 只印 maya.exe 完整路徑
    python docs/tools/maya_env.py --pin 2027     # 把預設版本寫進 .maya-version

解析優先序（第一個成立的為準）：

    1. --version <版號>
    2. 環境變數 MAYAPY（要 maya.exe 時看 MAYA_EXE）
    3. repo 根的 .maya-version（單行版號，如 2027；不進版控）
    4. 自動偵測：這台只有一個安裝就用它
    5. 有兩個以上安裝但沒指定 → exit 2，列出可選版本（不猜）
    6. 完全沒有安裝 → exit 3

離開碼：0 找到；2 版本歧義；3 沒安裝。呼叫端要把 2/3 當成
「這台不能跑 L3」，不是「測試失敗」——不要偽造通過。
"""

import argparse
import json
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VERSION_FILE = REPO_ROOT / ".maya-version"

_VER_RE = re.compile(r"Maya[ _-]?(\d{4})(?:\.\d+)?", re.I)
_BARE_VER_RE = re.compile(r"^(\d{4})$")


def _pinned_version():
    try:
        text = VERSION_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""
    match = re.search(r"(\d{4})", text)
    return match.group(1) if match else ""


def _install_dirs():
    """回傳 [(version, Path)]；只做目錄掃描，不要求存在。"""
    roots = []
    for env in ("ProgramFiles", "ProgramW6432"):
        base = os.environ.get(env)
        if base:
            roots.append(Path(base) / "Autodesk")
    roots.extend([
        Path(r"C:\Program Files\Autodesk"),
        Path(r"D:\Program Files"),
        Path(r"D:\Program Files\Autodesk"),
    ])

    found = {}
    for root in roots:
        if not root.is_dir():
            continue
        try:
            children = list(root.iterdir())
        except OSError:
            continue
        for child in children:
            if not child.is_dir():
                continue
            match = _VER_RE.match(child.name)
            version = match.group(1) if match else ""
            # Autodesk\<2027>\Maya2027 這種兩層結構
            if not version and _BARE_VER_RE.match(child.name):
                try:
                    for sub in child.iterdir():
                        inner = _VER_RE.match(sub.name)
                        if sub.is_dir() and inner:
                            found.setdefault(inner.group(1), sub)
                except OSError:
                    pass
                continue
            if version:
                found.setdefault(version, child)
    return sorted(found.items())


def _registry_dirs():
    """Windows registry 補漏；任何失敗都安靜跳過。"""
    try:
        import winreg
    except ImportError:
        return []

    found = []
    hives = (
        (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Autodesk\Maya"),
        (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Autodesk\Maya"),
    )
    for hive, path in hives:
        try:
            key = winreg.OpenKey(hive, path)
        except OSError:
            continue
        index = 0
        while True:
            try:
                name = winreg.EnumKey(key, index)
            except OSError:
                break
            index += 1
            if not _BARE_VER_RE.match(name):
                continue
            try:
                sub = winreg.OpenKey(key, name)
                value, _ = winreg.QueryValueEx(sub, "InstallPath")
            except OSError:
                continue
            candidate = Path(value)
            if candidate.name and candidate.is_dir():
                found.append((name, candidate))
    return found


def installs():
    """回傳 [{'version','dir','maya','mayapy'}]，版本由新到舊。"""
    seen = {}
    for version, path in _install_dirs() + _registry_dirs():
        if version in seen:
            continue
        seen[version] = path

    result = []
    for version in sorted(seen, reverse=True):
        folder = seen[version]
        maya = folder / "bin" / "maya.exe"
        mayapy = folder / "bin" / "mayapy.exe"
        # registry 可能直接指到 bin 的上一層或 bin 本身
        if not maya.exists() and (folder / "maya.exe").exists():
            maya = folder / "maya.exe"
            mayapy = folder / "mayapy.exe"
        result.append({
            "version": version,
            "dir": str(folder),
            "maya": str(maya) if maya.exists() else "",
            "mayapy": str(mayapy) if mayapy.exists() else "",
        })
    return result


def _from_env(want_maya):
    for key in (("MAYA_EXE",) if want_maya else ("MAYAPY",)):
        value = os.environ.get(key, "").strip()
        if value and Path(value).exists():
            return {"version": "", "path": value, "source": "env:" + key}
    return None


def _pick(entry, want_maya):
    key = "maya" if want_maya else "mayapy"
    path = entry.get(key) or entry.get("mayapy") or entry.get("maya") or ""
    return path


def resolve(version="", want_maya=False, known=None):
    """回傳 (payload, code)。payload 內 source 說明這個路徑哪來的。"""
    known = known if known is not None else installs()
    pinned = _pinned_version()

    env_hit = _from_env(want_maya)
    if env_hit:
        return {
            "path": env_hit["path"],
            "version": version or pinned or "",
            "source": env_hit["source"],
            "installs": known,
            "pinned": pinned,
        }, 0

    wanted = version or pinned
    if wanted:
        for entry in known:
            if entry["version"] == wanted:
                path = _pick(entry, want_maya)
                if path:
                    return {
                        "path": path,
                        "version": wanted,
                        "source": "version" if version else "pin",
                        "installs": known,
                        "pinned": pinned,
                    }, 0
        return {
            "path": "",
            "version": wanted,
            "source": "missing",
            "installs": known,
            "pinned": pinned,
            "error": "指定版本 %s 在這台機器找不到（已安裝：%s）" % (
                wanted, ", ".join(e["version"] for e in known) or "無"),
        }, 3

    if len(known) == 1:
        path = _pick(known[0], want_maya)
        if path:
            return {
                "path": path,
                "version": known[0]["version"],
                "source": "auto",
                "installs": known,
                "pinned": pinned,
            }, 0

    if len(known) > 1:
        return {
            "path": "",
            "version": "",
            "source": "ambiguous",
            "installs": known,
            "pinned": pinned,
            "error": "這台裝了多個 Maya（%s）；用 --version 指定，或 --pin <版號> 寫進 .maya-version" % (
                ", ".join(e["version"] for e in known)),
        }, 2

    return {
        "path": "",
        "version": "",
        "source": "none",
        "installs": [],
        "pinned": pinned,
        "error": "這台機器沒有偵測到 Maya；L3 與 mayapy 類檢查一律視為未執行（NOT RUN）",
    }, 3


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="解析這台機器的 Maya 安裝（不需要 Maya 本體）")
    parser.add_argument("--version", default="", help="指定版號，如 2027")
    parser.add_argument("--list", action="store_true", help="只列已安裝版本")
    parser.add_argument("--check", "--json", dest="check", action="store_true",
                        help="印出完整偵測結果（JSON）")
    parser.add_argument("--mayapy", action="store_true", help="只印 mayapy 路徑")
    parser.add_argument("--maya", action="store_true", help="只印 maya.exe 路徑")
    parser.add_argument("--pin", default="", help="把預設版號寫進 .maya-version")
    parser.add_argument("--quiet", action="store_true", help="失敗時不印訊息")
    args = parser.parse_args(argv)

    if args.pin:
        version = args.pin.strip()
        if not re.match(r"^\d{4}$", version):
            parser.error("--pin 要四位數字版號，例如 2027")
        VERSION_FILE.write_text(version + "\n", encoding="utf-8")
        print("pinned %s -> %s" % (version, VERSION_FILE))
        return 0

    known = installs()

    if args.list:
        if not known:
            print("(none)")
            return 3
        for entry in known:
            print("%s\t%s" % (entry["version"], entry["dir"]))
        return 0

    payload, code = resolve(args.version, want_maya=args.maya, known=known)
    payload["repo_root"] = str(REPO_ROOT)
    payload["can_run_l3"] = bool(payload.get("path"))
    payload["version_file"] = str(VERSION_FILE)

    if args.mayapy or args.maya:
        if code == 0:
            print(payload["path"])
        elif not args.quiet:
            print(payload.get("error", "not found"), file=sys.stderr)
        return code

    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
