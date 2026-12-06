Deploy Agent is the only service set up by hand. These steps bring up a fresh Docker host; the stack currently runs on an Ubuntu Server VM on Proxmox, with bulk storage NFS-mounted from a TrueNAS NAS.

Commands use `<appdata>` for the value of `MNT_APPDATA`.

# 1. Prepare the host

1. **Docker.** Install Docker Engine from Docker's own apt repository, not the snap, which can't bind-mount from `/mnt`.

2. **Ports.** Traefik needs 80 and 443, AdGuard Home needs 53, and Nextcloud AIO's interface needs 8080. On Ubuntu, `systemd-resolved` holds port 53 until `DNSStubListener=no` is set in `/etc/systemd/resolved.conf`. Confirm nothing is listening:

   ```bash
   sudo ss -tulnp | grep -E ':(53|80|443|123|8080|51820|8555)\s'
   ```

   The output must be empty.

3. **Storage.** Every `MNT_*` and `PATH_*` value in the secrets must exist on the host at that exact path.

   - `MNT_APPDATA` must be on a local disk. It holds the Postgres and SQLite databases, which corrupt on network shares.
   - The other paths are NFS mounts from the NAS. Each share needs **Maproot User** and **Maproot Group** set to `root`, since Immich and MeTube write as root inside their containers.
   - Refer to the NAS by a name in `/etc/hosts`, not by DNS. AdGuard Home runs in Docker on this host, so DNS isn't available when the mounts come up at boot.
   - Docker must start after the mounts (`RequiresMountsFor=` in a `docker.service` drop-in). Otherwise containers start early, and Docker creates empty local folders where the shares should be.

4. **GPU and CPU.** Jellyfin, Immich, Frigate and Firefox use the Intel iGPU at `/dev/dri`.

   - Pass the iGPU through to the VM and set the VM's CPU type to `host`. Frigate needs AVX2, which Proxmox's default CPU type lacks.
   - Frigate is pinned to `/dev/dri/renderD128`; check with `ls -l /dev/dri/by-path` that the iGPU is that node.
   - Run `getent group render video` and put those group IDs in Jellyfin's `group_add` ([jellyfin/compose.yaml](../jellyfin/compose.yaml)).

5. **Addresses.** `HOST_IP` is this host and `NAS_IP` is the NAS. Traefik routes `nas.${DOMAIN_LOCAL}` to `${NAS_IP}:81` ([traefik/compose.yaml](../traefik/compose.yaml)) and Homepage's TrueNAS widget polls `${NAS_IP}:444`, so the NAS's web UI is expected on those two ports. If you pick different ports, change them there too.

6. **Docker group.** Homepage's Docker cache (`docker-cache` in [homepage/compose.yaml](../homepage/compose.yaml)) runs as `user: "101:<docker gid>"` to read the Docker socket. Run `getent group docker` and put that group ID there, or Homepage shows no cards.

# 2. Create the `proxy` network

Every service, Deploy Agent included, joins this network as `external`, so it has to exist before anything starts:

```bash
sudo docker network create --subnet 172.16.25.0/24 proxy
```

The subnet is pinned in `scripts/deploy.py` (`PROXY_SUBNET`) because Glances, slskd and Homepage name its gateway, `172.16.25.1`, in their config.

# 3. Clone into the exact path that becomes the permanent `/repo` mount

```bash
sudo mkdir -p <appdata>/deploy-agent && cd <appdata>/deploy-agent
sudo git clone https://github.com/doyoungp00/homelab.git repo
sudo cp /path/to/age.key ./age.key   # Copied manually, never via git
sudo chmod 600 age.key
```

# 4. Decrypt `WEBHOOK_SECRET` to plaintext, once, by hand

The `deploy-agent` image already has `sops` and Python, so decrypt inside a throwaway container built from it. Nothing needs installing on the host.

