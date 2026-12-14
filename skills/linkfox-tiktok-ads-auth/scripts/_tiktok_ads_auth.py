"""TikTok Ads 授权接口适配；传输、脱敏和输出由包内公共层负责。"""

import re
import sys
from urllib.parse import parse_qsl, urlsplit
from uuid import UUID

from call_api import SECRET_FIELDS, SECRET_TEXT, get_api_key, normalized
from _tiktok_ads_cli import cli_args, execute, gateway_succeeded, response_fields


FIELDS = {
    "authorizeUrl": (set(), {"accountName", "longTerm"}),
    "authorizationStatus": ({"requestId"}, set()),
    "authorizedAccounts": (set(), set()),
    "syncAdvertisers": ({"connectionId"}, set()),
    "refresh": ({"connectionId"}, set()),
    "disconnect": ({"connectionId"}, set()),
    "revoke": ({"connectionId"}, set()),
}
UUID_PATTERN = re.compile(r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}\Z")
ACCOUNT_STATES = ("PENDING_DISCOVERY", "EMPTY", "AVAILABLE")
CONNECTION_STATES = (
    "ACTIVE", "EXPIRED", "REAUTHORIZATION_REQUIRED", "REFRESH_UNCERTAIN",
    "REVOKING", "REVOKE_UNCERTAIN", "DISCONNECTED", "REVOKED",
)
FORBIDDEN_QUERY_KEYS = SECRET_FIELDS | {"code", "callbackcode", "codeverifier"}


def canonical_uuid(value):
    if not isinstance(value, str) or not UUID_PATTERN.fullmatch(value):
        raise ValueError("requestId 和 connectionId 须使用接口返回的带连字符 UUID")
    return str(UUID(value))


def validate(params, operation):
    if operation not in FIELDS or not isinstance(params, dict):
        raise ValueError("授权参数必须为 JSON 对象")
    required, optional = FIELDS[operation]
    if not required <= params.keys() or params.keys() - required - optional:
        raise ValueError("授权操作的参数字段不正确，见 references/api.md；不传 groupId 或平台令牌")
    result = dict(params)
    for field in ("requestId", "connectionId"):
        if field in result:
            result[field] = canonical_uuid(result[field])
    if "accountName" in result and result["accountName"] is not None:
        name = result["accountName"]
        if not isinstance(name, str):
            raise ValueError("accountName 必须为字符串或 null")
        key = get_api_key()
        if "ttbiz_" in name.lower() or key and key in name:
            raise ValueError("accountName 不能包含凭证")
        if any(ord(char) < 32 or 0x7F <= ord(char) <= 0x9F or 0xD800 <= ord(char) <= 0xDFFF for char in name):
            raise ValueError("accountName 不能包含控制字符或无效 Unicode")
        if len(name.strip().encode("utf-16-le")) // 2 > 128:
            raise ValueError("accountName 最多 128 个字符")
    if "longTerm" in result and result["longTerm"] is not None and type(result["longTerm"]) is not bool:
        raise ValueError("longTerm 必须为 JSON 布尔值或 null")
    return result


def response_uuid(value):
    try:
        return canonical_uuid(value)
    except ValueError:
        return None


def authorization_url(value):
    if not isinstance(value, str) or not value or any(char.isspace() or not char.isprintable() for char in value):
        return None
    api_key = get_api_key()
    if api_key and api_key in value:
        return None
    try:
        url = urlsplit(value)
        if (url.scheme != "https" or url.hostname != "business-api.tiktok.com"
                or url.port not in (None, 443) or url.username is not None or url.password is not None
                or url.path not in ("/portal/auth", "/portal/auth/") or url.fragment):
            return None
        for key, content in parse_qsl(url.query, keep_blank_values=True, errors="strict"):
            query_field = normalized(key)
            if (query_field in FORBIDDEN_QUERY_KEYS or query_field.endswith(("token", "secret"))
                    or "ttbiz_" in content.lower() or SECRET_TEXT.search(content)
                    or api_key and (api_key in key or api_key in content)):
                return None
        return value
    except ValueError:
        return None


def connection_fields(payload):
    result = response_fields(payload, "connectionId", "advertiserIds", "advertiserStatus", "status")
    ids = result.get("advertiserIds")
    if (not response_uuid(result.get("connectionId")) or not isinstance(ids, list)
            or not all(isinstance(value, str) and re.fullmatch(r"[0-9]{1,32}", value) for value in ids)
            or result.get("advertiserStatus") not in ACCOUNT_STATES
            or result.get("status") not in CONNECTION_STATES):
        return None
    if result["advertiserStatus"] == "AVAILABLE" and not ids:
        return None
    if result["advertiserStatus"] in {"EMPTY", "PENDING_DISCOVERY"} and ids:
        return None
    return result


