# 🔬 Experiments

The settings should rest on numbers and not on a feeling. The tables on this page are written by
[`experiments/questions.py`](../experiments/questions.py) from
[499 saved stories](../data/README.md), nobody types them. A test fails when a table and the code no
longer agree. One day of stories is a small sample, so the numbers show a direction and no law.

## Does it matter if a keyword sits inside another word?

<!-- whole-words:start -->
<table>
<tr><th width="280" align="left">Way of searching</th><th width="280" align="left">Stories found</th><th width="280" align="left">Keyword only inside another word</th></tr>
<tr><td>anywhere in the title</td><td>179</td><td>40 (22%)</td></tr>
<tr><td>whole words only</td><td>139</td><td>0</td></tr>
</table>
<!-- whole-words:end -->

Yes. A plain search finds "AI" in *repair* and *training*, "RAG" in *tragedy* and *storage*, and "hack"
in *Hackintosh*. That is why the digest looks for whole words.

**The price:** a word with a different ending needs its own place in the list. Two titles said
*backdoored*, which "backdoor" does not find, so both forms are in the list now.

## How far down the list should it look?

<!-- depth:start -->
<table>
<tr><th width="140" align="left">Stories read</th><th width="140" align="left">🤖 AI</th><th width="140" align="left">🖥️ Infrastructure and security</th><th width="140" align="left">🐍 Python and data</th><th width="140" align="left">🇩🇪 Germany</th><th width="140" align="left">In the digest</th></tr>
<tr><td>30</td><td>5</td><td>2</td><td>0</td><td>0</td><td>5</td></tr>
<tr><td>60</td><td>8</td><td>9</td><td>0</td><td>0</td><td>6</td></tr>
<tr><td>100</td><td>15</td><td>10</td><td>3</td><td>0</td><td>9</td></tr>
<tr><td><b>150</b> (used)</td><td>26</td><td>11</td><td>4</td><td>0</td><td>9</td></tr>
<tr><td>300</td><td>56</td><td>16</td><td>8</td><td>1</td><td>10</td></tr>
<tr><td>500</td><td>106</td><td>22</td><td>9</td><td>2</td><td>11</td></tr>
</table>
<!-- depth:end -->

On this day, 100 stories would have filled the same nine places. I keep 150, because a quiet day needs
more room, and the price is only 50 more small requests. The Germany column shows the limit: such
stories are rare, and most days there will be none.

## Why not simply send the stories with the most points?

<!-- crowding:start -->
<table>
<tr><th width="280" align="left">Topic</th><th width="280" align="left">Only points count</th><th width="280" align="left">At most 3 per topic</th></tr>
<tr><td>🤖 AI</td><td>7</td><td>3</td></tr>
<tr><td>🖥️ Infrastructure and security</td><td>2</td><td>3</td></tr>
<tr><td>🐍 Python and data</td><td>0</td><td>3</td></tr>
<tr><td>🇩🇪 Germany</td><td>0</td><td>0</td></tr>
</table>
<!-- crowding:end -->

Then AI takes seven of nine places, and Python and data disappear completely. This is why every topic
has its own three places. **The price:** some popular AI stories stay out of the digest.

## How many stories should it download at the same time?

Measured by [`experiments/download_speed.py`](../experiments/download_speed.py) on 26 December 2026, on
one cloud computer. One by one was measured once, the others are the median of three rounds.

<table>
<tr><th width="280" align="left">Downloads at the same time</th><th width="560" align="left">Seconds for 150 stories</th></tr>
<tr><td>1</td><td>26.8</td></tr>
<tr><td>5</td><td>4.8</td></tr>
<tr><td>10</td><td>2.2</td></tr>
<tr><td><b>20</b> (used)</td><td>1.3</td></tr>
<tr><td>40</td><td>0.7</td></tr>
</table>

I stay at 20. Saving another half second once a day is no reason to send a free service twice as many
requests at once.

## How late does GitHub start a planned run?

The list of runs on GitHub shows when each one really began. All times are Berlin time on 27 December 2026.

<table>
<tr><th width="180" align="left">Planned</th><th width="330" align="left">Started</th><th width="330" align="left">Late by</th></tr>
<tr><td>07:17</td><td>14:13</td><td>6 hours 56 minutes</td></tr>
<tr><td>08:47</td><td>15:48</td><td>7 hours 1 minute</td></tr>
</table>

A morning message in the afternoon is useless. Now there is one attempt every hour from 00:17 to 10:17. The
first one that really starts after 6:00 sends the digest, and all others stop. With a delay of seven hours,
the message would come at about 07:17. Two runs on one day prove little, so this has to be watched.
