"""Check every local link and image in the site's HTML files.

Reports: missing files, missing #anchors, and <img> tags without alt text.
Usage: python3 tools/check_links.py
"""
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urldefrag

ROOT = Path(__file__).resolve().parent.parent
SKIP = ("http://", "https://", "mailto:", "tel:", "#", "javascript:", "data:")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids, self.no_alt = [], set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])
        if tag == "img" and not a.get("alt"):
            self.no_alt.append(a.get("src"))


pages = {p: Page() for p in ROOT.rglob("*.html") if "extra_from_site" not in p.parts}
for p, parser in pages.items():
    parser.feed(p.read_text(encoding="utf-8"))

problems = 0
for p, parser in pages.items():
    rel = p.relative_to(ROOT)
    for ref in parser.refs:
        if ref.startswith("#") and len(ref) > 1 and ref[1:] not in parser.ids:
            print(f"{rel}: missing anchor {ref}"); problems += 1
        if ref.startswith(SKIP):
            continue
        path, frag = urldefrag(ref)
        path = path.split("?", 1)[0]   # ignore cache-busting queries like style.css?v=...
        target = (p.parent / path).resolve()
        if not target.exists():
            print(f"{rel}: missing file {ref}"); problems += 1
        elif frag and target in pages and frag not in pages[target].ids:
            print(f"{rel}: missing anchor {ref}"); problems += 1
    for src in parser.no_alt:
        print(f"{rel}: image without alt text {src}"); problems += 1

# images referenced from JS/CSS are not checked; report unused built images instead
used = "".join(p.read_text(encoding="utf-8") for p in pages)
for img in (ROOT / "assets" / "img").rglob("*.*"):
    if img.name not in used:
        print(f"unused image: {img.relative_to(ROOT)}")

print(f"\n{len(pages)} pages checked, {problems} problem(s)")
sys.exit(1 if problems else 0)
