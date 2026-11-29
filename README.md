# Secure Hybrid Datacenter Network Architecture
### Cisco Virtual Internship 2026 — Cyber Security Track

## Project Objective

Design and demonstrate a secure hybrid datacenter network architecture
that supports applications connecting/using services between a private
datacenter and a public cloud, addressing IAM, security groups, VPC/
application segmentation, attack containment, and secure faculty remote
access — per the official Cisco Cyber Security problem statement.

## Architecture

See `architecture/architecture_diagram.md` for the full diagram and
explanation, and `configuration/security_groups.md` for how each local
mechanism maps to real cloud IAM/security-group concepts.

## Requirements

- Docker Desktop / Docker Engine + Docker Compose v2 (`docker compose`)
- Python 3.9+ (for the standalone IAM API and test scripts)
- `curl`, `ssh` (usually pre-installed on Linux/Mac; use Git Bash or WSL on Windows)
- No AWS/Azure account needed — everything runs locally, zero billing risk

## Project Structure

```
CyberSecurity-Hybrid-Datacenter/
├── README.md
├── requirements.txt
├── docker-compose.yml
├── architecture/architecture_diagram.md
├── source/
│   ├── web/            (web-app: Internet-facing tier)
│   ├── appserver/      (app-server + legacy-service)
│   ├── db/             (database, isolated tier)
│   ├── gateway/        (cloud-gateway: north-south firewall/ALB)
│   ├── dc-gateway/     (dc-gateway: hybrid link chokepoint)
│   ├── faculty-vpn/    (SSH bastion for faculty remote access)
│   └── iam/            (standalone RBAC/IAM engine + API)
├── configuration/
│   ├── firewall_rules.md
│   ├── security_groups.md
│   └── k8s/            (conceptual Kubernetes NetworkPolicy manifests)
├── security/
│   ├── attack_scenario.md
│   └── attack_simulation.sh
├── tests/
│   ├── test_plan.md
│   ├── run_tests.sh
│   └── expected_results.md   (manual faculty-VPN tests)
├── screenshots/SCREENSHOT_GUIDE.md
├── documentation/  (Member1_Summary.docx, Member2_Summary.docx)
├── viva/viva_questions.md
└── demo/demo_script.md
```

## How to Run

### 1. Start the hybrid environment

```bash
cd CyberSecurity-Hybrid-Datacenter
docker compose up -d --build
docker compose ps          # confirm all 7 containers are "Up"
```

This builds and starts: `cloud-gateway`, `web-app`, `app-server`,
`database`, `dc-gateway`, `legacy-service`, `faculty-vpn`.

### 2. Start the IAM API (separate terminal, no Docker needed)

```bash
cd source/iam
pip install -r ../../requirements.txt
python3 iam_api.py
# runs on http://localhost:7000
```

Or run the pure command-line demo instead: `python3 source/iam/iam_model.py`

### 3. Verify the application works

```bash
curl http://localhost:8080/            # public homepage
curl http://localhost:8080/course      # web -> app-server -> database, full flow
```

## How to Test

```bash
bash tests/run_tests.sh | tee tests/results.log
```

Runs all automated test cases from `tests/test_plan.md` (T-01 through
T-08, T-11–T-13) and prints PASS/FAIL for each. Faculty VPN tests (T-09,
T-10) are manual — see `tests/expected_results.md`.

Run the attack simulation separately for a focused demonstration:

```bash
bash security/attack_simulation.sh
```

## Expected Results

- Public web tier reachable (`/`, `/course`) → HTTP 200
- Direct attempts to reach the database, admin paths, or the private
  datacenter from the web tier → HTTP 403 / connection refused
- IAM API correctly allows Administrator actions and blocks
  Developer/Guest attempts at out-of-scope actions
- `attack_simulation.sh` ends with `FAIL=0` (all lateral-movement attempts blocked)

## Security Controls Implemented

See `configuration/firewall_rules.md` for the full rule table and
`configuration/security_groups.md` for the IAM/segmentation design and
cloud-equivalent mapping.

## Attack Demonstration

See `security/attack_scenario.md`.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `docker compose up` fails to build | No internet access to pull base images (`python:3.12-slim`, `postgres:16-alpine`, `nginx:1.27-alpine`, `alpine:3.20`) | Ensure the host machine (not this sandbox) has internet access; these are standard public Docker Hub images |
| `curl http://localhost:8080` connection refused | Containers still starting, or port 8080 already in use | `docker compose ps`, check logs with `docker logs cloud-gateway`; change the host port mapping in `docker-compose.yml` if 8080 is taken |
| `/course` returns 502 | `database` not finished initializing yet | Wait ~5–10s after `docker compose up`, then retry; `app-server`'s `get_db_connection()` already retries 5 times |
| IAM API tests SKIP in `run_tests.sh` | `iam_api.py` not running | Start it per step 2 above before running tests |
| SSH to faculty-vpn fails immediately | Container still starting, or password typo | `docker compose ps`, confirm `faculty-vpn` is Up; passwords are in `source/faculty-vpn/Dockerfile` (lab-only, not for production) |
| Port 5432/5000/6000 "address already in use" | Another local service is using that port | These ports are internal to Docker networks except 8080 and 2222 (host-published) — only those two can conflict; stop the conflicting host service or edit the `ports:` mapping |

## Team Contribution

See `documentation/Member1_Summary.docx` and `documentation/Member2_Summary.docx`
for full individual write-ups. Summary:

- **Member 1 (Network & Infrastructure Security):** `docker-compose.yml`
  network design, `source/gateway/`, `source/dc-gateway/`,
  `source/faculty-vpn/`, `configuration/firewall_rules.md`, network-layer
  testing (T-01, T-02, T-05, T-06, T-08, T-09, T-10).
- **Member 2 (Cloud & Application/Identity Security):** `source/iam/`,
  `source/appserver/`, `source/db/`, `configuration/k8s/`,
  `security/attack_scenario.md` + `attack_simulation.sh`, IAM/application
  testing (T-03, T-04, T-07, T-11, T-12, T-13).

## What You Still Need to Do Manually

1. Run `docker compose up -d --build` on a machine with Docker + internet access (this sandbox has neither, so the containers were written and syntax-validated but not live-tested end-to-end — see `LIMITATIONS.md`).
2. Capture all screenshots per `screenshots/SCREENSHOT_GUIDE.md`.
3. Fill in `[STUDENT NAME]`, `[COLLEGE NAME]`, `[AICTE NUMBER]` placeholders in both documents in `documentation/`.
4. Confirm with your SPOC: the exact executable/project-file format expected for Cyber Security submissions (see `FINAL_SUBMISSION_CHECKLIST.md` — the attached PDF does not specify one).
5. Rotate/replace the lab-only demo passwords in `source/faculty-vpn/Dockerfile` if you present this beyond your own machine.
6. Zip the final folder per your submission portal's requirements.
