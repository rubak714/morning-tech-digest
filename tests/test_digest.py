import io
import json
import urllib.error
from datetime import date

import pytest

import digest

TODAY = date(2026, 1, 5)
CONFIG = {
    "topics": {"AI": ["AI", "LLM", "machine learning"], "Code": ["C++"]},
    "mute": ["crypto"],
    "max_per_topic": 2,
    "top_picks": 1,
    "scan": 50,
    "remember_days": 30,
    "timezone": "Europe/Berlin",
}


def story(id, title="A story", **extra):
    return {"id": id, "type": "story", "title": title, "score": 10, "descendants": 2,
            "url": f"https://www.example.com/{id}"} | extra


def http_error(code, body=None):
    return urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(json.dumps(body or {}).encode()))


@pytest.fixture
def network(monkeypatch):
    """Replace urlopen with a list of replies: a value is returned, an exception raised."""
    replies, calls = [], []

    def urlopen(request, timeout):
        calls.append(request)
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return io.BytesIO(json.dumps(reply).encode())

    monkeypatch.setattr(digest.urllib.request, "urlopen", urlopen)
    return replies, calls


@pytest.mark.parametrize("title, expected", [
    ("New AI model", True),
    ("ai: a history", True),
    ("They said no", False),
    ("Running LLMs at home", True),
    ("Modern C++ tips", True),
    ("Machine Learning for all", True),
    ("A machine-learning course", True),
    ("A machine for learning", False),
])
def test_keywords_match_whole_words(title, expected):
    pattern = digest.keyword_pattern(["AI", "LLM", "C++", "machine learning"])
    assert bool(pattern.search(title)) is expected


def test_pick_ranks_matches_limits_both_lists_and_skips_seen():
    stories = [story(1, "Boats"), story(2, "AI one", score=5), story(3, "AI two", score=90),
               story(4, "AI three", score=50), story(5, "AI sent", score=999), story(6, "Cars")]
    by_topic, picks = digest.pick(stories, CONFIG, {"5": "2026-01-04"})
    assert [s["id"] for s in by_topic["AI"]] == [3, 4]
    assert by_topic["Code"] == []
    assert [s["id"] for s in picks] == [1]


def test_empty_topic_still_sends_top_stories():
    config = CONFIG | {"topics": {"AI": []}}
    assert digest.pick([story(1)], config, {}) == ({"AI": []}, [story(1)])


def test_fetch_drops_jobs_dead_deleted_and_missing(monkeypatch):
    items = {1: story(1), 2: story(2, type="job"), 3: story(3, dead=True),
             4: {"id": 4, "type": "story", "deleted": True}, 5: None, 6: story(6)}

    def fake(url):
        return list(items) if "topstories" in url else items[int(url.split("/")[-1][:-5])]

    monkeypatch.setattr(digest, "request_json", fake)
    assert [s["id"] for s in digest.fetch_stories(6)] == [1, 6]


def test_title_and_url_are_escaped():
    text = digest.story_html(1, story(1, "<b> & co", url='https://x.com/?a=1&b="2"'))
    assert "&lt;b&gt; &amp; co" in text
    assert 'href="https://x.com/?a=1&amp;b=&quot;2&quot;"' in text


def test_ask_hn_links_to_discussion():
    ask = story(7)
    del ask["url"]
    assert digest.story_html(1, ask).count("item?id=7") == 2


def test_empty_digest_says_so():
    assert "No new stories" in digest.build_message({"AI": []}, [], TODAY)


def test_plain_text_has_links_and_no_tags():
    text = digest.to_plain_text(digest.story_html(1, story(1, "R&D")))
    assert text == "1. R&D\nhttps://www.example.com/1\n10 points · 2 comments · example.com"


def test_seen_round_trip_forgets_old_entries(tmp_path):
    path = tmp_path / "state" / "seen.json"
    digest.save_seen(path, {"1": "2025-11-01"}, [story(2)], TODAY)
    assert digest.load_seen(path, TODAY, 30) == {"2": "2026-01-05"}


def test_rate_limit_waits_as_long_as_telegram_asks(network):
    replies, _ = network
    replies += [http_error(429, {"parameters": {"retry_after": 7}}), {"ok": True}]
    waits = []
    assert digest.request_json("https://h/x", {"a": 1}, sleep=waits.append) == {"ok": True}
    assert waits == [7]


