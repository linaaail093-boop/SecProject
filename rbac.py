from functools import wraps


VALID_ROLES = {"doctor", "nurse", "admin"}

VALID_RESOURCES = {
    "medical_record",
    "prescription",
    "vital_signs",
    "patient_info",
    "user_accounts",
    "audit_log"
}

VALID_ACTIONS = {"read", "write", "delete"}


class PermissionDenied(Exception):
    pass


def load_permissions():
    from db import execute_query

    sql = """
        SELECT roles.name AS role,
               permissions.resource,
               permissions.action
        FROM permissions
        JOIN roles
        ON permissions.role_id = roles.id
    """

    rows = execute_query(sql, fetch=True)

    permissions = set()

    for row in rows:
        if isinstance(row, dict):
            permissions.add(
                (row["role"], row["resource"], row["action"])
            )
        else:
            permissions.add(tuple(row))

    return permissions


def is_allowed(role, resource, action):

    if role not in VALID_ROLES:
        return False

    if resource not in VALID_RESOURCES:
        return False

    if action not in VALID_ACTIONS:
        return False

    return (role, resource, action) in load_permissions()


def log_access(username, role, action,
               resource, result, details=""):

    from logger import log_access as save_log

    save_log(
        username, role, action,
        resource, result, details
    )


def require_permission(resource, action):

    def decorator(func):

        @wraps(func)
        def wrapper(user=None, *args, **kwargs):

            if (
                not isinstance(user, dict)
                or not user.get("id")
                or not user.get("username")
                or not user.get("role")
            ):

                log_access(
                    "anonymous",
                    "unknown",
                    action,
                    resource,
                    "denied",
                    "Unauthenticated user"
                )

                raise PermissionDenied(
                    "Authentication required."
                )

            username = user["username"]
            role = user["role"]

            if not is_allowed(role, resource, action):

                log_access(
                    username,
                    role,
                    action,
                    resource,
                    "denied",
                    "Insufficient permissions"
                )

                raise PermissionDenied(
                    f"Access denied: {role} cannot "
                    f"{action} {resource}."
                )

            log_access(
                username,
                role,
                action,
                resource,
                "allowed",
                "Permission granted"
            )

            return func(user, *args, **kwargs)

        return wrapper

    return decorator
