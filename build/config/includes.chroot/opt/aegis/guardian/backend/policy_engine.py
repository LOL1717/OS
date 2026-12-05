
VALID_DECISIONS = {"allow", "deny", "ask"}


def evaluate_policy(app_id: str, resource: str, policies: dict) -> str:
    """
    Evaluate an application's access request.

    Returns: allow, deny, or ask.
    """

    default_decision = policies.get("default", "deny")

    if default_decision not in VALID_DECISIONS:
        default_decision = "deny"

    applications = policies.get("applications", {})
    app_policy = applications.get(app_id, {})

    decision = app_policy.get(resource, default_decision)

    if decision not in VALID_DECISIONS:
        return "deny"

    return decision
