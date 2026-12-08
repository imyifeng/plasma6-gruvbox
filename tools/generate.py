#!/usr/bin/env python3
"""Generate Plasma 6 colour schemes from the official Gruvbox palette.

The generated files deliberately contain every colour set and every colour
role that Plasma 6's colour application code copies into kdeglobals:

    Colors:View, Window, Button, Selection, Tooltip, Complementary, Header

Missing groups or keys do not fall back to the rest of the scheme.  They fall
back to Breeze Light defaults (except Header, which falls back to Window),
which is why half-finished Plasma 5 schemes look broken on Plasma 6.

Usage:
    python3 tools/generate.py            # write ../color-schemes/*.colors
    python3 tools/generate.py --check    # also print contrast diagnostics
"""

from __future__ import annotations

import colorsys
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Official Gruvbox palette (morhetz/gruvbox)
# ---------------------------------------------------------------------------

DARK = {
    "bg0_h": (0x1D, 0x20, 0x21),
    "bg0": (0x28, 0x28, 0x28),
    "bg0_s": (0x32, 0x30, 0x2F),
    "bg1": (0x3C, 0x38, 0x36),
    "bg2": (0x50, 0x49, 0x45),
    "bg3": (0x66, 0x5C, 0x54),
    "bg4": (0x7C, 0x6F, 0x64),
    "fg0": (0xFB, 0xF1, 0xC7),
    "fg1": (0xEB, 0xDB, 0xB2),
    "fg2": (0xD5, 0xC4, 0xA1),
    "fg3": (0xBD, 0xAE, 0x93),
    "fg4": (0xA8, 0x99, 0x84),
    "gray": (0x92, 0x83, 0x74),
    "red": (0xFB, 0x49, 0x34),
    "green": (0xB8, 0xBB, 0x26),
    "yellow": (0xFA, 0xBD, 0x2F),
    "blue": (0x83, 0xA5, 0x98),
    "purple": (0xD3, 0x86, 0x9B),
    "aqua": (0x8E, 0xC0, 0x7C),
    "orange": (0xFE, 0x80, 0x19),
    # The 256-colour variants are useful when a softer accent is wanted.
    "red256": (0xCC, 0x24, 0x1D),
    "green256": (0x98, 0x97, 0x1A),
    "yellow256": (0xD7, 0x99, 0x21),
    "blue256": (0x45, 0x85, 0x88),
    "purple256": (0xB1, 0x62, 0x86),
    "aqua256": (0x68, 0x9D, 0x6A),
    "orange256": (0xD6, 0x5D, 0x0E),
}

LIGHT = {
    "bg0_h": (0xF9, 0xF5, 0xD7),
    "bg0": (0xFB, 0xF1, 0xC7),
    "bg0_s": (0xF2, 0xE5, 0xBC),
    "bg1": (0xEB, 0xDB, 0xB2),
    "bg2": (0xD5, 0xC4, 0xA1),
    "bg3": (0xBD, 0xAE, 0x93),
    "bg4": (0xA8, 0x99, 0x84),
    "fg0": (0x28, 0x28, 0x28),
    "fg1": (0x3C, 0x38, 0x36),
    "fg2": (0x50, 0x49, 0x45),
    "fg3": (0x66, 0x5C, 0x54),
    "fg4": (0x7C, 0x6F, 0x64),
    "gray": (0x92, 0x83, 0x74),
    "red": (0x9D, 0x00, 0x06),
    "green": (0x79, 0x74, 0x0E),
    "yellow": (0xB5, 0x76, 0x14),
    "blue": (0x07, 0x66, 0x78),
    "purple": (0x8F, 0x3F, 0x71),
    "aqua": (0x42, 0x7B, 0x58),
    "orange": (0xAF, 0x3A, 0x03),
    "red256": (0x9D, 0x00, 0x06),
    "green256": (0x79, 0x74, 0x0E),
    "yellow256": (0xB5, 0x76, 0x14),
    "blue256": (0x07, 0x66, 0x78),
    "purple256": (0x8F, 0x3F, 0x71),
    "aqua256": (0x42, 0x7B, 0x58),
    "orange256": (0xAF, 0x3A, 0x03),
}

SETS_ORDER = [
    "Colors:View",
    "Colors:Window",
    "Colors:Button",
    "Colors:Selection",
    "Colors:Tooltip",
    "Colors:Complementary",
    "Colors:Header",
]

ROLES = [
    "BackgroundNormal",
    "BackgroundAlternate",
    "ForegroundNormal",
    "ForegroundInactive",
    "ForegroundActive",
    "ForegroundLink",
    "ForegroundVisited",
    "ForegroundNegative",
    "ForegroundNeutral",
    "ForegroundPositive",
    "DecorationFocus",
    "DecorationHover",
]

