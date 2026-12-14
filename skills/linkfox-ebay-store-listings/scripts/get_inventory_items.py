#!/usr/bin/env python3
"""分页查询 eBay 卖家库存商品列表（GET sell/inventory/v1/inventory_item）。"""

from __future__ import annotations

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_proxy
from _ebay_proxy_base import safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        merged = dict(params)
        q = safe_query_dict(merged)
        if "limit" in params and params["limit"] is not None:
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=100))]
        if "offset" in params and params["offset"] is not None:
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
        merged["query"] = q
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_listings_proxy("getInventoryItems", "GET", "sell/inventory/v1/inventory_item", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
