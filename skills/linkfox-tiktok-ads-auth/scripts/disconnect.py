#!/usr/bin/env python3
"""本地解除当前用户的指定 TikTok 广告连接。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/disconnect"
SLUG = "linkfox-tiktok-ads-auth-disconnect"


def main(argv=None):
    return run_auth(API_PATH, "disconnect", SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
