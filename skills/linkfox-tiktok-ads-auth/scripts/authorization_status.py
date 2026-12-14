#!/usr/bin/env python3
"""查询原 TikTok 广告授权申请。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/authorizationStatus"
SLUG = "linkfox-tiktok-ads-auth-authorization-status"


def main(argv=None):
    return run_auth(API_PATH, "authorizationStatus", SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
