#!/usr/bin/env python3
"""eBay 订单与物流领域通用代理（限定 sell/fulfillment/v1/order、sell/logistics、commerce/shipping）。"""

from __future__ import annotations

import call_api as api
from _ebay_orders_common import run_orders_proxy


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    return run_orders_proxy("ordersProxy", params.get("method"), params.get("path"), params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
