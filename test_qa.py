import tempfile
import unittest
from pathlib import Path

from database import BASE_DIR, get_connection
from ingest import load_csv, validate_row


class TestMagnetQA(unittest.TestCase):
    def sample_valid_row(self) -> dict[str, str]:
        return {
            "lab_name": "CERN_SM18",
            "country": "Switzerland",
            "serial_code": "MAG-999",
            "magnet_type": "Dipole",
            "test_date": "2026-12-10",
            "temp_k": "1.9",
            "max_current_a": "11850.0",
            "quench_detected": "0",
            "status": "pass",
        }

    def test_valid_row_passes_validation(self) -> None:
        cleaned = validate_row(self.sample_valid_row())
        self.assertEqual(cleaned["temp_k"], 1.9)
        self.assertEqual(cleaned["quench_detected"], 0)
        self.assertEqual(cleaned["status"], "PASS")

    def test_negative_temperature_is_rejected(self) -> None:
        row = self.sample_valid_row()
        row["temp_k"] = "-1.5"
        with self.assertRaises(ValueError):
            validate_row(row)

    def test_missing_serial_code_is_rejected(self) -> None:
        row = self.sample_valid_row()
        row["serial_code"] = "   "
        with self.assertRaises(ValueError):
            validate_row(row)

    def test_invalid_status_is_rejected(self) -> None:
        row = self.sample_valid_row()
        row["status"] = "MAYBE"
        with self.assertRaises(ValueError):
            validate_row(row)

    def test_load_csv_inserts_valid_and_skips_invalid_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            temp_db = Path(tmp_dir) / "test_magnet_qa.db"
            inserted, errors = load_csv(BASE_DIR / "data" / "sample_tests.csv", temp_db)

            self.assertEqual(inserted, 8)
            self.assertEqual(len(errors), 2)

            with get_connection(temp_db) as conn:
                lab_count = conn.execute("SELECT COUNT(*) FROM laboratories;").fetchone()[0]
                magnet_count = conn.execute("SELECT COUNT(*) FROM magnets;").fetchone()[0]
                run_count = conn.execute("SELECT COUNT(*) FROM test_runs;").fetchone()[0]

            self.assertEqual(lab_count, 3)
            self.assertEqual(magnet_count, 6)
            self.assertEqual(run_count, 8)


if __name__ == "__main__":
    unittest.main()