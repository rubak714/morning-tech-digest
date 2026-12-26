# 🔒 Security

The only secret in this project is the bot token. Whoever has it can write as the bot.

| Risk | What protects against it |
|---|---|
| The token is committed by accident | [a test](tests/test_secrets.py) looks for it in every file and fails |
| The token appears in a log | error messages name the host and never the address, because Telegram puts the token into it |
| The token stays in the history of the terminal | `--chat-id` asks for it and hides what is typed |
| A story title contains HTML | titles and links are escaped in the message and on the dashboard |
| The workflow does more than it should | it may write to this repository and nothing else |

**If the token leaks:** send `/revoke` to [@BotFather](https://t.me/BotFather), and save the new token as
the secret `TELEGRAM_BOT_TOKEN`. Deleting the commit is not enough.

The list of sent stories is public on the branch `digest-state`. It shows which stories were sent and when.
