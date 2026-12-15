#!/usr/bin/env python3
"""Wildberries 查市场热词。"""

from _seerfar_wb_common import run_wb


API_PATH = "/seerfar/wb/marketKeywordSearch"


if __name__ == "__main__":
    raise SystemExit(run_wb(API_PATH, data_type=dict))
