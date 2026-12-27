# 🔬 Experiments

The settings should rest on numbers and not on a feeling. The tables on this page are written by
[`experiments/questions.py`](../experiments/questions.py) from
[499 saved stories](../data/README.md), nobody types them. A test fails when a table and the code no
longer agree. One day of stories is a small sample, so the numbers show a direction and no law.

## Does it matter if a keyword sits inside another word?

<!-- whole-words:start -->
| Way of searching | Stories found | Keyword only inside another word |
| --- | --- | --- |
| anywhere in the title | 179 | 40 (22%) |
| whole words only | 139 | 0 |
<!-- whole-words:end -->

Yes. A plain search finds "AI" in *repair* and *training*, "RAG" in *tragedy* and *storage*, and "hack"
in *Hackintosh*. That is why the digest looks for whole words.

**The price:** a word with a different ending needs its own place in the list. Two titles said
*backdoored*, which "backdoor" does not find, so both forms are in the list now.

## How far down the list should it look?

<!-- depth:start -->
| Stories read | 🤖 AI | 🖥️ Infrastructure and security | 🐍 Python and data | 🇩🇪 Germany | Topic stories in the digest |
| --- | --- | --- | --- | --- | --- |
| 30 | 5 | 2 | 0 | 0 | 5 |
| 60 | 8 | 9 | 0 | 0 | 6 |
| 100 | 15 | 10 | 3 | 0 | 9 |
| **150** (used) | 26 | 11 | 4 | 0 | 9 |
| 300 | 56 | 16 | 8 | 1 | 10 |
| 500 | 106 | 22 | 9 | 2 | 11 |
<!-- depth:end -->

On this day, 100 stories would have filled the same nine places. I keep 150, because a quiet day needs
more room, and the price is only 50 more small requests. The Germany column shows the limit: such
stories are rare, and most days there will be none.

## Why not simply send the stories with the most points?

<!-- crowding:start -->
| Topic | Best 9 by points | At most 3 per topic |
| --- | --- | --- |
| 🤖 AI | 7 | 3 |
| 🖥️ Infrastructure and security | 2 | 3 |
| 🐍 Python and data | 0 | 3 |
| 🇩🇪 Germany | 0 | 0 |
<!-- crowding:end -->

Then AI takes seven of nine places, and Python and data disappear completely. This is why every topic
has its own three places. **The price:** some popular AI stories stay out of the digest.

## How many stories should it download at the same time?

Measured by [`experiments/download_speed.py`](../experiments/download_speed.py) on 26 December 2026, on
one cloud computer. One by one was measured once, the others are the median of three rounds.

| Downloads at the same time | Seconds for 150 stories |
| --- | --- |
| 1 | 26.8 |
| 5 | 4.8 |
| 10 | 2.2 |
| **20** (used) | 1.3 |
| 40 | 0.7 |

I stay at 20. Saving another half second once a day is no reason to send a free service twice as many
requests at once.

## How late does GitHub start a planned run?

The list of runs on GitHub shows when each one really began. All times are Berlin time on 27 December 2026.

| Planned | Started | Late by |
|---|---|---|
| 07:17 | 14:13 | 6 hours 56 minutes |
| 08:47 | 15:48 | 7 hours 1 minute |

A morning message in the afternoon is useless. Now there is one attempt every hour from 00:17 to 10:17. The
first one that really starts after 6:00 sends the digest, and all others stop. With a delay of seven hours,
the message would come at about 07:17. Two runs on one day prove little, so this has to be watched.
