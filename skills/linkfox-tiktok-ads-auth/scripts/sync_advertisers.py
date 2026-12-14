#!/usr/bin/env python3
"""同步指定 TikTok 广告连接的广告账户。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/syncAdvertisers"
SLUG = "linkfox-tiktok-ads-auth-sync-advertisers"


def main(argv=None):
    return run_auth(API_PATH, "syncAdvertisers", SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
