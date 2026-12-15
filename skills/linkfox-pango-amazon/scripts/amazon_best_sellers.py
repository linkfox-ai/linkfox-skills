#!/usr/bin/env python3
"""通过 Pango 查询一页 Amazon Best Sellers，不自动翻页。"""

import re
from urllib.parse import urlsplit

from _amazon import SITES, run_query, valid_asin

API_PATH = "/amazon/bestSellers"


def validate(params, site):
    if params.keys() - {"marketplace", "category", "url", "zipcode"}:
        raise ValueError("仅支持 marketplace、category、url 和 zipcode")
    if ("category" in params) == ("url" in params):
        raise ValueError("category 和 url 必须且只能提供一个")
    if "category" in params:
        if not site or len(params["category"]) > 256:
            raise ValueError("按类目查询需提供 marketplace，category 最长 256 个字符")
        return site

    # Only validate the supplied link. The sole HTTP request goes to LinkFox.
    raw = params["url"]
    url = urlsplit(raw)
    host = (url.hostname or "").removeprefix("www.")
    link_site = next((s for s, suffix in SITES.items() if host == "amazon." + suffix), None)
    if (url.scheme != "https" or url.username is not None or url.port not in (None, 443)
            or "#" in raw or not link_site or (site and site != link_site)
            or not re.fullmatch(r"/(?:gp/bestsellers|(?:[^/]+/)?zgbs)(?:/.*)?", url.path, re.I)
            or re.search(r"(?:^|/)\.{1,2}(?:/|$)|%2[ef]|%5c|%25|%[01][0-9a-f]|%7f|//", url.path, re.I)):
        raise ValueError("请提供与站点一致的 HTTPS Amazon Best Sellers 榜单链接")
    return link_site


def completed(payload, _expected):
    rows = payload.get("products")
    return (str(payload.get("upstreamCode", 0)) == "0" and isinstance(rows, list)
            and all(isinstance(row, dict) and valid_asin(row.get("asin")) for row in rows))


if __name__ == "__main__":
    raise SystemExit(run_query(API_PATH, "best-sellers", validate, completed))
