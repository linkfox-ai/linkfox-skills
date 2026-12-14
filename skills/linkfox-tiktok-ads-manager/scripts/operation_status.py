#!/usr/bin/env python3
"""Read the recorded outcome of an existing TikTok Ads write request."""

from _tiktok_ads_cli import run_status

SLUG = "linkfox-tiktok-ads-manager"


def main(argv=None):
    return run_status(SLUG, argv)


if __name__ == "__main__":
    raise SystemExit(main())
