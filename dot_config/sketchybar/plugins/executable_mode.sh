#!/bin/bash

# Shows the AeroSpace binding mode on the bar.
# - main mode: hidden
# - other modes (service): the mode name
# - `aerospace enable off` (the CLI then refuses commands with exit code 2) or AeroSpace not running:
#   "AEROSPACE OFF"

export PATH="/opt/homebrew/bin:$PATH"

MODE_BG=0xb0ffcc00
OFF_BG=0xb0ff5555

if mode=$(aerospace list-modes --current 2>/dev/null); then
  if [ "$mode" = "main" ]; then
    sketchybar --set "$NAME" drawing=off
  else
    sketchybar --set "$NAME" drawing=on \
      label="$(printf '%s' "$mode" | tr '[:lower:]' '[:upper:]')" \
      background.color="$MODE_BG"
  fi
else
  sketchybar --set "$NAME" drawing=on label="AEROSPACE OFF" background.color="$OFF_BG"
fi
