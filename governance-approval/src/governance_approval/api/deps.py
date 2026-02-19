from governance_approval.config import load_config
from governance_approval.policy import PolicyGuard
from governance_approval.service import GovernanceService
from governance_approval.storage import SQLiteStore


def get_service() -> GovernanceService:
    cfg = load_config()
    store = SQLiteStore(cfg.db_path)
    policy = PolicyGuard(cfg.require_boundary, cfg.allowed_boundaries)
    service = GovernanceService(store, policy)
    service.init_db()
    return service
