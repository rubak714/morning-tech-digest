# 🐞 What went wrong on the way

Real defects of this project. Before each one was found, everything looked fine.

## In choosing stories

| Defect | How it was found | What changed |
|---|---|---|
| *"A New A.I. Find in a 1968 Photo from Space"* was not an AI story | reading 499 real titles | `A.I.` is a keyword too |
| `open source` did not find *Open-source*, although three titles had it | the keyword report showed a 0 that made no sense | a space in a keyword also matches a hyphen |
| `backdoor` did not find *backdoored* | comparing two ways of searching | both forms are in the list |
| The same link appeared twice when two people had posted it | two pairs among 499 stories | a link is shown once |
| AI filled seven of nine places | [an experiment](EXPERIMENTS.md#why-not-simply-send-the-stories-with-the-most-points) | every topic has its own places |

## In running every morning

| Defect | How it was found | What changed |
|---|---|---|
| The morning runs came in the afternoon | the list of runs, [seven hours late](EXPERIMENTS.md#how-late-does-github-start-a-planned-run) | one attempt every hour, and only the first one after 6:00 sends |
| One story that failed to load stopped the whole digest | asking what happens if one of 150 downloads fails | that story is skipped, and the log says so |
| A damaged memory file stopped every later run | cutting the file in half on purpose | it starts again with an empty memory |
| A misspelled setting ended in a Python error message | misspelling one on purpose | the message names the setting |
| The daily memory commits would have made a robot a contributor | reading the first workflow again | the memory has [its own branch](DECISIONS.md#5-the-memory-lives-on-its-own-branch) |

## In measuring

| Defect | How it was found | What changed |
|---|---|---|
| The first version of the keyword experiment reported 39 hidden words instead of 42 | the printed list was longer than the number | hidden words are counted one by one, not by subtracting two totals |
| One line of the dashboard worked on Python 3.13 and not on 3.11 | the style check, before it was committed | the tests run on both versions |
