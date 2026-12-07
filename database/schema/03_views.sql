-- =====================================================================
-- 03_views.sql
-- =====================================================================
\connect meditrack

-- Today's and future bookings, ready for the appointments table in the GUI.
CREATE OR REPLACE VIEW v_upcoming_appointments AS
SELECT a.appointment_id,
       a.scheduled_at,
       p.patient_id,
       p.first_name || ' ' || p.last_name  AS patient_name,
       p.phone                              AS patient_phone,
       d.doctor_id,
       'Dr. ' || d.first_name || ' ' || d.last_name AS doctor_name,
       dep.name                             AS department,
       a.reason
FROM appointments a
JOIN patients    p   ON p.patient_id    = a.patient_id
JOIN doctors     d   ON d.doctor_id     = a.doctor_id
JOIN departments dep ON dep.department_id = d.department_id
WHERE a.status = 'Scheduled'
  AND a.scheduled_at >= CURRENT_DATE
ORDER BY a.scheduled_at;

-- Full clinical history of every patient, one row per prescribed drug (or per visit if none).
CREATE OR REPLACE VIEW v_patient_history AS
SELECT p.patient_id,
       p.first_name || ' ' || p.last_name AS patient_name,
       a.scheduled_at::date               AS visit_date,
       'Dr. ' || d.last_name              AS doctor,
       dx.icd_code,
       dx.name                            AS diagnosis,
       mr.symptoms,
       mr.treatment_notes,
       m.name || ' ' || m.strength        AS medication,
       rx.dosage, rx.frequency, rx.duration_days
FROM medical_records mr
JOIN appointments a ON a.appointment_id = mr.appointment_id
JOIN patients     p ON p.patient_id     = a.patient_id
JOIN doctors      d ON d.doctor_id      = a.doctor_id
JOIN diagnoses   dx ON dx.diagnosis_id  = mr.diagnosis_id
LEFT JOIN prescriptions rx ON rx.record_id = mr.record_id
LEFT JOIN medications   m  ON m.medication_id = rx.medication_id;

-- How busy is each doctor?
CREATE OR REPLACE VIEW v_doctor_workload AS
SELECT d.doctor_id,
       'Dr. ' || d.first_name || ' ' || d.last_name AS doctor_name,
       s.name AS specialty,
       COUNT(a.appointment_id) FILTER (WHERE a.status = 'Completed') AS completed_visits,
       COUNT(a.appointment_id) FILTER (WHERE a.status = 'Scheduled') AS upcoming_visits,
       COUNT(a.appointment_id) FILTER (WHERE a.status IN ('Cancelled','No-Show')) AS missed_visits
FROM doctors d
JOIN specialties s ON s.specialty_id = d.specialty_id
LEFT JOIN appointments a ON a.doctor_id = d.doctor_id
GROUP BY d.doctor_id, d.first_name, d.last_name, s.name;

-- Medicines that have dropped to or below their reorder level.
CREATE OR REPLACE VIEW v_low_stock_medications AS
SELECT medication_id, name, form, strength, stock_qty, reorder_level,
       reorder_level - stock_qty AS shortfall
FROM medications
WHERE stock_qty <= reorder_level
ORDER BY shortfall DESC;

-- Diagnosis frequency, useful for the dashboard chart.
CREATE OR REPLACE VIEW v_diagnosis_summary AS
SELECT dx.icd_code, dx.name AS diagnosis, COUNT(*) AS cases
FROM medical_records mr
JOIN diagnoses dx ON dx.diagnosis_id = mr.diagnosis_id
GROUP BY dx.icd_code, dx.name
ORDER BY cases DESC;

-- One-row summary that feeds the KPI cards on the dashboard.
CREATE OR REPLACE VIEW v_dashboard_summary AS
SELECT
    (SELECT COUNT(*) FROM patients)                                         AS total_patients,
    (SELECT COUNT(*) FROM patients
      WHERE registered_on >= CURRENT_DATE - 30)                             AS new_patients_30d,
    (SELECT COUNT(*) FROM doctors WHERE is_active)                          AS active_doctors,
    (SELECT COUNT(*) FROM appointments
      WHERE status = 'Scheduled' AND scheduled_at >= CURRENT_DATE)          AS upcoming_appointments,
    (SELECT COUNT(*) FROM appointments
      WHERE status = 'Scheduled' AND scheduled_at::date = CURRENT_DATE)     AS appointments_today,
    (SELECT COUNT(*) FROM appointments WHERE status = 'Completed')          AS completed_visits,
    (SELECT COUNT(*) FROM medications WHERE stock_qty <= reorder_level)     AS low_stock_items,
    (SELECT COUNT(*) FROM medications)                                      AS total_medications;

-- Appointment counts per status, for the dashboard donut chart.
CREATE OR REPLACE VIEW v_appointment_status_summary AS
SELECT status, COUNT(*) AS total
FROM appointments
GROUP BY status
ORDER BY total DESC;

-- Full pharmacy inventory with a readable stock status.
CREATE OR REPLACE VIEW v_medication_inventory AS
SELECT medication_id, name, form, strength, stock_qty, reorder_level, unit_price_sll,
       CASE WHEN stock_qty = 0              THEN 'Out of stock'
            WHEN stock_qty <= reorder_level THEN 'Low stock'
            ELSE 'In stock' END AS stock_status
FROM medications
ORDER BY name;
