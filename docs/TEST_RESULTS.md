# ✅ Test results

`python -m pytest` runs all of them in about a second or two. GitHub repeats them on every push, on Linux and
Windows, with Python 3.11 and 3.13.

| Area | What is checked |
|---|---|
| Choosing stories | whole words, plurals, hyphens, topics, muted words, double links, sent stories |
| Downloads | retries, waiting time from Telegram, one broken story, no story at all |
| Message | special characters, stories without a link, the largest allowed digest still fits |
| Settings | typing mistakes, misspelled names, too many stories |
| Memory | old entries, a damaged file, two runs on one day, a failed send |
| Memory branch | saved and loaded again through a real Git repository in a temporary folder |
| Dashboard | the numbers, one dot per story, harmful titles, a day without matches |
| Repository | no bot token in any file, every link and jump mark in the documents, tables match the code |

## Tried on GitHub and against the real Telegram

| What | Result |
|---|---|
| Preview with live stories, on GitHub | [worked](https://github.com/rubak714/morning-tech-digest/actions/runs/51940670803) |
| Dashboard attached to that run | worked |
| Runs started by the schedule | [worked](https://github.com/rubak714/morning-tech-digest/actions/runs/52113811495), as a preview and seven hours late |
| Wrong token against the real Telegram | refused, with the right advice |

## Not tested yet

- a message in a real Telegram chat
- the new plan with one attempt every hour
- saving the memory on GitHub, because that happens only after a real send
