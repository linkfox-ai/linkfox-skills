#!/usr/bin/env python3
"""Query advertiser currency and registration attributes."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.bc.advertiser.attribute"))
