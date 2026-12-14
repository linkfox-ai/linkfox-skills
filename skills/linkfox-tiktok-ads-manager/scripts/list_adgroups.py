#!/usr/bin/env python3
"""Query ad groups with native TikTok parameters through LinkFox."""

from _tiktok_ads_cli import run_operation

SLUG = "linkfox-tiktok-ads-manager"
OPERATION = "v1_3.adgroup.get"


def _validate(operation_id, params):
    advertiser = params.get("advertiser_id")
    if not isinstance(advertiser, str) or not advertiser.strip():
        raise ValueError("params.advertiser_id must be a non-empty string")


def main(argv=None):
    return run_operation(SLUG, argv, operation=OPERATION, validate=_validate)


if __name__ == "__main__":
    raise SystemExit(main())
