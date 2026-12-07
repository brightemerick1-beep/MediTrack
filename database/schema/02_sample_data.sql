-- =====================================================================
-- 02_sample_data.sql   (run inside the meditrack database)
-- Dates are relative to CURRENT_DATE so the data stays valid whenever
-- the script is run (past visits are 'Completed', future ones 'Scheduled').
-- =====================================================================
\connect meditrack

INSERT INTO roles (role_name) VALUES ('Admin'), ('Doctor'), ('Receptionist');

INSERT INTO districts (name, region) VALUES
 ('Western Area Urban','Western'), ('Western Area Rural','Western'),
 ('Bo','Southern'), ('Bonthe','Southern'), ('Moyamba','Southern'), ('Pujehun','Southern'),
 ('Kenema','Eastern'), ('Kono','Eastern'), ('Kailahun','Eastern'),
 ('Bombali','Northern'), ('Port Loko','Northern'), ('Kambia','Northern'),
 ('Koinadugu','North West'), ('Falaba','North West'), ('Karene','North West'), ('Tonkolili','Northern');

INSERT INTO departments (name, location) VALUES
 ('Outpatient (OPD)','Ground Floor, Block A'),
 ('Paediatrics','First Floor, Block B'),
 ('Maternity & Obstetrics','Block C'),
 ('Internal Medicine','First Floor, Block A'),
 ('Surgery','Block D'),
 ('Infectious Diseases','Isolation Wing');

INSERT INTO specialties (name) VALUES
 ('General Practice'), ('Paediatrics'), ('Obstetrics & Gynaecology'),
 ('Internal Medicine'), ('General Surgery'), ('Infectious Diseases');

INSERT INTO diagnoses (icd_code, name) VALUES
 ('B50.9','Plasmodium falciparum malaria, unspecified'),
 ('A01.0','Typhoid fever'),
 ('A09','Infectious gastroenteritis and colitis'),
 ('J18.9','Pneumonia, unspecified'),
 ('J06.9','Acute upper respiratory infection'),
 ('I10','Essential (primary) hypertension'),
 ('E11.9','Type 2 diabetes mellitus without complications'),
 ('D50.9','Iron deficiency anaemia, unspecified'),
 ('N39.0','Urinary tract infection'),
 ('O80','Encounter for full-term uncomplicated delivery'),
 ('Z34.9','Supervision of normal pregnancy'),
 ('B20','HIV disease'),
 ('A15.9','Respiratory tuberculosis, unspecified'),
 ('K29.7','Gastritis, unspecified'),
 ('S61.9','Open wound of wrist and hand');

INSERT INTO doctors (first_name,last_name,license_no,specialty_id,department_id,phone,email,hire_date,is_active) VALUES
 ('Mohamed','Sesay','SLMDC-1042',1,1,'+23276100201','m.sesay@meditrack.sl','2016-03-14',TRUE),
 ('Fatmata','Kamara','SLMDC-1177',2,2,'+23277100302','f.kamara@meditrack.sl','2018-07-02',TRUE),
 ('Isatu','Conteh','SLMDC-1215',3,3,'+23278100403','i.conteh@meditrack.sl','2019-01-21',TRUE),
 ('Abdul','Bangura','SLMDC-0988',4,4,'+23279100504','a.bangura@meditrack.sl','2012-09-10',TRUE),
 ('Joseph','Koroma','SLMDC-1301',5,5,'+23288100605','j.koroma@meditrack.sl','2020-05-18',TRUE),
 ('Aminata','Turay','SLMDC-1356',6,6,'+23230100706','a.turay@meditrack.sl','2021-02-08',TRUE),
 ('Ibrahim','Jalloh','SLMDC-0877',1,1,'+23231100807','i.jalloh@meditrack.sl','2010-11-29',TRUE),
 ('Mariatu','Bah','SLMDC-1420',2,2,'+23233100908','m.bah@meditrack.sl','2022-06-13',FALSE);

