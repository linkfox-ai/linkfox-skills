#!/usr/bin/env python3
"""Check LinkFox Key configuration and gateway authentication."""

from http.client import HTTPException
import json
from urllib.error import HTTPError
from urllib.request import Request, build_opener

import call_api


ACCOUNT_PATH = "/account/currentByAPI"
TIMEOUT_SECONDS = 30
MAX_RESPONSE_BYTES = 65536


def _check_account(base, headers):
    request = Request(base + ACCOUNT_PATH, headers=headers, method="GET")
    try:
        with build_opener(call_api._NoRedirect()).open(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        with error:
            return {"error": "网关未通过账户检查", "httpStatus": error.code}, 2
    except (HTTPException, OSError, ValueError):
        return {"error": "网关账户查询失败"}, 2

    if len(raw) > MAX_RESPONSE_BYTES:
        return {"error": "网关账户响应超出读取限制"}, 2
    try:
        payload = json.loads(raw)
    except (UnicodeError, ValueError, RecursionError):
        return {"error": "网关账户响应不是有效 JSON"}, 2
    if not isinstance(payload, dict) or not call_api._gateway_ok(status, payload):
        return {"error": "网关账户响应未确认授权", "httpStatus": status}, 2
    is_team_user = payload.get("isTeamUser")
    if type(is_team_user) is not bool:
        return {"error": "网关账户响应缺少有效的账户类型"}, 2
    return {"authenticated": True, "accountType": "team" if is_team_user else "personal"}, 0


def main(argv=None):
    parser = call_api._Parser(description="检查 LinkFox Key 配置或验证网关认证", allow_abbrev=False)
    parser.add_argument("command", choices=("check-key", "check-account"))
    try:
        args = parser.parse_args(argv)
        base, _, headers = call_api._configuration()
    except call_api._UsageError as error:
        result, code = {"error": str(error)}, 1
    except ValueError:
        result, code = {"error": "网关地址无效"}, 1
    else:
        if args.command == "check-key":
            result, code = {"configured": True}, 0
        else:
            result, code = _check_account(base, headers)

    print(json.dumps(result))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
