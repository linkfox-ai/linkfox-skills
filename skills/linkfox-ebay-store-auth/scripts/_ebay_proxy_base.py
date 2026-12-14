"""eBay 代理公共构参、校验与本地结果解码（标准库，Python 3.9+）。"""

from __future__ import annotations

import base64
import json
import mimetypes
from pathlib import Path
import re
import sys
from urllib.parse import quote, unquote

import call_api as api

DEVELOPER_PROXY_PATH = "/ebay/developerProxy"
GRAPHQL_PROXY_PATH = "/ebay/graphqlProxy"
UPLOAD_MEDIA_PATH = "/ebay/uploadMedia"

ALLOWED_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"})
SAFE_EXTRA_HEADERS = frozenset({
    "accept",
    "x-ebay-c-enduserctx",
    "if-match",
    "x-ebay-c-marketplace-id",
    "x-ebay-c-currency",
    "accept-language",
    "content-language",
})
ALLOWED_MIME_TYPES = frozenset({
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/gif",
    "image/webp",
    "application/pdf",
    "video/mp4",
    "application/octet-stream",
})
FORBIDDEN_QUERY_KEYS = frozenset({
    "token",
    "access_token",
    "accesstoken",
    "refresh_token",
    "refreshtoken",
    "proxy_token",
    "proxytoken",
    "id_token",
    "idtoken",
    "session_token",
    "sessiontoken",
    "auth_token",
    "authtoken",
    "api_key",
    "apikey",
    "client_secret",
    "clientsecret",
})
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

MARKETPLACE_LANGUAGES: dict[str, tuple[str, ...]] = {
    "EBAY_US": ("en-US",),
    "EBAY_MOTORS_US": ("en-US",),
    "EBAY_GB": ("en-GB",),
    "EBAY_DE": ("de-DE",),
    "EBAY_AU": ("en-AU",),
    "EBAY_CA": ("en-CA", "fr-CA"),
    "EBAY_FR": ("fr-FR",),
    "EBAY_IT": ("it-IT",),
    "EBAY_ES": ("es-ES",),
    "EBAY_AT": ("de-AT",),
    "EBAY_BE": ("fr-BE", "nl-BE"),
    "EBAY_CH": ("de-CH", "fr-CH", "it-CH"),
    "EBAY_IE": ("en-IE",),
    "EBAY_NL": ("nl-NL",),
    "EBAY_PL": ("pl-PL",),
    "EBAY_HK": ("zh-HK", "en-HK", "en-US"),
    "EBAY_SG": ("en-SG", "en-US"),
    "EBAY_MY": ("en-MY", "en-US"),
    "EBAY_PH": ("en-PH", "en-US"),
    "EBAY_TW": ("zh-TW", "en-US"),
    "EBAY_CN": ("zh-CN", "en-US"),
    "EBAY_IN": ("en-IN", "en-GB"),
    "EBAY_TH": ("th-TH", "en-US"),
    "EBAY_VN": ("vi-VN", "en-US"),
    "EBAY_ID": ("id-ID", "en-US"),
}

_USER_ID_RE = re.compile(r"^[\x21-\x7E]{1,255}$")
_LOCALE_RE = re.compile(r"^[a-z]{2}-[A-Z]{2}$")
_REL_PATH_RE = re.compile(r"^[A-Za-z0-9_./~:%|+@-]{1,2048}$")
_GRAPHQL_BLOCK_STR_RE = re.compile(r'"""[\s\S]*?"""')
_GRAPHQL_STR_RE = re.compile(r'"(?:\\.|[^"\\\r\n])*"')
_GRAPHQL_COMMENT_RE = re.compile(r"(?m)#[^\r\n]*$")
_GRAPHQL_WRITE_OP_RE = re.compile(r"(?:^|[}\s])(?:mutation|subscription)\b", re.IGNORECASE)


def require_str(params: dict, field: str, *, max_len: int = 255) -> str:
    value = params.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"缺少必填字符串参数: {field}")
    text = value.strip()
    if len(text) > max_len:
        raise ValueError(f"参数 {field} 超过最大长度 {max_len}")
    return text


def safe_query_dict(params: dict) -> dict:
    raw = params.get("query")
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("query 必须为 JSON 对象（键值可为字符串、数字或字符串数组）")
    return dict(raw)


def normalize_csv_param(value: object, field: str) -> str | None:
    """将字符串或非空字符串数组标准化为逗号分隔字符串；空列表返回 None。"""
    if value is None:
        return None
    if isinstance(value, list):
        parts = [str(item).strip() for item in value if item is not None and not isinstance(item, bool) and str(item).strip()]
        return ",".join(parts) if parts else None
    if isinstance(value, bool):
        raise ValueError(f"参数 {field} 不能为布尔值")
    text = str(value).strip()
    return text or None


