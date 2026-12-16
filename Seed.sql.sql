-- Note: run each INSERT statement one by one, separately.
USE medical_db;

-- ========== Roles ==========
INSERT INTO roles (name) VALUES ('doctor'), ('nurse'), ('admin');

-- ========== Permissions matrix ==========
-- A row = allowed. No row = denied (deny by default).

-- doctor
INSERT INTO permissions (role_id, resource, action) VALUES
((SELECT id FROM roles WHERE name='doctor'), 'medical_record', 'read'),
((SELECT id FROM roles WHERE name='doctor'), 'medical_record', 'write'),
((SELECT id FROM roles WHERE name='doctor'), 'prescription',   'read'),
((SELECT id FROM roles WHERE name='doctor'), 'prescription',   'write'),
((SELECT id FROM roles WHERE name='doctor'), 'vital_signs',    'read'),
((SELECT id FROM roles WHERE name='doctor'), 'patient_info',   'read');

-- nurse
INSERT INTO permissions (role_id, resource, action) VALUES
((SELECT id FROM roles WHERE name='nurse'), 'medical_record', 'read'),
((SELECT id FROM roles WHERE name='nurse'), 'prescription',   'read'),
((SELECT id FROM roles WHERE name='nurse'), 'vital_signs',    'read'),
((SELECT id FROM roles WHERE name='nurse'), 'vital_signs',    'write'),
((SELECT id FROM roles WHERE name='nurse'), 'patient_info',   'read');

-- admin (no access to medical data: least privilege)
INSERT INTO permissions (role_id, resource, action) VALUES
((SELECT id FROM roles WHERE name='admin'), 'patient_info',  'read'),
((SELECT id FROM roles WHERE name='admin'), 'patient_info',  'write'),
((SELECT id FROM roles WHERE name='admin'), 'user_accounts', 'read'),
((SELECT id FROM roles WHERE name='admin'), 'user_accounts', 'write'),
((SELECT id FROM roles WHERE name='admin'), 'user_accounts', 'delete'),
((SELECT id FROM roles WHERE name='admin'), 'audit_log',     'read');

-- ========== Fake demo data (fictional names) ==========
INSERT INTO patients (name, phone, address) VALUES
('Karim Benali',    '0550-000-001', '12 Rue des Oliviers, Oran'),
('Amina Haddad',    '0550-000-002', '5 Boulevard de la Paix, Oran'),
('Yassine Mansour', '0550-000-003', '27 Rue de la Gare, Oran'),
('Lina Cherif',     '0550-000-004', '8 Cite Les Palmiers, Oran'),
('Omar Taleb',      '0550-000-005', '3 Rue Larbi Ben Mhidi, Oran'),
('Sofia Meziane',   '0550-000-006', '14 Rue des Jasmins, Oran'),
('Rachid Khelifi',  '0550-000-007', '21 Avenue de l Independance, Oran'),
('Nour Belkacem',   '0550-000-008', '9 Cite El Badr, Oran'),
('Walid Saidi',     '0550-000-009', '33 Rue du Port, Oran'),
('Meriem Aouad',    '0550-000-010', '6 Rue des Orangers, Oran');

INSERT INTO medical_records (patient_id, diagnosis, notes) VALUES
(1,  'Hypertension',     'Follow-up in 2 weeks'),
(2,  'Type 2 Diabetes',  'Diet plan + metformin'),
(3,  'Asthma',           'Inhaler as needed'),
(4,  'Migraine',         'Avoid triggers, keep headache diary'),
(5,  'Seasonal allergy', 'Antihistamine in spring'),
(6,  'Iron deficiency anemia', 'Recheck blood count in 1 month'),
(7,  'Gastritis',        'Avoid spicy food, review in 3 weeks'),
(8,  'Hypothyroidism',   'TSH test every 6 months'),
(9,  'Lower back pain',  'Physiotherapy recommended'),
(10, 'Otitis media',     'Review after antibiotic course');

-- doctor_id and recorded_by are NULL because users are created later 
INSERT INTO prescriptions (patient_id, doctor_id, medication, dosage) VALUES
(1, NULL, 'Amlodipine',      '5 mg once daily'),
(2, NULL, 'Metformin',       '500 mg twice daily'),
(3, NULL, 'Salbutamol',      '2 puffs when needed'),
(6, NULL, 'Ferrous sulfate', '200 mg once daily'),
(7, NULL, 'Omeprazole',      '20 mg once daily'),
(8, NULL, 'Levothyroxine',   '50 mcg once daily');

INSERT INTO vital_signs (patient_id, temperature, pressure, heart_rate, recorded_by) VALUES
(1, 36.8, '145/90', 78, NULL),
(2, 37.1, '125/80', 82, NULL),
(3, 36.6, '118/76', 88, NULL),
(6, 36.7, '110/70', 90, NULL),
(7, 36.9, '120/80', 74, NULL),
(8, 36.5, '115/75', 68, NULL);