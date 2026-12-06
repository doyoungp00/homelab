"""Keep appdata's acquis.yaml in step with the one in git, and give the web UI
a data directory it can write.

compose.yaml bind-mounts ${MNT_APPDATA}/crowdsec/acquis.yaml over
/etc/crowdsec/acquis.d/homelab.yaml. Syncing it from the repo rather than
baking it into an image keeps the file version-controlled while leaving the
service on a plain `image:` — so Dockhand can still see updates for it and
`compose pull` still applies them.

Entirely repo-owned: nothing but this file should ever write it, so drift gets
overwritten rather than merged.

The web UI runs as 568. Docker creates a missing bind-mount source as root,
and the appdata dataset's inherited ACL leaves deploy-agent's directories
root-only, so without this it couldn't create its SQLite databases.
"""

from __future__ import annotations

import os

APPS_UID = 568
WEB_UI_DATA = "web-ui"


def pre_deploy(ctx):
    data = ctx.appdata / WEB_UI_DATA
    data.mkdir(parents=True, exist_ok=True)
    st = data.stat()
    if (st.st_uid, st.st_gid) != (APPS_UID, APPS_UID):
        os.chown(data, APPS_UID, APPS_UID)

    # Only acquis.yaml is read at startup; the directory is not a reason to
    # recreate CrowdSec.
    return ctx.sync("acquis.yaml")
