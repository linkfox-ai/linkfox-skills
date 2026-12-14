"""eBay 商品刊登、库存与媒体管理的公共调用封装。"""

from __future__ import annotations

from check_auth_dependency import ensure_auth_skill_available
from _ebay_proxy_base import execute_developer_proxy, execute_upload_media, fail_usage

SLUG = "linkfox-ebay-store-listings"
LISTINGS_PREFIXES = (
    "sell/inventory",
    "sell/metadata",
    "sell/listing",
    "commerce/taxonomy",
    "commerce/catalog",
    "commerce/media",
)


def maybe_check_dep(params: dict) -> None:
    if not params.get("skipDepCheck"):
        ensure_auth_skill_available(SLUG)


def run_listings_proxy(operation: str, method: str, path: str, params: dict, *, inline: bool = False) -> int:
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
            allowed_prefixes=LISTINGS_PREFIXES,
            inline=inline,
        )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2


def run_listings_upload(operation: str, path: str, params: dict, *, inline: bool = False) -> int:
    maybe_check_dep(params)
    try:
        return execute_upload_media(
            SLUG,
            operation,
            ebay_user_id=params.get("ebayUserId"),
            path=path,
            params=params,
            inline=inline,
        )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
