from db import execute_query
from rbac import PermissionDenied, require_permission

ALLOWED_FILTER_COLUMNS = {
    "username": "username = %s",
    "role": "role = %s",
    "action": "action = %s",
    "resource": "resource = %s",
    "result": "result = %s",
}


def log_access(username, role, action, resource, result, details=""):
    query = """
        INSERT INTO audit_log (username, role, action, resource, result, details)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    params = (username, role, action, resource, result, details)
    return execute_query(query, params, fetch=False)


@require_permission("audit_log", "read")
def view_audit_logs(user, filters=None, limit=100):
    filters = filters or {}
    clauses = []
    params = []

    for key, sql_clause in ALLOWED_FILTER_COLUMNS.items():
        value = filters.get(key)
        if value:
            clauses.append(sql_clause)
            params.append(value)

    if filters.get("start_time"):
        clauses.append("timestamp >= %s")
        params.append(filters["start_time"])

    if filters.get("end_time"):
        clauses.append("timestamp <= %s")
        params.append(filters["end_time"])

    query = """
        SELECT id, timestamp, username, role, action, resource, result, details
        FROM audit_log
    """
    if clauses:
        query += " WHERE " + " AND ".join(clauses)

    query += " ORDER BY timestamp DESC, id DESC LIMIT %s"
    params.append(int(limit))

    rows = execute_query(query, tuple(params), fetch=True)
    return {
        "success": True,
        "count": len(rows),
        "data": rows,
    }