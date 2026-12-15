"""LinkFox gateway transport and session output."""
import argparse
from contextlib import contextmanager, suppress
from datetime import datetime
from http.client import HTTPException
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import uuid
from urllib.error import HTTPError
import time
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

LIMIT = 8000
XML_ERROR_FIELDS = {
    "errcode": "errcode", "errmsg": "errmsg", "code": "code", "errorcode": "errorCode",
    "requestid": "requestId", "traceid": "traceId",
}
CODE_FIELDS = ("errcode", "errorCode", "code")
ID_FIELDS = ("requestId", "request_id", "traceId", "RequestId", "TraceId")
DIAGNOSTIC_FIELDS = (
    "success", *ID_FIELDS, "status", "error", "httpStatus", *CODE_FIELDS,
    "msg", "errmsg", "costToken", "costTime", "localCacheHit",
)
SECRET_KEYS = {
    "authorization", "accesstoken", "refreshtoken", "token", "appsecret",
    "secret", "secretkey", "accesskeyid", "accesskeysecret", "securitytoken",
    "apikey", "apitoken", "sign", "signature", "authorizeurl", "authorizationcode",
    "clientsecret", "credential", "credentials", "idtoken", "password", "sessiontoken",
    "ststoken", "stscredentials",
}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def get_api_base():
    return (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")


def get_api_key():
    return os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY") or ""


def configure_stdout():
    reconfigure = getattr(sys.stdout, "reconfigure", None)
    if callable(reconfigure):
        reconfigure(encoding="utf-8", errors="backslashreplace")


def gateway_request(path, params, key):
    base = get_api_base()
    headers = {
        "REQUEST_MODE": "skill",
        "Authorization": key,
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "LinkFox-Skill/2.0",
    }
    for name in ("SESSION_ID", "MESSAGE_ID", "MODE_ID", "APP_NAME"):
        headers[name] = os.environ.get(name, "")
    body = json.dumps(params).encode("utf-8")
    request = Request(base + path, body, headers, method="POST")
    try:
        with build_opener(NoRedirect).open(request, timeout=150) as response:
            return response.status, response.read()
    except HTTPError as error:
        with error:
            return error.code, error.read() if error.fp else b""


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
            if root.tag.split("}")[-1] == "ToolErrorResponse":
                result = {"error": "TOOL_ERROR"}
                for child in root:
                    name = normalized(child.tag.rsplit("}", 1)[-1])
                    if child.text and (name in XML_ERROR_FIELDS or name in SECRET_KEYS):
                        result[XML_ERROR_FIELDS.get(name, name)] = child.text.strip()
                errcode = result.get("errcode", "")
                result["errcode"] = int(errcode) if re.fullmatch(r"[0-9]{1,9}", errcode) else "TOOL_ERROR"
                return result
        except (ElementTree.ParseError, ValueError, LookupError):
            pass
    return {"errcode": "INVALID_GATEWAY_RESPONSE"}


def gateway_success(status, payload):
    if payload.get("error"):
        return False
    if str(payload.get("success")).strip().lower() in ("false", "0"):
        return False
    if payload.get("errorCode") not in (None, "", 0, "0", 200, "200"):
        return False
    errcode = payload.get("errcode")
    if isinstance(errcode, str):
        errcode = errcode.strip()
        if len(errcode) == 3 and errcode.isascii() and errcode.isdigit():
            errcode = int(errcode)
    return 200 <= status < 300 and (
        errcode in (None, "") or type(errcode) in (int, float)
        and 200 <= errcode < 300 and errcode % 1 == 0
    )


def normalized(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def secret_values(node, fields):
    if isinstance(node, dict):
        for name, value in node.items():
            if normalized(name) in fields and isinstance(value, str) and value:
                yield value
            yield from secret_values(value, fields)
    elif isinstance(node, list):
        for value in node:
            yield from secret_values(value, fields)


def sanitize(payload, key):
    hidden = SECRET_KEYS
    known = {key, *secret_values(payload, hidden)}
    secrets = sorted(known, key=len, reverse=True)

    def clean(value):
        if isinstance(value, dict):
            return {clean(name): clean(item) for name, item in value.items()
                    if normalized(name) not in hidden}
        if isinstance(value, list):
            return [clean(item) for item in value]
        if isinstance(value, str):
            for secret in secrets:
                value = value.replace(secret, "[redacted]")
        return value

    return clean(payload)


@contextmanager
def lock_metadata(meta):
    lock_path = meta.with_suffix(".json.lock")
    if meta.resolve() != meta or lock_path.resolve() != lock_path:
        raise ValueError("会话元数据包含重定向路径")
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


def read_metadata(meta):
    with meta.open("r+", encoding="utf-8") as stream:
        record = json.load(stream)
    if not isinstance(record, dict) or any(
        not isinstance(record.get(field, []), list) for field in ("skills_called", "data_files")
    ):
        raise ValueError("会话元数据格式无效")
    return record


def write_metadata(meta, record):
    staging = meta.with_name(f"._meta-{uuid.uuid4().hex}.tmp")
    stream = staging.open("x", encoding="utf-8")
    try:
        with stream:
            json.dump(record, stream, indent=2)
        staging.replace(meta)
    finally:
        staging.unlink(missing_ok=True)


def check_metadata_replace(meta):
    probe = meta.with_name(f"._meta-check-{uuid.uuid4().hex}.tmp")
    with probe.open("x", encoding="utf-8"):
        pass
    try:
        write_metadata(probe, {})
    finally:
        probe.unlink(missing_ok=True)


def output_path(slug):
    now = datetime.now()
    sid = os.environ.get("SESSION_ID") or now.strftime("%H%M%S") + "-" + uuid.uuid4().hex[:8]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", sid) or sid.endswith("."):
        raise ValueError("SESSION_ID 不是有效的会话目录名")
    cwd = Path.cwd().resolve()
    expected = cwd / "linkfox" / now.strftime("%Y-%m-%d") / sid
    data = expected / "data"
    if data.resolve() != data:
        raise ValueError("会话目录包含重定向路径")
    data.mkdir(parents=True, exist_ok=True)
    meta = expected / "_meta.json"
    with lock_metadata(meta):
        if meta.exists():
            read_metadata(meta)
            check_metadata_replace(meta)
        else:
            write_metadata(meta, {"session_id": sid, "date": now.strftime("%Y-%m-%d"),
                                  "started_at": now.astimezone().isoformat(), "skills_called": [],
                                  "deliverables": [], "data_files": [], "media_files": []})
    return data / (slug + "-" + now.strftime("%H%M%S%f") + "-" + uuid.uuid4().hex[:8] + ".json")


def register_output(path):
    session = path.parent.parent
    meta = session / "_meta.json"
    skill = Path(__file__).resolve().parents[1].name
    with lock_metadata(meta):
        record = read_metadata(meta)
        skills = record.setdefault("skills_called", [])
        if skill not in skills:
            skills.append(skill)
        record.setdefault("data_files", []).append(path.relative_to(session).as_posix())
        record["last_used_at"] = datetime.now().astimezone().isoformat()
        write_metadata(meta, record)


def summarize(result):
    best = ("", [])

    def visit(node, path):
        nonlocal best
        if isinstance(node, list) and (not best[0] or len(node) > len(best[1])):
            best = path, node
        elif isinstance(node, dict):
            for name, value in node.items():
                visit(value, path + "." + name if path else name)

    visit(result, "")
    summary = {"keys": list(result), **diagnostics(result)}
    if best[0]:
        with_list = {**summary, "listPath": best[0], "count": len(best[1]), "sample": []}
        if len(json.dumps(with_list, ensure_ascii=False, indent=2).encode("utf-8", "backslashreplace")) > LIMIT:
            return summary
        summary = with_list
        for row in best[1][:3]:
            summary["sample"].append(row)
            if len(json.dumps(summary, ensure_ascii=False, indent=2).encode("utf-8", "backslashreplace")) > LIMIT:
                summary["sample"].pop()
                break
    return summary


def diagnostics(result):
    return {name: result[name] for name in DIAGNOSTIC_FIELDS if name in result}


def cache_path(slug, path, params, key):
    identity = hashlib.sha256(key.encode("utf-8")).hexdigest()
    content = json.dumps([get_api_base(), path, identity, params], sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    return Path.cwd() / "linkfox" / ".cache" / slug / (digest + ".json")


def cached_result(path, key, response_error):
    try:
        if path.resolve() != path or not 0 <= time.time() - path.stat().st_mtime < 86400:
            return None
        record = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(record, dict) and gateway_success(200, record) and not response_error(record):
            return {**sanitize(record, key), "localCacheHit": True}
    except (OSError, ValueError, RuntimeError):
        pass
    return None


def write_cache(path, result):
    staging = path.with_name(f".{uuid.uuid4().hex}.tmp")
    try:
        if path.parent.resolve() != path.parent:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with staging.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, ensure_ascii=False)
        staging.replace(path)
    except (OSError, RuntimeError):
        pass
    finally:
        with suppress(OSError):
            staging.unlink(missing_ok=True)


def run(path, slug, *, response_error, cacheable=True):
    configure_stdout()
    parser = argparse.ArgumentParser(description=f"POST {path}")
    parser.add_argument("params", help="JSON object")
    parser.add_argument("--inline", action="store_true", help="Also print the full response")
    parser.add_argument("--no-cache", action="store_true", help="Skip both cache reads and writes")
    args = parser.parse_args()
    try:
        params = json.loads(args.params)
        if not isinstance(params, dict):
            raise ValueError("参数必须是 JSON 对象")
    except ValueError as exc:
        parser.error(str(exc))
    key = get_api_key()
    if not key:
        print("请配置 LINKFOX_AGENT_API_KEY 或 LINKFOXAGENT_API_KEY，见 references/onboarding.md", file=sys.stderr)
        return 2

    try:
        destination = output_path(slug + "-" + path.rsplit("/", 1)[-1])
        output = destination.open("x", encoding="utf-8")
    except (OSError, ValueError, RuntimeError):
        print("当前工作目录下的 LinkFox 会话输出或元数据不可写", file=sys.stderr)
        return 2

    cache = cache_path(slug, path, params, key) if cacheable and not args.no_cache else None
    result = cached_result(cache, key, response_error) if cache is not None else None
    hit = result is not None
    success = hit
    try:
        with output:
            if not hit:
                try:
                    status, raw = gateway_request(path, params, key)
                    payload = decode(raw)
                    accepted = gateway_success(status, payload)
                    error = response_error(payload) if accepted else None
                    success = accepted and not error
                    result = sanitize(payload, key)
                    if not success:
                        result["httpStatus"] = status
                        if error:
                            result["error"] = error
                except (HTTPException, OSError, ValueError):
                    result = {"error": "GATEWAY_REQUEST_FAILED"}
            serialized = json.dumps(result, ensure_ascii=False, indent=2)
            output.write(serialized)
        register_output(destination)
        if cache is not None and success and not hit:
            write_cache(cache, result)
    except (OSError, ValueError):
        print(f"保存响应或会话索引失败：{destination}", file=sys.stderr)
        return 1

    print(f"Saved full response: {destination}")
    if hit:
        print("Cache hit")
    if args.inline or len(serialized.encode("utf-8")) <= LIMIT:
        print(serialized)
    else:
        print(json.dumps(summarize(result), ensure_ascii=False, indent=2))
    return 0 if success else 1