INSERT INTO app_users (username, password_hash, role_id, doctor_id) VALUES
 ('admin',   '$2b$12$Kq3X0adminDemoHashOnlyNotARealPasswordXXXXXXXXXXXXXXXXXX', 1, NULL),
 ('reception','$2b$12$Zp9L2receptionDemoHashOnlyNotARealPasswordXXXXXXXXXXXXXX', 3, NULL),
 ('dr.sesay','$2b$12$Mw7R5sesayDemoHashOnlyNotARealPasswordXXXXXXXXXXXXXXXXXX', 2, 1),
 ('dr.kamara','$2b$12$Tn4B8kamaraDemoHashOnlyNotARealPasswordXXXXXXXXXXXXXXXXX', 2, 2),
 ('dr.conteh','$2b$12$Vc1Y6contehDemoHashOnlyNotARealPasswordXXXXXXXXXXXXXXXXX', 2, 3);

INSERT INTO patients (first_name,last_name,date_of_birth,gender,blood_group,phone,email,address,district_id,registered_on) VALUES
 ('Aminata','Sesay','1992-04-11','F','O+','+23276410001','aminata.sesay@mail.sl','12 Wilkinson Road, Freetown',1,CURRENT_DATE-400),
 ('Mohamed','Kargbo','1985-09-23','M','A+','+23277410002',NULL,'4 Fourah Bay Road, Freetown',1,CURRENT_DATE-380),
 ('Fatmata','Bangura','2018-02-05','F','B+','+23278410003',NULL,'Lumley Beach Road, Freetown',1,CURRENT_DATE-300),
 ('Alhaji','Conteh','1958-12-30','M','O-','+23279410004',NULL,'27 Bo-Kenema Highway, Bo',3,CURRENT_DATE-500),
 ('Mariama','Turay','1999-06-17','F','A-','+23288410005','mariama.turay@mail.sl','8 Hill Station Road, Freetown',2,CURRENT_DATE-250),
 ('Ibrahim','Kamara','1978-01-08','M','B-','+23230410006',NULL,'Magburaka Road, Tonkolili',16,CURRENT_DATE-420),
 ('Hawa','Jalloh','2021-10-19','F','O+','+23231410007',NULL,'Kissy Mess Mess, Freetown',1,CURRENT_DATE-200),
 ('Sorie','Koroma','1966-03-02','M','AB+','+23233410008',NULL,'Makeni Town, Bombali',10,CURRENT_DATE-350),
 ('Isatu','Mansaray','1990-08-14','F','O+','+23234410009','isatu.m@mail.sl','Port Loko Town',11,CURRENT_DATE-330),
 ('Abu','Bakarr','2005-11-27','M','A+','+23235410010',NULL,'Kenema City Centre',7,CURRENT_DATE-210),
 ('Zainab','Kanu','1983-05-09','F','B+','+23236410011',NULL,'Waterloo, Western Area Rural',2,CURRENT_DATE-290),
 ('Musa','Barrie','1971-07-21','M','O+','+23237410012',NULL,'Koidu, Kono',8,CURRENT_DATE-460),
 ('Kadiatu','Fofanah','1995-12-01','F','A+','+23238410013','kadiatu.f@mail.sl','Kambia Town',12,CURRENT_DATE-180),
 ('Emmanuel','Thomas','1988-10-10','M','AB-','+23239410014',NULL,'Murray Town, Freetown',1,CURRENT_DATE-270),
 ('Salamatu','Dumbuya','2015-04-04','F','O+','+23240410015',NULL,'Goderich, Freetown',1,CURRENT_DATE-240),
 ('Yusuf','Samura','1949-02-18','M','B+','+23241410016',NULL,'Pujehun Town',6,CURRENT_DATE-520),
 ('Neneh','Cole','1994-09-29','F','A+','+23242410017','neneh.cole@mail.sl','Congo Cross, Freetown',1,CURRENT_DATE-150),
 ('Ahmed','Wurie','2001-01-15','M','O+','+23243410018',NULL,'Hastings, Western Area Rural',2,CURRENT_DATE-120),
 ('Memunatu','Sankoh','1987-06-25','F','B+','+23244410019',NULL,'Mile 91, Tonkolili',16,CURRENT_DATE-310),
 ('Lansana','Dauda','1962-11-11','M','O-','+23245410020',NULL,'Kailahun Town',9,CURRENT_DATE-440),
 ('Rugiatu','Mansaray','1998-03-23','F','A+','+23246410021',NULL,'Bonthe Town',4,CURRENT_DATE-90),
 ('Samuel','Cummings','1980-08-08','M','B+','+23247410022',NULL,'Aberdeen, Freetown',1,CURRENT_DATE-260),
 ('Haja','Barrie','1955-05-05','F','O+','+23248410023',NULL,'Moyamba Junction',5,CURRENT_DATE-480),
 ('Tamba','Lahai','2010-09-09','M','A-','+23249410024',NULL,'Koinadugu Town',13,CURRENT_DATE-110),
 ('Josephine','Davies','1991-12-19','F','AB+','+23250410025','jo.davies@mail.sl','Wilberforce, Freetown',1,CURRENT_DATE-60);

