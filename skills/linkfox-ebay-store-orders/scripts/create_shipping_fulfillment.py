#!/usr/bin/env python3
"""提交运单号创建 eBay 发货履约（POST sell/fulfillment/v1/order/{orderId}/shipping_fulfillment）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import fail_usage, run_orders_proxy
from _ebay_proxy_base import encode_segment, require_json_object_body, require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        order_id = encode_segment(require_str(params, "orderId", max_len=128), "orderId")
        body_obj = require_json_object_body(params, "缺少必填参数 body（须为包含非空 lineItems[] 的 JSON 对象）")
        line_items = body_obj.get("lineItems")
        if not isinstance(line_items, list) or not line_items:
            raise ValueError("body.lineItems 必须为非空数组（例如 [{\"lineItemId\":\"...\",\"quantity\":1}]）")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_orders_proxy(
        "createShippingFulfillment",
        "POST",
        f"sell/fulfillment/v1/order/{order_id}/shipping_fulfillment",
        params,
        inline=inline,
    )


if __name__ == "__main__":
    raise SystemExit(main())
