#!/usr/bin/env python3
"""仅解除当前用户的 eBay 本地绑定（POST /ebay/cancelAuthorization）。"""

from __future__ import annotations

from _ebay_auth_common import run_seller_action


if __name__ == "__main__":
    raise SystemExit(run_seller_action("/ebay/cancelAuthorization", "cancelAuthorization"))
