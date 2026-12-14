#!/usr/bin/env python3
"""查询 eBay 卖家流量与转化报表（GET sell/analytics/v1/traffic_report）。"""

from __future__ import annotations

import call_api as api
from _ebay_analytics_common import fail_usage, run_analytics_proxy
from _ebay_proxy_base import require_str, safe_query_dict


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        dimension = require_str(params, "dimension", max_len=32)
        flt = require_str(params, "filter", max_len=1024)
        metric = require_str(params, "metric", max_len=1024)
        q = safe_query_dict(merged)
        q["dimension"] = [dimension]
        q["filter"] = [flt]
        q["metric"] = [metric]
        if params.get("sort") is not None and str(params["sort"]).strip():
            q["sort"] = [str(params["sort"]).strip()]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_analytics_proxy("getTrafficReport", "GET", "sell/analytics/v1/traffic_report", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
