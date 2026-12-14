#!/usr/bin/env python3
"""Query the public LinkFox catalog for image and video models by business entry."""

from __future__ import annotations

import argparse
import json
import os
import sys
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.request import Request, urlopen


CONFIG_BASE_URL = "https://ai-api.linkfox.com"
DEFAULT_BIZ_TYPE = 201
IMAGE_BIZ_TYPES = {201, 71, 69, 61, 62}
VIDEO_BIZ_TYPES = {88, 30, 73, 89, 95, 96}
IMAGE_ENTRY_REF_LIMIT = 10
IMAGE_ALIASES = {
    "BANANA": "LF_BN_1",
    "BANANA_2": "LF_BN_2",
    "BANANA_PRO": "LF_BN_3",
    "GPT_2_IMAGE": "LF_GT_1",
    "AIDRAW_EDIT": "LF_AD_1",
    "WAN2_7": "LF_WN_1",
    "SEEDREAM5": "LF_SD_1",
    "GPT_2_5_IMAGE": "LF_GT_2",
    "GPT_2_5_F_IMAGE": "LF_GT_2_F",
    "SEEDREAM5_PRO": "LF_SD_2",
    "GEMINI_FLASH": "LF_BN_1",
    "GEMINI_31_FLASH_IMAGE": "LF_BN_2",
    "GEMINI_FLASH_PRO": "LF_BN_3",
    "GEMINI_NANO_BANANA_2_1": "BANANA_2_1",
    "GEMINI_31_FLASH_LITE": "BANANA_2_LITE",
}
VIDEO_CODES = {"SEED_V25": "doubao-seedance-2-5", "SEED": "doubao-seedance-2-0", "HAPPY_HORSE": "happyhorse-v2", "WAN3": "WAN3", "MODEL": "kling-v3-omni", "GEMINI_OMNI_FLASH_1_1": "gemini-omni-flash"}
GENERAL_VIDEO_ALIASES = {"MODEL": "KLING", "PRODUCT": "HAILUO", "HAILUO3": "MINIMAX_V2"}
IMAGE_CODES = {"QWEN_IMAGE_3_PRO": "QWEN_IMAGE_3_PRO"}
# Only documented per-entry limits. Unknown models have no inferred limit.
MULTI_LIMITS = {"BANANA": 3, "BANANA_2_LITE": 10, "BANANA_2": 10, "BANANA_PRO": 10, "WAN2_7": 9, "QWEN_IMAGE_3_PRO": 3, "SEEDREAM5_PRO": 10, "GPT_2_IMAGE": 6, "GPT_2_5_IMAGE": 10, "GPT_2_5_F_IMAGE": 10, "AIDRAW_EDIT": 4}
SUITE_LIMITS = {key: 5 for key in ("BANANA_2", "BANANA_2_LITE", "BANANA_PRO", "WAN2_7", "SEEDREAM5_PRO", "GPT_2_IMAGE", "GPT_2_5_IMAGE", "GPT_2_5_F_IMAGE")}
SUITE_LIMITS["AIDRAW_EDIT"] = 4
LIST_FIELDS = ("supportedRatios", "supportedResolutions", "supportedDurations", "supportedQualities")
CAPABILITY_FIELDS = LIST_FIELDS + (
    "supportVoice", "supportLastFrame", "supportCamera", "supportEcoMode",
    "supportPromptExpand", "defaultResolution", "extraConfig",
)


def require_string_list(value: object, field: str) -> None:
    if value is not None and (not isinstance(value, list) or not all(isinstance(item, str) for item in value)):
        raise ValueError(f"invalid catalog field: {field}")


