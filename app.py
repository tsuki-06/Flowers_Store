import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'flowers_store.db')


def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS Categories (
            category_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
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
            FOREIGN KEY (category_id) REFERENCES Categories(category_id) ON DELETE CASCADE
        );
    ''')
    conn.commit()
    conn.close()


init_db()


@app.route('/')
def index():
    conn = get_connection()
    flowers = conn.execute('''
        SELECT f.*, c.name AS category_name
        FROM Flowers f
        LEFT JOIN Categories c ON f.category_id = c.category_id
        ORDER BY f.flower_id DESC
    ''').fetchall()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    conn.close()
    return render_template('index.html', page='home', flowers=flowers, categories=categories)


@app.route('/category/new', methods=['GET', 'POST'])
def category_new():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if name:
            conn = get_connection()
            conn.execute('INSERT INTO Categories (name, description) VALUES (?, ?)', (name, description))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
    return render_template('index.html', page='category_form', action='new', category={})


@app.route('/category/edit/<int:category_id>', methods=['GET', 'POST'])
def category_edit(category_id):
    conn = get_connection()
    category = conn.execute('SELECT * FROM Categories WHERE category_id = ?', (category_id,)).fetchone()
    if not category:
        conn.close()
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        if name:
            conn.execute('UPDATE Categories SET name = ?, description = ? WHERE category_id = ?', (name, description, category_id))
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
    conn.close()
    return render_template('index.html', page='category_form', action='edit', category=category)


@app.route('/category/delete/<int:category_id>', methods=['POST'])
def category_delete(category_id):
    conn = get_connection()
    conn.execute('DELETE FROM Categories WHERE category_id = ?', (category_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))


@app.route('/flower/new', methods=['GET', 'POST'])
def flower_new():
    conn = get_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category_id = request.form.get('category_id')
        price = request.form.get('price', '0').strip()
        stock = request.form.get('stock', '0').strip()
        color = request.form.get('color', '').strip()
        if name and category_id:
            conn.execute(
                'INSERT INTO Flowers (name, category_id, price, stock, color) VALUES (?, ?, ?, ?, ?)',
                (name, int(category_id), float(price or 0), int(stock or 0), color),
            )
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
    conn.close()
    return render_template('index.html', page='flower_form', action='new', flower={}, categories=categories)


@app.route('/flower/edit/<int:flower_id>', methods=['GET', 'POST'])
def flower_edit(flower_id):
    conn = get_connection()
    flower = conn.execute('SELECT * FROM Flowers WHERE flower_id = ?', (flower_id,)).fetchone()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    if not flower:
        conn.close()
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        category_id = request.form.get('category_id')
        price = request.form.get('price', '0').strip()
        stock = request.form.get('stock', '0').strip()
        color = request.form.get('color', '').strip()
        if name and category_id:
            conn.execute(
                'UPDATE Flowers SET name = ?, category_id = ?, price = ?, stock = ?, color = ? WHERE flower_id = ?',
                (name, int(category_id), float(price or 0), int(stock or 0), color, flower_id),
            )
            conn.commit()
            conn.close()
            return redirect(url_for('index'))
    conn.close()
    return render_template('index.html', page='flower_form', action='edit', flower=flower, categories=categories)


@app.route('/flower/delete/<int:flower_id>', methods=['POST'])
def flower_delete(flower_id):
    conn = get_connection()
    conn.execute('DELETE FROM Flowers WHERE flower_id = ?', (flower_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')
