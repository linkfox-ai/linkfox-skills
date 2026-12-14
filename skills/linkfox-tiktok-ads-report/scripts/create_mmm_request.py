#!/usr/bin/env python3
"""Create an MMM data request using the caller's stable requestId."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.mmm.api.create"))