```bash
cd <appdata>/deploy-agent
sudo docker build -t deploy-agent-bootstrap repo/services/deploy-agent

sudo docker run --rm -v "$PWD/repo:/repo" -v "$PWD/age.key:/run/secrets/age.key:ro" \
  -e SOPS_AGE_KEY_FILE=/run/secrets/age.key --workdir /repo --entrypoint python3 \
  deploy-agent-bootstrap -m scripts.decrypt_secrets --services deploy-agent
```

This writes `repo/services/deploy-agent/.env`, which holds the shared values (`MNT_APPDATA`, the domains) as well as `WEBHOOK_SECRET`. `--entrypoint python3` overrides the image's default (which launches `agent.py`), and `--workdir /repo` makes `scripts` resolve as a package the same way it does everywhere else in this repo.

To rotate the secret, use the same container to decrypt, edit, and re-encrypt:

```bash
echo "WEBHOOK_SECRET=$(openssl rand -hex 24)" | sudo tee repo/services/deploy-agent/.env

sudo docker run --rm -v "$PWD/repo:/repo" -v "$PWD/age.key:/run/secrets/age.key:ro" \
  -e SOPS_AGE_KEY_FILE=/run/secrets/age.key --workdir /repo --entrypoint python3 \
  deploy-agent-bootstrap -m scripts.encrypt_secrets --services deploy-agent

cd repo && sudo git add services/deploy-agent/secret.sops.env
sudo git commit -m "rotate deploy-agent webhook secret" && sudo git push
```

## Where `WEBHOOK_SECRET` is used

It authenticates the manual-trigger endpoint in [agent.py](agent.py)'s `Handler.do_POST`: a `POST /deploy` request is only honored if its `X-Deploy-Secret` header matches `WEBHOOK_SECRET` (read from the environment at startup), otherwise it gets a 401. Port 9000 isn't published on the host. The agent is reached through Traefik at `https://deploy-agent.${DOMAIN_LOCAL}`, behind the Authentik login wall, or from other containers on `proxy`, so this header is what stops another container from forcing a redeploy.

Easiest way to trigger a deploy: open `https://deploy-agent.${DOMAIN_LOCAL}` in a browser. It's a small GUI served by `agent.py` itself. Pick a service (or leave it on "All services"), enter the secret, and click Deploy. Watch the result in Dozzle or `docker logs deploy-agent`.

The same thing from the host, which also works before Traefik and Authentik are up (force-recreates every service):

```bash
sudo docker exec deploy-agent sh -c \
  'curl -fsS -X POST -H "X-Deploy-Secret: $WEBHOOK_SECRET" http://127.0.0.1:9000/deploy'
```

Add `?force=false` to the URL to only apply services whose directory changed (the same targeted behavior as a poll tick), or `?service=<name>` to redeploy exactly one service, which is always forced.

# 5. Launch

```bash
R=<appdata>/deploy-agent/repo/services/deploy-agent
sudo MNT_APPDATA=<appdata> docker compose -f $R/compose.yaml --project-directory $R up -d --build --force-recreate
sudo docker logs -f deploy-agent
```

`--force-recreate` matters here: `docker compose up` decides whether to recreate a container by hashing the resolved compose config, not by checking whether a rebuilt image's digest actually changed. Since `compose.yaml` itself rarely changes between `agent.py` edits, `--build` alone can produce a new image that `up` then leaves completely unused, silently keeping the old container running on the old code.

The agent only deploys what changed since the commit its clone is on. A clone made in step 3 is already up to date, so the log says "nothing to do" and no service starts. Trigger the first full deploy with the `docker exec` command above. It applies Traefik first, then every other service, and takes several minutes while the images download.

# 6. After the first deploy

1. **Nextcloud AIO.** Deploy Agent only starts the mastercontainer. Open `https://<HOST_IP>:8080`, by address and not by domain, and start the containers from there. See the [Nextcloud AIO README](../nextcloud-aio/README.md).

