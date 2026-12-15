#!/usr/bin/env python3
"""SIF 图形商标检测。"""

import argparse
import base64
from binascii import Error as Base64Error
import hashlib
import json
import re
import sys
import time
from urllib.parse import unquote

from _runtime import (
    HEIC_ERROR, HEIC_EXTENSIONS, atomic_write, directory_in_cwd, is_heic, new_output_path,
    parse_http_url, read_regular_file,
)
from call_api import (
    business_succeeded, call_api, configure_streams, gateway_base_url, get_api_key, parse_errcode,
    safe_diagnostic_id,
)


API_PATH = "/ecDw/trademarkGraphicDetect"
SLUG = "linkfox-sif-trademark-graphic-detection"
CACHE_TTL = 86_400
INLINE_LIMIT = 8_000
DEFAULTS = {"topNumber": 5, "enableLocalizing": False, "enableRadar": True}
IMAGE_FIELDS = {"imageUrl", "imageBase64"}
OPTIONAL_TEXT = ("productTitle", "trademarkName")
FIELDS = IMAGE_FIELDS | DEFAULTS.keys() | set(OPTIONAL_TEXT) | {"regions"}
ERROR_LABELS = {
    400: "参数错误",
    413: "请求体超限",
    422: "无法处理当前图片或参数",
    429: "服务限流",
    502: "上游响应异常或源图下载失败",
    503: "服务暂不可用",
    504: "网关或上游处理超时",
}
REQUEST_ID_IN_MESSAGE = re.compile(r"(?:^|[\s,\[(])request_id=([A-Za-z0-9._:-]{1,128})(?=$|[\s,\])])")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(1, "参数错误：请使用 JSON 参数或 --params-file <path>，可选 --inline / --no-cache。\n")


def _validate_text(name, value, minimum, maximum):
    if not isinstance(value, str) or not minimum <= len(value) <= maximum or value != value.strip():
        raise ValueError(f"{name} 必须是 {minimum}–{maximum} 个字符且首尾无空白的字符串。")


def _validate_url(value):
    _validate_text("imageUrl", value, 8, 4096)
    try:
        url = parse_http_url(value)
    except ValueError:
        raise ValueError("imageUrl 必须为不含用户凭据的 HTTP(S) URL。") from None
    if unquote(url.path).lower().endswith(HEIC_EXTENSIONS):
        raise ValueError(HEIC_ERROR)


