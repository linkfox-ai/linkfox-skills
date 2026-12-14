#!/usr/bin/env python3
"""Cancel a v1.3 asynchronous report using the caller's stable requestId."""
from _tiktok_ads_report import run_report

if __name__ == "__main__":
    raise SystemExit(run_report("v1_3.report.task.cancel"))
