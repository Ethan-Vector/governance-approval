from governance_approval.policy import PolicyGuard


def _policy() -> PolicyGuard:
    return PolicyGuard(require_boundary=True, allowed_boundaries=("read-only", "safe-write"))


def test_policy_allows_safe_write_apply() -> None:
    d = _policy().evaluate("requester", "safe-write", "deploy", "apply")
    assert d.allowed is True


def test_policy_denies_apply_under_read_only() -> None:
    d = _policy().evaluate("requester", "read-only", "deploy", "apply")
    assert d.allowed is False


def test_policy_denies_unknown_role() -> None:
    d = _policy().evaluate("guest", "safe-write", "deploy", "plan")
    assert d.allowed is False


def test_policy_denies_disallowed_boundary() -> None:
    d = _policy().evaluate("requester", "prod-root", "deploy", "plan")
    assert d.allowed is False


def test_can_approve_for_approver() -> None:
    assert _policy().can_approve("approver") is True


def test_cannot_approve_for_requester() -> None:
    assert _policy().can_approve("requester") is False
