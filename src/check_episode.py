"""Format check for THE Unhinged AZ Podcast site. Runs after every build, before any auto-publish.

It holds the newest episode to the shape every earlier episode already has, and checks the built pages
the same way. Any failure stops the deploy (Joseph, 12/18/2026: "It needs to follow the formatting
that's already there").

Usage:
  python src/check_episode.py            # check the data and the built pages in this folder
  python src/check_episode.py --live     # also check the live site serves exactly what was built
Exit code 0 means pass. Every problem is printed on its own line starting with FAIL.
"""

import datetime
import importlib.util
import json
import pathlib
import re
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EP_KEYS = {"id", "num", "date", "minutes", "title", "guest", "business", "slug", "line"}
GUEST_KEYS = {"biz", "who", "short", "links", "story", "helps", "quote"}
GUEST_OPTIONAL = {"offer", "books"}
DASHES = ("\u2014", "\u2013", " - ", "--")


def load_build():
    spec = importlib.util.spec_from_file_location("site_build", ROOT / "src" / "build.py")
    mod = importlib.util.module_from_spec(spec)
    argv, sys.argv = sys.argv, [sys.argv[0]]
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.argv = argv
    return mod


def plain(s):
    return s.replace("\u00a0", " ")


def check_data(data, guests, fails):
    eps = data["episodes"]
    clip_ids = {c["id"] for c in data["clips"]}
    by_date = sorted(eps, key=lambda x: (x["date"], x["num"]), reverse=True)
    if [x["num"] for x in eps] != [x["num"] for x in by_date]:
        fails.append("episodes.json is not newest first")
    nums = sorted(x["num"] for x in eps)
    if nums != list(range(1, len(eps) + 1)):
        fails.append(f"episode numbers are not 1 to {len(eps)} with no gaps: {nums}")
    for key in ("id", "num", "slug"):
        vals = [x[key] for x in eps]
        dup = {v for v in vals if vals.count(v) > 1}
        if dup:
            fails.append(f"duplicate episode {key}: {sorted(dup)}")
    for x in eps:
        tag = f"Episode {x.get('num')}"
        if set(x) != EP_KEYS:
            fails.append(f"{tag}: keys must be exactly {sorted(EP_KEYS)}, found {sorted(x)}")
            continue
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", x["id"]) or x["id"] in clip_ids:
            fails.append(f"{tag}: bad YouTube id {x['id']!r}")
        try:
            datetime.date.fromisoformat(x["date"])
        except ValueError:
            fails.append(f"{tag}: date {x['date']!r} is not YYYY-MM-DD")
        if not isinstance(x["minutes"], int) or not 15 <= x["minutes"] <= 120:
            fails.append(f"{tag}: minutes {x['minutes']!r} is outside 15 to 120")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", x["slug"]):
            fails.append(f"{tag}: slug {x['slug']!r} must be lowercase words joined by single hyphens")
        for f in ("title", "guest", "business", "line"):
            if not isinstance(x[f], str) or not x[f].strip() or x[f] != x[f].strip():
                fails.append(f"{tag}: {f} is empty or has stray spaces")
        if x["slug"] not in guests:
            fails.append(f"{tag}: no GUESTS entry in build.py for slug {x['slug']!r}")

    # The newest episode is held to today's rules in full. Older ones were written before some rules existed.
    new = by_date[0]
    tag = f"Episode {new['num']} (newest)"
    if new["num"] != max(nums):
        fails.append(f"{tag}: the newest episode by date is not the highest number")
    words = len(plain(new["line"]).split())
    if not 12 <= words <= 40:
        fails.append(f"{tag}: line is {words} words, must be 12 to 40")
    if not plain(new["line"]).endswith("."):
        fails.append(f"{tag}: line must be a sentence ending in a period")
    for f in ("title", "guest", "business", "line"):
        if any(d in plain(new[f]) for d in DASHES) or "!" in new[f]:
            fails.append(f"{tag}: {f} has a dash or an exclamation mark: {new[f]!r}")
    if new["title"] != new["guest"]:
        fails.append(f"{tag}: title must equal guest (the site shows 'Episode N: <guest>')")
    if re.search(r"\b(ep|episode)\.?\s*\d", new["title"] + " " + new["business"], re.I):
        fails.append(f"{tag}: the YouTube title's episode number leaked into title or business")
    if len(plain(new["business"])) > 40:
        fails.append(f"{tag}: business name over 40 characters")
    check_guest(new, guests.get(new["slug"]), fails)
    img = ROOT / "assets" / f"ep-{new['id']}.jpg"
    if not img.exists():
        fails.append(f"{tag}: thumbnail assets/ep-{new['id']}.jpg is missing")
    else:
        head = img.read_bytes()[:3]
        if head != b"\xff\xd8\xff" or img.stat().st_size < 20000:
            fails.append(f"{tag}: thumbnail is not a real JPEG")
    return by_date


