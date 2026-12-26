import re
import subprocess

import digest

TOKEN = re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b")  # the shape of a Telegram bot token


def test_the_pattern_recognises_a_token():
    assert TOKEN.search("bot" + " 123456789:" + "A" * 35)


def test_no_bot_token_in_the_repository():
    files = subprocess.run(
        ["git", "ls-files", "-z"], cwd=digest.ROOT, capture_output=True, text=True, check=True
    ).stdout.split("\0")
    leaks = [
        name
        for name in filter(None, files)
        if TOKEN.search((digest.ROOT / name).read_text(encoding="utf-8", errors="ignore"))
    ]
    assert leaks == []
