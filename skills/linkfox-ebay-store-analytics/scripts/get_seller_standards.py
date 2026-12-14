#!/usr/bin/env python3
"""查询 eBay 卖家绩效评级档案（GET sell/analytics/v1/seller_standards_profile）。"""

from __future__ import annotations

import call_api as api
from _ebay_analytics_common import fail_usage, run_analytics_proxy
from _ebay_proxy_base import encode_segment


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    raw_program = params.get("program")
    raw_cycle = params.get("cycle")
    try:
        if raw_program is not None and not isinstance(raw_program, str):
            raise ValueError("program 必须为字符串（例如 PROGRAM_US）")
        if raw_cycle is not None and not isinstance(raw_cycle, str):
            raise ValueError("cycle 必须为字符串（例如 CURRENT、PROJECTED）")
        program = raw_program.strip() if isinstance(raw_program, str) else ""
        cycle = raw_cycle.strip() if isinstance(raw_cycle, str) else ""
        if raw_program is not None and not program:
            raise ValueError("program 不能为空白字符串")
        if raw_cycle is not None and not cycle:
            raise ValueError("cycle 不能为空白字符串")
        if bool(program) != bool(cycle):
            raise ValueError("program 与 cycle 须同时提供，或两者同时省略以查询全部档案")
        if program and cycle:
            p = encode_segment(program, "program")
            c = encode_segment(cycle, "cycle")
            path = f"sell/analytics/v1/seller_standards_profile/{p}/{c}"
        else:
            path = "sell/analytics/v1/seller_standards_profile"
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_analytics_proxy("getSellerStandards", "GET", path, params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
