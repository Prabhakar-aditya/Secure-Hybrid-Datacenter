# 5–10 Minute Demonstration Script

**Total time budget: ~8 minutes.** Assign speakers as marked.

## 1. Problem statement & architecture overview (1.5 min) — Member 1
- State the problem in one sentence: secure hybrid datacenter + public
  cloud architecture with IAM, security groups, and segmentation that
  contains a single-application compromise.
- Show `architecture/architecture_diagram.md` diagram. Point out the four
  zones: public, web tier, app/DB tier, private datacenter — and the two
  chokepoints (`cloud-gateway`, `dc-gateway`).

## 2. Bring the environment up (1 min) — Member 1
```bash
docker compose up -d --build
docker compose ps
```
Narrate: "each container is placed in a specific network — that's our VPC/
subnet equivalent."

## 3. Show the application working end-to-end (1 min) — Member 2
```bash
curl http://localhost:8080/
curl http://localhost:8080/course
```
Narrate the legitimate flow: Internet → cloud-gateway → web-app →
app-server → database.

## 4. Show IAM in action (1.5 min) — Member 2
```bash
python3 source/iam/iam_model.py
```
Point out at least one ALLOW and one BLOCK from a different role, and
explain least privilege in one sentence per role.

## 5. Demonstrate blocked traffic / security groups (1.5 min) — Member 1
```bash
curl -i http://localhost:8080/attempt-db-access
curl -i http://localhost:8080/admin
```
Explain: these fail not because of a rule that "might" be misconfigured,
but because no network path exists at all (`web-app` isn't a member of
`net-vpc-app`).

## 6. Run the attack simulation (1.5 min) — Member 2
```bash
bash security/attack_simulation.sh
```
Narrate live: "we're simulating a compromised web-app trying to move
laterally into the database and the private datacenter — watch all three
attempts get blocked."

## 7. Faculty remote access (1 min) — Member 1
Show the SSH tunnel to `app-server` succeeding, and the tunnel to
`database` being refused by the server (`administratively prohibited`).

## 8. Close (30 sec) — Both
State the mapping back to the Cisco problem statement: IAM ✓, security
groups ✓, VPC segmentation ✓, hybrid connectivity ✓, faculty access ✓,
attack containment ✓, and that the design stayed simple enough for a
2-person team to build and explain.
