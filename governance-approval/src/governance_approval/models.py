from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class ApprovalRequest:
    request_id: str
    requester: str
    role: str
    tool: str
    action: str
    boundary: str
    status: str = "PENDING"
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class PolicyDecision:
    allowed: bool
    reason: str
