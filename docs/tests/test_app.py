import pytest
import sqlite3
from app import app

# Подготовка перед тестами
@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        # Очищаем базу данных перед каждым тестом
        conn = sqlite3.connect('books.db')
        conn.execute('DELETE FROM books')
        conn.commit()
        conn.close()
        yield client

# Тест 1: Главная страница открывается (код ответа 200)
def test_main_page(client):
    response = client.get('/')
    assert response.status_code == 200

# Тест 2: Добавление книги — проверяем, что книга появляется в БД
def test_add_book(client):
    response = client.post('/add', data={
        'title': 'Тестовая книга',
        'author': 'Тестовый автор',
        'genre': 'Тест',
        'pages': '100',
        'status': 'прочитано',
        'rating': '5'
    })
    # После добавления должен быть редирект на главную (код 302)
    assert response.status_code == 302
    
    # Проверяем, что книга реально появилась в базе
    conn = sqlite3.connect('books.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE title = 'Тестовая книга'")
    book = cursor.fetchone()
    conn.close()
    
    assert book is not None

# Тест 3: Поиск работает — возвращает только нужные записи
def test_search(client):
    # Добавляем две книги
    client.post('/add', data={'title': 'Python', 'author': 'Гвидо', 'status': 'хочу'})
    client.post('/add', data={'title': 'Java', 'author': 'Гослинг', 'status': 'хочу'})
    
    # Ищем книгу Python
    response = client.get('/search?q=Python')
    
    # В ответе должно быть слово Python
    assert b'Python' in response.data
    # Но не должно быть Java
    assert b'Java' not in response.data

# Тест 4: Ошибка 404 при обращении к несуществующему ID
def test_404_error(client):
    response = client.get('/book/99999')
    assert response.status_code == 404

# Тест 5: Валидация — пустое название не добавляет книгу
def test_empty_title_validation(client):
    client.post('/add', data={
        'title': '',
        'author': 'Кто-то',
        'status': 'хочу'
    })
    
    # Проверяем, что книга НЕ добавилась
    conn = sqlite3.connect('books.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE author = 'Кто-то'")
    book = cursor.fetchone()
    conn.close()
    
    assert book is None