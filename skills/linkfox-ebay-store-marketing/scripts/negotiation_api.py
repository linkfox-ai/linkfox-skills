#!/usr/bin/env python3
"""eBay 买家定向议价商品查询与报价发送入口（Sell Negotiation API）。

用法:
  python negotiation_api.py <findEligibleItems|sendOfferToInterestedBuyers> '<JSON 参数>'
"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_marketing_common import fail_usage, run_marketing_proxy
from _ebay_proxy_base import (
    normalize_marketplace,
    print_subcommand_help,
    require_json_object_body,
    safe_query_dict,
    validate_int_range,
)

OPERATIONS = ("findEligibleItems", "sendOfferToInterestedBuyers")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1].strip() in ("-h", "--help"):
        print_subcommand_help("negotiation_api.py", OPERATIONS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: negotiation_api.py <{'|'.join(OPERATIONS)}> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    op = sys.argv[1].strip()
    if op not in OPERATIONS:
        fail_usage(f"不支持的议价操作: {op}（可选: {', '.join(OPERATIONS)}）")
        return 2
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        normalize_marketplace(params.get("marketplaceId"), required=True)
        if op == "findEligibleItems":
            merged = dict(params)
            q = safe_query_dict(merged)
            if params.get("limit") is not None and str(params["limit"]).strip():
                q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
            if params.get("offset") is not None and str(params["offset"]).strip():
                q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
            merged["query"] = q
            return run_marketing_proxy(op, "GET", "sell/negotiation/v1/find_eligible_items", merged, inline=inline)

        require_json_object_body(params, "sendOfferToInterestedBuyers 缺少必填参数 body（非空 JSON 对象）")
        return run_marketing_proxy(op, "POST", "sell/negotiation/v1/send_offer_to_interested_buyers", params, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
