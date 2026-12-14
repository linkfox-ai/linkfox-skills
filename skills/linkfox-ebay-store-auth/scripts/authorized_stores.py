#!/usr/bin/env python3
"""查询当前用户已绑定的 eBay 卖家列表（POST /ebay/authorizedStores）。"""

from __future__ import annotations

import call_api as api
from _ebay_auth_common import run_direct_auth


def main() -> int:
    _, inline, _ = api.parse_cli_json(default_empty=True)
    return run_direct_auth("/ebay/authorizedStores", "authorizedStores", {}, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
