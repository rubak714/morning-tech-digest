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
