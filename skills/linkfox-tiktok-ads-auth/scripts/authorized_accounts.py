#!/usr/bin/env python3
"""列出当前用户的 TikTok 广告授权连接。"""
from _tiktok_ads_auth import run_auth

API_PATH = "/tiktokAds/authorizedAccounts"
SLUG = "linkfox-tiktok-ads-auth-authorized-accounts"


def main(argv=None):
    return run_auth(API_PATH, "authorizedAccounts", SLUG, argv, optional=True)


if __name__ == "__main__":
    raise SystemExit(main())
