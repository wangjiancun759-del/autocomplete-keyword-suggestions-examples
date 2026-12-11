# autocomplete-keyword-suggestions-examples

Examples for calling the [Autocomplete Keyword Suggestions](https://apify.com/duongtuanvu1111/autocomplete-keyword-suggestions) Apify actor from your own code and automation tools.

The actor sends your seed keywords to the autocomplete of **Google, YouTube, Bing, Amazon and DuckDuckGo** and returns one row per suggestion, in the same format for every source:

- `expansion: "alphabet"` sends the seed plus `a`-`z` and `0`-`9` (37 queries per keyword and source); `"questions"` sends 19 question and modifier queries (how, what, why, best, vs, for ...); `"none"` sends the seed only,
- any country and language; Amazon works on 21 marketplaces (us, ca, mx, br, gb, de, fr, it, es, nl, se, pl, tr, be, ae, sa, eg, in, jp, au, sg),
- duplicates within a source are removed, keeping the best `position`,
- `onlyNew: true` returns only suggestions this saved task has not returned before, so a weekly schedule becomes a feed of rising searches,
- 12 fixed fields: `suggestion`, `source`, `seedKeyword`, `query`, `position`, `country`, `language`, `isNew`, `firstSeenAt`, `status`, `error`, `checkedAt`.

No API key for Google, Amazon or Bing, no login, no browser. This repo contains only examples. The actor itself runs on Apify.

## Quick start

1. Create a free Apify account and copy your API token from **Console > Settings > API & Integrations**.
2. Export it. Never commit it.

   ```bash
   export APIFY_TOKEN=your_token_here
   ```

3. Run one of the examples:

   ```bash
   ./examples/curl.sh "standing desk"                   # curl (+ jq if installed)

   pip install apify-client
   python examples/python_example.py                    # Python

   npm install apify-client
   node examples/javascript_example.mjs                 # Node.js 18+
   ```

`examples/curl.sh "standing desk"` (all 5 sources, no expansion) returned 59 suggestions on Apify on 2026-12-11: 10 from Google, 10 YouTube, 21 Bing, 10 Amazon and 8 DuckDuckGo. A few lines of its output:

```
google	#2	standing desk converter
youtube	#2	standing desk setup
bing	#2	standing desk converter
amazon	#2	standing desk converter
google	#3	standing desk reviews
youtube	#3	standing desk review
```

## What is in here

| Path | What it does |
|---|---|
| [`examples/curl.sh`](examples/curl.sh) | Runs the actor synchronously for one keyword and prints one line per suggestion |
| [`examples/python_example.py`](examples/python_example.py) | Question keywords for two topics on all 5 sources, grouped by source, with the `apify-client` Python package |
| [`examples/javascript_example.mjs`](examples/javascript_example.mjs) | Amazon A-Z keyword ideas with the `apify-client` npm package |
| [`n8n/workflow.json`](n8n/workflow.json) | n8n workflow: every Monday, run with `onlyNew`, post one Slack message with the new suggestions per source |
| [`INTEGRATION.md`](INTEGRATION.md) | Setup for n8n, Make, Google Sheets, webhooks and plain cron |

## Real numbers (Apify, 2026-12-11)

- Default input (`web scraping`, 4 sources, no expansion): 44 suggestions in about 4 seconds.
- 20 keywords x `alphabet` x 5 sources = 3,700 queries: 30,735 suggestions in 226 seconds, 0 error rows. Google started throttling during the run, and the actor moved the remaining Google and YouTube queries to Apify Proxy by itself.
- `home workout` and `meal prep`, YouTube only, `questions`: 228 suggestions in 5 seconds, e.g. "are home workouts effective", "best home workout to lose belly fat", "meal prep for the week high protein".
- `fahrrad` and `fahrradhelm` on Amazon Germany with `alphabet`: 681 German suggestions in 6 seconds ("fahrrad blinker kabellos", "fahrrad zubehör ebike" ...).
- `onlyNew`: a run returned 316 new suggestions; the same input right after returned 0.

## Good to know

- Up to 10 suggestions per query (Bing about 20). No search volume or CPC: these are what people type, not how often.
- Google mixes in suggestions based on the location of the IP that asks. Apify servers are in the US, so you may see US place names even with another country set. Bing, Amazon and DuckDuckGo follow the country setting more closely.
- The "seen" memory for `onlyNew` is kept per saved Apify task in a key-value store named `autocomplete-keyword-suggestions-seen` in your account. Runs started straight from the API without a task (including these examples) share one memory. Use one saved task per monitor.
- `run-sync-get-dataset-items` waits at most 300 seconds. Inputs up to about 20 keywords with `alphabet` on all sources fit; for more, start the run asynchronously (see `INTEGRATION.md`).
- Price: $0.80 per 1,000 suggestions (less on Bronze, Silver and Gold), no start fee. Suggestions skipped by `onlyNew` are free. `maxSuggestions` (default 500) caps the cost of a run.

## Links

- Actor page: https://apify.com/duongtuanvu1111/autocomplete-keyword-suggestions
- Actor ID for the API: `duongtuanvu1111~autocomplete-keyword-suggestions`
- New YouTube videos for your keywords: https://apify.com/duongtuanvu1111/youtube-keyword-monitor
- Google News alerts for your topics: https://apify.com/duongtuanvu1111/google-news-monitor
- App Store and Google Play keyword ranks: https://apify.com/duongtuanvu1111/app-store-keyword-rank-tracker
- Apify API docs: https://docs.apify.com/api/v2
- apify-client for Python: https://docs.apify.com/api/client/python
- apify-client for JavaScript: https://docs.apify.com/api/client/js
