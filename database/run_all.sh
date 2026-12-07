#!/usr/bin/env bash
# Rebuilds the MediTrack database from scratch, runs the tests and saves the
# outputs in docs/results/.
#
#   Usage:  bash database/run_all.sh [postgres_user]      (default: postgres)
#
# Set PGPASSWORD (and PGHOST / PGPORT if needed) before running, e.g.
#   export PGPASSWORD=yourpassword
set -e
U=${1:-postgres}
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$HERE/../docs/results"
mkdir -p "$OUT"

for f in 01_create_database_and_tables 02_sample_data 03_views 04_indexes \
         05_functions_procedures 06_triggers; do
  echo ">> schema/$f.sql"
  psql -U "$U" -v ON_ERROR_STOP=1 -q -f "$HERE/schema/$f.sql"
done

echo ">> tests/09_tests.sql"
psql -U "$U" -f "$HERE/tests/09_tests.sql" | tee "$OUT/testing_results.txt"
echo ">> queries/07_queries.sql"
psql -U "$U" -f "$HERE/queries/07_queries.sql" > "$OUT/queries_output.txt" 2>&1
echo ">> queries/08_transactions.sql"
psql -U "$U" -f "$HERE/queries/08_transactions.sql" > "$OUT/transactions_output.txt" 2>&1
echo "Done. Outputs saved in docs/results/"
