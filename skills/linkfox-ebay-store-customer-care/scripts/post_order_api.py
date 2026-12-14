#!/usr/bin/env python3
"""eBay Post-Order 取消单、退货单与咨询工单检索入口（待上游代理放通 post-order/v2 路由与 IAF 鉴权后可用）。

用法:
  python post_order_api.py <searchCancellations|searchReturns|searchInquiries> ('<JSON 参数>' | --params-file <file>) [--inline] [--no-cache]
"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_care_common import fail_usage, run_care_proxy
from _ebay_proxy_base import normalize_marketplace, print_subcommand_help, safe_query_dict, validate_int_range

POST_ORDER_PATHS = {
    "searchCancellations": "post-order/v2/cancellation/search",
    "searchReturns": "post-order/v2/return/search",
    "searchInquiries": "post-order/v2/inquiry/search",
}
OPERATIONS = tuple(POST_ORDER_PATHS.keys())


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1].strip() in ("-h", "--help"):
        print_subcommand_help("post_order_api.py", OPERATIONS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: post_order_api.py <{'|'.join(OPERATIONS)}> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    op = sys.argv[1].strip()
    if op not in POST_ORDER_PATHS:
        fail_usage(f"不支持的 Post-Order 操作: {op}（可选: {', '.join(OPERATIONS)}）")
        return 2
    params, inline, _ = api.parse_cli_json(sys.argv[2:])
    merged = dict(params)
    try:
        q = safe_query_dict(merged)
        if params.get("marketplaceId") is not None and str(params["marketplaceId"]).strip():
            merged["marketplaceId"] = normalize_marketplace(params["marketplaceId"], required=False)
        for src, dst in (
            ("orderId", "legacy_order_id"),
            ("creationDateRangeFrom", "creation_date_range_from"),
            ("creationDateRangeTo", "creation_date_range_to"),
        ):
            if src in params and params[src] is not None and str(params[src]).strip():
                q[dst] = [str(params[src]).strip()]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_care_proxy(op, "GET", POST_ORDER_PATHS[op], merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
