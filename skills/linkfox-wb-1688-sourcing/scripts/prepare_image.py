#!/usr/bin/env python3
"""Prepare 1688 image-search material locally without uploading or calling the gateway."""

import argparse
import base64
import binascii
import io
import json
from pathlib import Path
import sys


class ImagePreparationError(ValueError):
    pass


def detect_image_format(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def _convert_to_jpeg(data: bytes, image_format: str) -> bytes:
    try:
        from PIL import Image, ImageOps, UnidentifiedImageError, features
    except ImportError as exc:
        raise ImagePreparationError(
            "转换 WebP 需要 Pillow；请按图片与环境准备指引初始化 Pillow>=10.4,<13"
        ) from exc

    if image_format == "webp" and not features.check("webp"):
        raise ImagePreparationError("已安装的 Pillow 不支持 WebP")

    try:
        with Image.open(io.BytesIO(data)) as opened:
            opened.seek(0)
            image = ImageOps.exif_transpose(opened)
            image.load()
            has_alpha = image.mode in {"RGBA", "LA"} or "transparency" in image.info
            if has_alpha:
                rgba = image.convert("RGBA")
                rgb = Image.new("RGB", rgba.size, "white")
                rgb.paste(rgba, mask=rgba.getchannel("A"))
            else:
                rgb = image.convert("RGB")
            output = io.BytesIO()
            rgb.save(output, format="JPEG", quality=90)
            return output.getvalue()
    except (UnidentifiedImageError, OSError) as exc:
        raise ImagePreparationError(f"无法解码 {image_format.upper()} 图片") from exc



def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("input", nargs="?", type=Path)
    inputs.add_argument("--base64", action="store_true", help="read raw Base64 from standard input")
    parser.add_argument("--output", type=Path, help="destination for converted WebP")
    args = parser.parse_args()
    try:
        if args.base64:
            data = base64.b64decode(sys.stdin.buffer.read().strip(), validate=True)
        else:
            data = args.input.read_bytes()
        image_format = detect_image_format(data)
        if image_format is None:
            raise ImagePreparationError("仅支持 JPEG、PNG 和 WebP 图像")
        converted = image_format == "webp"
        if converted:
            data = _convert_to_jpeg(data, image_format)
            image_format = "jpeg"
        result = {"contentType": f"image/{image_format}", "fileExtension": image_format, "converted": converted}
        if args.base64:
            result["imageBase64"] = base64.b64encode(data).decode("ascii")
        elif converted:
            if args.output is None or args.output.suffix.lower() not in (".jpg", ".jpeg"):
                raise ImagePreparationError("转换 WebP 时请提供新的 .jpg 或 .jpeg 输出路径")
            with args.output.open("xb") as handle:
                handle.write(data)
            result["path"] = str(args.output)
        else:
            result["path"] = str(args.input)
    except (OSError, binascii.Error, ImagePreparationError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
