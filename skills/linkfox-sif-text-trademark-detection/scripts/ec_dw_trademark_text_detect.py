#!/usr/bin/env python3
"""
SIF 文本商标检测 - LinkFox Skill
调用 /ecDw/trademarkTextDetect 接口。

Usage:
  python ec_dw_trademark_text_detect.py '<JSON parameters>'
  python ec_dw_trademark_text_detect.py --params-file request.json
  python ec_dw_trademark_text_detect.py '<JSON parameters>' --inline

输出策略：
  - 将检测预览、原结构响应或脱敏失败摘要写入 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/<slug>-<timestamp>.json`
    （`<session>` 取自环境变量 `SESSION_ID`；**禁止写入 /tmp**，当前目录不可写则报错）
  - 响应体 ≤ 8 KB：落盘后把完整 JSON 打印到 stdout
  - 响应体 > 8 KB：落盘后 stdout 只输出摘要（顶层字段、常见计数、最大列表字段长度 + 前 3 条样本）
  - 加 `--inline` 强制全量打印到 stdout（同样落盘）

检测按次计费且结果随数据版本变化，本脚本不读也不写缓存。
退出码：0 成功；1 本地参数或输出错误；2 网关或业务失败（响应仍会落盘）。
"""

import json
import os
import re
import secrets
import sys
import time

import call_api as _common

API_PATH = "/ecDw/trademarkTextDetect"
SLUG = "linkfox-sif-text-trademark-detection"

SMALL_THRESHOLD = 8000

_TABLE_COLUMNS = (
    ("trademarkName", "商标名称", "text"),
    ("riskLevel", "风险等级", "tag"),
    ("score", "风险分(范围0-5)", "number"),
    ("holder", "权利人", "text"),
    ("region", "法域", "text"),
    ("trademarksStatus", "商标整体状态", "tag"),
    ("regionStatus", "当前号码状态", "tag"),
    ("registrationNumber", "注册号/派生号", "text"),
    ("applicationNumber", "申请号", "text"),
    # ("matchTier", "匹配层级", "tag"),
    # ("matchedText", "归一化命中词", "text"),
    # ("riskVisibility", "榜单归属", "tag"),
    ("originalTextMatches", "原文命中片段", "text"),
    ("niceClass", "尼斯分类", "text"),
    ("isFamous", "知名品牌标记", "text"),
    # ("isAmazonBrand", "Amazon 品牌词命中（代理）", "text"),
    ("isCompatibility", "兼容语境", "text"),
    ("isCommonSense", "通用词标记", "text"),
)
_ARRAY_FIELDS = {"originalTextMatches", "niceClass"}

_SESSION_ROOT = {}


def _linkfox_root() -> str:
    """仅写当前任务目录，不回退家目录或系统临时目录。"""
    cached = _SESSION_ROOT.get("root")
    if cached:
        return cached
    root = os.path.abspath(os.path.join(os.getcwd(), "linkfox"))
    os.makedirs(root, exist_ok=True)
    probe = os.path.join(root, ".write-probe-" + secrets.token_hex(6))
    with open(probe, "w", encoding="utf-8"):
        pass
    os.remove(probe)
    _SESSION_ROOT["root"] = root
    return root


def _session_id() -> str:
    """只接受安全的目录名，避免收费后才发现无法落盘。"""
    sid = os.environ.get("SESSION_ID") or ""
    if sid:
        stem = sid.split(".", 1)[0].upper()
        reserved = {"CON", "PRN", "AUX", "NUL", "CLOCK$"}
        reserved.update(f"{prefix}{digit}" for prefix in ("COM", "LPT") for digit in "123456789")
        if (
            sid != sid.strip()
            or sid.endswith(".")
            or stem in reserved
            or sid in (".", "..")
            or any(ord(char) < 32 or ord(char) == 127 for char in sid)
            or any(char in sid for char in '<>:"/\\|?*')
        ):
            raise ValueError("SESSION_ID must be a safe directory name without control characters or reserved names")
        return sid
    if "auto" not in _SESSION_ROOT:
        _SESSION_ROOT["auto"] = time.strftime("%H%M%S", time.localtime()) + "-" + secrets.token_hex(3)
    return _SESSION_ROOT["auto"]


