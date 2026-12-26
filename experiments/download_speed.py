"""Measure how long the download takes with different numbers of helpers.

    python experiments/download_speed.py

This one needs the network, so the numbers change from run to run.
"""

import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import digest  # noqa: E402

STORIES = 150
ROUNDS = 3  # the median counts


def seconds(ids, workers):
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(digest.fetch_item, ids))
    return time.perf_counter() - start


if __name__ == "__main__":
    ids = digest.request_json(f"{digest.HN_API}/topstories.json")[:STORIES]
    print(f"| Downloads at the same time | Seconds for {STORIES} stories |")
    print("| --- | --- |")
    for workers in (1, 5, 10, 20, 40):
        rounds = 1 if workers == 1 else ROUNDS  # one by one is too slow to repeat
        times = [seconds(ids, workers) for _ in range(rounds)]
        print(f"| {workers} | {statistics.median(times):.1f} |")
