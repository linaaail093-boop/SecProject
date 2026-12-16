import pytest
from db import get_connection
from rbac import PermissionDenied
import services_patients as pat

DOCTOR = {"id": 1, "username": "dr_ahmed",   "role": "doctor"}
NURSE  = {"id": 2, "username": "nurse_sara", "role": "nurse"}
ADMIN  = {"id": 3, "username": "admin_lina", "role": "admin"}

NOT_EXISTING = 999999


@pytest.fixture
def pid():
    """ينشئ مريضًا تجريبيًا قبل كل اختبار ويحذفه بعده."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO patients (name, phone, address) VALUES (%s, %s, %s)",
                ("Test Patient", "0550000000", "Setif"))
    conn.commit()
    patient_id = cur.lastrowid
    yield patient_id
    cur.execute("DELETE FROM vital_signs WHERE patient_id = %s", (patient_id,))
    cur.execute("DELETE FROM patients WHERE id = %s", (patient_id,))
    conn.commit()
    conn.close()


# ---------- العمليات المسموحة ----------
def test_nurse_can_add_and_read_vitals(pid):
    assert pat.add_vital_signs(NURSE, pid, 37.5, "120/80", 75) is True
    rows = pat.read_vital_signs(NURSE, pid)
    assert len(rows) == 1
    assert rows[0]["heart_rate"] == 75
    assert rows[0]["recorded_by"] == NURSE["id"]

def test_doctor_can_add_vitals(pid):
    assert pat.add_vital_signs(DOCTOR, pid, 36.8, "110/70", 70) is True

def test_admin_can_read_patient_info(pid):
    info = pat.read_patient_info(ADMIN, pid)
    assert info["name"] == "Test Patient"

def test_nurse_can_read_patient_info(pid):
    assert pat.read_patient_info(NURSE, pid) is not None

def test_admin_can_update_patient_info(pid):
    assert pat.update_patient_info(ADMIN, pid, phone="0661111111") is True
    info = pat.read_patient_info(ADMIN, pid)
    assert info["phone"] == "0661111111"
    assert info["name"] == "Test Patient"      # الحقول الأخرى لم تتغير


# ---------- العمليات المرفوضة ----------
def test_admin_cannot_add_vitals(pid):
    with pytest.raises(PermissionDenied):
        pat.add_vital_signs(ADMIN, pid, 37.0, "120/80", 70)

def test_admin_cannot_read_vitals(pid):
    with pytest.raises(PermissionDenied):
        pat.read_vital_signs(ADMIN, pid)

def test_nurse_cannot_update_patient_info(pid):
    with pytest.raises(PermissionDenied):
        pat.update_patient_info(NURSE, pid, name="Hacked")

def test_doctor_cannot_update_patient_info(pid):
    with pytest.raises(PermissionDenied):
        pat.update_patient_info(DOCTOR, pid, name="Hacked")

def test_denied_update_does_not_change_data(pid):
    with pytest.raises(PermissionDenied):
        pat.update_patient_info(NURSE, pid, name="Hacked")
    assert pat.read_patient_info(ADMIN, pid)["name"] == "Test Patient"

def test_unknown_role_is_denied(pid):
    ghost = {"id": 9, "username": "ghost", "role": "hacker"}
    with pytest.raises(PermissionDenied):
        pat.read_patient_info(ghost, pid)


# ---------- الحالات الخاصة ----------
def test_patient_not_found():
    assert pat.read_patient_info(ADMIN, NOT_EXISTING) is None
    assert pat.add_vital_signs(NURSE, NOT_EXISTING, 37.0, "120/80", 70) is None

def test_update_with_no_fields_returns_none(pid):
    assert pat.update_patient_info(ADMIN, pid) is None


# ---------- الأمان: SQL Injection ----------
def test_sql_injection_is_stored_as_plain_text(pid):
    evil = "x'; DROP TABLE patients; --"
    pat.update_patient_info(ADMIN, pid, name=evil)
    info = pat.read_patient_info(ADMIN, pid)    # الجدول ما زال موجودًا
    assert info["name"] == evil                 # حُفظ كنص عادي ولم يُنفَّذ