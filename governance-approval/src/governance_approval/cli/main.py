from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer

from governance_approval.config import load_config
from governance_approval.logging_config import configure_logging
from governance_approval.models import ApprovalRequest
from governance_approval.policy import PolicyGuard
from governance_approval.service import GovernanceService
from governance_approval.storage import SQLiteStore

app = typer.Typer(help="Governance approvals and policy guard CLI")


def _service(db_path: Optional[str] = None) -> GovernanceService:
    cfg = load_config()
    configure_logging(cfg.log_level)
    final_db_path = db_path or cfg.db_path
    Path(final_db_path).parent.mkdir(parents=True, exist_ok=True)
    svc = GovernanceService(
        store=SQLiteStore(final_db_path),
        policy=PolicyGuard(cfg.require_boundary, cfg.allowed_boundaries),
    )
    svc.init_db()
    return svc


@app.command("init-db")
def init_db(db_path: str = typer.Option("data/governance.db", help="SQLite path")) -> None:
    svc = _service(db_path=db_path)
    svc.init_db()
    typer.echo(f"Initialized database at {db_path}")


@app.command("policy-check")
def policy_check(
    role: str = typer.Option(...),
    boundary: str = typer.Option(...),
    tool: str = typer.Option(...),
    action: str = typer.Option(...),
    db_path: str = typer.Option("data/governance.db"),
) -> None:
    svc = _service(db_path=db_path)
    decision = svc.policy_check(role=role, boundary=boundary, tool=tool, action=action)
    typer.echo(json.dumps({"allowed": decision.allowed, "reason": decision.reason}, indent=2))


@app.command("request-create")
def request_create(
    request_id: str = typer.Option(...),
    requester: str = typer.Option(...),
    tool: str = typer.Option(...),
    action: str = typer.Option(...),
    boundary: str = typer.Option(...),
    role: str = typer.Option("requester"),
    db_path: str = typer.Option("data/governance.db"),
) -> None:
    svc = _service(db_path=db_path)
    req = ApprovalRequest(
        request_id=request_id,
        requester=requester,
        role=role,
        tool=tool,
        action=action,
        boundary=boundary,
    )
    try:
        output = svc.create_request(req)
        typer.echo(json.dumps(output, indent=2))
    except ValueError as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from None


@app.command("request-approve")
def request_approve(
    request_id: str = typer.Option(...),
    approver: str = typer.Option(...),
    role: str = typer.Option("approver"),
    db_path: str = typer.Option("data/governance.db"),
) -> None:
    svc = _service(db_path=db_path)
    try:
        output = svc.approve_request(request_id=request_id, approver=approver, role=role)
        typer.echo(json.dumps(output, indent=2))
    except (ValueError, PermissionError) as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from None


@app.command("request-list")
def request_list(db_path: str = typer.Option("data/governance.db")) -> None:
    svc = _service(db_path=db_path)
    typer.echo(json.dumps(svc.list_requests(), indent=2))


@app.command("audit-show")
def audit_show(
    limit: int = typer.Option(50, min=1, max=500),
    db_path: str = typer.Option("data/governance.db"),
) -> None:
    svc = _service(db_path=db_path)
    typer.echo(json.dumps(svc.audit_log(limit=limit), indent=2))


if __name__ == "__main__":
    app()
