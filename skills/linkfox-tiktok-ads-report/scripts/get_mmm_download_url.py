#!/usr/bin/env python3
"""Get the download URL of an MMM data request."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.mmm.api.download"))
