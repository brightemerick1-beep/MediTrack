-- =====================================================================
-- 09_tests.sql   Automated checks. Every test prints PASS or FAIL.
-- Run AFTER scripts 01-06 on a fresh database (before 07/08 change data).
-- =====================================================================
\connect meditrack
\pset format aligned
\echo '--- 1. Structure ---'
SELECT 'tables' AS object, COUNT(*) AS total FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'
UNION ALL SELECT 'views',    COUNT(*) FROM information_schema.views WHERE table_schema='public'
UNION ALL SELECT 'indexes',  COUNT(*) FROM pg_indexes WHERE schemaname='public'
UNION ALL SELECT 'triggers', COUNT(DISTINCT tgname) FROM pg_trigger WHERE NOT tgisinternal
UNION ALL SELECT 'foreign keys', COUNT(*) FROM information_schema.table_constraints WHERE constraint_type='FOREIGN KEY' AND table_schema='public';

\echo '--- 2. Row counts ---'
SELECT 'patients' AS tbl, COUNT(*) FROM patients UNION ALL SELECT 'doctors', COUNT(*) FROM doctors
UNION ALL SELECT 'appointments', COUNT(*) FROM appointments UNION ALL SELECT 'medical_records', COUNT(*) FROM medical_records
UNION ALL SELECT 'prescriptions', COUNT(*) FROM prescriptions UNION ALL SELECT 'medications', COUNT(*) FROM medications;

\echo '--- 3. Constraint and rule tests ---'
\o /dev/null
CREATE TEMP TABLE test_results (id SERIAL, test TEXT, outcome TEXT);

CREATE OR REPLACE FUNCTION pg_temp.expect_error(p_name TEXT, p_sql TEXT) RETURNS VOID LANGUAGE plpgsql AS $$
BEGIN
    EXECUTE p_sql;
    INSERT INTO test_results (test, outcome) VALUES (p_name, 'FAIL (no error raised)');
EXCEPTION WHEN OTHERS THEN
    INSERT INTO test_results (test, outcome) VALUES (p_name, 'PASS -> ' || SQLERRM);
END $$;

SELECT pg_temp.expect_error('Invalid gender rejected',
  $$INSERT INTO patients (first_name,last_name,date_of_birth,gender,phone) VALUES ('T','T','2000-01-01','X','1')$$);
SELECT pg_temp.expect_error('Future birth date rejected',
  $$INSERT INTO patients (first_name,last_name,date_of_birth,gender,phone) VALUES ('T','T',CURRENT_DATE+5,'M','2')$$);
SELECT pg_temp.expect_error('Bad blood group rejected',
  $$INSERT INTO patients (first_name,last_name,date_of_birth,gender,blood_group,phone) VALUES ('T','T','2000-01-01','M','Z+','3')$$);
SELECT pg_temp.expect_error('Duplicate patient rejected',
  $$INSERT INTO patients (first_name,last_name,date_of_birth,gender,phone) VALUES ('Aminata','Sesay','1992-04-11','F','+23276410001')$$);
SELECT pg_temp.expect_error('Foreign key: unknown patient rejected',
  $$INSERT INTO appointments (patient_id,doctor_id,scheduled_at,reason) VALUES (999,1,now()+interval '3 day','x')$$);
SELECT pg_temp.expect_error('Double-booked doctor slot rejected',
  $$INSERT INTO appointments (patient_id,doctor_id,scheduled_at,reason)
    SELECT 2, doctor_id, scheduled_at, 'clash' FROM appointments WHERE status='Scheduled' LIMIT 1$$);
SELECT pg_temp.expect_error('Scheduled appointment in the past rejected (trigger)',
  $$INSERT INTO appointments (patient_id,doctor_id,scheduled_at,reason) VALUES (1,1,now()-interval '2 day','x')$$);
SELECT pg_temp.expect_error('Inactive doctor cannot take bookings (trigger)',
  $$INSERT INTO appointments (patient_id,doctor_id,scheduled_at,reason) VALUES (1,8,now()+interval '20 day','x')$$);
SELECT pg_temp.expect_error('Record on a Scheduled appointment rejected (trigger)',
  $$INSERT INTO medical_records (appointment_id,diagnosis_id,symptoms) VALUES (32,1,'x')$$);
SELECT pg_temp.expect_error('Prescription beyond stock rejected (trigger)',
  $$INSERT INTO prescriptions (record_id,medication_id,dosage,frequency,duration_days,quantity) VALUES (1,12,'1','daily',5,500)$$);
SELECT pg_temp.expect_error('Negative stock rejected',
  $$UPDATE medications SET stock_qty = -1 WHERE medication_id = 1$$);
SELECT pg_temp.expect_error('Booking function: past time rejected',
  $$SELECT sp_book_appointment(1,1,(now()-interval '1 day')::timestamp,'x')$$);
SELECT pg_temp.expect_error('Booking function: clash within 30 minutes rejected',
  $$SELECT sp_book_appointment(1, d, s + interval '10 minutes', 'x') FROM (SELECT doctor_id d, scheduled_at s FROM appointments WHERE status='Scheduled' LIMIT 1) q$$);
SELECT pg_temp.expect_error('Cannot delete a patient who has appointments (RESTRICT)',
  $$DELETE FROM patients WHERE patient_id = 1$$);

\o
SELECT id, test, outcome FROM test_results ORDER BY id;
SELECT COUNT(*) FILTER (WHERE outcome LIKE 'PASS%') AS passed, COUNT(*) FILTER (WHERE outcome LIKE 'FAIL%') AS failed FROM test_results;

\echo '--- 4. Trigger behaviour: stock deduction, restore and audit ---'
BEGIN;
SELECT stock_qty AS stock_before FROM medications WHERE medication_id = 2;
INSERT INTO prescriptions (record_id,medication_id,dosage,frequency,duration_days,quantity) VALUES (5,2,'500 mg','Twice daily',5,10);
SELECT stock_qty AS stock_after_prescribing FROM medications WHERE medication_id = 2;
DELETE FROM prescriptions WHERE record_id = 5 AND medication_id = 2;
SELECT stock_qty AS stock_after_removing FROM medications WHERE medication_id = 2;
ROLLBACK;

BEGIN;
UPDATE patients SET phone = '+23276000000' WHERE patient_id = 2;
SELECT table_name, operation, row_id, old_data->>'phone' AS old_phone, new_data->>'phone' AS new_phone FROM audit_log ORDER BY log_id DESC LIMIT 1;
ROLLBACK;

\echo '--- 5. Functions ---'
SELECT fn_patient_age('2000-01-01') AS age_of_someone_born_2000;
SELECT * FROM fn_search_patients('kamara');
SELECT * FROM v_low_stock_medications;
SELECT * FROM v_doctor_workload ORDER BY doctor_id;

\echo '--- 6. Index usage (EXPLAIN) ---'
SET enable_seqscan = off;
EXPLAIN (COSTS OFF) SELECT * FROM patients WHERE LOWER(last_name) = 'kamara';
EXPLAIN (COSTS OFF) SELECT * FROM appointments WHERE status = 'Scheduled' AND scheduled_at > now();
RESET enable_seqscan;
