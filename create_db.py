import sqlite3

conn = sqlite3.connect('flowers_store.db')
cur = conn.cursor()
cur.execute('PRAGMA foreign_keys = ON;')
cur.execute('''
CREATE TABLE IF NOT EXISTS Categories (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT
);
''')
cur.execute('''
CREATE TABLE IF NOT EXISTS Flowers (
    flower_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category_id INTEGER NOT NULL,
    price REAL NOT NULL,
    stock INTEGER NOT NULL DEFAULT 0,
    color TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES Categories(category_id)
);
''')
cur.executemany('INSERT INTO Categories (name, description) VALUES (?, ?);', [
    ('Bouquet', 'ดอกไม้จัดเป็นช่อสำหรับให้ของขวัญหรือใช้งานพิเศษ'),
    ('Single', 'ดอกไม้เดี่ยวสำหรับวางสวยงามหรือใช้ประดับ'),
    ('Gift Set', 'ชุดดอกไม้พร้อมอุปกรณ์หรือของขวัญเสริม')
])
cur.executemany('INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?);', [
    ('Rose Bouquet', 1, 799.0, 12, 'Red'),
    ('White Lily', 2, 249.0, 20, 'White'),
    ('Mixed Pastel', 1, 699.0, 8, 'Pink/Blue'),
    ('Orchid Single', 2, 199.0, 15, 'Purple'),
    ('Anniversary Set', 3, 1299.0, 5, 'Red/White')
])
conn.commit()
conn.close()
print('Created flowers_store.db with sample data.')
