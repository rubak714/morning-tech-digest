# 👣 Rubaiya's Engineering Footprints

A finished project shows the answer. This page shows the way there. Claude, an AI assistant, ran the
experiments and wrote this page from the records of the project. My own runs are in [my runs](MY_RUNS.md).

## 🌱 Curiosity Before Code

| Question | Tempting answer | What the experiment said |
|---|---|---|
| Is the best digest the one with the most points? | of course | [no: AI takes seven of nine places](EXPERIMENTS.md#why-not-simply-send-the-stories-with-the-most-points) |
| Is a keyword found or not found, what else? | nothing else | [42 hits were only a piece of another word](EXPERIMENTS.md#does-it-matter-if-a-keyword-sits-inside-another-word) |
| Are more stories always better? | read all 500 | [150 fill the same nine places as 100](EXPERIMENTS.md#how-far-down-the-list-should-it-look) |
| Is one download after the other good enough? | it is only 150 | [26.8 seconds, against 1.3](EXPERIMENTS.md#how-many-stories-should-it-download-at-the-same-time) |

## 🏛️ The Failure Museum

| Exhibit | What it looked like | What it really was |
|---|---|---|
| 0️⃣ **The zero that made no sense** | no story about open source that day | three stories wrote it with a hyphen |
| 🌅 **The morning that came at 14:13** | a correct schedule and green tests | GitHub started the 07:17 run seven hours late |
| 🙈 **The blind ruler** | "39 hidden words" | 42, because three stories with a hyphen were subtracted by mistake |
| 🧱 **One brick, no house** | 149 good downloads | the one that failed stopped the whole digest |

All of them: [defects](DEFECTS.md)

## 🌩️ What If It Breaks?

| Situation | Before | Now |
|---|---|---|
| GitHub is hours late | the morning message comes in the afternoon | one attempt every hour, and the first one after 6:00 sends |
| Several runs start | several messages | the others see that today is done |
| One story cannot be loaded | no message | one story less |
| The memory file is damaged | every run fails | old stories may come once more |
| The secrets are missing | red run every morning | preview with a warning |

## 💬 Rubaiya Asked

| I asked | What changed |
|---|---|
| to go further than the guide | topics, memory, experiments and the dashboard came on top of the basic version |
| to follow [guidelines for simple code](../CLAUDE.md) | code for splitting long messages was removed, because a digest of this size never needs it |
| to say honestly who did what | the [AI assistance page](AI_ASSISTANCE.md) |
| for diagrams, a dashboard and a place for proof | the [architecture](ARCHITECTURE.md), the dashboard and [my runs](MY_RUNS.md) |
