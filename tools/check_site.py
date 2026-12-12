#!/usr/bin/env python3
"""يفحص الموقع المبني (_site): روابط داخلية مكسورة، صور وملفات ناقصة، وخلاصة feed.xml.

  bundle exec jekyll build && python3 tools/check_site.py
يخرج بقيمة 1 إن وُجد خطأ (فيفشل فحص GitHub Actions قبل الدمج).
"""
import sys
import xml.dom.minidom
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

SITE = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
ATTRS = {"a": "href", "img": "src", "link": "href", "script": "src", "source": "srcset"}


class Collect(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs, self.ids = [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "img" and a.get("srcset"):
            for part in a["srcset"].split(","):
                self.refs.append((tag, part.strip().split(" ")[0]))
        if tag in ATTRS and a.get(ATTRS[tag]) and tag != "source":
            self.refs.append((tag, a[ATTRS[tag]]))
        if tag == "a" and a.get("data-zoom"):
            self.refs.append((tag, a["data-zoom"]))
        if a.get("data-zoom"):
            self.refs.append(("zoom", a["data-zoom"]))


def target(page, ref):
    u = urlparse(ref)
    if u.scheme or ref.startswith("//"):
        return None, None
    path = unquote(u.path)
    base = SITE if path.startswith("/") else page.parent
    p = (base / path.lstrip("/")) if path.startswith("/") else (base / path)
    if p.is_dir() or path.endswith("/") or path == "":
        p = p / "index.html" if path else page
    return p, u.fragment


errors, pages, ids_cache = [], sorted(SITE.rglob("*.html")), {}


def ids_of(p):
    if p not in ids_cache:
        c = Collect()
        c.feed(p.read_text(encoding="utf-8"))
        ids_cache[p] = c.ids
    return ids_cache[p]


for page in pages:
    c = Collect()
    c.feed(page.read_text(encoding="utf-8"))
    for tag, ref in c.refs:
        if ref.startswith(("http:", "https:", "//", "mailto:", "tel:", "data:", "javascript:")):
            continue
        if ref.startswith("#"):
            if ref[1:] and unquote(ref[1:]) not in c.ids:
                errors.append(f"{page.relative_to(SITE)}: المرساة {ref} غير موجودة")
            continue
        p, frag = target(page, ref)
        if p is None:
            continue
        if not p.exists():
            errors.append(f"{page.relative_to(SITE)}: <{tag}> يشير إلى {ref} وهو غير موجود")
        elif frag and p.suffix == ".html" and unquote(frag) not in ids_of(p):
            errors.append(f"{page.relative_to(SITE)}: {ref} (المرساة #{frag} غير موجودة)")

for xml_file in ("feed.xml", "sitemap.xml"):
    f = SITE / xml_file
    if not f.exists():
        errors.append(f"{xml_file} غير موجود")
        continue
    try:
        xml.dom.minidom.parse(str(f))
    except Exception as e:  # noqa: BLE001
        errors.append(f"{xml_file} ليس XML سليماً: {e}")

print(f"فُحصت {len(pages)} صفحة")
if errors:
    errors = sorted(set(errors))
    print(f"\n{len(errors)} خطأ:")
    print("\n".join(" - " + e for e in errors))
    sys.exit(1)
print("لا أخطاء")
