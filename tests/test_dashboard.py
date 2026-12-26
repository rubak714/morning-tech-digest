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


def test_topic_bar_separates_sent_and_left_out(page):
    assert "🤖 AI: 3 in the digest" in page
    assert "🤖 AI: 23 left out" in page


def test_keyword_bars_leave_out_words_without_a_story(page):
    assert "<span>LLM</span>" in page
    assert "<span>Kubernetes</span>" not in page


def test_every_matching_story_is_one_dot(page):
    everything = CONFIG | {"max_per_topic": 150}
    matched, _ = digest.pick(STORIES[:150], everything, seen={})
    assert page.count("<circle") == sum(map(len, matched.values()))
