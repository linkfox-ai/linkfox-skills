#!/usr/bin/env python3
"""eBay 类目树、推荐类目、必填属性与站点退货政策元数据查询。"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_proxy
from _ebay_proxy_base import encode_segment, normalize_marketplace, print_subcommand_help, require_str, safe_query_dict

VALID_OPS = (
    "getDefaultCategoryTreeId",
    "getCategorySuggestions",
    "getItemAspects",
    "getReturnPoliciesMetadata",
)


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] in ("-h", "--help"):
        print_subcommand_help("taxonomy_metadata.py", VALID_OPS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: taxonomy_metadata.py <operation> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]\nOperations: {', '.join(VALID_OPS)}")
    op = sys.argv[1].strip()
    if op not in VALID_OPS:
        fail_usage(f"不支持的操作: {op}（支持: {', '.join(VALID_OPS)}）")
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    try:
        if op == "getDefaultCategoryTreeId":
            mkt = normalize_marketplace(params.get("marketplaceId"), required=True)
            merged = dict(params)
            q = safe_query_dict(merged)
            q["marketplace_id"] = [mkt]
            merged["query"] = q
            return run_listings_proxy(op, "GET", "commerce/taxonomy/v1/get_default_category_tree_id", merged, inline=inline)

        if op == "getCategorySuggestions":
            tree_id = encode_segment(require_str(params, "categoryTreeId", max_len=32), "categoryTreeId")
            keyword = require_str(params, "q", max_len=256)
            merged = dict(params)
            q = safe_query_dict(merged)
            q["q"] = [keyword]
            merged["query"] = q
            return run_listings_proxy(
                op,
                "GET",
                f"commerce/taxonomy/v1/category_tree/{tree_id}/get_category_suggestions",
                merged,
                inline=inline,
            )

        if op == "getItemAspects":
            tree_id = encode_segment(require_str(params, "categoryTreeId", max_len=32), "categoryTreeId")
            cat_id = require_str(params, "categoryId", max_len=32)
            merged = dict(params)
            q = safe_query_dict(merged)
            q["category_id"] = [cat_id]
            merged["query"] = q
            return run_listings_proxy(
                op,
                "GET",
                f"commerce/taxonomy/v1/category_tree/{tree_id}/get_item_aspects_for_category",
                merged,
                inline=inline,
            )

        if op == "getReturnPoliciesMetadata":
            mkt = normalize_marketplace(params.get("marketplaceId"), required=True)
            merged = dict(params)
            q = safe_query_dict(merged)
            if "filter" in params and params["filter"] is not None and str(params["filter"]).strip():
                q["filter"] = [str(params["filter"]).strip()]
            merged["query"] = q
            return run_listings_proxy(
                op,
                "GET",
                f"sell/metadata/v1/marketplace/{mkt}/get_return_policies",
                merged,
                inline=inline,
            )
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
