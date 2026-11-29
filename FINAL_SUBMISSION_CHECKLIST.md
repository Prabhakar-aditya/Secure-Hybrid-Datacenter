# Final Submission Checklist

Legend: **[A]** = explicitly stated in the attached Cisco Cyber Security
PDF · **[B]** = our recommended implementation choice · **[C]** = confirm
with your SPOC before final submission.

## Problem statement coverage
- [x] **[A]** Hybrid architecture (private datacenter + public cloud) designed and implemented — `docker-compose.yml`, `architecture/architecture_diagram.md`
- [x] **[A]** IAM addressed — `source/iam/`, `configuration/security_groups.md` §3
- [x] **[A]** Security groups addressed — `configuration/firewall_rules.md`, `configuration/security_groups.md` §2
- [x] **[A]** VPC/application segmentation addressed — `configuration/security_groups.md` §1
- [x] **[A]** Attack containment demonstrated — `security/attack_scenario.md`, `security/attack_simulation.sh`
- [x] **[A]** Faculty remote access addressed — `source/faculty-vpn/`, `tests/expected_results.md`
- [x] **[A]** Kubernetes/containerized applications addressed (conceptually) — `configuration/k8s/`
- [x] **[A]** Simplicity/security/scale balance discussed — README, `architecture/architecture_diagram.md`

## Build & testing
- [x] Project files created and syntax-validated (Python, YAML, Nginx configs) — see `LIMITATIONS.md` for what could not be live-tested in this environment
- [ ] **[YOU DO THIS]** `docker compose up -d --build` run successfully on your machine
- [ ] **[YOU DO THIS]** `bash tests/run_tests.sh` run and results captured
- [ ] **[YOU DO THIS]** `bash security/attack_simulation.sh` run and results captured

## Documentation
- [x] README created — `README.md`
- [x] Individual summary document structure created for both members — `documentation/`
- [ ] **[YOU DO THIS]** Fill in `[STUDENT NAME]`, `[COLLEGE NAME]`, `[AICTE NUMBER]` placeholders — never fabricated by us
- [ ] **[YOU DO THIS]** Screenshots captured per `screenshots/SCREENSHOT_GUIDE.md`

## Executable / project file — **[C] confirm with SPOC**
- **[A]** The attached Cyber Security PDF does **not** specify any executable/project-file format (no mention of `.pkt` or any other format — that requirement is stated only for the Networking track, per your own instructions).
- **[B]** Our recommendation: submit the entire `CyberSecurity-Hybrid-Datacenter/` folder (zipped) containing the Docker Compose project, source code, configuration, and documentation as the "project/executable file," since it is genuinely runnable with `docker compose up`.
- **[C]** Confirm with your SPOC: (1) whether a zipped source-code project is an acceptable executable/project-file format for Cyber Security submissions, (2) the required file-naming convention, (3) whether a live demo is required in addition to the file, or whether screenshots/recording suffice.

## Team contribution
- [x] Member 1 responsibilities documented — README, `documentation/Member1_Summary.docx`
- [x] Member 2 responsibilities documented — README, `documentation/Member2_Summary.docx`

## Other — **[C] confirm with SPOC**
- **[C]** Certificates required for submission (format/where to attach) — not specified in the attached PDF.
- **[C]** Google Sheet / portal submission fields expected by the internship program — not specified in the attached PDF.
- **[C]** Any additional Cyber-Security-track-specific requirement communicated outside the attached PDF (e.g. via email/portal) that we don't have visibility into.

## Originality
- [x] All source code, configuration, and documentation in this project were generated specifically for this task; no external GitHub/online project was copied. Standard security concepts (RBAC, network segmentation, least privilege) are used, as expected in any cybersecurity project, but the implementation and explanations are original.
