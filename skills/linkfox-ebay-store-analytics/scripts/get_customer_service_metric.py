#!/usr/bin/env python3
"""查询 eBay 客户服务绩效指标（GET sell/analytics/v1/customer_service_metric/{type}/{evaluationType}）。"""

from __future__ import annotations

import call_api as api
from _ebay_analytics_common import fail_usage, run_analytics_proxy
from _ebay_proxy_base import encode_segment, normalize_marketplace, require_str, safe_query_dict


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        metric_type = encode_segment(require_str(params, "customerServiceMetricType", max_len=64), "customerServiceMetricType")
        eval_type = encode_segment(require_str(params, "evaluationType", max_len=32), "evaluationType")
        eval_mkt = normalize_marketplace(
            params.get("evaluationMarketplaceId"),
            required=True,
            field_name="evaluationMarketplaceId",
        )
        q = safe_query_dict(merged)
        q["evaluation_marketplace_id"] = [eval_mkt]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_analytics_proxy(
        "getCustomerServiceMetric",
        "GET",
        f"sell/analytics/v1/customer_service_metric/{metric_type}/{eval_type}",
        merged,
        inline=inline,
    )


if __name__ == "__main__":
    raise SystemExit(main())
