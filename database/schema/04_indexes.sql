-- =====================================================================
-- 04_indexes.sql
-- PRIMARY KEY and UNIQUE constraints already create indexes, so these
-- cover the columns the application searches and joins on.
-- =====================================================================
\connect meditrack

-- Search box in the GUI: look patients up by surname (case-insensitive).
CREATE INDEX idx_patients_last_name_lower ON patients (LOWER(last_name), LOWER(first_name));
CREATE INDEX idx_patients_phone            ON patients (phone);

-- Foreign keys are not indexed automatically in PostgreSQL.
CREATE INDEX idx_appointments_patient ON appointments (patient_id, scheduled_at DESC);
CREATE INDEX idx_prescriptions_record ON prescriptions (record_id);
CREATE INDEX idx_prescriptions_med    ON prescriptions (medication_id);
CREATE INDEX idx_contacts_patient     ON emergency_contacts (patient_id);
CREATE INDEX idx_doctors_department   ON doctors (department_id);

-- Partial index: the "upcoming" screen only ever reads Scheduled rows.
CREATE INDEX idx_appointments_scheduled ON appointments (scheduled_at)
    WHERE status = 'Scheduled';

-- Audit browsing
CREATE INDEX idx_audit_table_time ON audit_log (table_name, changed_at DESC);
