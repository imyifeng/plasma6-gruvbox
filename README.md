# Plasma 6 Gruvbox

[English](README.md) | [简体中文](README.zh-CN.md)

Complete [Gruvbox](https://github.com/morhetz/gruvbox) color schemes for
KDE Plasma 6.

![Plasma 6](https://img.shields.io/badge/Plasma-6-3daee9)
![KDE Frameworks 6](https://img.shields.io/badge/KDE%20Frameworks-6-1d99f3)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

![Gruvbox Dark and Light preview](preview/gruvbox-preview.png)

## Overview

Plasma 6 uses color sets that many Plasma 5-era Gruvbox ports do not
provide: `Colors:Header`, `Colors:Complementary`, and inactive header
variants. When those sets are missing, KDE falls back to Breeze defaults,
which produces flat titlebars, white tooltips, blue-gray lock screens, and
inconsistent header colors.

This project provides six complete `.colors` files and matching Konsole
color schemes built from the official Gruvbox palette:

- all seven Plasma 6 color sets and all twelve roles per set;
- complete `[Colors:Header]` and `[Colors:Header][Inactive]` sections;
- matching `[Colors:Complementary]` and `[Colors:Tooltip]` sets;
- consistent `[WM]` titlebar colors;
- Konsole Dark and Light color schemes;
- active text roles checked against WCAG AA 4.5:1;
- generated and validated by scripts in this repository.

## Schemes

| File | Style | View | Window | Header / Button |
|---|---|---|---|---|
| `GruvboxDarkSoft.colors` | Dark Soft | `#32302f` | `#3c3836` | `#504945` |
| `GruvboxDark.colors` | Dark Medium (recommended) | `#282828` | `#32302f` | `#3c3836` |
| `GruvboxDarkHard.colors` | Dark Hard | `#1d2021` | `#282828` | `#3c3836` |
| `GruvboxLightSoft.colors` | Light Soft | `#f2e5bc` | `#ebdbb2` | `#d5c4a1` |
| `GruvboxLight.colors` | Light Medium (recommended) | `#fbf1c7` | `#f2e5bc` | `#ebdbb2` |
| `GruvboxLightHard.colors` | Light Hard | `#f9f5d7` | `#fbf1c7` | `#ebdbb2` |

The dark schemes use bright orange (`#fe8019`) for selection; the light
schemes use burnt orange (`#af3a03`). With the accent mode set to **From
color scheme**, the same color becomes the Plasma accent. All active text
roles meet a minimum contrast ratio of 4.5:1.

Matching Konsole schemes are available in `konsole/GruvboxDark.colorscheme`
and `konsole/GruvboxLight.colorscheme`.

## Installation

### Quick install

```bash
./install.sh
```

The script copies the schemes to
`${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes/`.

### Manual install

```bash
mkdir -p ~/.local/share/color-schemes
cp color-schemes/*.colors ~/.local/share/color-schemes/
```

Then open **System Settings → Colors & Themes → Colors** and select one of
the Gruvbox schemes.

### Set the accent color

Set **Accent color** to **From color scheme**.

Plasma 6 stores a custom accent color separately in `kdeglobals`. If a
custom accent is active, it overrides `ForegroundActive`, `ForegroundLink`,
`DecorationFocus`, `DecorationHover`, and the selection background used by
the scheme. Choosing “From color scheme” lets the Gruvbox selection color
act as the accent.

Log out and back in after applying the scheme so running Qt/KDE
applications reload their palettes.

### Command line

```bash
plasma-apply-colorscheme GruvboxDark
```

This applies the scheme but does not reset an existing custom accent color.
Verify the accent setting in System Settings afterwards.

### Konsole

The `konsole/` directory contains matching ANSI color schemes:

```bash
mkdir -p ~/.local/share/konsole
cp konsole/*.colorscheme ~/.local/share/konsole/
```

In Konsole, open **Settings → Edit Current Profile → Appearance** and select
`Gruvbox Dark` or `Gruvbox Light`.

## Compatibility

| Component | Status |
|---|---|
| KDE Plasma 6.x | Supported |
| KDE Frameworks 6 | Supported |
| Konsole (KF6 builds) | Supported |
| KDE Plasma 5 | Not supported |
| Qt 5 applications | Out of scope |

Developed and tested on Plasma 6.8.4 with KDE Frameworks 6.32.

## Design

The schemes use a three-level background ramp so that content, window
chrome, and header areas remain visually distinct:

| Role | Dark | Light |
|---|---|---|
| View | `#282828` | `#fbf1c7` |
| Window | `#32302f` | `#f2e5bc` |
| Header / Button | `#3c3836` | `#ebdbb2` |
| Tooltip | `#504945` | `#ebdbb2` |
| Complementary | `#1d2021` | `#282828` |
| Selection | `#fe8019` on `#282828` | `#af3a03` on `#fbf1c7` |

The light schemes deliberately use a dark Gruvbox palette for
`[Colors:Complementary]`, which is used by the lock screen, logout screen,
and some fullscreen viewers.

See [docs/design.md](docs/design.md) for the full palette mapping and
contrast rationale.

## Plasma 6 color scheme notes

A Plasma color scheme is a KConfig `.colors` file. Plasma 6 applies seven
color sets:

```
Colors:View           Views, lists, text fields
Colors:Window         Windows, menus, panels
Colors:Button         Buttons and button-like controls
Colors:Selection      Selected text and items
Colors:Tooltip        Tooltips and "What's This"
Colors:Complementary  Lock screen, logout, fullscreen viewers
Colors:Header         Titlebars and in-app header bars
```

Each set contains twelve roles. Missing groups or roles do not inherit from
the rest of the scheme; they fall back to Breeze defaults. `Colors:Header`
is the exception: its fallback values come from `Colors:Window`.

See [docs/plasma6-color-schemes.md](docs/plasma6-color-schemes.md) for the
complete format reference, fallback rules, accent-color behavior, and
common pitfalls.

## Verification

```bash
python3 tools/check_scheme.py
python3 tools/generate.py --check
python3 tools/generate_konsole.py --check
```

`check_scheme.py` validates:

- all seven color sets and all twelve roles;
- `[General] ColorScheme` matches the file name;
- `[Colors:Header][Inactive]` exists;
- every active text role reaches 4.5:1 against its normal background.

`generate_konsole.py --check` validates the Konsole section layout and
foreground contrast.

Current result:

```
ok   GruvboxDark.colors
ok   GruvboxDarkHard.colors
ok   GruvboxDarkSoft.colors
ok   GruvboxLight.colors
ok   GruvboxLightHard.colors
ok   GruvboxLightSoft.colors

6 file(s) passed.
Konsole schemes passed.
```

The schemes are also loaded with KDE Frameworks' `KColorScheme` during
development to confirm that Header, Complementary, and Tooltip resolve to
the values in the file instead of Breeze fallbacks.

## Development

Requirements:

- Python 3.10 or later;
- Pillow, only for regenerating the preview image.

```bash
python3 -m pip install -r requirements.txt   # optional, preview only
python3 tools/generate.py            # regenerate color-schemes/*.colors
python3 tools/generate.py --check    # regenerate and check Plasma contrast
python3 tools/generate_konsole.py    # regenerate konsole/*.colorscheme
python3 tools/generate_konsole.py --check
python3 tools/check_scheme.py        # validate committed Plasma schemes
python3 tools/render_preview.py      # regenerate preview/gruvbox-preview.png
```

Generated `.colors` files are committed. Edit `tools/generate.py` rather
than editing the generated files by hand.

### Repository layout

```
color-schemes/   Generated Plasma .colors files
konsole/         Generated Konsole .colorscheme files
docs/            Format reference and design notes
preview/         Generated preview image
tools/           Generators, validator, and preview renderer
```

## Scope

This repository contains Plasma and Konsole color schemes only. It does not
include:

- a Plasma style (desktop theme) or panel SVGs;
- window decorations;
- icon or cursor themes;
- GTK themes;
- SDDM login themes;
- Konsole profiles, fonts, or window settings.

A `.colors` file controls the Qt/KDE application palette. Plasma panels and
plasmoids may use the `colors` file bundled with the active Plasma style
instead. Breeze ships its own `colors` files, so installing a Gruvbox color
scheme does not automatically recolor the Breeze panel background. A
Plasma 6-compatible Gruvbox Plasma style is required for a fully themed
desktop.

Window decorations, GTK applications, SDDM, and Flatpak applications have
separate theming mechanisms and are not covered here. Konsole colors are
provided, but its profiles, fonts, and window settings are managed by
Konsole itself.

## Prior art

Gruvbox has several KDE ports and integrations. This project focuses on
Plasma 6 role completeness, predictable fallbacks, and measurable contrast,
and can be used alongside a full global theme or Plasma style.

- [morhetz/gruvbox](https://github.com/morhetz/gruvbox) — original palette
- [SylEleuth/gruvbox-plus-kde](https://github.com/SylEleuth/gruvbox-plus-kde)
- [DoomArtia/Gruv-Plasma](https://github.com/DoomArtia/Gruv-Plasma)
- [KDE Store: Gruvbox plasma colors](https://store.kde.org/p/1327717)

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for
development setup, contrast requirements, and pull request guidelines.

## License

Color values are derived from the MIT-licensed
[morhetz/gruvbox](https://github.com/morhetz/gruvbox) palette. The
generator, documentation, and other project files are released under the
MIT license. See [LICENSE](LICENSE).
