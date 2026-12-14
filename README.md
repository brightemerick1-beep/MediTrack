# MediTrack: Patient Record System

A desktop hospital management system for clinics in Sierra Leone, built with **Python (OOP)**, **PyQt6** and **PostgreSQL**.

| | |
|---|---|
| **Modules** | PROG211 Object-Oriented Programming 1 (group project, 25%) and DCOMP114 Database Systems (final project, 35%) |
| **Domain** | Health: Patient Record System |
| **Institution** | Limkokwing University of Creative Technology, Sierra Leone, Faculty of ICT |
| **Semester** | September 2026 to February 2027 |

![Dashboard](docs/screenshots/dashboard.png)

---

## 1. What it does

A clinic needs to know who its patients are, which doctor sees them and when, what was diagnosed, what was prescribed, and whether the pharmacy still has the drug. MediTrack covers that in seven screens:

| Screen | What you can do | 
|---|---|
| **Dashboard** | Key figures (patients, upcoming visits, active doctors, stock alerts), weekly visits chart, appointments by status, next appointments, stock alerts, top diagnoses, recent activity |
| **Patients** | Search, register, edit, delete, open a profile with full clinical history, book an appointment |
| **Appointments** | Filter (Upcoming / All / Completed / Cancelled / No-Show), book, cancel, **complete a visit** (medical record + optional prescription in one transaction) |
| **Medical records** | Searchable clinical history from completed visits (ICD-10 coded) |
| **Doctors** | Staff directory with workload and attendance rate |
| **Pharmacy** | Full inventory with stock-level bars, restock (stored procedure), add medication |
| **Audit log** | Every insert / update / delete recorded by triggers, with a before/after comparison |

All tables can be **exported to CSV**. Keyboard: `Ctrl+1…7` switch screens, `Ctrl+N` new item, `Ctrl+F` search, `F5` refresh, `Enter` or double-click opens the selected row.

---

## 2. Project structure

```
MediTrack/
├── run.py                          ← start the application:  python run.py
├── requirements.txt                ← PyQt6, psycopg2-binary
├── .env.example                    ← copy to .env and add your PostgreSQL password
│
├── meditrack/                      ← Python package (OOP 1)
│   ├── config.py                   ← reads connection settings from .env / environment
│   ├── models/                     ← domain classes: no SQL, no Qt
│   │   ├── base.py                 ← Entity (ABC), Person (ABC), ContactMixin, ValidationError
│   │   ├── patient.py              ← Patient(ContactMixin, Person)
│   │   ├── doctor.py               ← Doctor(ContactMixin, Person)
│   │   ├── appointment.py          ← Appointment(Entity)
│   │   ├── medication.py           ← Medication(Entity), StockStatus (Enum)
│   │   └── records.py              ← MedicalRecord, AuditEntry, Prescription & VisitOutcome (frozen dataclasses), Lookup (NamedTuple)
│   ├── database/                   ← PostgreSQL access (the only place with SQL)
│   │   ├── connection.py           ← Database: connection pool, BEGIN/COMMIT/ROLLBACK, friendly errors
│   │   └── repositories.py         ← Repository (ABC) + one repository per table group
│   ├── services/
│   │   ├── registry.py             ← Registry: dict-based in-memory store (add/update/remove/search/display)
│   │   └── hospital.py             ← HospitalService: the single object the GUI talks to
│   └── gui/                        ← PyQt6 interface
│       ├── app.py, main_window.py  ← application start-up, sidebar + pages
│       ├── theme.py                ← colours and style sheet
│       ├── widgets/                ← cards, KPI tiles, charts, data table, sidebar, icons
│       ├── dialogs/                ← forms: patient, booking, complete visit, restock, audit diff
│       └── pages/                  ← one class per screen, all inherit BasePage
│
├── database/                       ← PostgreSQL backend (Database Systems)
│   ├── schema/
│   │   ├── 01_create_database_and_tables.sql   tables, keys, constraints (3NF)
│   │   ├── 02_sample_data.sql                  realistic Sierra Leone sample data
│   │   ├── 03_views.sql                        8 views (reports + dashboard)
│   │   ├── 04_indexes.sql                      9 indexes (functional and partial)
│   │   ├── 05_functions_procedures.sql         functions and stored procedures
│   │   └── 06_triggers.sql                     audit, stock, booking and record rules
│   ├── queries/
│   │   ├── 07_queries.sql                      CRUD + analytical queries used in the demo
│   │   └── 08_transactions.sql                 BEGIN / COMMIT / ROLLBACK / SAVEPOINT
│   ├── tests/09_tests.sql                      14 automated PASS/FAIL checks + EXPLAIN plans
│   ├── run_all.bat                             rebuild + test on Windows
│   └── run_all.sh                              rebuild + test on macOS / Linux
│
├── docs/
│   ├── physical_model_erd.png                  physical model (ERD)
│   ├── MediTrack_Database_Report.docx          project report
│   ├── results/                                test, query and transaction outputs
│   └── screenshots/                            GUI and backend screenshots
│
├── scripts/demo_integration.py     ← console demo of every database operation
└── tests/test_models.py            ← 19 unit tests for the OOP layer (no database needed)
```

