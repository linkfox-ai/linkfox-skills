#!/usr/bin/env python3
"""Update campaign status without translating TikTok's native parameters."""

from _tiktok_ads_cli import run_operation

SLUG = "linkfox-tiktok-ads-manager"
OPERATION = "v1_3.campaign.status.update"


def main(argv=None):
    return run_operation(SLUG, argv, operation=OPERATION)


if __name__ == "__main__":
    raise SystemExit(main())
