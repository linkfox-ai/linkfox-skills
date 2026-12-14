#!/usr/bin/env python3
"""POD 专用 LinkFox API 调用、缓存、会话数据落盘和命令行输出。"""

import json
import hashlib
import os
import sys
import time
import secrets
import re
from http.client import HTTPException, IncompleteRead
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError


# 响应小于等于该字节数时，落盘后全量输出
SMALL_THRESHOLD = 8000
CACHE_TTL_SEC = 24 * 60 * 60

_SESSION_CACHE: dict[str, str] = {}

def get_api_base() -> str:
    """网关基础地址：env LINKFOX_TOOL_GATEWAY 优先，缺省回退正式地址。"""
    return (os.environ.get("LINKFOX_TOOL_GATEWAY") or "https://tool-gateway.linkfox.com").rstrip("/")

def get_api_url(api_path):
    return get_api_base() + api_path


def get_api_key():
    """
获取配置在环境变量的API Key。
如果获取不到，按 SKILL.md 的 **## 解决认证和算力问题** 处理。
"""
    key = os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY")
    if not key:
        print(
            "API Key 未配置",
            file=sys.stderr,
        )
        sys.exit(1)
    return key


def redact(value):
    """在打印和落盘前保护当前凭据及响应中的秘密字段。"""
    secrets_to_hide = [os.environ.get(name) for name in (
        "LINKFOX_AGENT_API_KEY", "LINKFOXAGENT_API_KEY", "MAIDALV_API_KEY",
    ) if os.environ.get(name)]
    if isinstance(value, dict):
        protected = {"authorization", "apikey", "appsecret", "accesstoken",
                     "refreshtoken", "accesskeysecret", "securitytoken"}
        return {key: "[REDACTED]" if re.sub(r"[_-]", "", str(key)).lower() in protected
                else redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, str):
        for secret in secrets_to_hide:
            value = value.replace(secret, "[REDACTED]")
        value = re.sub(r'(?i)([?&](?:api[_-]?key|access[_-]?token|refresh[_-]?token|app[_-]?secret)=)[^&#\s"\x27]+',
                       r'\1[REDACTED]', value)
    return value


def _http_read_failure(status, exception):
    """只记录传输状态和字节计数，不输出或落盘可能含秘密的 partial 原文。"""
    payload = {"error": f"HTTP response read failed: {type(exception).__name__}"}
    if isinstance(exception, IncompleteRead):
        payload["receivedBytes"] = len(exception.partial)
        payload["missingBytes"] = exception.expected
    return status, payload


def call_api(api_path, params):
    """返回 (HTTP 状态码, 响应体)；连接或解码失败保留脱敏诊断。"""
    api_url = get_api_url(api_path)
    api_key = get_api_key()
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
    req = Request(
        api_url,
        data=data,
        headers=headers,
        method="POST",
    )
    response_status = None
    try:
        with urlopen(req, timeout=150) as response:
            response_status = response.status
            body = response.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(body)
            except json.JSONDecodeError:
                payload = {"error": "Response is not valid JSON", "details": body}
            return response.status, redact(payload)
    except HTTPError as e:
        try:
            body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        except (HTTPException, OSError, TimeoutError) as read_error:
            return _http_read_failure(e.code, read_error)
        try:
            payload = json.loads(body) if body else {"error": f"HTTP {e.code}: {e.reason}"}
            return e.code, redact(payload)
        except Exception:
            return e.code, redact({"error": f"HTTP {e.code}: {e.reason}", "details": body})
    except URLError as e:
        return None, redact({"error": f"Connection failed: {e.reason}"})
    except HTTPException as e:
        return _http_read_failure(response_status, e)
    except (OSError, TimeoutError) as e:
        return None, redact({"error": f"Connection failed: {e}"})


def _is_success_response(http_status, payload):
    """校验 HTTP 状态、JSON 对象及网关的业务错误字段。"""
    if type(http_status) is not int or not 200 <= http_status < 300 or not isinstance(payload, dict):
        return False
    errcode = payload.get("errcode")
    if errcode is None:
        return True
    if isinstance(errcode, str):
        errcode = errcode.strip()
        if not errcode:
            return True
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


def _cache_path(slug, params):
    cwd = os.getcwd()
    path = os.path.join(cwd, "linkfox", ".cache", slug)
    os.makedirs(path, exist_ok=True)
    return os.path.join(path, f"{slug}-{_cache_key(params)}.json")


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

def _ensure_meta(root: str, session_dir: str, date_str: str, sid: str, ts: float) -> None:
    """会话首次出现时创建 _meta.json，并向 index.jsonl 追加一条。"""
    meta_path = os.path.join(session_dir, "_meta.json")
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

