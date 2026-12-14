#!/usr/bin/env python3
"""eBay Offer 报价发布/下架、批量改价调库存与仓库地点管理。"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_proxy
from _ebay_proxy_base import encode_segment, print_subcommand_help, require_json_object_body, require_str, safe_query_dict, validate_int_range

VALID_OPS = (
    "createOffer",
    "updateOffer",
    "publishOffer",
    "withdrawOffer",
    "bulkUpdatePriceQuantity",
    "getInventoryLocations",
)


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] in ("-h", "--help"):
        print_subcommand_help("manage_offer.py", VALID_OPS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: manage_offer.py <operation> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]\nOperations: {', '.join(VALID_OPS)}")
    op = sys.argv[1].strip()
    if op not in VALID_OPS:
        fail_usage(f"不支持的操作: {op}（支持: {', '.join(VALID_OPS)}）")
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        if op == "createOffer":
            require_str(params, "contentLanguage", max_len=16)
            require_json_object_body(params, "createOffer 缺少必填 JSON 对象参数 body")
            return run_listings_proxy(op, "POST", "sell/inventory/v1/offer", params, inline=inline)

        if op == "updateOffer":
            offer_id = encode_segment(require_str(params, "offerId", max_len=64), "offerId")
            require_str(params, "contentLanguage", max_len=16)
            require_json_object_body(params, "updateOffer 缺少必填 JSON 对象参数 body")
            return run_listings_proxy(op, "PUT", f"sell/inventory/v1/offer/{offer_id}", params, inline=inline)

        if op == "publishOffer":
            offer_id = encode_segment(require_str(params, "offerId", max_len=64), "offerId")
            return run_listings_proxy(op, "POST", f"sell/inventory/v1/offer/{offer_id}/publish", params, inline=inline)

        if op == "withdrawOffer":
            offer_id = encode_segment(require_str(params, "offerId", max_len=64), "offerId")
            return run_listings_proxy(op, "POST", f"sell/inventory/v1/offer/{offer_id}/withdraw", params, inline=inline)

        if op == "bulkUpdatePriceQuantity":
            body_obj = require_json_object_body(params, "bulkUpdatePriceQuantity 缺少必填 JSON 对象参数 body（须含 requests[]）")
            if not isinstance(body_obj.get("requests"), list) or not body_obj["requests"]:
                raise ValueError("bulkUpdatePriceQuantity 的 body 须包含非空 requests 数组")
            return run_listings_proxy(op, "POST", "sell/inventory/v1/bulk_update_price_quantity", params, inline=inline)

        if op == "getInventoryLocations":
            merged = dict(params)
            q = safe_query_dict(merged)
            if "limit" in params and params["limit"] is not None:
                q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=100))]
            if "offset" in params and params["offset"] is not None:
                q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
            merged["query"] = q
            return run_listings_proxy(op, "GET", "sell/inventory/v1/location", merged, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