TEXT_ROLES = [
    "ForegroundNormal",
    "ForegroundInactive",
    "ForegroundActive",
    "ForegroundLink",
    "ForegroundVisited",
    "ForegroundNegative",
    "ForegroundNeutral",
    "ForegroundPositive",
]


# ---------------------------------------------------------------------------
# Small colour helpers
# ---------------------------------------------------------------------------

def _linear(channel: int) -> float:
    c = channel / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luma(rgb: tuple[int, int, int]) -> float:
    r, g, b = (_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    la, lb = luma(a), luma(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def ensure_contrast(
    fg: tuple[int, int, int],
    bg: tuple[int, int, int],
    target: float = 4.5,
    *,
    keep_hue: bool = True,
) -> tuple[int, int, int]:
    """Lighten/darken fg until it reaches *target* against bg.

    Hue and saturation are preserved, so a Gruvbox red stays red instead of
    becoming white.  Returns the original colour when it already passes.
    """
    if contrast_ratio(fg, bg) >= target:
        return fg

    r, g, b = (c / 255.0 for c in fg)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    # A mid-luminance background such as Gruvbox orange can have more room
    # below it than above it.  Pick the direction that can actually reach the
    # target instead of assuming "dark background -> lighten".
    black_room = contrast_ratio((0, 0, 0), bg)
    white_room = contrast_ratio((255, 255, 255), bg)
    direction = -1.0 if black_room >= white_room else 1.0

    best = fg
    for step in range(1, 101):
        new_l = l + direction * (step / 100.0)
        if new_l < 0.0:
            new_l = 0.0
        if new_l > 1.0:
            new_l = 1.0
        cand = tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, new_l, s))
        best = cand
        if contrast_ratio(cand, bg) >= target:
            return cand
        if new_l in (0.0, 1.0):
            break
    return best


def mix(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(x * (1 - t) + y * t) for x, y in zip(a, b))


# ---------------------------------------------------------------------------
# Scheme construction
# ---------------------------------------------------------------------------

def make_set(
    bg: tuple[int, int, int],
    alt: tuple[int, int, int],
    fg: tuple[int, int, int],
    inactive: tuple[int, int, int],
    active: tuple[int, int, int],
    link: tuple[int, int, int],
    visited: tuple[int, int, int],
    negative: tuple[int, int, int],
    neutral: tuple[int, int, int],
    positive: tuple[int, int, int],
    focus: tuple[int, int, int],
    hover: tuple[int, int, int],
    *,
    adjust_text: bool = True,
) -> dict[str, tuple[int, int, int]]:
    vals = {
        "BackgroundNormal": bg,
        "BackgroundAlternate": alt,
        "ForegroundNormal": fg,
        "ForegroundInactive": inactive,
        "ForegroundActive": active,
        "ForegroundLink": link,
        "ForegroundVisited": visited,
        "ForegroundNegative": negative,
        "ForegroundNeutral": neutral,
        "ForegroundPositive": positive,
        "DecorationFocus": focus,
        "DecorationHover": hover,
    }
    if adjust_text:
        for role in TEXT_ROLES:
            if role == "ForegroundNormal":
                continue
            vals[role] = ensure_contrast(vals[role], bg)
    return vals


