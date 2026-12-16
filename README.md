# MagnetQA

A lightweight Python and SQLite project for consolidating, validating, and analyzing superconducting magnet test results across multiple laboratories.

## What It Does

1. **Relational Database Schema (`schema.sql`, `database.py`):**
   - Stores normalized test records across three linked tables: `laboratories`, `magnets`, and `test_runs`.
   - Enforces referential integrity with `PRAGMA foreign_keys = ON` and database-level QA rules via `CHECK` constraints (`temp_k > 0`, `max_current_a >= 0`, `quench_detected IN (0, 1)`, `status IN ('PASS', 'FAIL')`).
   - Uses a `@contextmanager` connection helper so transactions commit, roll back on failure, and close file handles cleanly.

2. **Validated CSV Ingestion (`ingest.py`, `data/sample_tests.csv`):**
   - Reads multi-laboratory CSV test logs (`CERN_SM18`, `Fermilab`, `KEK`).
   - Validates required fields, numeric types, physical bounds, and status codes before inserting rows into SQLite using parameterized queries (`?`) and `INSERT OR IGNORE` deduplication.
   - Logs and skips corrupted rows without stopping the rest of the batch.

3. **Automated QA Tests (`test_qa.py`):**
   - Uses Python's built-in `unittest` module with isolated temporary SQLite databases (`tempfile.TemporaryDirectory`) to verify valid ingestion, rejection of corrupted measurements, and relational deduplication.

4. **SQL Data Analysis (`report.py`, `analysis.ipynb`):**
   - Runs `JOIN`, `LEFT JOIN`, and `GROUP BY` queries to compute per-laboratory pass/fail rates, flag failed or quenched test runs, and summarize peak current history per magnet.

## Project Structure

```text
magnet-qa/
├── schema.sql            # Relational SQLite tables, foreign keys, and CHECK rules
├── database.py           # Connection context manager and schema initialization
├── ingest.py             # CSV QA validation and parameterized SQLite loader
├── test_qa.py            # Automated unit tests (unittest)
├── report.py             # CLI SQL analytics report
├── analysis.ipynb        # Jupyter Notebook with SQL QA summary tables
└── data/
    └── sample_tests.csv  # Sample multi-lab dataset (8 valid rows, 2 invalid rows)
```

## Quick Start

Requires Python 3.10+ (uses only the Python standard library; no external packages required).

```bash
# 1. Load and validate the sample CSV into magnet_qa.db
python ingest.py

# 2. Run SQL QA summary reports
python report.py

# 3. Run automated unit tests
python -m unittest test_qa.py -v
```

### Example Output (`python ingest.py`)

```text
Loaded 8 valid test runs into magnet_qa.db.
Rejected 2 invalid rows:
  - Line 10 rejected: Temperature must be > 0 K (got -1.5)
  - Line 11 rejected: Missing required field: 'serial_code'
```
