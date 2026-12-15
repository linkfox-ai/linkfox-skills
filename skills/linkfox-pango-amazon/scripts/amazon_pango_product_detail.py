#!/usr/bin/env python3
"""通过 Pango 查询一个 ASIN 的当前详情。"""

from _amazon import run_query, valid_asin

API_PATH = "/amazon/pango/productDetail"


def validate(params, site):
    if params.keys() - {"marketplace", "asin", "zipcode"} or not site:
        raise ValueError("请提供 marketplace 和单个 asin，可选 zipcode")
    if not valid_asin(params.get("asin")):
        raise ValueError("asin 必须为 10 位字母数字")
    return site


def completed(payload, expected):
    asin = payload.get("asin")
    if not valid_asin(asin) or asin.upper() != expected["asin"]:
        return False
    product = payload.get("product")
    code = payload.get("upstreamCode")
    if payload.get("found") is False:
        return code in (9204, "9204") and product is None
    return (payload.get("found") is True and str(code) == "0"
            and isinstance(product, dict) and valid_asin(product.get("asin"))
            and product["asin"].upper() == expected["asin"])


if __name__ == "__main__":
    raise SystemExit(run_query(API_PATH, "detail", validate, completed))
