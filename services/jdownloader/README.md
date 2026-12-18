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

5. MyJDownloader (the remote control app and browser extension) is optional and set up in the GUI under **Settings → MyJDownloader**. It connects out to JDownloader's servers, so it needs no published port. Direct Connection mode would need port 3129 published; it isn't.

# Routing through the VPN

JDownloader can send its traffic through an HTTP proxy, so it uses `firefox-gluetun`'s, the same one changedetection.io and MeTube's "VPN" preset use (see the Firefox README). That's a separate tunnel from arr-stack's, so the Firefox stack must be running.

JDownloader's **Connection Manager** is a list tried from top to bottom. Each entry has a **Filter** that can whitelist or blacklist domains, and the built-in **No Proxy** entry is the direct connection from the home IP.

1. Open **Settings → Connection Manager → Add**. Type **HTTP**, host `firefox-gluetun`, port `8888`. Leave the login empty unless the proxy's login is turned on in the Firefox stack.
2. Move the new entry above **No Proxy**.
3. Untick **No Proxy**. JDownloader now uses only the VPN, and downloads fail instead of using the home IP when the tunnel is down. Its own update checks and account logins go through the VPN too.

**Sites that block VPN addresses.** Tick **No Proxy** again, set its Filter to a **whitelist** of those domains (e.g. `example.com`), and set the VPN entry's Filter to a **blacklist** of the same domains. Those sites then use the home IP and everything else stays on the VPN. Without the whitelist, a ticked **No Proxy** would be used for every site.

To check which connection a download used, hover over its **Connection** column.
