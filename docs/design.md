# Design notes

This document describes the palette mapping and contrast decisions behind
the Plasma 6 Gruvbox schemes.

## Goals

The scheme set is designed to:

- use the official Gruvbox palette rather than approximate colors;
- provide every color set and role that Plasma 6 consumes;
- preserve a clear visual hierarchy between content, window chrome, and
  headers;
- keep text readable in active, inactive, and selected states;
- behave predictably with Plasma's automatic color effects.

## Background hierarchy

Plasma 6 applications commonly draw three stacked surfaces: the content
view, the window/menu surface, and the header/button surface. Using the same
background for all three makes titlebars disappear and flattens menus and
dialogs.

The schemes use adjacent Gruvbox background steps:

### Dark

| Role | Color | Palette name |
|---|---|---|
| View | `#282828` | `bg0` |
| Window | `#32302f` | `bg0_s` |
| Header / Button | `#3c3836` | `bg1` |
| Tooltip | `#504945` | `bg2` |
| Complementary | `#1d2021` | `bg0_h` |

### Light

| Role | Color | Palette name |
|---|---|---|
| View | `#fbf1c7` | `bg0` |
| Window | `#f2e5bc` | `bg0_s` |
| Header / Button | `#ebdbb2` | `bg1` |
| Tooltip | `#ebdbb2` | `bg1` |
| Complementary | `#282828` | dark `bg0` |

The soft and hard variants move the ramp toward softer or harder Gruvbox
background steps:

| Variant | View | Window | Header / Button |
|---|---|---|---|
| Dark Soft | `#32302f` | `#3c3836` | `#504945` |
| Dark Medium | `#282828` | `#32302f` | `#3c3836` |
| Dark Hard | `#1d2021` | `#282828` | `#3c3836` |
| Light Soft | `#f2e5bc` | `#ebdbb2` | `#d5c4a1` |
| Light Medium | `#fbf1c7` | `#f2e5bc` | `#ebdbb2` |
| Light Hard | `#f9f5d7` | `#fbf1c7` | `#ebdbb2` |

The light schemes use the dark Gruvbox palette for
`[Colors:Complementary]`. Complementary areas are expected to contrast with
the main theme, and the lock screen and logout screen look more natural in
the dark palette.

## Semantic colors

| Role | Dark | Light |
|---|---|---|
| Normal text | `#ebdbb2` (`fg1`) | `#3c3836` (`fg1`) |
| Inactive text | `#a89984` / `#bdae93` | `#665c54` |
| Active text | `#fe8019` (`orange`) | `#af3a03` (`orange`) |
| Link | `#83a598` (`blue`) | `#076678` (`blue`) |
| Visited | `#d3869b` (`purple`) | `#8f3f71` (`purple`) |
| Negative | `#fb4934` (`red`) | `#9d0006` (`red`) |
| Neutral | `#fabd2f` (`yellow`) | `#b57614` (`yellow`) |
| Positive | `#b8bb26` (`green`) | `#79740e` (`green`) |
| Focus | `#fe8019` | `#af3a03` |
| Hover | `#d79921` | `#d65d0e` |

Some roles are adjusted slightly per set to preserve 4.5:1 contrast against
that set's background. Adjustments change lightness only; hue and saturation
remain in the Gruvbox family.

## Selection colors

Selection is the most common contrast failure in Gruvbox ports. A saturated
mid-tone background paired with light text often falls below 3:1.

| Theme | Background | Foreground | Contrast |
|---|---|---|---|
| Dark | `#fe8019` | `#282828` | 5.84:1 |
| Light | `#af3a03` | `#fbf1c7` | 5.40:1 |

For dark schemes, bright orange requires dark text. The darker
`orange256` (`#d65d0e`) only reaches 3.81:1 with `#282828` and 2.82:1 with
`#fbf1c7`, so it is not used as a selection background.

For light schemes, burnt orange with cream text keeps selection distinct
without becoming a bright orange block. Using the bright `#fe8019` with
cream text would fall to 2.23:1.

### Low-key alternative

A more restrained selection can be produced by replacing the selection
background:

| Theme | Background | Foreground | Contrast |
|---|---|---|---|
| Dark | `#504945` (`bg2`) | `#fbf1c7` | 7.78:1 |
| Light | `#d5c4a1` (`bg2`) | `#282828` | 8.59:1 |