def _linkfox_root() -> str:
    """选择可写的 linkfox 根目录。

    优先级：
      1. $ACPX_WORKSPACES 第一个路径下的 linkfox/（真实的工作目录）
      2. 当前工作目录下的 linkfox/
      3. ~/linkfox/
      4. $TMPDIR/linkfox/

    当某路径只读（如 cwd 为 /tmp 或只读目录）时，自动回退到后序选项。
    选定结果在进程内缓存，保证同一次运行内所有落盘路径稳定一致。
    """
    cached = _SESSION_CACHE.get("_root")
    if cached:
        return cached
    candidates = []
    # 1. ACPX_WORKSPACES（真实的工作目录，优先级最高）
    acpx = (os.environ.get("ACPX_WORKSPACES") or "").strip()
    if acpx:
        acpx = acpx.split(os.pathsep)[0].strip()
        if acpx:
            candidates.append(os.path.join(acpx, "linkfox"))
    # 2. 当前工作目录
    candidates.append(os.path.join(os.getcwd(), "linkfox"))
    # 3. 家目录
    candidates.append(os.path.join(os.path.expanduser("~"), "linkfox"))
    # 4. 临时目录
    import tempfile
    candidates.append(os.path.join(tempfile.gettempdir(), "linkfox"))

    for root in candidates:
        try:
            os.makedirs(root, exist_ok=True)
            probe = os.path.join(root, ".write_probe")
            with open(probe, "w", encoding="utf-8") as f:
                f.write("")
            os.remove(probe)
        except OSError:
            continue
        root = os.path.abspath(root)
        _SESSION_CACHE["_root"] = root
        return root
    fallback = os.path.abspath(candidates[-1])
    _SESSION_CACHE["_root"] = fallback
    return fallback

def _format_iso(ts: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S%z", time.localtime(ts))

def _session_id(ts: float) -> str:
    """优先 env SESSION_ID；缺省按 HHMMSS-<6 hex> 生成（同一进程内稳定）。"""
    env = os.environ.get("SESSION_ID")
    if env:
        return env.strip()
    if "_auto" not in _SESSION_CACHE:
        _SESSION_CACHE["_auto"] = (
            time.strftime("%H%M%S", time.localtime(ts)) + "-" + secrets.token_hex(3)
        )
    return _SESSION_CACHE["_auto"]

def _ensure_session(ts: float) -> tuple[str, str]:
    """返回 (linkfox_root, session_dir)；session_dir 一定存在。"""
    date_str = time.strftime("%Y-%m-%d", time.localtime(ts))
    sid = _session_id(ts)
    root = _linkfox_root()
    session_dir = os.path.join(root, date_str, sid)
    os.makedirs(session_dir, exist_ok=True)
    _ensure_meta(root, session_dir, date_str, sid, ts)
    return root, session_dir

def _update_meta(session_dir: str, *, skill: str, kind: str, file_rel: str, ts: float) -> None:
    """把本次输出写入 _meta.json 的对应分类列表。kind ∈ {data, deliverable, media}。"""
    meta_path = os.path.join(session_dir, "_meta.json")
    try:
        with open(meta_path, encoding="utf-8") as f:
            meta = json.load(f)
    except (OSError, json.JSONDecodeError):
        return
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

def resolve_data_path(slug: str, ts: float, ext: str = "json") -> str:
    """普通 skill 的原始数据落到 <session>/data/<slug>-<ts>.<ext>。"""
    _, session_dir = _ensure_session(ts)
    sub = os.path.join(session_dir, "data")
    os.makedirs(sub, exist_ok=True)
    out = os.path.join(sub, f"{slug}-{int(ts * 1_000_000)}.{ext}")
    _update_meta(session_dir, skill=slug, kind="data", file_rel=os.path.relpath(out, session_dir), ts=ts)
    return out

def _resolve_output_path(slug, ts):
    """落到 <cwd>/linkfox/<日期>/<session>/data/<slug>-<ts>.json，按 SESSION_ID 聚合到同一会话。"""
    return resolve_data_path(slug, ts)


def run(api_path, slug, argv=None):
    """使用 skill 的接口路径和标识运行通用命令行流程。"""
    argv = list(sys.argv[1:] if argv is None else argv)
    inline = False
    use_cache = True
    if "--inline" in argv:
        inline = True
        argv = [a for a in argv if a != "--inline"]
    if "--no-cache" in argv:
        use_cache = False
        argv = [a for a in argv if a != "--no-cache"]

    if not argv:
        print(
            f"Usage: {os.path.basename(sys.argv[0])} '<JSON parameters>' [--inline] [--no-cache]",
            file=sys.stderr,
        )
        sys.exit(1)

    try:
        params = json.loads(argv[0])
    except json.JSONDecodeError as e:
        print(f"Invalid parameter format: {e}", file=sys.stderr)
        sys.exit(1)

    cache_path = _cache_path(slug, params) if use_cache else None
    result = _load_cache(cache_path) if use_cache else None
    exit_status = 0
    if result is None:
        http_status, result = call_api(api_path, params)
        if not isinstance(result, dict):
            print(f"HTTP {http_status} 响应不是有效的 JSON 对象", file=sys.stderr)
            return 1
        if not _is_success_response(http_status, result):
            print(f"接口调用失败（HTTP {http_status}）", file=sys.stderr)
            exit_status = 1
        elif use_cache:
            _save_cache(cache_path, result, http_status)

    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    ts = int(time.time())
    out_path = _resolve_output_path(slug, ts)
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(serialized)
        print(f"Saved full response: {out_path} ({len(serialized)} bytes)")
        if result.get("_cache", {}).get("hit"):
            print(f"Cache hit: {cache_path}")
    except OSError as e:
        print(f"Failed to save to {out_path}: {e}", file=sys.stderr)
        return 1

    if inline or len(serialized.encode("utf-8")) <= SMALL_THRESHOLD:
        if result.get("_cache", {}).get("hit"):
            print(f"Cache hit: {cache_path}", file=sys.stderr)
        print(serialized)
    else:
        summarize(result)
    return exit_status
