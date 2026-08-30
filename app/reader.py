from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .db import get_db
from .utils import role_required

bp = Blueprint('reader', __name__, url_prefix='/reader')


@bp.route('/dashboard', methods=['GET', 'POST'])
@role_required('reader')
def dashboard():
    db = get_db()
    user_id = session['user']['id']

    if request.method == 'POST':
        shelf_name = request.form['shelf_name'].strip()
        if shelf_name:
            db.execute(
                'INSERT INTO shelves (name, user_id) VALUES (?, ?)',
                (shelf_name, user_id)
            )
            db.commit()
            flash('Полка создана.')
            return redirect(url_for('reader.dashboard'))

    shelves = db.execute(
        'SELECT * FROM shelves WHERE user_id = ?',
        (user_id,)
    ).fetchall()

    books = db.execute(
        "SELECT * FROM books WHERE moderation_status = 'approved'"
    ).fetchall()

    shelf_books = db.execute(
        """
        SELECT sb.shelf_id, b.title
        FROM shelf_books sb
        JOIN books b ON sb.book_id = b.id
        JOIN shelves s ON sb.shelf_id = s.id
        WHERE s.user_id = ?
        """,
        (user_id,)
    ).fetchall()

    return render_template(
        'reader_dashboard.html',
        shelves=shelves,
        books=books,
        shelf_books=shelf_books
    )


@bp.route('/add-book', methods=['POST'])
@role_required('reader')
def add_book():
    db = get_db()
    shelf_id = request.form['shelf_id']
    book_title = request.form['book_title'].strip()

    book = db.execute(
        "SELECT id FROM books WHERE title = ? AND moderation_status = 'approved'",
        (book_title,)
    ).fetchone()

    if not book:
        flash('Книга не найдена.')
        return redirect(url_for('reader.dashboard'))

    book_id = book['id']

    exists = db.execute(
        'SELECT * FROM shelf_books WHERE shelf_id = ? AND book_id = ?',
        (shelf_id, book_id)
    ).fetchone()

    if exists:
        flash('Эта книга уже есть на полке.')
    else:
        db.execute(
            'INSERT INTO shelf_books (shelf_id, book_id) VALUES (?, ?)',
            (shelf_id, book_id)
        )
        db.commit()
        flash('Книга добавлена на полку.')

    return redirect(url_for('reader.dashboard'))