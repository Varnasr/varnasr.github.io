#!/usr/bin/env python3
"""Refresh the generated parts of index.html.

What it does, in order:
1. Reads the PolicyGrounds RSS feed (it holds only the newest 20 items) and
   merges any new essays or comics into data/essays.json, which keeps the
   full archive. Titles and times from the feed replace older values.
   The feed is rebuilt only about once a day, so the script also reads the
   PolicyGrounds homepage, which lists new essays at once, and takes current
   titles and any essay the feed does not have yet from there.
2. Writes the featured essay (chosen by id in data/featured.json, and left out
   of the lists so it is not repeated), the "Latest" list, the essay archive and the projects section
   (today's pick first, then each category from data/projects.json) into
   index.html, between the <!-- build:NAME --> and <!-- /build:NAME --> markers.
3. Changes the footer date and the homepage lastmod in sitemap.xml only when
   the essay list changed.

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
from urllib.parse import urljoin

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
ESSAYS = ROOT / "data" / "essays.json"
PROJECTS = ROOT / "data" / "projects.json"
FEATURED = ROOT / "data" / "featured.json"
SITEMAP = ROOT / "sitemap.xml"
FEED = "https://www.policygrounds.press/rss"
SITE = "https://www.policygrounds.press/"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
LATEST_COUNT = 5


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "links-page-updater"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def fetch_feed():
    root = ET.fromstring(get(FEED))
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


def parse_homepage(page):
    """Essays listed on the homepage: id, url and current title, no date."""
    items = {}
    for url, num, body in re.findall(
            r'<a href="((?:https://www\.policygrounds\.press)?/post/(\d+)/[^"?#]+)"[^>]*>(.*?)</a>', page, re.S):
        m = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
        title = html.unescape(re.sub(r"<!--.*?-->|<[^>]+>", "", m.group(1), flags=re.S)).strip() if m else ""
        if title:
            items[int(num)] = {"id": int(num), "kind": "post", "url": urljoin(SITE, html.unescape(url)), "title": title}
    if not items:
        raise RuntimeError("homepage had no usable essays")
    return list(items.values())


def parse_published(page):
    """The publication time in an essay page's structured data."""
    m = re.search(r'"datePublished":\s*"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)[^"]*(?:Z|\+00:00)"', page)
    if not m:
        raise RuntimeError("no publication time found")
    when = dt.datetime.fromisoformat(m.group(1)).replace(tzinfo=dt.timezone.utc)
    return when.astimezone(IST).isoformat(timespec="seconds")


def add_from_homepage(essays):
    """Take current titles, and essays newer than the feed, from the homepage.
    A problem here shows as a warning on the run and leaves the feed's items in place."""
    try:
        listed = parse_homepage(get(SITE).decode("utf-8"))
    except Exception as err:
        print(f"::warning::could not read the PolicyGrounds homepage: {err}")
        return essays
    by_id = {e["id"]: e for e in essays}
    for item in listed:
        if item["id"] in by_id:
            by_id[item["id"]].update(item)
            continue
        try:
            item["published"] = parse_published(get(item["url"]).decode("utf-8"))
        except Exception as err:
            print(f"::warning::skipped {item['url']}: {err}")
            continue
        essays.append(item)
    essays.sort(key=sort_key, reverse=True)
    return essays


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


def esc(t):
    return html.escape(t, quote=False)


def essay_item(e, cls="", indent="        "):
    kind = '<span class="tag">Comic</span> ' if e["kind"] != "post" else ""
    c = f' class="{cls}"' if cls else ""
    return (f'{indent}<li><a href="{html.escape(e["url"])}"{c}>'
            f'<span class="meta">{kind}<time datetime="{e["published"][:10]}">{date_label(e)}</time></span>'
            f'<span class="title">{esc(e["title"])}</span></a></li>')


def render_featured(essays, pick):
    e = next((e for e in essays if e["id"] == pick["id"]), None)
    if e is None:
        raise RuntimeError(f"featured essay {pick['id']} is not in data/essays.json")
    return project_item({**e, "meta": pick["meta"]}, "        ", "featured", pick["kicker"])


