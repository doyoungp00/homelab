# What it's for

CrowdSec is an intrusion detection engine. It reads Traefik's access log, detects malicious behaviour (scanners, brute force, exploit attempts), and bans the offending IPs. It also runs an AppSec(WAF) listener that inspects each request before it reaches a backend.

[Check out the project](https://www.crowdsec.net)

# Why it's needed

1. Some services are exposed to the internet through `DOMAIN_PUBLIC` (Nextcloud, Jellyfin, Navidrome). CrowdSec coupled with the bouncer plugin in Traefik blocks known bad IPs and suspicious requests before they reach those services.

2. The bouncer middleware is applied on Traefik's `websecure` entrypoint rather than per router, so every service behind Traefik is covered automatically, including ones added later.

# Notes

1. `/etc/crowdsec` is not persisted. Hub collections are installed at every boot from the `COLLECTIONS` environment variable, so anything installed by hand with `cscli` is lost on restart. Add it to `COLLECTIONS` instead.

2. `acquis.yaml` is synced into appdata by `hooks.py` on every deploy. Edit the copy in this repo, not the one in appdata.

3. LAN and WireGuard clients (RFC1918 addresses) skip both the bouncer and the WAF. This is set in Traefik's labels to avoid locking yourself out of the admin UIs from inside the network.

4. If the public domains are proxied through Cloudflare (orange cloud), the real client IP arrives behind a Cloudflare edge IP. Without trusting Cloudflare's ranges in Traefik, CrowdSec will ban Cloudflare and all public services go dark. See the commented lines in Traefik's `compose.yaml`.

5. The bouncer fails open. If CrowdSec is down, traffic still flows, but no new bans are made. This is a deliberate decision that prioritizes network connectivity before security.

6. CrowdSec Web UI is at `crowdsec.${DOMAIN_LOCAL}`, behind the Authentik login wall and its own OIDC login (`authentik/blueprints/crowdsec-web-ui.yaml`). Only `admins` get in, as administrators; anyone else is refused. Unlike CrowdSec itself it has state worth keeping in `${MNT_APPDATA}/crowdsec/web-ui`: its users, notification rules, and the session and notification secrets it generates on first start.

7. The web UI connects to LAPI as a watcher machine named `crowdsec-web-ui`. That registration lives in CrowdSec's database under `data/`, not in this repo, so it has to be redone if that data is lost. See "Setting up the web UI" below.

# Setting up the web UI

1. Register the web UI with LAPI, using `CROWDSEC_WEB_UI_LAPI_PASSWORD` from `crowdsec/secret.sops.env`. Keep `-f /dev/null`: without it, `cscli` overwrites CrowdSec's own credentials file.

   ```bash
   docker exec crowdsec cscli machines add crowdsec-web-ui --password '<CROWDSEC_WEB_UI_LAPI_PASSWORD>' -f /dev/null
   ```

   To change the password later, update the secret, rerun this with `--force`, and redeploy.

2. Open `crowdsec.${DOMAIN_LOCAL}` and create the first administrator with a password. Keep it as a way back in if Authentik is down.

3. Sign in with Authentik in a private window and check that you land as an administrator. An Authentik login is a separate account from the password one; link them from the password account's settings if you want one account.

4. Optionally, add an ntfy channel under **Notifications** for new bans or a LAPI outage.
