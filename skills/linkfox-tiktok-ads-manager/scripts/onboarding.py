#!/usr/bin/env python3
"""检查当前进程能否读取现有的 LinkFox Key。"""

import argparse
import json

from call_api import get_api_key


def main(argv=None):
    parser = argparse.ArgumentParser(description="检查 LinkFox 认证配置")
    parser.add_argument("command", choices=["check"], help="检查环境配置")
    parser.parse_args(argv)
    configured = bool(get_api_key())
    print(json.dumps({"keyConfigured": configured}, ensure_ascii=False))
    return 0 if configured else 1


if __name__ == "__main__":
    raise SystemExit(main())
