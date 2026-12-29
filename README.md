# Homelab

Docker Compose services for a self-hosted homelab. They run on a dedicated Ubuntu VM on Proxmox, with media, photos and other bulk storage NFS-mounted from a TrueNAS NAS. Every service is defined in this repo, with its secrets encrypted by [sops](https://github.com/getsops/sops). Changes pushed to `main` are deployed automatically by [Deploy Agent](services/deploy-agent/README.md).

# Services

| Service                                                                                                                                                                                                       | Description                                                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/adguard-home.svg" width="20" height="20" alt="" align="absmiddle"> [AdGuard Home](services/adguardhome/README.md)                                     | Local DNS server with network-wide ad blocking and local domain rewrites |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/adguardhome-sync.svg" width="20" height="20" alt="" align="absmiddle"> [AdGuardHome Sync](services/adguardhome/README.md)                             | Keeps the NAS's replica DNS server identical to the main one             |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/anki.svg" width="20" height="20" alt="" align="absmiddle"> [Anki Sync](services/anki-sync/README.md)                                                  | Sync server for Anki flashcards                                          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/authentik.svg" width="20" height="20" alt="" align="absmiddle"> [Authentik](services/authentik/README.md)                                             | Single sign-on and user directory for every service                      |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/bazarr.svg" width="20" height="20" alt="" align="absmiddle"> [Bazarr](services/arr-stack/README.md)                                                   | Fetches subtitles for movies and TV shows                                |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/bookorbit.png" width="20" height="20" alt="" align="absmiddle"> [BookOrbit](services/bookorbit/README.md)                                             | Ebook and audiobook library with reading progress                        |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/changedetection.svg" width="20" height="20" alt="" align="absmiddle"> [changedetection.io](services/changedetection/README.md)                        | Watches web pages for changes and sends alerts                           |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/linux.svg" width="20" height="20" alt="" align="absmiddle"> [Chrony](services/chrony/README.md)                                                       | Local NTP server for devices without internet access                     |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/cleanuparr.png" width="20" height="20" alt="" align="absmiddle"> [Cleanuparr](services/arr-stack/README.md)                                           | Advanced download management for the Servarr ecosystem                   |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/cloudflare.svg" width="20" height="20" alt="" align="absmiddle"> [Cloudflare DDNS](services/cloudflare-ddns/README.md)                                | Keeps public DNS records pointed at the public IP                        |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/coder.svg" width="20" height="20" alt="" align="absmiddle"> [code-server](services/code-server/README.md)                                             | VS Code in the browser, with the tools to work on this repo              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/crowdsec.svg" width="20" height="20" alt="" align="absmiddle"> [CrowdSec](services/crowdsec/README.md)                                                | Intrusion detection and WAF for Traefik                                  |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/crowdsec.svg" width="20" height="20" alt="" align="absmiddle"> [CrowdSec Web UI](services/crowdsec/README.md)                                         | Dashboard for CrowdSec alerts, bans, and attack trends                   |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/dawarich.svg" width="20" height="20" alt="" align="absmiddle"> [Dawarich](services/dawarich/README.md)                                                | Location history tracker                                                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/git.svg" width="20" height="20" alt="" align="absmiddle"> [Deploy Agent](services/deploy-agent/README.md)                                             | Deploys changes pushed to this repo                                      |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/dockhand.svg" width="20" height="20" alt="" align="absmiddle"> [Dockhand](services/dockhand/README.md)                                                | Docker container and stack management UI                                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/dozzle.svg" width="20" height="20" alt="" align="absmiddle"> [Dozzle](services/dozzle/README.md)                                                      | Real-time container logs                                                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/file-browser.svg" width="20" height="20" alt="" align="absmiddle"> [File Browser](services/filebrowser/README.md)                                     | Web-based file manager for the NAS                                       |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/firecrawl.svg" width="20" height="20" alt="" align="absmiddle"> [Firecrawl](services/firecrawl/README.md)                                             | Turns web pages into clean markdown for AI, self-hosted                  |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/firefox.svg" width="20" height="20" alt="" align="absmiddle"> [Firefox](services/firefox/README.md)                                                   | Web browser tunneled through its own VPN connection                      |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/flaresolverr.svg" width="20" height="20" alt="" align="absmiddle"> [Flaresolverr](services/arr-stack/README.md)                                       | Solves Cloudflare challenges for Prowlarr's indexers and Hermes          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/frigate.svg" width="20" height="20" alt="" align="absmiddle"> [Frigate](services/frigate/README.md)                                                   | NVR with object detection for IP cameras                                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/gatus.svg" width="20" height="20" alt="" align="absmiddle"> [Gatus](services/gatus/README.md)                                                         | Health and uptime dashboard                                              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/gatus.svg" width="20" height="20" alt="" align="absmiddle"> [Gatus Generator](services/gatus/README.md)                                               | Generates Gatus's config from `gatus.*` container labels                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/glances.svg" width="20" height="20" alt="" align="absmiddle"> [Glances](services/glances/README.md)                                                   | Host system monitor                                                      |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/gluetun.svg" width="20" height="20" alt="" align="absmiddle"> [Gluetun](services/arr-stack/README.md)                                                 | VPN tunnel shared by Prowlarr, qBittorrent, and Suwayomi-Server          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/hermes-agent.svg" width="20" height="20" alt="" align="absmiddle"> [Hermes Agent](services/hermes-agent/README.md)                                    | Personal AI agent with GBrain memory and an Obsidian wiki                |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/homepage.svg" width="20" height="20" alt="" align="absmiddle"> [Homepage](services/homepage/README.md)                                                | Dashboard for every service                                              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/immich.svg" width="20" height="20" alt="" align="absmiddle"> [Immich](services/immich/README.md)                                                      | Photo and video library                                                  |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/immich-public-proxy.svg" width="20" height="20" alt="" align="absmiddle"> [Immich Public Proxy](services/immich/README.md)                            | Serves Immich shared links publicly without exposing Immich              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/jdownloader.png" width="20" height="20" alt="" align="absmiddle"> [JDownloader 2](services/jdownloader/README.md)                                     | Downloads from file hosts                                                |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/png/jdownloader.png" width="20" height="20" alt="" align="absmiddle"> [JDWeb](services/jdownloader/README.md)                                             | Phone-friendly web app for JDownloader, no cloud account                 |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/jellyfin.svg" width="20" height="20" alt="" align="absmiddle"> [Jellyfin](services/jellyfin/README.md)                                                | Movie and TV streaming                                                   |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/karakeep.svg" width="20" height="20" alt="" align="absmiddle"> [Karakeep](services/karakeep/README.md)                                                | Bookmarking with page archiving and search                               |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/metube.svg" width="20" height="20" alt="" align="absmiddle"> [MeTube](services/metube/README.md)                                                      | Downloads videos from websites with yt-dlp                               |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/navidrome.svg" width="20" height="20" alt="" align="absmiddle"> [Navidrome](services/navidrome/README.md)                                             | Music streaming                                                          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/ntfy.svg" width="20" height="20" alt="" align="absmiddle"> [ntfy](services/ntfy/README.md)                                                            | Simple HTTP pub-sub notifications                                        |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/open-webui.svg" width="20" height="20" alt="" align="absmiddle"> [Open WebUI](services/open-webui/README.md)                                          | Chat interface for AI models                                             |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/nextcloud.svg" width="20" height="20" alt="" align="absmiddle"> [Nextcloud AIO](services/nextcloud-aio/README.md)                                     | Cloud storage, contacts, and calendars                                   |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/prowlarr.svg" width="20" height="20" alt="" align="absmiddle"> [Prowlarr](services/arr-stack/README.md)                                               | Indexer manager for Radarr and Sonarr                                    |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/qbittorrent.svg" width="20" height="20" alt="" align="absmiddle"> [qBittorrent](services/arr-stack/README.md)                                         | BitTorrent client                                                        |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/radarr.svg" width="20" height="20" alt="" align="absmiddle"> [Radarr](services/arr-stack/README.md)                                                   | Monitors, downloads, and organizes movies                                |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/scrutiny.svg" width="20" height="20" alt="" align="absmiddle"> [Scrutiny](services/scrutiny/README.md)                                                | Hard drive S.M.A.R.T. monitoring                                         |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/searxng.svg" width="20" height="20" alt="" align="absmiddle"> [SearXNG](services/searxng/README.md)                                                   | Private metasearch engine, also the search backend for AI                |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/seerr.svg" width="20" height="20" alt="" align="absmiddle"> [Seerr](services/arr-stack/README.md)                                                     | Movie and TV show requests for Radarr and Sonarr                         |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/slskd.svg" width="20" height="20" alt="" align="absmiddle"> [slskd](services/slskd/README.md)                                                         | Soulseek client                                                          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/sonarr.svg" width="20" height="20" alt="" align="absmiddle"> [Sonarr](services/arr-stack/README.md)                                                   | Monitors, downloads, and organizes TV shows                              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/speedtest-tracker.svg" width="20" height="20" alt="" align="absmiddle"> [Speedtest Tracker](services/speedtest-tracker/README.md)                     | Scheduled internet speed tests with result history                       |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/suwayomi.svg" width="20" height="20" alt="" align="absmiddle"> [Suwayomi Downloads Processor](services/suwayomi-server-downloads-processor/README.md) | Moves Suwayomi downloads into its local library                          |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/suwayomi.svg" width="20" height="20" alt="" align="absmiddle"> [Suwayomi-Server](services/arr-stack/README.md)                                        | Manga reader and downloader                                              |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/traefik.svg" width="20" height="20" alt="" align="absmiddle"> [Traefik](services/traefik/README.md)                                                   | Reverse proxy with automatic TLS certificates                            |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/vaultwarden.svg" width="20" height="20" alt="" align="absmiddle"> [Vaultwarden](services/vaultwarden/README.md)                                       | Bitwarden-compatible password and secrets manager                        |
| <img src="https://cdn.jsdelivr.net/gh/selfhst/icons/svg/wireguard.svg" width="20" height="20" alt="" align="absmiddle"> [wg-easy](services/wg-easy/README.md)                                                 | WireGuard VPN server                                                     |

# Retired services

Services that used to run here, and why they moved or were dropped.

- **Home Assistant** moved to its own device. The NAS is plugged into a smart plug that reports its power draw and can switch it off and on remotely, and Home Assistant is what reads and controls that plug. While Home Assistant ran on the NAS, it went down whenever the NAS did, so the plug couldn't be used to power-cycle a hung NAS, and the power readings stopped exactly when they mattered. On separate hardware, it keeps working when the NAS doesn't.

# Project structure

```
.
├── scripts/                  Deployment and secret management tooling
│   ├── deploy.py             Applies `docker compose up` to changed services
│   ├── hooks.py              Runs each service's pre/post-deploy hooks
│   ├── decrypt_secrets.py    secret.sops.env -> .env
│   ├── encrypt_secrets.py    .env -> secret.sops.env
│   └── sops_common.py        Shared sops helpers
├── services/
│   ├── shared/env/           Values shared by every service
│   │   ├── base.env          Non-secret values (PUID, PGID)
│   │   └── secret.sops.env   Shared secrets (domains, mount paths, host and NAS IPs)
│   └── <service>/
│       ├── compose.yaml      The service's compose project
│       ├── secret.sops.env   Encrypted service-specific secrets (optional)
│       ├── hooks.py          Places config under appdata before deploy (optional)
│       ├── Dockerfile        For custom-built images (optional)
│       └── README.md         What it's for, why it's needed, notes
├── tests/                    pytest suite for scripts/
└── .sops.yaml                Encrypts every secret.sops.env with the age key
```

**Services.** Each directory under `services/` is its own compose project. All services join the external `proxy` network (pinned to `172.16.25.0/24`, created by hand during setup), and are configured through labels:

- `traefik.*` for routing and TLS through [Traefik](services/traefik/README.md)
- `homepage.*` for a card on the [Homepage](services/homepage/README.md) dashboard
- `gatus.*` for health checks in [Gatus](services/gatus/README.md)

**Secrets.** Secrets live in `secret.sops.env` files, encrypted with an age key that is never committed. `decrypt_secrets.py` merges the shared secrets with a service's own and writes a plaintext `.env` (gitignored) next to its `compose.yaml`. To change a secret, decrypt it, edit the `.env`, then run `encrypt_secrets.py`.

```bash
export SOPS_AGE_KEY_FILE=/path/to/age.key
python -m scripts.decrypt_secrets --services <name>
python -m scripts.encrypt_secrets --services <name>
```

**Deployment.** Deploy Agent polls `main` every 15 minutes. For each service whose directory changed, it decrypts secrets, runs `hooks.py`, and runs `docker compose up -d`. Changes under `services/shared/` redeploy every service. Deploys can also be triggered by hand from its web UI.

**Tests.** Run with `pip install -r requirements-dev.txt && pytest`.

# Setup

Only Deploy Agent is set up by hand. Once it's running, it deploys every other service. Follow [first-setup.md](services/deploy-agent/first-setup.md) to:

1. Prepare the host: ports, storage mounts, and GPU access.
2. Create the `proxy` network.
3. Clone this repo into Deploy Agent's appdata and copy in the age key.
4. Decrypt Deploy Agent's `WEBHOOK_SECRET`.
5. Build and launch Deploy Agent, then trigger the first full deploy.

The first deploy starts every service and can take several minutes. Some settings live in each service's own database rather than in this repo, so they need doing by hand afterwards. See [After a fresh deploy](#after-a-fresh-deploy).

# After a fresh deploy

What to do by hand when services start with empty appdata, either on a new host or after their data is lost. Restoring appdata from a backup makes all of this unnecessary. Work top to bottom: later steps need the earlier ones.

Things that run on the NAS (the AdGuard Home replica, the Scrutiny collector) keep their own data and aren't affected.

## 1. DNS

[AdGuard Home](services/adguardhome/README.md) starts unconfigured, and no `${DOMAIN_LOCAL}` hostname resolves until it's set up.

- [ ] Run its first-time setup with `ADGUARD_HOMEPAGE_USER` and `ADGUARD_HOMEPAGE_PASS` from its `secret.sops.env` as the login. Homepage's widget and AdGuardHome Sync both log in with it.
- [ ] Add the DNS rewrites:
  - [ ] Local domains (`<service>.${DOMAIN_LOCAL}`) → `HOST_IP`.
  - [ ] Optionally, NTP hostnames hard-coded in devices → `HOST_IP`, for [Chrony](services/chrony/README.md).
- [ ] Set filters, upstream servers, and clients. Sync copies all of it to the replica within 15 minutes.

## 2. Single sign-on

Blueprints create Authentik's groups, providers, and applications on their own (**Customization → Blueprints** should show every `homelab - *` entry as successful). People aren't created by blueprints.

- [ ] Finish [Authentik](services/authentik/README.md)'s initial setup at `https://auth.${DOMAIN_PUBLIC}/if/flow/initial-setup/`.
- [ ] Create each person and add them to `admins` or `family`. See "Adding a person" in its README.

## 3. Logins configured inside each app

Authentik's side is in this repo. The app's side is stored in the app's database and has to be entered again. Each README has the field-by-field steps:

- [ ] [BookOrbit](services/bookorbit/README.md): create the first admin with `SETUP_BOOTSTRAP_TOKEN`, then "Setting up OIDC".
- [ ] [Cleanuparr](services/arr-stack/README.md): "Setting up OIDC".
- [ ] [CrowdSec Web UI](services/crowdsec/README.md): "Setting up the web UI". It also needs the LAPI registration redone if CrowdSec's own data was lost.
- [ ] [Dockhand](services/dockhand/README.md): "Setting up OIDC".
- [ ] [Immich](services/immich/README.md): "Setting up OIDC", and set the external domain (see "Sharing with family").
- [ ] [Jellyfin](services/jellyfin/README.md): "Setting up LDAP".
- [ ] [Nextcloud AIO](services/nextcloud-aio/README.md): "Setting up OIDC".

Karakeep, Dawarich, Dozzle, Open WebUI, wg-easy, and Vaultwarden read their login settings from this repo and need nothing here.

## 4. Other in-app setup

- [ ] [Navidrome](services/navidrome/README.md): create each person's account (it doesn't use Authentik), enable the lyrics plugin under **Settings → Plugins**, and turn on **Write lyrics to sidecar files** (notes 3 and 5).
- [ ] [qBittorrent](services/arr-stack/README.md): enable "Bypass authentication for clients on localhost", or Gluetun can't set the forwarded port (note 4).
- [ ] Sonarr, Radarr, Prowlarr, Bazarr, and Seerr: reconnect them to each other, to qBittorrent, and to Jellyfin. Those connections are in their own databases, and each app generates a new API key on a fresh start.
- [ ] [JDownloader 2](services/jdownloader/README.md): add `firefox-gluetun` as an HTTP proxy in the Connection Manager and untick **No Proxy** (see "Routing through the VPN"), then turn on the Deprecated API and create JDWeb's account (see "JDWeb").
- [ ] [Hermes Agent](services/hermes-agent/README.md): pin its web backends, initialize gbrain, mint its token, and connect Hermes to it (see "Setting up").
- [ ] [Open WebUI](services/open-webui/README.md): add a model provider connection and its API key, and check the web search settings, re-entering the search engine's API key if it uses a paid one (see "Setting up").

