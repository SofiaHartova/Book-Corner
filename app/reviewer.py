from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .db import get_db
from .utils import role_required

bp = Blueprint('reviewer', __name__, url_prefix='/reviewer')


@bp.route('/dashboard', methods=['GET', 'POST'])
@role_required('reviewer')
def dashboard():
    db = get_db()
    user_id = session['user']['id']

    if request.method == 'POST':
        title = request.form['title'].strip()
        content = request.form['content'].strip()
        action = request.form['action']

        if action == 'save_draft':
            status = 'draft'
            flash_text = 'Статья сохранена как черновик.'
        else:
            status = 'pending'
            flash_text = 'Статья отправлена на модерацию.'

        db.execute(
            '''
            INSERT INTO articles (title, content, status, created_by)
            VALUES (?, ?, ?, ?)
            ''',
            (title, content, status, user_id)
        )
        db.commit()
        flash(flash_text)
        return redirect(url_for('reviewer.dashboard'))

    articles = db.execute(
        '''
        SELECT * FROM articles
        WHERE created_by = ?
        ORDER BY id DESC
        ''',
        (user_id,)
    ).fetchall()

    return render_template('reviewer_dashboard.html', articles=articles)


@bp.route('/edit/<int:article_id>', methods=['GET', 'POST'])
@role_required('reviewer')
def edit_article(article_id):
    db = get_db()
    user_id = session['user']['id']

    article = db.execute(
        '''
        SELECT * FROM articles
        WHERE id = ? AND created_by = ?
        ''',
        (article_id, user_id)
    ).fetchone()

    if not article:
        flash('Статья не найдена.')
        return redirect(url_for('reviewer.dashboard'))

    if request.method == 'POST':
        title = request.form['title'].strip()
        content = request.form['content'].strip()
        action = request.form['action']

        if action == 'save_draft':
            status = 'draft'
            flash_text = 'Изменения сохранены как черновик.'
        else:
            status = 'pending'
            flash_text = 'Статья обновлена и отправлена на модерацию.'

        db.execute(
            '''
            UPDATE articles
            SET title = ?, content = ?, status = ?
            WHERE id = ? AND created_by = ?
            ''',
            (title, content, status, article_id, user_id)
        )
        db.commit()
        flash(flash_text)
        return redirect(url_for('reviewer.dashboard'))

    return render_template('edit_article.html', article=article)


@bp.route('/preview/<int:article_id>')
@role_required('reviewer')
def preview_article(article_id):
    db = get_db()
    user_id = session['user']['id']

    article = db.execute(
        '''
        SELECT * FROM articles
        WHERE id = ? AND created_by = ?
        ''',
        (article_id, user_id)
    ).fetchone()

    if not article:
        flash('Статья не найдена.')
        return redirect(url_for('reviewer.dashboard'))

    return render_template('article_preview.html', article=article)