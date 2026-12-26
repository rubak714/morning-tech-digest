# ☕ Morning Tech Digest

**What happened in tech while I was asleep?** This small Python program reads the top 150 stories on Hacker
News, sorts them by my topics, and writes one short Telegram message. It is scheduled on GitHub for
every morning, without a server and for 0 €.

[![Tests](https://github.com/rubak714/morning-tech-digest/actions/workflows/tests.yml/badge.svg)](https://github.com/rubak714/morning-tech-digest/actions/workflows/tests.yml)
[![Morning digest](https://github.com/rubak714/morning-tech-digest/actions/workflows/digest.yml/badge.svg)](https://github.com/rubak714/morning-tech-digest/actions/workflows/digest.yml)
![Python 3.11 to 3.13](https://img.shields.io/badge/python-3.11%20to%203.13-3776AB?logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/runs%20on-GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![Telegram Bot API](https://img.shields.io/badge/telegram-bot%20API-26A5E4?logo=telegram&logoColor=white)
![Hacker News API](https://img.shields.io/badge/hacker%20news-API-F0652F?logo=ycombinator&logoColor=white)
![No extra libraries](https://img.shields.io/badge/extra%20libraries-0-6D28D9)
![More than 60 tests pass](https://img.shields.io/badge/tests-60%2B%20passing-0aac23)
[![License: MIT](https://img.shields.io/badge/license-MIT-0F766E)](LICENSE)

![Dashboard with real stories from 26 December 2026: 41 of 150 stories are on my topics, and nine of them are in the digest](docs/screenshots/dashboard.png)

*Real stories from 26 December 2026.*

> [!IMPORTANT]
> **Not proven yet:** the digest runs on GitHub as a preview, started by hand. No message has reached a real
> Telegram chat so far, and the schedule has not started a run yet. An AI assistant wrote most of this project, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

⏱️ **In a hurry?** Look at the [results](#-results), the [experiments](docs/EXPERIMENTS.md) and the
[troubleshooting tree](docs/TROUBLESHOOTING.md).

| 🔎 Understand | 🚀 Use | ✅ Check |
|---|---|---|
| [The problem](#-the-problem) | [Start it](#-start-it) | [Results](#-results) |
| [How it works](#-how-it-works) | [Get it on Telegram](#-get-it-on-telegram) | [Tests](#-tests) |
| [Decisions](#-decisions-and-their-price) | [Make it yours](#-make-it-yours) | [Security](#-security) |
| [Engineering Footprints](#-rubaiyas-engineering-footprints) | [Troubleshooting](docs/TROUBLESHOOTING.md) | [What went wrong](#-what-went-wrong-on-the-way) |
| [Real work](#-what-it-has-to-do-with-real-work) | [My runs](docs/MY_RUNS.md) | [Limits](#-limits-and-next-steps) |

## 🧭 The problem

Hacker News has 500 top stories at any time. Most of them are not for me, and the interesting ones are
easy to miss:

- **Too much:** on the day I use as a sample, 41 of the top 150 stories were on my topics.
- **Too loud:** AI had so many popular stories that it pushed everything else away.
- **Too often the same:** a popular story stays on top for days.

**Goals:** one message in the morning, a few stories for every topic, nothing twice, and no server.

**Not a goal:** reading or summarising the articles, or sending news all day.

## 🧩 How it works

![Block diagram: GitHub Actions starts digest.py, which reads Hacker News, sorts the stories, writes to Telegram, keeps its memory on a branch and draws a dashboard](docs/diagrams/how-it-works.svg)

| Part | Job |
|---|---|
| Hacker News API | gives the list of top stories and the details of each one |
| `digest.py` | cleans the list, sorts it by topic, writes and sends the message |
| `config.toml` | my topics, keywords and limits |
| Memory | remembers for 30 days what was sent, on a branch of its own |
| Dashboard | shows what each topic found and what was left out |

One morning step by step, and what happens when something fails: [architecture](docs/ARCHITECTURE.md)

## 🚀 Start it

It needs Python 3.11 or newer and nothing else. No bot and no account are needed for this part.

```bash
git clone https://github.com/rubak714/morning-tech-digest.git
cd morning-tech-digest
python digest.py --sample       # saved stories, works offline
python digest.py --dry-run      # the stories of right now, sends nothing
python dashboard.py             # writes dashboard.html, open it in a browser
```

<details>
<summary>📸 This is what the preview prints</summary>

![A digest with four AI, infrastructure, Python and front page sections in the terminal](docs/screenshots/digest.png)

</details>

## 📬 Get it on Telegram

1. In Telegram, message [@BotFather](https://t.me/BotFather), send `/newbot` and follow the prompts. It
   gives you a bot token. Treat it like a password.
2. Open your new bot and send it any message.
3. Run `python digest.py --chat-id` and paste the token when asked. It prints your chat ID.
4. In your GitHub repository, open **Settings > Secrets and variables > Actions** and add two repository
   secrets: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
5. Open **Actions > Morning digest > Run workflow** to send the first one now.

In your own copy, enable workflows in the **Actions** tab first. Until the secrets are saved, every run is a preview
with a warning. If something does not work: [troubleshooting](docs/TROUBLESHOOTING.md)

## 🎯 Make it yours

All settings are in [`config.toml`](config.toml): topics, keywords, muted words, and how many stories each topic may
send. This command shows which keywords earn their place:

```bash
python digest.py --keywords
```

<details>
<summary>📸 The keyword report for the saved stories</summary>

![Keyword report: AI found 11 stories, LLM and Claude five each, Linux three, and many keywords none](docs/screenshots/keywords.png)

</details>

## 📊 Results

Measured with 499 real stories saved on 26 December 2026:

| Question | Result |
|---|---|
| Hits that were only part of another word, like "AI" in *repair* | 42 of 179, avoided by whole words |
| Places for AI if only points count | 7 of 9 |
| Places for AI with a limit per topic | 3 of 9 |
| Download of 150 stories, one by one | 26.8 s |
| Download of 150 stories, 20 at the same time | 1.3 s |

One day is a small sample, so this shows a direction and no law. All tables, and what they led to:
[experiments](docs/EXPERIMENTS.md)

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

More than 60 tests check the choice of stories, retries, settings, memory, dashboard and even the links on
this page. They need no network and no bot. GitHub runs them on every push, on Linux and Windows. What
passed, and what is not tested yet: [test results](docs/TEST_RESULTS.md)

## 👣 Rubaiya's Engineering Footprints

The path to this digest, with its wrong turns. The [whole page](docs/FOOTPRINTS.md) takes three minutes.

| | |
|---|---|
| 🌱 **Curiosity Before Code** | Is the best list simply the one with the most points? [No, then it is almost only AI.](docs/EXPERIMENTS.md#why-not-simply-send-the-stories-with-the-most-points) |
| 🏛️ **The Failure Museum** | The zero that made no sense, and the morning without a run |
| 🌩️ **What If It Breaks?** | One of 150 downloads fails, or GitHub forgets to start |
| 💬 **Rubaiya Asked** | Four requests that changed the project |

## 🧠 Decisions and their price

| Decision | Why | The price |
|---|---|---|
| [No extra libraries](docs/DECISIONS.md#1-python-without-extra-libraries) | clone it and start | about 40 lines more code |
| [GitHub Actions](docs/DECISIONS.md#2-github-actions-instead-of-a-server) | no server to look after | no guaranteed time |
| [Places for each topic](docs/DECISIONS.md#3-a-fixed-number-of-places-for-each-topic) | AI cannot fill everything | some popular stories stay out |
| [Better no message than two](docs/DECISIONS.md#4-better-no-message-than-two) | a lost answer proves nothing | a rare red run |
| [Memory on its own branch](docs/DECISIONS.md#5-the-memory-lives-on-its-own-branch) | `main` shows only real work | one more script |

## 🐞 What went wrong on the way

| Defect | How it was found | What changed |
|---|---|---|
| The first planned morning run never appeared | looking at the list of runs | a second attempt at 08:47 |
| `open source` did not find *Open-source* | a 0 in the keyword report | a space also matches a hyphen |
| The same link was shown twice | reading 499 real stories | once is enough |
| One failed download stopped everything | asking what happens if one of 150 fails | that story is skipped |
| A misspelled setting ended in a Python error | misspelling one on purpose | the message names the setting |

The full list: [defects](docs/DEFECTS.md)

## 🔒 Security

The bot token exists only as a GitHub secret. It never appears in an error message, and a test fails if a token is
ever committed. More, and what to do if it leaks: [security notes](SECURITY.md)

## 🏭 What it has to do with real work

| In this project | In a company |
|---|---|
| A planned job with a second attempt that cannot run twice | nightly jobs, backups, reports |
| Retries that respect a busy service | working with any API |
| Secrets outside the code | password and key management |
| A red run, a clear message, a troubleshooting tree | operations and support |
| Settings that rest on a measurement | capacity and quality decisions |

## 🚧 Limits and next steps

GitHub can start a run late, only titles are searched, and one day of stories is a small sample. The
[full list](docs/LIMITATIONS.md) is honest about the rest. Next come the first real message, the first
planned run and topics chosen by me. I write them down in [my runs](docs/MY_RUNS.md).

<details>
<summary>📁 Folders in this repository</summary>

```
digest.py       reads, sorts, writes and sends
dashboard.py    draws the numbers of the day
config.toml     topics, keywords and limits
data/           499 real stories for tests and experiments
experiments/    questions that were tested, with their results
scripts/        saves the memory on its own branch
tests/          automatic tests
docs/           architecture, decisions, defects, results, screenshots
```

</details>

<details>
<summary>📖 Sources</summary>

- [Hacker News API](https://github.com/HackerNews/API)
- [Telegram bot tutorial](https://core.telegram.org/bots/tutorial)
- [GitHub: events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Guidelines in CLAUDE.md](https://github.com/multica-ai/andrej-karpathy-skills)

</details>

## 🙋 Who made this

I am Rubaiya, a Master's graduate in IT, based in Germany, and I am into machine learning and IT
infrastructure. I picked this project from a list of weekend projects, asked for much more than the basic
version, and set the rules for it. Claude, an AI assistant, designed and wrote the code, the tests and the
first version of the documents. Who did what: [AI assistance](docs/AI_ASSISTANCE.md). What I have run
myself: [my runs](docs/MY_RUNS.md).

[MIT License](LICENSE)
