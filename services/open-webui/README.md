# What it's for

[Open WebUI](https://github.com/open-webui/open-webui) is a chat interface for AI models, like ChatGPT's, that talks to any OpenAI-compatible API. It keeps each person's chats, uploaded documents, and prompts on the NAS.

# Why it's needed

One place for everyone in the household to use AI models, with their own chat history, without each person needing a separate subscription or account with every provider. API keys are entered once, by an admin.

# Notes

1. It's at `open-webui.${DOMAIN_LOCAL}`. It isn't behind the Authentik login wall, which is admins only, so family can use it too. Login is through Authentik OIDC only: the password form and local sign-up are turned off.

2. Roles come from Authentik groups on every login (`ENABLE_OAUTH_ROLE_MANAGEMENT`): `admins` become Open WebUI admins, `family` become users, and anyone in neither is refused. To change someone's role, change their group in Authentik; a change made in Open WebUI's admin panel is undone at their next login.

3. There's no Ollama on this host, so its connection is off (`ENABLE_OLLAMA_API=false`). Model providers are added in **Admin Settings → Connections** and stored in Open WebUI's database, along with their API keys. They're not in this repo.

4. Many of Open WebUI's settings are read from the environment only on the first start, then kept in its database and edited from the admin panel. Changing one of those in `compose.yaml` afterwards does nothing until it's reset in the UI as well. Login and role settings are the ones this matters for.

5. Everything is in `${MNT_APPDATA}/open-webui/data`: the SQLite database, uploads, and the embedding model it downloads on first start for document search. The first start takes a few minutes while that downloads; the healthcheck allows for it.

6. `WEBUI_SECRET_KEY` signs sessions. Changing it logs everyone out.

7. Web search: a fresh install starts with [SearXNG](../searxng/README.md) finding pages and [Firecrawl](../firecrawl/README.md) reading them, at `http://searxng:8080/search` and `http://firecrawl:3002` on the `proxy` network, with no API keys. Searches run one at a time (`WEB_SEARCH_CONCURRENT_REQUESTS=1`): a burst of them is what gets engines to answer SearXNG with CAPTCHAs. Keep the search engine on SearXNG and give SearXNG the paid API keys instead (SearXNG README, note 6): it then searches Kagi, Brave and the free engines together and merges the results. Picking Kagi or Brave here would search only that one, and a Kagi or Brave *tool* attached to a model only runs when the model chooses it over the built-in web search. These are first-start settings (note 4): on an install that already existed, the compose values do nothing, and everything is set in **Admin Settings → Web Search** (step 3 of "Setting up").

# Setting up

After the first deploy, once per fresh install:

1. Log in as an admin through Authentik.
2. In **Admin Settings → Connections**, add an OpenAI-compatible connection with its API key (OpenAI, OpenRouter, or another provider), and pick which models are visible to users under **Admin Settings → Models**.
3. In **Admin Settings → Web Search**, check what the first start set, or set it by hand on an install that predates these settings (note 7):
   - **Web Loader Engine**: `firecrawl`, with base URL `http://firecrawl:3002` and the API key left blank.
   - **Concurrent Requests**: `1`.
   - **Search engine**: `searxng` with query URL `http://searxng:8080/search`. Paid engines like Kagi and Brave are added in SearXNG, not here (note 7).
