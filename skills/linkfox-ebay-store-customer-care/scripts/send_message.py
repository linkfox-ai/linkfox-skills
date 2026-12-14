#!/usr/bin/env python3
"""发送 eBay 站内信消息回复（POST commerce/message/v1/send_message）。"""

from __future__ import annotations

import call_api as api
from _ebay_care_common import fail_usage, run_care_proxy
from _ebay_proxy_base import require_json_object_body


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        require_json_object_body(params, "sendMessage 缺少必填参数 body（非空 JSON 对象，含 conversationId / messageText 等）")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    return run_care_proxy("sendMessage", "POST", "commerce/message/v1/send_message", params, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
