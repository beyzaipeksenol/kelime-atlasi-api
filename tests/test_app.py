import sqlite3

from app import create_app


def test_index_returns_api_information(tmp_path):
    database_path = tmp_path / "test.sqlite3"
    app = create_app(
        {
            "TESTING": True,
            "DATABASE": str(database_path),
        }
    )

    response = app.test_client().get("/")

    assert response.status_code == 200
    assert response.is_json
    assert response.json["api"] == "Kelime Atlası API"
    assert "GET /api/kelimeler" in response.json["planlanan_endpointler"]


def test_database_schema_supports_turkish_text_and_defaults(tmp_path):
    database_path = tmp_path / "test.sqlite3"
    create_app({"DATABASE": str(database_path)})

    with sqlite3.connect(database_path) as database:
        database.execute(
            """
            INSERT INTO kelimeler (kelime, anlam, harf_sayisi)
            VALUES (?, ?, ?)
            """,
            ("ışık", "aydınlık", 4),
        )
        row = database.execute(
            "SELECT kelime, anlam, id, olusturma FROM kelimeler"
        ).fetchone()

    assert row[0:2] == ("ışık", "aydınlık")
    assert row[2] == 1
    assert row[3]
