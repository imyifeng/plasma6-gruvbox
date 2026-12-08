# Plasma 6 color schemes

Technical reference for the `.colors` format used by KDE Plasma 6.

This document describes the format as implemented by Plasma 6.8 and KDE
Frameworks 6.32. Later releases may add roles or change the application
logic.

## File format

A Plasma color scheme is a KConfig file with the suffix `.colors`. It is
usually installed in one of these locations:

```
/usr/share/color-schemes/
~/.local/share/color-schemes/
```

The file name, without the `.colors` suffix, is the scheme identifier used
by System Settings and `plasma-apply-colorscheme`.

```ini
[General]
ColorScheme=GruvboxDark
Name=Gruvbox Dark
shadeSortColumn=true
```

`ColorScheme` should match the file name. A mismatch can cause duplicate or
missing entries in scheme selectors and makes command-line application
unreliable.

## Color sets

Plasma 6 recognizes seven color sets:

| Set | Used for |
|---|---|
| `Colors:View` | Views, lists, text fields, editable content |
| `Colors:Window` | Windows, menus, panels, non-button chrome |
| `Colors:Button` | Buttons and button-like controls |
| `Colors:Selection` | Selected text and selected items |
| `Colors:Tooltip` | Tooltips and “What's This” |
| `Colors:Complementary` | Lock screen, logout screen, fullscreen viewers |
| `Colors:Header` | Titlebars and in-app header bars |

Each set contains the same twelve roles:

| Role | Purpose |
|---|---|
| `BackgroundNormal` | Normal background |
| `BackgroundAlternate` | Alternate rows and secondary backgrounds |
| `ForegroundNormal` | Normal text |
| `ForegroundInactive` | Secondary or inactive text |
| `ForegroundActive` | Active elements, alerts, hovered links |
| `ForegroundLink` | Unvisited links |
| `ForegroundVisited` | Visited links |
| `ForegroundNegative` | Errors and destructive actions |
| `ForegroundNeutral` | Warnings and neutral notices |
| `ForegroundPositive` | Success and trusted content |
| `DecorationFocus` | Focus outlines and focus indicators |
| `DecorationHover` | Hover outlines and hover indicators |

A complete scheme defines all twelve roles in all seven sets.

## Fallback rules

Missing values do not inherit from the rest of the scheme. The fallback
behavior is:

- **Missing set:** `KColorScheme` uses its built-in Breeze Light defaults
  for that set.
- **Missing role:** the built-in default for that role is used. These
  defaults are mostly Breeze Light colors.
- **Missing `Colors:Header`:** the Header defaults are loaded from
  `Colors:Window`, so a scheme without a Header set renders headers using
  window colors.
- **Missing role inside `Colors:Header`:** the corresponding value from
  `Colors:Window` is used.

Because many defaults are light-theme colors, a dark scheme with missing
roles can contain black text on dark backgrounds or white tooltips.

## How Plasma applies a scheme

When a scheme is applied, Plasma's color applicator reads the `.colors` file
and writes color groups into the user's `kdeglobals`. It copies a fixed list
of entries:

```
BackgroundNormal
BackgroundAlternate
ForegroundNormal
ForegroundInactive
ForegroundActive
ForegroundLink
ForegroundVisited
ForegroundNegative
ForegroundNeutral
ForegroundPositive
DecorationFocus
DecorationHover
```

Custom keys outside this list are ignored.

If `[Colors:Header]` is absent, the applicator skips the Header group
entirely. Different consumers then fall back independently, which can make
header colors inconsistent across applications.

### Inactive header handling

