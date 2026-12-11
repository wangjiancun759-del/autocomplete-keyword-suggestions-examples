#!/usr/bin/env bash
# Run Autocomplete Keyword Suggestions and print one line per suggestion.
# Usage: APIFY_TOKEN=... ./curl.sh "your keyword"
# Needs: curl. jq is optional (used only to format the output).
set -euo pipefail
: "${APIFY_TOKEN:?Set APIFY_TOKEN (Apify Console > Settings > API & Integrations)}"
KEYWORD="${1:-standing desk}"

ACTOR="duongtuanvu1111~autocomplete-keyword-suggestions"

# Starts a run, waits for it to finish (up to 300 s) and returns the dataset items as JSON.
# expansion: "none" (1 query per keyword and source), "alphabet" (37) or "questions" (19).
BODY=$(printf '{"keywords": ["%s"], "sources": ["google", "youtube", "bing", "amazon", "duckduckgo"], "country": "us", "language": "en", "expansion": "none"}' "$KEYWORD")

curl -sS --fail-with-body -X POST \
  "https://api.apify.com/v2/acts/${ACTOR}/run-sync-get-dataset-items" \
  -H "Authorization: Bearer ${APIFY_TOKEN}" \
  -H "Content-Type: application/json" \
  -d "$BODY" \
  | if command -v jq >/dev/null; then
      jq -r '.[] | if .status == "error"
        then "ERROR\t\(.source)\t\(.seedKeyword)\t\(.error)"
        else "\(.source)\t#\(.position)\t\(.suggestion)" end'
    else
      cat
    fi
