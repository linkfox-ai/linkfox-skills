#!/usr/bin/env python3
"""eBay 店铺评价查询与公开回复入口（Commerce Feedback v1 API）。

用法:
  python feedback_api.py getFeedback '{"ebayUserId":"...","feedbackType":"FEEDBACK_RECEIVED","limit":10}'
  python feedback_api.py respondToFeedback '{"ebayUserId":"...","body":{...}}'
"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_care_common import fail_usage, run_care_proxy
from _ebay_proxy_base import (
    print_subcommand_help,
    require_json_object_body,
    safe_query_dict,
    validate_ebay_user_id,
    validate_int_range,
)

OPERATIONS = ("getFeedback", "respondToFeedback")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1].strip() in ("-h", "--help"):
        print_subcommand_help("feedback_api.py", OPERATIONS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: feedback_api.py <{'|'.join(OPERATIONS)}> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    op = sys.argv[1].strip()
    if op not in OPERATIONS:
        fail_usage(f"不支持的评价操作: {op}（可选: {', '.join(OPERATIONS)}）")
        return 2
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    if op == "getFeedback":
        merged = dict(params)
        try:
            q = safe_query_dict(merged)
            uid = validate_ebay_user_id(params.get("ebayUserId"))
            if "userId" in params and params["userId"] is not None and str(params["userId"]).strip():
                q["user_id"] = [str(params["userId"]).strip()]
            else:
                q.setdefault("user_id", [uid])
            q.setdefault("feedback_type", [str(params.get("feedbackType") or "FEEDBACK_RECEIVED").strip()])
            for src, dst in (
                ("feedbackId", "feedback_id"),
                ("filter", "filter"),
                ("sort", "sort"),
                ("orderLineItemId", "order_line_item_id"),
                ("listingId", "listing_id"),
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
        return run_care_proxy(op, "GET", "commerce/feedback/v1/feedback", merged, inline=inline)

    try:
        require_json_object_body(params, "respondToFeedback 缺少必填参数 body（非空 JSON 对象）")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_care_proxy(op, "POST", "commerce/feedback/v1/respond_to_feedback", params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
