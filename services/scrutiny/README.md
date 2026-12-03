# What it's for

Scrutiny monitors hard drive health through S.M.A.R.T. data and shows trends in a web UI.

[Check out the project](https://github.com/AnalogJ/scrutiny)

# Why it's needed

It warns about failing drives based on real-world failure rates, before a drive dies and puts the pool at risk.

# Notes

1. It runs in two halves. The web UI and its database run on the Docker VM like every other service. The collector, which reads the drives, runs on the NAS, because a VM only sees virtual disks. Deploy Agent doesn't manage the collector; start it on the NAS by hand:

   ```bash
   sudo COLLECTOR_API_ENDPOINT=https://scrutiny.<DOMAIN_LOCAL> \
     docker compose -f collector.compose.yaml up -d
   ```

2. The collector posts to `scrutiny.${DOMAIN_LOCAL}/api/` through Traefik, which lets those requests past the Authentik login wall only when they come from `NAS_IP`. The NAS must resolve that hostname to the Docker VM, so it needs AdGuard Home as its DNS server.

3. Drives are passed to the collector one by one (`/dev/sda` to `/dev/sdk` in `collector.compose.yaml`). When drives are added or replaced, the list needs updating. Device names can also shift between boots.

4. The `nightly-omnibus` image tracks the latest development build, which may occasionally be unstable.
