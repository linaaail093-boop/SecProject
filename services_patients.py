from db import execute_query
from rbac import require_permission


def _patient_exists(patient_id: int) -> bool:
    rows = execute_query("SELECT id FROM patients WHERE id = %s", (patient_id,), fetch=True)
    return bool(rows)


@require_permission("vital_signs", "write")
def add_vital_signs(user: dict, patient_id: int, temperature: float, pressure: str, heart_rate: int) -> dict:
    if not _patient_exists(patient_id):
        return {"success": False, "message": f"Patient with ID {patient_id} does not exist."}
    execute_query(
        """
        INSERT INTO vital_signs (patient_id, temperature, pressure, heart_rate, recorded_by)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (patient_id, temperature, pressure, heart_rate, user["id"]),
        fetch=False,
    )
    return {"success": True, "message": f"Vital signs recorded for patient ID {patient_id}."}


@require_permission("vital_signs", "read")
def read_vital_signs(user: dict, patient_id: int) -> dict:
    if not _patient_exists(patient_id):
        return {"success": False, "message": f"Patient with ID {patient_id} does not exist."}
    rows = execute_query(
        """
        SELECT id, patient_id, temperature, pressure, heart_rate, recorded_by
        FROM vital_signs
        WHERE patient_id = %s
        """,
        (patient_id,),
        fetch=True,
    )
    return {"success": True, "data": rows}


@require_permission("patient_info", "read")
def read_patient_info(user: dict, patient_id: int) -> dict:
    rows = execute_query(
        "SELECT id, name, phone, address FROM patients WHERE id = %s",
        (patient_id,),
        fetch=True,
    )
    if not rows:
        return {"success": False, "message": f"Patient with ID {patient_id} does not exist."}
    return {"success": True, "data": rows[0]}


@require_permission("patient_info", "write")
def update_patient_info(user: dict, patient_id: int, name: str, phone: str, address: str) -> dict:
    current = execute_query(
        "SELECT name, phone, address FROM patients WHERE id = %s",
        (patient_id,),
        fetch=True,
    )
    if not current:
        return {"success": False, "message": f"Patient with ID {patient_id} does not exist."}
    row = current[0]
    new_name = name.strip() or row["name"]
    new_phone = phone.strip() or row["phone"]
    new_address = address.strip() or row["address"]
    execute_query(
        "UPDATE patients SET name = %s, phone = %s, address = %s WHERE id = %s",
        (new_name, new_phone, new_address, patient_id),
        fetch=False,
    )
    return {"success": True, "message": f"Patient ID {patient_id} updated."}