#!/usr/bin/env bash
# run_tests.sh — automated execution of tests/test_plan.md (T-01 .. T-13)
#
# Prerequisites:
#   docker compose up -d --build
#   (IAM API tests) cd source/iam && python3 iam_api.py &   # port 7000
#
# Usage:
#   bash tests/run_tests.sh | tee tests/results.log

HOST="localhost"
GATEWAY_PORT=8080
IAM_PORT=7000
PASS=0
FAIL=0

result() {
    local id="$1" desc="$2" expected="$3" actual="$4"
    if [ "$expected" = "$actual" ]; then
        echo "[PASS] $id - $desc (expected=$expected, actual=$actual)"
        PASS=$((PASS+1))
    else
        echo "[FAIL] $id - $desc (expected=$expected, actual=$actual)"
        FAIL=$((FAIL+1))
    fi
}

echo "================================================================"
echo " CyberSecurity-Hybrid-Datacenter — Automated Security Test Suite"
echo " $(date)"
echo "================================================================"

# --- T-01: Internet -> web-app via cloud-gateway = ALLOWED -------------
code=$(curl -s -o /dev/null -w "%{http_code}" http://$HOST:$GATEWAY_PORT/)
[ "$code" = "200" ] && actual="ALLOWED" || actual="BLOCKED"
result "T-01" "Internet -> web-app (public homepage)" "ALLOWED" "$actual"

# --- T-02: web-app -> database = BLOCKED --------------------------------
code=$(curl -s -o /dev/null -w "%{http_code}" http://$HOST:$GATEWAY_PORT/attempt-db-access)
[ "$code" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
result "T-02" "web-app -> database (direct)" "BLOCKED" "$actual"

# --- T-03: unauthorized -> app-server /api/admin = BLOCKED --------------
code=$(docker exec app-server sh -c "python3 -c \"
import urllib.request
try:
    urllib.request.urlopen('http://localhost:5000/api/admin', timeout=3)
    print(200)
except urllib.error.HTTPError as e:
    print(e.code)
\"" 2>/dev/null)
[ "$code" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
result "T-03" "Unauthorized -> app-server /api/admin" "BLOCKED" "$actual"

# --- T-04: app-server -> database = ALLOWED -----------------------------
code=$(curl -s -o /dev/null -w "%{http_code}" http://$HOST:$GATEWAY_PORT/course)
[ "$code" = "200" ] && actual="ALLOWED" || actual="BLOCKED"
result "T-04" "app-server -> database (via web/course)" "ALLOWED" "$actual"

# --- T-05: Internet -> /admin path at gateway = BLOCKED ------------------
code=$(curl -s -o /dev/null -w "%{http_code}" http://$HOST:$GATEWAY_PORT/admin)
[ "$code" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
result "T-05" "Internet -> /admin path at gateway" "BLOCKED" "$actual"

# --- T-06: app-server -> legacy-service /status (hybrid link) = ALLOWED -
code=$(curl -s -o /dev/null -w "%{http_code}" http://$HOST:$GATEWAY_PORT/course)  # triggers app-server path indirectly
inside=$(docker exec app-server sh -c "python3 -c \"
import urllib.request
try:
    r = urllib.request.urlopen('http://dc-gateway:6000/status', timeout=3)
    print(r.status)
except Exception as e:
    print('ERR')
\"" 2>/dev/null)
[ "$inside" = "200" ] && actual="ALLOWED" || actual="BLOCKED"
result "T-06" "app-server -> legacy-service /status (hybrid link)" "ALLOWED" "$actual"

# --- T-07: hybrid access to sensitive-records without token = BLOCKED --
inside=$(docker exec app-server sh -c "python3 -c \"
import urllib.request
try:
    urllib.request.urlopen('http://dc-gateway:6000/sensitive-records', timeout=3)
    print(200)
except urllib.error.HTTPError as e:
    print(e.code)
\"" 2>/dev/null)
[ "$inside" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
result "T-07" "hybrid: sensitive-records without service token" "BLOCKED" "$actual"

# --- T-08: compromised web-app -> legacy-service (private DC) = BLOCKED -
inside=$(docker exec web-app sh -c "python3 -c \"
import socket
try:
    socket.create_connection(('legacy-service', 6000), timeout=3)
    print('REACHED')
except OSError:
    print('BLOCKED')
\"" 2>/dev/null)
[ "$inside" = "BLOCKED" ] && actual="BLOCKED" || actual="ALLOWED"
result "T-08" "compromised web-app -> private datacenter" "BLOCKED" "$actual"

# --- T-11..T-13: IAM API tests (requires iam_api.py running on :7000) ---
if curl -s -o /dev/null "http://$HOST:$IAM_PORT/roles"; then
    code=$(curl -s -o /dev/null -w "%{http_code}" "http://$HOST:$IAM_PORT/authorize?username=alice_admin&action=manage&resource=*")
    [ "$code" = "200" ] && actual="ALLOWED" || actual="BLOCKED"
    result "T-11" "IAM: alice_admin manage *" "ALLOWED" "$actual"

    code=$(curl -s -o /dev/null -w "%{http_code}" "http://$HOST:$IAM_PORT/authorize?username=bob_dev&action=manage&resource=database")
    [ "$code" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
    result "T-12" "IAM: bob_dev (Developer) manage database" "BLOCKED" "$actual"

    code=$(curl -s -o /dev/null -w "%{http_code}" "http://$HOST:$IAM_PORT/authorize?username=erin_guest&action=read&resource=app-server:/course")
    [ "$code" = "403" ] && actual="BLOCKED" || actual="ALLOWED"
    result "T-13" "IAM: erin_guest (Guest) read app-server:/course" "BLOCKED" "$actual"
else
    echo "[SKIP] T-11/T-12/T-13 - IAM API not running. Start with: cd source/iam && python3 iam_api.py"
fi

echo "================================================================"
echo " RESULTS: PASS=$PASS  FAIL=$FAIL"
echo "================================================================"
