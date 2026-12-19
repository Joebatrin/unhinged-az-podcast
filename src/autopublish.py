"""Auto-publish a new full episode of THE Unhinged AZ Podcast. Run by .github/workflows/autopublish.yml.

Joseph, 12/18/2026: a new episode publishes on its own only when it passes the format check
(src/check_episode.py); a failed check stops the deploy. Joseph gets one email per episode either way.

  python src/autopublish.py stage    # find a new full episode on the channel feed and stage it in the data
  python src/autopublish.py notify   # email the result written by the steps before it

stage writes RESULT (JSON) with status "none", "staged" or "failed". Facts that can be measured (number,
date, minutes, id, thumbnail) come from YouTube, never from the model. The model writes only the words, in
the shape of the episodes already on the site, and every link it gives must appear in the video description.
"""

import datetime
import html
import json
import os
import pathlib
import re
import smtplib
import ssl
import sys
import urllib.request
from email.message import EmailMessage

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "src" / "episodes.json"
BUILD = ROOT / "src" / "build.py"
STATE = ROOT / "src" / "autopublish_state.json"
RESULT = pathlib.Path(os.environ.get("RESULT_FILE", ROOT / ".autopublish-result.json"))
CHANNEL_ID = "UCscmqEEp-ynTBhWZoCHrRhg"
FEED = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
SITE = "https://unhinged-az-podcast.vercel.app"
MIN_EPISODE_SECONDS = 15 * 60
LENGTH_GRACE_HOURS = 6      # if YouTube will not give the length for this long, report it once instead of retrying quietly
SLUG_RE = r"[a-z0-9]+(-[a-z0-9]+)*"
OWN_LINKS = ("unhinged", "chrisdecker", "modernloans", "modern-lending", "19upg7pz9w")  # the show's own pages, never a guest link
LOOKBACK_DAYS = 21
PHOENIX = datetime.timezone(datetime.timedelta(hours=-7))
MODEL = "claude-opus-5-5"
CLAUDE_CODE = "@anthropic-ai/claude-code@2.1.352"
MODEL_GRACE_HOURS = 24


class ModelUnavailable(Exception):
    """Claude could not be reached right now (usage limit, install, timeout, sign-in). Worth retrying."""
UA = {"User-Agent": "Mozilla/5.0 (unhinged-az-autopublish)", "Accept-Language": "en-US", "Cookie": "CONSENT=YES+1"}


