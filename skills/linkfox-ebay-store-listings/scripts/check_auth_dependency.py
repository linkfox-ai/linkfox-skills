#!/usr/bin/env python3
"""
Dependency Check — eBay Store Skills
====================================

本地检测当前运行环境是否已安装依赖技能 `linkfox-ebay-store-auth`。

用法:
    python check_auth_dependency.py
    python check_auth_dependency.py --json

退出码:
    0   -> 依赖已满足（找到 linkfox-ebay-store-auth/SKILL.md）
    42  -> DEPENDENCY_MISSING（未找到依赖，应先安装 linkfox-ebay-store-auth）
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

REQUIRED_SKILL = "linkfox-ebay-store-auth"
DEPENDENCY_EXIT_CODE = 42


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="backslashreplace")
            except Exception:
                pass


def _split_path_list(raw: str | None) -> list[Path]:
    if not raw or not raw.strip():
        return []
    return [Path(p.strip()).expanduser() for p in raw.split(os.pathsep) if p.strip()]


def candidate_skill_roots() -> list[Path]:
    roots: list[Path] = []
    for env_var in ("LINKFOX_SKILLS_DIR", "SKILLS_DIR", "OPENCLAW_SKILLS_DIR"):
        value = os.environ.get(env_var)
        if value:
            roots.extend(_split_path_list(value))
    roots.extend(_split_path_list(os.environ.get("HERMES_SKILLS_EXTERNAL_DIRS")))

    workspace = os.environ.get("OPENCLAW_WORKSPACE")
    if workspace:
        ws = Path(workspace).expanduser()
        roots.append(ws / "skills")
        roots.append(ws / ".agents" / "skills")

    try:
        cwd = Path.cwd()
        roots.append(cwd / "skills")
        roots.append(cwd / ".agents" / "skills")
    except OSError:
        pass

    here = Path(__file__).resolve()
    if len(here.parents) >= 3:
        roots.append(here.parents[2])

    home = Path.home()
    roots.extend([
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
        home / ".cursor" / "skills-cursor",
        home / ".linkfox" / "skills",
        home / ".agents" / "skills",
        home / ".openclaw" / "skills",
        home / ".hermes" / "skills",
    ])

    seen: set[Path] = set()
    unique: list[Path] = []
    for root in roots:
        try:
            key = root.resolve()
        except OSError:
            key = root
        if key not in seen:
            seen.add(key)
            unique.append(root)
    return unique


def _hermes_category_skill_md(hermes_root: Path, skill_name: str) -> Path | None:
    if not hermes_root.is_dir():
        return None
    for category_dir in sorted(hermes_root.iterdir()):
        if not category_dir.is_dir() or category_dir.name.startswith("."):
            continue
        candidate = category_dir / skill_name / "SKILL.md"
        if candidate.is_file():
            return candidate
    return None


def _hermes_plugin_skill_md(home: Path, skill_name: str) -> Path | None:
    plugins_root = home / ".hermes" / "plugins"
    if not plugins_root.is_dir():
        return None
    for plugin_dir in sorted(plugins_root.iterdir()):
        if not plugin_dir.is_dir():
            continue
        candidate = plugin_dir / "skills" / skill_name / "SKILL.md"
        if candidate.is_file():
            return candidate
    return None


def locate_dependency() -> Path | None:
    home = Path.home()
    for root in candidate_skill_roots():
        target = root / REQUIRED_SKILL / "SKILL.md"
        if target.is_file():
            return target
    found = _hermes_category_skill_md(home / ".hermes" / "skills", REQUIRED_SKILL)
    if found is not None:
        return found
    hermes_home = os.environ.get("HERMES_SKILLS_HOME")
    if hermes_home:
        found = _hermes_category_skill_md(Path(hermes_home).expanduser(), REQUIRED_SKILL)
        if found is not None:
            return found
    return _hermes_plugin_skill_md(home, REQUIRED_SKILL)


def searched_locations_for_report() -> list[str]:
    home = Path.home()
    raw = [str(p) for p in candidate_skill_roots()]
    raw.append(str(home / ".hermes" / "skills"))
    raw.append(str(home / ".hermes" / "plugins"))
    hermes_home = os.environ.get("HERMES_SKILLS_HOME")
    if hermes_home:
        raw.append(str(Path(hermes_home).expanduser()))
    seen: set[str] = set()
    unique: list[str] = []
    for item in raw:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def emit(as_json: bool, ok: bool, payload: dict) -> None:
    _configure_stdio()
    if ok:
        if as_json:
            out = dict(payload)
            out["status"] = "ok"
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print(f"DEPENDENCY_OK: {json.dumps(payload, ensure_ascii=False)}")
        return
    if as_json:
        out = dict(payload)
        out["status"] = "missing"
        print(json.dumps(out, ensure_ascii=False, indent=2))
    print(f"DEPENDENCY_MISSING: {json.dumps(payload, ensure_ascii=False)}", file=sys.stderr)


def ensure_auth_skill_available(owner_slug: str) -> None:
    """供业务脚本内部静默校验；依赖满足时不污染 stderr，缺失时以退出码 42 报错。"""
    found = locate_dependency()
    if found is not None:
        return
    emit(
        False,
        False,
        {
            "missingSkill": REQUIRED_SKILL,
            "reason": f"{owner_slug} 依赖已安装并完成授权的 `{REQUIRED_SKILL}`。",
            "searchedRoots": searched_locations_for_report(),
            "marketplaceUrl": "https://skill.linkfox.com/",
        },
    )
    raise SystemExit(DEPENDENCY_EXIT_CODE)


def main() -> None:
    _configure_stdio()
    parser = argparse.ArgumentParser(description="Check required dependency skill linkfox-ebay-store-auth.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON on stdout.")
    args = parser.parse_args()
    owner_slug = Path(__file__).resolve().parents[1].name
    found = locate_dependency()
    if found is not None:
        emit(args.json, True, {"skill": REQUIRED_SKILL, "skillMdPath": str(found)})
        sys.exit(0)
    emit(
        args.json,
        False,
        {
            "missingSkill": REQUIRED_SKILL,
            "reason": f"{owner_slug} 依赖 `{REQUIRED_SKILL}`，但在常见 skill 安装路径下未找到其 SKILL.md。",
            "searchedRoots": searched_locations_for_report(),
            "suggestedActions": [
                f"请先安装 `{REQUIRED_SKILL}` 后再执行本技能。",
                "不要在本技能内绕过依赖直接实现 OAuth 授权逻辑。",
            ],
            "marketplaceUrl": "https://skill.linkfox.com/",
        },
    )
    sys.exit(DEPENDENCY_EXIT_CODE)


if __name__ == "__main__":
    main()