## 5. Homepage widget keys

Some widgets use a key that's created inside the app, so the value in `secret.sops.env` stops working when the app's data is lost. For each one, create a new key in the app, put it in that service's `secret.sops.env`, and push. Until then the widget shows an error, but the card still links to the service.

| Widget                                                    | Secret                                                | Where it comes from                                                |
| --------------------------------------------------------- | ----------------------------------------------------- | ------------------------------------------------------------------ |
| [AdGuard Home](services/adguardhome/README.md)            | `ADGUARD_HOMEPAGE_USER`, `ADGUARD_HOMEPAGE_PASS`      | The login from step 1                                              |
| [Bazarr](services/arr-stack/README.md)                    | `BAZARR_HOMEPAGE_KEY`                                 | Bazarr's API key, in its settings                                  |
| [BookOrbit](services/bookorbit/README.md)                 | `BOOKORBIT_HOMEPAGE_KEY`                              | An API key named `homepage` (see "Homepage widget")                |
| [Dockhand](services/dockhand/README.md)                   | `DOCKHAND_HOMEPAGE_KEY`                               | An API token named `homepage` (see "Homepage widget")              |
| [File Browser](services/filebrowser/README.md)            | `FILEBROWSER_USER`, `FILEBROWSER_PASS`                | A File Browser account with this login                             |
| [Immich](services/immich/README.md)                       | `IMMICH_HOMEPAGE_KEY`                                 | An API key from an admin's account settings                        |
| [Jellyfin](services/jellyfin/README.md)                   | `JELLYFIN_HOMEPAGE_KEY`                               | **Dashboard → API Keys**                                           |
| [Karakeep](services/karakeep/README.md)                   | `KARAKEEP_HOMEPAGE_KEY`                               | An API key from its user settings                                  |
| [Navidrome](services/navidrome/README.md)                 | `NAVIDROME_HOMEPAGE_TOKEN`, `NAVIDROME_HOMEPAGE_SALT` | The Subsonic token (`md5(password + salt)`) of a Navidrome account |
| [Nextcloud AIO](services/nextcloud-aio/README.md)         | `NEXTCLOUD_HOMEPAGE_USER`, `NEXTCLOUD_HOMEPAGE_PASS`  | A Nextcloud account with this login                                |
| [Radarr](services/arr-stack/README.md)                    | `RADARR_HOMEPAGE_KEY`                                 | **Settings → General → API Key**                                   |
| [Seerr](services/arr-stack/README.md)                     | `SEERR_HOMEPAGE_KEY`                                  | **Settings → General → API Key**                                   |
| [Sonarr](services/arr-stack/README.md)                    | `SONARR_HOMEPAGE_KEY`                                 | **Settings → General → API Key**                                   |
| [Speedtest Tracker](services/speedtest-tracker/README.md) | `SPEEDTEST_HOMEPAGE_KEY`                              | An API token from its settings                                     |

ntfy, slskd, Traefik, and wg-easy take their widget credentials from this repo and need nothing here.
