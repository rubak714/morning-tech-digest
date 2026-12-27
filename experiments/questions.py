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
PICTURE = ROOT / "docs" / "diagrams" / "nine-places.svg"
CONFIG = digest.load_config(ROOT / "config.toml")
STORIES = digest.load_sample()[1]
WORDS = [word for words in CONFIG["topics"].values() for word in words]


def table(header, rows):
    """Write an HTML table that is always 840 pixels wide, like all tables of this project."""
    first = 840 - (840 // len(header)) * (len(header) - 1)
    widths = [first] + [840 // len(header)] * (len(header) - 1)
    head = "".join(
        f'<th width="{w}" align="left">{text}</th>' for w, text in zip(widths, header, strict=True)
    )
    body = ["".join(f"<td>{cell}</td>" for cell in row) for row in rows]
    return "\n".join(["<table>", *(f"<tr>{row}</tr>" for row in [head, *body]), "</table>"])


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
        label = f"<b>{scan}</b> (used)" if scan == CONFIG["scan"] else scan
        rows.append([label, *counts.values(), sent])
    return table(["Stories read", *CONFIG["topics"], "In the digest"], rows)


def share_places():
    """Return {topic: (places if only points count, places with a limit per topic)}."""
    front_page = STORIES[: CONFIG["scan"]]
    grouped, _ = digest.pick(front_page, CONFIG, seen={})
    places = sum(len(stories) for stories in grouped.values())
    everything, _ = digest.pick(front_page, CONFIG | {"max_per_topic": len(STORIES)}, seen={})
    ranked = sorted(
        ((story["score"], topic) for topic, stories in everything.items() for story in stories),
        reverse=True,
    )
    winners = [topic for _, topic in ranked[:places]]
    return {topic: (winners.count(topic), len(stories)) for topic, stories in grouped.items()}


def crowding():
    """What happens when the best stories win, no matter which topic they belong to?"""
    return table(
        ["Topic", "Only points count", f"At most {CONFIG['max_per_topic']} per topic"],
        [[topic, *places] for topic, places in share_places().items()],
    )


def draw_places():
    """Draw the same answer as a picture: one box for every place in the digest."""
    colours = ("#257de0", "#f47230", "#00b894", "#f2a600")
    shares = share_places()
    parts = []
    for row, label in enumerate(("Only points count", "Three places per topic")):
        y = 24 + row * 74
        parts.append(f'<text x="24" y="{y + 32}" font-weight="700">{label}</text>')
        x = 236
        for colour, places in zip(colours, shares.values(), strict=True):
            for _ in range(places[row]):
                box = f'<rect x="{x}" y="{y}" width="56" height="52" rx="9" fill="{colour}"/>'
                parts.append(box)
                x += 64
    x = 236
    for colour, topic in zip(colours, shares, strict=True):
        parts.append(f'<rect x="{x}" y="180" width="14" height="14" rx="4" fill="{colour}"/>')
        name = topic.split(" ", 1)[1]
        parts.append(f'<text x="{x + 21}" y="192" font-size="14">{name}</text>')
        x += 48 + len(name) * 7.4
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 216" role="img" '
        'aria-label="Who gets the places in the digest" font-size="16" fill="#0f172a" '
        'font-family="Segoe UI, Helvetica, Arial, sans-serif">'
        '<rect width="840" height="216" rx="16" fill="#f8fafc" stroke="#cbd5e1"/>'
        + "".join(parts)
        + "</svg>\n"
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
        PICTURE.write_text(draw_places(), encoding="utf-8")
        PAGE.write_text(fill(PAGE.read_text(encoding="utf-8")), encoding="utf-8")
    else:
        for name, answer in ANSWERS.items():
            print(f"{name}\n\n{answer()}\n")
