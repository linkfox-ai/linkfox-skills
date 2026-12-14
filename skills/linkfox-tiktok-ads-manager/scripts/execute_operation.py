#!/usr/bin/env python3
"""Run a catalogued non-reporting TikTok Ads operation through LinkFox."""

from _campaigns import classify_campaign_operation, validate_campaign_operation
from _tiktok_ads_cli import run_operation

SLUG = "linkfox-tiktok-ads-manager"
GROUPS = frozenset({
    "audiences", "businessCenter", "campaigns", "commerce", "creative",
    "engagement", "events",
})


def main(argv=None):
    return run_operation(
        SLUG, argv, allow_groups=GROUPS,
        validate=validate_campaign_operation, classify=classify_campaign_operation,
    )


if __name__ == "__main__":
    raise SystemExit(main())