def validate_int_range(value: object, field: str, *, min_val: int, max_val: int) -> int:
    if isinstance(value, bool):
        raise ValueError(f"参数 {field} 必须为整数（范围 {min_val}–{max_val}）")
    try:
        num = int(str(value).strip())
    except (ValueError, TypeError) as exc:
        raise ValueError(f"参数 {field} 必须为整数（范围 {min_val}–{max_val}）") from exc
    if not (min_val <= num <= max_val):
        raise ValueError(f"参数 {field} 超出允许范围（{min_val}–{max_val}）: {num}")
    return num


def validate_ebay_user_id(value: object) -> str:
    if not isinstance(value, str) or not _USER_ID_RE.fullmatch(value.strip()):
        raise ValueError("ebayUserId 必须为 1–255 位非空可见 ASCII 字符串（从 linkfox-ebay-store-auth 的 authorizedStores 获取）")
    return value.strip()


def encode_segment(value: str, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"路径段参数 {field} 必须为字符串")
    text = value.strip()
    if not text or any(ord(ch) < 32 for ch in text):
        raise ValueError(f"路径段参数 {field} 无效")
    return quote(text, safe="")


def normalize_marketplace(raw: object, *, required: bool = False, field_name: str = "marketplaceId") -> str | None:
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        if required:
            raise ValueError(f"缺少必填参数 {field_name}（例如 EBAY_US、EBAY_DE、EBAY_GB）")
        return None
    if not isinstance(raw, str):
        raise ValueError(f"{field_name} 必须为字符串")
    code = raw.strip().upper()
    if code not in MARKETPLACE_LANGUAGES:
        raise ValueError(f"不支持的 {field_name}: {code}")
    return code


def normalize_language(raw: object, header_name: str, marketplace_id: str | None) -> str | None:
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return None
    if not isinstance(raw, str):
        raise ValueError(f"{header_name} 必须为字符串，如 en-US、de-DE")
    parts = raw.strip().split("-")
    if len(parts) != 2:
        raise ValueError(f"{header_name} 格式无效，示例: en-US、de-DE")
    canonical = f"{parts[0].lower()}-{parts[1].upper()}"
    if not _LOCALE_RE.fullmatch(canonical):
        raise ValueError(f"{header_name} 格式无效，示例: en-US、de-DE")
    if marketplace_id and canonical not in MARKETPLACE_LANGUAGES[marketplace_id]:
        allowed = ", ".join(MARKETPLACE_LANGUAGES[marketplace_id])
        raise ValueError(f"{header_name} ({canonical}) 与站点 {marketplace_id} 不匹配，允许值: {allowed}")
    return canonical


def normalize_method(raw: object, *, allowed_methods: frozenset[str] = ALLOWED_METHODS) -> str:
    if not isinstance(raw, str) or not raw.strip():
        allowed_text = " / ".join(sorted(allowed_methods))
        raise ValueError(f"method 必填（须为 {allowed_text}）")
    method = raw.strip().upper()
    if method not in allowed_methods:
        allowed_text = " / ".join(sorted(allowed_methods))
        raise ValueError(f"当前技能不支持 HTTP method: {method}（允许值: {allowed_text}）")
    return method


def normalize_path(raw: object, allowed_prefixes: tuple[str, ...] | None = None) -> str:
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError("path 不能为空")
    path = raw.strip().lstrip("/")
    if not _REL_PATH_RE.fullmatch(path):
        raise ValueError(f"无效的 eBay REST 相对路径: {path}")

    # 递归解码至多 3 次，防止 %2e%2e / %2f / %5c 等百分号编码绕过穿越与前缀白名单检查
    decoded = path
    for _ in range(3):
        nxt = unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    for candidate in (path, decoded):
        if any(tok in candidate for tok in ("://", "\\", "?", "#", "..", "//")) or any(ord(ch) < 32 for ch in candidate):
            raise ValueError("path 不能包含域名、查询串、反斜杠或相对跳转（含百分号编码形式）")
        segments = candidate.split("/")
        if any(seg in (".", "..") for seg in segments):
            raise ValueError("path 不能包含相对路径段 '.' 或 '..'")

    lower = decoded.lower().lstrip("/")
    if lower in ("auth", "identity/v1/oauth2") or lower.startswith(("auth/", "identity/v1/oauth2/")):
        raise ValueError("禁止通过业务代理访问 OAuth/令牌管理路径")

    if allowed_prefixes is not None:
        matched = False
        for prefix in allowed_prefixes:
            clean = prefix.strip().strip("/")
            if (path == clean or path.startswith(clean + "/")) and (decoded == clean or decoded.startswith(clean + "/")):
                matched = True
                break
        if not matched:
            allowed_str = ", ".join(allowed_prefixes)
            raise ValueError(f"当前技能仅支持以下 eBay 路径前缀: {allowed_str}（收到: {path}）")
    return path


