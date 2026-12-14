#!/usr/bin/env python3
"""Check an MMM data request once."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.mmm.api.check"))
