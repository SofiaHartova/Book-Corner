from functools import wraps
from flask import session, redirect, url_for, flash


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user' not in session:
            flash('Сначала войдите в систему.')
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped_view


def role_required(required_role):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            user = session.get('user')
            if not user:
                flash('Сначала войдите в систему.')
                return redirect(url_for('auth.login'))
            if user['role'] != required_role:
                flash('У вас нет доступа к этому разделу.')
                return redirect(url_for('index'))
            return view(*args, **kwargs)
        return wrapped_view
    return decorator