INSERT INTO emergency_contacts (patient_id, full_name, relationship, phone) VALUES
 (1,'Alie Sesay','Husband','+23276999001'),
 (2,'Fanta Kargbo','Wife','+23277999002'),
 (3,'Mariatu Bangura','Mother','+23278999003'),
 (3,'Sahr Bangura','Father','+23278999013'),
 (4,'Mohamed Conteh','Son','+23279999004'),
 (5,'Kadie Turay','Sister','+23288999005'),
 (7,'Aisha Jalloh','Mother','+23231999007'),
 (9,'Brima Mansaray','Brother','+23234999009'),
 (15,'Zainab Dumbuya','Mother','+23240999015'),
 (16,'Ya Samura','Daughter','+23241999016'),
 (24,'Pa Lahai','Father','+23249999024'),
 (25,'Edmund Davies','Husband','+23250999025');

INSERT INTO medications (name,form,strength,stock_qty,reorder_level,unit_price_sll) VALUES
 ('Artemether/Lumefantrine','Tablet','20/120 mg',900,200,12.00),
 ('Paracetamol','Tablet','500 mg',2500,500,1.50),
 ('Amoxicillin','Capsule','500 mg',1200,300,3.00),
 ('Ciprofloxacin','Tablet','500 mg',600,150,4.50),
 ('Amlodipine','Tablet','5 mg',700,150,2.50),
 ('Metformin','Tablet','500 mg',800,200,2.00),
 ('Ferrous sulfate + Folic acid','Tablet','200/0.25 mg',1500,300,1.00),
 ('Oral Rehydration Salts','Sachet','20.5 g',400,100,5.00),
 ('Zinc sulfate','Dispersible tablet','20 mg',500,100,2.50),
 ('Omeprazole','Capsule','20 mg',450,100,3.50),
 ('Ibuprofen','Tablet','400 mg',900,200,2.00),
 ('Cotrimoxazole','Tablet','480 mg',40,100,1.80),
 ('Isoniazid/Rifampicin','Tablet','75/150 mg',300,100,6.00);

