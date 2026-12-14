"""Input and response contracts for the common campaign operations."""

from math import isfinite

from _tiktok_ads_cli import operation_outcome, response_fields

CAMPAIGN_GET = "v1_3.campaign.get"
CAMPAIGN_UPDATE = "v1_3.campaign.update"


def validate_campaign_operation(operation, params):
    if operation == CAMPAIGN_GET:
        advertiser = params.get("advertiser_id")
        if not isinstance(advertiser, str) or not advertiser.strip():
            raise ValueError("params.advertiser_id must be a non-empty string")
    elif operation == CAMPAIGN_UPDATE:
        for field in ("advertiser_id", "campaign_id"):
            value = params.get(field)
            if not isinstance(value, str) or not value.isascii() or not value.isdecimal():
                raise ValueError(f"params.{field} 必须是由十进制数字组成的字符串")
        if "budget" in params:
            budget = params["budget"]
            if type(budget) is not int and (type(budget) is not float or not isfinite(budget)):
                raise ValueError("params.budget 必须是有限的 JSON 数值")


def classify_campaign_operation(operation, http_status, payload):
    ok, guidance = operation_outcome(http_status, payload)
    if not ok or operation != CAMPAIGN_GET:
        return ok, guidance
    result = response_fields(payload, "status", "httpStatus")
    data = result.get("data")
    if result["status"] != "SUCCEEDED" or not isinstance(data, dict) or not isinstance(data.get("list"), list):
        return False, "推广系列响应缺少有效的 data.list，无法确认列表"
    return ok, guidance
