# 🧩 Architecture

![Block diagram: GitHub Actions starts digest.py, which reads Hacker News, sorts the stories, writes to Telegram, keeps its memory on a branch and draws a dashboard](diagrams/how-it-works.svg)

## The parts

<table>
<tr><th width="280" align="left">Part</th><th width="560" align="left">Job</th></tr>
<tr><td><a href="../digest.py"><code>digest.py</code></a></td><td>reads the stories, picks them, writes the message, sends it</td></tr>
<tr><td><a href="../config.toml"><code>config.toml</code></a></td><td>topics, keywords, muted words and limits, the only file to edit</td></tr>
<tr><td><a href="../dashboard.py"><code>dashboard.py</code></a></td><td>draws one HTML page with the numbers of the day</td></tr>
<tr><td><a href="../scripts/state.sh"><code>scripts/state.sh</code></a></td><td>loads and saves the list of sent stories on its own branch</td></tr>
<tr><td><a href="../.github/workflows/digest.yml"><code>digest.yml</code></a></td><td>starts everything in the morning or by hand</td></tr>
<tr><td><a href="../.github/workflows/tests.yml"><code>tests.yml</code></a></td><td>tests every push on Linux and Windows</td></tr>
</table>

## One morning, step by step

```mermaid
sequenceDiagram
  participant A as GitHub Actions
  participant M as Branch digest-state
  participant D as digest.py
  participant H as Hacker News
  participant T as Telegram
  A->>M: what was sent already?
  M-->>A: seen.json
  A->>D: start
  D->>H: which stories are on top?
  H-->>D: 500 numbers
  par 20 at the same time
    D->>H: details of the first 150
    H-->>D: title, link, points, comments
  end
  Note over D: clean, sort by topic, keep the best
  D->>T: one message
  T-->>D: ok
  Note over D: only now writes down what was sent
  A->>M: save seen.json
```

The order at the end matters. If Telegram says no, nothing is written down, and the next attempt can send
the same stories.

## What happens when something fails

```mermaid
flowchart TD
  S[one run every hour] --> Q{Is it 6:00 or later?}
  Q -- no --> OK2[stop, nothing to do]
  Q -- yes --> Z{Already sent today?}
  Z -- yes --> OK2
  Z -- no --> B{Is a bot set up?}
  B -- no --> P[preview and a warning]
  B -- yes --> H{Does Hacker News answer?}
  H -- one story fails --> K[skip that story] --> T
  H -- not at all --> F[red run]
  H -- yes --> T{Does Telegram accept it?}
  T -- busy --> W[wait as long as it asks, up to 4 tries] --> T
  T -- refused --> F
  T -- yes --> OK[sent and remembered]
  classDef ask fill:#DBEAFE,stroke:#1D4ED8,color:#111827
  classDef bad fill:#FEE2E2,stroke:#B91C1C,color:#111827
  classDef good fill:#DCFCE7,stroke:#15803D,color:#111827
  classDef calm fill:#FEF3C7,stroke:#B45309,color:#111827
  class Q,Z,B,H,T ask
  class F bad
  class OK,OK2 good
  class P,K,W,S calm
```

A red run is not the end: one hour later the next one tries again.

## The memory

`seen.json` holds the number of each sent story and the day it was sent:

```json
{"51002896": "2026-12-26"}
```

Entries older than 30 days are dropped at the next run, so the file stays small. It lives on the branch
`digest-state`, which appears after the first real send. `main` holds only work done on the project.
