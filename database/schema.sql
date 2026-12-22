PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Department (
    department_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS Alumni (
    alumni_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    email           TEXT NOT NULL UNIQUE,
    phone           TEXT,
    graduation_year INTEGER NOT NULL CHECK (graduation_year BETWEEN 1950 AND 2100),
    department_id   INTEGER NOT NULL,
    FOREIGN KEY (department_id) REFERENCES Department(department_id)
);

CREATE TABLE IF NOT EXISTS Employment (
    emp_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    alumni_id   INTEGER NOT NULL,
    company     TEXT NOT NULL,
    designation TEXT NOT NULL,
    start_date  TEXT,
    FOREIGN KEY (alumni_id) REFERENCES Alumni(alumni_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Event (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title    TEXT NOT NULL,
    date     TEXT NOT NULL,
    venue    TEXT
);

CREATE TABLE IF NOT EXISTS Event_Attendance (
    event_id  INTEGER NOT NULL,
    alumni_id INTEGER NOT NULL,
    PRIMARY KEY (event_id, alumni_id),
    FOREIGN KEY (event_id)  REFERENCES Event(event_id)   ON DELETE CASCADE,
    FOREIGN KEY (alumni_id) REFERENCES Alumni(alumni_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Donation (
    donation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    alumni_id   INTEGER NOT NULL,
    amount      REAL NOT NULL CHECK (amount > 0),
    date        TEXT NOT NULL,
    FOREIGN KEY (alumni_id) REFERENCES Alumni(alumni_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS Donation_Log (
    log_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER,
    alumni_id   INTEGER,
    amount      REAL,
    logged_at   TEXT DEFAULT CURRENT_TIMESTAMP
);
