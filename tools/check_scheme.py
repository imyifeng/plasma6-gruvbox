#!/usr/bin/env python3
"""Validate Plasma 6 .colors files without applying them.

Checks:
  * every colour set Plasma 6 understands is present
  * every role used by Plasma 6 is present in every set
  * [General] ColorScheme matches the file name
  * [Colors:Header] has an [Inactive] sub-group
  * text roles reach WCAG AA 4.5:1 against their own background

Usage:
    python3 tools/check_scheme.py [file.colors ...]

With no arguments, checks every .colors file in ../color-schemes.
"""

from __future__ import annotations

import configparser
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import ROLES, SETS_ORDER, TEXT_ROLES, contrast_ratio, rgb_to_hex  # noqa: E402


def parse_colour(value: str):
    parts = tuple(int(part.strip()) for part in value.split(","))
    if len(parts) != 3 or any(part < 0 or part > 255 for part in parts):
        raise ValueError(f"not an RGB triple: {value!r}")
    return parts


def check_file(path: Path) -> list[str]:
    problems: list[str] = []
    parser = configparser.RawConfigParser()
    parser.optionxform = str
    parser.read(path, encoding="utf-8")

    general = parser["General"] if parser.has_section("General") else {}
    expected_id = path.stem
    actual_id = general.get("ColorScheme", "")
    if actual_id != expected_id:
        problems.append(
            f"[General] ColorScheme={actual_id!r} does not match file name {expected_id!r}"
        )

    if not parser.has_section("Colors:Header][Inactive"):
        problems.append("[Colors:Header] has no [Inactive] sub-group")

    for group in SETS_ORDER:
        if not parser.has_section(group):
            problems.append(f"missing colour set [{group}]")
            continue
        section = parser[group]
        missing = [role for role in ROLES if role not in section]
        if missing:
            problems.append(f"[{group}] missing: {', '.join(missing)}")
            continue
        background = parse_colour(section["BackgroundNormal"])
        for role in TEXT_ROLES:
            ratio = contrast_ratio(parse_colour(section[role]), background)
            if ratio < 4.5:
                problems.append(
                    f"[{group}] {role} on {rgb_to_hex(background)} is {ratio:.2f}:1"
                )

    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    if len(sys.argv) > 1:
        files = [Path(arg) for arg in sys.argv[1:]]
    else:
        files = sorted((root / "color-schemes").glob("*.colors"))

    failed = 0
    for path in files:
        problems = check_file(path)
        if problems:
            failed += 1
            print(f"FAIL {path.name}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"ok   {path.name}")

    if failed:
        print(f"\n{failed}/{len(files)} file(s) failed.")
        return 1
    print(f"\n{len(files)} file(s) passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
