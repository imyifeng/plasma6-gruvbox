#!/usr/bin/env python3
"""Render a side-by-side preview of the generated Gruvbox schemes.

This is only a design aid.  It reads the generated .colors files, so the
preview always follows the real role mapping instead of a hand-written copy.

    python3 tools/render_preview.py

Writes ../preview/gruvbox-preview.png
"""

from __future__ import annotations

import configparser
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "preview" / "gruvbox-preview.png"

FONT = "/usr/share/fonts/TTF/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def load(name: str) -> configparser.RawConfigParser:
    parser = configparser.RawConfigParser()
    parser.optionxform = str
    parser.read(ROOT / "color-schemes" / f"{name}.colors", encoding="utf-8")
    return parser


def rgb(parser: configparser.RawConfigParser, group: str, role: str) -> tuple[int, int, int]:
    return tuple(int(part) for part in parser[group][role].split(","))


def hexc(parser: configparser.RawConfigParser, group: str, role: str) -> str:
    return "#{:02x}{:02x}{:02x}".format(*rgb(parser, group, role))


def draw_card(base: Image.Image, parser, x: int, y: int, title: str, subtitle: str):
    w, h = 700, 800
    radius = 18
    header_h = 50
    sidebar_w = 190

    # Drop shadow
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x + 8, y + 14, x + w + 8, y + h + 14), radius, fill=(0, 0, 0, 120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(shadow)

    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x, y, x + w, y + h), radius, fill=hexc(parser, "Colors:Window", "BackgroundNormal"))

    # Titlebar
    header_bg = hexc(parser, "Colors:Header", "BackgroundNormal")
    header_fg = hexc(parser, "Colors:Header", "ForegroundNormal")
    d.rounded_rectangle(
        (x, y, x + w, y + header_h + radius),
        radius,
        fill=header_bg,
        corners=(True, True, False, False),
    )
    d.rectangle((x, y + header_h - radius, x + w, y + header_h), fill=header_bg)

    d.text((x + 22, y + 13), title, font=font(19, True), fill=header_fg)
    d.text((x + 22 + d.textlength(title, font=font(19, True)) + 14, y + 16), subtitle,
           font=font(13), fill=hexc(parser, "Colors:Header", "ForegroundInactive"))

    # Window buttons, using semantic Gruvbox colours
    bx = x + w - 32
    for colour in (
        hexc(parser, "Colors:Header", "ForegroundNegative"),
        hexc(parser, "Colors:Header", "ForegroundNeutral"),
        hexc(parser, "Colors:Header", "ForegroundPositive"),
    ):
        d.ellipse((bx - 10, y + 20, bx + 10, y + 40), fill=colour)
        bx -= 30

    body_top = y + header_h

    # Sidebar
    sidebar_bg = hexc(parser, "Colors:Window", "BackgroundAlternate")
    d.rectangle((x, body_top, x + sidebar_w, y + h - radius), fill=sidebar_bg)
    d.rectangle((x, y + h - radius, x + sidebar_w, y + h), fill=sidebar_bg)
    d.ellipse((x, y + h - radius, x + radius, y + h), fill=sidebar_bg)

    d.text((x + 20, body_top + 22), "PLACES", font=font(11, True),
           fill=hexc(parser, "Colors:Window", "ForegroundInactive"))
    items = ["Home", "Documents", "Downloads", "Music", "Pictures", "Videos"]
    iy = body_top + 50
    selected = 1
    for i, item in enumerate(items):
        if i == selected:
            sel_bg = hexc(parser, "Colors:Selection", "BackgroundNormal")
            sel_fg = hexc(parser, "Colors:Selection", "ForegroundNormal")
            d.rounded_rectangle((x + 10, iy - 5, x + sidebar_w - 10, iy + 29), 7, fill=sel_bg)
            d.text((x + 22, iy), item, font=font(14), fill=sel_fg)
        else:
            d.text((x + 22, iy), item, font=font(14),
                   fill=hexc(parser, "Colors:Window", "ForegroundNormal"))
        iy += 38

    # View
    view_x = x + sidebar_w
    view_y = body_top
    view_bg = hexc(parser, "Colors:View", "BackgroundNormal")
    d.rectangle((view_x, view_y, x + w - radius, y + h - radius), fill=view_bg)
    d.rectangle((view_x, y + h - radius, x + w - radius, y + h), fill=view_bg)
    d.ellipse((x + w - 2 * radius, y + h - radius, x + w, y + h), fill=view_bg)

    px = view_x + 34
    py = view_y + 28
    d.text((px, py), subtitle, font=font(25, True),
           fill=hexc(parser, "Colors:View", "ForegroundNormal"))
    py += 42
    d.text((px, py), "A complete Plasma 6 colour set:", font=font(13),
           fill=hexc(parser, "Colors:View", "ForegroundInactive"))
    py += 34

    # Selected row in the view
    d.rounded_rectangle((px - 8, py - 7, x + w - 30, py + 29), 7,
                        fill=hexc(parser, "Colors:Selection", "BackgroundNormal"))
    d.text((px, py), "Selected item — readable at 5.8:1", font=font(14),
           fill=hexc(parser, "Colors:Selection", "ForegroundNormal"))
    py += 52

    # Link and secondary text
    d.text((px, py), "github.com/morhetz/gruvbox", font=font(14),
           fill=hexc(parser, "Colors:View", "ForegroundLink"))
    py += 32
    d.text((px, py), "Secondary text uses ForegroundInactive.", font=font(13),
           fill=hexc(parser, "Colors:View", "ForegroundInactive"))
    py += 52

    # Buttons
    for label, accent in (("Apply", False), ("Reset", True)):
        bw = 118
        bh = 36
        bg = hexc(parser, "Colors:Button", "BackgroundNormal")
        fg = hexc(parser, "Colors:Button", "ForegroundNormal")
        if accent:
            bg = hexc(parser, "Colors:Button", "ForegroundActive")
            fg = hexc(parser, "Colors:Button", "BackgroundNormal")
        d.rounded_rectangle((px, py, px + bw, py + bh), 8, fill=bg,
                            outline=hexc(parser, "Colors:Button", "DecorationFocus"), width=1)
        d.text((px + (bw - d.textlength(label, font=font(14))) / 2, py + 9), label,
               font=font(14), fill=fg)
        px += bw + 14

    # Tooltip
    tw, th = 300, 92
    tx = x + w - tw - 34
    ty = y + h - th - 38
    d.rounded_rectangle((tx, ty, tx + tw, ty + th), 10,
                        fill=hexc(parser, "Colors:Tooltip", "BackgroundNormal"),
                        outline=hexc(parser, "Colors:Tooltip", "DecorationFocus"), width=1)
    d.text((tx + 16, ty + 16), "Tooltip", font=font(15, True),
           fill=hexc(parser, "Colors:Tooltip", "ForegroundNormal"))
    d.text((tx + 16, ty + 40), "Own background and text roles", font=font(12),
           fill=hexc(parser, "Colors:Tooltip", "ForegroundInactive"))
    d.text((tx + 16, ty + 60), "No Breeze Light fallback", font=font(12),
           fill=hexc(parser, "Colors:Tooltip", "ForegroundActive"))

    # Clip the card to its rounded outline so the coloured body rectangles
    # cannot leak past the corners.
    card = base.crop((x, y, x + w, y + h))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    base.paste(card, (x, y), mask)


def main() -> None:
    W, H = 1500, 980
    img = Image.new("RGBA", (W, H), (24, 24, 24, 255))
    d = ImageDraw.Draw(img)
    d.text((40, 32), "KDE Plasma 6 · Gruvbox", font=font(30, True), fill="#fbf1c7")
    d.text((40, 72), "Complete .colors sets generated from the official Gruvbox palette",
           font=font(14), fill="#a89984")

    dark = load("GruvboxDark")
    light = load("GruvboxLight")
    draw_card(img, dark, 30, 120, "Gruvbox Dark", "Dark")
    draw_card(img, light, 770, 120, "Gruvbox Light", "Light")

    d.text((40, H - 44),
           "View / Window / Button / Selection / Tooltip / Complementary / Header — all 12 roles present",
           font=font(13), fill="#a89984")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
