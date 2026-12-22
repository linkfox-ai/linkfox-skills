#!/usr/bin/env python3
"""LinkFox 通用 API 调用、缓存、会话数据落盘和命令行输出。"""

import hashlib
import json
import os
import secrets
import sys
import time
from contextlib import contextmanager
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from xml.etree import ElementTree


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


def _parse_xml_error(body: str):
    """兼容网关偶发的 XML ToolErrorResponse，避免直接 json.loads 崩溃。"""
    try:
        root = ElementTree.fromstring(body)
    except ElementTree.ParseError:
        return None
    if root.tag.rsplit("}", 1)[-1] != "ToolErrorResponse":
        return None
    fields = {child.tag.rsplit("}", 1)[-1]: (child.text or "") for child in root}
    code = fields.get("errcode")
    if code is not None:
        try:
            code = int(code)
        except ValueError:
            pass
    return {"errcode": code, "errmsg": fields.get("errmsg", "")}


def call_api(api_path, params):
    """返回 (HTTP 状态码, 响应体)；连接失败时状态码为 None，无法解析的 2xx 响应体为 None。"""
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
    try:
        with urlopen(req, timeout=150) as response:
            body = response.read().decode("utf-8", errors="replace")
            try:
                payload = json.loads(body)
            except json.JSONDecodeError:
                payload = _parse_xml_error(body)
            return response.status, payload
    except HTTPError as e:
        body = e.read().decode("utf-8", errors="replace") if e.fp else ""
        if body:
            try:
                return e.code, json.loads(body)
            except json.JSONDecodeError:
                xml_err = _parse_xml_error(body)
                if xml_err is not None:
                    return e.code, xml_err
                return e.code, {"error": f"HTTP {e.code}: {e.reason}", "details": body}
        return e.code, {"error": f"HTTP {e.code}: {e.reason}"}
    except URLError as e:
        return None, {"error": f"Connection failed: {e.reason}"}
    except TimeoutError:
        return None, {"error": "Connection timed out"}


def _is_success_response(http_status, payload):
    """校验 HTTP 状态、JSON 对象及网关的业务错误字段。"""
    if (
        http_status is None
        or not 200 <= http_status < 300
        or not isinstance(payload, dict)
    ):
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


def _identity_fingerprint():
    """仅用不可逆摘要隔离身份，绝不在缓存键或磁盘中保留原 Key。"""
    raw_key = os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY") or ""
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:16]


def _cache_key(params, api_path=""):
    raw = json.dumps(
        {
            "gateway": get_api_base(),
            "endpoint": api_path,
            "identity": _identity_fingerprint(),
            "params": params,
        },
        ensure_ascii=False,
        sort_keys=True,
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def _cache_path(slug, params, api_path=""):
    cwd = os.getcwd()
    path = os.path.join(cwd, "linkfox", ".cache", slug)
    os.makedirs(path, exist_ok=True)
    return os.path.join(path, f"{slug}-{_cache_key(params, api_path=api_path)}.json")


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
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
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
                f,
                ensure_ascii=False,
                indent=2,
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
    """优先 env SESSION_ID（防路径越界清洗）；缺省按 HHMMSS-<6 hex> 生成。"""
    env = (os.environ.get("SESSION_ID") or "").strip()
    if env:
        if (
            env in (".", "..")
            or len(env) > 128
            or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_.-" for c in env)
        ):
            return "session-" + hashlib.sha256(env.encode("utf-8")).hexdigest()[:24]
        return env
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
    with _session_meta_lock(session_dir):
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
        return 1

    try:
        params = json.loads(argv[0])
    except json.JSONDecodeError as e:
        print(f"Invalid parameter format: {e}", file=sys.stderr)
        return 1

    if not isinstance(params, dict):
        print("Invalid parameter format: top-level JSON must be an object", file=sys.stderr)
        return 1

    cache_path = _cache_path(slug, params, api_path=api_path) if use_cache else None
    result = _load_cache(cache_path) if cache_path else None
    exit_status = 0
    if result is None:
        http_status, result = call_api(api_path, params)
        if not isinstance(result, dict):
            print(f"HTTP {http_status} 响应不是有效的 JSON 对象", file=sys.stderr)
            return 1
        if not _is_success_response(http_status, result):
            status = "连接失败" if http_status is None else f"HTTP {http_status}"
            errcode = result.get("errcode")
            if errcode is not None:
                status += f", errcode={errcode}"
            message = result.get("errmsg") or result.get("error") or result.get("msg")
            if message:
                status += f", {message}"
            print(f"接口调用失败（{status}）", file=sys.stderr)
            exit_status = 1
        elif cache_path:
            _save_cache(cache_path, result, http_status)

    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    ts = time.time()
    out_path = _resolve_output_path(slug, ts)
    try:
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(serialized)
        print(f"Saved full response: {out_path} ({len(serialized)} bytes)")
        if result.get("_cache", {}).get("hit") and cache_path:
            print(f"Cache hit: {cache_path}")
    except OSError as e:
        print(f"Failed to save to {out_path}: {e}", file=sys.stderr)
        return 1

    if inline or len(serialized.encode("utf-8")) <= SMALL_THRESHOLD:
        if result.get("_cache", {}).get("hit") and cache_path:
            print(f"Cache hit: {cache_path}", file=sys.stderr)
        print(serialized)
    else:
        summarize(result)
    return exit_status
