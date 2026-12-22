#!/usr/bin/env python3
"""EchoTik TikTok 商品批量详情；位置参数为 JSON，支持 --inline 和 --no-cache。"""

import sys

from _echotik_product_common import run_product_api

API_PATH = "/echotik/batchProductDetail"
SLUG = "linkfox-echotik-batch-product-detail"


def main(argv=None):
    return run_product_api(API_PATH, SLUG, argv)


if __name__ == "__main__":
    sys.exit(main())
