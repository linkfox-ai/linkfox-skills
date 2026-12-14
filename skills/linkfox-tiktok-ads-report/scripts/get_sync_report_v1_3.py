#!/usr/bin/env python3
"""Query a v1.3 synchronous TikTok Ads report."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.report.integrated.get"))
