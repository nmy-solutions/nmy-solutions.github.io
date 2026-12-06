"""Publishing in batches. The `night` branch holds the whole site; the `publish` branch is what goes live.
Builds batch N: the site minus the articles of later batches, with every link to them removed.
In the publish worktree:  git checkout night -- . && python3 _tools/batch.py N && python3 _tools/check.py"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BATCHES = [  # in this order an article is published together with or after every article its sentences point to
    ["vibe-coded-app-security-checklist", "ai-app-five-checks", "rocket-shutdown-checklist", "supabase-backup", "lovable-backup", "bolt-backup"],
    ["lovable-security", "replit-security", "replit-deleted-database", "leaving-lovable", "moltbook-open-database"],
    ["replit-to-aws", "aws-day-one", "lovable-replit-bolt-compared"],
    ["ai-pipeline", "knight-capital", "zero-downtime-kubernetes", "gitlab-backups"],
    ["aws-compute-bill-half", "service-template", "test-infrastructure-code"],
]
n = int(sys.argv[1])
on_disk = sorted(p.parent.name for p in (ROOT / "en/blog").glob("*/index.html"))
assert on_disk == sorted(s for b in BATCHES for s in b), "an article is in no batch (or a batch names a missing one): add it to BATCHES"
held = [s for b in BATCHES[n:] for s in b]
if not held:
    sys.exit(print(f"batch {n}: everything is published, nothing to hold back"))

for s in held:
    shutil.rmtree(ROOT / "en/blog" / s)

link = r'href="(?:https://nmy\.agency/en/blog/|/en/blog/|(?:\.\./)*(?:blog/)?)(?:%s)/(?:#[^"]*)?"' % "|".join(map(re.escape, held))
item = re.compile(r'\s*<li>\s*<a\b[^>]*%s[^>]*>.*?</a>\s*</li>' % link, re.S)  # a "Read next" line: drop it
anchor = re.compile(r'(\s*)<a\b[^>]*%s[^>]*>(.*?)</a>' % link, re.S)


def unlink(m):  # a card, tile or button (has a heading or a class) goes away; a link in a sentence is marked for the next step
    return "" if re.search(r"<h[23]\b", m.group(2)) or "class=" in m.group(0).split(">")[0] else m.group(1) + "\0" + m.group(2) + "\1"


def pointer(text):  # such a sentence only points to the held article ("More in Lovable security."), so it goes until that batch
    for s in re.findall(r" ?[^.!?>]*\x00[^\x01]*\x01[^.<]*[.!?]", text):
        print("  sentence held back:", s.strip().replace("\0", "").replace("\1", ""))
    return re.sub(r" ?[^.!?>]*\x00[^\x01]*\x01[^.<]*[.!?]", "", text)


def jump(text):  # a jump link to a card that went away goes too, with its " · "
    return re.sub(r'(?: · )?<a href="#([\w-]+)">[^<]*</a>', lambda m: m.group(0) if f'id="{m.group(1)}"' in text else "", text)


for page in ROOT.rglob("*.html"):
    if any(part[0] in "._" for part in page.relative_to(ROOT).parts):
        continue
    text = page.read_text(encoding="utf-8")
    new = jump(pointer(anchor.sub(unlink, item.sub("", text))))
    new = re.sub(r'\s*<nav class="more"(?:(?!<li>).)*?</nav>', "", new, flags=re.S)  # a "Read next" left with no lines
    assert "\0" not in new and "\1" not in new, f"{page}: a link to a held article is not at a sentence I can remove"
    assert not re.search(link, new), f"{page}: a link to an unpublished article is left"
    if new != text:
        page.write_text(new, encoding="utf-8")

sitemap = ROOT / "sitemap.xml"
sitemap.write_text("".join(l for l in sitemap.read_text(encoding="utf-8").splitlines(True) if not any(f"/en/blog/{s}/<" in l for s in held)), encoding="utf-8")
subprocess.run([sys.executable, str(ROOT / "_tools/feed.py")], check=True)
print(f"batch {n}: {len(on_disk) - len(held)} articles live, {len(held)} held back")
