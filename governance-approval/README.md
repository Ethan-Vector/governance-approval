# governance-approval

`governance-approval` is a local-first governance toolkit that combines a minimal API and CLI to manage approval requests, enforce access control, keep an audit trail, and apply a policy guard boundary before tool execution.

## What problem it solves
Teams often need lightweight governance for internal automations and tool use, but full enterprise platforms are heavy. This project provides a pragmatic baseline:
- Approval workflow for tool execution requests.
- Role-based checks (`requester`, `approver`).
- Immutable audit log for who did what and when.
- Policy boundary validation to prevent disallowed execution contexts.

## Architecture

```text
+----------------------+        +---------------------+
| CLI (gov-approval)   | -----> | Governance Service  |
+----------------------+        | - approvals         |
        |                       | - policy guard      |
        v                       | - audit trail       |
+----------------------+        +----------+----------+
| FastAPI HTTP API     | ------------------|
+----------------------+                   v
                                  +------------------+
                                  | SQLite datastore |
                                  +------------------+
```

## Quickstart

```bash
cd ~/Desktop/github/governance-approval
python3 -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
cp .env.example .env
gov-approval init-db --db-path data/governance.db
gov-approval request-create --request-id req-001 --requester alice --tool deploy --action apply --boundary safe-write
gov-approval request-approve --request-id req-001 --approver bob
gov-approval audit-show --limit 20
```

Run API server:

```bash
uvicorn governance_approval.api.server:app --host 127.0.0.1 --port 8000
```

## Configuration
Copy `.env.example` to `.env` and adjust values:
- `APP_ENV`: runtime mode.
- `APP_LOG_LEVEL`: logging level.
- `APP_DB_PATH`: SQLite path.
- `APP_REQUIRE_BOUNDARY`: enable policy boundary enforcement.
- `APP_ALLOWED_BOUNDARIES`: comma-separated allowed boundaries.

## Usage examples

```bash
# validate policy guard before execution
gov-approval policy-check --role requester --boundary safe-write --tool deploy --action apply

# create request
gov-approval request-create --request-id req-100 --requester alice --tool terraform --action plan --boundary read-only

# approve request
gov-approval request-approve --request-id req-100 --approver bob

# list requests
gov-approval request-list
```

## Testing

```bash
make test
```

## Troubleshooting
- `Database error: unable to open`: ensure parent directory for `APP_DB_PATH` exists or run `gov-approval init-db` first.
- `Boundary not allowed`: update `APP_ALLOWED_BOUNDARIES` or pass an allowed boundary.
- `Role not permitted`: only `approver` role can approve requests.
