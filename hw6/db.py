import sqlite3

DB_NAME = "history.db"


def init_db():
    # Подключаемся к файлу базы данных (если его нет, он создастся сам)
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            price REAL,
            count INTEGER,
            card TEXT,
            promo TEXT,
            total REAL,
            saved REAL
        )
    """)

    conn.commit()
    conn.close()


def add_record(price, count, card, has_promo, total, saved):
    if has_promo:
        promo_text = "Да"
    else:
        promo_text = "Нет"

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO calculations (price, count, card, promo, total, saved) VALUES (?, ?, ?, ?, ?, ?)",
        (price, count, card, promo_text, total, saved),
    )

    conn.commit()
    conn.close()


def get_all_records():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("SELECT id, price, count, card, promo, total, saved FROM calculations ORDER BY id DESC")
    rows = cur.fetchall()

    conn.close()
    return rows


def delete_record(record_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("DELETE FROM calculations WHERE id = ?", (record_id,))

    conn.commit()
    conn.close()


def clear_all_records():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("DELETE FROM calculations")

    conn.commit()
    conn.close()