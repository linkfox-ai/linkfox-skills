#!/usr/bin/env python3
"""Query supported regions for design compliance search (free).

Usage:
  python ec_dw_capability_metadata.py [--capability-code search_similar_design] [--inline]
"""

import argparse
import json
import re
import sys
import time

import call_api as _common

API_PATH = "/ecDw/capabilityMetadata"
SLUG = "linkfox-sif-compliance-detection"
DEFAULT_CAPABILITY_CODE = "search_similar_design"
CAPABILITY_CODE_PATTERN = re.compile(r"^[a-z][a-z0-9_]{1,63}$")
SMALL_THRESHOLD = 8_000


def _is_2xx(value) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return 200 <= value <= 299
    if isinstance(value, str) and value.strip().isdigit():
        return 200 <= int(value.strip()) <= 299
    return False


def _is_success(result) -> bool:
    if not isinstance(result, dict):
        return False
    if result.get("httpStatus") is not None and not _is_2xx(result["httpStatus"]):
        return False
    errcode = result.get("errcode")
    if errcode is not None and str(errcode).strip() and not _is_2xx(errcode):
        return False
    data = result.get("data")
    return isinstance(data, dict) and isinstance(data.get("regions"), list)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capability-code", default=DEFAULT_CAPABILITY_CODE)
    parser.add_argument("--inline", action="store_true")
    args = parser.parse_args(argv)
    code = args.capability_code.strip()
    if not CAPABILITY_CODE_PATTERN.fullmatch(code):
        print("Invalid parameters: capabilityCode must match ^[a-z][a-z0-9_]{1,63}$", file=sys.stderr)
        return 1
    try:
        _common.get_api_key()
    except SystemExit:
        return 1
    try:
        out_path = _common.resolve_data_path(SLUG, time.time())
        with open(out_path, "x", encoding="utf-8"):
            pass
    except (OSError, ValueError) as exc:
        print(f"Cannot prepare task output directory: {exc}", file=sys.stderr)
        return 1

    result = _common.call_api(API_PATH, {"capabilityCode": code})
    succeeded = _is_success(result)
    serialized = json.dumps(result, ensure_ascii=False, indent=2)
    try:
        with open(out_path, "w", encoding="utf-8") as handler:
            handler.write(serialized)
        print(f"Saved full response: {out_path} ({len(serialized.encode('utf-8'))} bytes)")
    except OSError as exc:
        print(f"Failed to save full response: {exc}", file=sys.stderr)
        return 1

    if args.inline or not succeeded or len(serialized.encode("utf-8")) <= SMALL_THRESHOLD:
        print(serialized)
    else:
        _common.summarize(result)

    if not succeeded:
        print("Capability metadata lookup failed. Check the saved response for details.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
