"""Draw a dashboard of today's front page as one HTML file, without any library.

    python dashboard.py            today's stories
    python dashboard.py --sample   saved stories, works offline
"""

import html
import math
import sys

import digest

OUTPUT = digest.ROOT / "dashboard.html"
STYLE = """
:root { color-scheme: light dark; --page: #f4f6fb; --card: #ffffff; --ink: #191919; --soft: #5f6470;
  --line: #e3e6ee; --c1: #257de0; --c2: #f47230; --c3: #00b894; --c4: #f2a600; --rest: #b9bec9; }
@media (prefers-color-scheme: dark) { :root { --page: #101114; --card: #191919; --ink: #efefef;
  --soft: #a3a6ad; --line: #303236; --c1: #338ced; --c2: #e76624; --c3: #00a888; --c4: #d28e05;
  --rest: #5a5e68; } }
* { box-sizing: border-box; }
body { margin: 0; padding: 28px; background: var(--page); color: var(--ink);
  font: 15px/1.45 "Segoe UI", system-ui, Helvetica, Arial, sans-serif; }
main { max-width: 1180px; margin: auto; display: grid; gap: 16px;
  grid-template-columns: repeat(4, minmax(0, 1fr)); }
header { grid-column: 1 / -1; }
h1 { margin: 0; font-size: 26px; }
h2 { margin: 0 0 4px; font-size: 16px; }
p { margin: 0; color: var(--soft); }
section { background: var(--card); border: 1px solid var(--line); border-radius: 14px;
  padding: 18px 20px; }
.tile b { display: block; font-size: 38px; line-height: 1.2; }
.half { grid-column: span 2; }
.wide { grid-column: 1 / -1; }
.row { display: grid; grid-template-columns: 190px 1fr; align-items: center; gap: 12px;
  margin-top: 12px; }
.bar { display: flex; align-items: center; gap: 2px; padding-right: 34px; }
.bar i { height: 20px; }
.bar i:last-of-type { border-radius: 0 4px 4px 0; }
.bar em { font-style: normal; font-weight: 600; margin-left: 6px; }
.c1 { --hue: var(--c1); } .c2 { --hue: var(--c2); }
.c3 { --hue: var(--c3); } .c4 { --hue: var(--c4); }
.in { background: var(--hue, var(--soft)); }
.out { background: color-mix(in srgb, var(--hue, var(--soft)) 35%, var(--card)); }
.tight .row { margin-top: 5px; grid-template-columns: 120px 1fr; }
.tight .bar i { height: 14px; }
svg { width: 100%; margin-top: 8px; }
svg line { stroke: var(--line); }
svg text { fill: var(--soft); font-size: 13px; }
svg .name { fill: var(--ink); font-size: 14px; }
svg circle { stroke: var(--card); stroke-width: 2; }
svg .in { fill: var(--hue, var(--soft)); }
svg .out { fill: color-mix(in srgb, var(--hue, var(--soft)) 35%, var(--card)); }
.cards { display: grid; gap: 14px; margin-top: 14px;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); }
.card { border-top: 5px solid var(--hue, var(--rest)); border-radius: 8px;
  background: var(--page); padding: 12px 14px; }
h3 { margin: 0 0 8px; font-size: 15px; }
ol { margin: 0; padding-left: 18px; }
li { margin-bottom: 9px; }
small { color: var(--soft); }
a { color: inherit; }
.legend { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 10px; color: var(--soft); }
.legend i { display: inline-block; width: 11px; height: 11px; border-radius: 3px;
  margin-right: 6px; }
@media (max-width: 760px) { main { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .half { grid-column: 1 / -1; } }
"""


def tile(label, value, note):
    return f'<section class="tile"><p>{label}</p><b>{value}</b><p>{note}</p></section>'


def tiles(front_page, matched, sent):
    found = sum(map(len, matched.values()))
    chosen = sum(map(len, sent.values()))
    busy = sum(1 for stories in matched.values() if stories)
    return [
        tile("Stories read", len(front_page), "from the top of Hacker News"),
        tile("On my topics", found, f"{found / len(front_page):.0%} of what was read"),
        tile("Topics with news", f"{busy} of {len(matched)}", "today"),
        tile("Topic stories in the digest", chosen, "at most a few per topic"),
    ]


def legend(*entries):
    keys = "".join(f"<span><i class={css}></i>{text}</span>" for css, text in entries)
    return f'<div class="legend">{keys}</div>'


def topic_bars(matched, sent):
    """One bar per topic: the strong part is in the digest, the pale part was left out."""
    most = max(1, *map(len, matched.values()))
    rows = []
    for number, (topic, stories) in enumerate(matched.items(), start=1):
        name, chosen, left = html.escape(topic), len(sent[topic]), len(stories) - len(sent[topic])
        parts = "".join(
            f'<i class="{css}" style="width:{count / most:.1%}" title="{name}: {count} {what}"></i>'
            for css, count, what in (("in", chosen, "in the digest"), ("out", left, "left out"))
            if count
        )
        rows.append(
            f'<div class="row c{number}"><span>{name}</span>'
            f'<div class="bar">{parts}<em>{len(stories)}</em></div></div>'
        )
    key = legend(("in", "in the digest"), ("out", "left out"))
    return (
        '<section class="half"><h2>What each topic found</h2>'
        f"<p>Stories per topic among today's top stories</p>{key}"
        + "".join(rows)
        + "</section>"
    )