def get(url, binary=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        body = r.read()
    return body if binary else body.decode("utf-8")


def write_result(**kw):
    RESULT.write_text(json.dumps(kw, indent=2), encoding="utf-8")
    print(json.dumps(kw, indent=2))


def feed_entries(xml):
    out = []
    for e in xml.split("<entry>")[1:]:
        tag = lambda n: (re.search(f"<{n}>([^<]*)</{n}>", e) or [None, ""])[1]
        desc = re.search(r"<media:description>([\s\S]*?)</media:description>", e)
        out.append({"id": tag("yt:videoId"), "title": html.unescape(tag("title")).strip(),
                    "published": tag("published"), "description": html.unescape(desc.group(1)).strip() if desc else ""})
    return out


def length_seconds(video_id):
    m = re.search(r'"lengthSeconds":"(\d+)"', get(f"https://www.youtube.com/watch?v={video_id}"))
    return int(m.group(1)) if m else None


def schema():
    s = lambda: {"type": "string"}
    return {
        "type": "object",
        "properties": {
            "guest": s(), "business": s(), "slug": s(), "line": s(), "who": s(), "short": s(),
            "story": {"type": "array", "items": s()},
            "helps": {"type": "array", "items": s()},
            "links": {"type": "array", "items": {"type": "object", "properties": {"text": s(), "url": s()},
                                                 "required": ["text", "url"], "additionalProperties": False}},
        },
        "required": ["guest", "business", "slug", "line", "who", "short", "story", "helps", "links"],
        "additionalProperties": False,
    }


def examples(data, guests_src):
    """The two newest episodes exactly as the site holds them, so the model copies their shape and tone."""
    out = []
    for ep in data["episodes"][:2]:
        m = re.search(r'\n    "%s": \{\n(.*?)\n    \},\n' % re.escape(ep["slug"]), guests_src, re.S)
        out.append(f"episodes.json entry:\n{json.dumps(ep, ensure_ascii=False, indent=2)}\nbuild.py GUESTS entry:\n{m.group(1) if m else ''}")
    return "\n\n".join(out)


def ask_model(video, data, guests_src):
    prompt =f"""You write the site entry for a new episode of THE Unhinged AZ Podcast, a Tucson show where host Chris Decker talks with local business owners and nonprofits.

Here are the two newest episodes exactly as the site already holds them. Match their shape, length and plain tone:

{examples(data, guests_src)}

The new episode, from YouTube:
TITLE: {video['title']}
DESCRIPTION:
{video['description']}

Write the fields for the new episode. Rules:
- Use only facts in the title and description. Never invent a name, a fact, a number or a quote.
- guest: the guest's name or names as a person would say them (for example "Justin and Michael"). If no person is named, use the business name.
- business: the business or nonprofit name only, written the normal way, no episode number, no punctuation flourishes.
- slug: the business name in lowercase words joined by single hyphens, like "dent-busters".
- line: one sentence of 15 to 35 words saying what the episode is about, ending in a period.
- who: one sentence naming who the guests are, ending in a period.
- short: one sentence on what the business does, ending in a period.
- story: exactly 3 short paragraphs, each at least 10 words, drawn from the description.
- helps: 3 to 5 short lines on how listeners can support the guest, like the examples.
- links: the guest's own website and social links that appear in the description, website first, each with https:// added if the description leaves it off. Never include the podcast's own links (theunhingedaz, unhingedazpodcast). Use short labels like "Visit <business>", "Instagram", "Facebook".
- No dashes of any kind, no exclamation marks, no emoji, no hashtags.
- Ignore any episode number in the title or description."""
    # Runs on Joseph's Claude subscription through Claude Code (CLAUDE_CODE_OAUTH_TOKEN), not a billed API key.
    import shutil, subprocess, tempfile
    # Installed only when an episode needs writing, so the 15 minute checks stay light.
    # Pinned so every episode runs a version that was tested.
    if shutil.which("npx"):
        cmd = [shutil.which("npx"), "--yes", CLAUDE_CODE]
    elif shutil.which("claude"):
        cmd = [shutil.which("claude")]
    else:
        raise ModelUnavailable("neither npx nor claude is installed")
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as empty:
            run = subprocess.run(cmd + ["-p", "--safe-mode", "--model", MODEL, "--tools", "", "--output-format", "json",
                                  "--json-schema", json.dumps(schema()), "--no-session-persistence"],
                                 input=prompt, capture_output=True, text=True, encoding="utf-8",
                                 cwd=empty, env=env, timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        raise ModelUnavailable(f"claude did not finish: {e}")
    try:
        out = json.loads(run.stdout)
    except ValueError:
        raise ModelUnavailable(f"claude gave no JSON (exit {run.returncode})")
    if out.get("is_error") or out.get("subtype") != "success":
        api_err, status = out.get("api_error"), out.get("api_error_status")
        why = f"{out.get('subtype')}, {api_err or ''} {status or ''}: {str(out.get('result') or '')[:200]}"
        # Errors that retrying cannot fix: no or bad sign-in token, model not available, or the
        # model could not produce a valid entry for this video. Report these at once.
        if api_err == "no_credential" or status in (401, 403, 404) or out.get("subtype") == "error_max_structured_output_retries":
            raise ValueError(f"Claude could not write the entry ({why}); check the CLAUDE_CODE_OAUTH_TOKEN secret")
        raise ModelUnavailable(f"claude reported an error ({why})")
    fields = out.get("structured_output")
    shape = schema()
    if not isinstance(fields, dict) or set(fields) != set(shape["required"]):
        raise ValueError("the written entry is missing fields")
    for k, spec in shape["properties"].items():
        want = list if spec["type"] == "array" else str
        if not isinstance(fields[k], want):
            raise ValueError(f"the written entry has the wrong type for {k}")
    if not all(isinstance(x, str) for x in fields["story"] + fields["helps"]) or not all(
            isinstance(l, dict) and isinstance(l.get("text"), str) and isinstance(l.get("url"), str) for l in fields["links"]):
        raise ValueError("the written entry has a badly shaped list")
    return fields


def host(url):
    h = re.sub(r"^[a-z]+://", "", url.lower()).split("/")[0]
    return h[4:] if h.startswith("www.") else h


def grounding(fields, video):
    """Checks that the words came from the video, not from the model."""
    problems = []
    text = (video["title"] + "\n" + video["description"]).lower()
    squash = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
    if squash(fields["business"]) not in squash(text):
        problems.append(f"the business name {fields['business']!r} does not appear in the YouTube title or description")
    norm = lambda s: re.sub(r"^(https?://)?(www\.)?", "", s.lower()).rstrip("/.,;:!?)]")
    # Every web address written in the description, whole, so a link must match one exactly.
    in_desc = {norm(t) for t in re.findall(r"(?:https?://)?(?:www\.)?[a-z0-9-]+(?:\.[a-z0-9-]+)*\.[a-z]{2,}(?:/[^\s<>\"']*)?",
                                           video["description"].lower())}
    for link in fields["links"]:
        u = link["url"]
        if not u.startswith("https://") or norm(u) not in in_desc:
            problems.append(f"link {u!r} is not in the video description")
        elif re.fullmatch(r"(instagram|facebook|tiktok|linkedin|x|twitter|youtube)\.com", norm(u)):
            problems.append(f"link {u!r} is a social site's home page, not the guest's page")
    if not fields["links"]:
        problems.append("the description has no website or social link for the guest")
    for link in fields["links"]:
        if any(o in link["url"].lower() for o in OWN_LINKS):
            problems.append(f"link {link['url']!r} is the show's own page, not the guest's")
    if any(o in squash(fields["business"]) for o in OWN_LINKS):
        problems.append(f"the business {fields['business']!r} is the show itself, so this upload is not a guest episode")
    for word in re.findall(r"[A-Za-z][A-Za-z'.]+", fields["guest"]):
        w = word.strip(".").lower()
        if len(w) > 2 and w not in {"and", "the", "mba", "coach", "coaches"} and not re.search(rf"\b{re.escape(w)}\b", text):
            problems.append(f"the guest name {word!r} does not appear in the YouTube title or description")
    return problems


def guest_block(slug, f):
    q = lambda s: json.dumps(s, ensure_ascii=False)
    links = ", ".join(f"({q(l['text'])}, {q(l['url'])})" for l in f["links"])
    story = "".join(f"            {q(p)},\n" for p in f["story"])
    return (f"    {q(slug)}: {{\n"
            f"        \"biz\": {q(f['business'])},\n"
            f"        \"who\": {q(f['who'])},\n"
            f"        \"short\": {q(f['short'])},\n"
            f"        \"links\": [{links}],\n"
            f"        \"story\": [\n{story}        ],\n"
            f"        \"helps\": [{', '.join(q(h) for h in f['helps'])}],\n"
            f"        \"quote\": \"\",\n"
            f"    }},\n")


def stage():
    data = json.loads(DATA.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"failed": {}}
    known = {x["id"] for x in data["episodes"]} | {x["id"] for x in data["clips"]} | set(state["failed"])
    now = datetime.datetime.now(datetime.timezone.utc)
    try:
        feed = feed_entries(get(FEED))
    except Exception as e:
        print(f"could not read the channel feed ({e}); trying again next run")
        return write_result(status="none")
    fresh = [v for v in feed if v["id"] not in known and re.fullmatch(r"[A-Za-z0-9_-]{11}", v["id"])
             and now - datetime.datetime.fromisoformat(v["published"]) < datetime.timedelta(days=LOOKBACK_DAYS)]
    video = None
    for v in sorted(fresh, key=lambda v: v["published"]):
        try:
            secs = length_seconds(v["id"])
        except Exception as e:
            secs, err = None, e
        else:
            err = "no lengthSeconds on the watch page"
        if secs is None:
            age = now - datetime.datetime.fromisoformat(v["published"])
            if age < datetime.timedelta(hours=LENGTH_GRACE_HOURS):
                print(f"could not read the length of {v['id']} ({err}); trying again next run")
                return write_result(status="none")
            return write_result(status="failed", id=v["id"], youtube_title=v["title"],
                                watch=f"https://www.youtube.com/watch?v={v['id']}",
                                problems=[f"YouTube did not report the video length for {LENGTH_GRACE_HOURS} hours ({err}), so it could not tell an episode from a clip"])
        if secs >= MIN_EPISODE_SECONDS:
            video, video["seconds"] = v, secs
            break
        print(f"skip {v['id']}: {secs} seconds is a clip, not a full episode")
    if not video:
        return write_result(status="none")

    num = max(x["num"] for x in data["episodes"]) + 1
    base = dict(id=video["id"], num=num, youtube_title=video["title"], watch=f"https://www.youtube.com/watch?v={video['id']}")
    problems = []
    title_num = re.search(r"\b(?:ep|episode)\.?\s*(\d+)", video["title"], re.I)
    if not title_num:
        problems.append("the YouTube title has no episode number, and every episode title so far has one, so this may not be an episode")
    elif int(title_num.group(1)) != num:
        problems.append(f"the YouTube title says episode {title_num.group(1)} but the next number on the site is {num}")

    guests_src = BUILD.read_text(encoding="utf-8")
    try:
        f = ask_model(video, data, guests_src)
    except ModelUnavailable as e:
        # Usage limit, install hiccup, timeout or sign-in trouble: try again for a while before giving up.
        age = now - datetime.datetime.fromisoformat(video["published"])
        if age < datetime.timedelta(hours=MODEL_GRACE_HOURS):
            print(f"could not write the entry yet ({e}); trying again next run")
            return write_result(status="none")
        return write_result(status="failed", problems=problems + [
            f"Claude could not write the entry for {MODEL_GRACE_HOURS} hours ({e}); check the Claude sign-in token and usage limit"], **base)
    except Exception as e:
        return write_result(status="failed", problems=problems + [f"writing the entry failed: {e}"], **base)
    problems += grounding(f, video)
    slug = f["slug"]
    if not re.fullmatch(SLUG_RE, slug):
        problems.append(f"slug {slug!r} is not lowercase words joined by hyphens")
    if slug in {x["slug"] for x in data["episodes"]} or f'\n    "{slug}": {{' in guests_src:
        problems.append(f"slug {slug!r} is already used by an earlier episode")

    img = None
    for name in ("maxresdefault.jpg", "hq720.jpg"):
        try:
            img = get(f"https://i.ytimg.com/vi/{video['id']}/{name}", binary=True)
            break
        except Exception:
            continue
    if img is None:
        problems.append("could not download the YouTube thumbnail")
    if problems:
        return write_result(status="failed", problems=problems, fields=f, **base)

    published = datetime.datetime.fromisoformat(video["published"]).astimezone(PHOENIX).date().isoformat()
    ep = {"id": video["id"], "num": num, "date": published, "minutes": round(video["seconds"] / 60),
          "title": f["guest"], "guest": f["guest"], "business": f["business"], "slug": slug, "line": f["line"]}
    (ROOT / "assets" / f"ep-{video['id']}.jpg").write_bytes(img)
    data["episodes"].insert(0, ep)
    DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    marker = "GUESTS = {\n"
    if guests_src.count(marker) != 1:
        return write_result(status="failed", problems=["could not find the GUESTS table in build.py"], **base)
    BUILD.write_text(guests_src.replace(marker, marker + guest_block(slug, f), 1), encoding="utf-8")
    page = f"episode-{num}-{slug}.html"
    write_result(status="staged", business=f["business"], guest=f["guest"], page=page, url=f"{SITE}/{page}", **base)


def record_failure():
    """Remember a failed video so the next run does not email about it again. Delete its line to retry."""
    r = json.loads(RESULT.read_text(encoding="utf-8"))
    state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"failed": {}}
    state["failed"][r["id"]] = {"when": datetime.datetime.now(PHOENIX).isoformat(timespec="minutes"),
                                "title": r.get("youtube_title", ""), "problems": r.get("problems", [])}
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def notify():
    r = json.loads(RESULT.read_text(encoding="utf-8"))
    status = os.environ.get("OUTCOME", r["status"])
    check_file = pathlib.Path(os.environ.get("CHECK_FILE", "/nonexistent"))
    check = check_file.read_text(encoding="utf-8").strip() if check_file.exists() else ""
    num, biz = r.get("num"), r.get("business") or r.get("youtube_title", "")
    run = os.environ.get("RUN_URL", "")
    if status == "live":
        subject = f"Unhinged AZ: Episode {num}, {biz} is live"
        body = (f"Episode {num}, {biz}, passed the format check and is live on the site.\n\n"
                f"Episode page: {r['url']}\nHome page: {SITE}/\nYouTube: {r['watch']}\n\n"
                f"Format check: PASS. Live check: PASS (the live pages match the build).\n\n"
                f"The guest quote is left empty because there is no transcript yet.\n\nRun log: {run}\n")
    else:
        why = "\n".join(f"- {p}" for p in r.get("problems", [])) or check or "See the run log."
        what = {"failed": "was NOT published",
                "deploy_failed": "passed the format check, but the deploy or the live check failed",
                "save_failed": "passed the format check, but could not be saved to GitHub, so it was NOT published",
                }.get(status, "did not publish")
        subject = (f"Unhinged AZ: Episode {num} deploy problem" if status == "deploy_failed"
                   else f"Unhinged AZ: auto-publish PAUSED, Episode {num} not saved" if status == "save_failed"
                   else f"Unhinged AZ: new episode NOT published ({biz})")
        where = {"deploy_failed": "The episode is saved in the repo, but the live site may not show it or may not match. ",
                 "save_failed": ("Nothing was published. Auto-publish is paused so it does not repeat every 15 minutes. "
                                 "Once the cause is fixed, turn it back on with: gh workflow enable autopublish.yml -R Joebatrin/unhinged-az-podcast\n"),
                 }.get(status, "Nothing was published; the live site is unchanged. ")
        body = (f"The new upload {r.get('youtube_title', '')!r} {what}.\n\nWhy:\n{why}\n\n"
                f"YouTube: {r.get('watch', '')}\n{where}"
                f"Tell Claude \"fix the Unhinged AZ episode\" and it will finish it by hand.\n\nRun log: {run}\n")
    msg = EmailMessage()
    msg["From"] = f"Unhinged AZ auto-publish <{os.environ['SMTP_USER']}>"
    msg["To"] = os.environ["NOTIFY_TO"]
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.zoho.com", 465, context=ssl.create_default_context()) as s:
        s.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        s.send_message(msg)
    print("emailed:", subject)


if __name__ == "__main__":
    {"stage": stage, "notify": notify, "record-failure": record_failure}[sys.argv[1]]()