This also changes the effective accent color when the accent mode is
**From color scheme**. A separate custom accent can be configured if a
stronger accent is desired.

## State effects

The schemes keep Breeze's state-effect philosophy:

```ini
[ColorEffects:Inactive]
Enable=false
ChangeSelectionColor=true
```

Inactive windows are not globally dimmed or desaturated. Inactive
selections switch to the Window colors with a slight tint of the selection
color, which keeps focus state recognizable without altering the palette.

Disabled controls use the Breeze defaults:

```ini
[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2
```

## Titlebar behavior

`TitlebarIsAccentColored` is set to `false`. The header and titlebar keep the
Gruvbox background ramp, including in the default configuration.

Enabling the titlebar accent option in System Settings, or setting the key
to `true`, blends the accent color into active titlebars and uses a fainter
blend for inactive windows.

## Konsole palette

The Konsole schemes follow the canonical Gruvbox terminal palette from
`morhetz/gruvbox-contrib`. The normal ANSI colors use the muted 256-color
palette; the intense variants use the brighter 16-color palette.

| ANSI | Dark | Light |
|---|---|---|
| 0 black | `#282828` | `#fbf1c7` |
| 1 red | `#cc241d` | `#cc241d` |
| 2 green | `#98971a` | `#98971a` |
| 3 yellow | `#d79921` | `#d79921` |
| 4 blue | `#458588` | `#458588` |
| 5 magenta | `#b16286` | `#b16286` |
| 6 cyan | `#689d6a` | `#689d6a` |
| 7 white | `#a89984` | `#7c6f64` |
| 8 bright black | `#928374` | `#928374` |
| 9 bright red | `#fb4934` | `#9d0006` |
| 10 bright green | `#b8bb26` | `#79740e` |
| 11 bright yellow | `#fabd2f` | `#b57614` |
| 12 bright blue | `#83a598` | `#076678` |
| 13 bright magenta | `#d3869b` | `#8f3f71` |
| 14 bright cyan | `#8ec07c` | `#427b58` |
| 15 bright white | `#ebdbb2` | `#3c3836` |

`Foreground` is `#ebdbb2` on dark and `#3c3836` on light. Faint variants are
generated by blending the normal color toward the background; intense
foregrounds use the brighter or darker Gruvbox foreground for emphasis.

`Color0` is set to the terminal background, following the existing Gruvbox
Konsole port. The light scheme uses `#7c6f64` for `Color7`, matching the
Gruvbox light xresources palette rather than the lighter `#a89984` used in
some older ports.

## Contrast methodology

Contrast ratios are calculated with the WCAG relative luminance formula:

```
L = 0.2126 R + 0.7152 G + 0.0722 B
ratio = (Lmax + 0.05) / (Lmin + 0.05)
```

where RGB channels are linearized before applying the coefficients.

The generator checks every active text role against its set's
`BackgroundNormal`. The minimum ratios for the committed schemes are:

| Scheme family | Minimum |
|---|---|
| Dark | 4.51:1 |
| Light | 4.52:1 |

Inactive and disabled states are intentionally lower contrast and are not
part of this check.

## Customization

The schemes are generated by `tools/generate.py`. To change the palette or
role mapping:

1. Edit `DARK`, `LIGHT`, or the `dark_scheme()` / `light_scheme()` functions.
2. Run `python3 tools/generate.py`.
3. Run `python3 tools/check_scheme.py`.
4. Regenerate the preview with `python3 tools/render_preview.py`.

The generator applies a contrast correction that preserves hue while
adjusting lightness. This keeps semantic colors recognizable instead of
falling back to black or white.

## Limitations

- The Plasma schemes target Plasma 6 and KDE Frameworks 6.
- The Plasma schemes do not theme Plasma style SVGs, window decorations,
  icons, GTK, SDDM, or Flatpak applications.
- Konsole color schemes are provided, but Konsole profiles, fonts, and
  window settings are outside the scope of this project.
- Plasma 6.8 replaces inactive header values with Window colors in some
  paths. The dark Window background avoids a light flash, but custom
  inactive header values may not be preserved.