def _ensure_meta(root: str, session_dir: str, date_str: str, sid: str, started: str) -> None:
    meta_path = os.path.join(session_dir, "_meta.json")
    if os.path.exists(meta_path):
        return
    meta = {
        "session_id": sid,
        "date": date_str,
        "started_at": started,
        "skills_called": [],
        "deliverables": [],
        "data_files": [],
        "media_files": [],
    }
    with open(meta_path, "w", encoding="utf-8") as handler:
        json.dump(meta, handler, ensure_ascii=False, indent=2)
    try:
        with open(os.path.join(root, "index.jsonl"), "a", encoding="utf-8") as handler:
            handler.write(json.dumps({"session_id": sid, "date": date_str,
                                      "path": os.path.relpath(session_dir, root), "started_at": started},
                                     ensure_ascii=False) + "\n")
    except OSError:
        pass


def _update_meta(session_dir: str, file_rel: str, started: str) -> None:
    meta_path = os.path.join(session_dir, "_meta.json")
    try:
        with open(meta_path, encoding="utf-8") as handler:
            meta = json.load(handler)
    except (OSError, json.JSONDecodeError):
        return
    if SLUG not in meta.setdefault("skills_called", []):
        meta["skills_called"].append(SLUG)
    files = meta.setdefault("data_files", [])
    if file_rel not in files:
        files.append(file_rel)
    meta["last_used_at"] = started
    with open(meta_path, "w", encoding="utf-8") as handler:
        json.dump(meta, handler, ensure_ascii=False, indent=2)


def resolve_output_path() -> str:
    """本次检测结果落到 <session>/data/<slug>-<timestamp>.json，不覆盖既有文件。"""
    now = time.localtime()
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z", now)
    date_str = time.strftime("%Y-%m-%d", now)
    root = _linkfox_root()
    session_dir = os.path.join(root, date_str, _session_id())
    sub = os.path.join(session_dir, "data")
    os.makedirs(sub, exist_ok=True)
    _ensure_meta(root, session_dir, date_str, _session_id(), started)
    out_path = os.path.join(sub, f"{SLUG}-{int(time.time() * 1_000_000)}-{secrets.token_hex(6)}.json")
    _update_meta(session_dir, os.path.relpath(out_path, session_dir), started)
    return out_path


def _has_business_input(params: dict) -> bool:
    values = (params.get("productTitle"), params.get("productText"))
    return any(isinstance(value, str) and value.strip() for value in values)


def _is_2xx(value) -> bool:
    try:
        return 200 <= int(str(value)) < 300
    except ValueError:
        return False


def _is_success_payload(result) -> bool:
    if not isinstance(result, dict) or result.get("outcomeUnknown"):
        return False
    if result.get("httpStatus") is not None and not _is_2xx(result["httpStatus"]):
        return False
    errcode = result.get("errcode")
    if errcode is not None and str(errcode).strip() and not _is_2xx(errcode):
        return False
    inner = result.get("data")
    if not isinstance(inner, dict) or inner.get("code") != "OK":
        return False
    return all(payload.get("error") is None and payload.get("success") is not False
               and payload.get("ok") is not False for payload in (result, inner))


def _prepare_detection_output(result):
    upstream = result["data"]
    business = upstream.get("data")
    if not isinstance(business, dict):
        return result
    rows = business.get("data")
    if not isinstance(rows, list) or not rows or not all(isinstance(row, dict) for row in rows):
        # 根级 data: [] 会优先触发评论预览，空榜保留原信封和覆盖信息。
        return result

    upstream_meta = {key: value for key, value in upstream.items() if key != "data"}
    business_meta = {key: value for key, value in business.items() if key != "data"}
    if "dataMeta" in result or not upstream_meta.keys().isdisjoint(business_meta):
        return result

    if "columns" in result:
        columns = result["columns"]
        if not isinstance(columns, list) or not all(isinstance(col, dict) for col in columns):
            return result
    else:
        fields = {key for row in rows for key in row}
        columns = [
            {
                "field": field,
                "title": title,
                "cellType": cell_type,
            }
            for field, title, cell_type in _TABLE_COLUMNS
            if field in fields
        ]
    detail_fields = _ARRAY_FIELDS | {
        key for row in rows for key, value in row.items() if isinstance(value, (list, dict))
    }
    display_columns = []
    for col in columns:
        field = col.get("field")
        interactive = isinstance(field, str) and field not in detail_fields and col.get("cellType") != "image"
        display_columns.append({"sortable": interactive, "filterable": interactive, **col})
    return {**result, "data": rows, "columns": display_columns, "dataMeta": {**upstream_meta, **business_meta}}


