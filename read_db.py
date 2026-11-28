import sqlite3

print(sqlite3.connect("scans.db").execute("SELECT * FROM scans").fetchall())