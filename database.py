import sqlite3

DATABASE = "moodsync.db"


def create_database():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            emotion TEXT NOT NULL,

            confidence REAL NOT NULL,

            detected_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_mood(emotion, confidence):

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO mood_history (
            emotion,
            confidence
        )
        VALUES (?, ?)
        """,
        (
            emotion,
            float(confidence)
        )
    )

    conn.commit()
    conn.close()


def get_history():

    conn = sqlite3.connect(DATABASE)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            emotion,
            confidence,
            detected_at
        FROM mood_history
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    return rows