# Morning Tech Digest

A Telegram message every morning with the Hacker News stories that match your interests. It runs on GitHub Actions, so there is no server to look after, and it uses only the Python standard library.

![A real digest printed by the dry run](docs/dry-run.png)

## What it does

- Checks the top 150 Hacker News stories and picks those whose titles match your keywords, highest score first.
- Adds the three highest-placed other stories, so you still see major news outside your topics.
- Never sends the same story twice within 30 days.
- Links each story and its discussion, with points, comment count and source.
- Runs at 07:17 Berlin time in summer and winter.

## Try it

You need Python 3.11 or newer. There is nothing to install.

```bash
git clone https://github.com/rubak714/morning-tech-digest.git
cd morning-tech-digest
python digest.py --dry-run
```

This prints today's digest without sending anything.

## Get it on Telegram

1. In Telegram, message [@BotFather](https://t.me/BotFather), send `/newbot` and follow the prompts. It gives you a bot token. Treat it like a password.
2. Open your new bot and send it any message.
3. Run `python digest.py --chat-id` and paste the token when asked. It prints your chat ID.
4. In your GitHub repository, open **Settings > Secrets and variables > Actions** and add two repository secrets: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
5. Open **Actions > Morning digest > Run workflow** to send the first one now.

If you forked the repository, enable workflows in the **Actions** tab first.

## Make it yours

Edit [`config.toml`](config.toml) to change the keywords, the number of stories and how long to remember them. To change the time, edit `cron` and `timezone` in [`.github/workflows/digest.yml`](.github/workflows/digest.yml).

## How it works

```
GitHub Actions schedule
  -> digest.py
       reads top stories from the Hacker News API, 20 at a time
       drops jobs, dead posts and stories already sent
       groups the rest by keyword match
       sends through the Telegram Bot API
  -> commits state/seen.json, the list of sent stories
```

A few choices worth knowing:

- **Whole-word matching.** `AI` matches "New AI model" but not "They said no".
- **Retries.** Temporary failures are retried, and Telegram's rate-limit wait time is respected. If the connection drops while sending, it does not retry, because the message may already have arrived.
- **Secrets.** The token exists only as a GitHub secret. Error messages name the host, never the full URL, because Telegram URLs contain the token.
- **Memory in the repository.** Sent story IDs are committed, so no database is needed and every run can be inspected.

## Limits

- GitHub can start scheduled runs late when it is busy.
- In public repositories, GitHub turns schedules off after 60 days without repository activity. If the digest stops, re-enable it in the **Actions** tab.
- Matching looks at titles only.

## Tests

```bash
pip install pytest
python -m pytest
```

The tests use fake responses, so they need no network and no bot.
