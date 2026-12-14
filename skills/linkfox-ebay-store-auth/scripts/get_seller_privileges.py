#!/usr/bin/env python3
"""查询 eBay 卖家销售权限与刊登额度（GET sell/account/v1/privilege）。"""

from __future__ import annotations

import call_api as api
from _ebay_auth_common import run_account_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_account_proxy("getSellerPrivileges", "GET", "sell/account/v1/privilege", params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
