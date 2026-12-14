#!/usr/bin/env python3
"""查询 eBay 站内信会话列表（GET commerce/message/v1/conversation）。"""

from __future__ import annotations

import call_api as api
from _ebay_care_common import fail_usage, run_care_proxy
from _ebay_proxy_base import safe_query_dict, validate_int_range


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    merged = dict(params)
    try:
        q = safe_query_dict(merged)
        conv_type = str(params.get("conversationType") or "FROM_MEMBERS").strip()
        q.setdefault("conversation_type", [conv_type])
        for src, dst in (
            ("conversationStatus", "conversation_status"),
            ("referenceId", "reference_id"),
            ("referenceType", "reference_type"),
        ):
            if src in params and params[src] is not None and str(params[src]).strip():
                q[dst] = [str(params[src]).strip()]
        if params.get("limit") is not None and str(params["limit"]).strip():
            q["limit"] = [str(validate_int_range(params["limit"], "limit", min_val=1, max_val=200))]
        if params.get("offset") is not None and str(params["offset"]).strip():
            q["offset"] = [str(validate_int_range(params["offset"], "offset", min_val=0, max_val=1000000))]
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged["query"] = q
    return run_care_proxy("getConversations", "GET", "commerce/message/v1/conversation", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
