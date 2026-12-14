#!/usr/bin/env python3
"""同步已授权 eBay 卖家的公开用户名、账户类型与默认站点（POST /ebay/syncSellerProfile）。"""

from __future__ import annotations

from _ebay_auth_common import run_seller_action


if __name__ == "__main__":
    raise SystemExit(run_seller_action("/ebay/syncSellerProfile", "syncSellerProfile"))
