#!/usr/bin/env python3
"""删除指定 SKU 的 eBay 库存商品（DELETE sell/inventory/v1/inventory_item/{sku}）。"""

from __future__ import annotations

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_proxy
from _ebay_proxy_base import encode_segment, require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        sku = encode_segment(require_str(params, "sku", max_len=128), "sku")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_listings_proxy("deleteInventoryItem", "DELETE", f"sell/inventory/v1/inventory_item/{sku}", params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