def check_guest(ep, g, fails):
    tag = f"Guest {ep['slug']}"
    if g is None:
        return
    extra = set(g) - GUEST_KEYS - GUEST_OPTIONAL
    missing = GUEST_KEYS - set(g)
    if missing or extra:
        fails.append(f"{tag}: missing keys {sorted(missing)}, unknown keys {sorted(extra)}")
        return
    if g["biz"] != ep["business"]:
        fails.append(f"{tag}: biz {g['biz']!r} must equal the episode's business {ep['business']!r}")
    for f in ("who", "short"):
        if not isinstance(g[f], str) or not plain(g[f]).strip().endswith("."):
            fails.append(f"{tag}: {f} must be one sentence ending in a period")
    if not isinstance(g["story"], list) or len(g["story"]) != 3 or not all(isinstance(p, str) and len(p.split()) >= 8 for p in g["story"]):
        fails.append(f"{tag}: story must be exactly 3 paragraphs of at least 8 words")
    if not isinstance(g["helps"], list) or not 2 <= len(g["helps"]) <= 6 or not all(isinstance(h, str) and h.strip() for h in g["helps"]):
        fails.append(f"{tag}: helps must be 2 to 6 short lines")
    links = g["links"]
    if not isinstance(links, list) or not 1 <= len(links) <= 5:
        fails.append(f"{tag}: links must be 1 to 5 (text, url) pairs")
    else:
        for item in links:
            if not (isinstance(item, tuple) and len(item) == 2 and all(isinstance(v, str) for v in item)):
                fails.append(f"{tag}: link {item!r} is not a (text, url) pair")
            elif not re.match(r"(https://[^\s\"'<>]+|tel:\+?[0-9-]+|mailto:[^\s\"'<>]+)$", item[1]):
                fails.append(f"{tag}: link url {item[1]!r} is not https, tel or mailto")
    if not isinstance(g["quote"], str):
        fails.append(f"{tag}: quote must be text (empty when there is no transcript)")
    for f in ("who", "short", "quote"):
        if isinstance(g.get(f), str) and any(d in plain(g[f]) for d in DASHES):
            fails.append(f"{tag}: {f} has a dash")
    for p in g["story"] + g["helps"] if isinstance(g["story"], list) and isinstance(g["helps"], list) else []:
        if any(d in plain(p) for d in DASHES):
            fails.append(f"{tag}: a story or helps line has a dash: {p[:60]!r}")
    for p in [g.get("who"), g.get("short")] + (g["story"] + g["helps"] if isinstance(g["story"], list) and isinstance(g["helps"], list) else []):
        if isinstance(p, str) and ("!" in p or "#" in p or re.search("[\U0001F000-\U0001FAFF\u2600-\u27BF]", p)):
            fails.append(f"{tag}: exclamation mark, hashtag or emoji in: {p[:60]!r}")


def classes(html_text):
    out = set()
    for m in re.finditer(r'class="([^"]*)"', html_text):
        out.update(m.group(1).split())
    return out


