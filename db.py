"""
db.py - Single, shared connection layer for MySQL

Every other module talks to the database ONLY through this file:

    from db import execute_querys

    # read -> list of dicts
    rows = execute_query("SELECT * FROM patients WHERE id = %s", (1,), fetch=True)

    # write -> number of affected rows
    execute_query("UPDATE users SET locked = %s WHERE username = %s", (0, "dr_ahmed"))

IMPORTANT: never build SQL with f-strings or "+".
Always use %s placeholders and pass the values in params.
This is what prevents SQL Injection.
"""
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def execute_query(sql, params=None, fetch=False):
    conn = None
    cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, params or ())
        if fetch:
            return cursor.fetchall()
        conn.commit()
        return cursor.rowcount
    except Error:
        if conn is not None and conn.is_connected():
            conn.rollback()
        raise
    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()