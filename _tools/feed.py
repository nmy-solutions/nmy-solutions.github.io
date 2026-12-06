"""Writes en/blog/feed.xml (Atom) and llms.txt (the site in plain text, for AI assistants) from the pages. Stdlib only.
Run after adding or changing an article or a service page:  python3 _tools/feed.py
(check.py fails while either file is out of date.)"""
import html
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://nmy.agency"
FEED = ROOT / "en/blog/feed.xml"
LLMS = ROOT / "llms.txt"
SERVICES = {"en/ai-app-safety-check": "Safety check for AI-built apps", "en/devops": "DevOps for product teams",
            "en": "Custom software development", "en/check": "Free 20-question check"}


def find(text, pattern):
    m = re.search(pattern, text)
    return html.unescape(m.group(1)) if m else None


def articles():
    entries = []
    for page in (ROOT / "en/blog").glob("*/index.html"):
        text = page.read_text(encoding="utf-8")
        title = find(text, r'<meta property="og:title" content="([^"]+)"')
        summary = find(text, r'<meta name="description" content="([^"]+)"')
        published = find(text, r'<meta property="article:published_time" content="(\d{4}-\d{2}-\d{2})"')
        assert title and summary and published, f"{page}: og:title, description and article:published_time are required"
        updated = find(text, r'"dateModified":"(\d{4}-\d{2}-\d{2})"') or published
        entries.append((published, f"{ORIGIN}/en/blog/{page.parent.name}/", title, summary, updated))
    return sorted(entries, reverse=True)  # newest first


def build():
    entries = articles()
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">',
           "  <title>NMY Agency blog: notes from production</title>",
           f'  <link href="{ORIGIN}/en/blog/"/>',
           f'  <link rel="self" type="application/atom+xml" href="{ORIGIN}/en/blog/feed.xml"/>',
           f"  <id>{ORIGIN}/en/blog/</id>",
           f"  <updated>{max(e[4] for e in entries)}T00:00:00Z</updated>",
           "  <author><name>Ivan Nemyrovskyi</name></author>"]
    for published, url, title, summary, updated in entries:
        out += ["  <entry>",
                f"    <title>{escape(title)}</title>",
                f'    <link href="{url}"/>',
                f"    <id>{url}</id>",
                f"    <published>{published}T00:00:00Z</published>",
                f"    <updated>{updated}T00:00:00Z</updated>",
                f"    <summary>{escape(summary)}</summary>",
                "  </entry>"]
    return "\n".join(out + ["</feed>", ""])


def build_llms():
    out = ["# NMY Agency", "",
           "> The practice of Ivan Nemyrovskyi, a DevOps engineer since 2019 and AWS Certified Solutions Architect – Associate. "
           "NMY checks apps built with AI builders such as Lovable, Replit and Bolt, gives product teams a part-time platform engineer, "
           "and builds custom software.", "", "## Services", ""]
    for folder, title in SERVICES.items():
        text = (ROOT / folder / "index.html").read_text(encoding="utf-8")
        out.append(f"- [{title}]({ORIGIN}/{folder}/): {find(text, r'<meta name=\"description\" content=\"([^\"]+)\"')}")
    out += ["", "## Articles", ""]
    out += [f"- [{title}]({url}): {summary}" for _, url, title, summary, _ in articles()]
    return "\n".join(out + [""])


if __name__ == "__main__":
    FEED.write_text(build(), encoding="utf-8")
    LLMS.write_text(build_llms(), encoding="utf-8")
    print(FEED.relative_to(ROOT), LLMS.relative_to(ROOT))
