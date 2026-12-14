#!/usr/bin/env python3
"""Update a campaign using native parameters and a caller-supplied requestId."""

from _campaigns import CAMPAIGN_UPDATE, validate_campaign_operation
from _tiktok_ads_cli import run_operation

SLUG = "linkfox-tiktok-ads-manager"


def main(argv=None):
    return run_operation(SLUG, argv, operation=CAMPAIGN_UPDATE, validate=validate_campaign_operation)


if __name__ == "__main__":
    raise SystemExit(main())
