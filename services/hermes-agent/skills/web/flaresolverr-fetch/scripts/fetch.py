#!/usr/bin/env python3
"""Fetch a page through FlareSolverr and print it as readable text.

For pages behind Cloudflare's bot check, which web_extract (Firecrawl) gets
only the challenge page for. FlareSolverr loads the page in a real browser,
waits out the challenge, and returns the HTML; this turns that into
markdown-ish text an LLM can read without spending its context on markup.

Standard library only, so it runs on the image's own Python.

    python fetch.py URL [--max-chars N] [--timeout SECONDS] [--raw]
"""

from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import socket
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

FLARESOLVERR_URL = os.environ.get("FLARESOLVERR_URL", "http://flaresolverr:8191").rstrip("/")

# Titles Cloudflare serves while a challenge is still unsolved.
CHALLENGE_TITLES = ("just a moment", "attention required", "please wait", "checking your browser")

SKIP = {"script", "style", "noscript", "template", "svg", "head", "nav", "footer", "form", "iframe", "button", "select"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5", "h6"}
BLOCKS = {
    "p", "div", "section", "article", "main", "header", "aside", "ul", "ol", "table",
    "tr", "blockquote", "pre", "figure", "figcaption", "dl", "dt", "dd", "hr", "br",
}


class TextExtractor(HTMLParser):
    """HTML to plain text with headings, list items and links kept."""

    def __init__(self, base_url: str):
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.parts: list[str] = []
        self.title = ""
        self._skip = 0
        self._in_title = False
        self._pre = 0
        self._href: str | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        if tag in SKIP:
            self._skip += 1
            return
        if self._skip:
            return
        if tag in HEADINGS:
            self.parts.append("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.parts.append("\n- ")
        elif tag in ("td", "th"):
            self.parts.append(" | ")
        elif tag in BLOCKS:
            self.parts.append("\n\n")
        if tag == "pre":
            self._pre += 1
        if tag == "a":
            href = dict(attrs).get("href") or ""
            if href and not href.startswith(("#", "javascript:", "mailto:")):
                self._href = urljoin(self.base_url, href)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in SKIP:
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag == "pre":
            self._pre = max(0, self._pre - 1)
        if tag == "a" and self._href:
            self.parts.append(f" <{self._href}>")
            self._href = None
        if tag in HEADINGS or tag in BLOCKS:
            self.parts.append("\n\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._skip:
            return
        self.parts.append(data if self._pre else re.sub(r"\s+", " ", data))

    def text(self) -> str:
        # Drop the one space collapsed whitespace leaves at a line's start;
        # deeper indentation only comes from <pre>, where it matters.
        lines = (re.sub(r"^ (?! )", "", line.rstrip()) for line in "".join(self.parts).splitlines())
        return re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()


def refuse_private(url: str) -> str | None:
    """Why the URL may not be fetched, or None. Mirrors web_extract's SSRF rule:
    FlareSolverr is on the homelab's internal network, so an internal address
    would reach a neighbouring service instead of the web."""
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return "only http and https URLs can be fetched"
    try:
        infos = socket.getaddrinfo(parts.hostname, None)
    except socket.gaierror as exc:
        return f"cannot resolve {parts.hostname}: {exc}"
    for info in infos:
        addr = ipaddress.ip_address(info[4][0])
        if not addr.is_global:
            return f"{parts.hostname} resolves to a private or internal address ({addr})"
    return None


def solve(url: str, timeout: int) -> dict:
    body = json.dumps({"cmd": "request.get", "url": url, "maxTimeout": timeout * 1000}).encode()
    req = urllib.request.Request(
        f"{FLARESOLVERR_URL}/v1", data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout + 30) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:
        # FlareSolverr reports a failed solve as a 500 with a JSON body.
        try:
            return json.load(exc)
        except ValueError:
            return {"status": "error", "message": f"HTTP {exc.code} from FlareSolverr"}
    except (urllib.error.URLError, TimeoutError) as exc:
        return {"status": "error", "message": f"cannot reach FlareSolverr at {FLARESOLVERR_URL}: {exc}"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("url")
    ap.add_argument("--max-chars", type=int, default=15000, help="truncate output to this many characters (default 15000)")
    ap.add_argument("--timeout", type=int, default=60, help="seconds FlareSolverr may spend on the challenge (default 60)")
    ap.add_argument("--raw", action="store_true", help="print the HTML instead of text")
    args = ap.parse_args()

    if reason := refuse_private(args.url):
        print(f"ERROR: refused: {reason}", file=sys.stderr)
        return 2

    result = solve(args.url, args.timeout)
    if result.get("status") != "ok":
        print(f"ERROR: FlareSolverr failed: {result.get('message', 'no message')}", file=sys.stderr)
        return 1

    solution = result.get("solution") or {}
    final_url = solution.get("url") or args.url
    html = solution.get("response") or ""
    extractor = TextExtractor(final_url)
    extractor.feed(html)
    title = re.sub(r"\s+", " ", extractor.title).strip()

    if title.lower().startswith(CHALLENGE_TITLES):
        print(f"ERROR: still on the challenge page ({title!r}); FlareSolverr could not get past it", file=sys.stderr)
        return 1

    content = html if args.raw else extractor.text()
    total = len(content)
    if total > args.max_chars:
        content = content[: args.max_chars] + f"\n\n[truncated: showing {args.max_chars} of {total} characters]"

    print(f"URL: {final_url}")
    print(f"Status: {solution.get('status', '?')}")
    print(f"Title: {title}")
    print()
    print(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
