#!/usr/bin/env python3
"""Download media URLs from a successful AIGC taskQuery response."""

from __future__ import annotations

import argparse
import json
import re
import sys
from http.client import HTTPException
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, build_opener


class MediaRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlparse(newurl).scheme not in {"http", "https"}:
            raise ValueError("unsupported media redirect")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


MEDIA_OPENER = build_opener(MediaRedirectHandler())


def validate_query(payload: object) -> tuple[dict, list]:
    if isinstance(payload, list):
        return {}, payload
    if not isinstance(payload, dict) or payload.get("status") != "SUCCESS":
        raise ValueError("expected a successful taskQuery business object or a URL array")
    if payload.get("error") or payload.get("success") is False:
        raise ValueError("taskQuery response contains a business error")
    for field in ("errcode", "errorCode", "code"):
        value = payload.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            continue
        code = str(value).strip()
        if not re.fullmatch(r"2[0-9]{2}", code) and (field != "code" or code != "0"):
            raise ValueError(f"taskQuery response contains a business error in {field}")
    items = payload.get("resultList")
    if not isinstance(items, list):
        raise ValueError("expected a resultList array")
    metadata = {key: payload[key] for key in ("taskId", "status", "costToken", "costCredit") if key in payload}
    return metadata, items


def download(url: str, out_dir: Path, index: int) -> Path:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("expected an HTTP(S) media URL")
    basename = parsed.path.rsplit("/", 1)[-1]
    name = re.sub(r"[^A-Za-z0-9._-]", "_", basename).strip(" .") or f"result-{index:02d}"
    temporary = None
    try:
        with MEDIA_OPENER.open(url, timeout=300) as response:
            content_type = response.headers.get_content_type()
            if content_type in {"text/html", "application/json", "application/xml", "text/xml"}:
                raise ValueError(f"expected media but received {content_type}")
            with NamedTemporaryFile(dir=out_dir, prefix=".linkfox-", suffix=".part", delete=False) as output:
                temporary = Path(output.name)
                written = 0
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
                    written += len(chunk)
                size = response.headers.get("Content-Length")
                if not written or (size is not None and int(size) != written):
                    raise ValueError("empty or incomplete media response")

        original = out_dir / name
        target = original
        number = index
        while True:
            try:
                target.touch(exist_ok=False)
            except FileExistsError:
                target = out_dir / f"{original.stem}-{number:02d}{original.suffix}"
                number += 1
                continue
            try:
                return temporary.replace(target)
            except OSError:
                target.unlink(missing_ok=True)
                raise
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def download_items(items: list, out_dir: Path) -> tuple[list[str], list[dict]]:
    paths, records = [], []
    for index, item in enumerate(items, 1):
        record = {"index": index}
        if isinstance(item, dict):
            record.update({key: item[key] for key in ("id", "type", "status", "errorCode", "errorMsg") if key in item})
            url = item.get("url")
        else:
            url = item
        try:
            if not isinstance(url, str) or not url.strip():
                raise ValueError("missing media URL")
            if record.get("status") == "FAILED":
                raise ValueError("result item failed")
            path = str(download(url, out_dir, index))
        except HTTPError as error:
            record["downloadError"] = f"HTTP {error.code}"
        except ValueError as error:
            record["downloadError"] = str(error)
        except (OSError, HTTPException) as error:
            record["downloadError"] = type(error).__name__
        else:
            record["localPath"] = path
            paths.append(path)
        records.append(record)
        if "downloadError" in record:
            print(f"result {index}: {record['downloadError']}", file=sys.stderr)
    return paths, records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response_file", help="JSON file containing resultList or a URL array")
    parser.add_argument("--out-dir", required=True, help="directory for downloaded media")
    parser.add_argument("--manifest", type=Path, help="optional JSON delivery manifest")
    args = parser.parse_args()

    try:
        payload = json.loads(Path(args.response_file).read_text(encoding="utf-8-sig"))
        metadata, items = validate_query(payload)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    if not items:
        parser.exit(1, "no media results found\n")

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    paths, records = download_items(items, out_dir)
    print(json.dumps(paths, ensure_ascii=False))
    if args.manifest:
        manifest = {**metadata, "items": records, "mediaPaths": paths}
        try:
            with args.manifest.open("x", encoding="utf-8") as output:
                json.dump(manifest, output, ensure_ascii=False, indent=2)
                output.write("\n")
        except OSError as error:
            parser.exit(1, f"could not write manifest: {error}\n")
    return 0 if len(paths) == len(records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
