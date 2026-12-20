import os

from flask import Flask, jsonify

from db import init_app, init_db


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.path.join(app.root_path, "kelime_atlasi.sqlite3"),
    )

    if test_config is not None:
        app.config.update(test_config)

    init_app(app)

    @app.get("/")
    def index():
        return jsonify(
            {
                "api": "Kelime Atlası API",
                "aciklama": "Bulmaca sözlüğü için REST API.",
                "planlanan_endpointler": [
                    "GET /api/kelimeler",
                    "GET /api/kelimeler/<id>",
                    "POST /api/kelimeler",
                    "PUT /api/kelimeler/<id>",
                    "DELETE /api/kelimeler/<id>",
                ],
            }
        )

    with app.app_context():
        init_db()

    return app
