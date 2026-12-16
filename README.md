# Medical Platform: Authentication and Role-Based Access Control (RBAC)

Mini-project 11, Security and Privacy course.
A Python command-line prototype of a medical platform with **login**, **role-based access control** and a complete **audit log**, backed by a **MySQL** database.

> All data in this project is fictional. No real patient data must ever be used.

---

## Features

- Login with hashed passwords (bcrypt) and account lock after repeated failures
- Three roles: **doctor**, **nurse**, **administrator**
- Permissions defined per role, resource and operation (stored in MySQL)
- **Deny by default**: anything not explicitly allowed is refused
- Protection enforced in the **service layer**, not only in the menus
- Every access attempt (allowed or denied) and every login attempt is recorded in the audit log
- Parameterized SQL queries (protection against SQL injection)
- Automated tests and a scripted demo

## Technologies

| Component | Choice |
|---|---|
| Language | Python 3.10+ |
| Database | MySQL 8 |
| Libraries | mysql-connector-python, bcrypt, python-dotenv, pytest |
| Editor / tools | VS Code, DbGate, Git, GitHub |
| OS used for development | Windows |

## Project structure

```
SecProject/
├── main.py                 # command-line interface (menus per role)
├── config.py               # settings (reads the .env file)
├── db.py                   # MySQL connection and query helper
├── auth.py                 # login, password hashing, account lock, user management
├── rbac.py                 # permission engine and @require_permission decorator
├── logger.py               # audit log (writing and reading)
├── services_clinical.py    # medical records and prescriptions
├── services_patients.py    # vital signs and patient administrative data
├── services_admin.py       # protected account management and audit log access
├── demo_scenarios.py       # scripted demo (permitted and denied scenarios)
├── schema.sql              # database structure
├── seed.sql                # fictional demo data and permissions
├── permissions_matrix.md   # final matrix with a justification for each permission
├── test_db.py  test_auth.py  test_rbac.py
├── test_clinical.py  test_logger.py  test_patients.py
├── requirements.txt
├── .env.example
└── README.md
```

## Architecture

```
main.py (interface)
   │
   ├── auth.py ──────────────┐
   │                         │
   └── services_*.py ── @require_permission (rbac.py) ── logger.py
              │                         │
              └──────────── db.py ──────┴──► MySQL
```

Every service function receives the current user as its first argument.
The `@require_permission(resource, action)` decorator checks the role, writes the attempt to the audit log, and raises `PermissionDenied` if the operation is not allowed. The database is never reached when access is denied.

## Installation

### 1. Requirements
- Python 3.10 or newer
- MySQL Server 8 running locally
- Git

### 2. Get the code
```bash
git clone https://github.com/linaaail093-boop/SecProject.git
cd SecProject
```

### 3. Virtual environment and libraries (Windows)
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
If PowerShell blocks the activation, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 4. Create the database
In DbGate, MySQL Workbench or the `mysql` command line:
```sql
CREATE DATABASE medical_db;
```
Then run, in this order:
```bash
mysql -u root -p medical_db < schema.sql
mysql -u root -p medical_db < seed.sql
```
(or open the two files in DbGate and execute them).

### 5. Configure the environment
Copy `.env.example` to `.env` and set your MySQL password:
```
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=12345
DB_NAME=medical_db
MAX_FAILED_ATTEMPTS=3
```
The `.env` file is private and is never pushed to GitHub.

## Run

```bash
python main.py
```

### Demo accounts (fictional)

| Role | Username | Password |
|---|---|---|
| Doctor | `dr_ahmed` | `doc123` |
| Nurse | `nurse_sara` | `nurse123` |
| Administrator | `admin_lina` | `admin123` |

> Update this table if the final `auth.py` uses different demo accounts. Passwords are stored as bcrypt hashes in the database.

### Showing that access is really blocked
In `config.py`, set `SHOW_ALL_OPTIONS = True`. Every role then sees every menu option.
Choosing an option that the role is not allowed to use displays `ACCESS DENIED`, and the attempt appears in the audit log. This proves the protection does not depend on the menu.

### Scripted demo
```bash
python demo_scenarios.py
```
Runs the main scenarios (permitted and denied operations, account creation, account lock, audit log) and prints a final summary such as `%%/%% scenarios matched the expected result`.
Set `STEP_BY_STEP = False` in the file to run it without pauses.

## Roles and permissions

| Resource / Operation | Doctor | Nurse | Administrator |
|---|:---:|:---:|:---:|
| Read medical record | Yes | Yes | No |
| Update medical record | Yes | No | No |
| Write prescription | Yes | No | No |
| Read prescriptions | Yes | Yes | No |
| Add vital signs | Yes | Yes | No |
| Read vital signs | Yes | Yes | No |
| Read patient administrative info | Yes | Yes | Yes |
| Update patient administrative info | No | No | Yes |
| Create / delete user accounts | No | No | Yes |
| Read audit log | No | No | Yes |

The justification of each permission (least privilege principle) is in `permissions_matrix.md`.

## Audit log

Each entry contains: timestamp, username, role, action, resource, result (`ALLOWED`, `DENIED`, `FAILED`) and details.
Only the administrator can read it (menu option **View audit log**).

## Tests

```bash
pytest -v
```
Each module has its own test file. Make sure MySQL is running and the database is imported before running them.

## Team

| Member | Task | Files |
|---|---|---|
| Malak | Database | `schema.sql`, `seed.sql`, `db.py` |
| Nouna | Authentication | `auth.py` |
| Ilef | RBAC engine | `rbac.py`, `permissions_matrix.md` |
| Bouthaina | Clinical services | `services_clinical.py` |
| Belkis  | Audit log | `logger.py` |
| Lina (leader) | Patient/admin services, interface, integration | `services_patients.py`, `services_admin.py`, `main.py`, `config.py`, `demo_scenarios.py` |



## Limitations

- Command-line interface only
- Fictional data only; no encryption of the data stored in the database
- No multi-factor authentication and no session timeout
- Roles are fixed (no role hierarchy or fine-grained attribute-based rules)

## Possible improvements

- Multi-factor authentication (OTP)
- Session timeout
- Encrypting sensitive columns
- Tamper-evident audit log (hash chain)
- Graphical or web interface (Tkinter / Flask)