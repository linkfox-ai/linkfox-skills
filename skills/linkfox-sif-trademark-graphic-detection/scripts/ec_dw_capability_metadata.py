#!/usr/bin/env python3
"""查询当前支持的法域列表（免费）。"""

import argparse
import json
import re
import sys

from _runtime import atomic_write, new_output_path
from call_api import business_succeeded, call_api, configure_streams, get_api_key, parse_errcode, safe_diagnostic_id


API_PATH = "/ecDw/capabilityMetadata"
SLUG = "linkfox-sif-trademark-graphic-detection"
DEFAULT_CAPABILITY_CODE = "detect_trademark_graphic"
CAPABILITY_CODE_PATTERN = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
INLINE_LIMIT = 8_000


def _parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capability-code", default=DEFAULT_CAPABILITY_CODE)
    parser.add_argument("--inline", action="store_true")
    return parser.parse_args(argv)


def _failure_summary(status, payload, api_key):
    result = {"_http_status": status}
    if status is None:
        return {**result, "error": payload["error"] if isinstance(payload, dict) and "error" in payload else "查询支持法域超时或连接失败。"}
    payload = payload if isinstance(payload, dict) else {}
    code = parse_errcode(payload.get("errcode"))
    if code is not None:
        result["errcode"] = code
    for field in ("requestId", "request_id", "gatewayRequestId", "upstreamRequestId"):
        value = payload.get(field)
        if safe_diagnostic_id(value, api_key):
            result[field] = value
    message = payload.get("errmsg")
    message = message if isinstance(message, str) else ""
    third_party = message.startswith("第三方异常：")
    if status == 200 and code in (401, 402, 403) and third_party:
        result["error"] = "服务端数仓凭据、权益或额度异常，请联系管理员。"
    elif status in (401, 402) and not third_party:
        reason = "网关鉴权失败" if status == 401 else "网关用户算力不足"
        result["error"] = f"{reason}，请参考 references/onboarding.md。"
    else:
        result["error"] = "查询支持法域失败，请稍后重试或检查网关配置。"
    return result


def main(argv=None):
    configure_streams()
    args = _parse_args(argv)
    code = args.capability_code.strip()
    if not CAPABILITY_CODE_PATTERN.fullmatch(code):
        print("参数错误：capabilityCode 必须为 2–64 位小写字母、数字或下划线，且以小写字母开头。", file=sys.stderr)
        return 1
    try:
        api_key = get_api_key()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    if not api_key:
        print("API Key 未配置，请参考 references/onboarding.md。", file=sys.stderr)
        return 1
    try:
        path = new_output_path(SLUG)
    except (OSError, ValueError) as error:
        print(f"保存元数据结果失败：{error}", file=sys.stderr)
        return 1

    status, payload = call_api(API_PATH, {"capabilityCode": code}, api_key)
    succeeded = (
        status == 200 and business_succeeded(payload) and isinstance(payload, dict)
        and isinstance(payload.get("data"), dict) and isinstance(payload["data"].get("regions"), list)
    )
    result = {**payload, "_http_status": status} if succeeded else _failure_summary(status, payload, api_key)
    content = json.dumps(result, ensure_ascii=False, indent=2)
    try:
        atomic_write(path, content)
    except (OSError, ValueError) as error:
        print(f"保存元数据结果失败：{error}", file=sys.stderr)
        return 1

    size = len(content.encode("utf-8"))
    print(f"Saved full response: {path} ({size} bytes)")
    if not succeeded or args.inline or size <= INLINE_LIMIT:
        print(content)
    else:
        meta = result.get("data") if isinstance(result.get("data"), dict) else {}
        summary = {
            "capabilityCode": meta.get("capabilityCode", code),
            "regions": meta.get("regions", []),
            "saved_path": str(path),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not succeeded:
        print(result["error"], file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
