# Attack Scenario: Compromised Web Application → Attempted Lateral Movement

## Scenario narrative

1. An attacker on the Internet finds and exploits a hypothetical
   vulnerability in the public web application (`web-app`) — e.g. a
   remote-code-execution bug — and obtains a shell inside that container.
   *(We simulate "already compromised" via `docker exec`, rather than
   performing a real exploit — this is intentional and safe, per the
   assignment's instruction to keep this in a controlled local lab.)*
2. From inside the compromised `web-app` container, the attacker attempts
   to move laterally:
   - Attempt 1: reach the **database** directly (`database:5432`)
   - Attempt 2: reach the **private datacenter** legacy service
     (`legacy-service:6000` / via `dc-gateway`)
   - Attempt 3: reach the **app-server admin endpoint** without a valid role
3. Expected outcome: **all three attempts fail**, because:
   - `web-app` is not a member of `net-vpc-app`, `net-hybrid-link`, or
     `net-private-dc` — there is no network path to attempt 1 or 2 at all.
   - Attempt 3 reaches `app-server` (which IS reachable — that's the
     legitimate design), but is rejected at the application layer because
     no valid `X-User-Role: admin` header is present (defense in depth).

## What this demonstrates (mapped to the PDF's core question)

> "How can applications be segmented in VPCs such that we can mitigate any
> attack on a single application from spreading into other applications,
> VPCs or into the enterprise network itself?"

This scenario is the direct, executable answer: compromising the
**one application deliberately exposed to the Internet** does not grant
the attacker any network path to the database VPC, the hybrid link, or the
private datacenter — because those paths simply do not exist for that
container, not because of a rule that could be misconfigured or bypassed.

## How to run it

```bash
bash security/attack_simulation.sh
```

See `security/attack_simulation.sh` for the exact commands and
`tests/run_tests.sh` for the same checks integrated into the full test
suite (Test IDs T-02, T-08, T-03).

## Screenshot evidence required

- Screenshot 9 — terminal showing the attacker's shell inside `web-app`
  (`docker exec -it web-app sh`) attempting the lateral-movement commands.
- Screenshot 10 — terminal output showing all three attempts failing
  (connection refused / timeout / 403), i.e. containment.
