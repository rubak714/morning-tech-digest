# ✅ Test results

`python -m pytest` runs all of them in about a second or two. GitHub repeats them on every push, on Linux and
Windows, with Python 3.11 and 3.13.

<table>
<tr><th width="280" align="left">Area</th><th width="560" align="left">What is checked</th></tr>
<tr><td>Choosing stories</td><td>whole words, plurals, hyphens, topics, muted words, double links, sent stories</td></tr>
<tr><td>Downloads</td><td>retries, waiting time from Telegram, one broken story, no story at all</td></tr>
<tr><td>Message</td><td>special characters, stories without a link, the largest allowed digest still fits</td></tr>
<tr><td>Settings</td><td>typing mistakes, misspelled names, too many stories</td></tr>
<tr><td>Memory</td><td>old entries, a damaged file, two runs on one day, a failed send</td></tr>
<tr><td>Memory branch</td><td>saved and loaded again through a real Git repository in a temporary folder</td></tr>
<tr><td>Dashboard</td><td>the numbers, one dot per story, harmful titles, a day without matches</td></tr>
<tr><td>Repository</td><td>no bot token in any file, every link and jump mark in the documents, tables match the code</td></tr>
</table>

## Tried on GitHub and against the real Telegram

<table>
<tr><th width="280" align="left">What</th><th width="560" align="left">Result</th></tr>
<tr><td>Preview with live stories, on GitHub</td><td><a href="https://github.com/rubak714/morning-tech-digest/actions/runs/51940670803">worked</a></td></tr>
<tr><td>Dashboard attached to that run</td><td>worked</td></tr>
<tr><td>Runs started by the schedule</td><td><a href="https://github.com/rubak714/morning-tech-digest/actions/runs/52113811495">worked</a>, as a preview and seven hours late</td></tr>
<tr><td>Wrong token against the real Telegram</td><td>refused, with the right advice</td></tr>
</table>

## Not tested yet

- a message in a real Telegram chat
- the new plan with one attempt every hour
- saving the memory on GitHub, because that happens only after a real send
