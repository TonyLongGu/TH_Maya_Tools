# -*- coding:utf-8 -*-
"""免費版打包檢查：實際跑一次 _other/thCopyToDesktopF.py，確認已移除的付費工具不會被帶回。

用法（mayapy 或任何 Python 3 皆可，不需要 Maya 環境）：
    mayapy docs\\tools\\free_pack_check.py                 # 打包到 %TEMP%\\opencode\\freepack_check_<時間>
    mayapy docs\\tools\\free_pack_check.py D:\\some\\dir    # 指定「桌面模擬根目錄」

做法：把 thCopyToDesktopF.py 當 __main__ 執行（用它自己的排除清單，不是另抄一份），
只把 USERPROFILE 指到指定目錄，所以打包結果落在 <root>\\Desktop\\ThRigTools_v21-26_<日期>，
不會動到使用者真正的桌面。

dd／removed_tool 已從 repo 移除；這個檢查留下來當保險，避免日後又把它們放回去。

檢查項：
  1. thRigToolsFiles/dd/          不存在（付費工具 dd 整個資料夾）
  2. thRigToolsFiles/removed_tool/         不存在（付費工具 removed_tool 整個資料夾）
  3. thRigToolsFiles/removed_tool.py       不存在（舊單檔也不能殘留）
  4. install_DD.py / install_REMOVED_TOOL.py 不存在
  5. thRigToolsFiles/rig/core.py  存在（證明複製真的有跑，不是空包）

離開碼：0 = 全部通過；1 = 有檢查不過或打包失敗。
打包結果保留在該目錄，方便人眼抽查；不要時自己進資源回收筒。
"""
import os
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOL = os.path.join(REPO, '_other', 'thCopyToDesktopF.py')


def main(argv):
    if not os.path.isfile(TOOL):
        print('FAIL: 找不到打包腳本 %s' % TOOL)
        return 1
    root = argv[1] if len(argv) > 1 else os.path.join(
        os.environ.get('TEMP', r'C:\Windows\Temp'), 'opencode',
        'freepack_check_%s' % time.strftime('%Y%m%d-%H%M%S'))
    root = os.path.abspath(root)
    os.makedirs(os.path.join(root, 'Desktop'), exist_ok=True)

    # 打包腳本用 os.path.expanduser('~') 決定桌面，指到暫存根目錄即可
    os.environ['USERPROFILE'] = root
    os.environ['HOMEDRIVE'], os.environ['HOMEPATH'] = os.path.splitdrive(root)

    src = open(TOOL, 'rb').read().decode('utf-8')
    ns = {'__name__': '__main__', '__file__': TOOL, '__builtins__': __builtins__}
    exec(compile(src, TOOL, 'exec'), ns)

    desktop = os.path.join(root, 'Desktop')
    cands = [d for d in os.listdir(desktop) if d.startswith('ThRigTools_')]
    if len(cands) != 1:
        print('FAIL: Desktop 下的打包資料夾數量不是 1：%s' % cands)
        return 1
    dest = os.path.join(desktop, cands[0])
    files_dir = os.path.join(dest, 'thRigToolsFiles')

    checks = [
        ('thRigToolsFiles/dd 不存在（付費工具）', not os.path.exists(os.path.join(files_dir, 'dd'))),
        ('thRigToolsFiles/removed_tool 不存在（付費工具）', not os.path.exists(os.path.join(files_dir, 'removed_tool'))),
        ('thRigToolsFiles/removed_tool.py 不存在（舊單檔）',
         not os.path.exists(os.path.join(files_dir, 'removed_tool.py'))),
        ('install_DD.py 不存在', not os.path.isfile(os.path.join(dest, 'install_DD.py'))),
        ('install_REMOVED_TOOL.py 不存在', not os.path.isfile(os.path.join(dest, 'install_REMOVED_TOOL.py'))),
        ('rig/core.py 存在（複製有跑）', os.path.isfile(os.path.join(files_dir, 'rig', 'core.py'))),
    ]
    total = 0
    for _root, _dirs, names in os.walk(dest):
        total += len(names)

    print('')
    print('dest        : %s' % dest)
    print('copied files: %d' % total)
    for label, ok in checks:
        print('  [%s] %s' % ('PASS' if ok else 'FAIL', label))
    ok_all = all(ok for _label, ok in checks)
    print('RESULT      : %s' % ('PASS' if ok_all else 'FAIL'))
    print('（打包結果保留在上述 dest；不要時自行進資源回收筒）')
    return 0 if ok_all else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
