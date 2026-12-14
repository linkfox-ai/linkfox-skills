"""TikTok Ads 网关 JSON、操作目录和回执适配。"""

import json
from pathlib import Path
import re
import sys

import call_api as api

OPERATIONS_PATH = "/tiktokAds/operations"
STATUS_PATH = "/tiktokAds/operationStatus"
UUID_FORMAT = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")
SERVER_FIELDS = {"secret", "clientsecret", "appsecret", "accesstoken", "refreshtoken",
                 "authorization", "callbackurl", "proxyurl"}



def cli_args(argv=None, optional=False):
    args = list(sys.argv[1:] if argv is None else argv)
    if args in (["--help"], ["-h"]):
        print("用法：python <脚本> '<JSON 对象>' [--inline] [--no-cache]")
        raise SystemExit(0)
    values = [value for value in args if value not in ("--inline", "--no-cache")]
    if not values and optional:
        return {}, "--inline" in args
    if len(values) != 1:
        raise ValueError("请传入一个 JSON 对象及受支持的选项")
    try:
        parsed = json.loads(values[0], parse_constant=_invalid_constant)
    except ValueError:
        raise ValueError("请求参数必须是有效的 JSON 对象") from None
    if not isinstance(parsed, dict):
        raise ValueError("请求参数必须是 JSON 对象")
    return parsed, "--inline" in args


def _invalid_constant(_):
    raise ValueError("不支持非 JSON 数值")


def response_fields(payload, *keys):
    """生产响应通常为平铺字段，同时兼容 result/data 包装。"""
    queue = [payload]
    while queue:
        node = queue.pop(0)
        if not isinstance(node, dict):
            continue
        if all(key in node for key in keys):
            return node
        for field in ("result", "data"):
            value = node.get(field)
            if isinstance(value, dict):
                queue.append(value)
    return {}


def gateway_succeeded(http_status, payload):
    code = payload.get("errcode", payload.get("code"))
    if not (200 <= http_status < 300) or payload.get("error"):
        return False
    if code is None or isinstance(code, str) and not code.strip():
        return True
    return type(code) in (int, str) and (
        str(code) == "0" or re.fullmatch(r"2[0-9]{2}", str(code)) is not None
    )


def execute(api_path, slug, params, inline, classify, *, name=None):
    api.configure_stdio()
    key = api.get_api_key()
    if not key:
        print("缺少 LinkFox Key，请查看 references/onboarding.md", file=sys.stderr)
        return 2
    try:
        path, stream = api.reserve_output(slug, name or api_path.rsplit("/", 1)[-1].lower())
    except (OSError, ValueError):
        print("当前工作目录下的 LinkFox 会话输出或元数据不可写", file=sys.stderr)
        return 2

    with stream:
        try:
            http_status, payload = api.gateway_request(api_path, params, key)
        except (ValueError, TypeError, RecursionError):
            http_status, payload = 0, {"error": "GATEWAY_REQUEST_FAILED"}
        if gateway_succeeded(http_status, payload):
            try:
                ok, guidance = classify(http_status, payload)
            except (KeyError, TypeError, ValueError):
                ok, guidance = False, "网关响应字段格式无效"
        else:
            ok, guidance = False, gateway_guidance(http_status, payload)
        safe = api.sanitize(payload, payload, params)
        outcome = {"gatewayHttpStatus": http_status}
        if params.get("requestId") and api_path in (OPERATIONS_PATH, STATUS_PATH):
            outcome["clientRequestId"] = params["requestId"]
            outcome["connectionId"] = params["connectionId"]
            if not ok:
                guidance = (guidance + "。保留原 requestId，结果不明确时查询 operationStatus")
        safe["_linkfox"] = outcome
        try:
            serialized = json.dumps(safe, ensure_ascii=False, indent=2)
            stream.write(serialized)
            stream.flush()
        except (OSError, ValueError, RecursionError):
            print("保存响应失败。若已提交写操作，请查询原 requestId 的回执", file=sys.stderr)
            return 1
    try:
        api.register_output(path, slug)
    except (OSError, ValueError):
        print(f"响应已保存，登记会话元数据失败：{path}", file=sys.stderr)
        return 1
    print(f"Saved full response: {path} ({len(serialized.encode('utf-8', 'backslashreplace'))} bytes)")
    if inline or len(serialized.encode("utf-8", "backslashreplace")) <= api.SMALL_THRESHOLD:
        print(serialized)
    else:
        api.summarize(safe)
    if guidance:
        # An authorization link has been checked by the route adapter before presentation.
        action = response_fields(payload, "authorizeUrl").get("authorizeUrl") if ok else None
        print(api.sanitize(guidance, payload, params, allowed_value=action), file=sys.stderr)
    return 0 if ok else 1


def gateway_guidance(http_status, payload):
    code = str(payload.get("errcode", ""))
    if http_status == 401 or code in {"401", "1002"}:
        return "LinkFox 身份无效，请核对当前网关和已配置的 Key"
    if http_status == 402 or code == "402":
        return "LinkFox 网关返回余额或计费限制，请查看 references/onboarding.md"
    if http_status == 0:
        return "LinkFox 网关请求未取得响应"
    return "LinkFox 请求失败，请查看保存的 HTTP 状态及业务码"


def validate_uuid(value, name):
    if not isinstance(value, str) or not UUID_FORMAT.fullmatch(value):
        raise ValueError(f"{name} 必须是 UUID 字符串")


