import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "..", "cache.db")
print("DB Path:", os.path.abspath(db_path))
if not os.path.exists(db_path):
    print("Database file does not exist!")
else:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cur.fetchall()
    print("Tables:", tables)
    for table in tables:
        tname = table[0]
        cur.execute(f"SELECT COUNT(*) FROM {tname}")
        cnt = cur.fetchone()[0]
        print(f"Table {tname} has {cnt} rows.")
        cur.execute(f"SELECT * FROM {tname}")
        rows = cur.fetchall()
        for r in rows:
            print("-" * 50)
            print("Hash:", r[0])
            print("Lang:", r[1])
            print("OCR Results Length:", len(r[2]))
            print("OCR Results Sample:", r[2][:500])
    conn.close()