def normalize_catalog(payload: object, biz_type: int = DEFAULT_BIZ_TYPE, allowed: list[str] | None = None) -> list[dict]:
    if not isinstance(payload, dict) or payload.get("error") or payload.get("code") not in (200, "200"):
        raise ValueError("model catalog returned an unsuccessful status")
    rows = payload.get("data")
    if not isinstance(rows, list):
        raise ValueError("model catalog data must be a list")

    models = {}
    allowed_values = None if allowed is None else {value.strip().casefold() for value in allowed}
    known_request_values = set(IMAGE_ALIASES.values())
    for row in rows:
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str) and row[k].strip() for k in ("code", "name")):
            raise ValueError("catalog model must have a code and name")
        for field in LIST_FIELDS:
            require_string_list(row.get(field), field)
        for field in ("isMaintenance", "supportVoice", "supportLastFrame"):
            if field in row and not isinstance(row[field], bool):
                raise ValueError(f"invalid catalog field: {field}")
        if "refImageCount" in row and (type(row["refImageCount"]) is not int or row["refImageCount"] < 0):
            raise ValueError("invalid catalog field: refImageCount")
        extra = row.get("extraConfig")
        if extra is not None:
            if not isinstance(extra, dict):
                raise ValueError("invalid catalog field: extraConfig")
            require_string_list(extra.get("supportModes"), "extraConfig.supportModes")

        code, name = row["code"].strip(), row["name"].strip()
        api_code = row.get("apiCode")
        if api_code is not None and (not isinstance(api_code, str) or not api_code.strip()):
            raise ValueError("invalid catalog field: apiCode")
        if row.get("isMaintenance") is True:
            continue
        if biz_type == DEFAULT_BIZ_TYPE:
            value = api_code or (code if code.upper() in IMAGE_ALIASES or code.startswith("LF_") else None)
            if not isinstance(value, str):
                continue
            value = value.strip()
            upper = value.upper()
            request_value = IMAGE_ALIASES.get(upper, upper if upper in known_request_values else value)
        elif biz_type == 88:
            request_value = GENERAL_VIDEO_ALIASES.get(code.upper(), code)
        else:
            mapping = IMAGE_CODES if biz_type in IMAGE_BIZ_TYPES else VIDEO_CODES
            request_value = api_code or mapping.get(code)
        aliases = [value for value in (code, name, api_code, request_value) if value]
        if allowed_values is not None and not allowed_values.intersection(value.casefold() for value in aliases):
            continue
        model = {field: row[field] for field in CAPABILITY_FIELDS if field in row}
        model.update(code=code, name=name, requestValue=request_value,
                     isDefault=bool(row.get("isDefault")), isMaintenance=False)
        if api_code:
            model["apiCode"] = api_code
        if "refImageCount" in row:
            count = row["refImageCount"]
            model["modelRefImageCount"] = count
            if biz_type == DEFAULT_BIZ_TYPE:
                limit = IMAGE_ENTRY_REF_LIMIT
            elif biz_type == 61:
                limit = 1
            elif biz_type == 62:
                limit = MULTI_LIMITS.get(request_value)
            elif biz_type in (69, 71):
                limit = SUITE_LIMITS.get(request_value)
            else:
                limit = count
            model["refImageCount"] = min(count, limit) if limit is not None else None
        key = request_value.casefold() if request_value else f"code:{code.casefold()}"
        if key not in models or code.upper() == request_value:
            models[key] = model
    return list(models.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--biz-type", type=int, choices=sorted(IMAGE_BIZ_TYPES | VIDEO_BIZ_TYPES), default=DEFAULT_BIZ_TYPE)
    parser.add_argument("--allowed-models", help="a JSON array of allowed model values or names")
    args = parser.parse_args()
    allowed = None
    if args.allowed_models is not None:
        try:
            allowed = json.loads(args.allowed_models)
        except json.JSONDecodeError as error:
            parser.error(f"invalid --allowed-models: {error}")
        if not isinstance(allowed, list) or not all(isinstance(item, str) and item.strip() for item in allowed):
            parser.error("--allowed-models must be a JSON array of nonempty strings")
    base_url = (os.environ.get("LINKFOX_AI_API_URL", "").strip() or CONFIG_BASE_URL).rstrip("/")
    path = "/image/model/config/list" if args.biz_type in IMAGE_BIZ_TYPES else "/image/video/model/config/list"
    try:
        request = Request(
            f"{base_url}{path}?bizType={args.biz_type}",
            method="GET",
            headers={
                "Referer": "https://wiki.linkfox.com/",
                "User-Agent": "LinkFox-Skill/2.0",
                "REQUEST_MODE": "skill",
            },
        )
        with urlopen(request, timeout=5) as response:
            models = normalize_catalog(json.load(response), args.biz_type, allowed)
    except HTTPError as error:
        print(f"model catalog query failed: HTTP {error.code}", file=sys.stderr)
        return 1
    except (OSError, HTTPException, ValueError) as error:
        print(f"model catalog query failed: {type(error).__name__}", file=sys.stderr)
        return 1

    print(json.dumps({"source": "remote", "bizType": args.biz_type, "models": models}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