def dark_scheme(variant: str) -> dict[str, dict[str, tuple[int, int, int]]]:
    p = DARK
    view_bg = {"soft": p["bg0_s"], "medium": p["bg0"], "hard": p["bg0_h"]}[variant]
    window_bg = {"soft": p["bg1"], "medium": p["bg0_s"], "hard": p["bg0"]}[variant]
    header_bg = {"soft": p["bg2"], "medium": p["bg1"], "hard": p["bg1"]}[variant]
    button_bg = header_bg
    tooltip_bg = p["bg2"]

    fg = p["fg1"]
    inactive_view = p["fg4"]
    inactive_window = p["fg4"]
    inactive_button = p["fg3"]
    inactive_tooltip = p["fg2"]
    inactive_complementary = p["fg4"]

    active = p["orange"]
    link = p["blue"]
    visited = p["purple"]
    negative = p["red"]
    neutral = p["yellow"]
    positive = p["green"]
    focus = p["orange"]
    hover = p["yellow256"]

    # Bright orange + charcoal text is 5.8:1.  A darker orange would force
    # cream text down to ~2.8:1, which is what makes the existing themes hard
    # to read.
    sel_bg = p["orange"]
    sel_alt = p["orange"]
    sel_fg = p["bg0"]
    sel_inactive = ensure_contrast(mix(sel_fg, sel_bg, 0.35), sel_bg, 4.5)

    sel_link = ensure_contrast(LIGHT["blue"], sel_bg)
    sel_visited = ensure_contrast(LIGHT["purple"], sel_bg)
    sel_negative = ensure_contrast(LIGHT["red"], sel_bg)
    sel_neutral = ensure_contrast(LIGHT["yellow"], sel_bg)
    sel_positive = ensure_contrast(LIGHT["green"], sel_bg)
    sel_active = ensure_contrast(LIGHT["orange"], sel_bg)

    comp_bg = p["bg0_h"]
    comp_alt = p["bg0"]
    comp_fg = p["fg1"]

    return {
        "Colors:View": make_set(
            view_bg, p["bg1"], fg, inactive_view, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Window": make_set(
            window_bg, p["bg1"], fg, inactive_window, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Button": make_set(
            button_bg, p["bg2"], fg, inactive_button, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Header": make_set(
            header_bg, p["bg2"], p["fg0"], inactive_button, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Header][Inactive": make_set(
            window_bg, p["bg1"], p["fg1"], inactive_window, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Selection": make_set(
            sel_bg, sel_alt, sel_fg, sel_inactive, sel_active, sel_link, sel_visited,
            sel_negative, sel_neutral, sel_positive, sel_fg, sel_fg,
            adjust_text=False,
        ),
        "Colors:Tooltip": make_set(
            tooltip_bg, p["bg1"], p["fg1"], inactive_tooltip, p["yellow"], link,
            visited, negative, neutral, positive, focus, hover,
        ),
        "Colors:Complementary": make_set(
            comp_bg, comp_alt, comp_fg, inactive_complementary, active, link,
            visited, negative, neutral, positive, focus, hover,
        ),
    }


def light_scheme(variant: str) -> dict[str, dict[str, tuple[int, int, int]]]:
    p = LIGHT
    view_bg = {"soft": p["bg0_s"], "medium": p["bg0"], "hard": p["bg0_h"]}[variant]
    window_bg = {"soft": p["bg1"], "medium": p["bg0_s"], "hard": p["bg0"]}[variant]
    header_bg = {"soft": p["bg2"], "medium": p["bg1"], "hard": p["bg1"]}[variant]
    button_bg = header_bg
    tooltip_bg = header_bg

    fg = p["fg1"]
    inactive_view = p["fg3"]
    inactive_window = p["fg3"]
    inactive_button = p["fg3"]
    inactive_tooltip = p["fg3"]

    active = p["orange"]
    link = p["blue"]
    visited = p["purple"]
    negative = p["red"]
    neutral = p["yellow"]
    positive = p["green"]
    focus = p["orange"]
    hover = p["orange256"]

    # Burnt orange + cream is 5.4:1 and keeps the light scheme from glowing.
    sel_bg = p["orange"]
    sel_alt = p["orange"]
    sel_fg = p["bg0"]
    sel_inactive = ensure_contrast(mix(sel_fg, sel_bg, 0.3), sel_bg, 4.5)
    sel_link = ensure_contrast(DARK["blue"], sel_bg)
    sel_visited = ensure_contrast(DARK["purple"], sel_bg)
    sel_negative = ensure_contrast(DARK["red"], sel_bg)
    sel_neutral = ensure_contrast(DARK["yellow"], sel_bg)
    sel_positive = ensure_contrast(DARK["green"], sel_bg)
    sel_active = ensure_contrast(DARK["orange"], sel_bg)

    # Complementary is deliberately the dark Gruvbox palette in the light
    # theme: the lock screen, logout screen and fullscreen viewers expect a
    # contrasting area, not a second light theme.
    d = DARK
    comp_bg = d["bg0"]
    comp_alt = d["bg0_s"]

    return {
        "Colors:View": make_set(
            view_bg, p["bg0_s"], fg, inactive_view, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Window": make_set(
            window_bg, p["bg1"], fg, inactive_window, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Button": make_set(
            button_bg, p["bg2"], fg, inactive_button, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Header": make_set(
            header_bg, p["bg2"], p["fg0"], inactive_button, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Header][Inactive": make_set(
            window_bg, p["bg1"], p["fg1"], inactive_window, active, link, visited,
            negative, neutral, positive, focus, hover,
        ),
        "Colors:Selection": make_set(
            sel_bg, sel_alt, sel_fg, sel_inactive, sel_active, sel_link, sel_visited,
            sel_negative, sel_neutral, sel_positive, sel_fg, sel_fg,
            adjust_text=False,
        ),
        "Colors:Tooltip": make_set(
            tooltip_bg, p["bg2"], p["fg1"], inactive_tooltip, active, link,
            visited, negative, neutral, positive, focus, hover,
        ),
        "Colors:Complementary": make_set(
            comp_bg, comp_alt, d["fg1"], d["fg4"], d["orange"], d["blue"],
            d["purple"], d["red"], d["yellow"], d["green"], d["orange"],
            d["yellow256"],
        ),
    }


