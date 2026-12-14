#!/usr/bin/env python3
"""执行 eBay 官方只读 GraphQL 查询（POST /ebay/graphqlProxy，仅限生产环境）。"""

from __future__ import annotations

import call_api as api
from _ebay_analytics_common import run_analytics_graphql


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_analytics_graphql("graphqlQuery", params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
