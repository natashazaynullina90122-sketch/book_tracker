from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('books.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT,
            pages INTEGER,
            status TEXT,
            rating INTEGER
        )
    ''')
    conn.close()

@app.route('/')
def index():
    conn = get_db()
    books = conn.execute('SELECT * FROM books').fetchall()
    conn.close()
    return render_template('index.html', books=books)

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        title = request.form['title'].strip()
        author = request.form['author'].strip()
        
        # Проверка: название не должно быть пустым
        if not title:
            return "Ошибка: Название книги не может быть пустым", 400
        
        genre = request.form.get('genre', '')
        pages = request.form.get('pages', 0)
        status = request.form['status']
        rating = request.form.get('rating')
        
        if status != 'прочитано':
            rating = None
        
        conn = get_db()
        conn.execute('''
            INSERT INTO books (title, author, genre, pages, status, rating)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (title, author, genre, pages, status, rating))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    return render_template('add.html')

@app.route('/book/<int:id>')
def book_detail(id):
    conn = get_db()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (id,)).fetchone()
    conn.close()
    if book is None:
        return 'Книга не найдена', 404
    return render_template('book.html', book=book)

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_book(id):
    conn = get_db()
    book = conn.execute('SELECT * FROM books WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        genre = request.form.get('genre', '')
        pages = request.form.get('pages', 0)
        status = request.form['status']
        rating = request.form.get('rating')
        
        if status != 'прочитано':
            rating = None
        
        conn.execute('''
            UPDATE books SET title=?, author=?, genre=?, pages=?, status=?, rating=?
            WHERE id=?
        ''', (title, author, genre, pages, status, rating, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    conn.close()
    return render_template('edit.html', book=book)

@app.route('/delete/<int:id>')
def delete_book(id):
    conn = get_db()
    conn.execute('DELETE FROM books WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/search')
def search():
    query = request.args.get('q', '')
    conn = get_db()
    books = conn.execute('''
        SELECT * FROM books WHERE title LIKE ? OR author LIKE ?
    ''', (f'%{query}%', f'%{query}%')).fetchall()
    conn.close()
    return render_template('index.html', books=books)

@app.route('/filter/<status>')
def filter_by_status(status):
    conn = get_db()
    books = conn.execute('SELECT * FROM books WHERE status = ?', (status,)).fetchall()
    conn.close()
    return render_template('index.html', books=books)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)