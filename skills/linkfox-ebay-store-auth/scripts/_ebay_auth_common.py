"""eBay 授权与账户设置的公共校验与调用封装。"""

from __future__ import annotations

import json
import sys
from urllib.parse import urlsplit

import call_api as api
from _ebay_proxy_base import execute_developer_proxy, fail_usage, validate_ebay_user_id

SLUG = "linkfox-ebay-store-auth"
ALLOWED_AUTH_HOSTS = frozenset({
    "auth.ebay.com",
    "auth.ebay.com:443",
    "signin.ebay.com",
    "signin.ebay.com:443",
    "auth.sandbox.ebay.com",
    "auth.sandbox.ebay.com:443",
})
ACCOUNT_PREFIXES = ("sell/account", "sell/stores", "commerce/identity", "commerce/notification")


def extract_authorize_url(payload: dict) -> str | None:
    raw = payload.get("authorizeUrl")
    if not isinstance(raw, str) or not raw.strip():
        return None
    url = raw.strip()
    if any(ch.isspace() or not ch.isprintable() for ch in url):
        return None
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.netloc.lower() not in ALLOWED_AUTH_HOSTS or parsed.fragment:
        return None
    return url


def run_direct_auth(api_path: str, operation: str, payload: dict, *, inline: bool = False, transient=None) -> int:
    argv = [json.dumps(payload, ensure_ascii=False), "--no-cache"]
    if inline:
        argv.append("--inline")
    return api.run(
        api_path,
        f"{SLUG}-{operation}",
        argv=argv,
        allow_cache=False,
        transient_output=transient,
    )


def run_seller_action(api_path: str, operation: str) -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        uid = validate_ebay_user_id(params.get("ebayUserId"))
    except ValueError as exc:
        fail_usage(str(exc))
    return run_direct_auth(api_path, operation, {"ebayUserId": uid}, inline=inline)


def run_account_proxy(operation: str, method: str, path: str, params: dict, *, inline: bool = False) -> int:
    try:
        return execute_developer_proxy(
            SLUG,
            operation,
            ebay_user_id=params.get("ebayUserId"),
            method=method,
            path=path,
            query=params.get("query"),
            marketplace_id=params.get("marketplaceId"),
            accept_language=params.get("acceptLanguage"),
            content_language=params.get("contentLanguage"),
            headers=params.get("headers"),
            body=params.get("body"),
            allowed_prefixes=ACCOUNT_PREFIXES,
            inline=inline,
        )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
