"""Draw a dashboard of today's front page as one HTML file, without any library.

    python dashboard.py            today's stories
    python dashboard.py --sample   saved stories, works offline
"""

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


def build_page(front_page, config, today):
    everything = config | {"max_per_topic": len(front_page)}
    matched, _ = digest.pick(front_page, everything, seen={})
    sent, _ = digest.pick(front_page, config, seen={})
    cards = tiles(front_page, matched, sent)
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
        today = digest.current_date(config["timezone"])
        front_page = digest.fetch_stories(config["scan"])
    OUTPUT.write_text(build_page(front_page, config, today), encoding="utf-8")
    print(f"Open {OUTPUT}")


if __name__ == "__main__":
    try:
        main()
    except digest.DigestError as error:
        sys.exit(f"Error: {error}")
