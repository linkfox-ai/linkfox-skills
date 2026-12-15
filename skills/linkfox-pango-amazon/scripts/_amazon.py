"""Shared input and response checks for the two synchronous Amazon catalog routes."""

import re

import call_api


SLUG = "linkfox-pango-amazon"
SITES = {
    "US": "com", "UK": "co.uk", "DE": "de", "JP": "co.jp", "FR": "fr",
    "IT": "it", "ES": "es", "CA": "ca", "AU": "com.au", "MX": "com.mx",
    "SA": "sa", "AE": "ae", "BR": "com.br",
}


def valid_asin(value):
    return isinstance(value, str) and bool(re.fullmatch(r"[A-Za-z0-9]{10}", value))


def _summary(_status, payload):
    result = call_api._default_summary(payload)
    for field in ("httpStatus", "requestId", "code", "msg", "marketplace", "asin",
                  "found", "upstreamCode", "nextPage"):
        if field in payload:
            result[field] = payload[field]
    return result


def run_query(api_path, label, validate, completed, argv=None):
    """Bind the returned marketplace and product to this request, not a previous call."""
    expected = {}

    def check_input(params):
        if any(not isinstance(v, str) or not v.strip() for v in params.values()):
            raise ValueError("提供的字段必须是非空字符串")
        if len(params.get("zipcode", "")) > 80:
            raise ValueError("zipcode 最长 80 个字符")
        site = params.get("marketplace", "").strip().upper()
        if site == "GB":
            site = "UK"
        if site and site not in SITES:
            raise ValueError("不支持该 marketplace 站点代码")
        expected["marketplace"] = validate(params, site)
        expected["asin"] = params.get("asin", "").upper()

    def check_output(_status, payload):
        return (payload.get("code") in (200, "200")
                and payload.get("marketplace") == expected["marketplace"]
                and completed(payload, expected))

    return call_api.run(
        api_path, SLUG, argv, validate_params=check_input, business_ok=check_output,
        summary_builder=_summary, cache_ttl=0, file_label=SLUG + "-" + label,
    )
