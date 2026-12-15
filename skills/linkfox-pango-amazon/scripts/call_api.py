#!/usr/bin/env python3
"""Self-contained LinkFox transport, output and cache mechanisms (Python 3.9+).

Business validation, response interpretation and summary selection are injected
by the caller. This module deliberately has no provider or endpoint branches.
"""

import argparse
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4
from xml.etree import ElementTree


SMALL_THRESHOLD = 8000
TIMEOUT_SECONDS = 150
_GENERATED_SESSION = "session-" + secrets.token_hex(8)
_SENSITIVE = {
    "authorization", "apikey", "secretkey", "appsecret", "accesskeyid",
    "accesskeysecret", "securitytoken", "accesstoken", "refreshtoken",
    "password", "clientsecret", "cookie", "setcookie",
}
_JWT_PATTERN = r"eyJ[a-zA-Z0-9_-]{10,}\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+"
_CREDENTIAL_TEXT = re.compile(
    r"\b(?:Bearer\s+[^\s,;\"']+|sk-[a-zA-Z0-9_-]{12,}|" + _JWT_PATTERN + ")",
    re.IGNORECASE,
)
_JWT_CURSOR = re.compile(r"(?:top:|new:)?" + _JWT_PATTERN, re.IGNORECASE)
_CREDENTIAL_QUERY = re.compile(
    r"([?&](?:access_?token|refresh_?token|api_?key|client_?secret|x-amz-security-token|x-amz-signature)=)[^&\s\"']+",
    re.IGNORECASE,
)


class _UsageError(ValueError):
    pass


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        # A redirect must never forward credentials or silently change POST to GET.
        return None


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        # argparse's usual message can echo an entire confidential argument.
        raise _UsageError("参数格式错误；使用 --help 查看用法")


def _redact(value, known_secrets, cursor_paths=(), path=()):
    if isinstance(value, dict):
        return {
            _redact(str(key), known_secrets): "[REDACTED]" if re.sub(r"[^a-z0-9]", "", str(key).lower()) in _SENSITIVE
            else _redact(item, known_secrets, cursor_paths, path + (str(key),))
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item, known_secrets, cursor_paths, path + (None,)) for item in value]
    if isinstance(value, str):
        for secret in sorted((s for s in known_secrets if s), key=len, reverse=True):
            value = value.replace(secret, "[REDACTED]")
        # A standalone JWT-shaped cursor is opaque paging data at these documented paths.
        if path in cursor_paths and _JWT_CURSOR.fullmatch(value):
            return value
        return _CREDENTIAL_QUERY.sub(r"\1[REDACTED]", _CREDENTIAL_TEXT.sub("[REDACTED]", value))
    return value


def _parse_args(argv):
    parser = _Parser(description="调用当前业务接口，并保存脱敏后的完整响应。", allow_abbrev=False)
    parser.add_argument("params", nargs="?", help="JSON object 参数")
    parser.add_argument("--params-file", help="UTF-8 JSON 文件（支持 BOM）")
    parser.add_argument("--inline", action="store_true", help="全量输出，仍保存文件")
    parser.add_argument("--no-cache", action="store_true", help="禁用缓存读写，仍保存响应")
    args = parser.parse_args(argv)
    if (args.params is None) == (args.params_file is None):
        raise _UsageError("必须且只能提供 JSON 参数或 --params-file")
    try:
        raw = Path(args.params_file).read_text(encoding="utf-8-sig") if args.params_file else args.params
        params = json.loads(raw, parse_constant=lambda _value: (_ for _ in ()).throw(ValueError()))
    except (OSError, UnicodeError, ValueError):
        raise _UsageError("无法读取合法 UTF-8 JSON 参数") from None
    if not isinstance(params, dict):
        raise _UsageError("JSON 参数必须是 object")
    return args, params


