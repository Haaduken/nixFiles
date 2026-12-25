#!/usr/bin/env bash
set -euo pipefail

trap 'notify-send -u critical "Screenshot failed" "Could not capture or open the screenshot. Check the Hyprland logs." >&2' ERR

# Escape cancels selection without opening the editor.
if geometry=$(slurp); then
    :
else
    status=$?
    if [[ $status -eq 1 ]]; then
        exit 0
    fi
    notify-send -u critical "Screenshot failed" "Region selection failed (exit $status)." >&2
    exit "$status"
fi

image=$(mktemp --suffix=.png)
trap 'rm -f -- "$image"' EXIT
grim -g "$geometry" "$image"
swappy -f "$image"
