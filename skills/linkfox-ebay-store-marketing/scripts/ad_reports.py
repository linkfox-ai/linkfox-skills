#!/usr/bin/env python3
"""eBay 异步广告报表任务查询、创建与报表下载入口。

用法:
  python ad_reports.py <getAdReportTasks|createAdReportTask|getAdReport> '<JSON 参数>'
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

OPERATIONS = ("getAdReportTasks", "createAdReportTask", "getAdReport")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1].strip() in ("-h", "--help"):
        print_subcommand_help("ad_reports.py", OPERATIONS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: ad_reports.py <{'|'.join(OPERATIONS)}> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    op = sys.argv[1].strip()
    if op not in OPERATIONS:
        fail_usage(f"不支持的广告报表操作: {op}（可选: {', '.join(OPERATIONS)}）")
        return 2
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        if op == "getAdReportTasks":
            merged = dict(params)
            q = safe_query_dict(merged)
            statuses = normalize_csv_param(params.get("reportTaskStatuses"), "reportTaskStatuses")
            if statuses:
                q["report_task_statuses"] = [statuses]
            if params.get("limit") is not None and str(params["limit"]).strip():
                q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=500))]
            if params.get("offset") is not None and str(params["offset"]).strip():
                q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
            merged["query"] = q
            return run_marketing_proxy(op, "GET", "sell/marketing/v1/ad_report_task", merged, inline=inline)

        if op == "createAdReportTask":
            require_json_object_body(params, "createAdReportTask 缺少必填参数 body（非空 JSON 对象）")
            return run_marketing_proxy(op, "POST", "sell/marketing/v1/ad_report_task", params, inline=inline)

        rid = encode_segment(require_str(params, "reportId", max_len=128), "reportId")
        return run_marketing_proxy(op, "GET", f"sell/marketing/v1/ad_report/{rid}", params, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
