from __future__ import annotations

from governance_approval.models import PolicyDecision


class PolicyGuard:
    def __init__(self, require_boundary: bool, allowed_boundaries: tuple[str, ...]) -> None:
        self.require_boundary = require_boundary
        self.allowed_boundaries = set(allowed_boundaries)

    def can_approve(self, role: str) -> bool:
        return role == "approver"

    def evaluate(self, role: str, boundary: str, tool: str, action: str) -> PolicyDecision:
        if role not in {"requester", "approver"}:
            return PolicyDecision(False, f"Unknown role: {role}")
        if self.require_boundary and not boundary:
            return PolicyDecision(False, "Boundary is required")
        if boundary and boundary not in self.allowed_boundaries:
            return PolicyDecision(False, f"Boundary not allowed: {boundary}")
        if action == "apply" and boundary == "read-only":
            return PolicyDecision(False, "Cannot apply changes under read-only boundary")
        if tool.strip() == "":
            return PolicyDecision(False, "Tool is required")
        return PolicyDecision(True, "Allowed")