def normalize_query(raw: object) -> dict[str, list[str]]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("query 必须为 JSON 对象（键值可为字符串、数字或字符串数组）")
    result: dict[str, list[str]] = {}
    for key, val in raw.items():
        if not isinstance(key, str) or not key.strip() or len(key.strip()) > 128:
            raise ValueError(f"无效的查询参数名: {key}")
        clean_key = key.strip()
        if clean_key.lower() in FORBIDDEN_QUERY_KEYS:
            raise ValueError(f"查询参数禁止包含敏感字段名: {clean_key}")
        if val is None:
            continue
        if isinstance(val, list):
            if len(val) > 50:
                raise ValueError(f"查询参数 {clean_key} 值过多（上限 50）")
            items: list[str] = []
            for elem in val:
                if elem is None or isinstance(elem, bool):
                    raise ValueError(f"查询参数 {clean_key} 不支持 null 或布尔元素")
                text = str(elem)
                if len(text) > 4096:
                    raise ValueError(f"查询参数 {clean_key} 值过长")
                items.append(text)
            if items:
                result[clean_key] = items
        elif isinstance(val, bool):
            result[clean_key] = ["true" if val else "false"]
        else:
            text = str(val)
            if len(text) > 4096:
                raise ValueError(f"查询参数 {clean_key} 值过长")
            result[clean_key] = [text]
    return result


def normalize_headers(raw: object) -> dict[str, str]:
    if raw is None:
        return {}
    if not isinstance(raw, dict):
        raise ValueError("headers 必须为字符串键值对象")
    cleaned: dict[str, str] = {}
    for k, v in raw.items():
        if not isinstance(k, str) or not isinstance(v, str) or not v.strip():
            raise ValueError("headers 的键和值必须为非空字符串")
        lower = k.strip().lower()
        if lower not in SAFE_EXTRA_HEADERS:
            raise ValueError(f"请求头不在允许白名单内: {k}")
        cleaned[k.strip()] = v.strip()
    return cleaned


def normalize_body(method: str, raw: object) -> str | None:
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return None
    if method == "GET":
        raise ValueError("GET 请求不支持 body")
    if isinstance(raw, str):
        try:
            json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"body 字符串必须为合法 JSON: {exc}") from exc
        return raw
    if isinstance(raw, (dict, list)):
        return json.dumps(raw, ensure_ascii=False)
    raise ValueError("body 必须为 JSON 对象、数组或合法 JSON 字符串")


def require_json_object_body(params: dict, hint: str) -> dict:
    raw = params.get("body")
    if raw is None:
        raise ValueError(hint)
    if isinstance(raw, str):
        if not raw.strip():
            raise ValueError(hint)
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"body JSON 解析失败: {exc}") from exc
    elif isinstance(raw, dict):
        parsed = raw
    else:
        raise ValueError("body 必须为 JSON 对象")
    if not isinstance(parsed, dict) or not parsed:
        raise ValueError(hint)
    return parsed


def _decode_proxy_vo(
    http_status: int | None,
    raw_result: dict,
    gateway_ok: bool,
    *,
    wrapper_key: str,
    meta: dict,
) -> tuple[bool, dict]:
    wrapper = dict(raw_result) if isinstance(raw_result, dict) else {"raw": raw_result}
    out: dict = {
        wrapper_key: wrapper,
        **meta,
        "transportHttpStatus": http_status,
    }
    if not gateway_ok:
        return False, out

    for hdr in ("location", "etag", "retryAfter", "contentType"):
        if raw_result.get(hdr):
            out[hdr] = raw_result[hdr]

    body = raw_result.get("body")
    if raw_result.get("base64Encoded"):
        out["base64Encoded"] = True
        out["data"] = None
        out["dataRaw"] = body or ""
        return True, out

    if isinstance(body, str) and body.strip():
        try:
            parsed = json.loads(body)
            out["data"] = parsed
            # 已解析到 data，避免在落盘与摘要阈值统计中重复保留双份原始 body 字符串
            wrapper["body"] = "[parsed into data]"
        except json.JSONDecodeError:
            out["data"] = None
            out["dataRaw"] = body
    else:
        out["data"] = None
    return True, out


