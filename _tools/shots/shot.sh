#!/bin/sh
# usage: shot.sh <page path> [widths...]  -> prints overflow metrics per width; saves full-page screenshots
S="$(dirname "$0")"; CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; page="$1"; shift
name=$(echo "$page" | tr '/' '_' | sed 's/^_//; s/_$//'); [ -z "$name" ] && name=home
for w in "$@"; do
  m=$("$CH" --headless=new --hide-scrollbars --window-size=1500,1000 --virtual-time-budget=6000 --dump-dom "http://127.0.0.1:8765/__h.html?w=$w&u=$page" 2>/dev/null | sed -n 's/.*<pre id="m">\(.*\)<\/pre>.*/\1/p')
  echo "$m"
  h=$(echo "$m" | sed -n 's/.*"height":\([0-9]*\).*/\1/p'); [ -z "$h" ] && h=3000
  "$CH" --headless=new --hide-scrollbars --window-size=$((w>500?w:500)),$((h+40>16000?16000:h+40)) --virtual-time-budget=6000 --screenshot="$S/$name-$w.png" "http://127.0.0.1:8765/__h.html?w=$w&full=1&h=$h&u=$page" >/dev/null 2>&1
done
