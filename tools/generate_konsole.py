#!/usr/bin/env python3
"""Generate Konsole color schemes from the Gruvbox palette.

The ANSI colors follow the canonical Gruvbox terminal palette
(morhetz/gruvbox-contrib xresources).  Dark and light schemes are generated
from the same palette constants as the Plasma color schemes.

Usage:
    python3 tools/generate_konsole.py
    python3 tools/generate_konsole.py --check
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import DARK, LIGHT, contrast_ratio, mix, rgb_to_hex  # noqa: E402

ANSI_KEYS = [f"Color{i}" for i in range(8)]

# Canonical Gruvbox terminal palette from morhetz/gruvbox-contrib.
ANSI_NORMAL = [
    (0x28, 0x28, 0x28),  # black / background
    (0xCC, 0x24, 0x1D),  # red
    (0x98, 0x97, 0x1A),  # green
    (0xD7, 0x99, 0x21),  # yellow
    (0x45, 0x85, 0x88),  # blue
    (0xB1, 0x62, 0x86),  # magenta
    (0x68, 0x9D, 0x6A),  # cyan
    (0xA8, 0x99, 0x84),  # white
]
ANSI_INTENSE_DARK = [
    (0x92, 0x83, 0x74),  # bright black
    (0xFB, 0x49, 0x34),
    (0xB8, 0xBB, 0x26),
    (0xFA, 0xBD, 0x2F),
    (0x83, 0xA5, 0x98),
    (0xD3, 0x86, 0x9B),
    (0x8E, 0xC0, 0x7C),
    (0xEB, 0xDB, 0xB2),
]
ANSI_INTENSE_LIGHT = [
    (0x92, 0x83, 0x74),
    (0x9D, 0x00, 0x06),
    (0x79, 0x74, 0x0E),
    (0xB5, 0x76, 0x14),
    (0x07, 0x66, 0x78),
    (0x8F, 0x3F, 0x71),
    (0x42, 0x7B, 0x58),
    (0x3C, 0x38, 0x36),
]


def faint(color: tuple[int, int, int], background: tuple[int, int, int]) -> tuple[int, int, int]:
    return mix(color, background, 0.35)


def scheme(
    description: str,
    background: tuple[int, int, int],
    background_faint: tuple[int, int, int],
    background_intense: tuple[int, int, int],
    foreground: tuple[int, int, int],
    foreground_faint: tuple[int, int, int],
    foreground_intense: tuple[int, int, int],
    normal: list[tuple[int, int, int]],
    intense: list[tuple[int, int, int]],
) -> str:
    lines: list[str] = []

    def section(name: str, color: tuple[int, int, int]) -> None:
        lines.extend([f"[{name}]", f"Color={','.join(map(str, color))}", ""])

    section("Background", background)
    section("BackgroundFaint", background_faint)
    section("BackgroundIntense", background_intense)

    for index, color in enumerate(normal):
        section(f"Color{index}", color)
        if index == 0:
            section("Color0Faint", background_faint)
        else:
            section(f"Color{index}Faint", faint(color, background))
        section(f"Color{index}Intense", intense[index])

    section("Foreground", foreground)
    section("ForegroundFaint", foreground_faint)
    section("ForegroundIntense", foreground_intense)

    lines.extend(
        [
            "[General]",
            f"Description={description}",
            "Opacity=1",
            "Wallpaper=",
            "",
        ]
    )
    return "\n".join(lines)


def dark_scheme() -> str:
    p = DARK
    normal = [p["bg0"], *ANSI_NORMAL[1:7], p["fg4"]]
    return scheme(
        "Gruvbox Dark",
        p["bg0"],
        p["bg0_s"],
        p["bg0_h"],
        p["fg1"],
        p["fg4"],
        p["fg0"],
        normal,
        ANSI_INTENSE_DARK,
    )


def light_scheme() -> str:
    p = LIGHT
    normal = [p["bg0"], *ANSI_NORMAL[1:7], p["fg4"]]
    return scheme(
        "Gruvbox Light",
        p["bg0"],
        p["bg0_s"],
        p["bg0_h"],
        p["fg1"],
        p["fg3"],
        p["fg0"],
        normal,
        ANSI_INTENSE_LIGHT,
    )


def check(name: str, text: str) -> list[str]:
    problems: list[str] = []
    values: dict[str, tuple[int, int, int]] = {}
    section = ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
        elif line.startswith("Color="):
            values[section] = tuple(int(part) for part in line[6:].split(","))

    required = ["Background", "BackgroundFaint", "BackgroundIntense", "Foreground", "ForegroundFaint", "ForegroundIntense"]
    for role in ANSI_KEYS:
        required.extend([role, f"{role}Faint", f"{role}Intense"])
    missing = [role for role in required if role not in values]
    if missing:
        problems.append(f"{name}: missing sections: {', '.join(missing)}")
        return problems

    for role in ["Foreground", "ForegroundFaint", "ForegroundIntense"]:
        ratio = contrast_ratio(values[role], values["Background"])
        if ratio < 4.5:
            problems.append(
                f"{name}: {role} on {rgb_to_hex(values['Background'])} is {ratio:.2f}:1"
            )

    # ANSI colors are intentionally varied; only require enough contrast to
    # remain visible against the terminal background.  Color0 is normally the
    # background color itself.
    for role in ANSI_KEYS[1:]:
        ratio = contrast_ratio(values[role], values["Background"])
        if ratio < 2.0:
            problems.append(
                f"{name}: {role} on {rgb_to_hex(values['Background'])} is {ratio:.2f}:1"
            )
    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "konsole"
    out_dir.mkdir(parents=True, exist_ok=True)

    schemes = {
        "GruvboxDark": dark_scheme(),
        "GruvboxLight": light_scheme(),
    }
    problems: list[str] = []
    for name, text in schemes.items():
        (out_dir / f"{name}.colorscheme").write_text(text, encoding="utf-8")
        print(f"wrote konsole/{name}.colorscheme")
        problems += check(name, text)

    if "--check" in sys.argv:
        if problems:
            print("\nProblems:")
            for problem in problems:
                print("  " + problem)
            return 1
        print("\nKonsole schemes passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
