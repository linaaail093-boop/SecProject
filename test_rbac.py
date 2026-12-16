import unittest
from unittest.mock import patch

from rbac import (
    is_allowed,
    require_permission,
    PermissionDenied
)


TEST_PERMISSIONS = {
    ("doctor", "medical_record", "read"),
    ("doctor", "medical_record", "write"),
    ("doctor", "prescription", "read"),
    ("doctor", "prescription", "write"),
    ("doctor", "vital_signs", "read"),
    ("doctor", "vital_signs", "write"),
    ("doctor", "patient_info", "read"),

    ("nurse", "medical_record", "read"),
    ("nurse", "prescription", "read"),
    ("nurse", "vital_signs", "read"),
    ("nurse", "vital_signs", "write"),
    ("nurse", "patient_info", "read"),

    ("admin", "patient_info", "read"),
    ("admin", "patient_info", "write"),
    ("admin", "user_accounts", "write"),
    ("admin", "user_accounts", "delete"),
    ("admin", "audit_log", "read")
}


DOCTOR = {
    "id": 1,
    "username": "doctor1",
    "role": "doctor"
}

NURSE = {
    "id": 2,
    "username": "nurse1",
    "role": "nurse"
}

ADMIN = {
    "id": 3,
    "username": "admin1",
    "role": "admin"
}


@require_permission("medical_record", "write")
def update_record(user):
    return "Record updated"


class TestRBAC(unittest.TestCase):

    def setUp(self):

        permissions_patch = patch(
            "rbac.load_permissions",
            return_value=TEST_PERMISSIONS
        )

        permissions_patch.start()
        self.addCleanup(permissions_patch.stop)

        logger_patch = patch("rbac.log_access")

        self.mock_log = logger_patch.start()
        self.addCleanup(logger_patch.stop)


    def test_doctor_allowed(self):
        self.assertTrue(
            is_allowed(
                "doctor", "medical_record", "write"
            )
        )


    def test_doctor_denied(self):
        self.assertFalse(
            is_allowed(
                "doctor", "user_accounts", "delete"
            )
        )


    def test_doctor_vital_signs(self):
        self.assertTrue(
            is_allowed(
                "doctor", "vital_signs", "write"
            )
        )


    def test_nurse_allowed(self):
        self.assertTrue(
            is_allowed(
                "nurse", "vital_signs", "write"
            )
        )


    def test_nurse_denied(self):
        self.assertFalse(
            is_allowed(
                "nurse", "medical_record", "write"
            )
        )


    def test_admin_allowed(self):
        self.assertTrue(
            is_allowed(
                "admin", "user_accounts", "delete"
            )
        )


    def test_admin_denied(self):
        self.assertFalse(
            is_allowed(
                "admin", "medical_record", "read"
            )
        )


    def test_unknown_role(self):
        self.assertFalse(
            is_allowed(
                "visitor", "medical_record", "read"
            )
        )


    def test_unknown_resource(self):
        self.assertFalse(
            is_allowed(
                "doctor", "unknown_resource", "read"
            )
        )


    def test_unknown_action(self):
        self.assertFalse(
            is_allowed(
                "doctor", "medical_record", "execute"
            )
        )


    def test_decorator_allowed(self):

        result = update_record(DOCTOR)

        self.assertEqual(result, "Record updated")

        self.mock_log.assert_called_once_with(
            "doctor1",
            "doctor",
            "write",
            "medical_record",
            "allowed",
            "Permission granted"
        )


    def test_decorator_denied(self):

        with self.assertRaises(PermissionDenied):
            update_record(NURSE)

        self.mock_log.assert_called_once_with(
            "nurse1",
            "nurse",
            "write",
            "medical_record",
            "denied",
            "Insufficient permissions"
        )


    def test_unauthenticated_user(self):

        with self.assertRaises(PermissionDenied):
            update_record(None)

        self.mock_log.assert_called_once_with(
            "anonymous",
            "unknown",
            "write",
            "medical_record",
            "denied",
            "Unauthenticated user"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
