-- =====================================================================
-- 07_queries.sql   SQL operations used by the application and shown in the demo
-- =====================================================================
\connect meditrack

-- ---------- CREATE ----------
INSERT INTO patients (first_name,last_name,date_of_birth,gender,blood_group,phone,address,district_id)
VALUES ('Sheku','Mansaray','1996-02-14','M','O+','+23276555111','15 Circular Road, Freetown',1)
RETURNING patient_id;

-- ---------- READ ----------
-- Q1 all patients with age and district
SELECT p.patient_id, p.first_name, p.last_name, fn_patient_age(p.date_of_birth) AS age, d.name AS district
FROM patients p LEFT JOIN districts d USING (district_id)
ORDER BY p.last_name LIMIT 10;

-- Q2 search by name (GUI search bar)
SELECT * FROM fn_search_patients('mansaray');

-- Q3 a patient's complete history
SELECT visit_date, doctor, diagnosis, medication, dosage, frequency
FROM v_patient_history WHERE patient_id = 7 ORDER BY visit_date;

-- Q4 upcoming schedule
SELECT scheduled_at, patient_name, doctor_name, department, reason FROM v_upcoming_appointments;

-- Q5 patients per district (including districts with none)
SELECT d.name AS district, COUNT(p.patient_id) AS patients
FROM districts d LEFT JOIN patients p USING (district_id)
GROUP BY d.name ORDER BY patients DESC, d.name;

-- Q6 most prescribed medicines
SELECT m.name, SUM(rx.quantity) AS units_prescribed, COUNT(*) AS times_prescribed
FROM prescriptions rx JOIN medications m USING (medication_id)
GROUP BY m.name ORDER BY units_prescribed DESC LIMIT 5;

-- Q7 patients who have never been seen
SELECT p.patient_id, p.first_name, p.last_name
FROM patients p
WHERE NOT EXISTS (SELECT 1 FROM appointments a WHERE a.patient_id = p.patient_id AND a.status='Completed');

-- Q8 appointment outcome rate per doctor
SELECT 'Dr. ' || d.last_name AS doctor,
       COUNT(*) AS total,
       ROUND(100.0 * COUNT(*) FILTER (WHERE a.status='Completed') / COUNT(*), 1) AS completion_pct
FROM appointments a JOIN doctors d USING (doctor_id)
GROUP BY d.last_name ORDER BY completion_pct DESC;

-- Q9 patients over 60 with a hypertension or diabetes diagnosis
SELECT DISTINCT p.first_name, p.last_name, fn_patient_age(p.date_of_birth) AS age, dx.name AS diagnosis
FROM medical_records mr
JOIN appointments a ON a.appointment_id = mr.appointment_id
JOIN patients p     ON p.patient_id = a.patient_id
JOIN diagnoses dx   ON dx.diagnosis_id = mr.diagnosis_id
WHERE dx.icd_code IN ('I10','E11.9') AND fn_patient_age(p.date_of_birth) > 60;

-- Q10 monthly visit counts
SELECT to_char(date_trunc('month', scheduled_at), 'YYYY-MM') AS month, COUNT(*) AS visits
FROM appointments WHERE status='Completed' GROUP BY 1 ORDER BY 1;

-- Q11 children under 5 and their last diagnosis
SELECT DISTINCT ON (p.patient_id) p.first_name, p.last_name, fn_patient_age(p.date_of_birth) AS age,
       dx.name AS last_diagnosis, a.scheduled_at::date AS seen_on
FROM patients p
JOIN appointments a ON a.patient_id = p.patient_id
JOIN medical_records mr ON mr.appointment_id = a.appointment_id
JOIN diagnoses dx ON dx.diagnosis_id = mr.diagnosis_id
WHERE fn_patient_age(p.date_of_birth) < 5
ORDER BY p.patient_id, a.scheduled_at DESC;

-- ---------- UPDATE ----------
UPDATE patients SET phone = '+23276555999', address = '20 Circular Road, Freetown'
WHERE first_name = 'Sheku' AND last_name = 'Mansaray';

-- ---------- DELETE ----------
DELETE FROM patients WHERE first_name = 'Sheku' AND last_name = 'Mansaray';
