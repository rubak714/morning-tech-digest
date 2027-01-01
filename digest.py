"""Send a morning digest of Hacker News stories to Telegram.

    python digest.py --dry-run   print today's digest, send nothing
    python digest.py --sample    the same with saved stories, works offline
    python digest.py --keywords  see which keywords find stories today
    python digest.py --chat-id   find the chat ID for your bot
    python digest.py             send it (needs TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)
"""

import argparse
import getpass
import html
import http.client
import json
import os
import re
import sys
import time
import tomllib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = Path(__file__).parent
STATE = ROOT / "state" / "seen.json"
HN_API = "https://hacker-news.firebaseio.com/v0"
HN_ITEM = "https://news.ycombinator.com/item?id={}"
TELEGRAM_API = "https://api.telegram.org/bot{}/{}"
ATTEMPTS = 4
HINTS = {  # what to do about the usual Telegram answers
    "Unauthorized": "The bot token is wrong. Copy it again from @BotFather.",
    "Not Found": "The bot token is incomplete. Copy it again from @BotFather.",
    "chat not found": "Check the chat ID, and send your bot a message first.",
    "bot was blocked": "Unblock the bot in Telegram.",
}
MAX_STORIES = 20  # keeps the message under the Telegram limit of 4096 characters
SETTINGS = {
    "topics", "mute", "max_per_topic", "top_picks", "scan", "remember_days", "timezone",
    "earliest_hour",
}  # fmt: skip


class DigestError(Exception):
    """A problem the user can act on, shown without a traceback."""


# --- HTTP -------------------------------------------------------------------


def request_json(url, payload=None, sleep=time.sleep):
    """GET url, or POST payload to it as JSON, retrying temporary failures.

    A dropped connection is retried only for GET: after a POST we cannot tell
    whether the message arrived, and sending the digest twice is worse.
    """
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"} if data else {}
    for attempt in range(1, ATTEMPTS + 1):
        wait = 2**attempt
        try:
            req = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            body = _json_or_empty(error)
            reason = body.get("description") or f"HTTP {error.code}"
            hint = next((tip for text, tip in HINTS.items() if text in reason), "")
            reason += hint and f". {hint}"
            temporary = error.code == 429 or error.code >= 500
            wait = body.get("parameters", {}).get("retry_after", wait)
        except (OSError, http.client.HTTPException, json.JSONDecodeError) as error:
            reason = str(getattr(error, "reason", error)) or type(error).__name__
            temporary = data is None
        if not temporary or attempt == ATTEMPTS:
            # Name only the host: a Telegram URL contains the bot token.
            raise DigestError(f"{urlsplit(url).hostname}: {reason}")
        sleep(wait)


def _json_or_empty(response):
    try:
        return json.load(response)
    except (OSError, ValueError):
        return {}


# --- Picking stories --------------------------------------------------------


def fetch_item(item_id):
    """Return one story, or None: one broken story must not stop the whole digest."""
    try:
        return request_json(f"{HN_API}/item/{item_id}.json")
    except DigestError as error:
        print(f"Skipped story {item_id}: {error}", file=sys.stderr)
        return None


def fetch_stories(count):
    """Return the top stories in front-page order."""
    ids = request_json(f"{HN_API}/topstories.json")[:count]
    with ThreadPoolExecutor(max_workers=20) as pool:
        items = list(pool.map(fetch_item, ids))
    if ids and items.count(None) == len(items):
        raise DigestError("Hacker News did not return any story.")
    return [
        item
        for item in items
        if item
        and item.get("type") == "story"
        and item.get("title")
        and not item.get("dead")
        and not item.get("deleted")
    ]


def keyword_pattern(keywords):
    """Match any keyword as a whole word, ignoring case, with an optional plural s."""
    if not keywords:
        return None
    words = "|".join(re.escape(k) for k in sorted(keywords, key=len, reverse=True))
    words = words.replace(r"\ ", "[ -]")  # "open source" also finds "open-source"
    return re.compile(rf"(?<!\w)(?:{words})s?(?!\w)", re.IGNORECASE)


def find_topic(title, patterns):
    """Return the first topic with a keyword in the title, or None."""
    return next((topic for topic, p in patterns.items() if p and p.search(title)), None)


