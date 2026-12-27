# 🧠 Decisions and their price

Every decision costs something. This page says what.

## 1. Python without extra libraries

- **Instead of:** `requests` and a Telegram library.
- **Why:** a visitor can clone the project and start it at once, and there is no package that needs updates.
- **The price:** about 40 lines for downloads and retries that a library would bring along.

## 2. GitHub Actions instead of a server

- **Instead of:** a small rented server or my own computer with a timer.
- **Why:** it costs nothing for a public repository, and there is no machine to look after.
- **The price:** GitHub promises no exact time. On 27 December 2026 the run planned for 07:17 started at
  14:13. Since then there is [one attempt every hour](EXPERIMENTS.md#how-late-does-github-start-a-planned-run).

## 3. A fixed number of places for each topic

- **Instead of:** the stories with the most points.
- **Why:** AI took [seven of nine places](EXPERIMENTS.md#why-not-simply-send-the-stories-with-the-most-points).
- **The price:** some very popular stories stay out.

## 4. Better no message than two

- **Instead of:** sending again whenever the answer is missing.
- **Why:** when the connection drops after sending, nobody knows whether the message arrived.
- **The price:** in that rare case the run turns red, and the attempt one hour later may send a second copy.

## 5. The memory lives on its own branch

- **Instead of:** a commit to `main` every morning, as in the first version.
- **Why:** 365 automatic commits a year would bury the real work, and the GitHub robot would be listed
  as a contributor.
- **The price:** a [small shell script](../scripts/state.sh) with [its own tests](../tests/test_state.py).

## 6. Search in titles only

- **Instead of:** opening every article, or asking a language model what it is about.
- **Why:** it is fast, free, and anybody can see why a story was chosen.
- **The price:** a good story with a vague title is missed. *"Neutrino-2: Frontier 26B Reasoning in 4.8 GB"*
  is about AI, and no keyword finds it.