def check_built(build, by_date, fails):
    new = by_date[0]
    page_name = build.ep_page(new)
    page = ROOT / page_name
    if not page.exists():
        fails.append(f"built page {page_name} is missing")
        return {}
    html = page.read_text(encoding="utf-8")
    biz = build.e(new["business"])
    need = {
        "title": f"<title>Ep {new['num']}: ",
        "kicker": build.keep_last_words(f'<p class="kicker">Episode {new["num"]} &middot; {build.nice_date(new["date"])} &middot; {new["minutes"]} min</p>'),
        "heading": f"<h1>{biz}</h1>",
        "player": f'data-play="{new["id"]}"',
        "thumbnail": f'src="assets/ep-{new["id"]}.jpg"',
        "canonical": f'href="{build.SITE}/{page_name}"',
        "episode list link": 'href="episodes.html"',
    }
    for what, s in need.items():
        if s not in html:
            fails.append(f"{page_name}: {what} is missing or misformatted (looked for {s[:80]!r})")
    if len(by_date) > 1:
        prev_name = build.ep_page(by_date[1])
        prev = (ROOT / prev_name).read_text(encoding="utf-8")
        missing = classes(prev) - classes(html) - {"offer"}
        if missing:
            fails.append(f"{page_name}: page structure differs from {prev_name}, missing classes {sorted(missing)}")
        if build.ep_page(new) not in prev:
            fails.append(f"{prev_name}: does not link forward to the new episode")
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    onair = f"New: Episode {new['num']}, {biz}</a>"
    if onair not in index:
        fails.append(f"index.html: hero badge does not read 'New: Episode {new['num']}, {new['business']}'")
    feat = re.search(r'<div class="feat-solo">(.*?)</div>\s*</div></section>', index, re.S)
    if not feat or f'data-play="{new["id"]}"' not in feat.group(1):
        fails.append("index.html: the featured card is not the new episode")
    episodes = (ROOT / "episodes.html").read_text(encoding="utf-8")
    guests_html = (ROOT / "guests.html").read_text(encoding="utf-8")
    for i, ep in enumerate(by_date):
        on_home = f'data-play="{ep["id"]}"' in index
        in_archive = f'data-play="{ep["id"]}"' in episodes
        if on_home == in_archive or on_home != (i < build.HOME_SLOTS):
            fails.append(f"Episode {ep['num']}: must be on exactly one of index.html (newest {build.HOME_SLOTS}) or episodes.html")
        if f'href="{build.ep_page(ep)}"' not in episodes:
            fails.append(f"episodes.html: episode guide has no link to Episode {ep['num']}")
        if f'id="{ep["slug"]}"' not in guests_html:
            fails.append(f"guests.html: no spotlight for Episode {ep['num']}")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if f"<loc>{build.SITE}/{page_name}</loc>" not in sitemap:
        fails.append(f"sitemap.xml: {page_name} is missing")
    return {page_name: html, "index.html": index, "episodes.html": episodes, "guests.html": guests_html, "sitemap.xml": sitemap}


def check_live(build, built, fails, tries=6):
    """The live site must serve byte for byte what this build wrote. Retries while the deploy settles (about 2 minutes)."""
    pending = {name: (ROOT / name).read_bytes() for name in built}
    for attempt in range(tries):
        for name in list(pending):
            url = f"{build.BUILD_DOMAIN}/{name}?v={int(time.time())}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "unhinged-az-site-check", "Cache-Control": "no-cache"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    # Line endings differ by the machine that built it (CRLF on Windows, LF on the runner).
                    if r.status == 200 and r.read().replace(b"\r\n", b"\n") == pending[name].replace(b"\r\n", b"\n"):
                        del pending[name]
            except Exception:
                pass
        if not pending:
            return
        time.sleep(20)
    for name in pending:
        fails.append(f"live: {build.BUILD_DOMAIN}/{name} does not match the build")


def main():
    fails = []
    build = load_build()
    data = json.loads((ROOT / "src" / "episodes.json").read_text(encoding="utf-8"))
    by_date = check_data(data, build.GUESTS, fails)
    built = check_built(build, by_date, fails)
    if "--live" in sys.argv and not fails:
        check_live(build, built, fails)
    new = by_date[0]
    for f in fails:
        print("FAIL", f)
    print(("PASS" if not fails else "STOP") + f": Episode {new['num']}, {new['business']} ({len(fails)} problems)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
