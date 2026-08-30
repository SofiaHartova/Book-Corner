import sqlite3
from flask import current_app, g


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()

    with open('schema.sql', 'r', encoding='utf-8') as f:
        db.executescript(f.read())

    # Демо-аккаунты
    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ('reader1', '1234', 'reader')
    )
    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ('author1', '1234', 'author')
    )
    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ('reviewer1', '1234', 'reviewer')
    )
    db.execute(
        "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
        ('moderator1', '1234', 'moderator')
    )

    # Пример уже одобренной книги
    db.execute(
        """
        INSERT INTO books (title, author_name, genres, description, moderation_status, created_by)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            '1984',
            'Джордж Оруэлл',
            'Антиутопия, Классика',
            'Роман о тоталитарном обществе.',
            'approved',
            2
        )
    )

    db.commit()