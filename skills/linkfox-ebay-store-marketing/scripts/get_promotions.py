#!/usr/bin/env python3
"""查询 eBay 店铺促销活动列表（GET sell/marketing/v1/promotion）。"""

from __future__ import annotations

import call_api as api
from _ebay_marketing_common import fail_usage, run_marketing_proxy
from _ebay_proxy_base import normalize_csv_param, normalize_marketplace, safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        mkt = normalize_marketplace(params.get("marketplaceId"), required=True)
        q = safe_query_dict(merged)
        q.setdefault("marketplace_id", [mkt])
        statuses = normalize_csv_param(params.get("promotionStatus"), "promotionStatus")
        if statuses:
            q["promotion_status"] = [statuses]
        types = normalize_csv_param(params.get("promotionType"), "promotionType")
        if types:
            q["promotion_type"] = [types]
        if params.get("sort") is not None and str(params["sort"]).strip():
            q["sort"] = [str(params["sort"]).strip()]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_marketing_proxy("getPromotions", "GET", "sell/marketing/v1/promotion", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
