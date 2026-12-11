// Run Autocomplete Keyword Suggestions on Amazon and print unique keyword ideas.
//
// npm install apify-client
// APIFY_TOKEN=... node javascript_example.mjs
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

const input = {
    keywords: ['dog bed'],
    sources: ['amazon'], // google, youtube, bing, amazon, duckduckgo
    country: 'us', // 21 Amazon marketplaces: us, ca, mx, br, gb, de, fr, it, es, nl, se, pl, tr, be, ae, sa, eg, in, jp, au, sg
    language: 'en',
    expansion: 'alphabet', // seed + a-z + 0-9 = 37 queries per keyword and source
    onlyNew: false,
    maxSuggestions: 1000,
};

// Starts the run and waits for it to finish.
const run = await client.actor('duongtuanvu1111/autocomplete-keyword-suggestions').call(input);
const { items } = await client.dataset(run.defaultDatasetId).listItems();

const errors = items.filter((row) => row.status === 'error');
for (const row of errors) console.log(`ERROR ${row.source} ${row.seedKeyword}: ${row.error}`);

const ideas = items.filter((row) => row.status === 'ok').map((row) => row.suggestion).sort();
console.log(`${ideas.length} keyword ideas:`);
console.log(ideas.join('\n'));
