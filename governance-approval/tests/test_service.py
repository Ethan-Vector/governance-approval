from governance_approval.models import ApprovalRequest
from governance_approval.policy import PolicyGuard
from governance_approval.service import GovernanceService
from governance_approval.storage import SQLiteStore


def _svc(tmp_path):
    db = tmp_path / "test.db"
    svc = GovernanceService(
        store=SQLiteStore(str(db)),
        policy=PolicyGuard(require_boundary=True, allowed_boundaries=("read-only", "safe-write")),
    )
    svc.init_db()
    return svc


def test_create_request_success(tmp_path) -> None:
    svc = _svc(tmp_path)
    out = svc.create_request(
        ApprovalRequest(
            request_id="req-1",
            requester="alice",
            role="requester",
            tool="deploy",
            action="plan",
            boundary="read-only",
        )
    )
    assert out["status"] == "PENDING"


def test_create_duplicate_request_fails(tmp_path) -> None:
    svc = _svc(tmp_path)
    req = ApprovalRequest(
        request_id="req-dup",
        requester="alice",
        role="requester",
        tool="deploy",
        action="plan",
        boundary="read-only",
    )
    svc.create_request(req)
    try:
        svc.create_request(req)
        raise AssertionError("Expected duplicate request failure")
    except ValueError as exc:
        assert "already exists" in str(exc)


def test_approve_request_success(tmp_path) -> None:
    svc = _svc(tmp_path)
    svc.create_request(
        ApprovalRequest(
            request_id="req-2",
            requester="alice",
            role="requester",
            tool="deploy",
            action="plan",
            boundary="read-only",
        )
    )
    out = svc.approve_request("req-2", approver="bob")
    assert out["status"] == "APPROVED"


def test_approve_requires_role(tmp_path) -> None:
    svc = _svc(tmp_path)
    svc.create_request(
        ApprovalRequest(
            request_id="req-3",
            requester="alice",
            role="requester",
            tool="deploy",
            action="plan",
            boundary="read-only",
        )
    )
    try:
        svc.approve_request("req-3", approver="alice", role="requester")
        raise AssertionError("Expected permission failure")
    except PermissionError as exc:
        assert "not permitted" in str(exc)


def test_audit_log_written(tmp_path) -> None:
    svc = _svc(tmp_path)
    svc.create_request(
        ApprovalRequest(
            request_id="req-4",
            requester="alice",
            role="requester",
            tool="deploy",
            action="plan",
            boundary="read-only",
        )
    )
    logs = svc.audit_log(limit=10)
    assert len(logs) >= 1
