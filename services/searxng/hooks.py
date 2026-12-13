"""Write SearXNG's settings.yml: the repo's copy, plus the paid search API keys.

The repo owns this file. Without it, the image's entrypoint writes its own
template on first start, which has no `json` format, so every API client
(Open WebUI, Hermes, Firecrawl) gets 403.

SearXNG can't read an engine's API key from the environment, so each key has
to be in the file itself. The keys come from this service's decrypted .env
(deploy-agent decrypts every service before running any hook):
BRAVE_SEARCH_API_KEY adds the `braveapi` engine and KAGI_API_KEY the `kagi`
one. Each is appended to the end of the repo's `engines:` list, which is why
that list must stay the file's last section. An engine whose key isn't set is
simply left out.

The written file holds those keys, so it's readable only by SearXNG's user.
"""

from __future__ import annotations

import json
import os

# The image's searxng user: its Dockerfile copies everything in as 977:977.
SEARXNG_UID = 977

# Engines that need a paid API key, by the .env variable holding it. In the
# order they're appended. `kagi` isn't in upstream's engine list at all, so
# its entry is complete (https://docs.searxng.org/dev/engines/online/kagi.html);
# it calls Kagi's Search API (kagi.com/api/v1/search) with the key.
PAID_ENGINES = {
    "BRAVE_SEARCH_API_KEY": """
  # Added by hooks.py from BRAVE_SEARCH_API_KEY.
  - name: braveapi
    api_key: {key}
    inactive: false
""",
    "KAGI_API_KEY": """
  # Added by hooks.py from KAGI_API_KEY.
  - name: kagi
    engine: kagi
    categories: [general, web]
    shortcut: kg
    kagi_categ: search
    api_key: {key}
    inactive: false
""",
}


def read_env(path) -> dict[str, str]:
    if not path.is_file():
        return {}
    values = {}
    for line in path.read_text().splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and not key.startswith("#"):
            values[key] = value
    return values


def render(ctx) -> str:
    settings = (ctx.service_dir / "settings.yml").read_text().rstrip("\n") + "\n"
    env = read_env(ctx.service_dir / ".env")
    for var, engine in PAID_ENGINES.items():
        key = env.get(var, "").strip()
        if key:
            # A JSON string is a valid YAML double-quoted scalar, whatever the key holds.
            settings += engine.format(key=json.dumps(key))
    return settings


def pre_deploy(ctx):
    config = ctx.appdata / "config"
    cache = ctx.appdata / "cache"
    settings = config / "settings.yml"
    cache.mkdir(parents=True, exist_ok=True)

    changed = ctx.write_if_changed(settings, render(ctx))

    if (settings.stat().st_mode & 0o777) != 0o600:
        os.chmod(settings, 0o600)
    for path in (config, cache, settings):
        st = path.stat()
        if (st.st_uid, st.st_gid) != (SEARXNG_UID, SEARXNG_UID):
            os.chown(path, SEARXNG_UID, SEARXNG_UID)

    # SearXNG reads settings.yml only at startup, so a change needs a
    # restart, which a truthy return asks for.
    return changed
