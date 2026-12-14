
import sqlite3
from pathlib import Path

# Store the database in the main project folder
DB_PATH = Path(__file__).resolve().parent.parent / "experiments.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                experiment TEXT NOT NULL,
                stimulus REAL,
                sodium REAL,
                potassium REAL,
                duration REAL,
                observations TEXT
            )
        """)
        connection.commit()


def add_experiment(date, experiment, stimulus, sodium, potassium,
                   duration, observations):

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO experiments
            (date, experiment, stimulus, sodium, potassium, duration, observations)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            date,
            experiment,
            stimulus,
            sodium,
            potassium,
            duration,
            observations
        ))
        connection.commit()


def get_experiments():
    with get_connection() as connection:
        cursor = connection.execute("""
            SELECT id, date, experiment, stimulus, sodium,
                   potassium, duration, observations
            FROM experiments
            ORDER BY id DESC
        """)
        return cursor.fetchall()


def delete_experiment(experiment_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM experiments WHERE id = ?",
            (experiment_id,)
        )
        connection.commit()


def clear_experiments():
    with get_connection() as connection:
        connection.execute("DELETE FROM experiments")
        connection.commit()
