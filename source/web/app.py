"""
web-app: Internet-facing Web VPC tier.

Security design notes (for viva / documentation):
- This container is intentionally attached ONLY to net-vpc-web.
- It has no route to the database, the hybrid link, or the private
  datacenter network. If an attacker compromises this container
  (e.g. via a web app vulnerability), Docker's network isolation
  means they have no network path to pivot into the app-tier's
  private link, the database VPC, or the on-prem datacenter.
- It talks to app-server over HTTP on the shared net-vpc-web network.
"""

import os
import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
APP_SERVER_URL = os.environ.get("APP_SERVER_URL", "http://app-server:5000")


@app.route("/")
def home():
    return jsonify({
        "service": "web-app",
        "tier": "Cloud VPC-Web",
        "message": "Public web tier is reachable. This is the ONLY container "
                    "meant to be exposed to the Internet.",
    })


@app.route("/course")
def course():
    """Legitimate allowed flow: web -> app-server."""
    try:
        r = requests.get(f"{APP_SERVER_URL}/api/course", timeout=3)
        return jsonify({"web_tier": "ok", "app_tier_response": r.json()}), r.status_code
    except requests.exceptions.RequestException as e:
        return jsonify({"web_tier": "ok", "app_tier_response": None, "error": str(e)}), 502


@app.route("/attempt-db-access")
def attempt_db_access():
    """
    SECURITY TEST ENDPOINT (Test ID: T-02, Internet -> Database = BLOCKED).
    This deliberately tries to reach the database directly from the web
    tier to PROVE it is unreachable (no shared Docker network exists
    between web-app and database). Expected result: connection error.
    """
    import socket
    try:
        s = socket.create_connection(("database", 5432), timeout=3)
        s.close()
        return jsonify({"result": "UNEXPECTED: reached database directly - "
                                   "segmentation FAILED"}), 500
    except OSError as e:
        return jsonify({
            "result": "BLOCKED as expected",
            "reason": "web-app is not on net-vpc-app / db network; no route exists",
            "error": str(e),
        }), 403


@app.route("/attempt-private-dc-access")
def attempt_private_dc():
    """
    SECURITY TEST ENDPOINT (Test ID: T-08, Compromised Web App -> Private DC = BLOCKED).
    """
    import socket
    try:
        s = socket.create_connection(("legacy-service", 6000), timeout=3)
        s.close()
        return jsonify({"result": "UNEXPECTED: reached private datacenter - "
                                   "segmentation FAILED"}), 500
    except OSError as e:
        return jsonify({
            "result": "BLOCKED as expected",
            "reason": "web-app has no network path to net-hybrid-link or net-private-dc",
            "error": str(e),
        }), 403


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
