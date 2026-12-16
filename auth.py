import bcrypt
from config import MAX_FAILED_ATTEMPTS
from db import get_connection

VALID_ROLES = ("doctor", "nurse", "admin")


def hash_password(password: str) -> str:
    if not isinstance(password, str) or not password:
        raise ValueError("Password must be a non-empty string.")
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    if not password or not password_hash:
        return False
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def _get_role_id(cursor, role: str) -> int | None:
    if role not in VALID_ROLES:
        return None
    cursor.execute("SELECT id FROM roles WHERE name = %s", (role,))
    row = cursor.fetchone()
    return row["id"] if row else None


def create_user(username: str, password: str, role: str, conn=None) -> bool:
    owns_conn = conn is None
    if owns_conn:
        conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        role_id = _get_role_id(cursor, role)
        if role_id is None:
            return False

        cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
        if cursor.fetchone():
            return False

        pw_hash = hash_password(password)
        cursor.execute(
            """
            INSERT INTO users (username, password_hash, role_id, failed_attempts, locked)
            VALUES (%s, %s, %s, 0, 0)
            """,
            (username, pw_hash, role_id),
        )
        conn.commit()
        return True
    finally:
        if owns_conn and conn.is_connected():
            conn.close()


def delete_user(username: str, conn=None) -> bool:
    owns_conn = conn is None
    if owns_conn:
        conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = %s", (username,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        if owns_conn and conn.is_connected():
            conn.close()


def seed_demo_users(conn=None) -> None:
    demo_users = [
        ("dr_ahmed", "doc123", "doctor"),
        ("nurse_sara", "nurse123", "nurse"),
        ("admin_lina", "admin123", "admin"),
    ]
    for username, password, role in demo_users:
        create_user(username, password, role, conn=conn)


def login(username: str, password: str, conn=None) -> dict | None:
    owns_conn = conn is None
    if owns_conn:
        conn = get_connection()
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT u.id, u.username, u.password_hash, r.name AS role,
                   u.failed_attempts, u.locked
            FROM users u
            JOIN roles r ON u.role_id = r.id
            WHERE u.username = %s
            """,
            (username,),
        )
        row = cursor.fetchone()
        if not row:
            return None

        if row["locked"]:
            return None

        if verify_password(password, row["password_hash"]):
            cursor.execute(
                "UPDATE users SET failed_attempts = 0, locked = 0 WHERE id = %s",
                (row["id"],),
            )
            conn.commit()
            return {
                "id": row["id"],
                "username": row["username"],
                "role": row["role"],
            }

        new_attempts = (row["failed_attempts"] or 0) + 1
        is_locked = 1 if new_attempts >= MAX_FAILED_ATTEMPTS else 0
        cursor.execute(
            "UPDATE users SET failed_attempts = %s, locked = %s WHERE id = %s",
            (new_attempts, is_locked, row["id"]),
        )
        conn.commit()
        return None
    finally:
        if owns_conn and conn.is_connected():
            conn.close()