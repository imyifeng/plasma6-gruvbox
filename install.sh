#!/usr/bin/env bash
# Install the generated color schemes for the current user.
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
data_home="${XDG_DATA_HOME:-$HOME/.local/share}"

mkdir -p "$data_home/color-schemes" "$data_home/konsole"
cp -v "$root"/color-schemes/*.colors "$data_home/color-schemes"/
cp -v "$root"/konsole/*.colorscheme "$data_home/konsole"/

cat <<'EOF'

Installed. Now:
  Plasma
    1. System Settings -> Colors & Themes -> Colors
    2. Pick "Gruvbox Dark" or "Gruvbox Light"
    3. Set Accent Color to "From color scheme"
    4. Log out and back in so running applications reload the palette

  Konsole
    1. Settings -> Edit Current Profile -> Appearance
    2. Choose "Gruvbox Dark" or "Gruvbox Light"

The color scheme does not recolor Plasma panel SVGs.  For a matching panel,
use a Plasma style that ships Gruvbox colors (or has no colors file).
EOF
