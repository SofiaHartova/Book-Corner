from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from .db import get_db

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        db = get_db()
        user = db.execute(
            'SELECT * FROM users WHERE username = ? AND password = ?',
            (username, password)
        ).fetchone()

        if user is None:
            flash('Неверный логин или пароль.')
        else:
            session['user'] = {
                'id': user['id'],
                'username': user['username'],
                'role': user['role']
            }
            return redirect(url_for('index'))

    return render_template('login.html')


@bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))