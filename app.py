# app.py
from flask import Flask, render_template, request, redirect, url_for, flash
from markupsafe import escape
from config import APP_NAME, SECRET_KEY, DEBUG
from database import init_db, get_all_movies, add_movie, delete_movie, get_stats, get_movie_by_id

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.jinja_env.globals['enumerate'] = enumerate

GENRES = ['Боевик', 'Комедия', 'Драма', 'Ужасы', 'Фантастика',
          'Мультфильм', 'Триллер', 'Документальный', 'Аниме', 'Другое']

STATUSES = {
    'watched':  '✅ Просмотрено',
    'watching': '▶️ Смотрю',
    'want':     '🔖 Хочу посмотреть',
}


# ── Главная страница ─────────────────────────────────────────────────────────
@app.route('/', methods=['GET', 'POST'])
def index():
    """Главная: список фильмов + форма добавления."""
    if request.method == 'POST':
        title        = request.form.get('title', '').strip()
        genre        = request.form.get('genre', 'Другое')
        status       = request.form.get('status', 'want')
        rating_raw   = request.form.get('rating', '').strip()
        watched_date = request.form.get('watched_date', '').strip()
        note         = request.form.get('note', '').strip()

        errors = []
        if not title:
            errors.append('Поле «Название» обязательно.')
        if len(title) > 200:
            errors.append('Название не должно превышать 200 символов.')
        if genre not in GENRES:
            errors.append('Недопустимый жанр.')
        if status not in STATUSES:
            errors.append('Недопустимый статус.')

        rating = None
        if rating_raw:
            try:
                rating = int(rating_raw)
                if not (1 <= rating <= 10):
                    errors.append('Рейтинг должен быть от 1 до 10.')
            except ValueError:
                errors.append('Рейтинг должен быть числом.')

        if errors:
            for err in errors:
                flash(err, 'error')
        else:
            add_movie(title, genre, status, rating, watched_date, note)
            flash(f'Фильм «{title}» добавлен!', 'success')

        return redirect(url_for('index'))  # POST → Redirect → GET

    # Фильтрация по статусу
    filter_status = request.args.get('filter', 'all')
    movies = get_all_movies()
    if filter_status != 'all':
        movies = [m for m in movies if m['status'] == filter_status]

    return render_template('index.html',
                           movies=movies,
                           app_name=APP_NAME,
                           genres=GENRES,
                           statuses=STATUSES,
                           filter_status=filter_status)


# ── Статистика ───────────────────────────────────────────────────────────────
@app.route('/stats')
def stats():
    """Страница /stats: агрегированные данные из БД."""
    data = get_stats()
    return render_template('stats.html', data=data, app_name=APP_NAME)


# ── Удаление (с подтверждением) ──────────────────────────────────────────────
@app.route('/delete/<int:movie_id>', methods=['GET', 'POST'])
def delete(movie_id):
    """GET: страница подтверждения. POST: выполнить удаление."""
    movie = get_movie_by_id(movie_id)
    if not movie:
        flash('Фильм не найден.', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        delete_movie(movie_id)
        flash(f'Фильм «{movie["title"]}» удалён.', 'info')
        return redirect(url_for('index'))

    return render_template('confirm_delete.html',
                           movie=movie,
                           app_name=APP_NAME)


# ── XSS-демонстрация ─────────────────────────────────────────────────────────
@app.route('/xss-demo')
def xss_demo():
    """Демонстрация работы escape() из markupsafe."""
    payload = "<script>alert('XSS!')</script>"
    unsafe        = payload
    safe_escaped  = escape(payload)
    return render_template('xss_demo.html',
                           unsafe=unsafe,
                           safe_escaped=safe_escaped,
                           app_name=APP_NAME)


if __name__ == '__main__':
    init_db()       # создать таблицу при первом запуске
    app.run(debug=DEBUG)
