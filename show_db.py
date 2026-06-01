import sqlite3

conn = sqlite3.connect('movies.db')
conn.row_factory = sqlite3.Row
rows = conn.execute('SELECT * FROM movies').fetchall()

for row in rows:
    print(dict(row))