# What it's for

[SearXNG](https://github.com/searxng/searxng) is a metasearch engine: it sends a search to Google, Bing, DuckDuckGo and others, merges what they return, and gives back the results as a web page or as JSON. Nothing is tracked and no API key is needed.

# Why it's needed

It's the search half of the local AI setup. [Open WebUI](../open-webui/README.md), [Hermes Agent](../hermes-agent/README.md) and [Firecrawl](../firecrawl/README.md) ask it for pages about a question, and Firecrawl reads those pages. It needs no paid search API, though it can add Brave's (note 6).

It's also usable as an ordinary search page, at `searxng.${DOMAIN_LOCAL}`.

# Notes

1. `settings.yml` is the repo's: `hooks.py` writes it to `${MNT_APPDATA}/searxng/config` on every deploy, with the Brave key added (note 6), and a change restarts SearXNG. It turns on the `json` format, which the AI services need. The image's own default leaves it off, and every API request then gets 403.

2. The limiter (bot protection) is off. It's meant for public instances, the AI services would trip it, and it would need a Valkey server.

3. The web page is behind the Authentik login wall (admins only). The AI services call `searxng:8080` on the `proxy` network directly, with no login.

4. `SEARXNG_SECRET` in `secret.sops.env` overrides `secret_key` in `settings.yml`, so the real key isn't in the repo. Changing it only resets people's search preferences.

5. Engines: on top of upstream's defaults (DuckDuckGo and Wikipedia for general searches), `settings.yml` turns on Brave, Bing, Mojeek and Startpage, so one blocked engine doesn't empty the results. Google stays off, as upstream ships it: its blocking is the most persistent. Entries under `engines:` are merged into upstream's list by `name`, changing only the keys given.

6. With `BRAVE_SEARCH_API_KEY` in `secret.sops.env`, SearXNG also searches through Brave's paid Search API (the `braveapi` engine), which never answers with a CAPTCHA. Every search uses one query of that key's quota, including each search Hermes and Firecrawl make. SearXNG can't read an engine's key from the environment, so `hooks.py` appends the engine, key included, to the end of `engines:` in the written copy; keep `engines:` the last section of `settings.yml`. Without the key, the engine is left out. The written file is readable only by SearXNG's user (977, which its Dockerfile copies its files as).

7. Searches go out from the home's IP address, not a VPN. Search engines answer scrapers with CAPTCHAs, most often when many searches arrive at once. SearXNG then suspends that engine for an hour (`search.suspended_times`) and answers from the others. A VPN wouldn't help: its exit addresses are flagged more often than a home one. If an engine keeps failing, turn it off in `settings.yml` with `disabled: true`.
