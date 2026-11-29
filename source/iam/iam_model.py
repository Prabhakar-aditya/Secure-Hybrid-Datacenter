"""
iam_model.py
A local, dependency-free Role-Based Access Control (RBAC) engine that
demonstrates the same principles as cloud IAM (AWS IAM / Azure AD RBAC):

    Identity -> Role -> Attached Policy (allowed actions on resources)

This is the "local demonstrable equivalent" referenced in the project plan,
with an explicit mapping to real cloud IAM concepts documented in
configuration/security_groups.md.

Run directly for a command-line demonstration:
    python3 iam_model.py
"""

import json
import os

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")


# Least-privilege policy definitions.
# Maps to: AWS IAM Policy documents / Azure RBAC role definitions.
ROLE_POLICIES = {
    "Administrator": {
        "description": "Full administrative control (equivalent to AWS AdministratorAccess).",
        "allowed_actions": ["*"],
        "allowed_resources": ["*"],
    },
    "Developer": {
        "description": "Deploy and manage application resources only.",
        "allowed_actions": ["read", "write", "deploy"],
        "allowed_resources": ["web-app", "app-server"],
    },
    "DatabaseAdministrator": {
        "description": "Manage database resources only (equivalent to an AWS RDS-scoped IAM role).",
        "allowed_actions": ["read", "write", "backup", "restore"],
        "allowed_resources": ["database"],
    },
    "Faculty": {
        "description": "Access only the teaching application, nothing administrative.",
        "allowed_actions": ["read", "use"],
        "allowed_resources": ["app-server:/course", "app-server:/teaching-portal"],
    },
    "Guest": {
        "description": "Minimal access - public web tier only.",
        "allowed_actions": ["read"],
        "allowed_resources": ["web-app:/"],
    },
}


def load_users():
    with open(USERS_FILE) as f:
        return json.load(f)


def is_allowed(username, action, resource):
    """
    Core least-privilege decision function.
    Returns (allowed: bool, reason: str)
    """
    users = load_users()
    user = next((u for u in users if u["username"] == username), None)
    if not user:
        return False, f"DENY: unknown user '{username}'"

    role = user["role"]
    policy = ROLE_POLICIES.get(role)
    if not policy:
        return False, f"DENY: role '{role}' has no policy defined"

    action_ok = "*" in policy["allowed_actions"] or action in policy["allowed_actions"]
    resource_ok = "*" in policy["allowed_resources"] or resource in policy["allowed_resources"]

    if action_ok and resource_ok:
        return True, f"ALLOW: role '{role}' permits '{action}' on '{resource}'"
    return False, (f"DENY: role '{role}' does not permit action='{action}' "
                    f"on resource='{resource}' (least privilege enforced)")


def demo():
    scenarios = [
        ("alice_admin", "manage", "*"),
        ("bob_dev", "deploy", "app-server"),
        ("bob_dev", "manage", "database"),          # should be denied
        ("carol_dba", "backup", "database"),
        ("carol_dba", "deploy", "app-server"),       # should be denied
        ("dave_faculty", "read", "app-server:/course"),
        ("dave_faculty", "manage", "*"),             # should be denied
        ("erin_guest", "read", "web-app:/"),
        ("erin_guest", "read", "app-server:/course"),  # should be denied
    ]

    print(f"{'USER':15} {'ACTION':10} {'RESOURCE':22} RESULT")
    print("-" * 80)
    for username, action, resource in scenarios:
        allowed, reason = is_allowed(username, action, resource)
        verdict = "ALLOWED" if allowed else "BLOCKED"
        print(f"{username:15} {action:10} {resource:22} {verdict:8} | {reason}")


if __name__ == "__main__":
    demo()
