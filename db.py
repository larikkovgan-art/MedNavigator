import os
import sys
import sqlite3
from datetime import datetime, timedelta

if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(os.path.abspath(sys.executable))
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(APP_DIR, "med_nav.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def _ensure_column(cur, table, col, col_def):
    cols = [r[1] for r in cur.execute(f"PRAGMA table_info({table})").fetchall()]
    if col not in cols:
        cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {col_def}")


def get_setting(key, default=None):
    conn = get_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default
    finally:
        conn.close()


def set_setting(key, value):
    conn = get_conn()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            (key, str(value)),
        )
        conn.commit()
    finally:
        conn.close()


def init_db():
    conn = get_conn()
    try:
        cur = conn.cursor()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                notes TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS med_courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                dosage TEXT NOT NULL,
                times_per_day INTEGER DEFAULT 1,
                days_total INTEGER DEFAULT 7,
                days_done INTEGER DEFAULT 0,
                start_date TEXT NOT NULL,
                morning_done INTEGER DEFAULT 0,
                afternoon_done INTEGER DEFAULT 0,
                evening_done INTEGER DEFAULT 0,
                notes TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                metric_type TEXT NOT NULL,
                measured_at TEXT NOT NULL,
                val1 REAL NOT NULL,
                val2 REAL DEFAULT 0,
                val3 REAL DEFAULT 0,
                note TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS symptoms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                recorded_at TEXT NOT NULL,
                temperature REAL DEFAULT 36.6,
                symptom TEXT NOT NULL,
                severity INTEGER DEFAULT 3,
                mood TEXT DEFAULT 'Нормальное',
                sleep_hours REAL DEFAULT 7.5,
                note TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS vaccines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                age_group TEXT NOT NULL,
                interval_years INTEGER DEFAULT 0,
                done INTEGER DEFAULT 0,
                done_date TEXT DEFAULT '',
                next_date TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS checkups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                year INTEGER DEFAULT 2026,
                stage TEXT NOT NULL,
                item_name TEXT NOT NULL,
                periodicity TEXT DEFAULT '1 раз в год',
                done INTEGER DEFAULT 0,
                done_date TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS archive (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                tag TEXT NOT NULL,
                doc_date TEXT NOT NULL,
                file_path TEXT NOT NULL
            )
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                specialty TEXT DEFAULT '',
                phone TEXT DEFAULT '',
                address TEXT DEFAULT '',
                schedule TEXT DEFAULT '',
                notes TEXT DEFAULT ''
            )
        """)

        # Migrations for older DBs
        _ensure_column(cur, "vaccines", "interval_years", "INTEGER DEFAULT 0")
        _ensure_column(cur, "vaccines", "next_date", "TEXT DEFAULT ''")
        _ensure_column(cur, "vaccines", "note", "TEXT DEFAULT ''")
        _ensure_column(cur, "checkups", "year", "INTEGER DEFAULT 2026")
        _ensure_column(cur, "checkups", "periodicity", "TEXT DEFAULT '1 раз в год'")
        _ensure_column(cur, "checkups", "note", "TEXT DEFAULT ''")

        # Always make sure at least one profile exists
        if cur.execute("SELECT COUNT(*) FROM profiles").fetchone()[0] == 0:
            cols = [r[1] for r in cur.execute("PRAGMA table_info(profiles)").fetchall()]
            if "relation" in cols:
                cur.execute("INSERT INTO profiles (name, relation) VALUES (?, ?)", ("Основной профиль", ""))
            else:
                cur.execute("INSERT INTO profiles (name) VALUES (?)", ("Основной профиль",))

        # Clean start: no demo data seeded automatically.
        # User's own data is persisted in med_nav.db next to the script / .exe.
        conn.commit()
    finally:
        conn.close()


def seed_vaccines_for_profile(cur, profile_id, today=None):
    if today is None:
        today = datetime.now().date()
    cur.executemany(
        """INSERT INTO vaccines
           (profile_id, name, age_group, interval_years, done, done_date, next_date, note)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        [
            (profile_id, "АДС-М (дифтерия, столбняк)", "Взрослые (каждые 10 лет)", 10, 1, (today - timedelta(days=400)).strftime("%Y-%m-%d"), (today + timedelta(days=3250)).strftime("%Y-%m-%d"), "Ревакцинация каждые 10 лет"),
            (profile_id, "Гепатит B (ревакцинация)", "Взрослые (по показаниям)", 5, 0, "", (today + timedelta(days=20)).strftime("%Y-%m-%d"), "Проверить титр антител"),
            (profile_id, "Корь (при отсутствии сведений)", "18–35 лет", 10, 0, "", "", "При необходимости двукратно"),
            (profile_id, "Грипп (сезонная)", "Ежегодно (осень)", 1, 1, (today - timedelta(days=50)).strftime("%Y-%m-%d"), (today + timedelta(days=315)).strftime("%Y-%m-%d"), "Осенняя вакцинация"),
            (profile_id, "Клещевой энцефалит", "По региону / выезду", 3, 0, "", "", "Перед выездом на природу"),
        ],
    )


