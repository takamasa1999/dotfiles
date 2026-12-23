#!/bin/zsh
# Called from AeroSpace's after-startup-command.
# SketchyBar builds one item per AeroSpace workspace, so it has to start (or reload)
# after AeroSpace is up. A plain `sketchybar` exits when one is already running.

set -u

sketchybar_bin="/opt/homebrew/bin/sketchybar"

if /usr/bin/pgrep -xq sketchybar; then
  exec "${sketchybar_bin}" --reload
else
  exec "${sketchybar_bin}"
fi
