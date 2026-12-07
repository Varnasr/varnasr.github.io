#!/usr/bin/env python3
"""Refresh the generated parts of index.html.

What it does, in order:
1. Reads the PolicyGrounds RSS feed (it holds only the newest 20 items) and
   merges any new essays or comics into data/essays.json, which keeps the
   full archive. Titles and times from the feed replace older values.
2. Writes the "Latest" list, the essay archive and today's pick into
   index.html, between the <!-- build:NAME --> and <!-- /build:NAME --> markers.
3. Changes the "Last updated" date in the footer only when the essay list
   changed.

Run it with no arguments. Use --no-fetch to rebuild from data/ without the
network. Standard library only, so the GitHub Action needs no installs.
"""
import datetime as dt
import html
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
ESSAYS = ROOT / "data" / "essays.json"
SPOTLIGHT = ROOT / "data" / "spotlight.json"
FEED = "https://www.policygrounds.press/rss"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
LATEST_COUNT = 5


def fetch_feed():
    req = urllib.request.Request(FEED, headers={"User-Agent": "links-page-updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        root = ET.fromstring(r.read())
    items = []
    for it in root.iter("item"):
        url = (it.findtext("guid") or it.findtext("link") or "").split("?")[0].strip()
        m = re.search(r"/(post|episode|comic)/(\d+)/", url)
        if not m:
            continue
        when = parsedate_to_datetime(it.findtext("pubDate")).astimezone(IST)
        items.append({
            "id": int(m.group(2)),
            "kind": m.group(1),
            "url": url,
            "title": (it.findtext("title") or "").strip(),
            "published": when.isoformat(timespec="seconds"),
        })
    if not items:
        raise RuntimeError("feed had no usable items")
    return items


def sort_key(e):
    p = e["published"]
    return (p[:10], p[10:])


def merge(essays, feed):
    by_id = {e["id"]: e for e in essays}
    for f in feed:
        if f["id"] in by_id:
            by_id[f["id"]].update(f)
        else:
            essays.append(f)
    essays.sort(key=sort_key, reverse=True)
    return essays


def date_label(e):
    d = dt.date.fromisoformat(e["published"][:10])
    return f"{d.day} {d.strftime('%b %Y')}"


def card(url, title, meta="", cls="", indent="          ", meta_first=True):
    c = f' class="{cls}"' if cls else ""
    t = f'\n{indent}    <span class="title">{html.escape(title, quote=False)}</span>'
    m = f'\n{indent}    <span class="meta">{html.escape(meta, quote=False)}</span>' if meta else ""
    inner = m + t if meta_first else t + m
    return f'{indent}<li>\n{indent}  <a href="{html.escape(url)}"{c}>{inner}\n{indent}  </a>\n{indent}</li>'


def essay_meta(e):
    label = date_label(e)
    return f"{label} · Comic" if e["kind"] != "post" else label


def render_latest(essays):
    rows = []
    for i, e in enumerate(essays[:LATEST_COUNT]):
        rows.append(card(e["url"], e["title"], essay_meta(e), "featured" if i == 0 else ""))
    return "\n".join(rows)


def render_archive(essays):
    rest = essays[LATEST_COUNT:]
    rows = "\n".join(card(e["url"], e["title"], essay_meta(e), indent="            ") for e in rest)
    return (f'        <details class="more">\n'
            f'          <summary>All essays and comics ({len(rest)} more)</summary>\n'
            f'          <ul class="links">\n{rows}\n          </ul>\n'
            f'        </details>')


def render_spotlight(today):
    pool = json.loads(SPOTLIGHT.read_text(encoding="utf-8"))
    pick = pool[today.toordinal() % len(pool)]
    return card(pick["url"], pick["title"], pick["meta"], meta_first=False)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- build:{name} -->\n)(?:.*?\n)?([ \t]*<!-- /build:{name} -->)", re.S)
    if not pat.search(text):
        raise RuntimeError(f"marker build:{name} not found in index.html")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text, count=1)


def main():
    essays = json.loads(ESSAYS.read_text(encoding="utf-8"))
    before = json.dumps(essays, ensure_ascii=False)
    if "--no-fetch" not in sys.argv:
        essays = merge(essays, fetch_feed())
    else:
        essays.sort(key=sort_key, reverse=True)
    essays_changed = json.dumps(essays, ensure_ascii=False) != before
    if essays_changed:
        ESSAYS.write_text(json.dumps(essays, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    today = dt.datetime.now(IST).date()
    text = INDEX.read_text(encoding="utf-8")
    new = replace_block(text, "latest", render_latest(essays))
    new = replace_block(new, "archive", render_archive(essays))
    new = replace_block(new, "spotlight", render_spotlight(today))
    if essays_changed:
        stamp = f"{today.day} {today.strftime('%B %Y')}"
        new = replace_block(new, "updated", f"      <p>Last updated {stamp}</p>")
    if new != text:
        INDEX.write_text(new, encoding="utf-8")
    print(f"essays: {len(essays)}, essays changed: {essays_changed}, index changed: {new != text}")


if __name__ == "__main__":
    main()
