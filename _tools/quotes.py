# usage: quotes.py <article.html> <source file>...  -> every “quoted” string of the article is looked up word for word in the sources
import html, re, sys
def text(path):
    t = open(path, encoding="utf-8", errors="replace").read()
    t = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", t, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)  # markdown sources: a link is read as its text
    t = t.replace("*", "").replace("`", "")  # markdown sources: bold and code marks are not part of the words
    t = re.sub(r"(?m)^\s*>\s?", "", t)  # markdown sources: a quoted block starts every line with ">"
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" ", " ")
    return re.sub(r"\s+([,.;:])", r"\1", re.sub(r"\s+", " ", t))  # a removed tag leaves a space before punctuation
art = open(sys.argv[1], encoding="utf-8").read()
body = re.search(r"<article.*?</article>", art, re.S).group(0)
body = html.unescape(re.sub(r"<[^>]+>", "", body))
sources = {p: text(p) for p in sys.argv[2:]}
bad = 0
for q in re.findall(r"“([^”]+)”", body):
    n = re.sub(r"\s+", " ", q.replace("’", "'").replace("‘", "'")).strip().rstrip(".,")
    n = n.lstrip("…").rstrip("…").strip()
    n = re.sub(r"\s+([,.;:])", r"\1", n)  # same rule as for the sources, so a quote like "the .env file" still matches
    found = [p.rsplit("/", 1)[-1] for p, t in sources.items() if n.lower() in t.lower()]
    if not found: bad += 1
    print(("OK   " if found else "MISS ") + q[:110] + ("  <- " + found[0] if found else ""))
print(f"{bad} quotes not found word for word")
