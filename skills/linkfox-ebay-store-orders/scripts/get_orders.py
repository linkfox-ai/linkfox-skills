#!/usr/bin/env python3
"""分页查询 eBay 卖家订单列表（GET sell/fulfillment/v1/order）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import fail_usage, run_orders_proxy
from _ebay_proxy_base import normalize_csv_param, safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        q = safe_query_dict(merged)
        for key in ("filter", "fieldGroups"):
            if key in params and params[key] is not None and str(params[key]).strip():
                q[key] = [str(params[key]).strip()]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
        order_ids = normalize_csv_param(params.get("orderIds"), "orderIds")
        if order_ids:
            q["orderIds"] = [order_ids]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_orders_proxy("getOrders", "GET", "sell/fulfillment/v1/order", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