The layers only depend downwards: **gui → services → database → models**. The GUI never writes SQL and the models never import Qt, so each part can be tested on its own.

---

## 3. Setup

You need **PostgreSQL 14+** and **Python 3.10+**.

### 3.1 Build the database

Windows (Command Prompt, with `C:\Program Files\PostgreSQL\16\bin` on your PATH):

```bat
set PGPASSWORD=your_password
database\run_all.bat postgres
```

macOS / Linux:

```bash
export PGPASSWORD=your_password
bash database/run_all.sh postgres
```

This creates the `meditrack` database, loads the sample data, creates the views, indexes, functions and triggers, runs the 14 tests and writes the results to `docs/results/`.

Prefer to run the scripts by hand (psql or pgAdmin)? Use the order `schema/01 → 06`, then `tests/09`, then `queries/07` and `08` (07 and 08 change data, and 09 expects the fresh sample data). Every script starts with `\connect meditrack`, so run 01 with **psql**, not the pgAdmin query tool.

### 3.2 Run the application

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env            # macOS / Linux: cp .env.example .env
# open .env and set MEDITRACK_PASSWORD (and MEDITRACK_DB if your database has another name)
python run.py
```

If the database cannot be reached, the app explains why and which settings it used instead of crashing.

---

## 4. Example usage (sample input / output)

`python scripts/demo_integration.py` performs, in the console, the same calls the buttons make:

```
1. READ: patients are loaded as Patient objects (polymorphic summary())
   Patient: Abu Bakarr (21 yrs, Male)
   Patient: Fatmata Bangura (8 yrs, Female)

2. Validation happens in the model BEFORE the database is touched
   refused -> Date of birth cannot be in the future.

3. CREATE a patient (INSERT ... RETURNING patient_id)
   new patient: 31 Patient: Alhassan Fornah (33 yrs, Male)

5. Book an appointment (function sp_book_appointment + trigger rules)
   booked: 46 Tue 22 Dec 2026 10:00  Alhassan Fornah with Dr. Mohamed Sesay [Scheduled]

6. Business rule: the same doctor within 30 minutes is refused
   refused -> Doctor 1 already has an appointment within 30 minutes of 2026-12-22 10:10:00

7. Complete the visit + prescribe in ONE transaction (stock trigger deducts)
   medical record #31; Paracetamol stock 2500 -> 2482

8. Rollback: prescribing more than is in stock leaves NOTHING behind
   refused -> Insufficient stock for Cotrimoxazole: 240 in stock, 99999 requested
   appointment is still: Scheduled
