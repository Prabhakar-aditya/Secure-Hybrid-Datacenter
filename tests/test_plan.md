# Security Test Plan

All tests are executed automatically by `tests/run_tests.sh` after
`docker compose up -d --build`. Each row below is one test case.

| Test ID | Source | Destination | Port/Protocol | Expected Result | Security Reason |
|---|---|---|---|---|---|
| T-01 | Internet (curl to host) | web-app (via cloud-gateway) | 8080→80/tcp HTTP | ALLOWED | Public web tier must be reachable |
| T-02 | web-app | database | 5432/tcp | BLOCKED | Web tier must never reach data directly (no shared network) |
| T-03 | Guest (no role header) | app-server `/api/admin` | 5000/tcp HTTP | BLOCKED (403) | Admin resources require Administrator role (IAM least privilege) |
| T-04 | app-server | database | 5432/tcp | ALLOWED | Application tier is the legitimate DB client |
| T-05 | Internet (curl to host) | `/admin`, `/internal` paths at gateway | 8080/tcp HTTP | BLOCKED (403) | Edge-level deny for admin-looking paths |
| T-06 | app-server | dc-gateway → legacy-service `/status` | 6000/tcp HTTP | ALLOWED | Legitimate hybrid workload flow |
| T-07 | app-server | legacy-service `/sensitive-records` (no service token) | 6000/tcp HTTP | BLOCKED (403) | Service-to-service auth required even on an allowed hybrid path |
| T-08 | web-app (simulated compromise) | legacy-service (private datacenter) | 6000/tcp | BLOCKED | Compromised web tier must not reach the private datacenter |
| T-09 | Faculty (SSH tunnel via faculty-vpn) | app-server:5000 | 22→5000/tcp | ALLOWED | Faculty need access to the teaching application |
| T-10 | Faculty (SSH tunnel via faculty-vpn) | database:5432 | 22→5432/tcp | BLOCKED | Faculty must not reach the database even via VPN |
| T-11 | alice_admin (IAM) | manage `*` | IAM API | ALLOWED | Administrator role has full access |
| T-12 | bob_dev (IAM) | manage `database` | IAM API | BLOCKED | Developer role must not manage the database (least privilege) |
| T-13 | erin_guest (IAM) | read `app-server:/course` | IAM API | BLOCKED | Guest role is limited to the public web resource only |

## How each test is performed

See `tests/run_tests.sh` for the exact automated commands (curl, python
socket checks via `docker exec`, and calls to the IAM API). The script
prints PASS/FAIL for every row above and writes a timestamped log to
`tests/results.log`.

## Evidence/screenshot mapping

| Test IDs | Screenshot # |
|---|---|
| T-01, T-05 | Screenshot 7 (allowed) / Screenshot 8 (blocked) |
| T-02, T-08 | Screenshot 9 (attack attempt), Screenshot 10 (containment) |
| T-03, T-11–T-13 | Screenshot 3 (IAM users/roles) |
| T-04, T-06, T-07 | Screenshot 6 (application working) |
| T-09, T-10 | Screenshot for faculty VPN session (capture terminal) |
| All | Screenshot 11 (logs), Screenshot 12 (final `run_tests.sh` summary) |
