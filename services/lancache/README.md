# What it's for

Lancache is a caching proxy for game downloads. The first time a PC on the LAN downloads a Steam game, Lancache saves a copy on the NAS. After that, installs and updates of that game on any PC come from the NAS instead of the internet. Steam Prefill downloads chosen games through the cache at 04:00 and 16:00, so they're already cached before anyone plays.

[Check out Lancache](https://lancache.net) · [Check out Steam Prefill](https://github.com/tpill90/steam-lancache-prefill)

# Why it's needed

With a slow internet link, installing a prefilled game doesn't use the internet connection, and runs at LAN speed.

# Notes

1. Only Steam goes through the cache. Steam looks up `lancache.steamcontent.com`. When that resolves to a LAN address, Steam sends its downloads there over plain HTTP. Traefik owns port 80 on `HOST_IP`, so it hands Lancache every request whose user agent is Steam's. To make that work, Traefik's HTTP-to-HTTPS redirect was lowered to priority 1. Other launchers (Epic, Battle.net and so on) would need their whole CDN domains pointed at the cache, plus HTTPS passthrough, and aren't set up.

2. That route on port 80 only accepts private (RFC1918) addresses, in case port 80 is forwarded from the internet. Its requests are left out of Traefik's access log: there's one per 1 MB chunk, and CrowdSec reads that log.

3. The cache is in `MNT_LANCACHE` (this service's secret, `/mnt/Hardpoint/lancache`), on the NAS's bulk pool, and is capped at 500 GB (`CACHE_DISK_SIZE`). When it's full, Lancache evicts the least recently used data. Logs go to `${MNT_APPDATA}/lancache/logs`.

4. Lancache's nginx runs as `www-data` (UID 33), not `568`, so the NFS share has to let that user write. The cached data can be deleted at any time, since it just downloads again.

5. Lancache resolves the real Steam servers through public DNS (`8.8.8.8`, the image's default), not AdGuard. Through AdGuard, it would get its own address back for `lancache.steamcontent.com`.

6. The AdGuard rewrite is synced to the replica too. While the Docker VM is down, Steam downloads fail. They don't fall back to the internet. To download in that state, remove the rewrite on the main instance, or temporarily point the PC at another DNS server.

7. Steam Prefill runs at 04:00 and 16:00 (`TZ` from the shared env) and downloads every game picked with `select-apps`, for both Windows and Linux (`--os windows linux`). Linux PCs running a game through Proton download its Windows files, so the Windows files cover those; the Linux files are for games with a native Linux version. Files shared by both versions are cached once, but a native Linux game's OS-specific files take space twice. A game that's already cached and up to date is skipped, so a run only downloads new games and updates. A redeploy doesn't trigger a run, but it does stop one in progress when it recreates the container; the next run picks up where the cache left off. It finds the cache through a network alias for `lancache.steamcontent.com` on `proxy`, which Docker's DNS answers before AdGuard is asked, so it doesn't go through Traefik.

8. Prefill's Steam login token and game list are in `${MNT_APPDATA}/lancache/steam-prefill`. The password is used once, at first login, and is not saved.

# Setup

1. On TrueNAS, create the `lancache` dataset, share it over NFS, and mount it at `/mnt/Hardpoint/lancache` on the Docker VM, the same way as the other Hardpoint shares. UID 33 must be able to write to it (see note 4).

2. In AdGuard Home on the main instance, add a DNS rewrite: `lancache.steamcontent.com` → `HOST_IP`. Restart Steam on each PC afterwards, because it only checks for a cache when it starts.

3. After the first deploy, log in to Steam and pick the games to prefill:

   ```bash
   docker exec -it steam-prefill /app/SteamPrefill select-apps
   ```

   This prompts for the Steam password and a Steam Guard code, then lists every game the account owns. Space toggles a game, Enter saves the list. Run it again at any time to change the list; the next scheduled run picks up the change. There's no web UI for this. The list is saved as Steam app IDs in `selectedAppsToPrefill.json` in the folder from note 8, which can also be edited by hand. To fill the cache right away instead of waiting for the next run:

   ```bash
   docker exec -d steam-prefill sh -c '/app/SteamPrefill prefill --no-ansi --os windows linux > /proc/1/fd/1 2>&1'
   ```

   `-d` keeps it running after the SSH session ends, and the redirect puts its output in `docker logs steam-prefill`. Don't start one while a run is already going; check with `docker top steam-prefill`.

4. To check that a PC is using the cache, run `lclog` (below) and download a game on it. Its chunks should appear there, and a second download of the same game should show `HIT` and run at LAN speed. If nothing appears, `nslookup lancache.steamcontent.com` on the PC must return `HOST_IP`, and Steam has to be restarted after that's fixed.

# Shortcuts

There's no web UI, so these go in `~/.bashrc` on the Docker VM. They read through `docker exec`, because the logs and cache belong to the container's `www-data` and `${MNT_APPDATA}` isn't readable by the login user.

```bash
# Each chunk as it's served: HIT (from the NAS), MISS (from the internet), or BYPASS (not cacheable)
alias lclog='docker exec lancache tail -f /data/logs/access.log | awk -F"\"" "{print \$8, \$2}"'
# GB served per depot, split by HIT/MISS. Look up a depot ID at steamdb.info/depot/<id>/
alias lcstats='docker exec lancache cat /data/logs/access.log | awk -F"\"" '"'"'{split($2,r," "); split(r[2],p,"/"); if(p[2]=="depot"){split($3,a," "); b[p[3]" "$8]+=a[2]}} END{for(k in b) printf "%-20s %8.2f GB\n",k,b[k]/1e9}'"'"' | sort -n'
# Pick the games to prefill (interactive)
alias lcpick='docker exec -it steam-prefill /app/SteamPrefill select-apps'
# List the picked games and their sizes
alias lcpicked='docker exec -it steam-prefill /app/SteamPrefill select-apps status'
```

Run `source ~/.bashrc` after adding them. A cache miss can't come in faster than the internet connection (100 Mbps is about 12 MB/s); anything faster is coming from the cache. `docker exec lancache du -sh /data/cache` shows how full the cache is.
