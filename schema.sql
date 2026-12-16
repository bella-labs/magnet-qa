PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS laboratories(
    lab_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    country TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS magnets(
    magnet_id INTEGER PRIMARY KEY AUTOINCREMENT,
    serial_code TEXT NOT NULL UNIQUE,
    magnet_type TEXT NOT NULL,
    lab_id INTEGER NOT NULL,
    FOREIGN KEY (lab_id) REFERENCES laboratories(lab_id)
);

CREATE TABLE IF NOT EXISTS test_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    magnet_id INTEGER NOT NULL,
    test_date TEXT NOT NULL,
    temp_k REAL NOT NULL CHECK (temp_k > 0),
    max_current_a REAL NOT NULL CHECK (max_current_a >= 0),
    quench_detected INTEGER NOT NULL CHECK (quench_detected IN (0,1)),
    status TEXT NOT NULL CHECK(status IN('PASS', 'FAIL')),
    FOREIGN KEY (magnet_id) REFERENCES magnets(magnet_id)
);