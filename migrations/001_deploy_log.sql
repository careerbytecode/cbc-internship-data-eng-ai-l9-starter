-- 001: a table the app keeps about its own deploys (which release, when, by whom). Safe to run once: the runner remembers it.
CREATE TABLE IF NOT EXISTS deploy_log (id INTEGER PRIMARY KEY AUTOINCREMENT, release TEXT NOT NULL, version TEXT NOT NULL, at TEXT NOT NULL, ok INTEGER NOT NULL DEFAULT 1);