# ---------------------------------------------------------------------------
# Serialisation
# ---------------------------------------------------------------------------

VARIANT_NAMES = {
    ("dark", "soft"): ("GruvboxDarkSoft", "Gruvbox Dark Soft"),
    ("dark", "medium"): ("GruvboxDark", "Gruvbox Dark"),
    ("dark", "hard"): ("GruvboxDarkHard", "Gruvbox Dark Hard"),
    ("light", "soft"): ("GruvboxLightSoft", "Gruvbox Light Soft"),
    ("light", "medium"): ("GruvboxLight", "Gruvbox Light"),
    ("light", "hard"): ("GruvboxLightHard", "Gruvbox Light Hard"),
}


def render(scheme_id: str, name: str, sets: dict[str, dict[str, tuple[int, int, int]]]) -> str:
    lines: list[str] = [
        "# Generated by plasma6-gruvbox; colours from morhetz/gruvbox.",
        "# SPDX-License-Identifier: MIT",
        "",
        "[ColorEffects:Disabled]",
        "Color=56,56,56",
        "ColorAmount=0",
        "ColorEffect=0",
        "ContrastAmount=0.65",
        "ContrastEffect=1",
        "IntensityAmount=0.1",
        "IntensityEffect=2",
        "",
        "[ColorEffects:Inactive]",
        "ChangeSelectionColor=true",
        "Color=112,111,110",
        "ColorAmount=0.025",
        "ColorEffect=2",
        "ContrastAmount=0.1",
        "ContrastEffect=2",
        "Enable=false",
        "IntensityAmount=0",
        "IntensityEffect=0",
        "",
    ]

    # Keep the conventional order used by Breeze and the KCM.
    order = [
        "Colors:Button",
        "Colors:Complementary",
        "Colors:Header",
        "Colors:Header][Inactive",
        "Colors:Selection",
        "Colors:Tooltip",
        "Colors:View",
        "Colors:Window",
    ]
    for group in order:
        lines.append(f"[{group}]")
        for role in ROLES:
            rgb = sets[group][role]
            lines.append(f"{role}={rgb[0]},{rgb[1]},{rgb[2]}")
        lines.append("")

    lines += [
        "[General]",
        f"ColorScheme={scheme_id}",
        f"Name={name}",
        "TitlebarIsAccentColored=false",
        "shadeSortColumn=true",
        "",
        "[KDE]",
        "contrast=4",
        "",
        "[WM]",
        f"activeBackground={','.join(map(str, sets['Colors:Header']['BackgroundNormal']))}",
        f"activeBlend={','.join(map(str, sets['Colors:Header']['ForegroundNormal']))}",
        f"activeForeground={','.join(map(str, sets['Colors:Header']['ForegroundNormal']))}",
        f"inactiveBackground={','.join(map(str, sets['Colors:Header][Inactive']['BackgroundNormal']))}",
        f"inactiveBlend={','.join(map(str, sets['Colors:Header][Inactive']['ForegroundInactive']))}",
        f"inactiveForeground={','.join(map(str, sets['Colors:Header][Inactive']['ForegroundInactive']))}",
        "",
    ]
    return "\n".join(lines)


def check(scheme_id: str, sets: dict[str, dict[str, tuple[int, int, int]]]) -> list[str]:
    problems: list[str] = []
    for group, values in sets.items():
        bg = values["BackgroundNormal"]
        for role in TEXT_ROLES:
            ratio = contrast_ratio(values[role], bg)
            if ratio < 4.5:
                problems.append(
                    f"{scheme_id} {group} {role} on {rgb_to_hex(bg)} = {ratio:.2f}:1"
                )
    return problems


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "color-schemes"
    out_dir.mkdir(parents=True, exist_ok=True)

    do_check = "--check" in sys.argv
    all_problems: list[str] = []

    for (mode, variant), (scheme_id, name) in VARIANT_NAMES.items():
        sets = dark_scheme(variant) if mode == "dark" else light_scheme(variant)
        all_problems += check(scheme_id, sets)
        path = out_dir / f"{scheme_id}.colors"
        path.write_text(render(scheme_id, name, sets), encoding="utf-8")
        print(f"wrote {path.relative_to(root)}")

    if do_check:
        if all_problems:
            print("\nContrast problems:")
            for problem in all_problems:
                print("  " + problem)
            return 1
        print("\nAll text roles pass 4.5:1 against their own background.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
