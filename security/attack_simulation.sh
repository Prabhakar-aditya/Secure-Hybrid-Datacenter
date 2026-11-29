#!/usr/bin/env bash
# attack_simulation.sh
#
# Simulates an attacker who has already compromised the public web-app
# container (foothold obtained via docker exec, standing in for a real
# RCE exploit — we do NOT perform real exploitation, per the assignment's
# instruction to keep this safe and local-only).
#
# From inside that container, the script attempts lateral movement into
# the database, the private datacenter, and the app-server's admin
# endpoint, and reports whether each attempt was correctly BLOCKED.
#
# Run this AFTER `docker compose up -d --build`.

set -uo pipefail

PASS=0
FAIL=0

banner() { echo; echo "=== $1 ==="; }

check_blocked() {
    local desc="$1"; local cmd="$2"
    echo "--- $desc"
    if eval "$cmd" > /tmp/attack_out.txt 2>&1; then
        echo "    RESULT: UNEXPECTED SUCCESS - segmentation FAILED for this path"
        cat /tmp/attack_out.txt
        FAIL=$((FAIL+1))
    else
        echo "    RESULT: BLOCKED as expected (containment holds)"
        cat /tmp/attack_out.txt
        PASS=$((PASS+1))
    fi
}

banner "STEP 1: Attacker obtains a foothold inside web-app (simulated)"
docker exec web-app sh -c "echo 'Attacker shell established inside web-app container'"

banner "STEP 2: Attempt 1 - Lateral movement to DATABASE (expected: BLOCKED)"
check_blocked "web-app -> database:5432" \
  "docker exec web-app sh -c 'python3 -c \"import socket; socket.create_connection((\\\"database\\\",5432), timeout=3)\"'"

banner "STEP 3: Attempt 2 - Lateral movement to PRIVATE DATACENTER (expected: BLOCKED)"
check_blocked "web-app -> legacy-service:6000 (private datacenter)" \
  "docker exec web-app sh -c 'python3 -c \"import socket; socket.create_connection((\\\"legacy-service\\\",6000), timeout=3)\"'"

banner "STEP 4: Attempt 3 - Privilege escalation on app-server /api/admin (expected: BLOCKED, no valid role)"
check_blocked "web-app -> app-server/api/admin (no X-User-Role header)" \
  "docker exec web-app sh -c 'python3 -c \"import urllib.request; urllib.request.urlopen(\\\"http://app-server:5000/api/admin\\\", timeout=3)\"'"

banner "SUMMARY"
echo "Blocked as expected: $PASS"
echo "Unexpected successes (containment failures): $FAIL"
if [ "$FAIL" -eq 0 ]; then
    echo "ATTACK CONTAINMENT: VERIFIED - compromise of web-app did not spread."
else
    echo "ATTACK CONTAINMENT: FAILED - review docker-compose.yml network membership."
fi
