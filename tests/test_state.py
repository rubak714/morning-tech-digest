"""Run scripts/state.sh against a real Git repository in a temporary folder."""

import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "state.sh"
pytestmark = pytest.mark.skipif(sys.platform == "win32", reason="runs only on GitHub's Linux")


def git(folder, *args):
    identity = ["-c", "user.name=Test", "-c", "user.email=test@example.com"]
    done = subprocess.run(["git", *identity, *args], cwd=folder, capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    return done.stdout


@pytest.fixture
def clone(tmp_path, monkeypatch):
    for role in ("AUTHOR", "COMMITTER"):
        monkeypatch.setenv(f"GIT_{role}_NAME", "Test")
        monkeypatch.setenv(f"GIT_{role}_EMAIL", "test@example.com")
    git(tmp_path, "init", "-q", "--bare", "-b", "main", "origin.git")

    def make(name):
        git(tmp_path, "clone", "-q", "origin.git", name)
        return tmp_path / name

    return make


def state(folder, action):
    return subprocess.run([SCRIPT, action], cwd=folder, capture_output=True, text=True)


def test_memory_travels_from_one_run_to_the_next(clone):
    first = clone("first")
    assert state(first, "restore").returncode == 0  # no branch yet
    for text in ('{"1": "2026-01-05"}', '{"1": "2026-01-05", "2": "2026-01-06"}'):
        (first / "state").mkdir(exist_ok=True)
        (first / "state" / "seen.json").write_text(text)
        assert state(first, "save").returncode == 0
        second = clone(f"after-{len(text)}")
        assert state(second, "restore").returncode == 0
        assert (second / "state" / "seen.json").read_text() == text
    assert git(first, "ls-remote", "--heads", "origin").count("refs/heads/") == 1


def test_save_without_a_digest_does_nothing(clone):
    folder = clone("quiet")
    assert state(folder, "save").returncode == 0
    assert git(folder, "ls-remote", "--heads", "origin") == ""


def test_unreachable_repository_stops_the_run(clone, tmp_path):
    folder = clone("offline")
    (tmp_path / "origin.git").rename(tmp_path / "gone.git")
    assert state(folder, "restore").returncode == 1
