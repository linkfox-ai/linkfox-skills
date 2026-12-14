#!/usr/bin/env python3
"""LinkFox 通用 API 调用、脱敏、会话数据落盘和命令行输出（基于平台代理金样适配）。"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import secrets
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.parse import unquote_plus
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

# 响应小于等于该字节数时，落盘后全量输出
SMALL_THRESHOLD = 8000
SUMMARY_MAX_BYTES = 6000
CACHE_TTL_SEC = 24 * 60 * 60

_SESSION_CACHE: dict[str, str] = {}

_XML_ERROR_FIELDS = {
    "errcode": "errcode",
    "errmsg": "errmsg",
    "code": "code",
    "errorcode": "errorCode",
    "requestid": "requestId",
    "traceid": "traceId",
}

SECRET_KEYS = frozenset({
    "authorization",
    "accesstoken",
    "refreshtoken",
    "proxytoken",
    "token",
    "appsecret",
    "secret",
    "secretkey",
    "accesskeyid",
    "accesskeysecret",
    "securitytoken",
    "apikey",
    "clientsecret",
    "credential",
    "credentials",
    "idtoken",
    "password",
    "sessiontoken",
    "filebase64",
    "authorizeurl",
})

_SUMMARY_SKIP_KEYS = frozenset({"resolvedQuery", "developerProxy", "graphqlProxy", "uploadMedia"})
_TOKEN_VALUE_RE = re.compile(r"\b(?:ebay_user_|ebay_app_)[A-Za-z0-9_.-]{4,}\b")
_BEARER_VALUE_RE = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{8,}")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="backslashreplace")
            except Exception:
                pass


def normalized_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def get_api_base() -> str:
    """网关基础地址：env LINKFOX_TOOL_GATEWAY 优先，缺省回退正式地址。"""
    return (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")


def get_api_url(api_path: str) -> str:
    return get_api_base() + api_path


def get_api_key() -> str:
    """读取环境变量 API Key；缺失时输出提示并非零退出。"""
    _configure_stdio()
    key = (os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY") or "").strip()
    if not key:
        print("API Key 未配置：请设置 LINKFOX_AGENT_API_KEY（或 LINKFOXAGENT_API_KEY），详见 references/onboarding.md", file=sys.stderr)
        sys.exit(1)
    return key


def _decode_gateway_body(raw: bytes, http_status: int | None, reason: str = "") -> dict:
    if raw:
        try:
            parsed = json.loads(raw.decode("utf-8"))
            if isinstance(parsed, dict):
                return parsed
        except (ValueError, UnicodeError):
            pass
        stripped = raw.lstrip()
        if stripped.startswith(b"<") and b"<!DOCTYPE" not in raw.upper():
            try:
                root = ElementTree.fromstring(raw)
                tag = root.tag.split("}")[-1]
                if tag == "ToolErrorResponse":
                    out: dict = {}
                    for child in root:
                        key = normalized_key(child.tag.rsplit("}", 1)[-1])
                        if child.text and key in _XML_ERROR_FIELDS:
                            out[_XML_ERROR_FIELDS[key]] = child.text.strip()
                    raw_code = str(out.get("errcode", "")).strip()
                    if re.fullmatch(r"[0-9]{1,9}", raw_code):
                        out["errcode"] = int(raw_code)
                    else:
                        out["errcode"] = http_status or "TOOL_ERROR"
                    out.setdefault("errmsg", f"HTTP {http_status}: {reason}".strip())
                    return out
            except (ElementTree.ParseError, ValueError):
                pass
        snippet = raw.decode("utf-8", errors="replace")[:300]
        return {
            "errcode": http_status or "INVALID_GATEWAY_RESPONSE",
            "errmsg": f"HTTP {http_status}: 非 JSON 网关响应" if http_status else "非 JSON 网关响应",
            "rawSnippet": snippet,
        }
    return {
        "errcode": http_status or "EMPTY_GATEWAY_RESPONSE",
        "errmsg": f"HTTP {http_status}: {reason}" if http_status else "网关响应为空",
    }


def call_api(api_path: str, params: dict) -> tuple[int | None, dict]:
    """返回 (HTTP 状态码, 响应体 dict)；连接失败时状态码为 None。"""
    api_url = get_api_url(api_path)
    api_key = get_api_key()
    data = json.dumps(params, ensure_ascii=False).encode("utf-8")
    headers = {
        "REQUEST_MODE": "skill",
        "Authorization": api_key,
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "LinkFox-Skill/2.0",
        "SESSION_ID": os.environ.get("SESSION_ID", ""),
        "MESSAGE_ID": os.environ.get("MESSAGE_ID", ""),
        "MODE_ID": os.environ.get("MODE_ID", ""),
        "APP_NAME": os.environ.get("APP_NAME", ""),
    }
    req = Request(api_url, data=data, headers=headers, method="POST")
    opener = build_opener(_NoRedirect)
    try:
        with opener.open(req, timeout=150) as response:
            return response.status, _decode_gateway_body(response.read(), response.status, getattr(response, "reason", ""))
    except HTTPError as exc:
        with exc:
            body = exc.read() if exc.fp else b""
            return exc.code, _decode_gateway_body(body, exc.code, str(exc.reason))
    except (URLError, HTTPException, TimeoutError, OSError) as exc:
        reason = getattr(exc, "reason", None) or str(exc)
        return None, {"error": f"Connection failed: {reason}"}


def is_gateway_ok(http_status: int | None, payload: object) -> bool:
    """判定 HTTP 2xx 且 errcode 缺失、为空或为 2xx（0 和 false 不视为空）。"""
    if http_status is None or not (200 <= http_status < 300) or not isinstance(payload, dict):
        return False
    if payload.get("error"):
        return False
    if "errcode" not in payload or payload["errcode"] is None:
        return True
    errcode = payload["errcode"]
    if isinstance(errcode, bool):
        return False
    if isinstance(errcode, str):
        errcode = errcode.strip()
        if not errcode:
            return True
        if len(errcode) != 3 or not errcode.isascii() or not errcode.isdigit():
            return False
        errcode = int(errcode)
    return isinstance(errcode, (int, float)) and 200 <= errcode < 300 and errcode % 1 == 0


_is_cacheable = is_gateway_ok


def _collect_secrets(node: object, hidden_keys: frozenset[str]) -> set[str]:
    found: set[str] = set()
    if isinstance(node, dict):
        for k, v in node.items():
            if normalized_key(k) in hidden_keys and isinstance(v, str) and v:
                found.add(v)
            found.update(_collect_secrets(v, hidden_keys))
    elif isinstance(node, list):
        for item in node:
            found.update(_collect_secrets(item, hidden_keys))
    return found


def sanitize_payload(
    payload: object,
    *,
    api_key: str = "",
    extra_hidden_keys: frozenset[str] = frozenset(),
    keep_keys: frozenset[str] = frozenset(),
) -> object:
    """在写盘与打印前脱敏已知密钥、代理令牌与受保护字段。"""
    hidden = (SECRET_KEYS | extra_hidden_keys) - keep_keys
    secret_strings = {s for s in _collect_secrets(payload, hidden) if len(s) >= 6}
    if api_key:
        secret_strings.add(api_key)
    ordered = sorted(secret_strings, key=len, reverse=True)

    def clean(node: object) -> object:
        if isinstance(node, dict):
            return {
                clean(k): clean(v)
                for k, v in node.items()
                if normalized_key(k) not in hidden
            }
        if isinstance(node, list):
            return [clean(item) for item in node]
        if isinstance(node, str):
            text = node
            for secret in ordered:
                text = text.replace(secret, "[redacted]")
            text = _TOKEN_VALUE_RE.sub("[redacted_proxy_token]", text)
            text = _BEARER_VALUE_RE.sub("Bearer [redacted]", text)
            return text
        return node

    return clean(payload)


def _cache_key(api_path: str, params: dict, api_key: str) -> str:
    identity = hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:16]
    raw = json.dumps(
        {"gateway": get_api_base(), "api_path": api_path, "identity": identity, "params": params},
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _cache_path(slug: str, api_path: str, params: dict, api_key: str) -> Path:
    cache_dir = Path.cwd().resolve() / "linkfox" / ".cache" / slug
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / f"{slug}-{_cache_key(api_path, params, api_key)}.json"


def _load_cache(path: Path) -> dict | None:
    if not path.is_file():
        return None
    if time.time() - path.stat().st_mtime > CACHE_TTL_SEC:
        return None
    try:
        with path.open(encoding="utf-8") as handle:
            cached = json.load(handle)
        if not isinstance(cached, dict) or cached.get("_cache_version") != 1:
            return None
        payload = cached.get("body")
        if isinstance(payload, dict):
            payload["_cache"] = {"hit": True}
            return payload
    except (OSError, json.JSONDecodeError):
        return None
    return None


def _save_cache(path: Path, payload: dict, http_status: int | None) -> None:
    if not is_gateway_ok(http_status, payload):
        return
    temp = path.with_name(f".{secrets.token_hex(8)}.tmp")
    try:
        with temp.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump({"_cache_version": 1, "http_status": http_status, "body": payload}, handle, ensure_ascii=False, indent=2)
        temp.replace(path)
    except OSError:
        temp.unlink(missing_ok=True)


def _find_main_list(obj: object) -> tuple[str | None, list | None]:
    best: tuple[str | None, list | None, int] = (None, None, -1)

    def walk(node: object, path: str) -> None:
        nonlocal best
        if isinstance(node, list):
            if len(node) > best[2]:
                best = (path, node, len(node))
        elif isinstance(node, dict):
            for k, v in node.items():
                if not path and k in _SUMMARY_SKIP_KEYS:
                    continue
                walk(v, f"{path}.{k}" if path else k)

    walk(obj, "")
    return best[0], best[1]


def _compact_sample(node: object, *, depth: int = 0) -> object:
    """递归裁剪样本中的深层大数组与超长字符串，防止摘要模式倾倒海量输出。"""
    if isinstance(node, str):
        return node if len(node) <= 180 else node[:180] + f"... (+{len(node) - 180} chars)"
    if isinstance(node, list):
        if depth >= 3:
            return f"[list length={len(node)}]"
        if len(node) <= 3:
            return [_compact_sample(item, depth=depth + 1) for item in node]
        kept = [_compact_sample(item, depth=depth + 1) for item in node[:3]]
        kept.append(f"... (+{len(node) - 3} more)")
        return kept
    if isinstance(node, dict):
        if depth >= 4:
            return f"{{dict keys={list(node.keys())[:6]}}}"
        items = list(node.items())
        out = {k: _compact_sample(v, depth=depth + 1) for k, v in items[:15]}
        if len(items) > 15:
            out["..."] = f"+{len(items) - 15} more keys"
        return out
    return node


def summarize(result: object) -> None:
    """打印紧凑且受大小上限保护的摘要。"""
    if not isinstance(result, dict):
        print(f"Response type: {type(result).__name__}")
        print(json.dumps(result, ensure_ascii=False)[:500])
        return

    lines: list[str] = [f"Top-level keys: {list(result.keys())}"]
    for key in (
        "success",
        "errcode",
        "errmsg",
        "transportHttpStatus",
        "resolvedMethod",
        "resolvedPath",
        "marketplaceId",
        "status",
        "requestId",
        "ebayUserId",
        "total",
        "count",
        "location",
        "etag",
        "retryAfter",
    ):
        if key in result and isinstance(result[key], (int, float, bool, str)):
            lines.append(f"  {key}: {result[key]}")

    data_node = result.get("data")
    if isinstance(data_node, dict):
        for key in ("total", "size", "count", "limit", "offset", "next", "prev", "href"):
            if key in data_node and isinstance(data_node[key], (int, float, bool, str)):
                val = data_node[key]
                if isinstance(val, str) and len(val) > 140:
                    val = val[:140] + "..."
                lines.append(f"  data.{key}: {val}")
        # 若为类目属性列表（getItemAspects），优先汇总全部必填属性名
        aspects = data_node.get("aspects")
        if isinstance(aspects, list) and aspects and isinstance(aspects[0], dict) and "localizedAspectName" in aspects[0]:
            req_names = [
                a.get("localizedAspectName")
                for a in aspects
                if isinstance(a, dict) and (a.get("aspectConstraint") or {}).get("aspectRequired") is True
            ]
            if req_names:
                lines.append(f"  requiredAspects ({len(req_names)}): {', '.join(str(n) for n in req_names[:30])}")

    list_path, main_list = _find_main_list(result)
    if list_path is not None and main_list:
        lines.append(f"\nMain list field: `{list_path}` (length={len(main_list)})")
        sample = [_compact_sample(item, depth=1) for item in main_list[:3]]
        sample_text = json.dumps(sample, indent=2, ensure_ascii=False)
        if len(sample_text.encode("utf-8")) > SUMMARY_MAX_BYTES:
            sample_text = sample_text[:SUMMARY_MAX_BYTES] + "\n... [summary truncated; read saved JSON file for full data]"
        lines.append(f"Sample (first {len(sample)} of {len(main_list)}):")
        lines.append(sample_text)

    output = "\n".join(lines)
    if len(output.encode("utf-8")) > SUMMARY_MAX_BYTES + 1200:
        output = output[: SUMMARY_MAX_BYTES + 1000] + "\n... [summary truncated; read saved JSON file for full data]"
    print(output)


@contextmanager
def _session_meta_lock(session_dir: Path):
    lock_path = session_dir / "_meta.lock"
    if lock_path.exists() and lock_path.is_symlink():
        raise ValueError("会话锁路径不允许软链接")
    with lock_path.open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock.fileno(), fcntl.LOCK_UN)


def _format_iso(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(ts))


def _resolve_session_id(ts: float) -> str:
    env = (os.environ.get("SESSION_ID") or "").strip()
    if env:
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", env) or env.endswith("."):
            raise ValueError("SESSION_ID 不是合法的会话目录名")
        return env
    if "_auto" not in _SESSION_CACHE:
        _SESSION_CACHE["_auto"] = time.strftime("%H%M%S", time.localtime(ts)) + "-" + secrets.token_hex(3)
    return _SESSION_CACHE["_auto"]


def _strict_linkfox_root() -> Path:
    cwd = Path.cwd().resolve()
    root = cwd / "linkfox"
    if root.exists() and root.is_symlink():
        raise ValueError("当前目录 linkfox 不允许为软链接")
    root.mkdir(parents=True, exist_ok=True)
    if root.resolve() != root:
        raise ValueError("当前目录 linkfox 路径异常")
    return root


def _atomic_write_json(path: Path, data: dict) -> None:
    staging = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.tmp")
    try:
        with staging.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
        staging.replace(path)
    finally:
        staging.unlink(missing_ok=True)


def _preflight_output(slug: str, ts: float) -> tuple[Path, Path, object]:
    """发请求前检查当前工作目录 linkfox/<日期>/<session>/data/ 与 _meta.json 可写性。"""
    root = _strict_linkfox_root()
    date_str = time.strftime("%Y-%m-%d", time.localtime(ts))
    sid = _resolve_session_id(ts)
    session_dir = root / date_str / sid
    data_dir = session_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    if data_dir.resolve() != data_dir:
        raise ValueError("会话输出目录越界或包含重定向路径")

    meta_path = session_dir / "_meta.json"
    with _session_meta_lock(session_dir):
        if meta_path.exists():
            if meta_path.is_symlink():
                raise ValueError("会话元数据不允许为软链接")
            with meta_path.open("r", encoding="utf-8") as handle:
                record = json.load(handle)
            if not isinstance(record, dict):
                raise ValueError("会话元数据格式无效")
            probe = session_dir / f"._meta-probe-{uuid.uuid4().hex[:8]}.tmp"
            try:
                _atomic_write_json(probe, {})
            finally:
                probe.unlink(missing_ok=True)
        else:
            meta = {
                "session_id": sid,
                "date": date_str,
                "started_at": _format_iso(ts),
                "skills_called": [],
                "deliverables": [],
                "data_files": [],
                "media_files": [],
            }
            _atomic_write_json(meta_path, meta)
            index_path = root / "index.jsonl"
            with index_path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(
                    json.dumps(
                        {
                            "session_id": sid,
                            "date": date_str,
                            "path": session_dir.relative_to(root).as_posix(),
                            "started_at": _format_iso(ts),
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )

    stamp = datetime.fromtimestamp(ts).strftime("%H%M%S%f")
    out_path = data_dir / f"{slug}-{stamp}-{uuid.uuid4().hex[:6]}.json"
    handle = out_path.open("x", encoding="utf-8", errors="backslashreplace", newline="\n")
    return session_dir, out_path, handle


def _update_meta(session_dir: Path, slug: str, out_path: Path, ts: float) -> None:
    meta_path = session_dir / "_meta.json"
    skill_name = Path(__file__).resolve().parents[1].name
    rel = out_path.relative_to(session_dir).as_posix()
    with _session_meta_lock(session_dir):
        with meta_path.open("r", encoding="utf-8") as handle:
            meta = json.load(handle)
        skills = meta.setdefault("skills_called", [])
        for name in (skill_name, slug):
            if name and name not in skills:
                skills.append(name)
        files = meta.setdefault("data_files", [])
        if rel not in files:
            files.append(rel)
        meta["last_used_at"] = _format_iso(ts)
        _atomic_write_json(meta_path, meta)


def parse_cli_json(argv: list[str] | None = None, *, default_empty: bool = False) -> tuple[dict, bool, bool]:
    """解析 '<JSON 参数>' 或 --params-file（兼容 UTF-8 BOM），以及 --inline / --no-cache。"""
    _configure_stdio()
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("params", nargs="?", help="JSON 参数对象字符串（Windows PowerShell 推荐使用 --params-file）")
    parser.add_argument("--params-file", dest="params_file", help="UTF-8（兼容带 BOM）JSON 参数文件路径")
    parser.add_argument("--inline", action="store_true", help="强制完整打印，同时保存完整响应")
    parser.add_argument("--no-cache", dest="no_cache", action="store_true", help="跳过本地缓存读写")
    args = parser.parse_args(argv)

    if args.params_file and args.params:
        print("不能同时传入位置 JSON 参数与 --params-file", file=sys.stderr)
        sys.exit(2)
    if args.params_file:
        try:
            raw_text = Path(args.params_file).read_text(encoding="utf-8-sig")
        except OSError as exc:
            print(f"无法读取参数文件 {args.params_file}: {exc}", file=sys.stderr)
            sys.exit(2)
    elif args.params is not None:
        raw_text = args.params
    elif default_empty:
        return {}, args.inline, args.no_cache
    else:
        print(
            f"Usage: {os.path.basename(sys.argv[0])} '<JSON parameters>' [--inline] [--no-cache] [--params-file <file>]",
            file=sys.stderr,
        )
        sys.exit(2)

    try:
        parsed = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        print(
            f"Invalid parameter format: {exc}（Windows PowerShell 建议使用 --params-file <JSON文件> 避免单引号内双引号被剥离）",
            file=sys.stderr,
        )
        sys.exit(2)
    if not isinstance(parsed, dict):
        print("JSON parameters must be an object", file=sys.stderr)
        sys.exit(2)
    return parsed, args.inline, args.no_cache


def run(
    api_path: str,
    slug: str,
    argv: list[str] | None = None,
    *,
    allow_cache: bool = True,
    postprocess=None,
    transient_output=None,
    extra_hidden_keys: frozenset[str] = frozenset(),
) -> int:
    """运行通用命令行请求、落盘、脱敏、摘要输出，并返回退出码。"""
    _configure_stdio()
    params, inline, no_cache = parse_cli_json(argv)
    use_cache = allow_cache and not no_cache
    api_key = get_api_key()

    ts = time.time()
    try:
        session_dir, out_path, handle = _preflight_output(slug, ts)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"当前工作目录下的 LinkFox 会话输出或元数据不可写: {exc}", file=sys.stderr)
        sys.exit(2)

    http_status: int | None = None
    raw_result: dict
    cache_path: Path | None = None
    try:
        with handle:
            cached = None
            if use_cache:
                cache_path = _cache_path(slug, api_path, params, api_key)
                cached = _load_cache(cache_path)
            if cached is not None:
                http_status, raw_result = 200, cached
            else:
                http_status, raw_result = call_api(api_path, params)
                if use_cache and cache_path is not None:
                    safe_for_cache = sanitize_payload(raw_result, api_key=api_key, extra_hidden_keys=extra_hidden_keys)
                    if isinstance(safe_for_cache, dict):
                        _save_cache(cache_path, safe_for_cache, http_status)

            gateway_ok = is_gateway_ok(http_status, raw_result)
            if postprocess is not None:
                success, final_result = postprocess(http_status, raw_result, gateway_ok)
            else:
                success, final_result = gateway_ok, dict(raw_result)

            transient_text = transient_output(raw_result) if (transient_output and success) else None
            if transient_text:
                decoded = unquote_plus(transient_text)
                if api_key in transient_text or api_key in decoded or _TOKEN_VALUE_RE.search(decoded):
                    transient_text = None
                    success = False
                    final_result["error"] = "INVALID_TRANSIENT_OUTPUT"

            safe_result = sanitize_payload(
                final_result,
                api_key=api_key,
                extra_hidden_keys=extra_hidden_keys,
            )
            if isinstance(safe_result, dict):
                safe_result["success"] = bool(success)

            serialized = json.dumps(safe_result, ensure_ascii=False, indent=2)
            handle.write(serialized)
            handle.flush()
    except OSError as exc:
        out_path.unlink(missing_ok=True)
        print(f"Failed to save response to {out_path}: {exc}", file=sys.stderr)
        sys.exit(1)

    try:
        _update_meta(session_dir, slug, out_path, ts)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"响应已保存，但更新会话元数据失败: {exc}", file=sys.stderr)
        sys.exit(1)

    encoded_len = len(serialized.encode("utf-8"))
    print(f"Saved full response: {out_path} ({encoded_len} bytes)")
    if isinstance(raw_result, dict) and raw_result.get("_cache", {}).get("hit") and cache_path is not None:
        print(f"Cache hit: {cache_path}")

    if inline or encoded_len <= SMALL_THRESHOLD:
        print(serialized)
    else:
        summarize(safe_result)

    if transient_text:
        print(f"Authorization URL (one-time, not saved to disk): {transient_text}")
        print("警告：必须在你日常登录店铺的安全IP（或紫鸟浏览器）下打开授权链接！")

    if not success:
        sys.exit(1)
    return 0
