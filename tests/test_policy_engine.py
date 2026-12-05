
from guardian.backend.policy_engine import evaluate_policy


def test_explicit_allow():
    policies = {
        "default": "deny",
        "applications": {
            "browser": {"network": "allow"}
        }
    }

    assert evaluate_policy("browser", "network", policies) == "allow"


def test_explicit_deny():
    policies = {
        "default": "allow",
        "applications": {
            "browser": {"network": "deny"}
        }
    }

    assert evaluate_policy("browser", "network", policies) == "deny"


def test_ask_permission():
    policies = {
        "default": "deny",
        "applications": {
            "browser": {"network": "ask"}
        }
    }

    assert evaluate_policy("browser", "network", policies) == "ask"


def test_unknown_application_defaults_to_deny():
    policies = {
        "default": "deny",
        "applications": {}
    }

    assert evaluate_policy("unknown", "network", policies) == "deny"


def test_invalid_decision_defaults_to_deny():
    policies = {
        "default": "deny",
        "applications": {
            "browser": {"network": "something"}
        }
    }

    assert evaluate_policy("browser", "network", policies) == "deny"


def test_unknown_resource_defaults_to_deny():
    policies = {
        "default": "deny",
        "applications": {
            "browser": {"network": "allow"}
        }
    }

    assert evaluate_policy("browser", "camera", policies) == "deny"
