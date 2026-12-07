@echo off
REM Rebuilds the MediTrack database on Windows, runs the tests and saves outputs in docs\results\
REM Usage:  database\run_all.bat [postgres_user]
REM psql.exe must be on PATH (e.g. C:\Program Files\PostgreSQL\16\bin). Set PGPASSWORD first:
REM   set PGPASSWORD=yourpassword
setlocal
set U=%1
if "%U%"=="" set U=postgres
set HERE=%~dp0
set OUT=%HERE%..\docs\results
if not exist "%OUT%" mkdir "%OUT%"

for %%f in (01_create_database_and_tables 02_sample_data 03_views 04_indexes 05_functions_procedures 06_triggers) do (
  echo ^>^> schema\%%f.sql
  psql -U %U% -v ON_ERROR_STOP=1 -q -f "%HERE%schema\%%f.sql" || goto :error
)

echo ^>^> tests\09_tests.sql
psql -U %U% -f "%HERE%tests\09_tests.sql" > "%OUT%\testing_results.txt"
type "%OUT%\testing_results.txt"
echo ^>^> queries\07_queries.sql
psql -U %U% -f "%HERE%queries\07_queries.sql" > "%OUT%\queries_output.txt" 2>&1
echo ^>^> queries\08_transactions.sql
psql -U %U% -f "%HERE%queries\08_transactions.sql" > "%OUT%\transactions_output.txt" 2>&1
echo Done. Outputs saved in docs\results\
exit /b 0

:error
echo A script failed. Fix the error above and run again.
exit /b 1
