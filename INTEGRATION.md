# Integration guide

All recipes call the same endpoint and use the same input. Replace the keywords with yours.

```
POST https://api.apify.com/v2/acts/duongtuanvu1111~autocomplete-keyword-suggestions/run-sync-get-dataset-items
Authorization: Bearer <your Apify token>
Content-Type: application/json

{
  "keywords": ["your keyword", "another keyword"],
  "sources": ["google", "youtube", "bing", "amazon"],
  "country": "us",
  "language": "en",
  "expansion": "alphabet",
  "onlyNew": true,
  "maxSuggestions": 3000
}
```

The response is a JSON array of rows. With `onlyNew: true` it holds only suggestions not returned by earlier runs, and it is empty when nothing is new. Rows with `status: "error"` mean one source failed for one keyword; the other sources still return data.

## For a weekly "rising searches" monitor, prefer a saved task

The `onlyNew` memory is kept per saved task. Direct API calls without a task share one memory, so two different monitors called straight from the API would mix. For more than one monitor:

1. Open the actor page, fill in the input, and click **Save as a new task**.
2. Run the task once. That run is the baseline (every suggestion is new).
3. Call the task instead of the actor: `POST https://api.apify.com/v2/actor-tasks/<your-task-id>/run-sync-get-dataset-items` with an empty body.
4. Or skip your own scheduler: add a weekly **Schedule** in Apify Console and use the built-in Slack, email or Google Sheets integration of the task.

## n8n

1. Import [`n8n/workflow.json`](n8n/workflow.json) (**Workflows > Import from file**).
2. Create a **Header Auth** credential: name `Authorization`, value `Bearer <your Apify token>`, and select it in the HTTP Request node.
3. Edit the JSON body of the HTTP Request node (keywords, sources, country).
4. Select your Slack credential and channel in the last node.
5. Run it once by hand. The first run sends every suggestion it finds (the baseline); later runs send only new ones. When nothing is new, the actor returns an empty array and the workflow stops without posting.

The Code node builds one message per run, grouped by source and capped at 30 suggestions per source, so a big baseline does not flood the channel.

## Make

1. **HTTP > Make a request**: method POST, the URL above, header `Authorization: Bearer <token>`, body type Raw, content type JSON, the input above. Turn on **Parse response**.
2. **Iterator** over the response array.
3. **Filter**: `status` equal to `ok`.
4. **Google Sheets > Add a row** (or Slack, Airtable ...): map `suggestion`, `source`, `seedKeyword`, `position`, `firstSeenAt`.
5. Schedule the scenario weekly.

## Google Sheets without code

Save a task, add a weekly schedule, then in the task open **Integrations > Google Sheets** and choose "append". Each run adds its new suggestions as rows.

## Large inputs (more than about 20 keywords with alphabet)

`run-sync-get-dataset-items` waits at most 300 seconds. For larger inputs start the run and fetch the rows when it ends:

```bash
RUN=$(curl -s -X POST "https://api.apify.com/v2/acts/duongtuanvu1111~autocomplete-keyword-suggestions/runs?waitForFinish=60" \
  -H "Authorization: Bearer $APIFY_TOKEN" -H "Content-Type: application/json" -d @input.json)
RUN_ID=$(echo "$RUN" | jq -r .data.id)
# poll until finished
while [ "$(curl -s -H "Authorization: Bearer $APIFY_TOKEN" https://api.apify.com/v2/actor-runs/$RUN_ID | jq -r .data.status)" = RUNNING ]; do sleep 15; done
curl -s -H "Authorization: Bearer $APIFY_TOKEN" "https://api.apify.com/v2/actor-runs/$RUN_ID/dataset/items?format=csv" > suggestions.csv
```

Or attach a webhook (`ACTOR.RUN.SUCCEEDED`) to the task and let Apify call your endpoint when the run ends.

## Plain cron

```cron
# Every Monday 07:00: new suggestions to a dated CSV
0 7 * * 1  curl -s -X POST "https://api.apify.com/v2/actor-tasks/<your-task-id>/run-sync-get-dataset-items?format=csv" -H "Authorization: Bearer $APIFY_TOKEN" > ~/keywords/new-$(date +\%F).csv
```
