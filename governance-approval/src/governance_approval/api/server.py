from fastapi import Depends, FastAPI, HTTPException

from governance_approval.api.deps import get_service
from governance_approval.api.schemas import ApproveRequestIn, CreateRequestIn
from governance_approval.models import ApprovalRequest
from governance_approval.service import GovernanceService

app = FastAPI(title="governance-approval", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/requests")
def create_request(
    payload: CreateRequestIn,
    svc: GovernanceService = Depends(get_service),
) -> dict[str, str]:
    try:
        req = ApprovalRequest(**payload.model_dump())
        return svc.create_request(req)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/requests/{request_id}/approve")
def approve_request(
    request_id: str,
    payload: ApproveRequestIn,
    svc: GovernanceService = Depends(get_service),
) -> dict[str, str]:
    try:
        return svc.approve_request(
            request_id=request_id,
            approver=payload.approver,
            role=payload.role,
        )
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/requests")
def list_requests(
    svc: GovernanceService = Depends(get_service),
) -> list[dict[str, str]]:
    return svc.list_requests()


@app.get("/audit")
def list_audit(
    limit: int = 50,
    svc: GovernanceService = Depends(get_service),
) -> list[dict[str, str]]:
    return svc.audit_log(limit=limit)
