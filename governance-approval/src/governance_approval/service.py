from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from governance_approval.models import ApprovalRequest, PolicyDecision
from governance_approval.policy import PolicyGuard
from governance_approval.storage import SQLiteStore

logger = logging.getLogger(__name__)


class GovernanceService:
    def __init__(self, store: SQLiteStore, policy: PolicyGuard) -> None:
        self.store = store
        self.policy = policy

    def init_db(self) -> None:
        self.store.init_db()

    def policy_check(self, role: str, boundary: str, tool: str, action: str) -> PolicyDecision:
        decision = self.policy.evaluate(role=role, boundary=boundary, tool=tool, action=action)
        logger.info("policy_check", extra={"role": role, "allowed": decision.allowed})
        return decision

    def create_request(self, req: ApprovalRequest) -> dict[str, str]:
        decision = self.policy_check(req.role, req.boundary, req.tool, req.action)
        if not decision.allowed:
            raise ValueError(decision.reason)

        if self.store.get_request(req.request_id):
            raise ValueError(f"Request already exists: {req.request_id}")

        payload = {
            "request_id": req.request_id,
            "requester": req.requester,
            "role": req.role,
            "tool": req.tool,
            "action": req.action,
            "boundary": req.boundary,
            "status": req.status,
            "created_at": req.created_at,
        }
        self.store.insert_request(payload)
        self._audit(req.request_id, req.requester, "REQUEST_CREATED", payload)
        return {"request_id": req.request_id, "status": req.status}

    def approve_request(
        self,
        request_id: str,
        approver: str,
        role: str = "approver",
    ) -> dict[str, str]:
        if not self.policy.can_approve(role):
            raise PermissionError("Role not permitted to approve")

        existing = self.store.get_request(request_id)
        if not existing:
            raise ValueError(f"Request not found: {request_id}")

        if existing["status"] != "PENDING":
            raise ValueError(f"Request is not pending: {request_id}")

        updated = self.store.update_status(request_id, "APPROVED")
        if not updated:
            raise RuntimeError("Failed to update request status")

        self._audit(request_id, approver, "REQUEST_APPROVED", {"status": "APPROVED"})
        return {"request_id": request_id, "status": "APPROVED"}

    def list_requests(self) -> list[dict[str, str]]:
        return self.store.list_requests()

    def audit_log(self, limit: int = 50) -> list[dict[str, str]]:
        return self.store.list_audit(limit=limit)

    def _audit(self, request_id: str, actor: str, event: str, details: dict[str, str]) -> None:
        self.store.append_audit(
            request_id=request_id,
            actor=actor,
            event=event,
            details=json.dumps(details, sort_keys=True),
            created_at=datetime.now(timezone.utc).isoformat(),
        )
