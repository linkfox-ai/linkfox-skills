#!/usr/bin/env python3
"""LinkFox 账号与环境引导 CLI（单文件版）。

子命令：
  send-code <phone>              发送短信验证码
  login <phone> <code> [--channel CHANNEL] 验证码登录并获取 API key
  list-plans                     列出当前用户可购买的套餐
  order <plan_id> <method>       下单并渲染支付二维码（method: wechat|alipay）
  query <order_id>               查询订单状态
  --help                         查看完整帮助

所有子命令输出 stdout JSON。stderr 仅日志。自包含，不依赖 _shared/。
环境变量的配置方式见 references/onboarding.md。
"""
from __future__ import annotations

import argparse
import base64
import io
import json
import math
import os
from pathlib import Path
import re
import secrets
import sys
import tempfile
import time
import urllib.error
from urllib.request import HTTPRedirectHandler, Request, build_opener

# Windows 控制台默认 GBK，reconfigure 保证 QR ASCII 与中文可管道输出。
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        try:
            _s.reconfigure(encoding="utf-8")
        except Exception:
            pass

try:
    import requests
except ImportError:
    requests = None  # 登录/agent-user 链路调用时再报错

TAG = "[real]"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/149.0.0.0 Safari/537.36")

# 登录链路固定 uid header（实测可用）
_LOGIN_FIXED_UID = (os.environ.get("LINKFOX_LOGIN_FIXED_UID")
                    or "eyJhX2lkIjoiNmEyMmM4YjA1YmM5MTZhIiwiZF9pZCI6IiJ9")

AGREEMENTS = {
    "user_agreement": "https://agent.linkfox.com/agreement/term",
    "service_agreement": "https://agent.linkfox.com/agreement/service",
    "privacy_policy": "https://agent.linkfox.com/agreement/privacy",
}
PAY_METHOD_MAP = {"wechat": "WX_PAY", "alipay": "ALI_PAY"}
_ORDER_STATE_MAP = {
    "wait_pay": "unpaid", "paid": "paid", "finished": "paid",
    "expire": "expired", "expired": "expired",
    "cancel": "cancelled", "cancelled": "cancelled",
}


# ============================================================
# Env / 小工具
# ============================================================

def _env_base(name: str, default: str, *fallbacks: str) -> str:
    for n in (name, *fallbacks):
        v = os.environ.get(n)
        if v:
            return v.rstrip("/")
    return default.rstrip("/")


def _agent_base() -> str:
    return _env_base("LINKFOX_AGENT_API_URL", "https://tool-gateway.linkfox.com", "LINKFOX_TOOL_GATEWAY")


def _login_base() -> str:
    return _env_base("LINKFOX_LOGIN_API_URL", "https://api.linkfox.com")


def _agent_user_base() -> str:
    return _env_base("LINKFOX_AGENT_USER_API_URL", "https://agent-api.linkfox.com")


def _api_key() -> str:
    return os.environ.get("LINKFOX_AGENT_API_KEY") or os.environ.get("LINKFOXAGENT_API_KEY") or ""


def _mask_phone(phone: str) -> str:
    return f"{phone[:3]}****{phone[-4:]}" if re.fullmatch(r"\d{11}", phone) else "****"


def _b64url_json(part: str) -> dict:
    """base64url 解码 JWT 段（自动补 padding），失败返回空 dict。"""
    try:
        data = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _uid_header(access_token: str, user_id: str) -> str:
    """base64url({"a_id":<JWT header.a>,"d_id":<userId>})。"""
    parts = (access_token or "").split(".")
    hdr = _b64url_json(parts[1]) if len(parts) >= 2 else {}
    raw = json.dumps({"a_id": hdr.get("a", ""), "d_id": str(user_id)}, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode()


# ============================================================
# 会话目录 + 二维码
# ============================================================

def session_dir() -> str:
    """下单前检查实际二维码目录，避免静默切换到其他工作区。"""
    acpx = (os.environ.get("ACPX_WORKSPACES") or "").split(os.pathsep)[0].strip()
    root = Path(acpx or os.getcwd()).resolve()
    ts = time.time()
    sid = (os.environ.get("SESSION_ID") or "").strip() or (
        time.strftime("%H%M%S", time.localtime(ts)) + "-" + secrets.token_hex(3))
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", sid) or sid.endswith("."):
        raise ValueError("会话目录名无效")
    path = root / "linkfox" / time.strftime("%Y-%m-%d", time.localtime(ts)) / sid
    if path.resolve() != path:
        raise ValueError("会话目录包含重定向路径")
    path.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path):
        pass
    return str(path)


