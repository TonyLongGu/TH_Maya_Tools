# -*- coding:utf-8 -*-
"""UI i18n catalog 一致性檢查（zh_TW / zh_CN / en JSON）。

規則：
  * 三語系 key 集合一致、譯文非空、key 命名合法
  * 只允許 named placeholder（{count} / {ratio:.2f}）；舊式 %s/%d、{}、{!r}、
    位置參數與未閉合括號都會被拒絕
  * named placeholder 三語系集合一致（缺參數／多參數／打錯名稱都會抓）
  * 掃描 Python 呼叫端字面 key 的參數，檢查缺參數／多參數／未知 key
  * 冒號是詞條的一部分：msgid 結尾有冒號（: 或 ：）時，三語系都要有；
    沒有時三語系都不該有

用法：
    python docs/tools/ui_i18n_check.py
    python docs/tools/ui_i18n_check.py --dir ThRigTools/thRigToolsFiles/files/languages
"""
import argparse
import os
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TH_TOOLS_DIR = os.path.join(REPO_DIR, 'ThRigTools')
if TH_TOOLS_DIR not in sys.path:
    sys.path.insert(0, TH_TOOLS_DIR)

from thRigToolsFiles.i18n.catalog import (  # noqa: E402
    SUPPORTED_LANGUAGES,
    catalogDirF,
    validateCatalogsF,
    validateSourcePlaceholdersF,
)


def mainF(argv=None):
    parser = argparse.ArgumentParser(description='檢查 i18n JSON catalog 一致性')
    parser.add_argument('--dir', default=None, help='catalog 目錄（預設 files/languages）')
    args = parser.parse_args(argv)
    directory = args.dir or catalogDirF()
    errors = validateCatalogsF(directory, languages=SUPPORTED_LANGUAGES)
    if args.dir is None:
        errors.extend(validateSourcePlaceholdersF(directory=directory))
    if errors:
        for err in errors:
            print('  ERROR', err)
        print('SUMMARY errors=%d status=FAIL' % len(errors))
        return 1
    print('catalog dir: %s' % directory)
    for lang in SUPPORTED_LANGUAGES:
        path = os.path.join(directory, '%s.json' % lang)
        print('  %s: %d bytes' % (lang, os.path.getsize(path)))
    print('SUMMARY errors=0 status=PASS')
    return 0


if __name__ == '__main__':
    raise SystemExit(mainF())