def _validate_base64(value):
    _validate_text("imageBase64", value, 16, 20 * 1024 * 1024)
    encoded = value
    if value[:5].lower() == "data:":
        mime, separator, encoded = value.partition(",")
        mime = mime.lower().split(";", 1)[0]
        if mime in ("data:image/heic", "data:image/heif", "data:image/heic-sequence", "data:image/heif-sequence"):
            raise ValueError(HEIC_ERROR)
        if not separator or not encoded or mime not in ("data:image/png", "data:image/jpeg", "data:image/webp"):
            raise ValueError("imageBase64 的 data-URL 仅支持 PNG、JPEG、WebP。")
    try:
        prefix = "".join(encoded[:128].split())
        aligned = prefix[:len(prefix) // 4 * 4]
        if not aligned:
            raise ValueError
        header = base64.b64decode(aligned, validate=True)
    except (Base64Error, ValueError):
        raise ValueError("imageBase64 必须是有效的 Base64 字符串。") from None
    if is_heic(header):
        raise ValueError(HEIC_ERROR)


def _validated_params(params):
    if not isinstance(params, dict):
        raise ValueError("顶层必须是 JSON 对象。")
    if params.keys() - FIELDS:
        raise ValueError("包含不支持的字段。")
    if len(params.keys() & IMAGE_FIELDS) != 1:
        raise ValueError("imageUrl 与 imageBase64 必须二选一。")
    if "imageUrl" in params:
        _validate_url(params["imageUrl"])
    else:
        _validate_base64(params["imageBase64"])

    request = {**DEFAULTS, **params}
    if type(request["topNumber"]) is not int or not 1 <= request["topNumber"] <= 100:
        raise ValueError("topNumber 必须为 1–100 的整数。")
    for field in ("enableLocalizing", "enableRadar"):
        if type(request[field]) is not bool:
            raise ValueError(f"{field} 必须为布尔值。")
    for field in OPTIONAL_TEXT:
        if field in request:
            _validate_text(field, request[field], 1, 4096)
    regions = request.get("regions")
    if regions is None or (isinstance(regions, str) and not regions.strip()):
        request.pop("regions", None)
    elif not isinstance(regions, str) or not re.fullmatch(r"[A-Za-z]{2}(?:,[A-Za-z]{2})*", regions):
        raise ValueError("regions 必须是以逗号分隔且不含空白的两位法域代码。")
    return request


def _failure_summary(status, payload, api_key):
    result = {"_http_status": status}
    if status is None:
        if payload is not None:
            return {**result, "error": payload["error"]}
        return {**result, "outcomeUnknown": True, "error": "本次检测结果未知，请勿自动重试，待用户确认后再发起新检测。"}

    payload = payload if isinstance(payload, dict) else {}
    code = parse_errcode(payload.get("errcode"))
    if code is not None:
        result["errcode"] = code
    for field in ("requestId", "request_id", "gatewayRequestId", "upstreamRequestId", "detectId"):
        value = payload.get(field)
        if safe_diagnostic_id(value, api_key):
            result[field] = value

    message = payload.get("errmsg")
    message = message if isinstance(message, str) else ""
    upstream_id = REQUEST_ID_IN_MESSAGE.search(message) if "upstreamRequestId" not in result else None
    if upstream_id and safe_diagnostic_id(upstream_id[1], api_key):
        result["upstreamRequestId"] = upstream_id[1]
    third_party = message.startswith("第三方异常：")
    if status == 200 and code in (401, 402, 403) and third_party:
        result["error"] = "服务端数仓凭据、权益或额度异常，请联系管理员。"
    elif status in (401, 402) and not third_party:
        reason = "网关鉴权失败" if status == 401 else "网关用户算力不足"
        result["error"] = f"{reason}，请参考 references/onboarding.md。"
    else:
        reason = ERROR_LABELS.get(code) or ERROR_LABELS.get(status) or "检测请求失败或响应格式异常"
        result["error"] = f"{reason}，请参考 references/api.md 错误码速查表。"
    return result


def _is_cacheable(status, payload):
    return status == 200 and business_succeeded(payload) and isinstance(payload.get("data"), list)


def _cache_path(params):
    cache_input = [gateway_base_url(), API_PATH, params]
    key = hashlib.sha256(json.dumps(cache_input, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    return directory_in_cwd(".cache", SLUG) / f"{SLUG}-{key}.json"


def _load_cache(path):
    try:
        if path.is_symlink() or time.time() - path.stat().st_mtime >= CACHE_TTL:
            return None
        cached = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(cached, dict):
        payload = cached.get("body")
        if _is_cacheable(cached.get("http_status"), payload):
            return payload
    return None


def _summarize(result):
    summary = {"topLevelKeys": list(result)}
    for field in ("_http_status", "errcode", "total", "radarResult", "boundingBoxCount", "detectId", "gatewayRequestId",
                  "type", "originalCostToken", "_cache"):
        if field in result:
            summary[field] = result[field]
    if isinstance(result.get("columns"), list):
        summary["columnsCount"] = len(result["columns"])
    data = result.get("data") or []
    summary["dataCount"] = len(data)
    summary["dataSample"] = data[:3]
    return summary


def main(argv=None):
    configure_streams()
    parser = _Parser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("params", nargs="?", metavar="JSON")
    source.add_argument("--params-file")
    parser.add_argument("--inline", action="store_true")
    parser.add_argument("--no-cache", action="store_true")
    args = parser.parse_args(argv)
    raw_params = args.params
    if args.params_file is not None:
        try:
            raw_params = read_regular_file(args.params_file, max_mib=22).decode("utf-8-sig")
        except UnicodeError:
            print("参数错误：参数文件必须为 UTF-8。", file=sys.stderr)
            return 1
        except ValueError as error:
            print(f"参数错误：{error}", file=sys.stderr)
            return 1
        except OSError:
            print("参数错误：无法读取参数文件。", file=sys.stderr)
            return 1
    try:
        params = json.loads(raw_params)
    except ValueError:
        print("参数错误：请输入有效 JSON。", file=sys.stderr)
        return 1
    try:
        params = _validated_params(params)
    except ValueError as error:
        print(f"参数错误：{error}", file=sys.stderr)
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
        print(f"保存检测结果失败：{error}", file=sys.stderr)
        return 1

    cache_path = None
    cached = None
    if not args.no_cache:
        try:
            cache_path = _cache_path(params)
            cached = _load_cache(cache_path)
        except (OSError, ValueError):
            pass
    status, payload = (200, cached) if cached is not None else call_api(API_PATH, params, api_key)
    cacheable = _is_cacheable(status, payload)
    # 网关可能省略 data 或返回 null，明确的零候选仍保留原样展示。
    empty_result = (
        status == 200 and business_succeeded(payload) and payload.get("data") is None
        and type(payload.get("total")) is int and payload["total"] == 0
    )
    succeeded = cacheable or empty_result
    if succeeded:
        result = {**payload, "_http_status": status}
        if cached is not None:
            result["_cache"] = {"hit": True}
    else:
        result = _failure_summary(status, payload, api_key)
    content = json.dumps(result, ensure_ascii=False, indent=2)
    try:
        atomic_write(path, content)
    except (OSError, ValueError) as error:
        print(f"保存检测结果失败：{error}", file=sys.stderr)
        return 1

    if cache_path is not None and cacheable and cached is None:
        try:
            atomic_write(cache_path, json.dumps({"http_status": status, "body": payload}, ensure_ascii=False))
        except OSError:
            pass
    if cached is not None:
        print("Cache hit")
    size = len(content.encode("utf-8"))
    print(f"Saved full response: {path} ({size} bytes)")
    if succeeded and not args.inline and size > INLINE_LIMIT:
        content = json.dumps(_summarize(result), ensure_ascii=False, indent=2)
    print(content)
    if not succeeded:
        print(result["error"], file=sys.stderr)
        return 1 if status is None and payload is not None else 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
