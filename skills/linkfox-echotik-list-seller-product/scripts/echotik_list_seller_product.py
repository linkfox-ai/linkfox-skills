#!/usr/bin/env python3
"""EchoTik TikTok 店铺商品列表；完整响应保存到当前目录，使用单层成功缓存。

用法：python echotik_list_seller_product.py '<JSON 参数>' [--inline] [--no-cache]
传输、24 小时缓存、会话元数据及大小响应输出均复用公共调用器。
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import call_api


API_PATH = "/echotik/listSellerProduct"
SLUG = "linkfox-echotik-list-seller-product"


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError, OSError):
        pass

    argv = list(sys.argv[1:] if argv is None else argv)
    positional = [a for a in argv if a not in ("--inline", "--no-cache")]
    if not positional:
        print(
            f"用法：{os.path.basename(sys.argv[0])} '<JSON 参数>' [--inline] [--no-cache]",
            file=sys.stderr,
        )
        return 1
    try:
        params = json.loads(positional[0])
    except json.JSONDecodeError as exc:
        print(f"参数 JSON 格式错误：{exc}", file=sys.stderr)
        return 1
    if not isinstance(params, dict):
        print("JSON 参数必须为对象", file=sys.stderr)
        return 1

    root = Path.cwd() / "linkfox"
    previous_root = call_api._SESSION_CACHE.get("_root")
    previous_output_path = call_api._resolve_output_path
    phase = "当前工作目录数据保存"
    try:
        cwd = Path.cwd().resolve()
        forbidden = Path("/tmp").resolve()
        if cwd == forbidden or forbidden in cwd.parents:
            raise OSError("禁止将本技能数据写入 /tmp，请切换到可写的项目目录")
        root.mkdir(parents=True, exist_ok=True)
        call_api._SESSION_CACHE["_root"] = str(root)
        _, session = call_api._ensure_session(call_api.time.time())
        data_dir = Path(session) / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=data_dir):
            pass

        def unique_output_path(slug, _timestamp):
            """独占创建微秒文件名，防止同秒调用覆盖已保存的响应。"""
            ts = call_api.time.time()
            stamp = int(ts * 1_000_000)
            while True:
                output = data_dir / f"{slug}-{stamp}.json"
                try:
                    with output.open("x", encoding="utf-8"):
                        pass
                    break
                except FileExistsError:
                    stamp += 1
            call_api._update_meta(
                str(session),
                skill=SLUG,
                kind="data",
                file_rel=os.path.relpath(output, session),
                ts=ts,
            )
            return str(output)

        call_api._resolve_output_path = unique_output_path
        phase = "接口调用或响应处理"
        return call_api.run(API_PATH, SLUG, argv=argv)
    except OSError as exc:
        print(f"{phase}失败（{type(exc).__name__}）：{exc}", file=sys.stderr)
        return 1
    finally:
        call_api._resolve_output_path = previous_output_path
        if previous_root is None:
            call_api._SESSION_CACHE.pop("_root", None)
        else:
            call_api._SESSION_CACHE["_root"] = previous_root


if __name__ == "__main__":
    sys.exit(main())
