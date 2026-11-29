"""
iam_api.py
Exposes the RBAC engine (iam_model.py) as an HTTP service so it can be
called from test scripts and from the demo, the same way a real
application would call AWS STS / IAM policy evaluation before granting
access to a resource.

Run standalone (no Docker required):
    pip install flask
    python3 iam_api.py
Then:
    curl "http://localhost:7000/authorize?username=bob_dev&action=deploy&resource=app-server"
    curl "http://localhost:7000/authorize?username=bob_dev&action=manage&resource=database"
"""

from flask import Flask, request, jsonify
from iam_model import is_allowed, ROLE_POLICIES, load_users

app = Flask(__name__)


@app.route("/authorize")
def authorize():
    username = request.args.get("username", "")
    action = request.args.get("action", "")
    resource = request.args.get("resource", "")
    allowed, reason = is_allowed(username, action, resource)
    return jsonify({
        "username": username, "action": action, "resource": resource,
        "allowed": allowed, "reason": reason,
    }), (200 if allowed else 403)


@app.route("/roles")
def roles():
    return jsonify(ROLE_POLICIES)


@app.route("/users")
def users():
    return jsonify(load_users())


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=7000)
