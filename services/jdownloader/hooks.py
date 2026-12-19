"""Give JDWeb a data folder it can write, and rejoin it to jdownloader's
network namespace after jdownloader is replaced.

JDWeb runs as 568 with no capabilities, so it can't take ownership of a
folder itself. Docker creates a missing bind mount source as root, so the
folder is made here first.

The rejoin is the same problem as a gluetun sharer's (scripts/gluetun.py, not
gluetun-specific despite the name): `network_mode: service:jdownloader` pins
jdweb to the jdownloader container that existed when jdweb was created. A
jdownloader restarted in place keeps its id, so the hook doesn't fire; run
`docker restart jdweb` by hand then (see the README).
"""

from __future__ import annotations

import os

from scripts.gluetun import rejoin

APPS_UID = 568
JDWEB_DATA = "jdweb"


def pre_deploy(ctx) -> bool:
    data = ctx.appdata / JDWEB_DATA
    data.mkdir(parents=True, exist_ok=True)
    st = data.stat()
    if (st.st_uid, st.st_gid) != (APPS_UID, APPS_UID):
        os.chown(data, APPS_UID, APPS_UID)
    # Ownership is not a reason to recreate anything.
    return False


def post_deploy(ctx) -> bool:
    return rejoin(ctx, "jdownloader", ("jdweb",))
