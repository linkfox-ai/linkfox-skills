#!/usr/bin/env python3
"""生成 eBay 卖家 OAuth 授权链接（POST /ebay/authorizeUrl）。"""

from __future__ import annotations

import call_api as api
from _ebay_auth_common import extract_authorize_url, fail_usage, run_direct_auth


def main() -> int:
    params, inline, _ = api.parse_cli_json(default_empty=True)
    payload: dict = {}
    if "sellerName" in params and params["sellerName"] is not None:
        if not isinstance(params["sellerName"], str):
            fail_usage("sellerName 必须为字符串")
        name = params["sellerName"].strip()
        if len(name) > 256 or any(ord(ch) < 32 for ch in name):
            fail_usage("sellerName 格式无效或超过 256 字符")
        if name:
            payload["sellerName"] = name
    if "scopes" in params and params["scopes"] is not None:
        scopes = params["scopes"]
        if not isinstance(scopes, list) or not all(isinstance(s, str) and s.strip() for s in scopes):
            fail_usage("scopes 必须为非空字符串数组")
        payload["scopes"] = [s.strip() for s in scopes]
    return run_direct_auth("/ebay/authorizeUrl", "authorizeUrl", payload, inline=inline, transient=extract_authorize_url)


if __name__ == "__main__":
    raise SystemExit(main())
