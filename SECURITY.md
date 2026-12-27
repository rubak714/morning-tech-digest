# 🔒 Security

The only secret in this project is the bot token. Whoever has it can write as the bot.

<table>
<tr><th width="280" align="left">Risk</th><th width="560" align="left">What protects against it</th></tr>
<tr><td>The token is committed by accident</td><td><a href="tests/test_secrets.py">a test</a> looks for it in every file and fails</td></tr>
<tr><td>The token appears in a log</td><td>error messages name the host and never the address, because Telegram puts the token into it</td></tr>
<tr><td>The token stays in the history of the terminal</td><td><code>--chat-id</code> asks for it and hides what is typed</td></tr>
<tr><td>A story title contains HTML</td><td>titles and links are escaped in the message and on the dashboard</td></tr>
<tr><td>The workflow does more than it should</td><td>it may write to this repository and nothing else</td></tr>
</table>

**If the token leaks:** send `/revoke` to [@BotFather](https://t.me/BotFather), and save the new token as
the secret `TELEGRAM_BOT_TOKEN`. Deleting the commit is not enough.

The list of sent stories is public on the branch `digest-state`. It shows which stories were sent and when.
