#!/usr/bin/env python3
"""EchoTik TikTok 商品搜索；使用公共调用器及单层 24 小时成功缓存。

用法：python echotik_list_product.py '<JSON 参数>' [--inline] [--no-cache]
完整响应始终落盘；不超过 8 KB 时全量输出，否则输出摘要。
"""

import json
import os
import sys
import tempfile
from pathlib import Path

import call_api as api

API_PATH = "/echotik/listProduct"
SLUG = "linkfox-echotik-list-product"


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

    # 目录策略由业务入口实现，请求前验证 cwd，避免公共调用器回退到家目录或临时目录。
    root = Path.cwd() / "linkfox"
    previous_root = api._SESSION_CACHE.get("_root")
    previous_output_path = api._resolve_output_path
    phase = "当前工作目录数据保存"
    try:
        cwd = Path.cwd().resolve()
        forbidden = Path("/tmp").resolve()
        if cwd == forbidden or forbidden in cwd.parents:
            raise OSError("原始响应禁止写入 /tmp，请切换到可写项目目录")
        root.mkdir(parents=True, exist_ok=True)
        api._SESSION_CACHE["_root"] = str(root)
        _, session = api._ensure_session(api.time.time())
        data_dir = Path(session) / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=data_dir):
            pass

        def unique_output_path(slug, _timestamp):
            """独占创建微秒文件名，防止同秒调用覆盖已保存的响应。"""
            ts = api.time.time()
            stamp = int(ts * 1_000_000)
            while True:
                output = data_dir / f"{slug}-{stamp}.json"
                try:
                    with output.open("x", encoding="utf-8"):
                        pass
                    break
                except FileExistsError:
                    stamp += 1
            api._update_meta(
                str(session),
                skill=SLUG,
                kind="data",
                file_rel=os.path.relpath(output, session),
                ts=ts,
            )
            return str(output)

        api._resolve_output_path = unique_output_path
        phase = "接口调用或响应处理"
        return api.run(API_PATH, SLUG, argv=argv)
    except OSError as exc:
        print(f"{phase}失败（{type(exc).__name__}）：{exc}", file=sys.stderr)
        return 1
    finally:
        api._resolve_output_path = previous_output_path
        if previous_root is None:
            api._SESSION_CACHE.pop("_root", None)
        else:
            api._SESSION_CACHE["_root"] = previous_root


if __name__ == "__main__":
    sys.exit(main())