def render_latest(essays):
    return "\n".join(essay_item(e, "featured" if i == 0 else "") for i, e in enumerate(essays[:LATEST_COUNT]))


def render_archive(essays):
    rest = essays[LATEST_COUNT:]
    rows = "\n".join(essay_item(e, indent="          ") for e in rest)
    return (f'      <details class="more">\n'
            f'        <summary>All Essays and Comics <span class="count">{len(rest)} more</span></summary>\n'
            f'        <ul class="links essays">\n{rows}\n        </ul>\n'
            f'      </details>')


def project_item(p, indent="          ", cls="", kicker=""):
    c = f' class="{cls}"' if cls else ""
    k = f'<span class="kicker">{esc(kicker)}</span>' if kicker else ""
    return (f'{indent}<li><a href="{html.escape(p["url"])}"{c}>{k}'
            f'<span class="title">{esc(p["title"])}</span>'
            f'<span class="meta">{esc(p["meta"])}</span></a></li>')


def render_projects(today):
    """Today's pick first, then every category. The pick is left out of its
    own category so no project appears twice."""
    cats = json.loads(PROJECTS.read_text(encoding="utf-8"))
    pool = [(c, p) for c in cats for p in c["items"]]
    pick_cat, pick = pool[today.toordinal() % len(pool)]
    out = ['      <ul class="links pick">',
           project_item(pick, "        ", "featured", f"Today's Pick · {pick_cat['name']}"),
           '      </ul>',
           '      <div class="chips" role="group" aria-label="Show projects by type" hidden>',
           '        <button type="button" data-filter="all" aria-pressed="false">All</button>']
    for c in cats:
        out.append(f'        <button type="button" data-filter="{c["id"]}" aria-pressed="false">{esc(c["name"])}</button>')
    out.append('      </div>')
    for c in cats:
        items = [p for p in c["items"] if p is not pick]
        out.append(f'      <div class="cat" data-cat="{c["id"]}">')
        out.append(f'        <h3>{esc(c["name"])} <span class="count">{len(items)}</span></h3>')
        out.append('        <ul class="links grid">')
        out.extend(project_item(p) for p in items)
        out.append('        </ul>')
        out.append('      </div>')
    return "\n".join(out)


def replace_block(text, name, body):
    pat = re.compile(rf"(<!-- build:{name} -->\n)(?:.*?\n)?([ \t]*<!-- /build:{name} -->)", re.S)
    if not pat.search(text):
        raise RuntimeError(f"marker build:{name} not found in index.html")
    return pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), text, count=1)


def main():
    essays = json.loads(ESSAYS.read_text(encoding="utf-8"))
    before = json.dumps(essays, ensure_ascii=False)
    if "--no-fetch" not in sys.argv:
        essays = add_from_homepage(merge(essays, fetch_feed()))
    else:
        essays.sort(key=sort_key, reverse=True)
    essays_changed = json.dumps(essays, ensure_ascii=False) != before
    if essays_changed:
        ESSAYS.write_text(json.dumps(essays, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    today = dt.datetime.now(IST).date()
    text = INDEX.read_text(encoding="utf-8")
    pick = json.loads(FEATURED.read_text(encoding="utf-8"))
    listed = [e for e in essays if e["id"] != pick["id"]]
    new = replace_block(text, "featured", render_featured(essays, pick))
    new = replace_block(new, "latest", render_latest(listed))
    new = replace_block(new, "archive", render_archive(listed))
    new = replace_block(new, "projects", render_projects(today))
    if essays_changed:
        stamp = f"{today.day} {today.strftime('%B %Y')}"
        new = replace_block(new, "updated", f'      <p>Updated <time datetime="{today.isoformat()}">{stamp}</time></p>')
        sm = SITEMAP.read_text(encoding="utf-8")
        sm = re.sub(r"(<loc>https://varnasr.github.io/</loc>\s*<lastmod>)[^<]*", rf"\g<1>{today.isoformat()}", sm, count=1)
        SITEMAP.write_text(sm, encoding="utf-8")
    if new != text:
        INDEX.write_text(new, encoding="utf-8")
    print(f"essays: {len(essays)}, essays changed: {essays_changed}, index changed: {new != text}")


if __name__ == "__main__":
    main()
