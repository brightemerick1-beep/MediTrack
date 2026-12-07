-- =====================================================================
-- 08_transactions.sql   BEGIN / COMMIT / ROLLBACK demonstrations
-- =====================================================================
\connect meditrack

-- Demo 1: COMMIT. Book a visit, complete an earlier one, and prescribe, all or nothing.
BEGIN;
    SELECT sp_book_appointment(1, 1, (CURRENT_DATE + 14) + TIME '09:00', 'Follow-up review') AS new_appointment;
    SELECT sp_complete_visit(31, 3, 'Loose stools settling', 'Improving, continue ORS', 17.8, 36.9) AS new_record;
    INSERT INTO prescriptions (record_id, medication_id, dosage, frequency, duration_days, quantity)
    VALUES ((SELECT MAX(record_id) FROM medical_records), 8, '1 sachet in 1 L water', 'As needed', 3, 6);
COMMIT;

-- Demo 2: ROLLBACK by choice. Nothing below is kept.
BEGIN;
    UPDATE medications SET unit_price_sll = unit_price_sll * 10;
    SELECT name, unit_price_sll FROM medications ORDER BY medication_id LIMIT 3;   -- looks wrong
ROLLBACK;
SELECT name, unit_price_sll FROM medications ORDER BY medication_id LIMIT 3;       -- unchanged

-- Demo 3: ROLLBACK after an error. The prescription asks for more tablets than are in stock,
-- so the trigger raises an exception and the whole transaction must be abandoned.
BEGIN;
    SELECT stock_qty FROM medications WHERE medication_id = 12;                      -- 40 in stock
    INSERT INTO prescriptions (record_id, medication_id, dosage, frequency, duration_days, quantity)
    VALUES (28, 12, '2 tablets', 'Twice daily', 30, 120);                            -- fails
ROLLBACK;
SELECT stock_qty FROM medications WHERE medication_id = 12;                          -- still 40

-- Demo 4: SAVEPOINT. Keep the first step, undo only the second.
BEGIN;
    CALL sp_restock_medication(12, 200);
    SAVEPOINT before_bad_restock;
    CALL sp_restock_medication(12, -5);   -- invalid quantity: raises an error, undone below
ROLLBACK TO SAVEPOINT before_bad_restock;
COMMIT;
SELECT stock_qty FROM medications WHERE medication_id = 12;                          -- 240