def execute_developer_proxy(
    slug: str,
    operation: str,
    *,
    ebay_user_id: str,
    method: str,
    path: str,
    query: dict[str, list[str]] | None = None,
    marketplace_id: str | None = None,
    accept_language: str | None = None,
    content_language: str | None = None,
    headers: dict[str, str] | None = None,
    body: object = None,
    allowed_prefixes: tuple[str, ...] | None = None,
    allowed_methods: frozenset[str] = ALLOWED_METHODS,
    inline: bool = False,
) -> int:
    clean_uid = validate_ebay_user_id(ebay_user_id)
    clean_method = normalize_method(method, allowed_methods=allowed_methods)
    clean_path = normalize_path(path, allowed_prefixes)
    clean_mkt = normalize_marketplace(marketplace_id, required=False)
    clean_accept = normalize_language(accept_language, "acceptLanguage", clean_mkt)
    clean_content = normalize_language(content_language, "contentLanguage", clean_mkt)
    clean_query = normalize_query(query)
    clean_headers = normalize_headers(headers)
    clean_body = normalize_body(clean_method, body)

    req: dict = {
        "ebayUserId": clean_uid,
        "method": clean_method,
        "path": clean_path,
    }
    if clean_query:
        req["query"] = clean_query
    if clean_mkt:
        req["marketplaceId"] = clean_mkt
    if clean_accept:
        req["acceptLanguage"] = clean_accept
    if clean_content:
        req["contentLanguage"] = clean_content
    if clean_headers:
        req["headers"] = clean_headers
    if clean_body is not None:
        req["body"] = clean_body

    meta = {
        "resolvedMethod": clean_method,
        "resolvedPath": clean_path,
        "resolvedQuery": clean_query,
    }
    if clean_mkt:
        meta["marketplaceId"] = clean_mkt

    argv = [json.dumps(req, ensure_ascii=False), "--no-cache"]
    if inline:
        argv.append("--inline")

    return api.run(
        DEVELOPER_PROXY_PATH,
        f"{slug}-{operation}",
        argv=argv,
        allow_cache=False,
        postprocess=lambda st, res, ok: _decode_proxy_vo(st, res, ok, wrapper_key="developerProxy", meta=meta),
    )


def execute_graphql_proxy(
    slug: str,
    operation: str,
    params: dict,
    *,
    inline: bool = False,
) -> int:
    clean_uid = validate_ebay_user_id(params.get("ebayUserId"))
    clean_mkt = normalize_marketplace(params.get("marketplaceId"), required=True)
    clean_accept = normalize_language(params.get("acceptLanguage"), "acceptLanguage", clean_mkt)
    clean_content = normalize_language(params.get("contentLanguage"), "contentLanguage", clean_mkt)
    query = require_str(params, "query", max_len=65536)

    # 先去除块字符串、普通字符串与注释，再扫描任意位置的 mutation / subscription 操作定义
    stripped = _GRAPHQL_BLOCK_STR_RE.sub(" ", query)
    stripped = _GRAPHQL_STR_RE.sub(" ", stripped)
    stripped = _GRAPHQL_COMMENT_RE.sub(" ", stripped)
    if _GRAPHQL_WRITE_OP_RE.search(stripped):
        raise ValueError("当前未开放 eBay GraphQL mutation/subscription 写操作，仅支持只读 query")

    req: dict = {
        "ebayUserId": clean_uid,
        "marketplaceId": clean_mkt,
        "query": query,
    }
    if clean_accept:
        req["acceptLanguage"] = clean_accept
    if clean_content:
        req["contentLanguage"] = clean_content
    if params.get("variables") is not None:
        if not isinstance(params["variables"], dict):
            raise ValueError("variables 必须为 JSON 对象")
        req["variables"] = params["variables"]
    if params.get("operationName") is not None and str(params["operationName"]).strip():
        req["operationName"] = require_str(params, "operationName", max_len=128)

    meta = {"marketplaceId": clean_mkt, "operationName": req.get("operationName")}

    def postprocess(st: int | None, res: dict, ok: bool) -> tuple[bool, dict]:
        base_ok, out = _decode_proxy_vo(st, res, ok, wrapper_key="graphqlProxy", meta=meta)
        if not base_ok:
            return False, out
        data = out.get("data")
        if isinstance(data, dict) and data.get("errors") and not data.get("data"):
            return False, out
        return True, out

    argv = [json.dumps(req, ensure_ascii=False), "--no-cache"]
    if inline:
        argv.append("--inline")

    return api.run(
        GRAPHQL_PROXY_PATH,
        f"{slug}-{operation}",
        argv=argv,
        allow_cache=False,
        postprocess=postprocess,
    )


