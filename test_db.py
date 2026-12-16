"""
test_db.py - Tests for Task 1
Run:  python -m unittest test_db -v      (or: pytest test_db.py)
Requires schema.sql and seed.sql to have been executed first.
"""
import unittest

from db import get_connection, execute_query

EXPECTED_TABLES = {
    "roles", "users", "permissions", "patients",
    "medical_records", "prescriptions", "vital_signs", "audit_log",
}


def allowed(role, resource, action):
    rows = execute_query(
        """SELECT 1 FROM permissions p JOIN roles r ON p.role_id = r.id
           WHERE r.name = %s AND p.resource = %s AND p.action = %s""",
        (role, resource, action), fetch=True)
    return len(rows) > 0


class TestConnection(unittest.TestCase):
    def test_connection_works(self):
        conn = get_connection()
        self.assertTrue(conn.is_connected())
        conn.close()

    def test_execute_query_fetch(self):
        rows = execute_query("SELECT 1 AS x", fetch=True)
        self.assertEqual(rows, [{"x": 1}])


class TestSchema(unittest.TestCase):
    def test_all_tables_exist(self):
        rows = execute_query("SHOW TABLES", fetch=True)
        tables = {list(r.values())[0] for r in rows}
        self.assertTrue(EXPECTED_TABLES.issubset(tables),
                        f"Missing tables: {EXPECTED_TABLES - tables}")


class TestSeedData(unittest.TestCase):
    def test_roles(self):
        rows = execute_query("SELECT name FROM roles", fetch=True)
        self.assertEqual({r["name"] for r in rows}, {"doctor", "nurse", "admin"})

    def test_patients_and_records_seeded(self):
        patients = execute_query("SELECT COUNT(*) AS n FROM patients", fetch=True)[0]["n"]
        records = execute_query("SELECT COUNT(*) AS n FROM medical_records", fetch=True)[0]["n"]
        self.assertGreaterEqual(patients, 3)
        self.assertGreaterEqual(records, 3)

    def test_permissions_matrix(self):
        # Allowed
        self.assertTrue(allowed("doctor", "prescription", "write"))
        self.assertTrue(allowed("nurse", "vital_signs", "write"))
        self.assertTrue(allowed("admin", "user_accounts", "delete"))
        # Denied (deny by default)
        self.assertFalse(allowed("nurse", "medical_record", "write"))
        self.assertFalse(allowed("admin", "medical_record", "read"))
        self.assertFalse(allowed("doctor", "user_accounts", "read"))


class TestSecurity(unittest.TestCase):
    def test_sql_injection_is_neutralized(self):
        # If the query were built with string concatenation,
        # this input would return every user.
        evil = "' OR '1'='1"
        rows = execute_query("SELECT * FROM users WHERE username = %s", (evil,), fetch=True)
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()