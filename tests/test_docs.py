"""Follow every link inside the repository, so that no reader lands on nothing."""

import re

import pytest

import digest

PAGES = sorted([*digest.ROOT.glob("*.md"), *digest.ROOT.glob("docs/*.md")])


def anchors(page):
    """Return the jump targets that GitHub makes from the headings."""
    headings = re.findall(r"^#+ (.+)$", page.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return {re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-") for h in headings}


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.name)
def test_links_lead_somewhere(page):
    text = re.sub(r"```.*?```", "", page.read_text(encoding="utf-8"), flags=re.DOTALL)
    for link in re.findall(r"\]\(([^)]+)\)|href=\"([^\"]+)\"", text):
        link = link[0] or link[1]
        if link.startswith("http"):
            continue
        path, _, anchor = link.partition("#")
        target = (page.parent / path).resolve() if path else page
        assert target.exists(), f"{link} is missing"
        if anchor:
            assert anchor in anchors(target), f"{link} jumps nowhere"
