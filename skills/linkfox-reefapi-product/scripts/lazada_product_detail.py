#!/usr/bin/env python3
"""查询 Lazada 公开商品详情及图片。"""

import call_api


API_PATH = "/reefapi/lazada/product/detail"
SLUG = "linkfox-reefapi-product"


def main(argv=None):
    return call_api.run(API_PATH, SLUG, argv=argv, operation="lazada")


if __name__ == "__main__":
    raise SystemExit(main())
