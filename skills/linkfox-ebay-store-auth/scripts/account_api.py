#!/usr/bin/env python3
"""eBay 账户政策、店铺配置与通知订阅代理入口。"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_auth_common import fail_usage, run_account_proxy
from _ebay_proxy_base import normalize_marketplace, print_subcommand_help, safe_query_dict, validate_int_range

POLICY_PATHS = {
    "getFulfillmentPolicies": "sell/account/v1/fulfillment_policy",
    "getPaymentPolicies": "sell/account/v1/payment_policy",
    "getReturnPolicies": "sell/account/v1/return_policy",
}
VALID_OPS = (
    "getOptedInPrograms",
    "getFulfillmentPolicies",
    "getPaymentPolicies",
    "getReturnPolicies",
    "getStore",
    "getNotificationTopics",
    "proxy",
)


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] in ("-h", "--help"):
        print_subcommand_help("account_api.py", VALID_OPS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: account_api.py <operation> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]\nOperations: {', '.join(VALID_OPS)}")
    op = sys.argv[1].strip()
    if op not in VALID_OPS:
        fail_usage(f"不支持的操作: {op}（支持: {', '.join(VALID_OPS)}）")
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        if op == "getOptedInPrograms":
            return run_account_proxy(op, "GET", "sell/account/v1/program/get_opted_in_programs", params, inline=inline)

        if op in POLICY_PATHS:
            mkt = normalize_marketplace(params.get("marketplaceId"), required=True)
            merged = dict(params)
            q = safe_query_dict(merged)
            q.setdefault("marketplace_id", [mkt])
            merged["query"] = q
            return run_account_proxy(op, "GET", POLICY_PATHS[op], merged, inline=inline)

        if op == "getStore":
            return run_account_proxy(op, "GET", "sell/stores/v1/store", params, inline=inline)

        if op == "getNotificationTopics":
            merged = dict(params)
            q = safe_query_dict(merged)
            if "limit" in params and params["limit"] is not None:
                lim = validate_int_range(params["limit"], "limit", min_val=10, max_val=100)
                q["limit"] = [str(lim)]
            if "continuationToken" in params and params["continuationToken"] is not None and str(params["continuationToken"]).strip():
                q["continuation_token"] = [str(params["continuationToken"]).strip()]
            merged["query"] = q
            return run_account_proxy(op, "GET", "commerce/notification/v1/topic", merged, inline=inline)

        if op == "proxy":
            return run_account_proxy("accountProxy", params.get("method"), params.get("path"), params, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