-- ---- Appointments: past (Completed / Cancelled / No-Show) ----
INSERT INTO appointments (patient_id,doctor_id,scheduled_at,status,reason) VALUES
 (1,1,(CURRENT_DATE-60) + TIME '09:00','Completed','Fever and headache for three days'),
 (2,4,(CURRENT_DATE-58) + TIME '10:30','Completed','Routine blood pressure review'),
 (3,2,(CURRENT_DATE-55) + TIME '11:00','Completed','Diarrhoea and vomiting'),
 (4,4,(CURRENT_DATE-52) + TIME '09:30','Completed','Frequent urination and fatigue'),
 (5,3,(CURRENT_DATE-50) + TIME '14:00','Completed','First antenatal visit'),
 (6,1,(CURRENT_DATE-47) + TIME '08:30','Completed','Persistent cough'),
 (7,2,(CURRENT_DATE-45) + TIME '10:00','Completed','High fever, convulsions at home'),
 (8,4,(CURRENT_DATE-44) + TIME '11:30','Completed','Dizziness, high BP reading at pharmacy'),
 (9,3,(CURRENT_DATE-42) + TIME '13:00','Completed','Antenatal follow-up'),
 (10,7,(CURRENT_DATE-40) + TIME '09:00','Completed','Fever, body pains'),
 (11,1,(CURRENT_DATE-38) + TIME '15:00','Completed','Burning urination'),
 (12,6,(CURRENT_DATE-36) + TIME '10:00','Completed','Weight loss and night sweats'),
 (13,3,(CURRENT_DATE-35) + TIME '09:30','Completed','Antenatal follow-up'),
 (14,7,(CURRENT_DATE-33) + TIME '14:30','Completed','Epigastric pain after meals'),
 (15,2,(CURRENT_DATE-31) + TIME '09:00','Completed','Cough and fast breathing'),
 (16,4,(CURRENT_DATE-30) + TIME '10:00','Completed','Blood pressure and diabetes check'),
 (17,1,(CURRENT_DATE-28) + TIME '11:00','Completed','Fever and chills'),
 (18,5,(CURRENT_DATE-27) + TIME '08:00','Completed','Deep cut to the hand'),
 (19,1,(CURRENT_DATE-25) + TIME '09:30','Completed','Tiredness and pale eyes'),
 (20,6,(CURRENT_DATE-24) + TIME '13:30','Completed','Follow-up on ARV therapy'),
 (21,3,(CURRENT_DATE-22) + TIME '10:30','Completed','Antenatal visit'),
 (22,7,(CURRENT_DATE-20) + TIME '16:00','Completed','Sore throat, runny nose'),
 (23,4,(CURRENT_DATE-18) + TIME '09:00','Completed','Hypertension follow-up'),
 (24,2,(CURRENT_DATE-16) + TIME '11:30','Completed','Fever and vomiting'),
 (25,3,(CURRENT_DATE-14) + TIME '10:00','Completed','Antenatal visit'),
 (1,1,(CURRENT_DATE-12) + TIME '09:00','Cancelled','Follow-up review'),
 (2,4,(CURRENT_DATE-10) + TIME '10:30','No-Show','Follow-up on blood pressure'),
 (4,4,(CURRENT_DATE-9)  + TIME '09:30','Completed','Diabetes review'),
 (12,6,(CURRENT_DATE-8) + TIME '10:00','Completed','Review of TB treatment'),
 (7,2,(CURRENT_DATE-6)  + TIME '10:00','Completed','Review after fever');

-- ---- Appointments: upcoming ----
INSERT INTO appointments (patient_id,doctor_id,scheduled_at,status,reason) VALUES
 (3,2,(CURRENT_DATE+1) + TIME '09:00','Scheduled','Review after diarrhoea'),
 (5,3,(CURRENT_DATE+2) + TIME '10:00','Scheduled','Antenatal visit'),
 (8,4,(CURRENT_DATE+2) + TIME '11:00','Scheduled','Blood pressure follow-up'),
 (12,6,(CURRENT_DATE+3) + TIME '09:30','Scheduled','TB treatment month three review'),
 (16,4,(CURRENT_DATE+4) + TIME '10:30','Scheduled','Diabetes review'),
 (19,1,(CURRENT_DATE+5) + TIME '08:30','Scheduled','Anaemia review'),
 (24,2,(CURRENT_DATE+6) + TIME '14:00','Scheduled','Follow-up'),
 (25,3,(CURRENT_DATE+7) + TIME '09:00','Scheduled','Antenatal visit'),
 (6,7,(CURRENT_DATE+8) + TIME '15:30','Scheduled','Cough review'),
 (14,1,(CURRENT_DATE+9) + TIME '11:00','Scheduled','Gastritis follow-up');

