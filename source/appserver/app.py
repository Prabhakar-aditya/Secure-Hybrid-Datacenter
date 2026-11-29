"""
app-server: Cloud App VPC tier.

Security design notes:
- Attached to net-vpc-web (so web-app can call it), net-vpc-app (so it can
  reach the database), and net-hybrid-link (so it can reach the on-prem
  legacy-service through dc-gateway). This is the ONLY cloud container that
  bridges all three - representing a controlled, audited hybrid workload,
  not an open pipe.
- It does NOT expose a route back to net-private-dc directly; it can only
  reach dc-gateway on net-hybrid-link, which is the sole chokepoint into
  the private datacenter.
"""

import os
import time
import psycopg2
import requests
from flask import Flask, jsonify

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "database")
DB_PORT = os.environ.get("DB_PORT", "5432")
LEGACY_SERVICE_URL = os.environ.get("LEGACY_SERVICE_URL", "http://legacy-service:6000")


def get_db_connection(retries=5, delay=2):
    last_err = None
    for _ in range(retries):
        try:
            return psycopg2.connect(
                host=DB_HOST, port=DB_PORT,
                dbname="coursedb", user="appuser",
                password="change_me_in_real_deployment",
                connect_timeout=3,
            )
        except Exception as e:
            last_err = e
            time.sleep(delay)
    raise last_err


@app.route("/api/course")
def course():
    """Legitimate allowed flow: app-server -> database."""
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, title FROM courses;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify({"tier": "app-server", "courses": rows})
    except Exception as e:
        return jsonify({"tier": "app-server", "error": str(e)}), 500


@app.route("/api/admin")
def admin_only():
    """
    SECURITY TEST ENDPOINT (Test ID: T-03/T-07, restricted/admin resources).
    In this simulation, IAM enforcement is demonstrated by the separate
    iam_api service (source/iam). This endpoint exists to show that the
    app tier ALSO independently checks for an admin header, i.e. defense
    in depth rather than relying on network segmentation alone.
    """
    from flask import request
    role = request.headers.get("X-User-Role", "guest")
    if role != "admin":
        return jsonify({"result": "BLOCKED", "reason": "role != admin", "role": role}), 403
    return jsonify({"result": "ALLOWED", "role": role, "admin_panel": "ok"})


@app.route("/api/hybrid/legacy-status")
def legacy_status():
    """
    Legitimate allowed flow: app-server -> dc-gateway -> legacy-service
    (private datacenter), over the simulated hybrid link.
    """
    try:
        r = requests.get(f"{LEGACY_SERVICE_URL}/status", timeout=3)
        return jsonify({"tier": "app-server", "legacy_service": r.json()})
    except requests.exceptions.RequestException as e:
        return jsonify({"tier": "app-server", "legacy_service": None, "error": str(e)}), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
