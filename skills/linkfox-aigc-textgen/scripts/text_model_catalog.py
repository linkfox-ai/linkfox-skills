"""Read the public text model catalog without tool-gateway credentials."""

import json
import os
import re
from http.client import HTTPException
from urllib.request import Request, urlopen


MODEL_PATH = "/image/text/model/config/list"
MODEL_CODE = re.compile(r"[A-Za-z0-9_.-]{1,64}")


def load_models():
    base = (os.environ.get("LINKFOX_AI_API_URL", "").strip() or "https://ai-api.linkfox.com").rstrip("/")
    try:
        request = Request(base + MODEL_PATH, method="GET", headers={"Accept": "application/json"})
        with urlopen(request, timeout=5) as response:
            if not 200 <= response.status < 300:
                raise ValueError("模型目录 HTTP 状态异常")
            payload = json.load(response)
        if (not isinstance(payload, dict) or payload.get("code") not in (200, "200")
                or not isinstance(payload.get("data"), list)):
            raise ValueError("模型目录响应格式或业务状态异常")

        models = []
        seen = set()
        for row in payload["data"]:
            code = row.get("code") if isinstance(row, dict) else None
            if not isinstance(code, str) or not MODEL_CODE.fullmatch(code) or code in seen:
                raise ValueError("模型目录包含无效或重复的编码")
            levels = row.get("thinkingLevels")
            if not isinstance(levels, list) or any(not isinstance(level, str) or not level.strip() for level in levels):
                raise ValueError("模型目录思考档位格式异常")
            if any(type(row.get(flag)) is not bool
                   for flag in ("defaultModel", "systemPromptSupported", "imageSupported")):
                raise ValueError("模型目录能力开关格式异常")
            model = {key: row[key] for key in ("code", "defaultModel", "thinkingLevels",
                                                "systemPromptSupported", "imageSupported")}
            name = row.get("name")
            model["name"] = name if isinstance(name, str) and name.strip() else code
            for key in ("description", "defaultThinkingLevel", "inputPointsPerMillion", "outputPointsPerMillion"):
                if isinstance(row.get(key), str):
                    model[key] = row[key]
            models.append(model)
            seen.add(code)
        return models
    except (OSError, HTTPException, ValueError) as exc:
        raise RuntimeError("无法读取当前环境的文本模型目录，请核对 LINKFOX_AI_API_URL 或稍后重试") from exc
