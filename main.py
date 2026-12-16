import getpass
import config
import services_clinical as clin
import services_patients as pat
import services_admin as adm
import auth
from rbac import PermissionDenied


# ---------- Input helpers ----------
def ask_int(label):
    return int(input(f"{label}: "))


def show(data):
    if data is None:
        print("-> Not found / nothing to show.")
    elif isinstance(data, list):
        for row in data:
            print("  ", row)
        if not data:
            print("-> No records.")
    elif isinstance(data, dict):
        print("  ", data)
    else:
        print("-> Done." if data is True else f"-> {data}")


# ---------- Actions ----------
def act_read_record(u):
    show(clin.read_medical_record(u, ask_int("Patient ID")))


def act_update_record(u):
    pid = ask_int("Patient ID")
    show(clin.update_medical_record(u, pid, input("Diagnosis: "), input("Notes: ")))


def act_write_rx(u):
    pid = ask_int("Patient ID")
    show(clin.write_prescription(u, pid, input("Medication: "), input("Dosage: ")))


def act_read_rx(u):
    show(clin.read_prescriptions(u, ask_int("Patient ID")))


def act_add_vitals(u):
    pid = ask_int("Patient ID")
    t = float(input("Temperature: "))
    p = input("Pressure (e.g. 120/80): ")
    hr = ask_int("Heart rate")
    show(pat.add_vital_signs(u, pid, t, p, hr))


def act_read_vitals(u):
    show(pat.read_vital_signs(u, ask_int("Patient ID")))


def act_read_info(u):
    show(pat.read_patient_info(u, ask_int("Patient ID")))


def act_update_info(u):
    pid = ask_int("Patient ID")
    print("(leave empty to keep the old value)")
    show(pat.update_patient_info(u, pid, input("Name: "), input("Phone: "), input("Address: ")))


def act_create_user(u):
    show(
        adm.create_user(
            u,
            input("Username: "),
            getpass.getpass("Password: "),
            input("Role (doctor/nurse/admin): "),
        )
    )


def act_delete_user(u):
    show(adm.delete_user(u, input("Username to delete: ")))


def act_view_log(u):
    entries = adm.view_audit_log(u)
    if not entries:
        print("-> No audit log entries.")
        return
    for e in entries:
        print(
            f"  {e.get('timestamp')} | {e.get('username')} | {e.get('role')} | "
            f"{e.get('action')} | {e.get('resource')} | {e.get('result')}"
        )


ALL_OPTIONS = {
    "read_record":   ("Read medical record", act_read_record),
    "update_record": ("Update medical record", act_update_record),
    "write_rx":      ("Write prescription", act_write_rx),
    "read_rx":       ("Read prescriptions", act_read_rx),
    "add_vitals":    ("Add vital signs", act_add_vitals),
    "read_vitals":   ("Read vital signs", act_read_vitals),
    "read_info":     ("Read patient info", act_read_info),
    "update_info":   ("Update patient info", act_update_info),
    "create_user":   ("Create user", act_create_user),
    "delete_user":   ("Delete user", act_delete_user),
    "view_log":      ("View audit log", act_view_log),
}

MENUS = {
    "doctor": [
        "read_record", "update_record", "write_rx", "read_rx",
        "add_vitals", "read_vitals", "read_info",
    ],
    "nurse":  ["read_record", "read_rx", "add_vitals", "read_vitals", "read_info"],
    "admin":  ["read_info", "update_info", "create_user", "delete_user", "view_log"],
}


# ---------- UI ----------
def login_screen():
    print("\n=== Medical Platform - Login ===")
    username = input("Username: ")
    password = getpass.getpass("Password: ")
    return auth.login(username, password)


def run_menu(user):
    keys = list(ALL_OPTIONS) if config.SHOW_ALL_OPTIONS else MENUS.get(user["role"], [])
    while True:
        print(f"\n--- {user['username']} ({user['role']}) ---")
        for i, k in enumerate(keys, 1):
            print(f"{i}. {ALL_OPTIONS[k][0]}")
        print("0. Logout")
        choice = input("> ").strip()
        if choice == "0":
            print("Logged out.")
            return
        try:
            ALL_OPTIONS[keys[int(choice) - 1]][1](user)
        except PermissionDenied:
            print("*** ACCESS DENIED: you are not allowed to do this. ***")
        except (ValueError, IndexError):
            print("Invalid input.")
        except Exception as e:
            print(f"Error: {e}")


def main():
    failed = 0
    while True:
        user = login_screen()
        if user is None:
            failed += 1
            print("Login failed.")
            if failed >= config.MAX_FAILED_ATTEMPTS:
                print("Too many failed attempts. Exiting.")
                return
            continue
        failed = 0
        run_menu(user)


if __name__ == "__main__":
    main()