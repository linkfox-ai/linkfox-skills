#!/usr/bin/env python3
"""Retrieve a v1.3 report download result through the configured proxy."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.report.task.download"))
