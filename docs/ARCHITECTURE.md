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
