"""Build the YouTube request body for one episode. Pure functions: no network, no files.

YouTube's limits, enforced here so an upload is never rejected for metadata:
title <= 100 characters, description <= 5000 bytes, neither may contain '<' or '>',
tags <= 500 characters in total. Channel rule on top: no links anywhere.
"""
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TITLE_MAX = 100
DESCRIPTION_MAX_BYTES = 5000
TAGS_MAX = 500
SHORTS_TAG = "#Shorts"
DEFAULT_FOOTER = ("For beginners of all ages. Younger learners: watch and code with a parent or guardian.\n"
                  "Not affiliated with Roblox, Mojang, or Microsoft.")
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]

_LINK = re.compile(r"(?i)\b(?:https?://|www\.)\S+"
                   r"|\b[\w-]+(?:\.[\w-]+)*\.(?:com|org|net|io|gg|be|ly|co|tv|app|dev|me|xyz)\b(?:/\S*)?")


def clean(text):
    """Drop links and the two characters YouTube rejects, and tidy the spaces left behind."""
    text = _LINK.sub("", str(text or "")).replace("<", "").replace(">", "")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _cut(text, limit):
    """Shorten to `limit` characters at a word break."""
    if len(text) <= limit:
        return text
    head = text[:limit - 3]
    if " " in head[limit // 2:]:
        head = head[:head.rindex(" ")]
    return head.rstrip(" ,;:-") + "..."


def _cut_bytes(text, limit):
    """Shorten to `limit` UTF-8 bytes without splitting a character."""
    raw = text.encode("utf-8")
    if len(raw) <= limit:
        return text
    return raw[:max(limit - 3, 0)].decode("utf-8", "ignore").rstrip() + "..."


def clean_title(title, suffix=""):
    title = clean(title).replace("\n", " ")
    if not suffix:
        return _cut(title, TITLE_MAX)
    return _cut(title, TITLE_MAX - len(suffix) - 1) + " " + suffix


def clean_tags(tags):
    """Dedupe and keep tags until YouTube's 500-character budget is spent.

    YouTube counts the commas between tags, and counts a tag containing a space
    as if it were wrapped in quotation marks (two extra characters).
    """
    out, seen, used = [], set(), 0
    for tag in tags or []:
        tag = clean(tag).replace(",", " ").replace('"', "").replace("\n", " ").strip()
        tag = re.sub(r" +", " ", tag)
        if not tag or tag.lower() in seen:
            continue
        cost = len(tag) + (2 if " " in tag else 0) + (1 if out else 0)
        if used + cost > TAGS_MAX:
            continue
        seen.add(tag.lower())
        out.append(tag)
        used += cost
    return out


def timestamp(seconds):
    s = int(max(0, seconds))
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def chapter_lines(chapters):
    """'0:00 Intro' lines, or [] when YouTube would not accept them as chapters.

    YouTube needs at least three chapters, the first at 0:00, in rising order and
    each at least 10 seconds long. A chapter that starts under 10 s after the one
    before is dropped; if the rest still do not qualify, no lines are written.
    """
    rows = []
    for ch in sorted(chapters or [], key=lambda c: float(c.get("start", 0))):
        title = clean(ch.get("title", "")).replace("\n", " ")
        start = int(float(ch.get("start", 0)))
        if not title or (rows and start - rows[-1][0] < 10):
            continue
        rows.append((start, _cut(title, 80)))
    if len(rows) < 3 or rows[0][0] != 0:
        return []
    return [f"{timestamp(start)} {title}" for start, title in rows]


def build_description(text, chapters=None, footer=DEFAULT_FOOTER):
    """Episode text, then chapters, then the footer. The episode text is what gets cut if too long."""
    footer_lines = [ln for ln in clean(footer).split("\n") if ln and ln.lower() not in clean(text).lower()]
    tail = [p for p in ("\n".join(chapter_lines(chapters)), "\n".join(footer_lines)) if p]
    tail_text = "\n\n".join(tail)
    room = DESCRIPTION_MAX_BYTES - len(tail_text.encode("utf-8")) - (2 if tail_text else 0)
    body = _cut_bytes(clean(text), max(room, 0))
    return _cut_bytes("\n\n".join(p for p in (body, tail_text) if p), DESCRIPTION_MAX_BYTES)


def build_video_body(ep, cfg, chapters=None, publish_at=None, short=False):
    """The exact `body` for videos.insert(part="snippet,status").

    ep: episode dict (title, description, tags). publish_at: aware datetime or None.
    short=True builds the teaser version: '#Shorts' in the title, no chapters.
    Raises ValueError while made_for_kids is undecided; that declaration is the owner's.
    """
    if cfg.get("made_for_kids") not in (True, False):
        raise ValueError("made_for_kids is not set")
    footer = cfg.get("description_footer") or DEFAULT_FOOTER
    status = {"privacyStatus": cfg.get("upload_privacy", "private"),
              "selfDeclaredMadeForKids": cfg["made_for_kids"]}
    if publish_at is not None:
        # publishAt is only accepted on a private video; YouTube makes it public at that time.
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if cfg.get("contains_synthetic_media") in (True, False):
        status["containsSyntheticMedia"] = cfg["contains_synthetic_media"]
    lang = cfg.get("video_language", "en")
    return {
        "snippet": {
            "title": clean_title(ep["title"], SHORTS_TAG if short else ""),
            "description": build_description(ep.get("description", ""), None if short else chapters, footer),
            "tags": clean_tags(ep.get("tags")),
            "categoryId": str(cfg.get("youtube_category_id", "27")),
            "defaultLanguage": lang,
            "defaultAudioLanguage": lang,
        },
        "status": status,
    }


def next_slots(n, after, days, at="16:00", tz="UTC", min_lead_minutes=60, now=None):
    """The next `n` publish slots strictly after `after` (aware datetime or None).

    days: weekday names such as ["mon", "wed", "fri"]; at: "HH:MM" in timezone `tz`.
    A slot is never sooner than `min_lead_minutes` from `now`, so YouTube has time
    to process the video. Returns aware datetimes in `tz`, daylight saving included.
    """
    zone = ZoneInfo(tz)
    wanted = {DAYS.index(str(d).strip().lower()[:3]) for d in days}
    if not wanted:
        raise ValueError("schedule.days is empty")
    # An unquoted 16:00 in YAML arrives as the number 960 (minutes), so accept that too.
    hour, minute = divmod(at, 60) if isinstance(at, int) else (int(x) for x in str(at).split(":")[:2])
    now = now or datetime.now(timezone.utc)
    floor = now + timedelta(minutes=min_lead_minutes)
    if after is not None and after > floor:
        floor = after
    out, day = [], floor.astimezone(zone).date()
    while len(out) < n:
        slot = datetime(day.year, day.month, day.day, hour, minute, tzinfo=zone)
        if day.weekday() in wanted and (slot > floor or (after is None and slot == floor)):
            out.append(slot)
        day += timedelta(days=1)
    return out
