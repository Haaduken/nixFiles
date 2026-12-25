#!/bin/sh

export PATH="$HOME/.local/bin:$PATH"
export QS_ICON_THEME=breeze
mkdir -p "$HOME/.local/state/hypr"
dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP PATH

if command -v pam_kwallet_init >/dev/null 2>&1; then
    pam_kwallet_init &
elif [ -x /usr/lib/pam_kwallet_init ]; then
    /usr/lib/pam_kwallet_init &
fi
awww-daemon --no-cache >> "$HOME/.local/state/hypr/awww.log" 2>&1 &
python3 "$HOME/.config/hypr/scripts/wallpaper-cycle.py" --watch >> "$HOME/.local/state/hypr/wallpaper-cycle.log" 2>&1 &
caelestia shell >> "$HOME/.local/state/hypr/shell.log" 2>&1 &
if command -v hyprpolkitagent >/dev/null 2>&1; then
    hyprpolkitagent &
else
    systemctl --user start hyprpolkitagent.service
fi
wl-paste --type text --watch cliphist store &
wl-paste --type image --watch cliphist store &