The applicator processes a set's `[Inactive]` sub-group when it exists. For
`[Colors:Header][Inactive]`, Plasma 6.8 uses the `Colors:Window` values for
the inactive header by default instead of the values in the scheme. This is
a deliberate workaround for schemes that were created for older header
behavior. See [KDE Bug 516396](https://bugs.kde.org/show_bug.cgi?id=516396).

A dark `Colors:Window` therefore prevents a light flash in inactive
headers. Defining `[Colors:Header][Inactive]` is still recommended for
compatibility with other consumers.

## Accent colors

Plasma 6 stores a global accent color in `kdeglobals`:

```ini
[General]
AccentColor=...
```

The accent color is separate from the `.colors` file. When a custom accent
is active, the applicator:

- replaces `ForegroundActive`, `ForegroundLink`, `DecorationFocus`, and
  `DecorationHover` in every set;
- re-derives the `Colors:Selection` background from the accent color;
- adjusts selection foreground colors for readability;
- may tint the button alternate background.

When the accent setting is **From color scheme**, no global accent override
is applied and the scheme's `Colors:Selection` background is used as the
accent.

For color schemes that should reproduce their own palette exactly, the
accent setting must remain **From color scheme**.

## Titlebars and `[WM]`

Window decorations use the `[WM]` group:

```ini
[WM]
activeBackground=...
activeForeground=...
activeBlend=...
inactiveBackground=...
inactiveForeground=...
inactiveBlend=...
```

If `[WM]` is omitted, Plasma derives default titlebar colors from
`[Colors:Header]`. Explicit values that do not match the Header set can make
the titlebar and the in-app header bar diverge.

The presence of `[Colors:Header]` also changes how the header cap is drawn:
when the set exists, its background is used for the full header area; when
it is absent, the fallback path combines `[WM]` colors with the window
background. Mixing a partial Header set with hand-written `[WM]` values can
therefore produce different results from one window decoration to another.

The `[General]` key `TitlebarIsAccentColored` controls whether the titlebar
is tinted with the accent color:

```ini
[General]
TitlebarIsAccentColored=false
```

The legacy key `accentActiveTitlebar` is still read as a fallback.

`TintFactor` blends all scheme colors toward the accent color:

```ini
[General]
TintFactor=0.15
```

Most schemes should omit `TintFactor`; it is intended for accent-tinted
variants generated by System Settings.

## Inactive and disabled states

Two effect groups control state adjustments:

```ini
[ColorEffects:Inactive]
Enable=false
ChangeSelectionColor=true
...

[ColorEffects:Disabled]
Color=56,56,56
ColorAmount=0
ColorEffect=0
ContrastAmount=0.65
ContrastEffect=1
IntensityAmount=0.1
IntensityEffect=2
```

- `ColorEffects:Inactive` controls how inactive windows are dimmed or
  desaturated. Breeze disables the general effect (`Enable=false`) but keeps
  `ChangeSelectionColor=true`, so inactive selections use the Window colors
  with a slight tint of the selection color.
- `ColorEffects:Disabled` controls disabled controls. The values above are
  the Breeze defaults and are a reasonable starting point for dark and light
  schemes.

Setting `Enable=true` with aggressive values can cause visible hue shifts
when a window loses focus.

## Color schemes and Plasma styles

A `.colors` file controls the Qt/KDE application palette. Plasma panels and
plasmoids may instead use the `colors` file shipped inside the active Plasma
style:

```
/usr/share/plasma/desktoptheme/<style>/colors
~/.local/share/plasma/desktoptheme/<style>/colors
```

If the style has a `colors` file, `Plasma::Theme` uses it for theme colors.
If the file is absent, theme colors come from the system palette. Breeze
ships its own `colors` file, so changing the system color scheme does not
necessarily recolor the Breeze panel.

A complete desktop theme therefore usually combines:

- a Plasma style with matching panel SVGs and `colors`;
- a color scheme;
- a window decoration;
- an application style;
- icon, cursor, GTK, Konsole, and SDDM themes as needed.

## Common pitfalls

### Missing Header set

Symptom: flat titlebars, headers that match the window body, or header
colors that change between applications.

Cause: `[Colors:Header]` is absent or incomplete.

### Missing Complementary set

Symptom: the lock screen, logout screen, or fullscreen viewer shows
Breeze blue-gray instead of the scheme's dark or light contrast palette.

Cause: `[Colors:Complementary]` is absent, so Breeze defaults are used.

### White tooltips in a dark theme

Symptom: tooltips use a light background while the rest of the scheme is
dark.

Cause: `[Colors:Tooltip]` is missing. The built-in tooltip defaults are
light.

### Unreadable selection text

Symptom: selected text has low contrast, especially with saturated Gruvbox
blue, aqua, or orange backgrounds.

Cause: the selection background and foreground were chosen independently.
Selection foreground/background pairs should be checked with a contrast
ratio calculator.

### Blue accents in a non-blue scheme

Symptom: focus rings, links, or selected items remain blue after applying a
warm color scheme.

Cause: a custom `AccentColor` is still active in `kdeglobals`. Set the accent
mode to **From color scheme**.

### Scheme name mismatch

Symptom: applying a scheme from the command line fails, or two entries with
the same name appear in System Settings.

Cause: `[General] ColorScheme` does not match the `.colors` file name.

### Inconsistent inactive headers

Symptom: inactive header colors differ from the active palette or flash to a
light color.

Cause: missing `[Colors:Header][Inactive]`, or reliance on inactive header
values that Plasma 6.8 replaces with Window colors.

## Validation checklist

A scheme intended for Plasma 6 should have:

- [ ] all seven color sets;
- [ ] all twelve roles in every set;
- [ ] complete `[Colors:Header]` and `[Colors:Header][Inactive]`;
- [ ] `[Colors:Complementary]` and `[Colors:Tooltip]`;
- [ ] `[WM]` values consistent with Header;
- [ ] `ColorScheme` equal to the file name;
- [ ] active text roles at 4.5:1 or better;
- [ ] selection foreground/background at 4.5:1 or better;
- [ ] no accidental Breeze fallback colors.

## References

- [KDE Theme Details — Colors](https://develop.kde.org/docs/plasma/theme/theme-details/#colors)
- [KDE Documentation — Colors](https://docs.kde.org/trunk_kf6/en/plasma-workspace/kcontrol/colors/index.html)
- [KColorScheme source](https://invent.kde.org/frameworks/kcolorscheme/-/blob/master/src/kcolorscheme.cpp)
- [Plasma colors applicator](https://invent.kde.org/plasma/plasma-workspace/-/blob/master/kcms/colors/colorsapplicator.cpp)
- [KDE Bug 516396 — inactive header colors](https://bugs.kde.org/show_bug.cgi?id=516396)
- [morhetz/gruvbox](https://github.com/morhetz/gruvbox)
