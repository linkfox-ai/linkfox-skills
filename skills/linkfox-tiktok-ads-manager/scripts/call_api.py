#!/usr/bin/env python3
"""LinkFox 通用网关请求、脱敏和会话输出。"""

from contextlib import contextmanager
from datetime import datetime
from http.client import HTTPException
import json
import os
from pathlib import Path, PureWindowsPath
import re
import sys
import uuid
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

SMALL_THRESHOLD = 8000
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
SECRET_FIELDS = frozenset({
    "accesskeysecret", "accesstoken", "apikey", "appsecret", "authcode", "authorization", "authorizationcode",
    "authorizeurl", "callbackproof", "clientsecret", "credential", "credentials",
    "idtoken", "linkfoxagentapikey", "oauthcode", "password", "proof",
    "refreshtoken", "secret", "secretkey", "securitytoken", "sessiontoken",
    "signature", "tipsdkaccesstoken", "token", "useraccesstoken",
})
SECRET_TEXT = re.compile(
    r"ttbiz_[A-Za-z0-9._~-]+|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+"
    r"|(?i:(?:access[_-]?token|tip[_-]?sdk[_-]?access[_-]?token|refresh[_-]?token|api[_-]?key|secret|proof|auth_code)"
    r"\s*(?:=|%3D|:)\s*[^&\s,\"']+)"
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_api_base() -> str:
    return (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")


def get_api_key() -> str:
    return os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY") or ""


def decode(raw):
    try:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            return payload
    except (ValueError, UnicodeError):
        pass
    if raw.lstrip().startswith(b"<") and b"<!DOCTYPE" not in raw.upper():
        try:
            root = ElementTree.fromstring(raw)
        except ElementTree.ParseError:
            return {"error": "INVALID_GATEWAY_RESPONSE"}
        if root.tag.rsplit("}", 1)[-1] == "ToolErrorResponse":
            fields = {"errcode": "errcode", "errmsg": "errmsg", "code": "code",
                      "requestid": "requestId", "traceid": "traceId"}
            safe = {fields[name]: element.text for element in root
                    if (name := normalized(element.tag.rsplit("}", 1)[-1])) in fields and element.text}
            return {"error": "TOOL_ERROR", **safe}
    return {"error": "INVALID_GATEWAY_RESPONSE"}


def gateway_request(api_path, params, key):
    """返回实际传输 HTTP 状态及 JSON 对象；传输错误为状态 0。"""
    base = get_api_base()
    url = urlsplit(base)
    if (not url.hostname or url.username is not None or url.password is not None or
            url.query or url.fragment or
            url.scheme != "https" and not (
                url.scheme == "http" and url.hostname in {"127.0.0.1", "::1", "localhost"})):
        return 0, {"error": "INVALID_GATEWAY_ORIGIN"}
    headers = {
        "REQUEST_MODE": "skill",
        "Authorization": key,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "LinkFox-Skill/2.0",
        **{name: os.environ.get(name, "") for name in ("SESSION_ID", "MESSAGE_ID", "MODE_ID", "APP_NAME")},
    }
    content = json.dumps(params, allow_nan=False, separators=(",", ":")).encode("utf-8")
    request = Request(base + api_path, content, headers, method="POST")
    try:
        try:
            response = build_opener(NoRedirect).open(request, timeout=150)
        except HTTPError as failure:
            response = failure
        with response:
            status = response.code
            raw = response.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                return status, {"error": "GATEWAY_RESPONSE_TOO_LARGE"}
            result = decode(raw)
            for field, header in (("costCredit", "X-Cost-Credit"), ("costToken", "X-Cost-Token")):
                value = response.headers.get(header, "")
                if field not in result and re.fullmatch(r"\d{1,18}(?:\.\d{1,8})?", value):
                    result[field] = float(value) if "." in value else int(value)
            return status, result
    except (HTTPException, OSError, ValueError):
        return 0, {"error": "GATEWAY_REQUEST_FAILED"}


def normalized(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def secret_values(node):
    if isinstance(node, dict):
        for field, value in node.items():
            if normalized(field) in SECRET_FIELDS and isinstance(value, str) and value:
                yield value
            yield from secret_values(value)
    elif isinstance(node, list):
        for value in node:
            yield from secret_values(value)


def sanitize(value, *sources, allowed_value=None):
    values = {get_api_key(), *(secret for source in sources for secret in secret_values(source))}
    known = sorted(filter(None, values), key=len, reverse=True)

    def clean(item):
        if isinstance(item, dict):
            return {clean(field): clean(content) for field, content in item.items()
                    if normalized(field) not in SECRET_FIELDS}
        if isinstance(item, list):
            return [clean(content) for content in item]
        if isinstance(item, str):
            for secret in known:
                if secret != allowed_value or secret == get_api_key():
                    item = item.replace(secret, "[redacted]")
            return SECRET_TEXT.sub("[redacted]", item)
        return item

    return clean(value)


@contextmanager
def metadata_lock(path):
    lock_path = path.with_suffix(".json.lock")
    if path.resolve() != path or lock_path.resolve() != lock_path:
        raise ValueError("会话元数据路径包含重定向")
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


def write_metadata(path, value):
    temp = path.with_name(f"._meta-{uuid.uuid4().hex}.tmp")
    try:
        with temp.open("x", encoding="utf-8") as stream:
            json.dump(value, stream, ensure_ascii=False, indent=2)
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def read_metadata(path):
    with path.open("r+", encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict) or any(not isinstance(value.get(k, []), list)
                                          for k in ("skills_called", "data_files")):
        raise ValueError("会话元数据格式无效")
    return value


def reserve_output(slug, name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9_.-]{0,127}", name):
        raise ValueError("无效的输出标识")
    now = datetime.now().astimezone()
    day = now.date().isoformat()
    sid = os.environ.get("SESSION_ID") or f"{now:%H%M%S}-{uuid.uuid4().hex[:8]}"
    if (not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", sid) or sid.endswith(".") or
            PureWindowsPath(sid).is_reserved()):
        raise ValueError("SESSION_ID 不是有效的会话目录名")
    session = Path.cwd().resolve() / "linkfox" / day / sid
    data = session / "data"
    if data.resolve() != data:
        raise ValueError("会话目录包含重定向")
    data.mkdir(parents=True, exist_ok=True)
    meta = session / "_meta.json"
    with metadata_lock(meta):
        record = read_metadata(meta) if meta.exists() else {
            "session_id": sid, "date": day, "started_at": now.isoformat(),
            "skills_called": [], "deliverables": [], "data_files": [], "media_files": [],
        }
        write_metadata(meta, record)
    path = data / f"{slug}-{name}-{now:%H%M%S%f}-{uuid.uuid4().hex[:8]}.json"
    return path, path.open("x", encoding="utf-8", errors="backslashreplace")


def register_output(path, slug):
    session = path.parent.parent
    meta = session / "_meta.json"
    with metadata_lock(meta):
        record = read_metadata(meta)
        skills = record.setdefault("skills_called", [])
        if slug not in skills:
            skills.append(slug)
        record.setdefault("data_files", []).append(path.relative_to(session).as_posix())
        record["last_used_at"] = datetime.now().astimezone().isoformat()
        write_metadata(meta, record)


def summarize(payload):
    best_path, best_list = "", []

    def scan(value, path):
        nonlocal best_path, best_list
        if isinstance(value, list) and (not best_path or len(value) > len(best_list)):
            best_path, best_list = path, value
        elif isinstance(value, dict):
            for field, item in value.items():
                scan(item, f"{path}.{field}" if path else field)

    scan(payload, "")
    summary = {"keys": list(payload)}
    for field in ("errcode", "status", "httpStatus", "upstreamCode", "upstreamRequestId",
                  "clientRequestId", "taskId", "costCredit", "costToken", "_linkfox"):
        if field in payload:
            summary[field] = payload[field]
    if best_path:
        summary.update(listPath=best_path, count=len(best_list), sample=[])
        for row in best_list[:3]:
            summary["sample"].append(row)
            if len(json.dumps(summary, ensure_ascii=False).encode("utf-8", "backslashreplace")) > SMALL_THRESHOLD:
                summary["sample"].pop()
                break
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def configure_stdio():
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            reconfigure(encoding="utf-8", errors="backslashreplace")
