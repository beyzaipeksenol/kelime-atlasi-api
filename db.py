import sqlite3

from flask import current_app, g


TURKISH_CHAR_TRANSLATION = str.maketrans({"I": "ı", "İ": "i"})


def turkish_fold(value):
    if value is None:
        return ""

    return value.translate(TURKISH_CHAR_TRANSLATION).casefold()


def matches_word_pattern(word, pattern):
    if word is None or pattern is None or len(word) != len(pattern):
        return 0

    for letter, expected in zip(word, pattern):
        if expected == "?":
            if not letter.isalpha():
                return 0
        elif turkish_fold(letter) != turkish_fold(expected):
            return 0

    return 1


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.create_function("turkish_fold", 1, turkish_fold)
        g.db.create_function("matches_word_pattern", 2, matches_word_pattern)

    return g.db


def close_db(_error=None):
    database = g.pop("db", None)

    if database is not None:
        database.close()


def init_db():
    database = get_db()

    with current_app.open_resource("schema.sql") as schema_file:
        database.executescript(schema_file.read().decode("utf-8"))


def init_app(app):
    app.teardown_appcontext(close_db)
