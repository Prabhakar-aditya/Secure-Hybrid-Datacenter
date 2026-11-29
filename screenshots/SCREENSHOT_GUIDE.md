# Screenshot Capture Guide

Capture these on YOUR machine after running the project (I cannot generate
screenshots — there is no running system to photograph in this sandbox).
Save each as `screenshots/NN_description.png` matching the numbers below.

| # | What to capture | Command / action that produces it |
|---|---|---|
| 01 | Overall architecture diagram | Open `architecture/architecture_diagram.md` (or your redrawn version) |
| 02 | `docker compose up -d --build` completing successfully | Terminal after running the command |
| 03 | IAM users/roles | `curl http://localhost:7000/roles` and `curl http://localhost:7000/users` |
| 04 | Security groups / network membership | `docker network inspect net-vpc-web net-vpc-app net-hybrid-link net-private-dc` |
| 05 | Firewall/gateway rules | Open `source/gateway/nginx.conf` and `source/dc-gateway/nginx.conf` side by side with `configuration/firewall_rules.md` |
| 06 | Application working end-to-end | `curl http://localhost:8080/course` showing course data returned |
| 07 | Allowed traffic (T-01) | `curl -i http://localhost:8080/` → HTTP 200 |
| 08 | Blocked traffic (T-02/T-05) | `curl -i http://localhost:8080/attempt-db-access` → HTTP 403, and `curl -i http://localhost:8080/admin` → HTTP 403 |
| 09 | Attack attempt in progress | Terminal running `bash security/attack_simulation.sh`, showing STEP 1–4 output |
| 10 | Attack containment result | Same script's SUMMARY block showing `FAIL=0` |
| 11 | Logs/monitoring | `docker logs cloud-gateway` and `docker logs dc-gateway` showing access/error logs |
| 12 | Final test suite results | Full output of `bash tests/run_tests.sh` with all PASS results |
| 13 | Faculty VPN allowed tunnel (T-09) | Terminal showing the SSH `-L` tunnel command succeeding + `curl localhost:5001/api/course` |
| 14 | Faculty VPN blocked tunnel (T-10) | Terminal showing `administratively prohibited` SSH error |

Only capture screenshots for the components you actually run — do not
fabricate ones for parts you didn't execute.
