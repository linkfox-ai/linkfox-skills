"""eBay 经营分析、卖家绩效与只读 GraphQL 查询公共封装。"""

from __future__ import annotations

from check_auth_dependency import ensure_auth_skill_available
from _ebay_proxy_base import execute_developer_proxy, execute_graphql_proxy, fail_usage

SLUG = "linkfox-ebay-store-analytics"
ANALYTICS_PREFIXES = ("sell/analytics", "sell/feed")
ANALYTICS_ALLOWED_METHODS = frozenset({"GET"})


def maybe_check_dep(params: dict) -> None:
    if not params.get("skipDepCheck"):
        ensure_auth_skill_available(SLUG)


def run_analytics_proxy(operation: str, method: str, path: str, params: dict, *, inline: bool = False) -> int:
    maybe_check_dep(params)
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
            allowed_prefixes=ANALYTICS_PREFIXES,
            allowed_methods=ANALYTICS_ALLOWED_METHODS,
            inline=inline,
        )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2


def run_analytics_graphql(operation: str, params: dict, *, inline: bool = False) -> int:
    maybe_check_dep(params)
    try:
        return execute_graphql_proxy(SLUG, operation, params, inline=inline)
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
