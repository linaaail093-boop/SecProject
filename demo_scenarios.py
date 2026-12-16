"""Automatic demo: runs the main permitted/denied scenarios for the 3 roles.
Run:  python demo_scenarios.py
"""
import sys
import auth
import services_clinical as clin
import services_patients as pat
import services_admin as adm
from rbac import PermissionDenied
from db import execute_query

ACCOUNTS = {
    "doctor": ("dr_ahmed",   "doc123"),
    "nurse":  ("nurse_sara", "nurse123"),
    "admin":  ("admin_lina", "admin123"),
}
TEMP_USER, TEMP_PASS = "demo_temp", "Temp#1234"
STEP_BY_STEP = True

results = []


def banner(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)
    if STEP_BY_STEP:
        input("(Press Enter to run) ")


def login_as(role):
    username, password = ACCOUNTS[role]
    user = auth.login(username, password)
    if user is None:
        print(f"!! Cannot log in as {username}. Check ACCOUNTS or seed demo users first.")
        sys.exit(1)
    print(f"Logged in: {user['username']} ({user['role']})")
    return user


def attempt(description, func, expect_allowed):
    try:
        output = func()
        allowed = True
    except PermissionDenied:
        output, allowed = None, False

    status = "ALLOWED" if allowed else "DENIED"
    expected = "ALLOWED" if expect_allowed else "DENIED"
    match = (allowed == expect_allowed)
    results.append(match)
    print(f"-> {description}")
    print(f"   Result: {status} | Expected: {expected} | {'OK' if match else 'MISMATCH !!!'}")
    if allowed and output is not None and output is not True:
        print(f"   Data: {output}")


rows = execute_query("SELECT id FROM patients ORDER BY id LIMIT 1", fetch=True)
if not rows:
    print("!! The patients table is empty. Run seed.sql first.")
    sys.exit(1)
PID = rows[0]["id"]
print(f"Demo patient id = {PID}")

banner("1) Doctor writes a prescription (expected: ALLOWED)")
doctor = login_as("doctor")
attempt(
    "Doctor writes a prescription",
    lambda: clin.write_prescription(doctor, PID, "Amoxicillin", "500mg x3/day"),
    expect_allowed=True,
)

banner("2) Nurse tries to write a prescription (expected: DENIED)")
nurse = login_as("nurse")
attempt(
    "Nurse writes a prescription",
    lambda: clin.write_prescription(nurse, PID, "Morphine", "100mg"),
    expect_allowed=False,
)

banner("3) Nurse records vital signs (expected: ALLOWED)")
attempt(
    "Nurse adds vital signs",
    lambda: pat.add_vital_signs(nurse, PID, 37.2, "120/80", 72),
    expect_allowed=True,
)
attempt(
    "Nurse reads vital signs",
    lambda: pat.read_vital_signs(nurse, PID),
    expect_allowed=True,
)

banner("4) Administrator tries to read a medical record (expected: DENIED)")
admin = login_as("admin")
attempt(
    "Admin reads a medical record",
    lambda: clin.read_medical_record(admin, PID),
    expect_allowed=False,
)
attempt(
    "Admin reads vital signs",
    lambda: pat.read_vital_signs(admin, PID),
    expect_allowed=False,
)

banner("5) Administrator manages accounts (expected: ALLOWED) / doctor tries (DENIED)")
adm.delete_user(admin, TEMP_USER)
attempt(
    "Admin creates a user account",
    lambda: adm.create_user(admin, TEMP_USER, TEMP_PASS, "nurse"),
    expect_allowed=True,
)
attempt(
    "Doctor tries to create a user account",
    lambda: adm.create_user(doctor, "hacker", "1234", "admin"),
    expect_allowed=False,
)
attempt(
    "Admin reads patient info",
    lambda: pat.read_patient_info(admin, PID),
    expect_allowed=True,
)

banner("6) Wrong password 3 times, then the account gets locked")
for i in range(1, 4):
    r = auth.login(TEMP_USER, "wrong-password")
    print(f"   Attempt {i} with a wrong password: {'FAILED (as expected)' if r is None else 'unexpected success'}")
r = auth.login(TEMP_USER, TEMP_PASS)
locked = (r is None)
results.append(locked)
print(
    f"-> Login with the CORRECT password after 3 failures: "
    f"{'REFUSED, account is locked' if locked else 'ACCEPTED, account NOT locked'}"
)

banner("7) Audit log: nurse tries to read it (DENIED), admin reads it (ALLOWED)")
attempt("Nurse reads the audit log", lambda: adm.view_audit_log(nurse), expect_allowed=False)

try:
    log = adm.view_audit_log(admin)
    results.append(True)
    print("-> Admin reads the audit log: ALLOWED | OK")
    print("\nLast 15 log entries:")
    for e in log[-15:]:
        print(
            f"   {e.get('timestamp')} | {e.get('username')} | {e.get('role')} | "
            f"{e.get('action')} | {e.get('resource')} | {e.get('result')}"
        )
except PermissionDenied:
    results.append(False)
    print("-> Admin reads the audit log: DENIED | MISMATCH !!!")

adm.delete_user(admin, TEMP_USER)

passed = sum(results)
banner_line = "=" * 70
print(f"\n{banner_line}\nSUMMARY: {passed}/{len(results)} scenarios matched the expected result")
print(banner_line)