-- =====================================================================
-- 05_functions_procedures.sql
-- =====================================================================
\connect meditrack

-- Age in whole years.
CREATE OR REPLACE FUNCTION fn_patient_age(p_dob DATE)
RETURNS INT
LANGUAGE sql IMMUTABLE AS
$$ SELECT EXTRACT(YEAR FROM age(CURRENT_DATE, p_dob))::INT $$;

-- Is the doctor free at that time? (+/- 29 minutes either side counts as a clash)
CREATE OR REPLACE FUNCTION fn_doctor_is_free(p_doctor INT, p_time TIMESTAMP)
RETURNS BOOLEAN
LANGUAGE sql STABLE AS
$$
  SELECT NOT EXISTS (
    SELECT 1 FROM appointments
    WHERE doctor_id = p_doctor
      AND status = 'Scheduled'
      AND scheduled_at > p_time - INTERVAL '30 minutes'
      AND scheduled_at < p_time + INTERVAL '30 minutes'
  )
$$;

-- Full-name search used by the GUI search bar.
CREATE OR REPLACE FUNCTION fn_search_patients(p_term TEXT)
RETURNS TABLE (patient_id INT, full_name TEXT, age INT, phone VARCHAR, district TEXT)
LANGUAGE sql STABLE AS
$$
  SELECT p.patient_id,
         p.first_name || ' ' || p.last_name,
         fn_patient_age(p.date_of_birth),
         p.phone,
         d.name::TEXT
  FROM patients p
  LEFT JOIN districts d ON d.district_id = p.district_id
  WHERE LOWER(p.first_name || ' ' || p.last_name) LIKE '%' || LOWER(p_term) || '%'
  ORDER BY p.last_name, p.first_name
$$;

-- Books an appointment after checking every business rule.
-- Returns the new appointment_id, or raises a readable error.
CREATE OR REPLACE FUNCTION sp_book_appointment(
    p_patient INT, p_doctor INT, p_time TIMESTAMP, p_reason TEXT)
RETURNS INT
LANGUAGE plpgsql AS
$$
DECLARE
    v_new_id INT;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM patients WHERE patient_id = p_patient) THEN
        RAISE EXCEPTION 'Patient % does not exist', p_patient USING ERRCODE = 'P0001';
    END IF;

    IF NOT EXISTS (SELECT 1 FROM doctors WHERE doctor_id = p_doctor AND is_active) THEN
        RAISE EXCEPTION 'Doctor % does not exist or is not active', p_doctor USING ERRCODE = 'P0001';
    END IF;

    IF p_time <= now() THEN
        RAISE EXCEPTION 'Appointments must be booked for a future time' USING ERRCODE = 'P0001';
    END IF;

    IF NOT fn_doctor_is_free(p_doctor, p_time) THEN
        RAISE EXCEPTION 'Doctor % already has an appointment within 30 minutes of %', p_doctor, p_time
            USING ERRCODE = 'P0001';
    END IF;

    INSERT INTO appointments (patient_id, doctor_id, scheduled_at, reason)
    VALUES (p_patient, p_doctor, p_time, p_reason)
    RETURNING appointment_id INTO v_new_id;

    RETURN v_new_id;
END;
$$;

-- Completes a visit in a single transaction: marks the appointment Completed,
-- writes the medical record, and returns the record id. Any failure rolls
-- everything back because a function runs inside the caller's transaction.
CREATE OR REPLACE FUNCTION sp_complete_visit(
    p_appointment INT, p_diagnosis INT, p_symptoms TEXT, p_notes TEXT,
    p_weight NUMERIC DEFAULT NULL, p_temp NUMERIC DEFAULT NULL)
RETURNS INT
LANGUAGE plpgsql AS
$$
DECLARE
    v_status VARCHAR;
    v_record INT;
BEGIN
    SELECT status INTO v_status FROM appointments
    WHERE appointment_id = p_appointment FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Appointment % does not exist', p_appointment USING ERRCODE = 'P0001';
    ELSIF v_status <> 'Scheduled' THEN
        RAISE EXCEPTION 'Appointment % is already %', p_appointment, v_status USING ERRCODE = 'P0001';
    END IF;

    UPDATE appointments SET status = 'Completed' WHERE appointment_id = p_appointment;

    INSERT INTO medical_records (appointment_id, diagnosis_id, symptoms, treatment_notes, weight_kg, temperature_c)
    VALUES (p_appointment, p_diagnosis, p_symptoms, p_notes, p_weight, p_temp)
    RETURNING record_id INTO v_record;

    RETURN v_record;
END;
$$;

-- Cancels a scheduled appointment.
CREATE OR REPLACE PROCEDURE sp_cancel_appointment(p_appointment INT)
LANGUAGE plpgsql AS
$$
BEGIN
    UPDATE appointments SET status = 'Cancelled'
    WHERE appointment_id = p_appointment AND status = 'Scheduled';
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Appointment % is not a scheduled appointment', p_appointment
            USING ERRCODE = 'P0001';
    END IF;
END;
$$;

-- Restock helper (used by the pharmacy screen).
CREATE OR REPLACE PROCEDURE sp_restock_medication(p_med INT, p_qty INT)
LANGUAGE plpgsql AS
$$
BEGIN
    IF p_qty <= 0 THEN
        RAISE EXCEPTION 'Restock quantity must be positive' USING ERRCODE = 'P0001';
    END IF;
    UPDATE medications SET stock_qty = stock_qty + p_qty WHERE medication_id = p_med;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Medication % does not exist', p_med USING ERRCODE = 'P0001';
    END IF;
END;
$$;
