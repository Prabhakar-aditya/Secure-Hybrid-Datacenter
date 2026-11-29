"""
legacy-service: runs INSIDE the private datacenter (net-private-dc only).

This represents an on-prem legacy application/service (e.g. a legacy student
records system) that the cloud-hosted app-server must reach as part of a
hybrid workload. It is never attached to net-vpc-web, net-vpc-app, or
net-hybrid-link directly - it can only be reached through dc-gateway.
"""

from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/status")
def status():
    return jsonify({
        "service": "legacy-service",
        "location": "Private Datacenter",
        "status": "reachable only via dc-gateway over the hybrid link",
    })


@app.route("/sensitive-records")
def sensitive_records():
    """
    SECURITY TEST ENDPOINT.
    Demonstrates that even a legitimate hybrid caller (app-server) does not
    get unrestricted access - sensitive records require an internal
    service token, modelling IAM/service-to-service auth across the
    hybrid boundary rather than blanket trust.
    """
    from flask import request
    token = request.headers.get("X-Service-Token", "")
    if token != "internal-trusted-token":
        return jsonify({"result": "BLOCKED", "reason": "missing/invalid service token"}), 403
    return jsonify({"result": "ALLOWED", "records": ["record-001", "record-002"]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=6000)
