import auth
from logger import view_audit_logs
from rbac import require_permission


@require_permission("user_accounts", "write")
def create_user(user: dict, username: str, password: str, role: str) -> bool:
    return auth.create_user(username, password, role)


@require_permission("user_accounts", "delete")
def delete_user(user: dict, username: str) -> bool:
    return auth.delete_user(username)


def view_audit_log(user: dict, filters=None, limit=100) -> list[dict]:
    res = view_audit_logs(user, filters=filters, limit=limit)
    return res.get("data", []) if isinstance(res, dict) else []