def render_qr(content: str, out_dir: str) -> dict:
    try:
        import qrcode
    except ImportError:
        err = "缺少 qrcode 依赖，请运行: pip install qrcode pillow"
        print(f"{TAG} render_qr: {err}", file=sys.stderr)
        return {"png_path": None, "ascii_qr": None, "error": err}
    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, f"qr-{secrets.token_hex(12)}.png")
    qr = qrcode.QRCode(border=1)
    qr.add_data(content)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    with open(png_path, "xb") as stream:
        image.save(stream, format="PNG")
    buf = io.StringIO()
    qr.print_ascii(out=buf, invert=True)
    return {"png_path": png_path, "ascii_qr": buf.getvalue()}


# ============================================================
# HTTP：requests 走登录/agent-user 链路，urllib 走网关
# ============================================================

def _require_requests() -> None:
    if requests is None:
        raise RuntimeError("缺少 requests 依赖，请运行: pip install requests")


def _http_post(url: str, body: dict, headers: dict, timeout: int = 30) -> dict:
    """登录请求只发送一次，避免把认证信息转发至重定向地址。"""
    try:
        _require_requests()
    except RuntimeError as e:
        return {"_error": str(e)}
    try:
        r = requests.post(url, json=body or {}, headers={**headers, "REQUEST_MODE": "skill"},
                          timeout=timeout, allow_redirects=False)
        if not 200 <= r.status_code < 300:
            return {"_error": f"HTTP {r.status_code}"}
        payload = r.json()
        if isinstance(payload, dict) and "_error" not in payload:
            return payload
    except Exception:
        return {"_error": "请求失败或响应无法解析"}
    return {"_error": "响应格式无效"}


def _explicit_failure(resp: dict) -> bool:
    return (bool(resp.get("error"))
            or str(resp.get("success")).strip().lower() in ("false", "0")
            or resp.get("errorCode") not in (None, "", 0, "0", 200, "200", "OK"))


def _auth_success(resp: dict) -> bool:
    """认证服务返回多种状态字段，任何显式失败均优先。"""
    if "_error" in resp or _explicit_failure(resp):
        return False
    if "success" in resp and resp["success"] is not True:
        return False
    for field in ("errcode", "code"):
        if field in resp and resp[field] not in (200, "200", "OK"):
            return False
    return any(field in resp for field in ("success", "errcode", "code"))


def _auth_error(resp: dict) -> str:
    # 仅返回本地构造的错误或业务状态码，服务端消息和异常可能包含验证码、Key 或令牌。
    if "_error" in resp:
        return resp["_error"]
    for name in ("errorCode", "errcode", "code"):
        if resp.get(name) in (200, "200"):
            continue
        if re.fullmatch(r"[0-9]{3,6}", str(resp.get(name, ""))):
            return f"认证失败（{name}={resp[name]}）"
    return "认证失败，请核对账号及授权状态"


