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
