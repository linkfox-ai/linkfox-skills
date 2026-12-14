#!/usr/bin/env python3
"""生成 TikTok 广告授权链接。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/authorizeUrl"
SLUG = "linkfox-tiktok-ads-auth-authorize-url"


def main(argv=None):
    return run_auth(API_PATH, "authorizeUrl", SLUG, argv, optional=True)


if __name__ == "__main__":
    raise SystemExit(main())