def _headers(source: str, origin_host: str, *, access_token: str = "",
             user_id: str = "", group_id: str = "") -> dict:
    """构造带浏览器指纹的 headers；access_token 存在则挂 authorization+uid。"""
    h = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json;charset=UTF-8",
        "Origin": f"https://{origin_host}",
        "Referer": f"https://{origin_host}/",
        "source": source,
        "User-Agent": UA,
    }
    if access_token:
        h["authorization"] = access_token
    # uid 是登录链路的独立门禁（生产缺失/非法均返回 30021 非法uid），与 authorization 无关，
    # 故不能嵌在 if access_token 内：/user/v*/web/login 不带 token 但同样要求 uid。
    h["uid"] = _uid_header(access_token, user_id) if user_id else _LOGIN_FIXED_UID
    if group_id:
        h["tid"] = group_id
    return h


def _login_post(path: str, body: dict) -> dict:
    return _http_post(f"{_login_base()}{path}", body,
                      _headers("ai-linkfox-web", "ai.linkfox.com", access_token=""))


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _gateway(method: str, path: str, body: dict | None = None) -> dict:
    """只有明确的只读操作允许重试。"""
    key = _api_key()
    if not key:
        raise RuntimeError("请先配置 LinkFox API Key")
    url = f"{_agent_base()}{path}"
    body_bytes = json.dumps(body or {}).encode() if method == "POST" else None
    read_only = (method, path) in {
        ("GET", "/account/currentByAPI"), ("POST", "/package/getByTypeByAPI"),
        ("POST", "/order/getByAPI"),
    }
    opener = build_opener(_NoRedirect)
    for attempt in range(3 if read_only else 1):
        if attempt:
            time.sleep(1 << (attempt - 1))
        headers = {"REQUEST_MODE": "skill", "Authorization": key, "User-Agent": "LinkFox-Skill/2.0"}
        for name in ("SESSION_ID", "MESSAGE_ID", "MODE_ID", "APP_NAME"):
            headers[name] = os.environ.get(name, "")
        if method == "POST":
            headers["Content-Type"] = "application/json"
        try:
            req = Request(url, method=method, data=body_bytes, headers=headers)
            with opener.open(req, timeout=30) as resp:
                payload = json.loads(resp.read())
                if isinstance(payload, dict):
                    return payload
                message = "网关响应格式无效"
        except urllib.error.HTTPError as e:
            status = e.code
            e.close()
            if status == 401:
                raise RuntimeError("鉴权失败（401），请检查 LINKFOX_AGENT_API_KEY 或 LINKFOXAGENT_API_KEY") from None
            if status == 402:
                raise RuntimeError("算力余额不足（402），请充值") from None
            if status == 403:
                raise RuntimeError("无权限（403）") from None
            message = f"HTTP {status}"
            if status not in (408, 429, 500, 502, 503, 504):
                break
        except Exception:
            message = "网关请求失败或响应无法解析"
    if not read_only:
        message += "，下单结果不明，请先在 LinkFox 核对订单，勿重复下单"
    raise RuntimeError(message)


# ============================================================
# 业务：用户信息 / 套餐 / 订单
# ============================================================

def _check_biz(resp: dict, tag: str) -> dict:
    for field in ("errcode", "code"):
        if resp.get(field) not in (None, 200, "200", "OK"):
            code = str(resp[field])
            detail = f"（{field}={code}）" if re.fullmatch(r"[0-9]{3,6}", code) else ""
            raise RuntimeError(f"{tag} 业务错误{detail}")
    if _explicit_failure(resp):
        raise RuntimeError(f"{tag} 业务错误")
    return resp


def fetch_user_info() -> dict:
    user = _check_biz(_gateway("GET", "/account/currentByAPI"), "currentByAPI")
    if not isinstance(user.get("isTeamUser"), bool):
        raise RuntimeError("无法确认个人或团队账号，请先在 LinkFox 核对")
    return user


def fetch_packages(package_type: int) -> list:
    resp = _check_biz(_gateway("POST", "/package/getByTypeByAPI", {"packageType": package_type}),
                      "getByTypeByAPI")
    packages = resp.get("packageList")
    if not isinstance(packages, list):
        raise RuntimeError("套餐列表格式无效")
    return packages


