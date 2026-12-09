#!/usr/bin/env python3
"""SQLite store for the Small Business Compliance Tracker.

Tables: businesses, control_status, tasks, assessments (score snapshots).
"""
import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "compliance.db"


def get_db(path=None):
    db_path = Path(path) if path else DB_PATH
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS businesses (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL, sector TEXT, city TEXT,
               created_at TEXT DEFAULT (datetime('now')))""")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS control_status (
               business_id INTEGER, control_id TEXT,
               status TEXT DEFAULT 'not_started',
               evidence TEXT DEFAULT '', owner TEXT DEFAULT '',
               due_date TEXT DEFAULT '',
               updated_at TEXT DEFAULT (datetime('now')),
               PRIMARY KEY (business_id, control_id))""")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS tasks (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               business_id INTEGER, control_id TEXT, title TEXT,
               priority TEXT DEFAULT 'medium', status TEXT DEFAULT 'open',
               due_date TEXT DEFAULT '',
               created_at TEXT DEFAULT (datetime('now')))""")
    conn.execute(
        """CREATE TABLE IF NOT EXISTS assessments (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               business_id INTEGER, overall INTEGER,
               scores_json TEXT,
               created_at TEXT DEFAULT (datetime('now')))""")
    conn.commit()
    return conn


# ------------------------------------------------------------- businesses
def create_business(name, sector="", city="", path=None):
    conn = get_db(path)
    cur = conn.execute(
        "INSERT INTO businesses (name, sector, city) VALUES (?, ?, ?)",
        (name, sector, city))
    conn.commit()
    bid = cur.lastrowid
    conn.close()
    return bid


def list_businesses(path=None):
    conn = get_db(path)
    rows = conn.execute(
        "SELECT * FROM businesses ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_business(business_id, path=None):
    conn = get_db(path)
    row = conn.execute("SELECT * FROM businesses WHERE id=?",
                       (business_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------------------------------------------------------- control status
def set_control(business_id, control_id, status, evidence="", owner="",
                due_date="", path=None):
    conn = get_db(path)
    conn.execute(
        """INSERT INTO control_status
               (business_id, control_id, status, evidence, owner, due_date,
                updated_at)
           VALUES (?, ?, ?, ?, ?, ?, datetime('now'))
           ON CONFLICT(business_id, control_id) DO UPDATE SET
               status=excluded.status, evidence=excluded.evidence,
               owner=excluded.owner, due_date=excluded.due_date,
               updated_at=datetime('now')""",
        (business_id, control_id, status, evidence, owner, due_date))
    conn.commit()
    conn.close()


def get_status_map(business_id, path=None):
    conn = get_db(path)
    rows = conn.execute(
        "SELECT control_id, status FROM control_status WHERE business_id=?",
        (business_id,)).fetchall()
    conn.close()
    return {r["control_id"]: r["status"] for r in rows}


def get_control_details(business_id, path=None):
    conn = get_db(path)
    rows = conn.execute(
        "SELECT * FROM control_status WHERE business_id=?",
        (business_id,)).fetchall()
    conn.close()
    return {r["control_id"]: dict(r) for r in rows}


def get_evidence_map(business_id, path=None):
    details = get_control_details(business_id, path=path)
    return {cid: d["evidence"] for cid, d in details.items() if d["evidence"]}


# ------------------------------------------------------------------- tasks
def add_task(business_id, title, control_id="", priority="medium",
             due_date="", path=None):
    conn = get_db(path)
    cur = conn.execute(
        "INSERT INTO tasks (business_id, control_id, title, priority, due_date)"
        " VALUES (?, ?, ?, ?, ?)",
        (business_id, control_id, title, priority, due_date))
    conn.commit()
    tid = cur.lastrowid
    conn.close()
    return tid


def list_tasks(business_id, status=None, path=None):
    conn = get_db(path)
    if status:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE business_id=? AND status=? ORDER BY id DESC",
            (business_id, status)).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE business_id=? ORDER BY id DESC",
            (business_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def set_task_status(task_id, status, path=None):
    conn = get_db(path)
    conn.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    conn.commit()
    conn.close()


# ------------------------------------------------------------- assessments
def save_assessment(business_id, scores, path=None):
    conn = get_db(path)
    cur = conn.execute(
        "INSERT INTO assessments (business_id, overall, scores_json)"
        " VALUES (?, ?, ?)",
        (business_id, scores["overall"], json.dumps(scores, ensure_ascii=False)))
    conn.commit()
    aid = cur.lastrowid
    conn.close()
    return aid


def list_assessments(business_id, limit=20, path=None):
    conn = get_db(path)
    rows = conn.execute(
        "SELECT * FROM assessments WHERE business_id=? ORDER BY id DESC LIMIT ?",
        (business_id, limit)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_assessment(assessment_id, path=None):
    conn = get_db(path)
    row = conn.execute("SELECT * FROM assessments WHERE id=?",
                       (assessment_id,)).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["scores"] = json.loads(d["scores_json"])
    return d
