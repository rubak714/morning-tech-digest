"""Draw the README badges as files, so that no picture depends on another website."""

from html import escape
from pathlib import Path

OUT = Path(__file__).parent.parent / "docs" / "badges"
BADGES = {
    "python": ("Python", "3.11 to 3.13", "#3776ab"),
    "actions": ("runs on", "GitHub Actions", "#1f6feb"),
    "telegram": ("message", "Telegram bot", "#0369a1"),
    "hackernews": ("news", "Hacker News", "#c2410c"),
    "libraries": ("extra libraries", "0", "#be185d"),
    "license": ("license", "MIT", "#6d28d9"),
}


def badge(name: str, value: str, colour: str) -> str:
    left, right = (round(len(text) * 6.8) + 20 for text in (name, value))
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{left + right}" height="24" role="img" '
        f'aria-label="{escape(name)}: {escape(value)}">'
        f'<rect width="{left + right}" height="24" rx="5" fill="{colour}"/>'
        f'<path d="M5 0H{left}V24H5a5 5 0 0 1-5-5V5a5 5 0 0 1 5-5z" fill="#334155"/>'
        '<g fill="#fff" font-family="Verdana,DejaVu Sans,sans-serif" font-size="11" '
        'text-anchor="middle">'
        f'<text x="{left / 2}" y="16">{escape(name)}</text>'
        f'<text x="{left + right / 2}" y="16" font-weight="bold">{escape(value)}</text></g></svg>\n'
    )


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for file, (name, value, colour) in BADGES.items():
        (OUT / f"{file}.svg").write_text(badge(name, value, colour), encoding="utf-8")
