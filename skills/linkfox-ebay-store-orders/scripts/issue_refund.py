#!/usr/bin/env python3
"""对指定 eBay 订单发起退款（POST sell/fulfillment/v1/order/{orderId}/issue_refund）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import fail_usage, run_orders_proxy
from _ebay_proxy_base import encode_segment, require_json_object_body, require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        order_id = encode_segment(require_str(params, "orderId", max_len=128), "orderId")
        body_obj = require_json_object_body(params, "缺少必填参数 body（须包含 reasonForRefund 及退款金额信息）")
        reason = body_obj.get("reasonForRefund")
        if not isinstance(reason, str) or not reason.strip():
            raise ValueError("body.reasonForRefund 为必填非空字符串（例如 BUYER_CANCEL、OUT_OF_STOCK）")
        has_order_amt = isinstance(body_obj.get("orderLevelRefundAmount"), dict) and bool(body_obj["orderLevelRefundAmount"])
        has_item_amt = isinstance(body_obj.get("refundItems"), list) and bool(body_obj["refundItems"])
        if not (has_order_amt or has_item_amt):
            raise ValueError("body 须包含 orderLevelRefundAmount 或非空 refundItems[]")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_orders_proxy(
        "issueRefund",
        "POST",
        f"sell/fulfillment/v1/order/{order_id}/issue_refund",
        params,
        inline=inline,
    )


if __name__ == "__main__":
    raise SystemExit(main())
