import csv
from pathlib import Path
from database import BASE_DIR, DEFAULT_DB_PATH, get_connection, init_db


def validate_row(row: dict[str, str]) -> dict:
    """Validate one raw CSV row and convert fields to clean Python types."""
    required_text = ["lab_name", "country", "serial_code", "magnet_type", "test_date"]
    cleaned = {}
    for field in required_text:
        value = (row.get(field) or "").strip()
        if not value:
            raise ValueError(f"Missing required field: '{field}'")
        cleaned[field] = value

    try:
        temp_k = float(row["temp_k"])
        max_current_a = float(row["max_current_a"])
        quench_detected = int(row["quench_detected"])
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value: {exc}") from exc

    if temp_k <= 0:
        raise ValueError(f"Temperature must be > 0 K (got {temp_k})")
    if max_current_a < 0:
        raise ValueError(f"Current cannot be negative (got {max_current_a})")
    if quench_detected not in (0, 1):
        raise ValueError(f"quench_detected must be 0 or 1 (got {quench_detected})")

    status = (row.get("status") or "").strip().upper()
    if status not in ("PASS", "FAIL"):
        raise ValueError(f"Status must be PASS or FAIL (got '{status}')")

    cleaned["temp_k"] = temp_k
    cleaned["max_current_a"] = max_current_a
    cleaned["quench_detected"] = quench_detected
    cleaned["status"] = status
    return cleaned


def load_csv(csv_path: Path, db_path: Path = DEFAULT_DB_PATH) -> tuple[int, list[str]]:
    """Read a lab CSV file, validate each row, and insert valid rows into SQLite."""
    init_db(db_path)
    inserted = 0
    errors: list[str] = []

    with csv_path.open(mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        with get_connection(db_path) as conn:
            for line_num, raw_row in enumerate(reader, start=2):
                try:
                    data = validate_row(raw_row)
                except ValueError as err:
                    errors.append(f"Line {line_num} rejected: {err}")
                    continue

                conn.execute(
                    "INSERT OR IGNORE INTO laboratories (name, country) VALUES (?, ?);",
                    (data["lab_name"], data["country"]),
                )
                lab_id = conn.execute(
                    "SELECT lab_id FROM laboratories WHERE name = ?;",
                    (data["lab_name"],),
                ).fetchone()["lab_id"]

                conn.execute(
                    "INSERT OR IGNORE INTO magnets (serial_code, magnet_type, lab_id) "
                    "VALUES (?, ?, ?);",
                    (data["serial_code"], data["magnet_type"], lab_id),
                )
                magnet_id = conn.execute(
                    "SELECT magnet_id FROM magnets WHERE serial_code = ?;",
                    (data["serial_code"],),
                ).fetchone()["magnet_id"]

                conn.execute(
                    "INSERT INTO test_runs "
                    "(magnet_id, test_date, temp_k, max_current_a, quench_detected, status) "
                    "VALUES (?, ?, ?, ?, ?, ?);",
                    (
                        magnet_id,
                        data["test_date"],
                        data["temp_k"],
                        data["max_current_a"],
                        data["quench_detected"],
                        data["status"],
                    ),
                )
                inserted += 1

    return inserted, errors


if __name__ == "__main__":
    sample_file = BASE_DIR / "data" / "sample_tests.csv"
    count, rejected = load_csv(sample_file)
    print(f"Loaded {count} valid test runs into {DEFAULT_DB_PATH.name}.")
    if rejected:
        print(f"Rejected {len(rejected)} invalid rows:")
        for msg in rejected:
            print("  -", msg)