```

---

## 5. OOP 1 requirements: where each one is met

| Brief task | Implementation |
|---|---|
| **Task 1: GUI (PyQt6)** | `meditrack/gui/`: forms for adding/updating (`dialogs/`), tables for stored data (`widgets/table.py`), CRUD buttons linked to PostgreSQL on every page |
| **Task 2: Classes & objects** (≥ 4) | `Patient`, `Doctor`, `Appointment`, `Medication`, `MedicalRecord`, `AuditEntry`, plus `Registry`, `HospitalService` and the repositories. **Instance methods** e.g. `Medication.restock()`, `Appointment.can_cancel()`; **class methods** `from_row()`, `Appointment.new()`, `Entity.instance_count()`; **static methods** `Person.is_valid_phone()` |
| **Task 3: Data structures** | `Registry` keeps objects in a **dict** keyed by id with add / update / remove / search / display; pages work with **lists**; **tuples** for fixed values (`Patient.GENDERS`, `Patient.BLOOD_GROUPS`, `Appointment.STATUSES`); immutable `Lookup` **NamedTuple** and **frozen dataclasses** `Prescription`, `VisitOutcome` (extra credit) |
| **Task 4: Encapsulation** | Private attributes (`self.__dob`, `self.__stock_qty`, `self.__id` …) exposed through `@property` getters/setters that validate input (names, phone, e-mail, blood group, stock ≥ 0); `license_no` and `id` are read-only |
| **Task 5: Inheritance** | **Single**: `Appointment(Entity)`, `Medication(Entity)`. **Hierarchical**: `Patient` and `Doctor` both inherit `Person`. **Multiple**: `Patient(ContactMixin, Person)`, `Doctor(ContactMixin, Person)`. `super()` used throughout (e.g. `Doctor.full_name` returns `"Dr. " + super().full_name`) |
| **Task 6: Polymorphism & interfaces** | Abstract base classes `Entity`, `Person`, `Repository` with `@abstractmethod`s (`from_row`, `summary`, `role`, `all`). `summary()` and `role` are overridden in every model; every page overrides `BasePage.refresh()` |
| **Task 7: Database integration** | psycopg2 with a connection pool (`database/connection.py`), parameterised queries only (no SQL injection), all errors shown as readable messages |

---

## 6. Database Systems requirements: where each one is met

| Requirement | Where |
|---|---|
| Entities, keys, relationships, business rules | 14 tables in 3NF: `patients`, `emergency_contacts`, `doctors`, `app_users`, `appointments`, `medical_records`, `prescriptions`, `medications`, lookups (`districts`, `departments`, `specialties`, `diagnoses`, `roles`) and `audit_log`; see `docs/physical_model_erd.png` |
| Data types & constraints | `CHECK` (gender, blood group, dates, e-mail, stock ≥ 0, vitals), `UNIQUE` (doctor slot, patient identity, licence), `NOT NULL`, `ON DELETE RESTRICT / CASCADE` |
| Views | `v_upcoming_appointments`, `v_patient_history`, `v_doctor_workload`, `v_low_stock_medications`, `v_diagnosis_summary`, `v_dashboard_summary`, `v_appointment_status_summary`, `v_medication_inventory` |
| Indexes | functional (`LOWER(last_name)`), partial (`WHERE status = 'Scheduled'`), foreign-key and audit indexes; `EXPLAIN` in `09_tests.sql` proves they are used |
| Functions / procedures | `fn_patient_age`, `fn_doctor_is_free`, `fn_search_patients`, `sp_book_appointment`, `sp_complete_visit`, `sp_cancel_appointment`, `sp_restock_medication` |
| Triggers | audit trail on patients / appointments / medical records; stock deduction and return on prescriptions; no past or inactive-doctor bookings; records only for completed visits |
| Transactions | `08_transactions.sql` (COMMIT, ROLLBACK, rollback after error, SAVEPOINT); in the app, **Complete visit** writes the record and prescription in one transaction |
| Testing | `docs/results/testing_results.txt`: 14 / 14 PASS |
| Front-end integration | every GUI button calls a repository method → view / function / procedure; the dashboard reads the reporting views |

---

## 7. Digital Public Goods (DPG) alignment

| DPG standard | How MediTrack meets it |
|---|---|
| 1. Relevance to the SDGs | **SDG 3, Good Health and Well-being**: patient records, appointment scheduling and essential-medicine stock control for clinics |
| 2. Open licence | MIT licence (`LICENSE`) |
| 3. Clear ownership | Copyright held by the project group (see section 9) |
| 4. Platform independence | Only open-source dependencies: Python, PyQt6 (GPL), PostgreSQL; runs on Windows, macOS and Linux |
| 5. Documentation | This README, code docstrings, the project report and the SQL comments |
| 6. Data extraction in non-proprietary formats | **Export CSV** on every list; SQL views; `pg_dump` for full backups |
| 7. Privacy and applicable laws | Only fictional sample data; credentials kept in `.env` (git-ignored), never in code; every change to personal or clinical data is audit-logged; patients with history cannot be deleted |
| 8. Standards and best practices | ICD-10 diagnosis codes, 3NF schema, parameterised SQL, PEP 8, unit tests, layered architecture |
| 9. Do no harm | Validation in both Python and the database (no past bookings, no double-booking, no prescribing beyond stock), confirmation before destructive actions, readable error messages, keyboard shortcuts and accessible names for screen readers |

---

## 8. Testing

```bash
python -m unittest discover -s tests -v       # 19 OOP unit tests, no database needed
python scripts/demo_integration.py            # end-to-end check against PostgreSQL
database\run_all.bat                          # 14 database rule tests (see docs/results/)
```

---

## 9. Team

| Name | Student ID | Role |
|---|---|---|
| _Member 1_ | _ID_ | Database design & SQL |
| _Member 2_ | _ID_ | OOP models & integration |
| _Member 3_ | _ID_ | PyQt6 interface & documentation |

Lecturer added as a GitHub collaborator: Amandus Benjamin Coker.

## 10. Licence

MIT. See `LICENSE`.
