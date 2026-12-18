"""素材编排与媒体下载；LinkFox 接口调用和响应落盘由公共调用器承担。"""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

MEDIA_FIELDS = {"imageUrl", "lastFrameImageUrl", "modelImageUrl", "sceneImageUrl",
                "sourceVideoUrl", "refVideoUrl", "imageList", "refImageList", "video"}
MIME_EXT = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp",
            "video/mp4": ".mp4", "video/quicktime": ".mov", "video/webm": ".webm",
            "application/zip": ".zip"}
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".mp4", ".mov", ".webm", ".zip"}


def load_entry(path):
    spec = importlib.util.spec_from_file_location("material_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_output_directory():
    configured = (os.environ.get("ACPX_WORKSPACES") or "").split(os.pathsep)[0].strip()
    if configured and Path(configured).resolve() != Path.cwd().resolve():
        raise RuntimeError("Unset ACPX_WORKSPACES and run from a writable task directory")
    output = Path.cwd() / "linkfox"
    output.mkdir(exist_ok=True)
    probe = output / (".write-probe-" + str(time.time_ns()))
    try:
        probe.write_bytes(b"")
    finally:
        probe.unlink(missing_ok=True)


def invoke(path, params, no_cache=False):
    module = load_entry(path)
    argv = sys.argv
    capture = io.StringIO()
    try:
        sys.argv = [str(path), json.dumps(params, ensure_ascii=False)]
        if no_cache:
            sys.argv.append("--no-cache")
        with contextlib.redirect_stdout(capture):
            module.main()
    finally:
        sys.argv = argv
    match = re.search(r"^Saved full response: (.+?) \(\d+ bytes\)$", capture.getvalue(), re.M)
    if not match:
        raise RuntimeError("API entry did not save its response")
    artifact = Path(match.group(1))
    result = json.loads(artifact.read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        raise RuntimeError("API response is not a JSON object")
    return result, artifact


def api_error(result):
    def success_code(value):
        if value is None or isinstance(value, str) and not value.strip():
            return True
        if isinstance(value, str):
            value = value.strip()
            if len(value) != 3 or not value.isascii() or not value.isdigit():
                return False
            value = int(value)
        return type(value) in (int, float) and 200 <= value < 300 and value % 1 == 0

    status = result.get("transportHttpStatus", 200)  # 兼容没有 transport 字段的响应文件。
    return (bool(result.get("error")) or not success_code(result.get("errcode"))
            or status is None or not 200 <= status < 300
            or result.get("code") not in (None, 0, 200, "0", "200"))


def prepare_media(params, scripts):
    prepared = json.loads(json.dumps(params))
    uploaded = {}
    for key in MEDIA_FIELDS:
        value = prepared.get(key)
        if value is None or value == "" or value == []:
            continue
        sources = value if isinstance(value, list) else [value]
        urls = []
        for source in sources:
            if not isinstance(source, str) or not source.strip():
                raise RuntimeError("Media fields require nonempty file paths or source URLs")
            if source not in uploaded:
                payload = {"url" if source.startswith(("http://", "https://")) else "filePath": source}
                result, artifact = invoke(scripts / "upload_file.py", payload)
                if api_error(result) or not isinstance(result.get("viewUrl"), str) or not result["viewUrl"].startswith(("https://", "http://")):
                    print("Saved full response: " + str(artifact))
                    raise RuntimeError("Media upload failed; generation was not submitted. See references/onboarding.md for auth/billing errors")
                uploaded[source] = result["viewUrl"]
            urls.append(uploaded[source])
        prepared[key] = urls if isinstance(value, list) else urls[0]
    return prepared


def download_results(result, scripts, *, mark_requested=False):
    entry = scripts / "query_task.py"
    storage = load_entry(entry)
    slug = scripts.parent.name
    stamp = time.time()
    _, session = storage._ensure_session(stamp)
    session = Path(session)
    media = session / "media"
    media.mkdir(exist_ok=True)
    paths, items = [], []
    if result.get("status") == "SUCCESS":
        for index, item in enumerate(result.get("resultList") or [], 1):
            if not isinstance(item, dict):
                items.append({"id": None, "type": None,
                              "downloadError": "结果项不是对象；保留查询响应并核对，不重新生成"})
                continue
            record = {"id": item.get("id"), "type": item.get("type")}
            marked = item.get("containsSyntheticPerformer")
            if marked is False or item.get("syntheticPerformerError") or (mark_requested and marked is not True):
                reason = item.get("syntheticPerformerError") or ("写入失败" if marked is False else "未收到写入确认")
                print(f"第 {index} 张图片 AI 人物打标失败或未确认（{reason}），保留图片，不重新生成。", file=sys.stderr)
            for key in ("status", "errorCode", "errorMsg", "containsSyntheticPerformer", "syntheticPerformerError"):
                if key in item:
                    record[key] = item[key]
            items.append(record)
            url = item.get("url")
            if item.get("status") not in (None, 1):
                continue
            if not isinstance(url, str) or not url.strip():
                record["downloadError"] = "结果项缺少媒体 URL；保留查询响应并核对，不重新生成"
                continue
            temporary = media / (".download-" + str(time.time_ns()))
            try:
                if urlsplit(url).scheme not in {"http", "https"}:
                    raise ValueError("Unsupported result URL")
                with urlopen(Request(url, headers={"User-Agent": "LinkFox-Skill/2.0"}), timeout=150) as response:
                    if urlsplit(response.geturl()).scheme not in {"http", "https"}:
                        raise ValueError("Unsupported redirect")
                    ext = "." + str(item.get("format") or "").lower().lstrip(".")
                    if ext not in EXTENSIONS:
                        ext = Path(urlsplit(response.geturl()).path).suffix.lower()
                    if ext not in EXTENSIONS:
                        ext = MIME_EXT.get(response.headers.get_content_type(), ".bin")
                    with temporary.open("wb") as output:
                        while True:
                            chunk = response.read(65536)
                            if not chunk:
                                break
                            output.write(chunk)
                if temporary.stat().st_size == 0:
                    raise ValueError("Empty result file")
                final = media / (slug + "-" + str(time.time_ns()) + "-" + str(index) + ext)
                temporary.replace(final)
                paths.append(str(final.resolve()))
                record["localPath"] = paths[-1]
                storage._update_meta(str(session), skill=slug, kind="media",
                                     file_rel=str(final.relative_to(session)), ts=stamp)
            except Exception:
                temporary.unlink(missing_ok=True)
                record["downloadError"] = "Result download failed; retry download from the saved query response, not generation"
    manifest = {"taskId": result.get("taskId"), "status": result.get("status"),
                "costToken": result.get("costToken"), "costCredit": result.get("costCredit"),
                "items": items, "mediaPaths": paths}
    artifact = Path(storage.resolve_data_path(slug + "-assets", time.time()))
    artifact.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Saved media manifest: " + str(artifact))
    if paths:
        print("Saved full response: " + json.dumps(paths, ensure_ascii=False))
    return paths, manifest