def seed_checkups_for_profile(cur, profile_id, year, with_demo=False):
    today = datetime.now().date()
    items = [
        (profile_id, year, "Этап 1", "Анкетирование и расчёт ИМТ", "1 раз в год", 1 if with_demo else 0, (today - timedelta(days=60)).strftime("%Y-%m-%d") if with_demo else "", "В норме" if with_demo else ""),
        (profile_id, year, "Этап 1", "Флюорография органов грудной клетки", "1 раз в год", 1 if with_demo else 0, (today - timedelta(days=60)).strftime("%Y-%m-%d") if with_demo else "", "Без патологий" if with_demo else ""),
        (profile_id, year, "Этап 1", "Измерение артериального давления", "Регулярно", 1 if with_demo else 0, (today - timedelta(days=1)).strftime("%Y-%m-%d") if with_demo else "", "122/80" if with_demo else ""),
        (profile_id, year, "Этап 1", "Анализ крови (холестерин, глюкоза)", "1 раз в год", 0, "", "Сдать натощак"),
        (profile_id, year, "Этап 1", "Осмотр у стоматолога (профилактический)", "2 раза в год", 0, "", "Плановая проверка"),
        (profile_id, year, "Этап 2", "Приём врача-терапевта по итогам", "По результатам", 0, "", "После сдачи анализов"),
    ]
    cur.executemany(
        """INSERT INTO checkups
           (profile_id, year, stage, item_name, periodicity, done, done_date, note)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
        items,
    )


def clear_all_data():
    """Полностью очищает все пользовательские данные, оставляя один пустой профиль.
    Флаг seeded='1' сохраняется, чтобы после перезапуска демо-данные не возвращались.
    """
    conn = get_conn()
    try:
        cur = conn.cursor()
        for tbl in ["medicines", "med_courses", "metrics", "symptoms", "vaccines", "checkups", "archive", "contacts", "profiles"]:
            try:
                cur.execute(f"DELETE FROM {tbl}")
            except Exception:
                pass
        try:
            cur.execute("DELETE FROM sqlite_sequence")
        except Exception:
            pass
        cols = [r[1] for r in cur.execute("PRAGMA table_info(profiles)").fetchall()]
        if "relation" in cols:
            cur.execute("INSERT INTO profiles (name, relation) VALUES (?, ?)", ("Основной профиль", ""))
        else:
            cur.execute("INSERT INTO profiles (name) VALUES (?)", ("Основной профиль",))
        cur.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        cur.execute(
            "INSERT INTO settings (key, value) VALUES ('seeded', '1') ON CONFLICT(key) DO UPDATE SET value='1'"
        )
        conn.commit()
    finally:
        conn.close()
