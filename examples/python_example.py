"""Run Autocomplete Keyword Suggestions and print the suggestions grouped by source.

pip install apify-client
APIFY_TOKEN=... python python_example.py
"""
import os
from collections import defaultdict

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run_input = {
    "keywords": ["home workout", "meal prep"],  # up to 50 seed keywords
    "sources": ["google", "youtube", "bing", "amazon", "duckduckgo"],
    "country": "us",
    "language": "en",
    "expansion": "questions",  # "none", "alphabet" (seed + a-z, 0-9) or "questions" (how, what, why, best, vs ...)
    "onlyNew": False,  # True: only suggestions this task has not returned before
    "maxSuggestions": 2000,  # caps rows, and so the cost
}

# Starts the run and waits for it to finish.
run = client.actor("duongtuanvu1111/autocomplete-keyword-suggestions").call(run_input=run_input)

by_source = defaultdict(list)
for row in client.dataset(run["defaultDatasetId"]).iterate_items():
    if row["status"] == "error":
        print(f"ERROR {row['source']} {row['seedKeyword']}: {row['error']}")
        continue
    by_source[row["source"]].append(row)

for source, rows in by_source.items():
    print(f"\n{source}: {len(rows)} suggestions")
    for row in sorted(rows, key=lambda r: r["position"])[:15]:
        print(f"  #{row['position']:<2} {row['suggestion']}  (query: {row['query']!r})")
