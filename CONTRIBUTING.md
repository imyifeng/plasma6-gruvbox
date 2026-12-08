# Contributing

Contributions to Plasma 6 Gruvbox are welcome.

## Reporting issues

When reporting a color or rendering issue, include:

- Plasma version (`plasmashell --version`);
- KDE Frameworks version;
- the scheme name and, if relevant, the application;
- the accent color mode (From color scheme / From wallpaper / Custom);
- a screenshot showing the affected area.

Color issues are easier to diagnose when the screenshot includes both the
affected widget and its surrounding background.

## Development setup

Requirements:

- Python 3.10 or later;
- Pillow, only for regenerating the preview image.

No build system or KDE development packages are required for the generator
and validator.

```bash
python3 tools/generate.py
python3 tools/generate_konsole.py
python3 tools/check_scheme.py
python3 tools/render_preview.py
```

## Generated files

Files under `color-schemes/` and `konsole/` are generated. Do not edit them
by hand. Change the palette or mapping in the generator, then regenerate:

```bash
python3 tools/generate.py --check
python3 tools/generate_konsole.py --check
```

The preview image under `preview/` is also generated from the committed
Plasma schemes.

## Adding or changing a scheme

A scheme is expected to:

- define all seven Plasma 6 color sets;
- define all twelve roles in every set;
- include `[Colors:Header]` and `[Colors:Header][Inactive]`;
- include `[Colors:Complementary]` and `[Colors:Tooltip]`;
- keep `[General] ColorScheme` equal to the file name;
- keep `[WM]` consistent with the Header colors;
- keep active text at 4.5:1 or better against its normal background;
- keep selection foreground/background at 4.5:1 or better.

Konsole schemes should define:

- `Background`, `BackgroundFaint`, and `BackgroundIntense`;
- `Foreground`, `ForegroundFaint`, and `ForegroundIntense`;
- `Color0` through `Color7`, each with `Faint` and `Intense` variants;
- a `[General] Description`.

`python3 tools/check_scheme.py` and
`python3 tools/generate_konsole.py --check` enforce the structural and
contrast requirements.

## Design guidelines

- Stay within the official Gruvbox palette where possible.
- Use lightness adjustments rather than changing hue when correcting
  contrast.
- Preserve a visible background hierarchy between View, Window, and Header.
- Use the dark Gruvbox palette for `[Colors:Complementary]` in light
  schemes.
- Avoid setting `TintFactor`; it is intended for generated accent-tinted
  variants.
- Do not introduce Breeze fallback colors for missing roles.

## Testing

Before opening a pull request:

1. Run `python3 tools/generate.py --check`.
2. Run `python3 tools/generate_konsole.py --check`.
3. Run `python3 tools/check_scheme.py`.
4. Regenerate the preview if visible colors changed.
5. Apply the Plasma scheme on a Plasma 6 session and check:
   - titlebar and header bar colors;
   - tooltips;
   - selected text in Dolphin, Kate, and System Settings;
   - the logout screen or lock screen (Complementary colors);
   - inactive window appearance.
6. Apply the Konsole scheme in a Konsole profile and check:
   - normal and bold ANSI colors;
   - selection and cursor visibility;
   - light and dark terminal backgrounds.

## Pull requests

Keep pull requests focused. A pull request that changes palette values
should include the regenerated `.colors` files and, when relevant, an
updated preview image.

Describe:

- what changed;
- why it changed;
- which contrast checks or visual checks were performed.

## License

Contributions are accepted under the MIT license used by this project.
