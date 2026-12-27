# Morning Tech Digest

**Morning Tech Digest reads the top 150 stories on Hacker News, picks up to 15 for me, and writes them
into one short Telegram message.**

[![Tests](https://github.com/rubak714/morning-tech-digest/actions/workflows/tests.yml/badge.svg)](https://github.com/rubak714/morning-tech-digest/actions/workflows/tests.yml)
[![Morning digest](https://github.com/rubak714/morning-tech-digest/actions/workflows/digest.yml/badge.svg)](https://github.com/rubak714/morning-tech-digest/actions/workflows/digest.yml)
![Python 3.11 to 3.13](docs/badges/python.svg)
![Runs on: GitHub Actions](docs/badges/actions.svg)
![Message: Telegram bot](docs/badges/telegram.svg)
![News: Hacker News](docs/badges/hackernews.svg)
![Extra libraries: 0](docs/badges/libraries.svg)
[![License: MIT](docs/badges/license.svg)](LICENSE)

![Dashboard with real stories from 26 December 2026: 41 of 150 stories are on my topics, and nine of them are in the digest](docs/screenshots/dashboard.png)

*Real stories from 26 December 2026.*

> [!IMPORTANT]
> **Not finished yet:** GitHub already runs the digest by itself, but only as a preview. No message has reached a real
> Telegram chat so far, because my bot is **still open**. An AI assistant wrote most of this project, and I say
> [exactly which parts](docs/AI_ASSISTANCE.md).

## 🌍 The real problem, and who it helps

There is too much news. Hacker News alone has 500 top stories at any time. If I read everything, the morning is
gone. If I read nothing, I miss the one story that matters, for example a security problem in a tool I use.

These people have the problem, and this is how the digest could help them:

<table>
<tr><th width="280" align="left">Who</th><th width="560" align="left">What gets easier</th></tr>
<tr><td>Somebody who works in tech</td><td>One short message with coffee, and not half an hour of scrolling.</td></tr>
<tr><td>A small IT team</td><td>Everybody sees the same security news in the morning. A new weak spot is not found by luck.</td></tr>
<tr><td>Somebody who learns</td><td>A few good stories a day about the topics they want to grow in.</td></tr>
</table>

**The business value:** less time spent searching, and less risk of missing something important. The same idea works
for other lists, such as public tenders, new laws or prices of a competitor. I have not measured this in a real company.

## 🧒 How I would explain it to a 10-year-old

Imagine a very big box of 150 letters. It arrives every morning. You only like letters about **robots**,
**computers** and **snakes**.

You don't want to open all of them. So you have a helper. The helper looks at every letter and only reads the
big words on the front.

Is there a word you like? Then the letter goes on your pile. If not, it stays in the box.

The helper has three rules:

1. **Be fair.** Only three letters about robots. The others need some space too.
2. **Don't repeat.** If you got a letter yesterday, you don't get it again today.
3. **Don't be loud.** You get one small pile in the morning, and then it is quiet.

And the snakes? That is a joke. **Python** is a snake, and it is also the name of the language I use to talk to
the computer.

## 🎨 What it does

This is a real digest, printed as a preview. On the phone, every title will be a link:

<table>
<tr><th width="420" align="left">The digest</th><th width="420" align="left">Which words found something</th></tr>
<tr><td valign="top"><img src="docs/screenshots/digest.png" alt="Digest with stories about AI, infrastructure and security, Python and data, and the front page" width="410"><br><b>One message.</b> Three stories for every topic at most.</td><td valign="top"><img src="docs/screenshots/keywords.png" alt="Keyword report: AI found 11 stories, LLM and Claude five each, Linux three, and many keywords none" width="410"><br><b>Keyword report.</b> A 0 means that the word found nothing that day.</td></tr>
</table>

Every run also draws the [dashboard](docs/screenshots/dashboard.png) at the top of this page. There is a
[dark version](docs/screenshots/dashboard-dark.png) too.

## 🧩 How it works

![Diagram: GitHub Actions starts digest.py, which reads Hacker News, sorts the stories, writes to Telegram, keeps its memory on a branch and draws a dashboard](docs/diagrams/how-it-works.svg)

The same way in words, step by step:

<table>
<tr><th width="280" align="left">Step</th><th width="560" align="left">What happens</th></tr>
<tr><td>1. Start</td><td>GitHub starts the program. There is one try every hour, and only the first one after 6:00 does the work.</td></tr>
<tr><td>2. Read</td><td>It loads 150 stories, 20 at the same time. This takes about one second.</td></tr>
<tr><td>3. Clean</td><td>Job ads, deleted stories, double links and stories I already got are removed.</td></tr>
<tr><td>4. Sort</td><td>It looks for my words in the titles and puts each story under one topic.</td></tr>
<tr><td>5. Send</td><td>It writes one message. Only when Telegram says yes, it remembers the stories.</td></tr>
</table>

More pictures, also of what happens when something fails: [architecture](docs/ARCHITECTURE.md)

## 📊 Results

I saved 499 real stories and asked: what happens if simply the most popular stories win?

![Nine places in the digest. If only points count, AI gets seven and infrastructure two. With three places per topic, AI, infrastructure and Python get three each](docs/diagrams/nine-places.svg)

AI is so popular that it pushes everything else out. So every topic has its own three places.

The other questions, and their answers:

<table>
<tr><th width="280" align="left">Question</th><th width="560" align="left">Answer</th></tr>
<tr><td>Why look for whole words?</td><td>Because "AI" is also hidden in <i>repair</i>. <a href="docs/EXPERIMENTS.md#does-it-matter-if-a-keyword-sits-inside-another-word">42 of 179 hits</a> were only a piece of another word.</td></tr>
<tr><td>Is it fast?</td><td><a href="docs/EXPERIMENTS.md#how-many-stories-should-it-download-at-the-same-time">1.3 seconds</a> for 150 stories. One after the other takes 26.8 seconds.</td></tr>
<tr><td>Is it on time?</td><td>No. GitHub started it <a href="docs/EXPERIMENTS.md#how-late-does-github-start-a-planned-run">seven hours late</a>. Now it tries every hour. I still have to see how well this works.</td></tr>
</table>

**Be careful with these numbers.** They come from one single day. All tables: [experiments](docs/EXPERIMENTS.md).
What broke on the way: [defects](docs/DEFECTS.md)

## 🧰 Tools I used, and why

Each tool has one clear job:

<table>
<tr><th width="280" align="left">Tool</th><th width="560" align="left">Why this one</th></tr>
<tr><td>Python</td><td>It is easy to read, and everything needed is already inside. There are no extra libraries to install.</td></tr>
<tr><td>Hacker News API</td><td>It is free, and it needs no account.</td></tr>
<tr><td>Telegram bot</td><td>The message comes to the phone, and nobody has to open a website.</td></tr>
<tr><td>GitHub Actions</td><td>It starts the program and tests every change. I need no server, and it costs nothing here.</td></tr>
<tr><td>pytest and Ruff</td><td>More than 60 tests find mistakes before I do, and Ruff keeps the code tidy.</td></tr>
</table>

Why it is built this way, and what each choice costs: [decisions](docs/DECISIONS.md)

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

## 🏭 What it has to do with real work

| In this project | In a company |
|---|---|
| A planned job with a second attempt that cannot run twice | nightly jobs, backups, reports |
| Retries that respect a busy service | working with any API |
| Secrets outside the code | password and key management |
| A red run, a clear message, a troubleshooting tree | operations and support |
| Settings that rest on a measurement | capacity and quality decisions |

## 🔒 Security

The bot token exists only as a GitHub secret. It never appears in an error message, and a test fails if a token is
ever committed. More, and what to do if it leaks: [security notes](SECURITY.md)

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