def normalize_package(p: dict) -> dict | None:
    """免费版（price=0）返回 None 供过滤。"""
    if not isinstance(p, dict):
        raise RuntimeError("套餐响应格式无效")
    try:
        price = float(p.get("packagePrice", 0) or 0)
    except (TypeError, ValueError, OverflowError):
        raise RuntimeError("套餐价格格式无效") from None
    if not math.isfinite(price) or price < 0:
        raise RuntimeError("套餐价格格式无效")
    if price == 0:
        return None
    try:
        ext = json.loads(p.get("extJson") or "{}")
    except Exception:
        ext = {}
    if not isinstance(ext, dict):
        ext = {}
    return {
        "plan_id": p.get("packageId", ""),
        "name": p.get("packageName", ""),
        "price": p.get("packagePrice", 0),
        "price_string": p.get("packagePriceString", ""),
        "original_price": p.get("originalPrice", 0),
        "original_price_string": p.get("originalPriceString", ""),
        "currency": "CNY",
        "credits": p.get("creditAmount", 0),
        "validity_period": p.get("validityPeriod", ""),
        "validity_period_type": p.get("validityPeriodType", ""),
        "description": p.get("description", ""),
        "is_recommend": bool(ext.get("isRecommend", False)),
        "logo_url": ext.get("logo", ""),
        "features": ext.get("features", []),
        "available_methods": ["wechat", "alipay"],
    }


def create_order(plan_id: str, method: str, user: dict) -> dict:
    if method not in PAY_METHOD_MAP:
        raise ValueError(f"不支持的支付方式 {method}，仅支持 wechat/alipay")
    is_team = user["isTeamUser"]
    # memberId 是 swoosh 路由层必填参数（缺失会被拒为“memberId 为必填参数”），但后端 *ByAPI
    # 下单只认 API key 解出的身份，body 里的值会被丢弃，故传固定占位值而不从 key 解 uid：
    # 一旦 key 格式变更，解析失败会把本可成功的下单误拦为“配置错误”。
    body = {
        "packageId": plan_id, "payType": PAY_METHOD_MAP[method], "payDeviceType": "PC",
        "memberId": "ignored", "groupId": user.get("currentGroupId", ""),
    }
    path = "/order/createTeamOrderByAPI" if is_team else "/order/createByAPI"
    resp = _check_biz(_gateway("POST", path, body), "下单")
    order_id = resp.get("orderId")
    if type(order_id) not in (str, int) or not order_id or not str(order_id).strip():
        raise RuntimeError("未收到订单号，请先在 LinkFox 核对订单，勿重复下单")
    return {
        "order_id": order_id,
        "qr_content": resp.get("payQrcode") or resp.get("payUrl", ""),
        "pay_url": resp.get("payUrl", ""),
        "pay_price": resp.get("payPrice", ""),
        "original_price": resp.get("originalPrice", ""),
        "discount_price": resp.get("discountPrice", ""),
        "state": resp.get("state", ""),
        "time_left": resp.get("timeLeft", 0),
        "expire_date": resp.get("expireDate", ""),
        "trade_no": resp.get("tradeNo", ""),
        "product": resp.get("product", ""),
        "pay_type": resp.get("payType", ""),
    }


def query_order(order_id: str) -> dict:
    resp = _check_biz(_gateway("POST", "/order/getByAPI", {"orderId": order_id}), "查询订单")
    state = resp.get("state", "")
    if not isinstance(state, str) or not state.strip():
        raise RuntimeError("未收到有效的订单状态，请按原订单号查询，勿重复下单")
    return {
        "order_id": order_id,
        "status": _ORDER_STATE_MAP.get(state, "unknown"),
        "state": state,
        "paid_at": resp.get("payDate") or None,
        "pay_price": resp.get("payPrice", ""),
        "time_left": resp.get("timeLeft", 0),
        "expire_date": resp.get("expireDate", ""),
        "trade_no": resp.get("tradeNo", ""),
        "product": resp.get("product", ""),
    }