def load_catalog():
    path = Path(__file__).resolve().parents[1] / "references" / "operations.json"
    try:
        items = json.loads(path.read_text(encoding="utf-8"))
        return {item["id"]: item for item in items}
    except (OSError, ValueError, KeyError, TypeError):
        raise ValueError("未能读取本 Skill 的操作目录") from None


def operation_outcome(http_status, payload):
    result = response_fields(payload, "status", "httpStatus")
    status = result.get("status")
    if not isinstance(status, str):
        return False, "响应缺少符合约定的业务状态"
    upstream = result.get("httpStatus")
    received = type(upstream) is int and 200 <= upstream < 300
    if status == "SUCCEEDED" and received and str(result.get("upstreamCode")) == "0":
        if result.get("dataUnavailable") is True:
            return True, "操作成功，历史响应数据当前不可读"
        return True, ""
    if status == "FILE_RECEIVED" and received and result.get("httpFile") is True:
        return True, "已收到文件响应，请按所调用的接口检查文件内容"
    known = {
        "PENDING": "操作尚在处理中",
        "UNKNOWN": "当前结果不明确",
        "RATE_LIMITED": "TikTok Ads 请求被限流",
        "PROXY_CREDENTIAL_REJECTED": "紫鸟代理凭证被拒绝，请检查广告连接",
        "PROXY_FORBIDDEN": "紫鸟代理拒绝请求，请核对代理配置和访问范围",
        "UPSTREAM_FORBIDDEN": "TikTok 拒绝资源访问",
        "UPSTREAM_UNAVAILABLE": "TikTok Ads 上游暂不可用",
        "REJECTED": "TikTok Ads 拒绝请求，请核对业务码、权限和参数",
    }
    return False, known.get(status, "响应缺少符合约定的业务状态或成功码")


def validate_public_params(value):
    if isinstance(value, dict):
        for name, child in value.items():
            if api.normalized(name) in SERVER_FIELDS:
                raise ValueError("params 含后端管理的凭据或代理字段")
            validate_public_params(child)
    elif isinstance(value, list):
        for item in value:
            validate_public_params(item)
    elif isinstance(value, str):
        text = value.lstrip()
        if "ttbiz_" in text or api.get_api_key() and api.get_api_key() in text:
            raise ValueError("params 含平台或 LinkFox 凭据")
        if text.startswith(("{", "[")):
            try:
                decoded = json.loads(text)
            except ValueError:
                return
            if isinstance(decoded, (dict, list)):
                validate_public_params(decoded)


def run_operation(slug, argv=None, *, operation=None, allow_groups=None, validate=None, classify=None):
    try:
        payload, inline = cli_args(argv)
        unknown = payload.keys() - {"connectionId", "operation", "params", "requestId", "files"}
        if unknown:
            raise ValueError("请求顶层仅支持 connectionId、operation、params、requestId 和 files")
        validate_uuid(payload.get("connectionId"), "connectionId")
        if operation is not None and payload.get("operation", operation) != operation:
            raise ValueError("该脚本只调用对应的目录操作")
        operation = operation or payload.get("operation")
        if not isinstance(operation, str):
            raise ValueError("operation 必须是固定目录 ID")
        item = load_catalog().get(operation)
        if item is None or allow_groups is not None and item["group"] not in allow_groups:
            raise ValueError("该操作未登记在本 Skill 的目录中")
        payload["operation"] = operation
        params = payload.get("params", {})
        if not isinstance(params, dict):
            raise ValueError("params 必须是 JSON 对象")
        validate_public_params(params)
        if "files" in payload and not isinstance(payload["files"], list):
            raise ValueError("files 必须是 JSON 数组")
        if item["effect"] == "write":
            validate_uuid(payload.get("requestId"), "requestId")
        elif "requestId" in payload:
            raise ValueError("只读操作无需 requestId")
        if validate:
            validate(operation, params)
    except (ValueError, RecursionError) as failure:
        api.configure_stdio()
        print(api.sanitize(str(failure)), file=sys.stderr)
        return 2
    def classify_response(http_status, response):
        if item["effect"] == "write" and not matches_receipt(payload["requestId"], response):
            return False, "回执中的 clientRequestId 缺失或与原请求不一致"
        if classify is None:
            return operation_outcome(http_status, response)
        return classify(operation, http_status, response)

    return execute(OPERATIONS_PATH, slug, payload, inline, classify_response, name=operation)


def matches_receipt(expected_request_id, payload):
    result = response_fields(payload, "status", "httpStatus")
    returned = result.get("clientRequestId")
    return (isinstance(returned, str) and UUID_FORMAT.fullmatch(returned) is not None
            and returned.lower() == expected_request_id.lower())


def receipt_outcome(expected_request_id, http_status, payload):
    if not matches_receipt(expected_request_id, payload):
        return False, "回执中的 clientRequestId 缺失或与原请求不一致"
    return operation_outcome(http_status, payload)


def run_status(slug, argv=None):
    try:
        payload, inline = cli_args(argv)
        if set(payload) != {"connectionId", "requestId"}:
            raise ValueError("回执查询需要 connectionId 和原 requestId")
        for field in ("connectionId", "requestId"):
            validate_uuid(payload[field], field)
    except ValueError as failure:
        api.configure_stdio()
        print(api.sanitize(str(failure)), file=sys.stderr)
        return 2
    def classify_receipt(http_status, response):
        return receipt_outcome(payload["requestId"], http_status, response)

    return execute(STATUS_PATH, slug, payload, inline, classify_receipt, name="operation-status")
