#!/usr/bin/env python3
"""查询指定 eBay 订单的发货履约记录（GET sell/fulfillment/v1/order/{orderId}/shipping_fulfillment）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import fail_usage, run_orders_proxy
from _ebay_proxy_base import encode_segment, require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        order_id = encode_segment(require_str(params, "orderId", max_len=128), "orderId")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_orders_proxy(
        "getShippingFulfillments",
        "GET",
        f"sell/fulfillment/v1/order/{order_id}/shipping_fulfillment",
        params,
        inline=inline,
    )


if __name__ == "__main__":
    raise SystemExit(main())
