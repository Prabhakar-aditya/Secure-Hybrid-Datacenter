# Security Groups, VPC Segmentation & IAM — Design and Cloud Mapping

This document explains **how** this project implements the Cisco problem
statement's core asks (security groups, VPC/application segmentation, IAM)
and how each local mechanism maps to the equivalent real cloud construct.
This mapping is critical for the viva — you must be able to explain "this
is the free/local stand-in for X in AWS/Azure."

## 1. VPC / Application Segmentation

| This Project | Real Cloud Equivalent |
|---|---|
| Docker user-defined bridge network `net-vpc-web` | AWS VPC (Web subnet) / Azure VNet (Web subnet) |
| Docker user-defined bridge network `net-vpc-app` | AWS VPC (App/DB subnet) / Azure VNet (App subnet) |
| Docker network `internal: true` flag | A **private subnet** with no Internet Gateway / NAT route |
| Container attached to a network | An EC2 instance / VM placed inside a specific subnet |
| Container **not** attached to a network | No route table entry exists between subnets — structural isolation |

**Why this proves segmentation, not just claims it:** Docker only routes
packets between containers that share a network. `web-app` is not a member
of `net-vpc-app`, so there is no Layer-3 path from `web-app` to `database`
at all — this is equivalent to two AWS subnets with no route table entry
connecting them, which is stronger than a security-group rule alone
(a misconfigured security group can accidentally allow traffic; a missing
route cannot be "accidentally" bypassed the same way).

## 2. Security Groups (Stateful Allow-Lists)

Real cloud security groups are stateful allow-lists attached to a resource,
specifying source, destination, port, and protocol. This project
implements the equivalent behavior in two layers:

1. **Structural (Docker network membership)** — acts like "which security
   group is this instance in."
2. **Explicit rule layer (Nginx `location` blocks + SSH `PermitOpen` +
   Flask header checks)** — acts like the individual allow/deny rules
   *within* a security group.

| Rule (this project) | Cloud Security Group Equivalent |
|---|---|
| `cloud-gateway` nginx: only proxies `/`, `/course`, `/attempt-*` | Inbound SG rule: allow 443/80 from 0.0.0.0/0 only to ALB, nothing else |
| `cloud-gateway` nginx: `location ~ ^/(admin|internal|db)` → 403 | Explicit deny rule for administrative paths at the edge |
| `dc-gateway` nginx: only proxies `/status`, `/sensitive-records` | Site-to-site VPN ACL restricting which on-prem services are reachable from the cloud side |
| `faculty-vpn` sshd `PermitOpen app-server:5000` (faculty user) | An IAM/NSG rule scoping a VPN user's reachable CIDR/port to a single service |
| `legacy-service` requiring `X-Service-Token` header | Service-to-service auth (e.g. AWS SigV4, mTLS) across a hybrid boundary — a security group alone should never be the *only* control at a trust boundary |

## 3. IAM (Identity and Access Management)

Implemented in `source/iam/iam_model.py` + `iam_api.py` as a standalone,
runnable RBAC engine (no cloud account or Docker required to demo it).

| This Project | Cloud IAM Equivalent |
|---|---|
| `users.json` (username → role) | IAM Users/Groups (AWS) or Azure AD identities |
| `ROLE_POLICIES` dict (role → allowed actions/resources) | AWS IAM Policy JSON document / Azure RBAC Role Definition |
| `is_allowed()` function | AWS IAM policy evaluation logic / `iam:SimulatePrincipalPolicy` |
| Roles: Administrator, Developer, DatabaseAdministrator, Faculty, Guest | AWS IAM roles scoped by job function (least privilege) |
| `X-User-Role` header check in `app-server /api/admin` | Application-level authorization check after IAM/token validation (defense in depth) |

**Least privilege is enforced explicitly**: every role's `allowed_actions`
and `allowed_resources` are a strict subset of what Administrator can do.
Run `python3 source/iam/iam_model.py` to see all 9 demonstration scenarios,
including 4 that are correctly BLOCKED.

## 4. Attack Containment Summary

Because `web-app` (the only Internet-facing application container) is:
- not on `net-vpc-app` → cannot reach `database`
- not on `net-hybrid-link` or `net-private-dc` → cannot reach `legacy-service`
  or `faculty-vpn`

...a full compromise of `web-app` cannot pivot laterally by network path
alone. See `security/attack_scenario.md` and `security/attack_simulation.sh`
for the executed proof.

## 5. What is explicitly OUT OF SCOPE / simulated, not real

- No real AWS/Azure account is used (avoids billing risk for students).
- TLS/HTTPS termination is omitted at the gateway for simplicity — in a
  real deployment, `cloud-gateway` would terminate TLS and only forward
  HTTPS. **This is a Category B recommendation, not a PDF requirement.**
- The "VPN" between `net-hybrid-link` and the outside world is a Docker
  network boundary, not real IPsec/TLS encryption. It correctly
  demonstrates **topology and access control**, not cryptographic
  transport security. State this clearly in the viva if asked.
