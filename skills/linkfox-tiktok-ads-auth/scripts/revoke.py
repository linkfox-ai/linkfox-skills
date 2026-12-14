#!/usr/bin/env python3
"""撤销指定 TikTok 广告连接当前使用的代理令牌。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/revoke"
SLUG = "linkfox-tiktok-ads-auth-revoke"


def main(argv=None):
    return run_auth(API_PATH, "revoke", SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
