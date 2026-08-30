from flask import Blueprint, render_template, redirect, url_for, flash
from .db import get_db
from .utils import role_required

bp = Blueprint('moderator', __name__, url_prefix='/moderator')


@bp.route('/dashboard')
@role_required('moderator')
def dashboard():
    db = get_db()

    books = db.execute(
        "SELECT * FROM books WHERE moderation_status = 'pending'"
    ).fetchall()

    articles = db.execute(
        "SELECT * FROM articles WHERE status = 'pending'"
    ).fetchall()

    return render_template(
        'moderator_dashboard.html',
        books=books,
        articles=articles
    )


@bp.route('/approve/<int:book_id>', methods=['POST'])
@role_required('moderator')
def approve(book_id):
    db = get_db()
    db.execute(
        "UPDATE books SET moderation_status = 'approved' WHERE id = ?",
        (book_id,)
    )
    db.commit()
    flash('Книга одобрена.')
    return redirect(url_for('moderator.dashboard'))


@bp.route('/reject/<int:book_id>', methods=['POST'])
@role_required('moderator')
def reject(book_id):
    db = get_db()
    db.execute(
        "UPDATE books SET moderation_status = 'rejected' WHERE id = ?",
        (book_id,)
    )
    db.commit()
    flash('Книга отклонена.')
    return redirect(url_for('moderator.dashboard'))


@bp.route('/articles/approve/<int:article_id>', methods=['POST'])
@role_required('moderator')
def approve_article(article_id):
    db = get_db()
    db.execute(
        "UPDATE articles SET status = 'published' WHERE id = ?",
        (article_id,)
    )
    db.commit()
    flash('Статья одобрена и опубликована.')
    return redirect(url_for('moderator.dashboard'))


@bp.route('/articles/reject/<int:article_id>', methods=['POST'])
@role_required('moderator')
def reject_article(article_id):
    db = get_db()
    db.execute(
        "UPDATE articles SET status = 'draft' WHERE id = ?",
        (article_id,)
    )
    db.commit()
    flash('Статья возвращена в черновики.')
    return redirect(url_for('moderator.dashboard'))