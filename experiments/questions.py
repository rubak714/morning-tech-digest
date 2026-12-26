"""Ask the saved stories a few questions, so that the settings rest on numbers.

    python experiments/questions.py           print the answers
    python experiments/questions.py --write   put them into docs/EXPERIMENTS.md
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
import digest  # noqa: E402

PAGE = ROOT / "docs" / "EXPERIMENTS.md"
CONFIG = digest.load_config(ROOT / "config.toml")
STORIES = digest.load_sample()[1]
WORDS = [word for words in CONFIG["topics"].values() for word in words]


def table(header, rows):
    lines = [header, ["---"] * len(header), *rows]
    return "\n".join("| " + " | ".join(str(cell) for cell in line) + " |" for line in lines)


def whole_words():
    """Does it matter whether a keyword may sit inside another word?"""
    pattern = digest.keyword_pattern(WORDS)
    whole = [s for s in STORIES if pattern.search(s["title"])]
    titles = {s["id"]: s["title"].lower().replace("-", " ") for s in STORIES}
    anywhere = [s for s in STORIES if any(w.lower() in titles[s["id"]] for w in WORDS)]
    extra = len(anywhere) - len(whole)
    return table(
        ["Way of searching", "Stories found", "Keyword only inside another word"],
        [
            ["anywhere in the title", len(anywhere), f"{extra} ({extra / len(anywhere):.0%})"],
            ["whole words only", len(whole), 0],
        ],
    )


def count_matches(stories):
    """Return {topic: number of matching stories}, without any limit."""
    by_topic, _ = digest.pick(stories, CONFIG | {"max_per_topic": len(stories)}, seen={})
    return {topic: len(matches) for topic, matches in by_topic.items()}


def depth():
    """How many of the top stories are worth reading?"""
    rows = []
    for scan in (30, 60, 100, 150, 300, 500):
        counts = count_matches(STORIES[:scan])
        sent = sum(min(n, CONFIG["max_per_topic"]) for n in counts.values())
        label = f"**{scan}** (used)" if scan == CONFIG["scan"] else scan
        rows.append([label, *counts.values(), sent])
    return table(["Stories read", *CONFIG["topics"], "Topic stories in the digest"], rows)


def crowding():
    """What happens when the best stories win, no matter which topic they belong to?"""
    front_page = STORIES[: CONFIG["scan"]]
    grouped, _ = digest.pick(front_page, CONFIG, seen={})
    places = sum(len(stories) for stories in grouped.values())
    everything, _ = digest.pick(front_page, CONFIG | {"max_per_topic": len(STORIES)}, seen={})
    ranked = sorted(
        ((story["score"], topic) for topic, stories in everything.items() for story in stories),
        reverse=True,
    )
    winners = [topic for _, topic in ranked[:places]]
    return table(
        ["Topic", f"Best {places} by points", f"At most {CONFIG['max_per_topic']} per topic"],
        [[topic, winners.count(topic), len(stories)] for topic, stories in grouped.items()],
    )


ANSWERS = {"whole-words": whole_words, "depth": depth, "crowding": crowding}


def fill(page):
    """Replace the text between the markers of every answer."""
    for name, answer in ANSWERS.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        before, rest = page.split(start)
        after = rest.split(end)[1]
        page = f"{before}{start}\n{answer()}\n{end}{after}"
    return page


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if "--write" in sys.argv:
        PAGE.write_text(fill(PAGE.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        for name, answer in ANSWERS.items():
            print(f"{name}\n\n{answer()}\n")
