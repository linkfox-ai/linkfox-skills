#!/usr/bin/env python3
"""上传付款纠纷举证文件（POST /ebay/uploadMedia）。"""

from __future__ import annotations

import call_api as api
from _ebay_care_common import fail_usage, run_care_upload
from _ebay_proxy_base import encode_segment, require_str


def main() -> int:
    params, inline, _ = api.parse_cli_json()
    try:
        dispute_id = encode_segment(require_str(params, "paymentDisputeId", max_len=128), "paymentDisputeId")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged = dict(params)
    merged.setdefault("uploadMode", "octet-stream")
    return run_care_upload(
        "uploadDisputeEvidence",
        f"sell/fulfillment/v1/payment_dispute/{dispute_id}/upload_evidence_file",
        merged,
        inline=inline,
    )


if __name__ == "__main__":
    raise SystemExit(main())
