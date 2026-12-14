"""eBay 营销促销与站内广告公共调用封装。"""

from __future__ import annotations

from check_auth_dependency import ensure_auth_skill_available
from _ebay_proxy_base import execute_developer_proxy, fail_usage

SLUG = "linkfox-ebay-store-marketing"
MARKETING_PREFIXES = ("sell/marketing", "sell/negotiation", "sell/recommendation")


def run_marketing_proxy(operation: str, method: str, path: str, params: dict, *, inline: bool = False) -> int:
    if not params.get("skipDepCheck"):
        ensure_auth_skill_available(SLUG)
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
            allowed_prefixes=MARKETING_PREFIXES,
            inline=inline,
        )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
