-- =====================================================================
-- 06_triggers.sql
-- Sample data is loaded BEFORE these triggers exist, so the starting stock
-- levels in 02_sample_data.sql are the "opening balance" and every new
-- prescription from here on is deducted automatically.
-- =====================================================================
\connect meditrack

-- 1. Audit trail for the tables that hold personal or clinical data -------
CREATE OR REPLACE FUNCTION trg_fn_audit() RETURNS TRIGGER
LANGUAGE plpgsql AS
$$
DECLARE
    v_id INT;
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_id := (to_jsonb(OLD) ->> TG_ARGV[0])::INT;
        INSERT INTO audit_log (table_name, operation, row_id, old_data)
        VALUES (TG_TABLE_NAME, TG_OP, v_id, to_jsonb(OLD));
        RETURN OLD;
    ELSIF TG_OP = 'UPDATE' THEN
        v_id := (to_jsonb(NEW) ->> TG_ARGV[0])::INT;
        INSERT INTO audit_log (table_name, operation, row_id, old_data, new_data)
        VALUES (TG_TABLE_NAME, TG_OP, v_id, to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        v_id := (to_jsonb(NEW) ->> TG_ARGV[0])::INT;
        INSERT INTO audit_log (table_name, operation, row_id, new_data)
        VALUES (TG_TABLE_NAME, TG_OP, v_id, to_jsonb(NEW));
        RETURN NEW;
    END IF;
END;
$$;

CREATE TRIGGER trg_audit_patients
AFTER INSERT OR UPDATE OR DELETE ON patients
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit('patient_id');

CREATE TRIGGER trg_audit_medical_records
AFTER INSERT OR UPDATE OR DELETE ON medical_records
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit('record_id');

CREATE TRIGGER trg_audit_appointments
AFTER INSERT OR UPDATE OR DELETE ON appointments
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit('appointment_id');

-- 2. Deduct stock when a drug is prescribed (and give it back if removed) --
CREATE OR REPLACE FUNCTION trg_fn_rx_stock() RETURNS TRIGGER
LANGUAGE plpgsql AS
$$
DECLARE
    v_stock INT;
    v_name  TEXT;
BEGIN
    IF TG_OP = 'INSERT' THEN
        SELECT stock_qty, name INTO v_stock, v_name
        FROM medications WHERE medication_id = NEW.medication_id FOR UPDATE;

        IF v_stock < NEW.quantity THEN
            RAISE EXCEPTION 'Insufficient stock for %: % in stock, % requested',
                v_name, v_stock, NEW.quantity USING ERRCODE = 'P0001';
        END IF;

        UPDATE medications SET stock_qty = stock_qty - NEW.quantity
        WHERE medication_id = NEW.medication_id;
        RETURN NEW;

    ELSIF TG_OP = 'DELETE' THEN
        UPDATE medications SET stock_qty = stock_qty + OLD.quantity
        WHERE medication_id = OLD.medication_id;
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$;

CREATE TRIGGER trg_rx_stock_ins
BEFORE INSERT ON prescriptions
FOR EACH ROW EXECUTE FUNCTION trg_fn_rx_stock();

CREATE TRIGGER trg_rx_stock_del
AFTER DELETE ON prescriptions
FOR EACH ROW EXECUTE FUNCTION trg_fn_rx_stock();

-- 3. Block bookings in the past and bookings with inactive doctors ----------
CREATE OR REPLACE FUNCTION trg_fn_appt_rules() RETURNS TRIGGER
LANGUAGE plpgsql AS
$$
BEGIN
    IF NEW.status = 'Scheduled' AND NEW.scheduled_at < now() - INTERVAL '1 minute' THEN
        RAISE EXCEPTION 'A Scheduled appointment cannot be in the past (%).', NEW.scheduled_at
            USING ERRCODE = 'P0001';
    END IF;

    IF TG_OP = 'INSERT' AND NOT EXISTS
        (SELECT 1 FROM doctors WHERE doctor_id = NEW.doctor_id AND is_active) THEN
        RAISE EXCEPTION 'Doctor % is not active and cannot take new appointments.', NEW.doctor_id
            USING ERRCODE = 'P0001';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_appt_rules
BEFORE INSERT OR UPDATE OF scheduled_at, status ON appointments
FOR EACH ROW EXECUTE FUNCTION trg_fn_appt_rules();

-- 4. A medical record may only be written for a Completed appointment -------
CREATE OR REPLACE FUNCTION trg_fn_record_requires_completed() RETURNS TRIGGER
LANGUAGE plpgsql AS
$$
DECLARE
    v_status VARCHAR;
BEGIN
    SELECT status INTO v_status FROM appointments WHERE appointment_id = NEW.appointment_id;
    IF v_status IS DISTINCT FROM 'Completed' THEN
        RAISE EXCEPTION 'Medical records can only be added to Completed appointments (appointment % is %).',
            NEW.appointment_id, v_status USING ERRCODE = 'P0001';
    END IF;
    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_record_requires_completed
BEFORE INSERT ON medical_records
FOR EACH ROW EXECUTE FUNCTION trg_fn_record_requires_completed();