def _safe_failure(result, api_key):
    payload = result if isinstance(result, dict) else {}
    inner = payload.get("data") if isinstance(payload.get("data"), dict) else {}
    safe = {}
    for field in ("httpStatus", "errcode"):
        value = str(payload.get(field, ""))
        if re.fullmatch(r"[0-9]{1,9}", value):
            safe[field] = int(value)
    for value in (payload.get("upstreamRequestId"), inner.get("request_id"),
                  payload.get("requestId"), payload.get("request_id"), payload.get("gatewayRequestId")):
        if isinstance(value, str) and api_key not in value and re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", value):
            safe["requestId"] = value
            break
    code = inner.get("code")
    if isinstance(code, str) and code != "OK" and api_key not in code and re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", code):
        safe["code"] = code
    known_failure = ("code" in safe or ("errcode" in safe and not _is_2xx(safe["errcode"]))
                     or inner.get("success") is False or inner.get("ok") is False)
    if payload.get("outcomeUnknown") is True or (
        safe.get("httpStatus") in (None, 408, 502, 504) and not known_failure
    ):
        safe["outcomeUnknown"] = True
        safe["error"] = "Request outcome unknown"
    else:
        status = safe.get("httpStatus", safe.get("errcode"))
        safe["error"] = {401: "Authentication failed", 402: "Payment or compute credits required"}.get(
            status, "Tool request failed")
    return safe


def configure_streams() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main(argv=None) -> int:
    configure_streams()
    argv = list(sys.argv[1:] if argv is None else argv)
    inline = "--inline" in argv
    argv = [arg for arg in argv if arg != "--inline"]
    try:
        if len(argv) == 2 and argv[0] == "--params-file":
            with open(argv[1], encoding="utf-8-sig") as handler:
                params = json.load(handler)
        elif len(argv) == 1 and not argv[0].startswith("--"):
            params = json.loads(argv[0])
        else:
            print("Usage: ec_dw_trademark_text_detect.py ('<JSON parameters>' | --params-file <path>) [--inline]",
                  file=sys.stderr)
            return 1
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(f"Invalid parameter format: {exc}", file=sys.stderr)
        return 1
    if not isinstance(params, dict):
        print("Invalid parameter format: top-level JSON must be an object", file=sys.stderr)
        return 1
    if not _has_business_input(params):
        print("Invalid parameters: productTitle 与 productText 至少提供一个非空值", file=sys.stderr)
        return 1
    return run_request(API_PATH, params, inline, action="Detection")


def run_request(api_path, params, inline, *, action) -> int:
    # 计费请求前先确认 key 与可写目录，避免已发出请求后才发现无法交付。
    try:
        api_key = _common.get_api_key()
    except SystemExit:
        return 1
    try:
        out_path = resolve_output_path()
        with open(out_path, "x", encoding="utf-8"):
            pass
    except (OSError, ValueError) as exc:
        print(f"Cannot prepare task output directory: {exc}", file=sys.stderr)
        return 1

    result = _common.call_api(api_path, params)
    succeeded = _is_success_payload(result)
    if not succeeded:
        result = _safe_failure(result, api_key)
    else:
        result["data"].pop("usage", None)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    saved = _prepare_detection_output(result) if succeeded and api_path == API_PATH else result
    file_content = serialized if saved is result else json.dumps(saved, ensure_ascii=False, indent=2)
    try:
        with open(out_path, "w", encoding="utf-8") as handler:
            handler.write(file_content)
        label = "full response" if succeeded else "safe error summary"
        print(f"Saved {label}: {out_path} ({len(file_content.encode('utf-8'))} bytes)")
    except OSError as exc:
        print(f"Failed to save full response: {exc}", file=sys.stderr)
        return 1

    if inline or len(serialized.encode("utf-8")) <= SMALL_THRESHOLD:
        print(serialized)
    else:
        summary_data = {key: value for key, value in result.items() if key != "columns"} if api_path == API_PATH else result
        _common.summarize(summary_data)

    if not succeeded:
        reference = result.get("requestId")
        message = f"{action} failed. Check the saved response for details."
        if result.get("outcomeUnknown") and api_path == API_PATH:
            message = "Detection outcome unknown. The cost may need verification."
        print(message + (f" Request reference: {reference}" if reference else ""), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
