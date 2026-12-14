#!/usr/bin/env python3
"""Query campaigns with native TikTok parameters through LinkFox."""

from _campaigns import CAMPAIGN_GET, classify_campaign_operation, validate_campaign_operation
from _tiktok_ads_cli import run_operation

SLUG = "linkfox-tiktok-ads-manager"


def main(argv=None):
    return run_operation(
        SLUG, argv, operation=CAMPAIGN_GET,
        validate=validate_campaign_operation, classify=classify_campaign_operation,
    )


if __name__ == "__main__":
    raise SystemExit(main())
