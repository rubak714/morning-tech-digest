"""Send a morning digest of Hacker News stories to Telegram.

    python digest.py --dry-run   print today's digest, send nothing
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
HN_API = "https://hacker-news.firebaseio.com/v0"
HN_ITEM = "https://news.ycombinator.com/item?id={}"
TELEGRAM_API = "https://api.telegram.org/bot{}/{}"
TELEGRAM_LIMIT = 4096  # characters per message
ATTEMPTS = 4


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
        body = json.load(response)
    except (OSError, ValueError):
        return {}
    return body if isinstance(body, dict) else {}


# --- Picking stories --------------------------------------------------------


def fetch_stories(count):
    """Return the top stories in front-page order."""
    ids = request_json(f"{HN_API}/topstories.json")[:count]
    with ThreadPoolExecutor(max_workers=20) as pool:
        items = pool.map(lambda i: request_json(f"{HN_API}/item/{i}.json"), ids)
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
    return re.compile(rf"(?<!\w)(?:{words})s?(?!\w)", re.IGNORECASE)


def pick(stories, config, seen):
    """Split unseen stories into (keyword matches by score, other top stories)."""
    pattern = keyword_pattern(config["keywords"])
    matches, others = [], []
    for story in stories:
        if str(story["id"]) in seen:
            continue
        hit = pattern and pattern.search(story["title"])
        (matches if hit else others).append(story)
    matches.sort(key=lambda s: s.get("score", 0), reverse=True)
    return matches[: config["max_matches"]], others[: config["top_picks"]]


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


def build_blocks(matches, picks, today):
    """Return the digest as blocks of Telegram HTML that must not be cut in half."""
    blocks = [f"<b>Morning Tech Digest</b>\n{today:%A}, {today.day} {today:%B %Y}"]
    number = 1
    for heading, stories in (("Your topics", matches), ("Also on the front page", picks)):
        for position, story in enumerate(stories):
            block = story_html(number, story)
            blocks.append(f"<b>{heading}</b>\n\n{block}" if position == 0 else block)
            number += 1
    if number == 1:
        blocks.append("No new stories matched your topics today.")
    return blocks


def split_messages(blocks, limit=TELEGRAM_LIMIT):
    """Join blocks into as few messages as possible, each within the limit."""
    messages = []
    for block in blocks:
        if messages and len(messages[-1]) + 2 + len(block) <= limit:
            messages[-1] += "\n\n" + block
        else:
            messages.append(block)
    return messages


def to_plain_text(message):
    """Show Telegram HTML as text for the terminal, with story links written out."""
    message = re.sub(r'(\d+\. )<a href="([^"]*)">(.*?)</a>', r"\1\3\n\2", message)
    return html.unescape(re.sub(r"<[^>]+>", "", message))


# --- Remembering what was sent ----------------------------------------------


def load_seen(path, today, days):
    """Return {story id: date sent}, without entries older than the given days."""
    if not path.exists():
        return {}
    cutoff = today - timedelta(days=days)
    seen = json.loads(path.read_text(encoding="utf-8"))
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
        },
    )


def find_chats(token):
    """Return {chat id: name} for everyone who has messaged the bot recently."""
    updates = request_json(TELEGRAM_API.format(token, "getUpdates"))["result"]
    chats = [u["message"]["chat"] for u in updates if "message" in u]
    return {c["id"]: c.get("title") or c.get("first_name") or "unnamed" for c in chats}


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


def current_date(timezone):
    try:
        return datetime.now(ZoneInfo(timezone)).date()
    except ZoneInfoNotFoundError:  # Windows has no time zone database by default
        return date.today()


def run(dry_run, config, state_path):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not dry_run and not (token and chat_id):
        raise DigestError(
            "TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must both be set. "
            "See the README, or use --dry-run."
        )

    today = current_date(config["timezone"])
    seen = load_seen(state_path, today, config["remember_days"])
    stories = fetch_stories(config["scan"])
    matches, picks = pick(stories, config, seen)
    messages = split_messages(build_blocks(matches, picks, today))

    if dry_run:
        print("\n\n".join(to_plain_text(m) for m in messages))
        return
    for message in messages:
        send(token, chat_id, message)
    save_seen(state_path, seen, matches + picks, today)
    print(
        f"Stories checked: {len(stories)}. "
        f"Sent {len(matches)} matching and {len(picks)} other."
    )


def main():
    parser = argparse.ArgumentParser(description="Send a Hacker News digest to Telegram.")
    parser.add_argument("--dry-run", action="store_true", help="print the digest, send nothing")
    parser.add_argument("--chat-id", action="store_true", help="find the chat ID for your bot")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # titles can break older Windows consoles
    try:
        if args.chat_id:
            print_chat_id()
        else:
            config = tomllib.loads((ROOT / "config.toml").read_text(encoding="utf-8"))
            run(args.dry_run, config, ROOT / "state" / "seen.json")
    except DigestError as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
