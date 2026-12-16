# RBAC Permissions Matrix

## 1. Roles and permissions

| Resource       | Doctor      | Nurse       | Admin         |
|----------------|-------------|-------------|---------------|
| medical_record | read, write | read        | Denied        |
| prescription   | read, write | read        | Denied        |
| vital_signs    | read,write  | read, write | Denied        |
| patient_info   | read        | read        | read, write   |
| user_accounts  | Denied      | Denied      | write, delete |
| audit_log      | Denied      | Denied      | read          |

## 2. Justification

### Doctor

- Medical records: read and update diagnoses and notes.
- Prescriptions: read and create prescriptions.
- Vital signs: monitor patient health.
- Patient information: identify patients.

### Nurse

- Medical records: read clinical information.
- Prescriptions: consult prescribed treatments.
- Vital signs: read and record patient measurements.
- Patient information: identify patients.
- Cannot modify diagnoses or prescriptions.

### Administrator

- Patient information: read and update administrative data.
- User accounts: create and delete accounts.
- Audit log: monitor access attempts.
- Cannot access confidential clinical resources.

## 3. Security principles

- Default deny: permissions not explicitly granted are denied.
- Least privilege: each role receives only necessary permissions.
- Role-based authorization.
- Logging of allowed and denied access attempts.
- Authentication required before accessing protected services.
