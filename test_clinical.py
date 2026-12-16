import unittest
from rbac import PermissionDenied
from services_clinical import (
    read_medical_record,
    update_medical_record,
    write_prescription,
    read_prescriptions,
)


class TestClinicalServices(unittest.TestCase):
    def setUp(self):
        self.doctor = {"id": 10, "username": "dr_karim", "role": "doctor"}
        self.nurse = {"id": 20, "username": "nurse_amina", "role": "nurse"}
        self.admin = {"id": 30, "username": "admin_rami", "role": "admin"}

    # 1. Doctor Tests (Should succeed on all operations)
    def test_doctor_can_read_medical_record(self):
        result = read_medical_record(self.doctor, patient_id=1)
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["patient_id"], 1)

    def test_doctor_can_update_medical_record(self):
        result = update_medical_record(
            self.doctor,
            patient_id=1,
            diagnosis="Acute Bronchitis",
            notes="Prescribed antibiotics and follow-up in 5 days."
        )
        self.assertTrue(result["success"])

    def test_doctor_can_write_and_read_prescription(self):
        write_res = write_prescription(
            self.doctor,
            patient_id=1,
            medication="Amoxicillin 500mg",
            dosage="1 capsule twice daily"
        )
        self.assertTrue(write_res["success"])

        read_res = read_prescriptions(self.doctor, patient_id=1)
        self.assertTrue(read_res["success"])
        self.assertGreaterEqual(len(read_res["data"]), 1)

    # 2. Nurse Tests (Allowed to read, denied on write)
    def test_nurse_can_read_medical_record_and_prescriptions(self):
        rec_res = read_medical_record(self.nurse, patient_id=1)
        self.assertTrue(rec_res["success"])

        presc_res = read_prescriptions(self.nurse, patient_id=1)
        self.assertTrue(presc_res["success"])

    def test_nurse_denied_updating_medical_record(self):
        with self.assertRaises(PermissionDenied):
            update_medical_record(
                self.nurse,
                patient_id=1,
                diagnosis="Unauthorized Edit",
                notes="Should fail"
            )

    def test_nurse_denied_writing_prescription(self):
        with self.assertRaises(PermissionDenied):
            write_prescription(
                self.nurse,
                patient_id=1,
                medication="Ibuprofen",
                dosage="400mg"
            )

    # 3. Admin Tests (Denied on clinical reads and writes)
    def test_admin_denied_reading_medical_record(self):
        with self.assertRaises(PermissionDenied):
            read_medical_record(self.admin, patient_id=1)

    def test_admin_denied_reading_prescriptions(self):
        with self.assertRaises(PermissionDenied):
            read_prescriptions(self.admin, patient_id=1)

    # 4. Non-existent Patient Test
    def test_non_existent_patient_returns_clear_message(self):
        result = read_medical_record(self.doctor, patient_id=999)
        self.assertFalse(result["success"])
        self.assertIn("does not exist", result["message"])


if __name__ == "__main__":
    unittest.main(verbosity=2)