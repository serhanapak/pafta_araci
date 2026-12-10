#!/bin/sh
# Run with sh from a permanent extracted application folder; no sudo needed.
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ ! -f "$root/SCA" ]; then root=$(dirname -- "$root"); fi
test -f "$root/SCA" || { echo 'SCA executable not found' >&2; exit 1; }
chmod u+x "$root/SCA"
data=${XDG_DATA_HOME:-"$HOME/.local/share"}
mkdir -p "$data/applications" "$data/icons/hicolor/256x256/apps"
cp "$root/_internal/gui/varliklar/sca/icon_256.png" "$data/icons/hicolor/256x256/apps/sca.png"
# Desktop Exec quoting rules escape these four characters inside double quotes.
escaped=$(printf '%s' "$root/SCA" | sed 's/[\\"`$]/\\&/g')
cat > "$data/applications/sca.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Structural CAD Analyzer
Exec="$escaped" %f
Icon=sca
Terminal=false
Categories=Graphics;Science;Engineering;
StartupWMClass=sca
EOF
if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$data/applications"
fi
echo 'Structural CAD Analyzer application menu entry installed for this user.'
