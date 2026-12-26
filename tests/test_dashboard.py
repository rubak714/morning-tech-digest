import pytest

import dashboard
import digest

CONFIG = digest.load_config(digest.ROOT / "config.toml")
DAY, STORIES = digest.load_sample()


@pytest.fixture(scope="module")
def page():
    return dashboard.build_page(STORIES[:150], CONFIG, DAY)


def test_tiles_show_the_counts(page):
    assert "<p>Stories read</p><b>150</b>" in page
    assert "<p>Topics with news</p><b>3 of 4</b>" in page
