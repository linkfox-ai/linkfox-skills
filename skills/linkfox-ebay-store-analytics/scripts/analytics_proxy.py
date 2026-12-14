#!/usr/bin/env python3
"""eBay 经营分析与报表 Feed 领域只读通用代理（限定 GET 且路径前缀为 sell/analytics、sell/feed）。"""

from __future__ import annotations

import call_api as api
from _ebay_analytics_common import run_analytics_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_analytics_proxy("analyticsProxy", params.get("method"), params.get("path"), params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