def classify(operation, http_status, payload, params):
    code = payload.get("errcode", payload.get("code"))
    if not gateway_succeeded(http_status, payload) or str(code) not in {"0", "200"}:
        return False, "接口未成功；先区分 LinkFox 认证、用量与 TikTok 授权错误，不自动重试。"
    if operation == "authorizeUrl":
        fields = response_fields(payload, "requestId", "status", "authorizeUrl", "expiresAt")
        url = authorization_url(fields.get("authorizeUrl"))
        expires_at = fields.get("expiresAt")
        if (fields.get("status") != "PENDING" or not response_uuid(fields.get("requestId"))
                or url is None or type(expires_at) is not int or expires_at <= 0):
            return False, "授权链接响应格式无效，未展示链接；保留脱敏诊断并核对服务。"
        # 仅供当次交互展示；公共执行器不得把 guidance 写进 JSON、缓存或元数据。
        return True, ("本次 TikTok 临时授权链接\n" + url
                      + "\n到期时间见 expiresAt（Unix 毫秒）。完成后使用原 requestId 查询授权结果。")
    if operation == "authorizationStatus":
        fields = response_fields(payload, "requestId", "status")
        if response_uuid(fields.get("requestId")) != params["requestId"]:
            return False, "授权状态响应的 requestId 与原申请不匹配。"
        state = fields.get("status")
        if state == "AUTHORIZED" and response_uuid(fields.get("connectionId")):
            return True, "授权已持久化。用返回的 connectionId 在当前用户的授权连接列表查看账户发现状态。"
        if state == "PENDING":
            return True, "授权仍在等待；保留原 requestId，不自动新建授权或连续轮询。"
        if state in ("EXPIRED", "FAILED"):
            return False, "本次授权已过期或失败；按用户意愿重新发起，不重复使用旧链接。"
        return False, "授权状态响应格式无效。"
    if operation == "authorizedAccounts":
        fields = response_fields(payload, "total", "connections")
        items = fields.get("connections")
        if (not isinstance(items, list) or type(fields.get("total")) is not int
                or fields["total"] != len(items) or any(connection_fields(item) is None for item in items)):
            return False, "授权连接列表响应格式无效。"
        if not items:
            return True, "当前用户没有授权连接；空列表是有效结果，按用户意愿发起授权。"
        return True, "已取得当前用户的授权连接；ACTIVE 且账户发现完成不代表一定有可用广告账户。"
    if operation in {"syncAdvertisers", "refresh"}:
        fields = connection_fields(payload)
        if fields is None:
            return False, "连接响应格式无效。"
        if response_uuid(fields["connectionId"]) != params["connectionId"]:
            return False, "响应的 connectionId 与请求不匹配。请查询原连接。"
        if fields["status"] != "ACTIVE":
            return False, "连接当前不可用；按返回状态恢复，不重放续期或撤销请求。"
        if operation == "syncAdvertisers":
            if fields["advertiserStatus"] == "PENDING_DISCOVERY":
                return False, "广告账户仍未完成发现，不能视为同步成功。"
            return True, "广告账户同步完成；EMPTY 表示成功但没有广告账户，不编造广告 ID。"
        return True, "短期授权已续期；后续继续使用原 connectionId，无需取得平台令牌。"
    if operation in {"disconnect", "revoke"}:
        fields = response_fields(payload, "connectionId", "status")
        expected = "DISCONNECTED" if operation == "disconnect" else "REVOKED"
        if response_uuid(fields.get("connectionId")) == params["connectionId"] and fields.get("status") == expected:
            return True, ("当前连接已本地解绑；未撤销 TikTok 上游授权。" if operation == "disconnect"
                          else "当前连接使用的代理令牌已撤销；其他授权连接需分别核对。")
        return False, "连接操作未返回预期终态；先查原连接，不自动重复提交。"
    return False, "未登记的授权操作。"


def run_auth(api_path, operation, slug, argv=None, *, optional=False):
    try:
        params, inline = cli_args(argv, optional=optional)
        params = validate(params, operation)
    except (ValueError, TypeError) as error:
        print("输入无效：" + str(error), file=sys.stderr)
        return 2
    return execute(api_path, slug, params, inline,
                   lambda status, payload: classify(operation, status, payload, params),
                   name=operation.lower())
