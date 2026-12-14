#!/usr/bin/env python3
"""撤销紫鸟上游 eBay 代理令牌（POST /ebay/revoke）。"""

from __future__ import annotations

from _ebay_auth_common import run_seller_action


if __name__ == "__main__":
    raise SystemExit(run_seller_action("/ebay/revoke", "revoke"))
