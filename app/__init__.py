from flask import Flask, render_template, session
from .db import close_db


def create_app():
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config['SECRET_KEY'] = 'demo-secret-key'
    app.config['DATABASE'] = 'book_corner.db'

    from .auth import bp as auth_bp
    from .reader import bp as reader_bp
    from .author import bp as author_bp
    from .reviewer import bp as reviewer_bp
    from .moderator import bp as moderator_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(reader_bp)
    app.register_blueprint(author_bp)
    app.register_blueprint(reviewer_bp)
    app.register_blueprint(moderator_bp)

    app.teardown_appcontext(close_db)

    @app.route('/')
    def index():
        user = session.get('user')
        return render_template('index.html', user=user)

    return app