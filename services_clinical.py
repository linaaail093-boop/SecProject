from db import execute_query
from rbac import require_permission, PermissionDenied


def _patient_exists(patient_id: int) -> bool:
    """Verify whether a patient exists in the patients table."""
    query = "SELECT id FROM patients WHERE id = %s"
    rows = execute_query(query, (patient_id,), fetch=True)
    return bool(rows)


def _format_row(row, columns: list[str]) -> dict:
    """Convert a database row (tuple or dict) into a dictionary."""
    if isinstance(row, dict):
        return row
    return dict(zip(columns, row))


@require_permission("medical_record", "read")
def read_medical_record(user: dict, patient_id: int) -> dict:
    """Retrieve the medical record for a specific patient."""
    if not _patient_exists(patient_id):
        return {
            "success": False,
            "message": f"Patient with ID {patient_id} does not exist."
        }

    query = """
        SELECT id, patient_id, diagnosis, notes
        FROM medical_records
        WHERE patient_id = %s
    """
    rows = execute_query(query, (patient_id,), fetch=True)

    if not rows:
        return {
            "success": False,
            "message": f"No medical record found for patient ID {patient_id}."
        }

    record = _format_row(rows[0], ["id", "patient_id", "diagnosis", "notes"])
    return {
        "success": True,
        "data": record
    }


@require_permission("medical_record", "write")
def update_medical_record(user: dict, patient_id: int, diagnosis: str, notes: str) -> dict:
    """Update an existing medical record or create one if the patient has none yet."""
    if not _patient_exists(patient_id):
        return {
            "success": False,
            "message": f"Patient with ID {patient_id} does not exist."
        }

    check_query = "SELECT id FROM medical_records WHERE patient_id = %s"
    existing = execute_query(check_query, (patient_id,), fetch=True)

    if existing:
        update_query = """
            UPDATE medical_records
            SET diagnosis = %s, notes = %s
            WHERE patient_id = %s
        """
        execute_query(update_query, (diagnosis, notes, patient_id), fetch=False)
        message = f"Medical record updated successfully for patient ID {patient_id}."
    else:
        insert_query = """
            INSERT INTO medical_records (patient_id, diagnosis, notes)
            VALUES (%s, %s, %s)
        """
        execute_query(insert_query, (patient_id, diagnosis, notes), fetch=False)
        message = f"Medical record created successfully for patient ID {patient_id}."

    return {
        "success": True,
        "message": message
    }


@require_permission("prescription", "write")
def write_prescription(user: dict, patient_id: int, medication: str, dosage: str) -> dict:
    """Create a new prescription linked to the logged-in doctor and patient."""
    if not _patient_exists(patient_id):
        return {
            "success": False,
            "message": f"Patient with ID {patient_id} does not exist."
        }

    query = """
        INSERT INTO prescriptions (patient_id, doctor_id, medication, dosage)
        VALUES (%s, %s, %s, %s)
    """
    execute_query(query, (patient_id, user["id"], medication, dosage), fetch=False)

    return {
        "success": True,
        "message": f"Prescription for '{medication}' ({dosage}) added for patient ID {patient_id}."
    }


@require_permission("prescription", "read")
def read_prescriptions(user: dict, patient_id: int) -> dict:
    """Retrieve all prescriptions associated with a specific patient."""
    if not _patient_exists(patient_id):
        return {
            "success": False,
            "message": f"Patient with ID {patient_id} does not exist."
        }

    query = """
        SELECT id, patient_id, doctor_id, medication, dosage
        FROM prescriptions
        WHERE patient_id = %s
    """
    rows = execute_query(query, (patient_id,), fetch=True)

    if not rows:
        return {
            "success": False,
            "message": f"No prescriptions found for patient ID {patient_id}."
        }

    columns = ["id", "patient_id", "doctor_id", "medication", "dosage"]
    prescriptions = [_format_row(row, columns) for row in rows]

    return {
        "success": True,
        "data": prescriptions
    }