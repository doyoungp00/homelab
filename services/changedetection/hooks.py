"""Keep the datastore's proxies.json in step with the one in git.

changedetection.io reads its proxy list from /datastore/proxies.json. The
first entry is what every watch uses unless it, one of its tags, or
Settings -> Default proxy picks another, and the list also gains a
"No proxy" choice that goes out from the home IP. See the README.

Entirely repo-owned: drift gets overwritten rather than merged.
"""

from __future__ import annotations


def pre_deploy(ctx):
    return ctx.sync("proxies.json", "datastore/proxies.json")
