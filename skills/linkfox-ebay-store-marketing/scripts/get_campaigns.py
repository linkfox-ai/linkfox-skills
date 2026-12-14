#!/usr/bin/env python3
"""分页查询 eBay 站内广告活动列表（GET sell/marketing/v1/ad_campaign）。"""

from __future__ import annotations

import call_api as api
from _ebay_marketing_common import fail_usage, run_marketing_proxy
from _ebay_proxy_base import normalize_csv_param, normalize_marketplace, safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        q = safe_query_dict(merged)
        mkt = normalize_marketplace(params.get("marketplaceId"), required=False)
        if mkt:
            merged["marketplaceId"] = mkt
            q.setdefault("marketplace_id", [mkt])
        statuses = normalize_csv_param(params.get("campaignStatus"), "campaignStatus")
        if statuses:
            q["campaign_status"] = [statuses]
        for src, dst in (
            ("campaignName", "campaign_name"),
            ("startDateRange", "start_date_range"),
            ("endDateRange", "end_date_range"),
        ):
            if src in params and params[src] is not None and str(params[src]).strip():
                q[dst] = [str(params[src]).strip()]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=500))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_marketing_proxy("getCampaigns", "GET", "sell/marketing/v1/ad_campaign", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
