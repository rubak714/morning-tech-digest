# 🧩 Architecture

![Block diagram: GitHub Actions starts digest.py, which reads Hacker News, sorts the stories, writes to Telegram, keeps its memory on a branch and draws a dashboard](diagrams/how-it-works.svg)

## The parts

| Part | Job |
|---|---|
| [`digest.py`](../digest.py) | reads the stories, picks them, writes the message, sends it |
| [`config.toml`](../config.toml) | topics, keywords, muted words and limits, the only file to edit |
| [`dashboard.py`](../dashboard.py) | draws one HTML page with the numbers of the day |
| [`scripts/state.sh`](../scripts/state.sh) | loads and saves the list of sent stories on its own branch |
| [`digest.yml`](../.github/workflows/digest.yml) | starts everything in the morning or by hand |
| [`tests.yml`](../.github/workflows/tests.yml) | tests every push on Linux and Windows |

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
  S[07:17 run] --> Q{Did GitHub start it?}
  Q -- no --> R[08:47 run]
  Q -- yes --> B{Is a bot set up?}
  R --> Z{Already sent today?}
  Z -- yes --> OK2[stop, nothing to do]
  Z -- no --> B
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
  class P,K,W,R,S calm
```

A red run at 07:17 is not the end: the run at 08:47 tries again.

## The memory

`seen.json` holds the number of each sent story and the day it was sent:

```json
{"51002896": "2026-12-26"}
```

Entries older than 30 days are dropped at the next run, so the file stays small. It lives on the branch
`digest-state`, which appears after the first real send. `main` holds only work done on the project.