def test_dropped_connection_retries_get_but_not_post(network):
    replies, calls = network
    replies += [TimeoutError("slow"), [1]]
    assert digest.request_json("https://h/x", sleep=lambda _: None) == [1]
    replies.append(TimeoutError("slow"))
    with pytest.raises(digest.DigestError):
        digest.request_json("https://h/x", {"a": 1}, sleep=lambda _: None)
    assert len(calls) == 3


def test_errors_never_contain_the_token(network):
    network[0].append(http_error(401, {"description": "Unauthorized"}))
    with pytest.raises(digest.DigestError) as error:
        digest.send("123:SECRET", "1", "hi")
    assert "Unauthorized" in str(error.value)
    assert "SECRET" not in str(error.value)


@pytest.fixture
def secrets(monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "t")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "42")


def test_run_sends_once_then_remembers(monkeypatch, tmp_path, secrets):
    sent = []
    monkeypatch.setattr(digest, "fetch_stories", lambda n: [story(1, "AI news")])
    monkeypatch.setattr(digest, "send", lambda token, chat, text: sent.append(text))
    path = tmp_path / "seen.json"
    digest.run(False, CONFIG, path)
    digest.run(False, CONFIG, path)
    assert "AI news" in sent[0]
    assert "AI news" not in sent[1]


def test_failed_send_is_not_remembered(monkeypatch, tmp_path, secrets):
    def fail(*args):
        raise digest.DigestError("down")

    monkeypatch.setattr(digest, "fetch_stories", lambda n: [story(1)])
    monkeypatch.setattr(digest, "send", fail)
    with pytest.raises(digest.DigestError):
        digest.run(False, CONFIG, tmp_path / "seen.json")
    assert not (tmp_path / "seen.json").exists()


def test_dry_run_needs_no_secrets_and_saves_nothing(monkeypatch, tmp_path, capsys):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    monkeypatch.setattr(digest, "fetch_stories", lambda n: [story(1, "AI news")])
    digest.run(True, CONFIG, tmp_path / "seen.json")
    assert "AI news" in capsys.readouterr().out
    assert not (tmp_path / "seen.json").exists()


def test_missing_secrets_give_a_clear_error(monkeypatch, tmp_path):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN", raising=False)
    with pytest.raises(digest.DigestError, match="TELEGRAM_BOT_TOKEN"):
        digest.run(False, CONFIG, tmp_path / "seen.json")


def test_find_chats(monkeypatch):
    updates = {"result": [{"message": {"chat": {"id": 5, "first_name": "Sam"}}}, {"poll": {}}]}
    monkeypatch.setattr(digest, "request_json", lambda url: updates)
    assert digest.find_chats("t") == {5: "Sam"}


def shipped_config():
    return digest.load_config(digest.ROOT / "config.toml")


def test_shipped_keywords_find_ai_written_with_dots():
    title = "A New A.I. Find in a 1968 Photo"
    by_topic, _ = digest.pick([story(1, title)], shipped_config(), {})
    assert len(by_topic["🤖 AI"]) == 1


def test_story_goes_to_the_first_matching_topic():
    by_topic, _ = digest.pick([story(1, "AI writes C++")], CONFIG, {})
    assert (len(by_topic["AI"]), len(by_topic["Code"])) == (1, 0)


def test_message_has_a_heading_only_for_topics_with_stories():
    message = digest.build_message({"AI": [story(1)], "R&D": [], "Q&A": [story(2)]}, [], TODAY)
    assert "<b>AI</b>" in message and "<b>Q&amp;A</b>" in message
    assert "R&amp;D" not in message


def test_same_link_posted_twice_is_shown_once():
    twice = [story(1, "AI news", url="https://x.com/a"), story(2, "AI again", url="https://x.com/a")]
    by_topic, picks = digest.pick(twice, CONFIG, {})
    assert [s["id"] for s in by_topic["AI"] + picks] == [1]


def failing_items(broken):
    def fake(url):
        if "topstories" in url:
            return [1, 2]
        item_id = int(url.split("/")[-1][:-5])
        if item_id in broken:
            raise digest.DigestError("HTTP 500")
        return story(item_id)

    return fake


def test_one_broken_story_does_not_stop_the_digest(monkeypatch):
    monkeypatch.setattr(digest, "request_json", failing_items({1}))
    assert [s["id"] for s in digest.fetch_stories(2)] == [2]


def test_no_story_at_all_is_an_error(monkeypatch):
    monkeypatch.setattr(digest, "request_json", failing_items({1, 2}))
    with pytest.raises(digest.DigestError, match="did not return any story"):
        digest.fetch_stories(2)


