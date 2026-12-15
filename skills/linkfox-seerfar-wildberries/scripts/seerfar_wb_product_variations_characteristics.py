#!/usr/bin/env python3
"""Wildberries 查变体特征。"""

from _seerfar_wb_common import run_wb


API_PATH = "/seerfar/wb/productVariationsCharacteristics"


if __name__ == "__main__":
    raise SystemExit(run_wb(API_PATH, data_type=list))
