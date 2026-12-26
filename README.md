# ☕ Morning Tech Digest

**Hacker News, sorted by your topics, on Telegram before breakfast.** It reads the top 150 stories, puts the ones that match your keywords first, and sends one short message. It is built to run every morning on GitHub Actions, so there is no server to look after.

![A real digest from 26 December 2026, printed in the terminal](docs/screenshots/digest.png)

*Real stories from 26 December 2026, printed as a preview in the terminal.*

## 👋 Hi, I am Rubaiya

I am a Master's graduate in IT, based in Germany, and I am into machine learning and IT infrastructure. I picked this project from a list of coding projects you can finish in a weekend, then asked for more than the basic version.

> **To be clear from the start:** Claude, an AI assistant, wrote the code, the tests and the first draft of this page. [Who did what](#-how-this-was-built-honestly) is below.

## 🧰 What it does

- Picks stories whose titles match your keywords, highest score first.
- Adds the three highest-placed other stories, so big news outside your topics still gets through.
- Never sends the same story twice within 30 days.
- Links each story and its discussion, with points, comments and source.
- Is scheduled for 07:17 Berlin time, summer and winter.

## 🚀 Try it in a minute

You need Python 3.11 or newer. There is nothing else to install, and no bot is needed for this part.

```bash
git clone https://github.com/rubak714/morning-tech-digest.git
cd morning-tech-digest
python digest.py --dry-run
```

This prints today's digest and sends nothing.

## 📬 Get it on Telegram

1. In Telegram, message [@BotFather](https://t.me/BotFather), send `/newbot` and follow the prompts. It gives you a bot token. Treat it like a password.
2. Open your new bot and send it any message.
3. Run `python digest.py --chat-id` and paste the token when asked. It prints your chat ID.
4. In your GitHub repository, open **Settings > Secrets and variables > Actions** and add two repository secrets: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
5. Open **Actions > Morning digest > Run workflow** to send the first one now.

If you forked the repository, enable workflows in the **Actions** tab first.

**Make it yours:** change the keywords and the number of stories in [`config.toml`](config.toml). Change the time in [`.github/workflows/digest.yml`](.github/workflows/digest.yml).

## 🧩 How it works

```text
GitHub Actions schedule
  -> digest.py
       reads the top stories from the Hacker News API
       drops jobs, dead posts and stories already sent
       groups the rest by keyword match
       sends one message through the Telegram Bot API
  -> commits state/seen.json, the list of sent stories
```

Four choices made on purpose:

- **Whole words only.** `AI` matches "New AI model" but not "They said no".
- **Better a missed message than a double one.** Temporary errors are retried. If the connection drops while sending, it stops, because the message may already have arrived.
- **The token stays secret.** It exists only as a GitHub secret. Error messages name the host and never the full URL, because Telegram URLs contain the token.
- **No database.** Sent story IDs are committed to the repository, so you can see what every run remembered.

## ✅ Tests

```bash
pip install pytest
python -m pytest
```

There are 23 tests. They use fake responses, so they need no network and no bot.

## 🤝 How this was built (honestly)

| Job | 🤖 Claude | 🙋 Me |
|---|:---:|:---:|
| Picked the project and asked for more than the basic version | | ✅ |
| Chose the [coding guidelines](CLAUDE.md) the code has to follow | | ✅ |
| Asked for an open record of who did what | | ✅ |
| Chose the extra features and the first keyword list | ✅ | |
| Wrote the code, tests and first draft of this page | ✅ | |
| Ran the tests and the preview on live stories | ✅ | |
| Owns this repository and every claim in it | | ✅ |

**Still open:**

- [ ] Send the first real digest to my Telegram
- [ ] See the morning schedule run on GitHub
- [ ] Replace the starter keywords with my own

A box gets ticked only when it has really happened.

## 🚧 Limits

- GitHub can start scheduled runs late when it is busy.
- In public repositories, GitHub turns schedules off after 60 days without activity. If the digest stops, re-enable it in the **Actions** tab.
- Matching looks at titles only, so a good story with a vague title can slip past.