def pick(stories, config, seen):
    """Split unseen stories into ({topic: best matches}, highest-placed other stories)."""
    patterns = {topic: keyword_pattern(words) for topic, words in config["topics"].items()}
    by_topic = {topic: [] for topic in patterns}
    mute = keyword_pattern(config["mute"])
    others = []
    links = set()
    for story in stories:
        link = story.get("url", story["id"])  # the same link is sometimes posted twice
        if str(story["id"]) in seen or link in links:
            continue
        if mute and mute.search(story["title"]):
            continue
        links.add(link)
        topic = find_topic(story["title"], patterns)
        (by_topic[topic] if topic else others).append(story)
    for topic, matches in by_topic.items():
        matches.sort(key=lambda s: s.get("score", 0), reverse=True)
        by_topic[topic] = matches[: config["max_per_topic"]]
    return by_topic, others[: config["top_picks"]]


# --- Formatting -------------------------------------------------------------


def plural(count, word):
    return f"{count:,} {word}" + ("" if count == 1 else "s")


def story_html(number, story):
    discussion = HN_ITEM.format(story["id"])
    url = story.get("url") or discussion  # Ask HN posts have no url
    site = (urlsplit(url).hostname or "").removeprefix("www.")
    comments = plural(story.get("descendants", 0), "comment")
    return (
        f'{number}. <a href="{html.escape(url)}">{html.escape(story["title"])}</a>\n'
        f"{plural(story.get('score', 0), 'point')} · "
        f'<a href="{discussion}">{comments}</a> · {html.escape(site)}'
    )


def build_message(by_topic, picks, today):
    """Return the digest as Telegram HTML."""
    blocks = [f"<b>Morning Tech Digest</b>\n{today:%A}, {today.day} {today:%B %Y}"]
    number = 1
    for heading, stories in [*by_topic.items(), ("Also on the front page", picks)]:
        for position, story in enumerate(stories):
            block = story_html(number, story)
            blocks.append(f"<b>{html.escape(heading)}</b>\n\n{block}" if position == 0 else block)
            number += 1
    if number == 1:
        blocks.append("No new stories matched your topics today.")
    return "\n\n".join(blocks)


def to_plain_text(message):
    """Show Telegram HTML as text for the terminal, with story links written out."""
    message = re.sub(r'(\d+\. )<a href="([^"]*)">(.*?)</a>', r"\1\3\n\2", message)
    return html.unescape(re.sub(r"<[^>]+>", "", message))


def write_summary(message):
    """Show the digest on the page of the GitHub Actions run."""
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as summary:
            summary.write("<p>" + message.replace("\n", "<br>\n") + "</p>\n")


# --- Remembering what was sent ----------------------------------------------


def load_seen(path, today, days):
    """Return {story id: date sent}, without entries older than the given days."""
    if not path.exists():
        return {}
    cutoff = today - timedelta(days=days)
    try:
        seen = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        print(f"{path.name} is damaged, starting with an empty memory.", file=sys.stderr)
        return {}
    return {i: sent for i, sent in seen.items() if date.fromisoformat(sent) >= cutoff}


def save_seen(path, seen, stories, today):
    seen = seen | {str(story["id"]): today.isoformat() for story in stories}
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(seen, indent=2, sort_keys=True) + "\n", encoding="utf-8")


# --- Telegram ---------------------------------------------------------------


def send(token, chat_id, message):
    request_json(
        TELEGRAM_API.format(token, "sendMessage"),
        {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
            "link_preview_options": {"is_disabled": True},
            "disable_notification": True,  # it may arrive at night
        },
    )


def find_chats(token):
    """Return {chat id: name} for everyone who has messaged the bot recently."""
    updates = request_json(TELEGRAM_API.format(token, "getUpdates"))["result"]
    chats = [u["message"]["chat"] for u in updates if "message" in u]
    return {c["id"]: c.get("title") or c.get("first_name") for c in chats}


def print_chat_id():
    token = os.environ.get("TELEGRAM_BOT_TOKEN") or getpass.getpass(
        "Bot token (hidden while you paste): "
    )
    chats = find_chats(token.strip())
    if not chats:
        raise DigestError("No messages yet. Send your bot any message in Telegram, then retry.")
    for chat_id, name in chats.items():
        print(f"{chat_id}  {name}")


