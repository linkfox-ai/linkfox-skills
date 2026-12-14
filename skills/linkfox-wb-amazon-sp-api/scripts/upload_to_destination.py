#!/usr/bin/env python3
"""
Amazon Store — PUT or multipart POST to createUploadDestinationForResource URL
=================================================================

在调用 create_upload_destination_for_resource 之后，将文件上传到返回的 **url**，
并附带响应中的 **headers**（不经 developerProxy）。

Usage:
  python upload_to_destination.py '{
    "uploadUrl": "https://...",
    "headers": { "Content-Type": "image/jpeg", "Content-MD5": "..." },
    "filePath": "/path/to/image.jpg"
  }'

也可传 uploadDestination 对象（含 url、headers）：
  "uploadDestination": { "url": "...", "headers": { ... } }
"""

from __future__ import annotations

import json
import base64
import ipaddress
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
import mimetypes
import secrets
from urllib.parse import parse_qsl, urlsplit, urlunsplit
from urllib.request import Request, urlopen


def _validate_upload_url(value: str) -> str:
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("upload URL must be an absolute HTTPS URL without userinfo")
    hostname = parsed.hostname.lower().rstrip(".")
    if hostname == "localhost" or hostname.endswith(".localhost"):
        raise ValueError("upload URL must not target localhost")
    if hostname in ("linkfox.com", "linkfox.vip") or hostname.endswith((".linkfox.com", ".linkfox.vip")):
        raise ValueError("upload URL must not target the LinkFox tool gateway")
    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise ValueError("upload URL must not target a non-public IP address")
    return value

def load_cli_params() -> dict:
    try:
        raw = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.buffer.read().decode("utf-8-sig")
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        print(f"Invalid JSON: {exc}", file=sys.stderr)
        sys.exit(1)
    return value if isinstance(value, dict) else {}


def load_file_bytes(params: dict) -> bytes:
    if params.get("filePath"):
        path = Path(str(params["filePath"])).expanduser()
        if not path.is_file():
            print(f"filePath not found: {path}", file=sys.stderr)
            sys.exit(1)
        return path.read_bytes()
    if params.get("contentBase64"):
        try:
            return base64.b64decode(str(params["contentBase64"]), validate=True)
        except ValueError as exc:
            print(f"Invalid contentBase64: {exc}", file=sys.stderr)
            sys.exit(1)
    if isinstance(params.get("content"), str):
        return params["content"].encode("utf-8")
    return b""


def _resolve_upload_target(params: dict) -> tuple[str, dict]:
    dest = params.get("uploadDestination")
    if isinstance(dest, dict):
        url = dest.get("url") or params.get("uploadUrl")
        headers = dest.get("headers") or params.get("headers") or {}
    else:
        url = params.get("uploadUrl")
        headers = params.get("headers") or {}
    if not url:
        print("Missing uploadUrl or uploadDestination.url", file=sys.stderr)
        sys.exit(1)
    if not isinstance(headers, dict):
        print("headers must be a JSON object", file=sys.stderr)
        sys.exit(1)
    try:
        upload_url = _validate_upload_url(str(url).strip())
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    return upload_url, {str(k): str(v) for k, v in headers.items()}


def _build_upload_request(params: dict, upload_url: str, headers: dict, payload: bytes) -> Request:
    method = str(params.get("method", "PUT")).upper().strip()
    if method == "PUT":
        return Request(upload_url, data=payload, headers=headers, method=method)
    if method != "POST":
        raise ValueError("method must be PUT or POST")

    parsed = urlsplit(upload_url)
    fields = dict(parse_qsl(parsed.query, keep_blank_values=True))
    extra_fields = params.get("formFields", {})
    if not isinstance(extra_fields, dict):
        raise ValueError("formFields must be an object of strings")
    fields.update(extra_fields)
    for name, value in fields.items():
        if not isinstance(name, str) or not isinstance(value, str):
            raise ValueError("formFields names and values must be strings")
        if name.lower() == "file" or any(c in name for c in ('"', "\r", "\n", "\\")):
            raise ValueError("formFields must use safe names and must not contain file")

    file_name = str(params.get("fileName") or Path(params.get("filePath") or "upload.bin").name)
    for char in ('"', "\r", "\n", "\\"):
        file_name = file_name.replace(char, "_")
    file_type = str(params.get("contentType") or next(
        (v for k, v in headers.items() if k.lower() == "content-type"),
        mimetypes.guess_type(file_name)[0] or "application/octet-stream",
    ))
    if "\r" in file_type or "\n" in file_type:
        raise ValueError("contentType must not contain newlines")

    boundary = "LinkFoxUpload" + secrets.token_hex(16)
    parts = []
    for name, value in fields.items():
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode("utf-8")
        )
    parts.extend([
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{file_name}"\r\n'
        f"Content-Type: {file_type}\r\n\r\n".encode("utf-8"),
        payload,
        f"\r\n--{boundary}--\r\n".encode("ascii"),
    ])
    # POST 的 Content-Type 描述整个 multipart 请求；文件 MIME 类型写入文件 part。
    post_headers = {k: v for k, v in headers.items() if k.lower() not in ("content-type", "content-length")}
    post_headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
    post_url = urlunsplit((parsed.scheme, parsed.netloc, parsed.path, "", ""))
    return Request(post_url, data=b"".join(parts), headers=post_headers, method=method)


def main() -> None:
    params = load_cli_params()
    if not params:
        print(
            "Usage: upload_to_destination.py '<JSON>'\n"
            "Required: uploadUrl (or uploadDestination), headers, "
            "and filePath | content | contentBase64",
            file=sys.stderr,
        )
        sys.exit(1)

    upload_url, hdrs = _resolve_upload_target(params)
    payload = load_file_bytes(params)
    if not payload:
        print("Provide filePath, content, or contentBase64", file=sys.stderr)
        sys.exit(1)

    try:
        req = _build_upload_request(params, upload_url, hdrs, payload)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
    out: dict = {
        "bytesUploaded": len(payload),
        "method": req.get_method(),
    }
    try:
        with urlopen(req, timeout=300) as resp:
            out["httpStatus"] = resp.status
            out["success"] = 200 <= resp.status < 300
    except HTTPError as e:
        out["httpStatus"] = e.code
        out["success"] = False
        out["error"] = f"Upload destination returned HTTP {e.code}"
    except URLError as e:
        out["success"] = False
        out["error"] = "Connection to the upload destination failed"

    print(json.dumps(out, ensure_ascii=False))
    if not out.get("success"):
        sys.exit(1)


if __name__ == "__main__":
    main()
