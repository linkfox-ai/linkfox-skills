"""LinkFox 网关请求与 HTTP 状态处理。"""

from http.client import HTTPException
import json
import os
import re
import sys
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPRedirectHandler, Request

from _runtime import parse_http_url


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def open_request(request, timeout):
    return build_opener(_NoRedirect()).open(request, timeout=timeout)


def get_api_key():
    key = os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY")
    if key and (not key.strip() or re.search(r"[\x00-\x1f\x7f-\x9f\u0100-\U0010ffff]", key)):
        raise ValueError("API Key 格式无效，请检查配置。")
    return key


def configure_streams():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def parse_errcode(value):
    if type(value) is int and 0 <= value <= 999_999_999:
        return value
    if type(value) is float and 0 <= value <= 999_999_999 and value.is_integer():
        return int(value)
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,9}", value.strip()):
        return int(value)
    return None


def business_succeeded(payload):
    if not isinstance(payload, dict):
        return False
    value = payload.get("errcode")
    if value is None or isinstance(value, str) and not value.strip():
        return True
    code = parse_errcode(value)
    return code is not None and 200 <= code < 300


def gateway_base_url():
    configured = os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com"
    url = parse_http_url(configured)
    if url.query or url.fragment:
        raise ValueError("网关基础地址不支持查询串或片段。")
    host = f"[{url.hostname}]" if ":" in url.hostname else url.hostname
    port = url.port
    default_port = 443 if url.scheme == "https" else 80
    if port is not None and port != default_port:
        host = f"{host}:{port}"
    return f"{url.scheme}://{host}{url.path.rstrip('/')}"


def safe_diagnostic_id(value, api_key):
    return isinstance(value, str) and api_key not in value and re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", value)


def call_api(path, params, api_key):
    """发送一次网关 POST，返回 HTTP 状态及 JSON。"""
    try:
        request = Request(
            gateway_base_url() + path,
            data=json.dumps(params).encode("utf-8"),
            headers={
                "REQUEST_MODE": "skill",
                "Authorization": api_key,
                "Content-Type": "application/json",
                "User-Agent": "LinkFox-Skill/2.0",
                "SESSION_ID": os.environ.get("SESSION_ID", ""),
                "MESSAGE_ID": os.environ.get("MESSAGE_ID", ""),
                "MODE_ID": os.environ.get("MODE_ID", ""),
                "APP_NAME": os.environ.get("APP_NAME", ""),
            },
            method="POST",
        )
        try:
            with open_request(request, timeout=150) as response:
                status, headers, body = response.status, response.headers, response.read()
        except HTTPError as error:
            with error:
                status, headers, body = error.code, error.headers, error.read()
    except (OSError, HTTPException):
        return None, None
    except ValueError:
        return None, {"error": "网关请求地址或请求头配置无效。"}

    try:
        payload = json.loads(body)
    except ValueError:
        payload = None

    request_id = headers.get("X-Request-Id") if headers is not None else None
    if safe_diagnostic_id(request_id, api_key):
        payload = payload if isinstance(payload, dict) else {}
        payload["gatewayRequestId"] = request_id
    return status, payload
