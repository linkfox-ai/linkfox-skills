#!/usr/bin/env python3
"""eBay 营销广告、促销与议价领域通用代理（限定 sell/marketing、sell/negotiation、sell/recommendation）。"""

from __future__ import annotations

import call_api as api
from _ebay_marketing_common import run_marketing_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_marketing_proxy("marketingProxy", params.get("method"), params.get("path"), params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
