#!/usr/bin/env python3
"""查询指定 SKU 的 eBay 卖家 Offer 报价列表（GET sell/inventory/v1/offer，上游必填 sku）。"""

from __future__ import annotations

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_proxy
from _ebay_proxy_base import normalize_marketplace, require_str, safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        sku = require_str(params, "sku", max_len=128)
        merged = dict(params)
        q = safe_query_dict(merged)
        q["sku"] = [sku]
        if params.get("marketplaceId"):
            mkt = normalize_marketplace(params.get("marketplaceId"), required=False)
            if mkt:
                q["marketplace_id"] = [mkt]
                merged["marketplaceId"] = mkt
        if params.get("format") and str(params["format"]).strip():
            q["format"] = [str(params["format"]).strip()]
        if "limit" in params and params["limit"] is not None:
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
        if "offset" in params and params["offset"] is not None:
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
        merged["query"] = q
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_listings_proxy("getOffers", "GET", "sell/inventory/v1/offer", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
