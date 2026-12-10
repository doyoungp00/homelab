# What it's for

[Firecrawl](https://github.com/firecrawl/firecrawl) reads web pages for AI. Given a URL, it loads the page (in a real browser when it needs JavaScript), strips menus, ads and markup, and returns the content as clean markdown. It can also search, through [SearXNG](../searxng/README.md), and crawl a whole site.

# Why it's needed

Raw HTML is mostly markup, so it fills a local model's limited context fast. Firecrawl hands [Open WebUI](../open-webui/README.md) and [Hermes Agent](../hermes-agent/README.md) only the text. Running it here keeps the whole loop local: no page or query goes to Firecrawl's paid cloud.

# Notes

1. Five containers, from upstream's [docker-compose.yaml](https://github.com/firecrawl/firecrawl/blob/main/docker-compose.yaml) but with its prebuilt images: `firecrawl` (the API and its workers, on port 3002), `firecrawl-playwright` (the headless browser), `firecrawl-db` (Postgres, holding the job queue), `firecrawl-rabbitmq` and `firecrawl-redis`. The three Firecrawl images all follow `:latest`, so they update together.

2. **The API has no login.** Self-hosted Firecrawl runs without API keys, so anything that can reach it can use it. That's why it has no Traefik route and no Homepage card. Clients reach it at `http://firecrawl:3002` on the `proxy` network.

3. `firecrawl-playwright` loads whatever URL it's asked for, so it's only on the stack's own `firecrawl` network, not `proxy`, and can't reach other services by container name. Firecrawl itself doesn't refuse internal addresses: its clients do (Open WebUI and Hermes both block private URLs before calling it).

4. It doesn't get past Cloudflare's bot check the way the paid service does (its "Fire-engine" isn't open source). For Hermes, the [flaresolverr-fetch skill](../hermes-agent/README.md) covers some of those pages.

5. Nothing is persisted: Postgres, RabbitMQ and Redis hold only jobs in flight, as upstream runs them. A restart drops any job that was running.

6. The queue database must stay named `postgres`, with user `postgres`: the image schedules its cleanup with pg_cron, which it pins to that database. Only the password (`FIRECRAWL_DB_PASSWORD`) is a secret.

7. Concurrency is turned down from upstream's defaults (`NUM_WORKERS_PER_QUEUE`, `CRAWL_CONCURRENT_REQUESTS`, `MAX_CONCURRENT_JOBS`, `BROWSER_POOL_SIZE`), which are sized for heavy crawling. The CPU and memory limits are upstream's: caps, not reservations.

8. Scraping and search don't need a model. The features that do (JSON extraction, summaries) can use an OpenAI-compatible endpoint on the local LLM box: add `FIRECRAWL_OPENAI_BASE_URL` (for example `http://<llm-box>:11434/v1` for Ollama), `FIRECRAWL_OPENAI_API_KEY` (any non-empty value if the server takes none) and `FIRECRAWL_MODEL_NAME` to `secret.sops.env`. Upstream says to test that path on its own; it's untested here.

9. Health: `http://firecrawl:3002/health/readiness` returns `{"status":"ok"}`. That only says the API is up. To test a real scrape, from any container on `proxy` that has curl:

   ```sh
   curl -s -X POST http://firecrawl:3002/v2/scrape -H 'Content-Type: application/json' -d '{"url": "https://example.com"}'
   ```
