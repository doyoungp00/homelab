---
name: flaresolverr-fetch
description: Read a web page that web_extract couldn't, because Cloudflare's bot check blocked it, by loading it through the homelab's FlareSolverr. Use only after web_extract has failed on that URL.
version: 1.0.0
author: homelab
metadata:
  hermes:
    tags: [web, scraping, cloudflare, fallback]
    category: web
---

# FlareSolverr fetch

A fallback for `web_extract`. FlareSolverr loads the page in a real browser, waits out Cloudflare's challenge, and this skill's script turns the HTML into readable text.

## When to Use

Only after `web_extract` has already failed on the URL in a way that looks like bot protection:

- an HTTP 403, 429 or 503 error
- content that is a challenge page, such as "Just a moment...", "Attention Required! | Cloudflare", "Checking your browser" or "Enable JavaScript and cookies to continue"
- empty or near-empty content from a page that should have some

Don't use it first, for ordinary pages, or for pages that need a login. It's much slower than `web_extract`.

## Procedure

Run one URL at a time:

```sh
python ${HERMES_HOME:-$HOME/.hermes}/skills/web/flaresolverr-fetch/scripts/fetch.py "URL"
```

Options:

- `--max-chars N`: how much text to print (default 15000). Raise it only if the part you need was cut off.
- `--timeout S`: seconds FlareSolverr may spend on the challenge (default 60).
- `--raw`: print the HTML instead of text, for when the text loses something you need, like a table's structure.

The output starts with `URL:`, `Status:` and `Title:` lines, then the page text. Links appear as `text <url>`.

## Pitfalls

- Each fetch takes 10 to 60 seconds, because it starts a browser.
- It doesn't get past every challenge. If it prints `ERROR: still on the challenge page` or `FlareSolverr failed`, don't retry the same URL more than once. Tell the user the page is blocked and, if possible, look for the same information elsewhere.
- It refuses private and internal addresses, the same as `web_extract`.
- Requests go out from the home's own IP address, not a VPN.
- FlareSolverr is shared with Prowlarr, so don't fire many fetches in parallel.

## Verification

A good result has `Status: 200`, a real page title, and text matching what the page should contain.
