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

# Setting up

After the first deploy, once per fresh install:

1. Log in as an admin through Authentik.
2. In **Admin Settings → Connections**, add an OpenAI-compatible connection with its API key (OpenAI, OpenRouter, or another provider), and pick which models are visible to users under **Admin Settings → Models**.