# --- Command line -----------------------------------------------------------


def load_config(path):
    try:
        config = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        raise DigestError(f"{path.name} cannot be read: {error}") from None
    missing = SETTINGS - config.keys()
    unknown = config.keys() - SETTINGS
    if missing or unknown:
        problems = [f"missing {name}" for name in sorted(missing)]
        problems += [f"unknown {name}" for name in sorted(unknown)]
        raise DigestError(f"{path.name}: {', '.join(problems)}")
    most = len(config["topics"]) * config["max_per_topic"] + config["top_picks"]
    if most > MAX_STORIES:
        raise DigestError(
            f"{path.name}: up to {most} stories do not fit in one Telegram message. "
            f"Lower max_per_topic or top_picks to stay at {MAX_STORIES} or fewer."
        )
    return config


def current_time(timezone):
    try:
        return datetime.now(ZoneInfo(timezone))
    except ZoneInfoNotFoundError:  # Windows has no time zone database by default
        return datetime.now()


def load_sample():
    """Return the date and the stories saved in data/sample.json."""
    sample = json.loads((ROOT / "data" / "sample.json").read_text(encoding="utf-8"))
    return date.fromisoformat(sample["date"]), sample["stories"]


def preview_sample(config):
    today, stories = load_sample()
    by_topic, picks = pick(stories[: config["scan"]], config, seen={})
    print(to_plain_text(build_message(by_topic, picks, today)))


def count_keywords(stories, config):
    """Return {topic: {keyword: number of titles with it}}, most useful keywords first."""
    counts = {}
    for topic, words in config["topics"].items():
        hits = {}
        for word in words:
            pattern = keyword_pattern([word])
            hits[word] = sum(1 for story in stories if pattern.search(story["title"]))
        counts[topic] = dict(sorted(hits.items(), key=lambda item: item[1], reverse=True))
    return counts


def print_keywords(stories, config):
    for topic, hits in count_keywords(stories, config).items():
        print(f"\n{topic}")
        for word, count in hits.items():
            print(f"{count:4}  {word}")


def is_due(now, seen, earliest_hour):
    """Say whether a scheduled run should send: not at night, and not twice on one day."""
    return now.hour >= earliest_hour and now.date().isoformat() not in seen.values()


def run(dry_run, config, state_path):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not dry_run and not (token and chat_id):
        raise DigestError(
            "TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must both be set. "
            "See the README, or use --dry-run."
        )

    today = current_time(config["timezone"]).date()
    seen = load_seen(state_path, today, config["remember_days"])
    front_page = fetch_stories(config["scan"])
    by_topic, picks = pick(front_page, config, seen)
    message = build_message(by_topic, picks, today)
    write_summary(message)

    if dry_run:
        print(to_plain_text(message))
        return
    send(token, chat_id, message)
    matches = [story for stories in by_topic.values() for story in stories]
    save_seen(state_path, seen, matches + picks, today)
    print(
        f"Stories checked: {len(front_page)}. "
        f"Sent {len(matches)} matching and {len(picks)} other."
    )


def main():
    parser = argparse.ArgumentParser(description="Send a Hacker News digest to Telegram.")
    parser.add_argument("--dry-run", action="store_true", help="print the digest, send nothing")
    parser.add_argument("--chat-id", action="store_true", help="find the chat ID for your bot")
    parser.add_argument("--keywords", action="store_true", help="count how often each one hits")
    parser.add_argument("--due", action="store_true", help="say if it is time to send today")
    parser.add_argument("--sample", action="store_true", help="preview saved stories, offline")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # titles can break older Windows consoles
    try:
        if args.chat_id:
            print_chat_id()
            return
        config = load_config(ROOT / "config.toml")
        if args.keywords:
            stories = load_sample()[1] if args.sample else fetch_stories(config["scan"])
            print_keywords(stories[: config["scan"]], config)
        elif args.sample:
            preview_sample(config)
        elif args.due:
            now = current_time(config["timezone"])
            seen = load_seen(STATE, now.date(), config["remember_days"])
            print("due=" + str(is_due(now, seen, config["earliest_hour"])).lower())
        else:
            run(args.dry_run, config, STATE)
    except DigestError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
