from pathlib import Path
from database import DEFAULT_DB_PATH, get_connection

LAB_SUMMARY_SQL = """
SELECT
    l.name AS lab_name,
    l.country,
    COUNT(t.run_id) AS total_runs,
    SUM(CASE WHEN t.status = 'PASS' THEN 1 ELSE 0 END) AS passed,
    SUM(CASE WHEN t.status = 'FAIL' THEN 1 ELSE 0 END) AS failed,
    ROUND(AVG(t.max_current_a), 1) AS avg_current_a
FROM test_runs t
JOIN magnets m ON t.magnet_id = m.magnet_id
JOIN laboratories l ON m.lab_id = l.lab_id
GROUP BY l.lab_id, l.name, l.country
ORDER BY lab_name;
"""

ANOMALIES_SQL = """
SELECT
    t.test_date,
    l.name AS lab_name,
    m.serial_code,
    m.magnet_type,
    t.temp_k,
    t.max_current_a,
    t.quench_detected,
    t.status
FROM test_runs t
JOIN magnets m ON t.magnet_id = m.magnet_id
JOIN laboratories l ON m.lab_id = l.lab_id
WHERE t.status = 'FAIL' OR t.quench_detected = 1
ORDER BY t.test_date;
"""

MAGNET_HISTORY_SQL = """
SELECT
    m.serial_code,
    m.magnet_type,
    l.name AS lab_name,
    COUNT(t.run_id) AS runs,
    MAX(t.max_current_a) AS peak_current_a,
    SUM(t.quench_detected) AS total_quenches
FROM magnets m
JOIN laboratories l ON m.lab_id = l.lab_id
LEFT JOIN test_runs t ON m.magnet_id = t.magnet_id
GROUP BY m.magnet_id, m.serial_code, m.magnet_type, l.name
ORDER BY peak_current_a DESC;
"""


def run_report(db_path: Path = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        print("=== 1. Laboratory QA Summary ===")
        for row in conn.execute(LAB_SUMMARY_SQL):
            print(dict(row))

        print("\n=== 2. Flagged Failed / Quenched Runs ===")
        for row in conn.execute(ANOMALIES_SQL):
            print(dict(row))

        print("\n=== 3. Magnet Peak Current & Quench History ===")
        for row in conn.execute(MAGNET_HISTORY_SQL):
            print(dict(row))


if __name__ == "__main__":
    run_report()