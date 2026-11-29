# Viva Preparation: 20 Likely Questions & Answers

## Architecture (Q1–Q5)
**Q1. Why did you choose Docker networks instead of a real AWS/Azure hybrid setup?**
A: The problem statement asks us to *design* a secure architecture; a full
cloud deployment risks billing and is high-effort for two students in the
available time. Docker's network isolation model maps directly onto VPC/
subnet segmentation, letting us build and test a real, working proof of
the same security principles at zero cost.

**Q2. What plays the role of a VPC in your project?**
A: A Docker user-defined bridge network. Containers only communicate if
they share a network — exactly like instances only communicate if their
subnets have a route between them.

**Q3. What is the single point of entry from the Internet?**
A: `cloud-gateway`, the only container with a published host port (8080).

**Q4. How is the hybrid connection modeled?**
A: `net-hybrid-link`, an internal-only Docker network connecting
`app-server` (cloud side) to `dc-gateway` (on-prem side), representing a
site-to-site VPN/Direct Connect link.

**Q5. Is your "VPN" actually encrypted?**
A: No — it's a network-topology simulation of access control and routing,
not a cryptographic tunnel. We say this explicitly in our documentation;
a real deployment would add IPsec/TLS at this boundary.

## IAM (Q6–Q9)
**Q6. How does your IAM model enforce least privilege?**
A: Each role in `ROLE_POLICIES` has an explicit allow-list of actions and
resources; nothing outside that list is permitted. `is_allowed()` denies
by default unless both the action and resource match the role's policy.

**Q7. How does this map to real AWS IAM?**
A: `users.json` ≈ IAM Users; `ROLE_POLICIES` ≈ IAM Policy documents;
`is_allowed()` ≈ AWS's policy evaluation logic (`iam:SimulatePrincipalPolicy`).

**Q8. Why is there also a role check inside `app-server`'s code (`/api/admin`)?**
A: Defense in depth — network segmentation and IAM should not be the only
control at a sensitive endpoint; the application itself re-checks the
caller's role via the `X-User-Role` header.

**Q9. What happens if a Faculty user tries to access `/api/admin`?**
A: Blocked (403) — Faculty's policy only lists `read`/`use` actions on
`app-server:/course` and `/teaching-portal`, not `/api/admin`.

## Segmentation (Q10–Q13)
**Q10. How do you guarantee web-app can never reach the database, even if the firewall rule is misconfigured?**
A: `web-app` is simply not attached to `net-vpc-app` at all — there is no
network route to `database`, independent of any rule. This is stronger
than relying solely on a security-group rule that could be edited by
mistake.

**Q11. What is `internal: true` doing in your Docker Compose file?**
A: It prevents that network from having any route to the outside world/
host, simulating a private subnet with no Internet Gateway/NAT.

**Q12. How would you express this same segmentation in Kubernetes?**
A: `configuration/k8s/` — a default-deny `NetworkPolicy` baseline, plus
explicit allow rules for web→app and app→db traffic only, using pod-label
selectors instead of Docker network membership.

**Q13. What's the difference between north-south and east-west traffic in your design?**
A: North-south = Internet ↔ cloud-gateway (controlled by nginx path
allow-list + rate limiting). East-west = web-app ↔ app-server ↔ database
(controlled by which Docker networks each container is attached to).

## Attack scenario (Q14–Q16)
**Q14. Walk me through your attack scenario.**
A: We simulate an attacker who has already compromised `web-app` (via
`docker exec`, standing in for a real RCE), then attempt lateral movement
to the database, the private datacenter, and an admin endpoint — all
three are blocked, proving containment.

**Q15. Why didn't you perform a real exploit?**
A: The assignment explicitly requires this to be done safely in a
controlled local lab, without attacking real external systems. Simulating
"already compromised" via `docker exec` demonstrates the containment
control without needing an actual vulnerability.

**Q16. What would happen if `app-server` itself were compromised instead of `web-app`?**
A: It's a more capable pivot point since it legitimately sits on
`net-vpc-web`, `net-vpc-app`, and `net-hybrid-link` — this is why
`app-server` additionally requires a service token (`X-Service-Token`) to
reach sensitive on-prem records, and why production designs would add
further controls (e.g. mTLS, egress filtering) at this specific tier.

## Faculty access & individual contribution (Q17–Q20)
**Q17. How does your faculty remote-access design differ from "just giving faculty a VPN"?**
A: SSH's `PermitOpen` directive scopes each faculty session to
`app-server:5000` only — VPN/SSH authentication alone does not grant
network-wide reachability, matching the principle that remote access
should be as narrowly scoped as the job requires.

**Q18. What's the difference in access between the `faculty` and `guest` SSH accounts?**
A: `faculty` can forward only to `app-server:5000`; `guest` has
`AllowTcpForwarding no` — no forwarding at all, demonstrating two
different least-privilege tiers on the same bastion.

**Q19. [Member 1] What specifically did you build and test?**
A: (Answer per your actual work — see README "Team Contribution" section
and your individual summary document.)

**Q20. [Member 2] What specifically did you build and test?**
A: (Answer per your actual work — see README "Team Contribution" section
and your individual summary document.)