# ============================================================
# 发送验证码 + 登录取 key
# ============================================================

def send_verify_code(phone: str) -> dict:
    masked = _mask_phone(phone)
    if not re.fullmatch(r"\d{11}", phone):
        return {"sent": False, "phone": masked, "errmsg": "手机号格式不正确（需 11 位数字）"}
    resp = _login_post("/user/v1/web/login", {
        "type": "sms", "method": "getVerifyCode",
        "data": {"authPhone": phone, "areaCode": "+86", "clientChannel": "LinkFoxAgent"},
    })
    if _auth_success(resp):
        return {"sent": True, "phone": masked, "area_code": "+86", "agreements": AGREEMENTS}
    return {"sent": False, "phone": masked, "errmsg": _auth_error(resp)}


def _login_v3(phone: str, code: str, channel: str) -> dict:
    resp = _login_post("/user/v3/web/login", {
        "type": "sms", "method": "login", "systemId": "LinkFoxAgent",
        "data": {"areaCode": "+86", "authPhone": phone, "authCode": code,
                 "sourceChannel": channel or "skill"},
    })
    if not _auth_success(resp):
        return {"error": f"login: {_auth_error(resp)}"}
    data = resp.get("data") if isinstance(resp.get("data"), dict) else {}
    access_token, user_id = data.get("accessToken"), data.get("userId")
    if not isinstance(access_token, str) or not access_token or not user_id:
        return {"error": "login: 响应缺 accessToken/userId"}
    return {
        "access_token": access_token,
        "refresh_token": data.get("refreshToken", "") or "",
        "user_id": str(user_id),
        "nick_name": data.get("userName", ""),
        "is_new_user": bool(data.get("newUser") or data.get("isFirstRegister")),
    }


def _login_by_token(access_token: str, refresh_token: str) -> dict:
    """新用户送算力。失败不阻断。"""
    resp = _http_post(f"{_agent_user_base()}/account/loginByToken", {
        "token": access_token, "refreshToken": refresh_token,
        "device": {"aid": "3026344186", "did": "", "type": "Windows",
                   "os": "10", "model": "149.0.0.0", "brand": "Chrome"},
    }, _headers("agent-linkfox-web", "agent.linkfox.com", access_token=access_token))
    if not _auth_success(resp):
        return {"error": f"loginByToken: {_auth_error(resp)}"}
    print(f"{TAG} loginByToken 成功，新用户算力已触发", file=sys.stderr)
    return {}


def _fetch_user_info_v3(access_token: str, user_id: str) -> dict:
    """从 userInfo 拿 group_id / member_id。"""
    resp = _http_post(f"{_login_base()}/linkFoxApp/api/userCenter/userInfo", {},
                      _headers("agent-linkfox-web", "agent.linkfox.com",
                               access_token=access_token, user_id=user_id))
    if not _auth_success(resp):
        return {"error": f"userInfo: {_auth_error(resp)}"}
    data = resp.get("data")
    teams = data.get("teamList") if isinstance(data, dict) else None
    if not isinstance(teams, list) or not all(isinstance(t, dict) for t in teams):
        return {"error": "userInfo: 团队列表格式无效"}
    if not teams:
        return {"error": "userInfo: 用户未开通任何团队空间，请先访问 https://agent.linkfox.com/ 完成开通"}
    selected = (next((t for t in teams if t.get("isSelect") == 1 and t.get("agentTeamId")), None)
                or next((t for t in teams if t.get("agentTeamId")), None))
    if not selected:
        return {"error": "userInfo: 所有团队均未开通 agent 空间，请访问 https://agent.linkfox.com/ 开通"}
    gid, mid = selected.get("agentTeamId"), selected.get("agentMemberId")
    if not gid or not mid:
        return {"error": "userInfo: 选中团队缺 agentTeamId/agentMemberId"}
    return {"group_id": str(gid), "member_id": str(mid), "team_name": selected.get("teamName", "")}


