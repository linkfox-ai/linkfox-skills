"""在当前 LinkFox 工作目录内准备输出路径和原子写入。"""

from datetime import datetime
import os
from pathlib import Path
import re
import secrets
import stat
import tempfile
import time
from urllib.parse import urlsplit


HEIC_ERROR = "不支持 HEIC/HEIF，请先转换为 JPEG、PNG 或 WebP。"
HEIC_EXTENSIONS = (".heic", ".heif")
HEIC_BRANDS = {b"heic", b"heix", b"hevc", b"hevx", b"heim", b"heis", b"hevm", b"hevs"}
_FORBIDDEN_ROOTS = (Path("/tmp"), Path("/private/tmp"))
_DEFAULT_SESSION = None


def is_heic(header):
    if header[4:8] != b"ftyp":
        return False
    brands = {header[8:12]}
    brands.update(header[i:i + 4] for i in range(16, len(header), 4))
    return not brands.isdisjoint(HEIC_BRANDS)


def parse_http_url(value):
    if not isinstance(value, str) or re.search(r"[\s\x00-\x1f\x7f\\]", value):
        raise ValueError("URL 格式无效。")
    url = urlsplit(value)
    if (
        url.scheme not in ("http", "https") or not url.hostname or url.username is not None
        or url.port == 0 or url.netloc.endswith(":")
    ):
        raise ValueError("URL 格式无效。")
    return url


def _open_regular_file(path, flags):
    return os.open(path, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))


def _check_file(info, size_limit, max_mib):
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("请选择普通文件，不能使用符号链接或特殊文件。")
    if info.st_size > size_limit:
        raise ValueError(f"文件大小不得超过 {max_mib} MiB。")


def read_regular_file(path, max_mib):
    path = Path(path)
    size_limit = max_mib * 1024 * 1024
    _check_file(path.lstat(), size_limit, max_mib)
    with open(path, "rb", opener=_open_regular_file) as file:
        _check_file(os.fstat(file.fileno()), size_limit, max_mib)
        data = file.read(size_limit + 1)
    if len(data) > size_limit:
        raise ValueError(f"文件大小不得超过 {max_mib} MiB。")
    return data


def directory_in_cwd(*parts):
    cwd = Path.cwd().resolve()
    if any(cwd == path or path in cwd.parents for path in _FORBIDDEN_ROOTS):
        raise OSError("禁止在 /tmp 落盘，请选择可写的工作目录")
    path = cwd
    for part in ("linkfox", *parts):
        path = path / part
        if path.is_symlink():
            raise OSError(f"输出目录不能是符号链接：{path}")
        path.mkdir(exist_ok=True)
    return path


def session_directory(*parts):
    global _DEFAULT_SESSION
    now = datetime.now()
    session = os.environ.get("SESSION_ID")
    if not session:
        if _DEFAULT_SESSION is None:
            _DEFAULT_SESSION = f"{now:%H%M%S}-{secrets.token_hex(3)}"
        session = _DEFAULT_SESSION
    if (
        session in (".", "..")
        or session != session.strip()
        or session.endswith(".")
        or re.search(r'[<>:"/\\|?*\x00-\x1f\x7f]', session)
        or re.fullmatch(r"(?i:CON|PRN|AUX|NUL|CLOCK\$|(?:COM|LPT)[1-9])", session.split(".", 1)[0])
    ):
        raise ValueError("SESSION_ID 必须是安全的单级目录名")
    directory = directory_in_cwd(f"{now:%Y-%m-%d}", session, *parts)
    with tempfile.TemporaryFile(dir=directory):
        pass
    return directory


def new_output_path(slug):
    directory = session_directory("data")
    return directory / f"{slug}-{time.time_ns()}-{secrets.token_hex(3)}.json"


def atomic_write(path, content):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False
        ) as file:
            temporary = Path(file.name)
            file.write(content)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
