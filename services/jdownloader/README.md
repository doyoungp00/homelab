# What it's for

JDownloader 2 downloads files from file hosts and direct links: paste links or a whole page, and it finds the files, handles captchas and waiting times, retries failed parts and unpacks archives. It runs in a container with its desktop GUI streamed to the browser.

[Check out the project](https://github.com/jlesage/docker-jdownloader-2)

# Why it's needed

File hosts limit downloads by IP and rarely offer a way to fetch many files in one go. yt-dlp (MeTube) covers video sites; JDownloader covers file hosts and one-click hosters.

# Notes

1. `${MNT_TORRENT}/jdownloader` must exist and be writable by `568` before the first deploy. Docker creates a missing bind mount source as `root`, and JDownloader then can't save anything. Downloads land in `/output` inside the container, which is that folder.

2. The web GUI has no login of its own, so it's behind the Authentik login wall (admins only). Don't publish port 5800.

3. Routing through the VPN is set inside JDownloader, not in this repo, so it has to be redone if `${MNT_APPDATA}/jdownloader/config` is lost. See "Routing through the VPN" below.

4. Closing the JDownloader window in the GUI restarts it (`KEEP_APP_RUNNING`), instead of leaving an empty screen.

5. JDWeb (`jdweb.${DOMAIN_LOCAL}`) is a phone-friendly web app for JDownloader that needs no MyJDownloader account. See "JDWeb" below.

6. MyJDownloader (the remote control app and browser extension) is optional and set up in the GUI under **Settings → MyJDownloader**. It connects out to JDownloader's servers, so it needs no published port. Direct Connection mode would need port 3129 published; it isn't.

# Routing through the VPN

JDownloader can send its traffic through an HTTP proxy, so it uses `firefox-gluetun`'s, the same one changedetection.io and MeTube's "VPN" preset use (see the Firefox README). That's a separate tunnel from arr-stack's, so the Firefox stack must be running.

JDownloader's **Connection Manager** is a list tried from top to bottom. Each entry has a **Filter** that can whitelist or blacklist domains, and the built-in **No Proxy** entry is the direct connection from the home IP.

1. Open **Settings → Connection Manager → Add**. Type **HTTP**, host `firefox-gluetun`, port `8888`. Leave the login empty unless the proxy's login is turned on in the Firefox stack.
2. Move the new entry above **No Proxy**.
3. Untick **No Proxy**. JDownloader now uses only the VPN, and downloads fail instead of using the home IP when the tunnel is down. Its own update checks and account logins go through the VPN too.

**Sites that block VPN addresses.** Tick **No Proxy** again, set its Filter to a **whitelist** of those domains (e.g. `example.com`), and set the VPN entry's Filter to a **blacklist** of the same domains. Those sites then use the home IP and everything else stays on the VPN. Without the whitelist, a ticked **No Proxy** would be used for every site.

To check which connection a download used, hover over its **Connection** column.

# JDWeb

[JDWeb](https://github.com/Buffer379x/jdweb) is an unofficial web app for JDownloader: downloads, link grabber, simple captchas, extraction, accounts and settings, live-updating and usable on a phone. It drives JDownloader's local API (the "Deprecated API", port 3128) instead of MyJDownloader, so nothing goes through AppWork's servers.

**Setting it up** (once, and again if either container's appdata is lost):

1. In the JDownloader GUI, open **Settings → Advanced Settings**, search for `deprecated`, set **RemoteAPIConfig: Deprecated Api Enabled** to `true`, and leave **Deprecated Api Localhost Only** at `true`. Restart JDownloader (`docker restart jdownloader`, then `docker restart jdweb`, see note 3 below).
2. Run `docker logs jdweb` and copy the `setup_token`.
3. Open `https://jdweb.${DOMAIN_LOCAL}`, enter the token, and create the account. Turn on two-factor in its account settings if you like.

**Notes**

1. JDownloader's API has no login: anything that can reach port 3128 controls JDownloader completely. JDWeb shares jdownloader's network namespace (`network_mode: service:jdownloader`) and reaches the API at `127.0.0.1:3128`, so with **Localhost Only** on, nothing else can. Never turn **Localhost Only** off or publish 3128.

2. Two logins: Authentik's wall in front, then JDWeb's own account. JDWeb's login is what protects it if the wall is ever removed.

3. jdweb has no network identity of its own; its Traefik and Gatus labels live on `jdownloader`. When `jdownloader` is recreated, `hooks.py` recreates jdweb after the deploy. A `jdownloader` that restarts in place keeps its ID and jdweb loses its network without the hook noticing; run `docker restart jdweb`. Restarting JDownloader from inside its own GUI is fine.

4. Only simple image captchas can be solved in JDWeb. reCAPTCHA, hCaptcha and Turnstile can only be skipped there; solve those in the JDownloader GUI.

5. The address of JDownloader can also be changed in JDWeb's settings, and a saved address wins over `JDWEB_JD_URL`. Leave it at `http://127.0.0.1:3128`.

6. Forgot the password: `docker exec jdweb /jdweb reset-password`, then use the token it prints as in step 3.

7. The image is pinned (`0.1.0`). It's one person's project at its first release, reviewed in December 2026; read the changelog before updating. Its data (account, sessions, preferences) is in `${MNT_APPDATA}/jdownloader/jdweb`.
