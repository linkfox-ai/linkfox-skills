#!/usr/bin/env python3
"""续期指定 TikTok 广告连接的短期授权。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/refresh"
SLUG = "linkfox-tiktok-ads-auth-refresh"


def main(argv=None):
    return run_auth(API_PATH, "refresh", SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
