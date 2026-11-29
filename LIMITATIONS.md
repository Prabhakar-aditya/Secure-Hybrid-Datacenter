# Limitations of This Build Environment (read this before your viva)

Being transparent about this matters more than it might seem — if asked
in review "did you actually run this," the honest and correct answer is:

- **The sandbox used to generate this project has no Docker daemon and no
  internet access to Docker Hub/PyPI**, so `docker compose up` could not
  be executed here.
- What WAS actually run and verified in this environment:
  - `python3 source/iam/iam_model.py` — executed successfully, producing
    the exact ALLOW/BLOCK output shown in `viva/viva_questions.md` and
    `configuration/security_groups.md`. This is a fully real, working
    result, not a projection.
  - All Python files (`web/app.py`, `appserver/app.py`,
    `appserver/legacy_service.py`, `iam/iam_model.py`, `iam/iam_api.py`)
    — syntax-validated with `python3 -m py_compile`.
  - `docker-compose.yml` — parsed and validated with PyYAML; confirmed all
    7 services and 4 networks are structurally correct.
  - All four Kubernetes manifests in `configuration/k8s/` — parsed and
    validated with PyYAML.
  - Both shell scripts (`tests/run_tests.sh`, `security/attack_simulation.sh`)
    — validated with `bash -n` (syntax check).
- What was **written correctly but not live-executed** (requires Docker,
  which only exists on your machine): the full `docker compose up`
  workflow, the HTTP/curl test assertions in `run_tests.sh`, the SSH
  tunnel tests, and the container-to-container network isolation itself.

**Action for you:** run `docker compose up -d --build` and
`bash tests/run_tests.sh` on your own machine (with Docker installed) as
the very first thing you do with this project, well before your
submission deadline, so you have time to fix any environment-specific
issue (e.g. a port already in use, or a slightly different Docker Compose
version syntax). The design and logic have been checked as carefully as
possible without a live Docker environment, but "checked carefully" is
not the same as "observed running" — confirm it yourselves.
