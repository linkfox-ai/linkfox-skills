#!/usr/bin/env python3
"""上传商品图片或视频文件至 eBay Commerce Media（POST /ebay/uploadMedia）。"""

from __future__ import annotations

import sys

import call_api as api
from _ebay_listings_common import fail_usage, run_listings_upload
from _ebay_proxy_base import encode_segment, print_subcommand_help, require_str

VALID_OPS = ("uploadImage", "uploadVideo")


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] in ("-h", "--help"):
        print_subcommand_help("upload_media.py", VALID_OPS)
        return 0
    if len(sys.argv) < 3:
        fail_usage(f"Usage: upload_media.py <operation> ('<JSON parameters>' | --params-file <file>) [--inline] [--no-cache]\nOperations: {', '.join(VALID_OPS)}")
    op = sys.argv[1].strip()
    if op not in VALID_OPS:
        fail_usage(f"不支持的上传操作: {op}（支持: {', '.join(VALID_OPS)}）")
    params, inline, _ = api.parse_cli_json(sys.argv[2:])

    if op == "uploadImage":
        merged = dict(params)
        merged.setdefault("uploadMode", "multipart")
        merged.setdefault("partName", "image")
        return run_listings_upload(op, "commerce/media/v1_beta/image/create_image_from_file", merged, inline=inline)

    try:
        video_id = encode_segment(require_str(params, "videoId", max_len=128), "videoId")
    except ValueError as exc:
        fail_usage(str(exc))
        return 2
    merged = dict(params)
    merged["uploadMode"] = "octet-stream"
    return run_listings_upload(op, f"commerce/media/v1_beta/video/{video_id}/upload", merged, inline=inline)


if __name__ == "__main__":
    raise SystemExit(main())
