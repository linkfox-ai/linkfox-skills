#!/usr/bin/env python3
"""Wildberries 查热销榜单。"""

from _seerfar_wb_common import run_wb


API_PATH = "/seerfar/wb/productReportSearch"


if __name__ == "__main__":
    raise SystemExit(run_wb(API_PATH, data_type=dict))
