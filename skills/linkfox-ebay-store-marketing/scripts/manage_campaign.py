#!/usr/bin/env python3
"""eBay 广告活动详情、创建、暂停、恢复及推广商品列表管理。

用法:
  python manage_campaign.py <getCampaign|createCampaign|pauseCampaign|resumeCampaign|getAds> '<JSON 参数>'
"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_marketing_common import fail_usage, run_marketing_proxy
from _ebay_proxy_base import (
    encode_segment,
    normalize_csv_param,
    print_subcommand_help,
    require_json_object_body,
    require_str,
    safe_query_dict,
    validate_int_range,
)

OPERATIONS = ("getCampaign", "createCampaign", "pauseCampaign", "resumeCampaign", "getAds")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1].strip() in ("-h", "--help"):
        print_subcommand_help("manage_campaign.py", OPERATIONS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: manage_campaign.py <{'|'.join(OPERATIONS)}> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    op = sys.argv[1].strip()
    if op not in OPERATIONS:
        fail_usage(f"不支持的广告活动操作: {op}（可选: {', '.join(OPERATIONS)}）")
        return 2
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        if op == "getCampaign":
            cid = encode_segment(require_str(params, "campaignId", max_len=64), "campaignId")
            return run_marketing_proxy(op, "GET", f"sell/marketing/v1/ad_campaign/{cid}", params, inline=inline)

        if op == "createCampaign":
            require_json_object_body(params, "createCampaign 缺少必填参数 body（非空 JSON 对象）")
            return run_marketing_proxy(op, "POST", "sell/marketing/v1/ad_campaign", params, inline=inline)

        if op == "pauseCampaign":
            cid = encode_segment(require_str(params, "campaignId", max_len=64), "campaignId")
            return run_marketing_proxy(op, "POST", f"sell/marketing/v1/ad_campaign/{cid}/pause", params, inline=inline)

        if op == "resumeCampaign":
            cid = encode_segment(require_str(params, "campaignId", max_len=64), "campaignId")
            return run_marketing_proxy(op, "POST", f"sell/marketing/v1/ad_campaign/{cid}/resume", params, inline=inline)

        cid = encode_segment(require_str(params, "campaignId", max_len=64), "campaignId")
        merged = dict(params)
        q = safe_query_dict(merged)
        listing_ids = normalize_csv_param(params.get("listingIds"), "listingIds")
        if listing_ids:
            q["listing_ids"] = [listing_ids]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=500))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
        merged["query"] = q
        return run_marketing_proxy(op, "GET", f"sell/marketing/v1/ad_campaign/{cid}/ad", merged, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
