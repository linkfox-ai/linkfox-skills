#!/usr/bin/env python3
"""EchoTik TikTok 单品逐日趋势；位置参数为 JSON，支持 --inline 和 --no-cache。"""

import sys

from _echotik_product_common import run_product_api

API_PATH = "/echotik/productTrend"
SLUG = "linkfox-echotik-batch-product-detail-trend"


def main(argv=None):
    return run_product_api(API_PATH, SLUG, argv)


if __name__ == "__main__":
    sys.exit(main())
