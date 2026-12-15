#!/usr/bin/env python3
"""上传本地图片，返回 24 小时有效的公开 URL。"""

import argparse
from http.client import HTTPException
import json
from pathlib import Path
import sys
from urllib.error import HTTPError
from urllib.request import Request

from _runtime import HEIC_ERROR, HEIC_EXTENSIONS, is_heic, parse_http_url, read_regular_file
from call_api import business_succeeded, call_api, configure_streams, get_api_key, open_request


API_PATH = "/oss/file/presignedPut"
CONTENT_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".gif": "image/gif",
}


def _matches_image_header(data, content_type):
    if content_type == "image/webp":
        return data.startswith(b"RIFF") and data[8:12] == b"WEBP"
    signatures = {
        "image/png": b"\x89PNG\r\n\x1a\n",
        "image/jpeg": b"\xff\xd8\xff",
        "image/gif": (b"GIF87a", b"GIF89a"),
    }
    return data.startswith(signatures[content_type])


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        self.exit(1, "参数错误：请提供一个本地图片路径。\n")


def _report_unknown(action):
    result = {"_http_status": None, "outcomeUnknown": True, "error": f"{action}结果未知，请勿自动重试。"}
    print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
    return 2


def main(argv=None):
    configure_streams()
    parser = _Parser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--no-cache", action="store_true", help="上传始终跳过缓存，可省略此选项。")
    path = parser.parse_args(argv).path
    extension = path.suffix.lower()
    if extension in HEIC_EXTENSIONS:
        print(HEIC_ERROR, file=sys.stderr)
        return 1
    content_type = CONTENT_TYPES.get(extension)
    if content_type is None:
        print("图片须为 JPG、JPEG、PNG、WebP 或 GIF。", file=sys.stderr)
        return 1
    try:
        data = read_regular_file(path, max_mib=20)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    except OSError:
        print("无法读取本地图片。", file=sys.stderr)
        return 1
    if is_heic(data[:64]):
        print(HEIC_ERROR, file=sys.stderr)
        return 1
    if not _matches_image_header(data, content_type):
        print("图片文件头与扩展名不匹配。", file=sys.stderr)
        return 1

    try:
        api_key = get_api_key()
    except ValueError as error:
        print(error, file=sys.stderr)
        return 1
    if not api_key:
        print("API Key 未配置，请参考 references/onboarding.md。", file=sys.stderr)
        return 1

    # 每次上传都申请新的预签名地址，直接使用无缓存的网关传输。
    status, payload = call_api(API_PATH, {"contentType": content_type, "fileExtension": extension[1:]}, api_key)
    if status is None:
        if payload is not None:
            print(payload["error"], file=sys.stderr)
            return 1
        return _report_unknown("预签名请求")
    if not 200 <= status < 300 or not business_succeeded(payload):
        message = payload.get("errmsg") if isinstance(payload, dict) else None
        third_party = isinstance(message, str) and message.startswith("第三方异常：")
        reference = "onboarding" if status in (401, 402) and not third_party else "api"
        print(f"获取预签名地址失败（HTTP {status}），请参考 references/{reference}.md。", file=sys.stderr)
        return 2

    url = payload.get("url")
    try:
        target = parse_http_url(url)
        request = Request(
            url,
            data=data,
            headers={"Content-Type": content_type, "x-oss-object-acl": "public-read"},
            method="PUT",
        )
    except ValueError:
        print("获取预签名地址失败，响应缺少有效 URL。", file=sys.stderr)
        return 2

    try:
        with open_request(request, timeout=120) as response:
            status = response.status
    except HTTPError as error:
        with error:
            status = error.code
    except (OSError, HTTPException):
        return _report_unknown("OSS 上传")
    except ValueError:
        print("OSS 上传请求地址或请求头无效。", file=sys.stderr)
        return 2

    if status not in (200, 201):
        print(f"OSS 上传失败（HTTP {status}）。", file=sys.stderr)
        return 2
    public_url = target._replace(query="", fragment="").geturl()
    print(json.dumps({"url": public_url}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
