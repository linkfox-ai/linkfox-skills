#!/usr/bin/env python3
"""查询单笔 eBay 订单详情（GET sell/fulfillment/v1/order/{orderId}）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import fail_usage, run_orders_proxy
from _ebay_proxy_base import encode_segment, require_str, safe_query_dict


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        order_id = encode_segment(require_str(params, "orderId", max_len=128), "orderId")
        q = safe_query_dict(merged)
        if params.get("fieldGroups") is not None and str(params["fieldGroups"]).strip():
            q["fieldGroups"] = [str(params["fieldGroups"]).strip()]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_orders_proxy("getOrder", "GET", f"sell/fulfillment/v1/order/{order_id}", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
