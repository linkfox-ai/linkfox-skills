#!/usr/bin/env python3
"""校验并刷新 eBay 卖家代理授权有效性（POST /ebay/refreshToken）。"""

from __future__ import annotations

from _ebay_auth_common import run_seller_action


if __name__ == "__main__":
    raise SystemExit(run_seller_action("/ebay/refreshToken", "refreshToken"))
