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


def test_titles_cannot_break_the_page():
    evil = {"id": 1, "title": "<script>AI</script>", "score": 5, "url": 'https://x.com/"><b>'}
    page = dashboard.build_page([evil], CONFIG, DAY)
    assert "<script>" not in page
    assert '"><b>' not in page


def test_empty_front_page_topics_do_not_crash():
    boring = {"id": 1, "title": "Boats", "score": 5}
    assert "Boats" in dashboard.build_page([boring], CONFIG, DAY)