2. **Scrutiny collector.** The collector that reads the drives runs on the NAS and is started there by hand. See the [Scrutiny README](../scrutiny/README.md).

3. **Per-service setup.** Check the **Notes** in each service's README.

# 7. Authentik and logins

Most logins go through Authentik: a login wall in front of the admin tools, OIDC for apps with their own accounts, and LDAP for Jellyfin. The repo rebuilds Authentik's structure (groups, providers, applications, the LDAP flow) from `services/authentik/blueprints/`, and the client IDs and secrets in sops are reused, so both sides of every login still match. What isn't in the repo depends on whether appdata comes back.

Either way, `auth.${DOMAIN_PUBLIC}` must resolve before any login works: publicly (cloudflare-ddns), and from inside the LAN and from containers (hairpin NAT or an AdGuard rewrite). Until Authentik is up, every route behind the login wall, this agent's own page included, returns an error instead of a login page. That's expected, and the agent keeps polling and deploying regardless.

## Restoring appdata from a backup

Authentik's database brings back users, passwords, MFA, app passwords, user attributes, and the LDAP outpost's token, and each app's database brings back its own OIDC settings. Only check that `${MNT_APPDATA}/authentik/data` is still owned by `568` (`sudo chown -R 568:568 ${MNT_APPDATA}/authentik/data`).

Copy appdata with owners kept as numbers (`rsync -aH --numeric-ids`), with every container on the old host stopped. If the old host granted the apps user (`568`) access through filesystem ACLs rather than ownership, as a TrueNAS dataset does, those ACLs don't survive the copy, and containers running as `568` fail with "permission denied" on folders owned by someone else. Hand each such folder to them: `chown -R 568:568` on the appdata folders mounted by services with `user: "568:568"` in their `compose.yaml`, and on `dockhand/data` and `homepage`. Leave the database folders (`*/postgres`, `*/db_data`, `immich/redis`) and `traefik/acme.json` alone: Postgres and Traefik refuse to start if their permissions are loosened. To find anything missed, look for `EACCES` or `permission denied` in the container logs after the first deploy.

Nextcloud AIO keeps its state in Docker volumes named `nextcloud_aio_*`, not in appdata. Stop its containers cleanly on the old host (database last), copy those volumes into the new host's Docker volume directory, and restart Docker before the first deploy. Or use AIO's own Borg backup and restore.

## Starting without appdata

Before the first deploy, create `${MNT_APPDATA}/authentik/data` owned by `568`. Then, after it:

1. Set the `akadmin` password at `https://auth.${DOMAIN_PUBLIC}/if/flow/initial-setup/`, and keep that account as the way back in.

2. Check that **Customization → Blueprints** shows every `homelab - …` blueprint as successful.

3. Recreate each person as in "Adding a person" in the Authentik README: username, email, groups, MFA, and a `nextcloud_uid` attribute where their Nextcloud ID differs from their username.

4. The new LDAP outpost has a new token, so the `LDAP_OUTPOST_TOKEN` in `authentik/secret.sops.env` is stale. Copy the new one from **Applications → Outposts → LDAP → View Deployment Info**, push it, and let the agent redeploy Authentik. Everyone creates a new Jellyfin app password.

5. In each app that starts empty, create its first admin with a password first; most can't be configured before they have one. That account is also the app's way back in if Authentik is down. Then set up the app's side of OIDC from its README ("Setting up OIDC") for Immich, Cleanuparr (arr-stack README), Dockhand, BookOrbit, and Nextcloud. Karakeep, wg-easy, Dawarich, and Vaultwarden read theirs from `compose.yaml` and need nothing.

## If Authentik is down

Password logins keep working wherever they're still enabled, and `akadmin` is a local account. Pages behind the login wall stay unreachable; to open them in an emergency, revert the `traefik.http.routers.<name>.middlewares=authentik@docker` labels and push, since the agent deploys from git without Authentik.
