#!/usr/bin/env python3
"""eBay 客服消息、评价与售后领域通用代理（限定本领域路径前缀）。"""

from __future__ import annotations

import call_api as api
from _ebay_care_common import run_care_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_care_proxy("customerCareProxy", params.get("method"), params.get("path"), params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
