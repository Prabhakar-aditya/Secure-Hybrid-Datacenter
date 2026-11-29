# Firewall / Gateway Rule Set

## North-South (Internet ↔ Cloud) — enforced at `cloud-gateway`

| # | Source | Destination | Port | Action | Justification |
|---|---|---|---|---|---|
| N1 | Internet (0.0.0.0/0) | cloud-gateway:8080 (host) | 80/tcp | ALLOW | Only published entry point for the whole system |
| N2 | cloud-gateway | web-app | 80/tcp | ALLOW (proxy) | Legitimate public web tier request |
| N3 | Internet | web-app, app-server, database (direct) | any | DENY | No host ports published for these — not directly reachable at all |
| N4 | Internet | `/admin`, `/internal`, `/db*` paths at gateway | any | DENY (403) | Edge-level deny for administrative path patterns |

## East-West (Cloud VPC ↔ Cloud VPC) — enforced by Docker network membership + app logic

| # | Source | Destination | Port | Action | Justification |
|---|---|---|---|---|---|
| E1 | web-app | app-server | 5000/tcp | ALLOW | Web tier must call the application tier (normal 3-tier flow) |
| E2 | app-server | database | 5432/tcp | ALLOW | Application tier is the only legitimate DB client |
| E3 | web-app | database | 5432/tcp | DENY (no route) | Web tier compromise must not reach data directly |
| E4 | app-server | app-server `/api/admin` without `X-User-Role: admin` | 5000/tcp | DENY (403) | Defense-in-depth authorization check independent of network path |

## Hybrid Link (Cloud ↔ Private Datacenter) — enforced at `dc-gateway`

| # | Source | Destination | Port | Action | Justification |
|---|---|---|---|---|---|
| H1 | app-server | dc-gateway:6000 | 6000/tcp | ALLOW (proxy to `/status`, `/sensitive-records`) | Only these two on-prem endpoints are exposed over the hybrid link |
| H2 | app-server | dc-gateway (any other path) | 6000/tcp | DENY (403) | Default-deny at the tunnel termination point |
| H3 | app-server | legacy-service (direct) | 6000/tcp | DENY (no route) | app-server is not a member of `net-private-dc`; dc-gateway is the sole chokepoint |
| H4 | app-server | legacy-service `/sensitive-records` without valid `X-Service-Token` | 6000/tcp | DENY (403) | Service-to-service auth required even across an already-restricted hybrid link |

## Faculty Remote Access — enforced at `faculty-vpn` (SSH/VPN gateway)

| # | Source | Destination | Port | Action | Justification |
|---|---|---|---|---|---|
| F1 | Faculty (home/campus) | faculty-vpn:2222 (host) | 22/tcp | ALLOW | Published VPN/bastion entry point |
| F2 | faculty-vpn (as `faculty` user) | app-server:5000 (tunnel) | 5000/tcp | ALLOW | Only the teaching application is forwardable |
| F3 | faculty-vpn (as `faculty` user) | database:5432 (tunnel) | 5432/tcp | DENY (`PermitOpen` doesn't list it) | Faculty must never reach the database, even via VPN |
| F4 | faculty-vpn (as `guest` user) | anything (tunnel) | any | DENY (`AllowTcpForwarding no`) | Guest accounts get zero network forwarding |

## Private Datacenter internal isolation

| # | Source | Destination | Port | Action | Justification |
|---|---|---|---|---|---|
| P1 | faculty-vpn | legacy-service | any | DENY (no shared network path beyond dc-gateway's proxy) | Faculty VPN session must not become a pivot into other on-prem services |

> All of the above are implemented structurally via Docker network
> membership (see `docker-compose.yml`) plus explicit rule files
> (`source/gateway/nginx.conf`, `source/dc-gateway/nginx.conf`,
> `source/faculty-vpn/sshd_config`, and header checks in the Flask apps).
> The executable proof for each row is in `tests/run_tests.sh`.
