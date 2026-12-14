#!/usr/bin/env python3
"""商品库存、类目、目录与媒体领域通用代理（限定本领域前缀）。"""

from __future__ import annotations

import call_api as api
from _ebay_listings_common import run_listings_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_listings_proxy("listingsProxy", params.get("method"), params.get("path"), params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
