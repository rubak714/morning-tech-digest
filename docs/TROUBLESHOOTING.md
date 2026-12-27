# 🛠️ Troubleshooting

No message this morning? Start at the top.

```mermaid
flowchart TD
  A[No message this morning] --> B{Is there a run in the Actions tab?}
  B -- no --> B1[Is the workflow switched off? Enable it, or start it by hand]
  B -- yes --> C{Which colour?}
  C -- green with a warning --> C1[The two secrets are missing]
  C -- green --> D{What does the step Send say?}
  C -- red --> E{Which step is red?}
  D -- already sent --> D1[Look further up in the chat]
  D -- Sent --> D2[Right chat ID? Is the bot muted?]
  E -- Send --> E1[Read the line that starts with Error, see below]
  E -- Remember --> E2[GitHub did not answer, run it again]
  classDef ask fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef fix fill:#DCFCE7,stroke:#15803D,color:#111827
  class A,B,C,D,E ask
  class B1,C1,D1,D2,E1,E2 fix
```

## What the error means

<table>
<tr><th width="280" align="left">The line says</th><th width="560" align="left">What to do</th></tr>
<tr><td><code>Unauthorized</code></td><td>the token is wrong, copy it again from @BotFather</td></tr>
<tr><td><code>Not Found</code></td><td>the token is incomplete, copy it again from @BotFather</td></tr>
<tr><td><code>chat not found</code></td><td>check the chat ID, and send your bot a message first</td></tr>
<tr><td><code>bot was blocked</code></td><td>unblock the bot in Telegram</td></tr>
<tr><td><code>config.toml cannot be read</code></td><td>look at the line it names, often a comma or a quote is missing</td></tr>
<tr><td><code>missing ...</code> or <code>unknown ...</code></td><td>a setting in <code>config.toml</code> is misspelled</td></tr>
<tr><td><code>Hacker News did not return any story</code></td><td>wait and run it again</td></tr>
</table>

## The digest comes, but the stories are wrong

1. Run `python digest.py --keywords`. A keyword with 0 finds nothing today.
2. Run it again on another day, because one day says little.
3. Remove words that never help, and put unwanted ones into `mute`.
