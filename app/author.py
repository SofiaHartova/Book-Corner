from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .db import get_db
from .utils import role_required

bp = Blueprint('author', __name__, url_prefix='/author')


@bp.route('/dashboard', methods=['GET', 'POST'])
@role_required('author')
def dashboard():
    db = get_db()
    user_id = session['user']['id']

    if request.method == 'POST':
        title = request.form['title'].strip()
        author_name = request.form['author_name'].strip()
        genres = request.form['genres'].strip()
        description = request.form['description'].strip()

        db.execute(
            """
            INSERT INTO books (title, author_name, genres, description, moderation_status, created_by)
            VALUES (?, ?, ?, ?, 'draft', ?)
            """,
            (title, author_name, genres, description, user_id)
        )
        db.commit()
        flash('Книга создана как черновик.')
        return redirect(url_for('author.dashboard'))

    books = db.execute(
        'SELECT * FROM books WHERE created_by = ?',
        (user_id,)
    ).fetchall()

    return render_template('author_dashboard.html', books=books)


@bp.route('/send/<int:book_id>', methods=['POST'])
@role_required('author')
def send_to_moderation(book_id):
    db = get_db()
    db.execute(
        "UPDATE books SET moderation_status = 'pending' WHERE id = ?",
        (book_id,)
    )
    db.commit()
    flash('Книга отправлена на модерацию.')
    return redirect(url_for('author.dashboard'))