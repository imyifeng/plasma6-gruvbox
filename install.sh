#!/usr/bin/env bash
# Install the generated colour schemes for the current user.
set -euo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/color-schemes"

mkdir -p "$dest"
cp -v "$root"/color-schemes/*.colors "$dest"/

cat <<'EOF'

Installed. Now:
  1. System Settings -> Colors & Themes -> Colors
  2. Pick "Gruvbox Dark" or "Gruvbox Light"
  3. Set Accent Color to "From color scheme"
  4. Log out and back in so running applications reload the palette

The color scheme does not recolor Plasma panel SVGs.  For a matching panel,
use a Plasma style that ships Gruvbox colors (or has no colors file).
EOF
