#!/bin/sh
# usage: elshot.sh <page path> <css selector> <width> <out.png>  -> screenshot of that element (with a margin)
S="$(dirname "$0")"; CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
enc=$(python3 -c "import urllib.parse,sys; print(urllib.parse.quote(sys.argv[1]))" "$2")
m=$("$CH" --headless=new --hide-scrollbars --force-prefers-reduced-motion --window-size=1500,1000 --virtual-time-budget=6000 --dump-dom "http://127.0.0.1:8765/__h.html?w=$3&u=$1&sel=$enc" 2>/dev/null | sed -n 's/.*<pre id="m">\(.*\)<\/pre>.*/\1/p')
h=$(echo "$m" | sed -n 's/.*"height":\([0-9]*\),"overflow".*/\1/p'); top=$(echo "$m" | sed -n 's/.*"box":{"top":\([0-9]*\).*/\1/p'); bh=$(echo "$m" | sed -n 's/.*"box":{"top":[0-9]*,"height":\([0-9]*\).*/\1/p')
y=$(( top > 60 ? top - 60 : 0 ))
"$CH" --headless=new --hide-scrollbars --force-prefers-reduced-motion --window-size=$(( $3 > 500 ? $3 : 500 )),$((bh+120)) --virtual-time-budget=6000 --screenshot="$4" "http://127.0.0.1:8765/__h.html?w=$3&h=$h&y=$y&u=$1" >/dev/null 2>&1
echo "$4: element at y=$top, height $bh"