def _configuration():
    key = os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY")
    if not key:
        raise _UsageError("缺少 LinkFox Key；请配置 LINKFOX_AGENT_API_KEY 或 LINKFOXAGENT_API_KEY")
    base = (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")
    parsed = urlsplit(base)
    if (parsed.scheme not in ("http", "https") or not parsed.hostname or parsed.username
            or parsed.password or parsed.query or parsed.fragment):
        raise _UsageError("LINKFOX_TOOL_GATEWAY 必须是无认证信息、query 和 fragment 的 HTTP(S) 地址")
    headers = {
        "REQUEST_MODE": "skill",
        "Authorization": key,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": "LinkFox-Skill/2.0",
    }
    for name in ("SESSION_ID", "MESSAGE_ID", "MODE_ID", "APP_NAME"):
        headers[name] = os.environ.get(name, "")
    for name, value in headers.items():
        if "\r" in value or "\n" in value:
            raise _UsageError("请求头 %s 含非法换行" % name)
        try:
            value.encode("latin-1")
        except UnicodeError:
            raise _UsageError("请求头 %s 无法编码为 Latin-1" % name) from None
    return base, key, headers


def _inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def _atomic_write(path, payload):
    encoded = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
    handle, temporary = tempfile.mkstemp(prefix=".write-", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(encoded)
        os.replace(temporary, str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def _probe(path):
    handle, name = tempfile.mkstemp(prefix=".probe-", dir=str(path))
    os.close(handle)
    os.unlink(name)


@contextmanager
def _meta_lock(path):
    lock_path = path.with_suffix(".lock")
    if not _inside(lock_path, path.parent):
        raise _UsageError("会话元数据锁路径越界")
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt
            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            if os.name == "nt":
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


def _read_meta(path):
    with path.open("r+", encoding="utf-8") as stream:
        meta = json.load(stream)
    if not isinstance(meta, dict) or not all(
        isinstance(meta.get(field, []), list) for field in ("skills_called", "data_files")
    ):
        raise _UsageError("会话元数据格式不正确")
    return meta


def _prepare_output(slug, use_cache, known_secrets=()):
    cwd = Path.cwd().resolve()
    root = cwd / "linkfox"
    if not _inside(root, cwd):
        raise _UsageError("linkfox 输出路径越出当前工作目录")
    sid = (os.environ.get("SESSION_ID") or "").strip() or _GENERATED_SESSION
    if sid in (".", "..") or any(c in sid for c in '/\\:\x00'):
        raise _UsageError("SESSION_ID 必须是单个会话目录名")
    if _redact(sid, known_secrets) != sid:
        raise _UsageError("SESSION_ID 不能包含凭据")
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", slug):
        raise _UsageError("无效的输出标识")
    date = time.strftime("%Y-%m-%d")
    session = root / date / sid
    data = session / "data"
    cache = root / ".cache" / slug
    for directory in (root, session, data) + ((cache,) if use_cache else ()):
        if not _inside(directory, root):
            raise _UsageError("输出目录越出当前任务 linkfox 路径")
        directory.mkdir(parents=True, exist_ok=True)
        _probe(directory)
    meta_path = session / "_meta.json"
    if not _inside(meta_path, root):
        raise _UsageError("会话元数据路径越界")
    with _meta_lock(meta_path):
        if meta_path.exists():
            _read_meta(meta_path)
        else:
            meta = {"session_id": sid, "date": date, "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                    "skills_called": [], "data_files": [], "deliverables": [], "media_files": []}
            _atomic_write(meta_path, meta)
    return data, cache, meta_path


def _decode(body):
    try:
        decoded = body.decode("utf-8")
    except UnicodeError:
        return {"error": "响应不是有效 UTF-8"}
    try:
        payload = json.loads(decoded, parse_constant=lambda _value: (_ for _ in ()).throw(ValueError()))
        if isinstance(payload, dict):
            return payload
        return {"error": "响应 JSON 必须是 object"}
    except ValueError:
        pass
    try:
        root = ElementTree.fromstring(decoded)
        if root.tag.rsplit("}", 1)[-1] == "ToolErrorResponse":
            fields = {node.tag.rsplit("}", 1)[-1]: node.text or "" for node in root}
            payload = {"errcode": fields.get("errcode"), "errmsg": fields.get("errmsg", "")}
            request_id = fields.get("requestId")
            if request_id and request_id.strip():
                payload["requestId"] = request_id
            return payload
    except ElementTree.ParseError:
        pass
    return {"error": "网关返回空体或无法识别的 JSON/XML 响应"}


def _request(url, params, headers, timeout=TIMEOUT_SECONDS):
    request_id = str(uuid4())
    request = Request(url, data=json.dumps(params, ensure_ascii=False, allow_nan=False).encode("utf-8"),
                      headers={**headers, "X-Request-Id": request_id}, method="POST")
    try:
        try:
            response = build_opener(_NoRedirect()).open(request, timeout=timeout)
        except HTTPError as error:
            response = error
        with response:
            status, body, received_headers = response.status, response.read(), response.headers
    except (URLError, TimeoutError, HTTPException, OSError):
        return None, {"error": "请求失败或超时；未自动重试，请核对原查询状态", "requestId": request_id}
    payload = _decode(body)
    payload["httpStatus"] = status
    gateway_request_id = received_headers.get("X-Request-Id") if received_headers else None
    payload.setdefault("requestId", gateway_request_id or request_id)
    for header, field in (("X-Cost-Token", "costToken"), ("X-Cost-Credit", "costCredit")):
        value = received_headers.get(header) if received_headers else None
        if value is not None:
            try:
                payload[field] = int(value)
            except ValueError:
                payload[field] = value
    return status, payload


def _gateway_ok(status, payload):
    if type(status) is not int or not 200 <= status < 300 or not isinstance(payload, dict) or "error" in payload:
        return False
    code = payload.get("errcode")
    if code is None or (isinstance(code, str) and not code.strip()):
        return True
    if isinstance(code, bool):
        return False
    try:
        numeric = Decimal(str(code))
        return numeric.is_finite() and numeric == numeric.to_integral_value() and 200 <= numeric < 300
    except (InvalidOperation, ValueError, TypeError, OverflowError):
        return False


def _success(status, payload, business_ok):
    return _gateway_ok(status, payload) and (business_ok(status, payload) if business_ok else True)


def _cache_key(base, api_path, slug, params, key, headers):
    identity = hashlib.sha256(key.encode("utf-8")).hexdigest()
    context = {name: headers.get(name, "") for name in ("MODE_ID", "APP_NAME")}
    value = {"gateway": base, "endpoint": api_path, "operation": slug,
             "identity": identity, "context": context, "params": params}
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _read_cache(path, ttl, business_ok):
    if not path.exists():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        created = value.get("createdAt")
        if type(created) not in (int, float) or not 0 <= time.time() - created < ttl:
            return None
        payload = value.get("response")
        return payload if _success(200, payload, business_ok) else None
    except (OSError, UnicodeError, ValueError, AttributeError, TypeError):
        return None


def _default_summary(payload):
    best = ["", None]
    def visit(value, path):
        if isinstance(value, list):
            if best[1] is None or len(value) > len(best[1]):
                best[:] = [path, value]
        elif isinstance(value, dict):
            for key, item in value.items():
                visit(item, path + "." + str(key) if path else str(key))
    visit(payload, "")
    result = {"topLevelKeys": list(payload)}
    for name in ("errcode", "errmsg", "error", "costToken", "costCredit"):
        if name in payload:
            result[name] = payload[name]
    if best[1] is not None:
        samples = []
        for item in best[1][:3]:
            encoded = json.dumps(item, ensure_ascii=False)
            samples.append(item if len(encoded.encode("utf-8")) <= 1000 else {"preview": encoded[:300], "truncated": True})
        result.update({"listPath": best[0], "count": len(best[1]), "firstThree": samples})
    return result


def _print_json(payload):
    try:
        print(json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False))
    except UnicodeEncodeError:
        print(json.dumps(payload, ensure_ascii=True, indent=2, allow_nan=False))


def _print_saved_path(path):
    try:
        print("Saved full response: " + path)
    except UnicodeEncodeError:
        print("Saved full response: " + json.dumps(path, ensure_ascii=True))


def run(api_path, slug, argv=None, *, validate_params=None, business_ok=None,
        summary_builder=None, cache_ttl=86400, timeout=TIMEOUT_SECONDS, file_label=None,
        cursor_paths=()):
    """Run one explicit request; return 0 for completed success, 1 for setup,
    2 for HTTP/gateway/business/incomplete results. There are no automatic retries.
    Callbacks receive the original parsed params or actual (HTTP status, payload).
    """
    known = [os.environ.get(name, "") for name in ("LINKFOX_AGENT_API_KEY", "LINKFOXAGENT_API_KEY")]
    try:
        args, params = _parse_args(sys.argv[1:] if argv is None else argv)
        base, key, headers = _configuration()
        if not isinstance(api_path, str) or not api_path.startswith("/") or api_path.startswith("//") or any(c in api_path for c in "?#\\"):
            raise _UsageError("无效的业务端点路径")
        if file_label is not None and not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", file_label):
            raise _UsageError("无效的文件标识")
        if validate_params:
            validate_params(params)
        use_cache = not args.no_cache and cache_ttl > 0
        data_dir, cache_dir, meta_path = _prepare_output(slug, use_cache, known)
        cache_path = cache_dir / (_cache_key(base, api_path, slug, params, key, headers) + ".json") if use_cache else None
        if cache_path is not None and not _inside(cache_path, Path.cwd().resolve() / "linkfox"):
            raise _UsageError("缓存路径越界")
        payload = _read_cache(cache_path, cache_ttl, business_ok) if use_cache else None
        hit = payload is not None
        if hit:
            status = 200
        else:
            status, payload = _request(base + api_path, params, headers, timeout)
        success = bool(_success(status, payload, business_ok))
        clean = _redact(payload, known, cursor_paths if success else ())
        output_path = data_dir / ((file_label or slug) + "-" + str(time.time_ns()) + "-" + secrets.token_hex(3) + ".json")
        _atomic_write(output_path, clean)
        with _meta_lock(meta_path):
            meta = _read_meta(meta_path)
            if slug not in meta.setdefault("skills_called", []):
                meta["skills_called"].append(slug)
            meta.setdefault("data_files", []).append(output_path.relative_to(meta_path.parent).as_posix())
            meta["last_used_at"] = time.strftime("%Y-%m-%dT%H:%M:%S%z")
            _atomic_write(meta_path, _redact(meta, known))
        if use_cache and not hit and success:
            _atomic_write(cache_path, {"createdAt": time.time(), "response": clean})
        _print_saved_path(_redact(str(output_path), known))
        if hit:
            print("Cache hit (费用字段为原请求记录，本次未发送请求)")
        encoded = json.dumps(clean, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
        if args.inline or len(encoded) <= SMALL_THRESHOLD:
            _print_json(clean)
        else:
            summary = summary_builder(status, clean) if summary_builder else _default_summary(clean)
            _print_json(_redact(summary, known))
        if not success:
            print("请求未完成或失败；请从保存的诊断核对状态，不自动重放", file=sys.stderr)
        return 0 if success else 2
    except SystemExit as exc:
        return int(exc.code or 0)
    except (_UsageError, ValueError) as exc:
        print(_redact(str(exc), known), file=sys.stderr)
        return 1
    except (OSError, UnicodeError, TypeError):
        print("无法安全读取或保存本次结果；请求未自动重试", file=sys.stderr)
        return 1
