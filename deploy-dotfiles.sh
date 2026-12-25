#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
SHELL_SRC=$(readlink -f /run/current-system/sw/share/caelestia-shell)
OVERLAY="$HOME/.config/quickshell/caelestia"

[[ -f "$SHELL_SRC/shell.qml" ]] || { echo "caelestia-shell not found at $SHELL_SRC" >&2; exit 1; }

mkdir -p "$HOME/.config"
cp -a "$ROOT/dotfiles/.config/." "$HOME/.config/"

rm -rf "$OVERLAY"
while IFS= read -r -d '' file; do
    rel="${file#"$SHELL_SRC"/}"
    mkdir -p "$OVERLAY/$(dirname "$rel")"
    ln -s "$file" "$OVERLAY/$rel"
done < <(find "$SHELL_SRC" -type f -print0)

cp -a --remove-destination "$ROOT/shell-overrides/." "$OVERLAY/"

rm -f "$OVERLAY/assets/pam.d/passwd"
mkdir -p "$OVERLAY/assets/pam.d"
printf 'auth include hyprdot-lock\n' > "$OVERLAY/assets/pam.d/passwd"

[[ -e "$HOME/.config/hypr/wallpaper-monitors.json" ]] || printf '{}\n' > "$HOME/.config/hypr/wallpaper-monitors.json"