def execute_upload_media(
    slug: str,
    operation: str,
    *,
    ebay_user_id: str,
    path: str,
    params: dict,
    inline: bool = False,
) -> int:
    clean_uid = validate_ebay_user_id(ebay_user_id)
    clean_path = normalize_path(path)
    clean_mkt = normalize_marketplace(params.get("marketplaceId"), required=False)

    upload_mode = str(params.get("uploadMode") or "multipart").strip().lower()
    if upload_mode not in ("multipart", "octet-stream"):
        raise ValueError("uploadMode 仅支持 multipart 或 octet-stream")

    file_path_raw = params.get("filePath")
    file_b64_raw = params.get("fileBase64")
    if file_path_raw and file_b64_raw:
        raise ValueError("filePath 与 fileBase64 不能同时传入")

    if file_path_raw:
        fp = Path(str(file_path_raw)).expanduser()
        if not fp.is_file():
            raise ValueError(f"本地文件不存在: {fp}")
        raw_bytes = fp.read_bytes()
        if not raw_bytes or len(raw_bytes) > MAX_UPLOAD_BYTES:
            raise ValueError(f"上传文件大小须在 1 字节至 {MAX_UPLOAD_BYTES} 字节（10 MiB）之间")
        file_name = str(params.get("fileName") or fp.name).strip()
        guessed, _ = mimetypes.guess_type(file_name)
        content_type = str(params.get("contentType") or guessed or "").strip().lower()
        file_b64 = base64.b64encode(raw_bytes).decode("ascii")
    elif file_b64_raw:
        file_b64 = str(file_b64_raw).strip()
        if file_b64.startswith("data:") and "," in file_b64:
            raise ValueError("fileBase64 不能包含 data URL 前缀，请传纯 Base64 字符串")
        try:
            raw_bytes = base64.b64decode(file_b64, validate=True)
        except Exception as exc:
            raise ValueError(f"fileBase64 编码无效: {exc}") from exc
        if not raw_bytes or len(raw_bytes) > MAX_UPLOAD_BYTES:
            raise ValueError(f"上传文件大小须在 1 字节至 {MAX_UPLOAD_BYTES} 字节（10 MiB）之间")
        file_name = require_str(params, "fileName", max_len=200)
        content_type = require_str(params, "contentType", max_len=100).lower()
    else:
        raise ValueError("请提供 filePath（本地文件路径）或 fileBase64（纯 Base64 字符串）")

    if any(bad in file_name for bad in ("/", "\\", "..", '"')):
        raise ValueError("fileName 不能包含路径分隔符或双引号")
    if content_type not in ALLOWED_MIME_TYPES:
        raise ValueError(f"不支持的 contentType: {content_type}，允许值: {', '.join(sorted(ALLOWED_MIME_TYPES))}")

    req: dict = {
        "ebayUserId": clean_uid,
        "path": clean_path,
        "uploadMode": upload_mode,
        "fileName": file_name,
        "contentType": content_type,
        "fileBase64": file_b64,
    }
    if clean_mkt:
        req["marketplaceId"] = clean_mkt
    if upload_mode == "multipart" and params.get("partName"):
        part_name = require_str(params, "partName", max_len=64)
        if not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", part_name):
            raise ValueError("partName 仅允许字母、数字、下划线、点或连字符")
        req["partName"] = part_name

    meta = {
        "resolvedPath": clean_path,
        "uploadMode": upload_mode,
        "fileName": file_name,
        "uploadContentType": content_type,
        "fileSizeBytes": len(raw_bytes),
    }
    if clean_mkt:
        meta["marketplaceId"] = clean_mkt

    argv = [json.dumps(req, ensure_ascii=False), "--no-cache"]
    if inline:
        argv.append("--inline")

    return api.run(
        UPLOAD_MEDIA_PATH,
        f"{slug}-{operation}",
        argv=argv,
        allow_cache=False,
        postprocess=lambda st, res, ok: _decode_proxy_vo(st, res, ok, wrapper_key="uploadMedia", meta=meta),
    )


def fail_usage(message: str) -> None:
    api._configure_stdio()
    print(message, file=sys.stderr)
    sys.exit(2)


def print_subcommand_help(script_name: str, operations: tuple[str, ...]) -> None:
    api._configure_stdio()
    ops_text = ", ".join(operations)
    print(f"Usage: {script_name} <operation> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]")
    print(f"Operations: {ops_text}")
    print("Note: Windows PowerShell 推荐使用 --params-file <UTF-8 JSON 文件> 避免单引号内双引号被剥离。")