def test_muted_words_win_over_topics():
    by_topic, picks = digest.pick([story(1, "AI for crypto"), story(2, "Crypto")], CONFIG, {})
    assert (by_topic["AI"], picks) == ([], [])


def write_config(tmp_path, change=lambda text: text):
    text = (digest.ROOT / "config.toml").read_text(encoding="utf-8")
    path = tmp_path / "config.toml"
    path.write_text(change(text), encoding="utf-8")
    return path


def test_typing_mistake_in_config_names_the_line(tmp_path):
    path = write_config(tmp_path, lambda t: t.replace('"Germany"]', '"Germany"'))
    with pytest.raises(digest.DigestError, match="config.toml cannot be read.*(line|end)"):
        digest.load_config(path)


def test_misspelled_setting_is_reported(tmp_path):
    path = write_config(tmp_path, lambda t: t.replace("top_picks", "top_pick"))
    with pytest.raises(digest.DigestError, match="missing top_picks, unknown top_pick"):
        digest.load_config(path)


def test_too_many_stories_for_one_message_are_refused(tmp_path):
    path = write_config(tmp_path, lambda t: t.replace("max_per_topic = 3", "max_per_topic = 9"))
    with pytest.raises(digest.DigestError, match="up to 39 stories do not fit"):
        digest.load_config(path)


def test_largest_allowed_digest_fits_in_one_message():
    long = {"title": "W" * 80, "score": 10_000, "descendants": 10_000}  # 80 is the HN title limit
    stories = [story(i, url=f"https://{'a' * 40}.com/{i}", **long) for i in range(20)]
    message = digest.build_message({"AI": stories}, [], TODAY)
    assert len(digest.re.sub("<[^>]+>", "", message)) <= 4096


def test_damaged_memory_does_not_stop_the_digest(tmp_path, capsys):
    path = tmp_path / "seen.json"
    path.write_text('{"1": "2026-01-', encoding="utf-8")
    assert digest.load_seen(path, TODAY, 30) == {}
    assert "damaged" in capsys.readouterr().err


@pytest.mark.parametrize("code, answer, hint", [
    (401, "Unauthorized", "token is wrong"),
    (404, "Not Found", "token is incomplete"),
    (400, "Bad Request: chat not found", "send your bot a message first"),
    (403, "Forbidden: bot was blocked by the user", "Unblock the bot"),
])
def test_telegram_errors_say_what_to_do(network, code, answer, hint):
    network[0].append(http_error(code, {"description": answer}))
    with pytest.raises(digest.DigestError, match=hint):
        digest.send("t", "1", "hi")


@pytest.mark.parametrize("hour, seen, due", [
    (5, {}, False),  # too early
    (6, {}, True),
    (14, {}, True),  # late is better than never
    (8, {"1": "2026-01-04"}, True),  # yesterday does not count
    (8, {"1": "2026-01-05"}, False),  # already sent today
])
def test_scheduled_run_sends_once_and_not_at_night(hour, seen, due):
    assert digest.is_due(digest.datetime(2026, 1, 5, hour), seen, earliest_hour=6) is due


def test_digest_is_shown_on_the_actions_page(monkeypatch, tmp_path):
    summary = tmp_path / "summary.md"
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(digest, "fetch_stories", lambda n: [story(1, "AI news")])
    digest.run(True, CONFIG, tmp_path / "seen.json")
    assert "<b>AI</b><br>" in summary.read_text(encoding="utf-8")


def test_sample_works_offline_and_covers_several_topics(network, capsys):
    digest.preview_sample(shipped_config())
    text = capsys.readouterr().out
    assert "26 December 2026" in text
    assert "🤖 AI" in text and "🖥️ Infrastructure and security" in text
    assert network[1] == []  # nothing was downloaded


def test_keyword_counts_put_the_useful_ones_first():
    stories = [story(1, "LLM one"), story(2, "LLMs and AI"), story(3, "Boats")]
    counts = digest.count_keywords(stories, CONFIG)
    assert list(counts["AI"].items()) == [("LLM", 2), ("AI", 1), ("machine learning", 0)]
    assert counts["Code"] == {"C++": 0}


def test_message_arrives_without_a_sound(network):
    network[0].append({"ok": True})
    digest.send("t", "1", "hi")
    assert digest.json.loads(network[1][0].data)["disable_notification"] is True
