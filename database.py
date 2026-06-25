import sqlite3
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from config import DB_PATH

TZ = ZoneInfo("Asia/Shanghai")


def get_conn():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def now_info():
    now = datetime.now(TZ)
    return now.strftime("%Y-%m-%d %H:%M:%S"), now.strftime("%Y-%m-%d")


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            type TEXT NOT NULL,
            person TEXT NOT NULL,
            amount REAL NOT NULL,
            operator_id INTEGER,
            operator_name TEXT,
            time TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            username TEXT,
            name TEXT,
            added_by INTEGER,
            added_time TEXT NOT NULL,
            UNIQUE(chat_id, user_id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id TEXT NOT NULL,
            action TEXT NOT NULL,
            detail TEXT,
            operator_id INTEGER,
            operator_name TEXT,
            time TEXT NOT NULL,
            date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def add_log(chat_id, action, detail, operator_id, operator_name):
    time, date = now_info()

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO logs (chat_id, action, detail, operator_id, operator_name, time, date)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (str(chat_id), action, detail, operator_id, operator_name, time, date),
    )
    conn.commit()
    conn.close()


def add_record(chat_id, record_type, person, amount, operator_id, operator_name):
    time, date = now_info()

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        INSERT INTO records (chat_id, type, person, amount, operator_id, operator_name, time, date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (str(chat_id), record_type, person, amount, operator_id, operator_name, time, date),
    )
    conn.commit()
    conn.close()

    add_log(chat_id, "新增记录", f"{record_type}｜{person}｜{amount}", operator_id, operator_name)


def get_today_records(chat_id):
    _, date = now_info()

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        SELECT id, type, person, amount, operator_id, operator_name, time
        FROM records
        WHERE chat_id=? AND date=?
        ORDER BY id ASC
        """,
        (str(chat_id), date),
    )
    rows = c.fetchall()
    conn.close()

    return date, rows


def delete_record(chat_id, record_id, operator_id, operator_name):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "SELECT id, type, person, amount FROM records WHERE chat_id=? AND id=?",
        (str(chat_id), record_id),
    )
    row = c.fetchone()

    if not row:
        conn.close()
        return None

    c.execute("DELETE FROM records WHERE chat_id=? AND id=?", (str(chat_id), record_id))
    conn.commit()
    conn.close()

    add_log(
        chat_id,
        "删除记录",
        f"编号 {row[0]}｜{row[1]}｜{row[2]}｜{row[3]}",
        operator_id,
        operator_name,
    )

    return row


def edit_record(chat_id, record_id, person, amount, operator_id, operator_name):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "SELECT id, type, person, amount FROM records WHERE chat_id=? AND id=?",
        (str(chat_id), record_id),
    )
    old = c.fetchone()

    if not old:
        conn.close()
        return None

    c.execute(
        "UPDATE records SET person=?, amount=? WHERE chat_id=? AND id=?",
        (person, amount, str(chat_id), record_id),
    )
    conn.commit()
    conn.close()

    add_log(
        chat_id,
        "修改记录",
        f"编号 {record_id}｜{old[2]} {old[3]} -> {person} {amount}",
        operator_id,
        operator_name,
    )

    return old


def add_admin(chat_id, user_id, username, name, added_by):
    time, _ = now_info()

    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        INSERT OR IGNORE INTO admins (chat_id, user_id, username, name, added_by, added_time)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (str(chat_id), int(user_id), username, name, added_by, time),
    )
    conn.commit()
    conn.close()


def remove_admin(chat_id, user_id):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "DELETE FROM admins WHERE chat_id=? AND user_id=?",
        (str(chat_id), int(user_id)),
    )
    ok = c.rowcount > 0

    conn.commit()
    conn.close()

    return ok


def is_db_admin(chat_id, user_id):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "SELECT 1 FROM admins WHERE chat_id=? AND user_id=?",
        (str(chat_id), int(user_id)),
    )
    row = c.fetchone()

    conn.close()

    return row is not None


def list_admins(chat_id):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        """
        SELECT user_id, username, name, added_time
        FROM admins
        WHERE chat_id=?
        ORDER BY id ASC
        """,
        (str(chat_id),),
    )
    rows = c.fetchall()

    conn.close()

    return rows


def get_logs_today(chat_id, limit=30):
    _, date = now_info()

    conn = get_conn()
    c = conn.cursor()

    c.execute(
        """
        SELECT action, detail, operator_name, time
        FROM logs
        WHERE chat_id=? AND date=?
        ORDER BY id DESC
        LIMIT ?
        """,
        (str(chat_id), date, int(limit)),
    )
    rows = c.fetchall()

    conn.close()

    return rows