-- ---- Medical records for the completed visits ----
-- (appointment ids follow insertion order; completed visits get a record)
INSERT INTO medical_records (appointment_id,diagnosis_id,symptoms,treatment_notes,weight_kg,temperature_c)
SELECT a.appointment_id, v.dx, v.sym, v.notes, v.w, v.t
FROM (VALUES
 (1, 1,'Fever, headache, chills, joint pain','RDT positive. Started ACT, advised fluids and rest.',58.0,39.2),
 (2, 6,'No complaints; occasional headache','BP 152/96. Started amlodipine; low-salt diet advised.',84.5,36.7),
 (3, 3,'Watery stools x6, vomiting, mild dehydration','ORS and zinc for 10 days. Return if no improvement in 48h.',17.5,37.8),
 (4, 7,'Polyuria, polydipsia, fatigue','Random glucose 14.2 mmol/L. Metformin started, diet counselling.',79.0,36.5),
 (5,11,'Missed period x4 months, mild nausea','Routine antenatal bloods ordered. Iron and folate started.',62.0,36.6),
 (6, 5,'Dry cough, sore throat for 1 week','Supportive care. No antibiotics indicated.',71.0,37.4),
 (7, 1,'High fever, one convulsion','Severe malaria suspected; treated and observed 24h.',12.0,40.1),
 (8, 6,'Dizziness, occasional headache','BP 168/104. Amlodipine started; recheck in 2 weeks.',88.0,36.8),
 (9,11,'Routine antenatal; no complaints','Fundal height appropriate. Continue supplements.',66.5,36.6),
 (10,1,'Fever, body pains','RDT positive. ACT course given.',64.0,38.9),
 (11,9,'Dysuria, frequency, lower abdominal pain','Urinalysis positive for leucocytes. Ciprofloxacin 5 days.',60.0,37.9),
 (12,13,'Weight loss, productive cough, night sweats','Sputum AFB positive. Started TB regimen under DOTS.',49.0,38.2),
 (13,11,'Routine antenatal; mild back pain','Reassured. Continue iron and folate.',70.0,36.7),
 (14,14,'Epigastric burning after meals','Started omeprazole; avoid NSAIDs and spicy food.',75.0,36.6),
 (15,4,'Cough, fast breathing, chest indrawing','Treated as pneumonia with oral amoxicillin.',19.0,38.7),
 (16,6,'Routine review','BP 148/92. Continue medication, add dietary advice.',82.0,36.6),
 (17,1,'Fever, chills, vomiting','RDT positive. ACT started.',57.0,39.0),
 (18,15,'Deep laceration right palm','Wound cleaned and sutured. Tetanus toxoid given.',72.0,36.8),
 (19,8,'Fatigue, pallor, shortness of breath on exertion','Hb 7.8 g/dL. Iron and folate started.',55.0,36.5),
 (20,12,'Routine ART review; adherent','VL suppressed. Continue regimen.',68.0,36.6),
 (21,11,'Routine antenatal','Normal findings.',58.0,36.6),
 (22,5,'Sore throat, rhinorrhoea','Paracetamol and rest.',80.0,37.6),
 (23,6,'Headache, BP elevated','BP 160/100. Dose adjusted.',64.0,36.7),
 (24,3,'Vomiting, loose stool','ORS and zinc.',28.0,38.0),
 (25,11,'Routine antenatal; swollen ankles','No proteinuria. Elevate legs, review in 2 weeks.',67.0,36.6),
 (28,7,'Follow-up; improving','HbA1c pending. Continue metformin.',78.0,36.5),
 (29,13,'Cough improving, gaining weight','Continue intensive phase.',51.0,36.7),
 (30,1,'Fever resolved; mild fatigue','Recovered well. Discharged from follow-up.',12.5,36.6)
) AS v(appt, dx, sym, notes, w, t)
JOIN appointments a ON a.appointment_id = v.appt
ORDER BY v.appt;

-- ---- Prescriptions (the stock trigger deducts from medications) ----
INSERT INTO prescriptions (record_id,medication_id,dosage,frequency,duration_days,quantity) VALUES
 (1, 1,'4 tablets','Twice daily',3,24),
 (1, 2,'1 g','Every 6 hours when needed',3,12),
 (2, 5,'5 mg','Once daily',30,30),
 (3, 8,'1 sachet in 1 L water','After each loose stool',5,10),
 (3, 9,'20 mg','Once daily',10,10),
 (4, 6,'500 mg','Twice daily',30,60),
 (5, 7,'1 tablet','Once daily',30,30),
 (6, 2,'500 mg','Three times daily',5,15),
 (7, 1,'1 tablet','Twice daily',3,6),
 (8, 5,'5 mg','Once daily',30,30),
 (9, 7,'1 tablet','Once daily',30,30),
 (10,1,'4 tablets','Twice daily',3,24),
 (11,4,'500 mg','Twice daily',5,10),
 (12,13,'3 tablets','Once daily',60,180),
 (14,10,'20 mg','Once daily',14,14),
 (15,3,'250 mg','Three times daily',5,15),
 (16,5,'5 mg','Once daily',30,30),
 (17,1,'4 tablets','Twice daily',3,24),
 (19,7,'1 tablet','Once daily',60,60),
 (22,2,'500 mg','Every 6 hours when needed',3,12),
 (23,5,'10 mg','Once daily',30,60),
 (24,8,'1 sachet in 1 L water','After each loose stool',3,6),
 (26,6,'500 mg','Twice daily',30,60),
 (27,13,'3 tablets','Once daily',60,180);
