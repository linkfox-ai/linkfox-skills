"""Seerfar Wildberries 业务响应校验与统一入口。"""

import call_api


SLUG = "linkfox-seerfar-wildberries"


def run_wb(api_path, *, data_type):
    def response_error(payload):
        if payload.get("code") not in (200, "200"):
            return "BUSINESS_ERROR"
        if "data" not in payload:
            return "MISSING_RESPONSE_DATA"
        if payload["data"] is not None and not isinstance(payload["data"], data_type):
            return "INVALID_RESPONSE_DATA"
        return None

    return call_api.run(api_path, SLUG, response_error=response_error)
