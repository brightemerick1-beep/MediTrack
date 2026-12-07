-- =====================================================================
-- MediTrack: Patient Record System
-- 01_create_database_and_tables.sql
-- Run from psql as a superuser:  psql -U postgres -f 01_create_database_and_tables.sql
-- =====================================================================

DROP DATABASE IF EXISTS meditrack;
CREATE DATABASE meditrack
    ENCODING 'UTF8'
    TEMPLATE template0;

\connect meditrack

-- ---------------------------------------------------------------------
-- Lookup tables (kept separate so no text value is repeated: 3NF)
-- ---------------------------------------------------------------------
CREATE TABLE roles (
    role_id     SMALLSERIAL PRIMARY KEY,
    role_name   VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE districts (
    district_id SMALLSERIAL PRIMARY KEY,
    name        VARCHAR(50) NOT NULL UNIQUE,
    region      VARCHAR(30) NOT NULL
);

CREATE TABLE departments (
    department_id SERIAL PRIMARY KEY,
    name          VARCHAR(80) NOT NULL UNIQUE,
    location      VARCHAR(80) NOT NULL
);

CREATE TABLE specialties (
    specialty_id SERIAL PRIMARY KEY,
    name         VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE diagnoses (
    diagnosis_id SERIAL PRIMARY KEY,
    icd_code     VARCHAR(10) NOT NULL UNIQUE,
    name         VARCHAR(120) NOT NULL
);

-- ---------------------------------------------------------------------
-- Core entities
-- ---------------------------------------------------------------------
CREATE TABLE doctors (
    doctor_id     SERIAL PRIMARY KEY,
    first_name    VARCHAR(50) NOT NULL,
    last_name     VARCHAR(50) NOT NULL,
    license_no    VARCHAR(20) NOT NULL UNIQUE,
    specialty_id  INT NOT NULL REFERENCES specialties(specialty_id),
    department_id INT NOT NULL REFERENCES departments(department_id),
    phone         VARCHAR(20) NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    hire_date     DATE NOT NULL DEFAULT CURRENT_DATE,
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_doctor_email CHECK (email LIKE '%_@_%._%'),
    CONSTRAINT chk_doctor_hire  CHECK (hire_date <= CURRENT_DATE)
);

CREATE TABLE patients (
    patient_id   SERIAL PRIMARY KEY,
    first_name   VARCHAR(50) NOT NULL,
    last_name    VARCHAR(50) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender       CHAR(1) NOT NULL,
    blood_group  VARCHAR(3),
    phone        VARCHAR(20),
    email        VARCHAR(100),
    address      VARCHAR(150),
    district_id  SMALLINT REFERENCES districts(district_id),
    registered_on DATE NOT NULL DEFAULT CURRENT_DATE,
    CONSTRAINT chk_patient_gender CHECK (gender IN ('M','F')),
    CONSTRAINT chk_patient_blood  CHECK (blood_group IS NULL OR
        blood_group IN ('A+','A-','B+','B-','AB+','AB-','O+','O-')),
    CONSTRAINT chk_patient_dob    CHECK (date_of_birth <= CURRENT_DATE),
    CONSTRAINT chk_patient_email  CHECK (email IS NULL OR email LIKE '%_@_%._%'),
    CONSTRAINT uq_patient_identity UNIQUE (first_name, last_name, date_of_birth, phone)
);

-- A patient can have several emergency contacts, so they live in their own table.
CREATE TABLE emergency_contacts (
    contact_id   SERIAL PRIMARY KEY,
    patient_id   INT NOT NULL REFERENCES patients(patient_id) ON DELETE CASCADE,
    full_name    VARCHAR(100) NOT NULL,
    relationship VARCHAR(30) NOT NULL,
    phone        VARCHAR(20) NOT NULL
);

CREATE TABLE appointments (
    appointment_id SERIAL PRIMARY KEY,
    patient_id     INT NOT NULL REFERENCES patients(patient_id) ON DELETE RESTRICT,
    doctor_id      INT NOT NULL REFERENCES doctors(doctor_id)   ON DELETE RESTRICT,
    scheduled_at   TIMESTAMP NOT NULL,
    status         VARCHAR(12) NOT NULL DEFAULT 'Scheduled',
    reason         VARCHAR(200) NOT NULL,
    created_at     TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT chk_appt_status CHECK (status IN ('Scheduled','Completed','Cancelled','No-Show')),
    -- a doctor cannot be booked twice for the same slot
    CONSTRAINT uq_doctor_slot UNIQUE (doctor_id, scheduled_at)
);

-- One medical record per completed appointment (1:1 with appointments).
CREATE TABLE medical_records (
    record_id      SERIAL PRIMARY KEY,
    appointment_id INT NOT NULL UNIQUE REFERENCES appointments(appointment_id) ON DELETE CASCADE,
    diagnosis_id   INT NOT NULL REFERENCES diagnoses(diagnosis_id),
    symptoms       TEXT NOT NULL,
    treatment_notes TEXT,
    weight_kg      NUMERIC(5,2),
    temperature_c  NUMERIC(4,1),
    created_at     TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT chk_weight CHECK (weight_kg IS NULL OR weight_kg BETWEEN 0.5 AND 400),
    CONSTRAINT chk_temp   CHECK (temperature_c IS NULL OR temperature_c BETWEEN 30 AND 45)
);

CREATE TABLE medications (
    medication_id SERIAL PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    form          VARCHAR(30) NOT NULL,
    strength      VARCHAR(30) NOT NULL,
    stock_qty     INT NOT NULL DEFAULT 0,
    reorder_level INT NOT NULL DEFAULT 50,
    unit_price_sll NUMERIC(10,2) NOT NULL,
    CONSTRAINT chk_stock  CHECK (stock_qty >= 0),
    CONSTRAINT chk_price  CHECK (unit_price_sll >= 0),
    CONSTRAINT uq_medication UNIQUE (name, form, strength)
);

CREATE TABLE prescriptions (
    prescription_id SERIAL PRIMARY KEY,
    record_id       INT NOT NULL REFERENCES medical_records(record_id) ON DELETE CASCADE,
    medication_id   INT NOT NULL REFERENCES medications(medication_id),
    dosage          VARCHAR(60) NOT NULL,
    frequency       VARCHAR(60) NOT NULL,
    duration_days   SMALLINT NOT NULL,
    quantity        INT NOT NULL,
    prescribed_at   TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT chk_duration CHECK (duration_days BETWEEN 1 AND 365),
    CONSTRAINT chk_quantity CHECK (quantity > 0),
    CONSTRAINT uq_rx_line UNIQUE (record_id, medication_id)
);

-- ---------------------------------------------------------------------
-- Application users (login for the PyQt6 front end)
-- ---------------------------------------------------------------------
CREATE TABLE app_users (
    user_id       SERIAL PRIMARY KEY,
    username      VARCHAR(40) NOT NULL UNIQUE,
    password_hash VARCHAR(100) NOT NULL,
    role_id       SMALLINT NOT NULL REFERENCES roles(role_id),
    doctor_id     INT UNIQUE REFERENCES doctors(doctor_id),
    is_active     BOOLEAN NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMP NOT NULL DEFAULT now()
);

-- ---------------------------------------------------------------------
-- Audit trail (filled by triggers)
-- ---------------------------------------------------------------------
CREATE TABLE audit_log (
    log_id     BIGSERIAL PRIMARY KEY,
    table_name VARCHAR(40) NOT NULL,
    operation  VARCHAR(6)  NOT NULL,
    row_id     INT,
    old_data   JSONB,
    new_data   JSONB,
    changed_by TEXT NOT NULL DEFAULT current_user,
    changed_at TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT chk_audit_op CHECK (operation IN ('INSERT','UPDATE','DELETE'))
);