def keyword_bars(front_page, config, limit=10):
    """The keywords that found the most stories, in the colour of their topic."""
    hits = [
        (count, word, number)
        for number, words in enumerate(digest.count_keywords(front_page, config).values(), 1)
        for word, count in words.items()
        if count
    ]
    hits.sort(key=lambda hit: -hit[0])
    most = hits[0][0] if hits else 1
    rows = "".join(
        f'<div class="row c{number}"><span>{html.escape(word)}</span><div class="bar">'
        f'<i class="in" style="width:{count / most:.1%}"></i><em>{count}</em></div></div>'
        for count, word, number in hits[:limit]
    )
    return (
        '<section class="half tight"><h2>Keywords that did the work</h2>'
        f"<p>Titles with each word, in the colour of its topic</p>{rows}</section>"
    )


def points_plot(matched, sent):
    """One dot per matching story. Points grow so fast that the scale has to be logarithmic."""
    left, right, row, top = 215, 1080, 44, 20
    bottom = top + row * len(matched)

    def x(points):
        return left + (right - left) * math.log10(min(max(points, 1), 10_000)) / 4

    marks = [
        f'<line x1="{x(tick)}" x2="{x(tick)}" y1="{top}" y2="{bottom}"/>'
        f'<text x="{x(tick)}" y="{bottom + 20}" text-anchor="middle">{tick:,}</text>'
        for tick in (1, 10, 100, 1_000, 10_000)
    ]
    for number, (topic, stories) in enumerate(matched.items(), start=1):
        y = top + row * (number - 0.5)
        marks.append(f'<text class="name" x="0" y="{y + 5}">{html.escape(topic)}</text>')
        for story in reversed(stories):  # the best ones are drawn last, on top
            css = "in" if story in sent[topic] else "out"
            title = html.escape(f"{story['title']} ({digest.plural(story['score'], 'point')})")
            marks.append(
                f'<circle class="c{number} {css}" cx="{x(story["score"]):.1f}" cy="{y}" r="7">'
                f"<title>{title}</title></circle>"
            )
    key = legend(("in", "in the digest"), ("out", "left out"))
    return (
        '<section class="wide"><h2>Points of every matching story</h2>'
        "<p>Each step to the right means ten times more points. Hover over a dot for its title.</p>"
        f'{key}<svg viewBox="0 0 1100 {bottom + 28}" role="img" '
        f'aria-label="Points of every matching story, by topic">{"".join(marks)}</svg></section>'
    )


def digest_cards(sent, picks):
    """The digest itself, with one coloured card per topic."""
    cards = []
    groups = [*sent.items(), ("Also on the front page", picks)]
    for number, (topic, stories) in enumerate(groups, start=1):
        items = ""
        for story in stories:
            link = html.escape(story.get("url") or digest.HN_ITEM.format(story["id"]))
            points = digest.plural(story["score"], "point")
            comments = digest.plural(story.get("descendants", 0), "comment")
            items += f'<li><a href="{link}">{html.escape(story["title"])}</a><br>'
            items += f"<small>{points}, {comments}</small></li>"
        if items:
            css = f"c{number}" if topic in sent else "rest"
            heading = f"<h3>{html.escape(topic)}</h3>"
            cards.append(f'<div class="card {css}">{heading}<ol>{items}</ol></div>')
    return (
        '<section class="wide"><h2>The digest</h2><p>What the Telegram message contains</p>'
        f'<div class="cards">{"".join(cards)}</div></section>'
    )


def build_page(front_page, config, today):
    everything = config | {"max_per_topic": len(front_page)}
    matched, _ = digest.pick(front_page, everything, seen={})
    sent, picks = digest.pick(front_page, config, seen={})
    cards = [
        *tiles(front_page, matched, sent),
        topic_bars(matched, sent),
        keyword_bars(front_page, config),
        points_plot(matched, sent),
        digest_cards(sent, picks),
    ]
    return f"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Morning Tech Digest</title>
<style>{STYLE}</style>
<main>
<header><h1>☕ Morning Tech Digest</h1><p>{today:%A}, {today.day} {today:%B %Y}</p></header>
{"".join(cards)}
</main>
</html>
"""


def main():
    config = digest.load_config(digest.ROOT / "config.toml")
    if "--sample" in sys.argv:
        today, stories = digest.load_sample()
        front_page = stories[: config["scan"]]
    else:
        today = digest.current_time(config["timezone"]).date()
        front_page = digest.fetch_stories(config["scan"])
    OUTPUT.write_text(build_page(front_page, config, today), encoding="utf-8")
    print(f"Open {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except digest.DigestError as error:
        sys.exit(f"Error: {error}")
