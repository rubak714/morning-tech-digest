# 🔬 Experiments

I wanted settings that rest on numbers and not on a feeling. The tables on this page are written by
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
