# What it's for

AdGuard Home is a local DNS server with ad blocking at the network level.

[Check out the project](https://github.com/AdguardTeam/AdguardHome)

# Why it's needed

1. DNS based network level ad blocking cuts down on ads shown on devices, especially on mobile devices and smart TVs. Although not perfect, it still reduces the amount of ads pushed through to devices.

2. With the DNS rewrite feature, local domains can resolve to local network addresses. This is how the `DOMAIN_LOCAL` environment works. Clients that use AdGuard Home as their DNS server can connect to `<service>.example.com`. A rewrite rule that covers `*.example.com` will forward it to Traefik for reverse proxy.

# Notes

1. By being on the `proxy` network, traffic from other containers will all show as one client (e.g. `172.16.25.1`, which is `proxy`'s gateway IP), obfuscating which container is making which request. This is an architectural limit on Docker's side.

2. There are two instances. The main one runs on the Docker VM (`HOST_IP`). A replica runs on the NAS (`NAS_IP`), so name lookups keep working while the VM is down. The router's DHCP hands out both addresses as DNS servers. Devices use either one at any time, not the replica only as a fallback, so query logs and statistics are split between the two.

3. AdGuardHome Sync copies the main instance's settings (filters, rewrites, clients, upstream servers) to the replica every 15 minutes. Change settings on the main instance only; anything changed on the replica is overwritten. DHCP settings aren't copied, since the router is the DHCP server.

4. The rewrites still point local domains at `HOST_IP`, so the replica keeps the internet resolving while the VM is down, not the services on it.

5. Sync logs in to both instances with `ADGUARD_HOMEPAGE_USER`, the same account Homepage's widget uses. If that password changes, the replica's account has to be changed to match, in its own web UI at `http://<NAS_IP>:3000`.

# Setting up the replica

Deploy Agent doesn't manage the replica. On the NAS, check that nothing holds port 53 (`sudo ss -tulnp | grep ':53 '` prints nothing), then start it from a clone of this repo:

```bash
sudo REPLICA_DIR=/path/to/adguardhome-replica \
  docker compose -f services/adguardhome/replica.compose.yaml up -d
```

`REPLICA_DIR` is a folder on the NAS that outlives the container. Leave the install page at `http://<NAS_IP>:3000` alone: the next sync sets the replica up with the same login as the main instance and copies the settings over. To run that sync immediately, restart `adguardhome-sync` on the Docker VM and read its log.

Then add `NAS_IP` as the second DNS server in the router's DHCP settings.