_TOKEN_KEYS = ("token", "key", "apiToken", "api_token", "apiKey", "api_key")


def _extract_token(resp: dict) -> str:
    if not isinstance(resp, dict):
        return ""
    for src in (resp, resp.get("data") if isinstance(resp.get("data"), dict) else {}):
        for k in _TOKEN_KEYS:
            v = src.get(k)
            if isinstance(v, str) and v.strip():
                return v.strip()
    d = resp.get("data")
    return d.strip() if isinstance(d, str) else ""


def _get_or_generate_api_token(access_token: str, user_id: str, group_id: str) -> dict:
    hdr = _headers("agent-linkfox-web", "ai.linkfox.com",
                   access_token=access_token, user_id=user_id, group_id=group_id)
    for path, source in (("/group/getApiToken", "existing"),
                         ("/group/generateApiToken", "generated")):
        resp = _http_post(f"{_agent_user_base()}{path}", {"id": group_id}, hdr)
        if not _auth_success(resp):
            return {"error": f"{path.rsplit('/', 1)[-1]}: {_auth_error(resp)}"}
        tok = _extract_token(resp)
        if tok:
            return {"api_key": tok, "source": source}
        # 只有明确返回空 token 的查询才能触发创建。缺字段或格式异常时停止。
        if source == "existing":
            data = resp.get("data")
            empty = "data" in resp and data in (None, "")
            for obj in (resp, data):
                if isinstance(obj, dict):
                    empty |= any(k in obj and obj[k] in (None, "") for k in _TOKEN_KEYS)
            if not empty:
                return {"error": "getApiToken: 无法确认是否已有 Key，未生成新 Key"}
    return {"error": "generateApiToken: 未收到 Key，请先在 LinkFox 核对"}


def login_and_get_key(phone: str, code: str, channel: str) -> dict:
    masked = _mask_phone(phone)
    if not re.fullmatch(r"\d{11}", phone):
        return {"error": "login: 手机号格式不正确", "phone": masked}
    if not re.fullmatch(r"\d{4,8}", code):
        return {"error": "login: 验证码格式不正确", "phone": masked}
    lg = _login_v3(phone, code, channel)
    if "error" in lg:
        return {"error": lg["error"], "phone": masked}
    if lg.get("is_new_user"):
        lbt = _login_by_token(lg["access_token"], lg["refresh_token"])
        if "error" in lbt:
            print(f"{TAG} {lbt['error']}（不影响拿 key）", file=sys.stderr)
    info = _fetch_user_info_v3(lg["access_token"], lg["user_id"])
    if "error" in info:
        return {"error": info["error"], "phone": masked}
    tok = _get_or_generate_api_token(lg["access_token"], lg["user_id"], info["group_id"])
    if "error" in tok:
        return {"error": tok["error"], "phone": masked}
    profile = {
        "phone": masked,
        "group_id": info["group_id"], "member_id": info["member_id"],
        "source": tok["source"], "nick_name": lg.get("nick_name", ""),
        "team_name": info.get("team_name", ""),
        "is_new_user": lg.get("is_new_user", False),
    }
    return {"api_key": tok["api_key"], **_redact(profile, (lg["access_token"], lg["refresh_token"], code))}


# ============================================================
# argparse 分发
# ============================================================

def _redact(value, secrets_to_hide):
    if isinstance(value, dict):
        return {k: _redact(v, secrets_to_hide) for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v, secrets_to_hide) for v in value]
    if isinstance(value, str):
        for secret in secrets_to_hide:
            if isinstance(secret, str) and secret:
                value = value.replace(secret, "[redacted]")
    return value


def _emit(obj: dict) -> None:
    # 仅登录命令的专用字段向用户交付 Key。
    result = _redact(obj, (_api_key(), obj.get("api_key")))
    if "api_key" in obj:
        result["api_key"] = obj["api_key"]
    print(json.dumps(result, ensure_ascii=False, indent=2))


