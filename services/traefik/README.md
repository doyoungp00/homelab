# What it's for

Traefik is a reverse proxy that routes requests to each service by hostname and handles TLS certificates.

[Check out the project](https://traefik.io/traefik)

# Why it's needed

1. Every service is reached by a hostname like `<service>.example.com` over HTTPS, instead of `<ip>:<port>`. Routes are discovered from `traefik.*` labels on each container.

2. Certificates come from Let's Encrypt through Cloudflare's DNS challenge, so even LAN-only services get valid certificates without opening any ports.

3. All traffic on `websecure` passes through the CrowdSec bouncer and WAF.

4. It also routes `nas.example.com` to TrueNAS's own web UI on `${NAS_IP}:81`.

5. It also routes `t3.example.com` to [T3 Code](https://github.com/pingdotgg/t3code), which runs on its own VM outside this repo.

# Notes

1. Traefik uses ports 80 and 443, so ensure the host isn't already using them. The `nas.` route expects the NAS's own web UI on port 81 of `NAS_IP`.

2. The dashboard is only available through the `traefik` router, behind the Authentik login wall. The insecure API on port 8080 is disabled, since it would expose the full config (including `CROWDSEC_LAPI_KEY`) to every container on `proxy`. Homepage's widget can't get past the wall, so it reads `/api` through the `traefik-api` router instead: on the internal `traefik` entrypoint (:8080, not published), behind basic auth.

3. The basic auth hash uses `{SHA}` rather than bcrypt, because a `$` in the hash would be eaten by compose interpolation. That's only acceptable because the password is long and random.

4. If the public domains are proxied through Cloudflare, Cloudflare's IP ranges must be trusted, or CrowdSec will ban Cloudflare itself. See the commented lines in `compose.yaml`.

5. Access logs go to stdout for CrowdSec to read, and are capped at three 10MB files by the `logging` block.

6. The `authentik` middleware (the login wall) is declared here too, for the same reason as `crowdsec`: a router that references a missing middleware is dropped. See the Authentik README.

7. The `t3.` route expects T3 Code on port 3773 of `t3code.${DOMAIN_LOCAL}`, so AdGuard Home needs a DNS rewrite from that name to the VM. It skips the Authentik login wall, which T3 Code's apps can't pass, and only answers LAN and WireGuard clients. Port 3773 is plain HTTP, so the VM's firewall should only accept it from `HOST_IP`.
