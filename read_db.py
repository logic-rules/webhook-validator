import sqlite3

db = sqlite3.connect("scans.db")
print(db.execute("SELECT COUNT(*) FROM scans").fetchone()) # print count only