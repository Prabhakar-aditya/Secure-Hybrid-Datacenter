# Architecture — Secure Hybrid Datacenter Network

## ASCII Diagram

```
                                   INTERNET
                                      |
                                      | (only published port: 8080->80)
                                      v
                         +--------------------------+
                         |      cloud-gateway        |   <- Firewall / ALB / WAF
                         |  (nginx, rate-limited,    |      * allow-list of public paths
                         |   path allow-list)        |      * denies /admin /internal /db*
                         +--------------------------+
                                      |
                        =====================================
                        |     CLOUD  --  VPC-WEB (net-vpc-web) |
                        =====================================
                                      |
                                      v
                              +--------------+
                              |   web-app    |   <- ONLY internet-reachable application
                              +--------------+      (no route to DB, hybrid link, or private DC)
                                      |
                                      v
                        =====================================
                        |  CLOUD -- app-server bridges TWO    |
                        |  private zones (net-vpc-app +       |
                        |  net-hybrid-link)                   |
                        =====================================
                                      |
                       +--------------+---------------+
                       |                               |
                       v                               v
               +--------------+              +-------------------+
               |   app-server  |------------->|  net-hybrid-link   |
               +--------------+              |  (simulated VPN)   |
                       |                      +-------------------+
                       v                               |
               +--------------+                        v
               |   database    |   (net-vpc-app,   +--------------+
               |  (isolated)   |    NOT reachable   |  dc-gateway   |  <- ONLY chokepoint
               +--------------+    from web-app)    +--------------+     into private DC
                                                             |
                                          =====================================
                                          |   PRIVATE DATACENTER (net-private-dc) |
                                          =====================================
                                                             |
                                        +--------------------+--------------------+
                                        |                                         |
                                        v                                         v
                                +----------------+                       +----------------+
                                | legacy-service  |                      |  faculty-vpn    |
                                | (on-prem app)   |                      |  (SSH bastion)  |
                                +----------------+                       +----------------+
                                                                                  ^
                                                                                  |
                                                                    Faculty (home/campus)
                                                                    -- SSH tunnel, PermitOpen
                                                                       restricted to
                                                                       app-server:5000 only
```

## Network topology

Four isolated Docker bridge networks stand in for four VPCs/VNets/zones:

| Network | Role | Internet-routable? | Members |
|---|---|---|---|
| `net-vpc-web` | Cloud Web VPC | Yes (via published port on `cloud-gateway`) | cloud-gateway, web-app, app-server |
| `net-vpc-app` | Cloud App/DB VPC | No (`internal: true`) | app-server, database |
| `net-hybrid-link` | Simulated site-to-site VPN | No (`internal: true`) | app-server, dc-gateway |
| `net-private-dc` | Private Datacenter | No (`internal: true`) | dc-gateway, legacy-service, faculty-vpn |

## Security zones and boundaries

1. **Public zone** — Internet, terminates at `cloud-gateway` only.
2. **Web tier zone** — `web-app`, no route beyond `net-vpc-web`.
3. **App/DB zone** — `app-server` + `database`, private subnet equivalent.
4. **Hybrid boundary** — `net-hybrid-link`, the only path between cloud and
   on-prem, terminated at `dc-gateway` on both logical sides.
5. **Private datacenter zone** — `legacy-service` + `faculty-vpn`, never
   directly reachable from the cloud side except through `dc-gateway`'s
   explicit allow-list.

## IAM

Implemented in `source/iam/` (see `configuration/security_groups.md` §3
for the full cloud-IAM mapping). Five roles, least privilege enforced:
Administrator, Developer, DatabaseAdministrator, Faculty, Guest.

## Application isolation & database protection

`database` is on `net-vpc-app` only — `web-app` has no membership on that
network, so there is no network path from the public tier to the data
tier, independent of any firewall rule (see `configuration/security_groups.md` §1).

## Faculty remote access

`faculty-vpn` (SSH bastion) is the only entry point for faculty from home
or campus. `PermitOpen` scopes each faculty session to `app-server:5000`
only — VPN access does not imply full network access (see
`configuration/firewall_rules.md`, rows F1–F4).

## Kubernetes/container security (conceptual)

The same segmentation model is expressed as Kubernetes `NetworkPolicy`
manifests in `configuration/k8s/` — a default-deny baseline plus two
explicit allow rules (web→app, app→db) — showing how this would translate
to an OpenShift (on-prem) or GKE/EKS/AKS (cloud) Kubernetes environment,
per the problem statement's mention of container orchestration. **This is
demonstrated conceptually via manifest files, not run live**, since
standing up a full cluster is out of scope for a 2-person team in the
time available (Category B decision — confirm with SPOC if a live
cluster demo is required).

## Logging / monitoring

`cloud-gateway` and `dc-gateway` (nginx) write access/error logs
(`docker logs cloud-gateway`, `docker logs dc-gateway`), giving visibility
into both allowed and blocked (403) requests at each chokepoint.

## Attack containment

See `security/attack_scenario.md` and `security/attack_simulation.sh`.
