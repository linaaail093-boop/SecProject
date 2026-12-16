-- schema.sql : 
CREATE DATABASE IF NOT EXISTS medical_db;
USE medical_db;

-- 1)Roles:
CREATE TABLE roles (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(30) NOT NULL UNIQUE
);

-- 2)Users:
CREATE TABLE users (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    username        VARCHAR(50)  NOT NULL UNIQUE,
    password_hash   VARCHAR(255) NOT NULL,
    role_id         INT          NOT NULL,
    failed_attempts INT          NOT NULL DEFAULT 0,
    locked          TINYINT(1)   NOT NULL DEFAULT 0,
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

-- 3)permissions: 
CREATE TABLE permissions (
    id       INT AUTO_INCREMENT PRIMARY KEY,
    role_id  INT         NOT NULL,
    resource VARCHAR(30) NOT NULL,
    action   VARCHAR(10) NOT NULL,
    UNIQUE (role_id, resource, action),
    CHECK (action IN ('read', 'write', 'delete')),
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE
);

-- 4)patients:
CREATE TABLE patients (
    id      INT AUTO_INCREMENT PRIMARY KEY,
    name    VARCHAR(100) NOT NULL,
    phone   VARCHAR(20),
    address VARCHAR(200)
);

-- 5) medical_records :
CREATE TABLE medical_records (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL UNIQUE,
    diagnosis  TEXT,
    notes      TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
);

-- 6) prescriptions :
CREATE TABLE prescriptions (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT          NOT NULL,
    doctor_id  INT          NULL,
    medication VARCHAR(100) NOT NULL,
    dosage     VARCHAR(100) NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id)  REFERENCES users(id)    ON DELETE SET NULL
);

-- 7) vital_signs:
CREATE TABLE vital_signs (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    patient_id  INT          NOT NULL,
    temperature DECIMAL(4,1),
    pressure    VARCHAR(10),
    heart_rate  INT,
    recorded_by INT          NULL,
    FOREIGN KEY (patient_id)  REFERENCES patients(id) ON DELETE CASCADE,
    FOREIGN KEY (recorded_by) REFERENCES users(id)    ON DELETE SET NULL
);
-- 8)audit_log:
CREATE TABLE audit_log (
    id        INT AUTO_INCREMENT PRIMARY KEY,
    timestamp DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    username  VARCHAR(50),
    role      VARCHAR(30),
    action    VARCHAR(30),
    resource  VARCHAR(30),
    result    VARCHAR(10),
    details   TEXT,
    INDEX idx_audit_user (username),
    INDEX idx_audit_time (timestamp)
);






