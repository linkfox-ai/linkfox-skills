#!/usr/bin/env python3
"""查询 eBay 授权申请状态（POST /ebay/authorizationStatus）。"""

from __future__ import annotations

import call_api as api
from _ebay_auth_common import fail_usage, run_direct_auth
from _ebay_proxy_base import require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        request_id = require_str(params, "requestId", max_len=64)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_direct_auth("/ebay/authorizationStatus", "authorizationStatus", {"requestId": request_id}, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
