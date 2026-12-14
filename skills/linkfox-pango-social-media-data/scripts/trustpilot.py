#!/usr/bin/env python3
"""Run one LinkFox public social media operation."""

from _social import run_platform


def main(argv=None):
    return run_platform("trustpilot", argv)


if __name__ == "__main__":
    raise SystemExit(main())
