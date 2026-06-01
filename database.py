# database.py
import sqlite3
from config import DB_PATH


def get_connection():
    """Вернуть соединение с БД. Row factory даёт доступ к полям по имени."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # позволяет row['field_name']
    return conn


def init_db():
    """Создать таблицу если её нет. Вызывается при первом запуске."""
    conn = get_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS movies (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            title        TEXT    NOT NULL,
            genre        TEXT    NOT NULL DEFAULT 'Другое',
            status       TEXT    NOT NULL DEFAULT 'want',
            rating       INTEGER,
            watched_date TEXT,
            note         TEXT,
            created_at   TEXT    DEFAULT (datetime('now', 'localtime'))
        )
    ''')
    conn.commit()
    conn.close()


# ── CRUD-функции ────────────────────────────────────────────────────────────

def get_all_movies():
    """Получить все фильмы, сортировка по дате добавления (новые первые)."""
    conn = get_connection()
    movies = conn.execute(
        'SELECT * FROM movies ORDER BY created_at DESC'
    ).fetchall()
    conn.close()
    return movies


def get_movie_by_id(movie_id):
    """Получить один фильм по ID."""
    conn = get_connection()
    movie = conn.execute(
        'SELECT * FROM movies WHERE id = ?', (movie_id,)
    ).fetchone()
    conn.close()
    return movie


def add_movie(title, genre, status, rating, watched_date, note):
    """Добавить новый фильм. Параметризованный запрос — защита от SQL-инъекций."""
    conn = get_connection()
    conn.execute(
        '''INSERT INTO movies (title, genre, status, rating, watched_date, note)
           VALUES (?, ?, ?, ?, ?, ?)''',
        (title, genre, status, rating or None, watched_date or None, note)
    )
    conn.commit()
    conn.close()


def delete_movie(movie_id):
    """Удалить фильм по ID."""
    conn = get_connection()
    conn.execute('DELETE FROM movies WHERE id = ?', (movie_id,))
    conn.commit()
    conn.close()


def get_stats():
    """Вернуть агрегированную статистику для страницы /stats."""
    conn = get_connection()

    total    = conn.execute('SELECT COUNT(*) FROM movies').fetchone()[0]
    watched  = conn.execute("SELECT COUNT(*) FROM movies WHERE status='watched'").fetchone()[0]
    watching = conn.execute("SELECT COUNT(*) FROM movies WHERE status='watching'").fetchone()[0]
    want     = conn.execute("SELECT COUNT(*) FROM movies WHERE status='want'").fetchone()[0]

    avg_rating = conn.execute(
        "SELECT ROUND(AVG(rating), 1) FROM movies WHERE rating IS NOT NULL AND status='watched'"
    ).fetchone()[0]

    # Разбивка по жанрам
    by_genre = conn.execute('''
        SELECT genre, COUNT(*) as cnt
        FROM movies
        GROUP BY genre
        ORDER BY cnt DESC
    ''').fetchall()

    # Топ-5 лучших просмотренных фильмов
    top_movies = conn.execute('''
        SELECT title, rating, genre
        FROM movies
        WHERE status='watched' AND rating IS NOT NULL
        ORDER BY rating DESC
        LIMIT 5
    ''').fetchall()

    conn.close()
    return {
        'total':      total,
        'watched':    watched,
        'watching':   watching,
        'want':       want,
        'avg_rating': avg_rating,
        'by_genre':   by_genre,
        'top_movies': top_movies,
    }
