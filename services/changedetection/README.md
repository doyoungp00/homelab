# What it's for

changedetection.io watches web pages and sends a notification when they change: price drops, restocks, new posts, updated documents, or any part of a page picked with a CSS/XPath selector.

[Check out the project](https://github.com/dgtlmoon/changedetection.io)

# Why it's needed

Pages that offer no feed or email alert can still be followed without checking them by hand. Checks run from the VPN's IP, so frequent polling doesn't get the home IP rate-limited or blocked.

# Notes

1. By default every check goes through `firefox-gluetun`'s VPN tunnel, using its HTTP proxy (see the Firefox README), so the Firefox stack must be running. If the tunnel is down, those checks fail instead of using the home IP. It uses the proxy rather than `network_mode: service:firefox-gluetun` because that only works inside the Firefox compose project: from another project, recreating `firefox-gluetun` would leave changedetection.io with no network until it was recreated too.

2. The VPN is defined in `proxies.json`, which `hooks.py` copies into the datastore on every deploy; edit it here, not in appdata. Being first in that file makes it the default. If the proxy's login is turned on in the Firefox stack, change its URL to `http://user:password@firefox-gluetun:8888`. Don't set `HTTP_PROXY`/`HTTPS_PROXY`/`playwright_proxy_server` instead: a watch set to "No proxy" falls back to them, so nothing could reach a site from the home IP (note 7).

3. Two fetch methods are available per watch (or as the default in **Settings**): **Basic fast Plaintext/HTTP Client** for plain pages, and **Playwright Chromium/Javascript** for pages that need JavaScript, browser steps, screenshots or the visual selector. The Chromium one runs in `changedetection-browser`.

4. It has no login of its own apart from an optional password, so it's behind the Authentik login wall (admins only). That wall also blocks its REST API from outside; use it from containers on `proxy` at `http://changedetection:5000/api/v1/`.

5. For alerts through ntfy, use the notification URL `ntfy://ntfy/<topic>` (add `user:password@` before `ntfy` if the topic needs a login, since ntfy denies anonymous access). Notifications never use the proxy, and `ALLOW_NOTIFICATION_DESTINATION_IANA_PRIVATE` lets them reach a private address. Watched URLs are still refused if they point at the LAN.

6. Watches, history and settings are kept in `${MNT_APPDATA}/changedetection/datastore`.

7. Some sites block VPN addresses. For those, open the watch, go to the **Request** tab, and set **Proxy** to **No proxy**: that watch then goes out from the home IP, with either fetch method. To do it for many watches at once, set the proxy on a tag (group) instead. Setting **Settings → Default proxy** to "No proxy" flips the whole instance to the home IP, with the VPN as the per-watch exception.

8. The AI features (Settings → AI) use the model server at `http://ai-server.${DOMAIN_LOCAL}:8080/`. It resolves to a LAN address, which changedetection.io refuses by default, so `ALLOW_IANA_PRIVATE_HOSTS` allows that one hostname. Every other private address stays blocked for watches, proxies and the AI endpoint. Changing the AI server means changing that variable too, then redeploying.
