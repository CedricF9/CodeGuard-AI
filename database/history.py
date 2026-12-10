
import sqlite3
import json
from pathlib import Path
from datetime import datetime


DB_NAME = Path(__file__).resolve().parent / "analysis_history.db"


def initialize_database():

    with sqlite3.connect(DB_NAME) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_code TEXT NOT NULL,
                analysis_mode TEXT NOT NULL,
                findings TEXT NOT NULL,
                issue_count INTEGER NOT NULL,
                analysis_date TEXT NOT NULL,
                status TEXT NOT NULL
            )
        """)

        connection.commit()


def save_analysis(code, mode, results):

    findings = results.get("findings", [])

    if not results["success"]:
        status = "Failed"
    elif results.get("errors"):
        status = "Partial"
    else:
        status = "Completed"

    with sqlite3.connect(DB_NAME) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO analysis_history (
                source_code,
                analysis_mode,
                findings,
                issue_count,
                analysis_date,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            code,
            mode,
            json.dumps(results),
            len(findings),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            status
        ))

        connection.commit()


def get_history():

    with sqlite3.connect(DB_NAME) as connection:

        connection.row_factory = sqlite3.Row

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM analysis_history
            ORDER BY id DESC
        """)

        records = cursor.fetchall()

        return [dict(record) for record in records]


def delete_analysis(analysis_id):

    with sqlite3.connect(DB_NAME) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM analysis_history
            WHERE id = ?
        """, (analysis_id,))

        connection.commit()
