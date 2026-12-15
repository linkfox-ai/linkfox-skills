#!/usr/bin/env python3
"""Wildberries 查商品变体。"""

from _seerfar_wb_common import run_wb


API_PATH = "/seerfar/wb/productVariationsSearch"


if __name__ == "__main__":
    raise SystemExit(run_wb(API_PATH, data_type=dict))
