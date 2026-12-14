#!/usr/bin/env python3
"""Query creative performance using the registered reporting operation."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.creative.report.get"))