def _cmd_send_code(args) -> int:
    r = send_verify_code(args.phone.strip())
    _emit(r)
    if r.get("sent"):
        print(f"{TAG} 验证码已发送到 {r['phone']}", file=sys.stderr)
    return 0 if r.get("sent") else 1


def _cmd_login(args) -> int:
    r = login_and_get_key(args.phone.strip(), args.code.strip(), args.channel)
    _emit(r)
    if "api_key" in r:
        print(f"{TAG} 成功获取 API key（来源: {r['source']}）", file=sys.stderr)
        return 0
    return 1


def _cmd_list_plans(args) -> int:
    try:
        user = fetch_user_info()
        is_team = bool(user.get("isTeamUser"))
        nick = user.get("nickName", "")
        pkgs = fetch_packages(7 if is_team else 1)
        plans = [n for n in (normalize_package(p) for p in pkgs) if n is not None]
        _emit({"plans": plans, "user": {"nickName": nick, "isTeamUser": is_team}})
        return 0
    except RuntimeError as e:
        _emit({"error": True, "message": str(e)})
        return 1


def _cmd_order(args) -> int:
    try:
        user = fetch_user_info()
        pkgs = fetch_packages(7 if user["isTeamUser"] else 1)
        match = next((n for n in (normalize_package(p) for p in pkgs)
                      if n and str(n["plan_id"]) == args.plan_id), None)
        if match is None:
            _emit({"error": True, "message": f"未知套餐 plan_id={args.plan_id}"})
            return 1
        if args.method not in match.get("available_methods", []):
            _emit({"error": True,
                   "message": f"套餐 {args.plan_id} 不支持 {args.method}，仅支持 {match['available_methods']}"})
            return 1
        try:
            output_dir = session_dir()
        except (OSError, ValueError, RuntimeError):
            _emit({"error": True, "message": "二维码目录不可写或会话路径无效，未下单"})
            return 1
        order = create_order(args.plan_id, args.method, user)
    except (RuntimeError, ValueError) as e:
        _emit({"error": True, "message": str(e)})
        return 1
    try:
        qr_content = order.get("qr_content")
        if not isinstance(qr_content, str) or not qr_content or (_api_key() and _api_key() in qr_content):
            raise ValueError("缺少二维码内容")
        qr = render_qr(qr_content, output_dir)
    except Exception:
        qr = {"error": "订单已创建，二维码生成失败，请使用支付链接或按订单号查询，勿重复下单"}
    order["png_path"] = qr.get("png_path")
    order["ascii_qr"] = qr.get("ascii_qr")
    if qr.get("error"):
        order["qr_render_error"] = qr["error"]
    _emit(order)
    return 0


def _cmd_query(args) -> int:
    try:
        _emit(query_order(args.order_id))
        return 0
    except RuntimeError as e:
        _emit({"error": True, "message": str(e)})
        return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="onboarding", description="LinkFox 账号与环境引导 CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("send-code", help="发送短信验证码")
    p.add_argument("phone", help="11 位国内手机号")
    p.set_defaults(func=_cmd_send_code)

    p = sub.add_parser("login", help="验证码登录并获取 API key")
    p.add_argument("phone")
    p.add_argument("code", help="短信验证码")
    p.add_argument("--channel", default="skill",
                   help="渠道，默认 skill")
    p.set_defaults(func=_cmd_login)

    sub.add_parser("list-plans", help="列出可购买套餐").set_defaults(func=_cmd_list_plans)

    p = sub.add_parser("order", help="下单并渲染支付二维码")
    p.add_argument("plan_id")
    p.add_argument("method", choices=["wechat", "alipay"])
    p.set_defaults(func=_cmd_order)

    p = sub.add_parser("query", help="查询订单支付状态")
    p.add_argument("order_id")
    p.set_defaults(func=_cmd_query)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
