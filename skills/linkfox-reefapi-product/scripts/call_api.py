#!/usr/bin/env python3
"""LinkFox 通用 API 调用、缓存、会话数据落盘和命令行输出。"""

import argparse
import json
import hashlib
import os
from contextlib import contextmanager
from http.client import IncompleteRead
from pathlib import Path
import re
import sys
import time
import secrets
from tempfile import NamedTemporaryFile
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError


# 响应小于等于该字节数时，落盘后全量输出
SMALL_THRESHOLD = 8000
CACHE_TTL_SEC = 24 * 60 * 60

KEY_ENV = ("LINKFOX_AGENT_API_KEY", "LINKFOXAGENT_API_KEY")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def get_api_base() -> str:
    """网关基础地址：env LINKFOX_TOOL_GATEWAY 优先，缺省回退正式地址。"""
    return (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")

def get_api_url(api_path):
    return get_api_base() + api_path


def get_api_key():
    """按 LinkFox 约定读取 API Key。"""
    return os.environ.get(KEY_ENV[0]) or os.environ.get(KEY_ENV[1])


def call_api(api_path, params, api_key):
    """返回 (HTTP 状态码, 响应体)；连接失败时状态码为 None，无法解析的 2xx 响应体为 None。"""
    api_url = get_api_url(api_path)
    data = json.dumps(params).encode("utf-8")
    headers = {
        "REQUEST_MODE": "skill",
        "Authorization": api_key,
        "Content-Type": "application/json",
        "User-Agent": "LinkFox-Skill/2.0",
        "SESSION_ID": os.environ.get("SESSION_ID", ""),
        "MESSAGE_ID": os.environ.get("MESSAGE_ID", ""),
        "MODE_ID": os.environ.get("MODE_ID", ""),
        "APP_NAME": os.environ.get("APP_NAME", ""),
    }
    try:
        req = Request(api_url, data=data, headers=headers, method="POST")
        with build_opener(NoRedirect()).open(req, timeout=150) as response:
            try:
                payload = json.loads(response.read().decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                payload = None
            return response.status, payload
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        try:
            payload = json.loads(body) if body else {"error": f"HTTP {e.code}: {e.reason}"}
            return e.code, payload
        except json.JSONDecodeError:
            return e.code, {"error": f"HTTP {e.code}: {e.reason}", "details": body}
    except (URLError, OSError, ValueError, IncompleteRead) as e:
        return None, {"error": f"Connection failed: {e}"}


def _is_success_response(http_status, payload):
    """校验 HTTP 状态、JSON 对象及网关的业务错误字段。"""
    if (
        http_status is None
        or not 200 <= http_status < 300
        or not isinstance(payload, dict)
    ):
        return False
    errcode = payload.get("errcode")
    if isinstance(errcode, str):
        errcode = errcode.strip()
        if len(errcode) != 3 or not errcode.isascii() or not errcode.isdigit():
            return False
        errcode = int(errcode)
    return (
        type(errcode) in (int, float)
        and 200 <= errcode < 300
        and errcode % 1 == 0
    )


def _is_cacheable(http_status, payload):
    return http_status == 200 and _is_success_response(http_status, payload)


def _cache_key(params):
    raw = json.dumps(params, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _cache_path(slug, api_path, params, api_key):
    cwd = os.getcwd()
    path = os.path.join(cwd, "linkfox", ".cache", slug)
    os.makedirs(path, exist_ok=True)
    identity = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    request = [get_api_base(), api_path, identity, params]
    return os.path.join(path, f"{slug}-{_cache_key(request)}.json")


def _redact(value):
    keys = sorted({os.environ[name] for name in KEY_ENV if os.environ.get(name)}, key=len, reverse=True)

    def scrub(node):
        if isinstance(node, str):
            for key in keys:
                node = node.replace(key, "[REDACTED]")
        elif isinstance(node, dict):
            return {scrub(key): scrub(item) for key, item in node.items()}
        elif isinstance(node, list):
            return [scrub(item) for item in node]
        return node

    return scrub(value)


def _load_cache(path):
    if not os.path.isfile(path):
        return None
    if time.time() - os.path.getmtime(path) > CACHE_TTL_SEC:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            cached = json.load(f)
        # 旧缓存未记录 HTTP 状态，无法确认请求正常，不再复用。
        if not isinstance(cached, dict) or cached.get("_cache_version") != 1:
            return None
        payload = cached.get("body")
        if not _is_cacheable(cached.get("http_status"), payload):
            return None
        payload["_cache"] = {"hit": True}
        return payload
    except (OSError, json.JSONDecodeError):
        return None


def _save_cache(path, payload, http_status):
    if not _is_cacheable(http_status, payload):
        return
    created = False
    try:
        temporary = os.path.join(os.path.dirname(os.fspath(path)), f".{os.urandom(12).hex()}.tmp")
        with open(temporary, "x", encoding="utf-8") as f:
            created = True
            json.dump(
                {"_cache_version": 1, "http_status": http_status, "body": payload},
                f, ensure_ascii=False, indent=2,
            )
        os.replace(temporary, path)
        created = False
    except OSError:
        pass
    finally:
        if created:
            try:
                os.remove(temporary)
            except OSError:
                pass


def _find_main_list(obj):
    """递归找到元素数最多的 list 字段。不写死字段名，适配任何结构。"""
    best = (None, None, -1)

    def walk(node, path):
        nonlocal best
        if isinstance(node, list):
            if len(node) > best[2]:
                best = (path, node, len(node))
        elif isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}" if path else k)

    walk(obj, "")
    return best[0], best[1]


def summarize(result):
    """打印紧凑摘要。"""
    if not isinstance(result, dict):
        print(f"Response type: {type(result).__name__}")
        print(json.dumps(result, ensure_ascii=False)[:500])
        return

    print(f"Top-level keys: {list(result.keys())}")

    for k in ("errcode", "errorCode", "code", "errmsg", "msg",
              "total", "totalCount", "count", "currentPage", "perPage",
              "costToken", "costTime", "success"):
        if k in result:
            v = result[k]
            if isinstance(v, (int, float, bool, str)):
                print(f"  {k}: {v}")

    list_path, main_list = _find_main_list(result)
    if list_path is not None and main_list:
        print(f"\nMain list field: `{list_path}` (length={len(main_list)})")
        sample = main_list[:3]
        print(f"Sample (first {len(sample)} of {len(main_list)}):")
        print(json.dumps(sample, indent=2, ensure_ascii=False))

@contextmanager
def _session_meta_lock(session_dir: str):
    """Serialize metadata writers using the stable session lock file."""
    with open(os.path.join(session_dir, "_meta.lock"), "a+b") as lock:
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


def _ensure_meta(root: str, session_dir: str, date_str: str, sid: str, ts: float) -> None:
    """会话首次出现时创建 _meta.json，并向 index.jsonl 追加一条。"""
    meta_path = os.path.join(session_dir, "_meta.json")
    with _session_meta_lock(session_dir):
        if os.path.exists(meta_path):
            return
        meta = {
            "session_id": sid,
            "date": date_str,
            "started_at": _format_iso(ts),
            "skills_called": [],
            "deliverables": [],
            "data_files": [],
            "media_files": [],
        }
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        try:
            with open(os.path.join(root, "index.jsonl"), "a", encoding="utf-8") as f:
                f.write(
                    json.dumps(
                        {
                            "session_id": sid,
                            "date": date_str,
                            "path": os.path.relpath(session_dir, root),
                            "started_at": _format_iso(ts),
                        },
                        ensure_ascii=False,
                    )
                    + "\n"
                )
        except OSError:
            pass

def _format_iso(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(ts))


def _ensure_session(ts: float) -> Path:
    date_str = time.strftime("%Y-%m-%d", time.localtime(ts))
    sid = os.environ.get("SESSION_ID", "").strip()
    if not sid:
        sid = time.strftime("%H%M%S", time.localtime(ts)) + "-" + secrets.token_hex(3)
    if (
        not re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,127}", sid)
        or sid.endswith(".")
        or _redact(sid) != sid
    ):
        raise ValueError("SESSION_ID 必须是有效的单个目录名")

    root = Path.cwd() / "linkfox"
    session_dir = root / date_str / sid
    if not (session_dir / "data").resolve().is_relative_to(root):
        raise ValueError("输出路径超出当前工作目录的 linkfox 目录")
    session_dir.mkdir(parents=True, exist_ok=True)
    _ensure_meta(str(root), str(session_dir), date_str, sid, ts)
    with _session_meta_lock(str(session_dir)):
        with (session_dir / "_meta.json").open("r+", encoding="utf-8") as file:
            if not isinstance(json.load(file), dict):
                raise ValueError("会话元数据必须是 JSON 对象")
    return session_dir


def _update_meta(session_dir: str, *, skill: str, kind: str, file_rel: str, ts: float) -> None:
    """把本次输出写入 _meta.json 的对应分类列表。kind ∈ {data, deliverable, media}。"""
    meta_path = os.path.join(session_dir, "_meta.json")
    with _session_meta_lock(session_dir):
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
        if skill and skill not in meta.setdefault("skills_called", []):
            meta["skills_called"].append(skill)
        bucket = {"data": "data_files", "deliverable": "deliverables", "media": "media_files"}.get(
            kind, "data_files"
        )
        files = meta.setdefault(bucket, [])
        if file_rel not in files:  # 去重：并发或重复注册同一路径时不留重复条目
            files.append(file_rel)
        meta["last_used_at"] = _format_iso(ts)
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

def run(api_path, slug, argv=None, *, operation):
    """运行具名接口的公共命令行流程。"""
    parser = argparse.ArgumentParser()
    parser.add_argument("params", metavar="JSON", help="网关请求参数，必须是 JSON 对象")
    parser.add_argument("--inline", action="store_true", help="保存后始终打印完整 JSON")
    parser.add_argument("--no-cache", action="store_true", help="跳过缓存读取和写入")
    options = parser.parse_args(argv)

    try:
        params = json.loads(options.params)
    except json.JSONDecodeError as exc:
        parser.error(f"无效 JSON（行 {exc.lineno}，列 {exc.colno}）")
    if not isinstance(params, dict):
        parser.error("请求参数必须是 JSON 对象")

    api_key = get_api_key()
    if not api_key:
        print("API Key 未配置，请参阅 references/onboarding.md", file=sys.stderr)
        return 1

    ts = time.time()
    try:
        session_dir = _ensure_session(ts)
        data_dir = session_dir / "data"
        data_dir.mkdir(exist_ok=True)
        filename = f"{slug}-{operation}-{int(ts * 1_000_000)}-{secrets.token_hex(4)}.json"
        out_path = data_dir / filename
        cache_path = None if options.no_cache else _cache_path(slug, api_path, params, api_key)
        # 在发起付费请求前确认 JSON 结果能写到目标目录。
        with NamedTemporaryFile(dir=data_dir, mode="w", encoding="utf-8", delete=False) as output:
            tmp_path = Path(output.name)
            try:
                result = _load_cache(cache_path) if cache_path else None
                cache_hit = result is not None
                if cache_hit:
                    success = True
                else:
                    http_status, result = call_api(api_path, params, api_key)
                    result = _redact(result)
                    if not isinstance(result, dict):
                        print(f"HTTP {http_status} 响应不是有效的 JSON 对象", file=sys.stderr)
                        return 1
                    success = _is_success_response(http_status, result)
                    if not success:
                        status = "连接失败" if http_status is None else f"HTTP {http_status}"
                        errcode = result.get("errcode")
                        message = result.get("errmsg") or result.get("error") or result.get("msg")
                        if errcode is not None:
                            status += f", errcode={errcode}"
                        if message:
                            status += f", {message}"
                        print(f"接口调用失败（{status}）", file=sys.stderr)

                serialized = json.dumps(result, ensure_ascii=False, indent=2)
                output.write(serialized)
                output.close()
                tmp_path.replace(out_path)
            finally:
                output.close()
                tmp_path.unlink(missing_ok=True)
        _update_meta(str(session_dir), skill=slug, kind="data", file_rel=f"data/{filename}", ts=ts)
        if not cache_hit and success and cache_path:
            _save_cache(cache_path, result, http_status)
    except (OSError, ValueError) as exc:
        print(f"结果处理失败：{_redact(str(exc))}", file=sys.stderr)
        return 1

    size = len(serialized.encode("utf-8"))
    print(f"Saved full response: {out_path} ({size} bytes)")
    if cache_hit:
        print(f"Cache hit: {cache_path}", file=sys.stderr)
    if options.inline or size <= SMALL_THRESHOLD:
        print(serialized)
    else:
        summarize(result)
    return 0 if success else 1
