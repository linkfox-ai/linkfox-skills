"""按操作校验公开社媒参数，委托通用 LinkFox 调用器。"""

import argparse
import json
import math
from pathlib import Path
import re
import sys

import call_api


SLUG = "linkfox-pango-social-media-data"
REGISTRY_PATH = Path(__file__).resolve().with_name("_operations.json")
TARGET = {"type": "string", "minLength": 1, "maxLength": 2048, "pattern": r"\S"}
NAVER_TIMEOUT_SECONDS = 305
CURSOR_PATHS = {
    ("data", "pagination", "cursor"),
    ("data", "pagination", "endCursor"),
    ("data", "pagination", "after"),
    ("data", "pagination", "comments", "cursor"),
    ("data", "pagination", "comments", "bookmark"),
    ("data", "comments", None, "replyCursor"),
    ("data", "comments", None, "replys", None, "replyCursor"),
    ("data", "replies", None, "replyCursor"),
}


def _matches_type(value, kind):
    if kind == "integer":
        return type(value) is int or (type(value) is float and value.is_integer())
    if kind == "number":
        return type(value) is int or (type(value) is float and math.isfinite(value))
    return {
        "string": type(value) is str,
        "boolean": type(value) is bool,
        "null": value is None,
        "array": type(value) is list,
        "object": type(value) is dict,
    }.get(kind, False)


def _valid(value, rule):
    if "anyOf" in rule:
        return any(_valid(value, alternative) for alternative in rule["anyOf"])
    if "oneOf" in rule:
        return sum(_valid(value, alternative) for alternative in rule["oneOf"]) == 1

    kinds = rule.get("type", [])
    if isinstance(kinds, str):
        kinds = [kinds]
    if not any(_matches_type(value, kind) for kind in kinds):
        return False
    if "enum" in rule and value not in rule["enum"]:
        return False
    if isinstance(value, str):
        return (rule.get("minLength", 0) <= len(value) <= rule.get("maxLength", len(value))
                and ("pattern" not in rule or re.search(rule["pattern"], value) is not None))
    if type(value) in (int, float):
        return rule.get("minimum", value) <= value <= rule.get("maximum", value)
    if isinstance(value, list):
        return len(value) <= rule.get("maxItems", len(value)) and all(
            _valid(item, rule["items"]) for item in value
        )
    return True


def _validate_object(params, rules, label):
    if not isinstance(params, dict):
        raise ValueError(label + " 必须为 JSON 对象")
    if params.keys() - rules.keys():
        raise ValueError(label + " 包含未定义字段，请查阅对应接口")
    for name, value in params.items():
        # Match the service's length/whitespace checks for the main input.
        # The original payload, including opaque cursor values, is sent unchanged.
        if name in {"target", "country", "keyword"} and isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError(label + "." + name + " 不能为空")
        if not _valid(value, rules[name]):
            raise ValueError(label + "." + name + " 不符合接口的类型、取值或范围")


def _validate_params(params, spec):
    if "fields" in spec:
        rules, required = spec["fields"], spec["required"]
    else:
        rules = {"target": TARGET, "options": {"type": "object"}}
        required = ["target"]
    for name in required:
        if name not in params:
            raise ValueError("缺少必填参数：" + name)
    _validate_object(params, rules, "参数")
    if "options" in params:
        _validate_object(params["options"], spec["options"], "options")


def _completed(_http_status, payload):
    cost = payload.get("pointCost")
    # Gateway errcode and transport status are checked by call_api.run.
    return (str(payload.get("code")) == "200" and "data" in payload
            and (payload["data"] is None or isinstance(payload["data"], dict))
            and _matches_type(cost, "number") and cost >= 0)


def _summary(_http_status, payload):
    summary = call_api._default_summary(payload)
    for name in ("code", "httpStatus", "requestId", "pointCost", "billing"):
        if name in payload:
            summary[name] = payload[name]
    meta = payload.get("meta")
    if isinstance(meta, dict) and "requestId" in meta:
        summary["providerRequestId"] = meta["requestId"]
    data = payload.get("data")
    collection = data.get("meta") if isinstance(data, dict) else None
    if isinstance(collection, dict):
        for name in ("status", "cache", "stale"):
            if name in collection:
                summary["collection_" + name] = collection[name]
    return summary


def run_platform(platform, argv=None):
    try:
        registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print("无法读取接口清单，请检查 Skill 包完整性", file=sys.stderr)
        return 1
    operations = {name.split("/", 1)[1]: spec for name, spec in registry.items() if name.startswith(platform + "/")}
    parser = call_api._Parser(description="读取公开社媒数据，一次运行只发送一个查询", allow_abbrev=False)
    parser.add_argument("operation", choices=operations, help="业务操作")
    parser.add_argument("params_and_flags", nargs=argparse.REMAINDER,
                        help="'<JSON 参数>' 或 --params-file <路径>，可用 --inline 和 --no-cache")
    try:
        args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    except call_api._UsageError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    spec = operations[args.operation]
    return call_api.run(
        spec["path"], SLUG, args.params_and_flags,
        validate_params=lambda params: _validate_params(params, spec),
        business_ok=_completed, summary_builder=_summary, cache_ttl=0,
        timeout=NAVER_TIMEOUT_SECONDS if platform == "naver-cafe" else call_api.TIMEOUT_SECONDS,
        file_label=SLUG + "-" + platform + "-" + args.operation,
        cursor_paths=CURSOR_PATHS,
    )
