Phone-width checks for a page, with a headless Chrome.

1. Start the local server from the repository root: `python3 _tools/shots/serve.py . 8765`
2. Overflow report and full-page screenshots: `_tools/shots/shot.sh /en/blog/ 320 390 1440`
   Each line of output is one width; `"overflow":false` means no horizontal scroll.
3. Screenshot of one element: `_tools/shots/elshot.sh /en/blog/ ".b-card" 390 card.png`

Screenshots are written next to the scripts and are not committed.
