
import sqlite3

connection = sqlite3.connect("sea.db")

tables = connection.execute("""
    SELECT name FROM sqlite_master
    WHERE type = 'table'
    AND name NOT LIKE 'sqlite_%'
""").fetchall()

for (table,) in tables:
    print(f"\n{table}:")
    columns = connection.execute(
        f'PRAGMA table_info("{table}")'
    ).fetchall()
    print(", ".join(column[1] for column in columns))

connection.close()
