"""Run the named Lazada operations exposed by this Skill."""
import argparse
from pathlib import Path
import re
import sys

from call_api import run

WRITE_STATUSES = {"SUCCEEDED", "REJECTED", "PARTIAL", "UNKNOWN"}
PRIVATE_FIELDS = frozenset({
    "address", "addressbilling", "addressshipping", "billingaddress", "shippingaddress",
    "buyer", "buyername", "customer", "customerfirstname", "customerlastname",
    "customername", "consignee", "recipientname", "phonenumber", "mobile", "email",
    "buyeremail", "customeremail", "phone", "phone2", "taxid", "bankaccount",
    "bankaccountnumber", "accountnumber",
})
KNOWN_ERRORS = {
    "Lazada 授权已失效，请重新授权": "REAUTHORIZATION_REQUIRED",
    "Lazada 店铺授权已失效，请重新授权": "REAUTHORIZATION_REQUIRED",
    "Lazada 代理拒绝访问，请检查出口 IP 白名单": "LAZADA_PROXY_FORBIDDEN",
    "Lazada 店铺写操作尚未启用": "LAZADA_WRITES_DISABLED",
    "Lazada 店铺二进制素材上传尚未启用": "LAZADA_UPLOADS_DISABLED",
}
UPSTREAM_ERROR = re.compile(
    r"(?:Lazada 拒绝了查询|Lazada 应用缺少该接口权限|Lazada 请求频率超限，请稍后重试"
    r"|(?P<unknownWrite>Lazada 操作结果待核实，请先核对店铺中的业务结果，避免重复提交)"
    r"|Lazada 请求签名校验失败，请联系紫鸟排查代理签名与参数转发)"
    r"(?:，上游错误码 (?P<upstreamCode>[0-9]{1,9}|[A-Za-z][A-Za-z0-9_.-]{0,47}))?"
    r"(?:，请求编号 (?P<upstreamRequestId>[A-Za-z0-9_.-]{1,64}))?"
)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def prepare(request, operation):
    if not nonempty(request.get("connectionId")):
        raise ValueError("请提供已授权店铺的 connectionId")
    if request.keys() - {"connectionId", "params"}:
        raise ValueError("输入含该操作不支持的字段，见 references/api.md")
    params = request.get("params", {})
    if not isinstance(params, dict):
        raise ValueError("params 必须为 JSON 对象")
    return {"connectionId": request["connectionId"], "operation": operation, "params": params}


def interpret(payload, write):
    data = payload.get("data")
    if write:
        envelope = payload if "status" in payload else data
    elif isinstance(data, dict) and "data" in data and "requestId" in data:
        envelope = data
    else:
        envelope = payload if "requestId" in payload else data
    if not isinstance(envelope, dict) or "data" not in envelope:
        return False, {"error": "INVALID_PROXY_RESPONSE"}
    request_id = envelope.get("requestId")
    if not isinstance(request_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", request_id):
        request_id = None
    result = {"data": envelope["data"], "requestId": request_id}
    if write:
        status = envelope.get("status")
        if not isinstance(status, str) or status not in WRITE_STATUSES:
            return False, {"error": "INVALID_WRITE_RESULT", "requestId": request_id}
        result["status"] = status
        return status == "SUCCEEDED", result
    if not isinstance(result["data"], (dict, list)):
        return False, {"error": "INVALID_PROXY_DATA", "requestId": request_id}
    return True, result


def error_diagnostics(message, write):
    if not isinstance(message, str) or len(message) > 256:
        return {}
    message = message.removeprefix("第三方异常：").removeprefix("参数错误：")
    error = KNOWN_ERRORS.get(message)
    if error:
        return {"error": error}
    match = UPSTREAM_ERROR.fullmatch(message)
    if not match:
        return {}
    result = {name: match[name] for name in ("upstreamCode", "upstreamRequestId") if match[name]}
    if write and match["unknownWrite"]:
        result["status"] = "UNKNOWN"
    return result


def read_upload_params(path, limit):
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(Path.cwd().resolve()) or not resolved.is_file():
        raise ValueError("二进制素材参数须为当前工作目录内的普通文件")
    with resolved.open("rb") as file:
        raw = file.read(limit + 1)
    if len(raw) > limit:
        raise ValueError(f"二进制素材参数文件不能超过 {limit} 字节")
    return raw.decode("utf-8-sig")


def main(api_path, slug, operations, argv=None, *, private_operations=frozenset(),
         private_fields=frozenset(), file_limits=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=operations)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("params", nargs="?", help="JSON object")
    source.add_argument("--params-file", type=Path, help="UTF-8 JSON file")
    parser.add_argument("--inline", action="store_true")
    parser.add_argument("--no-cache", action="store_true")
    args = parser.parse_args(argv)
    limit = (file_limits or {}).get(args.operation)
    if limit is not None and args.params_file is None:
        print("二进制素材操作须使用 --params-file", file=sys.stderr)
        return 2
    try:
        if limit is not None:
            raw = read_upload_params(args.params_file, limit)
        else:
            raw = args.params_file.read_text(encoding="utf-8-sig") if args.params_file else args.params
    except (OSError, UnicodeError, RuntimeError):
        print("无法读取 UTF-8 JSON 参数文件", file=sys.stderr)
        return 2
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    options = [flag for flag, enabled in (("--inline", args.inline), ("--no-cache", args.no_cache)) if enabled]
    operation = args.operation
    write = operations[operation]

    return run(api_path, f"{slug}-{operation}", argv=[raw, *options],
               prepare=lambda request: prepare(request, operation),
               interpret=lambda payload: interpret(payload, write),
               private_fields=PRIVATE_FIELDS | private_fields,
               error_diagnostics=lambda message: error_diagnostics(message, write),
               uncertain_transport={"status": "UNKNOWN"} if write else None,
               private_output=operation in private_operations)
