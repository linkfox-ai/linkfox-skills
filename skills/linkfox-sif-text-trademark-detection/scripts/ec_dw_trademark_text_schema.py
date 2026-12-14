#!/usr/bin/env python3
"""查询免费的 SIF 文本商标检测字段字典。"""

import sys

from ec_dw_trademark_text_detect import configure_streams, run_request

API_PATH = "/ecDw/trademarkTextSchema"


def main(argv=None) -> int:
    configure_streams()
    argv = sys.argv[1:] if argv is None else argv
    if argv not in ([], ["--inline"]):
        print("Usage: ec_dw_trademark_text_schema.py [--inline]", file=sys.stderr)
        return 1
    return run_request(API_PATH, {}, "--inline" in argv, action="Dictionary lookup")


if __name__ == "__main__":
    sys.exit(main())
