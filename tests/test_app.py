import sqlite3

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "test.sqlite3"),
        }
    )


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
    assert "Kelime Atlası" in response.json["aciklama"]
    assert "AND mantığıyla" in response.json["aciklama"]
    assert "planlanan_endpointler" not in response.json
    assert "GET /api/kelimeler" in response.json["endpointler"]
    assert "POST /api/kelimeler" in response.json["endpointler"]

    filters = {
        item["parametre"]: item
        for item in response.json["filtreler"]
    }
    assert set(filters) == {"q", "harf", "anlam", "kalip", "kategori", "zorluk"}
    assert all(item["aciklama"] and item["ornek"] for item in filters.values())
    assert filters["kalip"]["ornek"] == "/api/kelimeler?kalip=A?İ?"


def test_dictionary_page_and_static_assets_are_available(app):
    client = app.test_client()

    page = client.get("/sozluk")
    stylesheet = client.get("/static/css/sozluk.css")
    script = client.get("/static/js/sozluk.js")

    assert page.status_code == 200
    assert "text/html" in page.content_type
    assert "Kelime Atlası" in page.get_data(as_text=True)
    assert stylesheet.status_code == 200
    assert script.status_code == 200


def test_list_words_is_empty_when_database_has_no_words(app):
    response = app.test_client().get("/api/kelimeler")

    assert response.status_code == 200
    assert response.json == []


def test_create_word_and_get_word(app):
    client = app.test_client()
    response = client.post(
        "/api/kelimeler",
        json={
            "kelime": "ışık",
            "anlam": "aydınlık",
            "koken": "Türkçe",
            "kategori": "Kavram",
            "zorluk": "kolay",
        },
    )

    assert response.status_code == 201
    assert response.json["id"] == 1
    assert response.json["kelime"] == "ışık"
    assert response.json["harf_sayisi"] == 4
    assert response.json["olusturma"]
    assert client.get("/api/kelimeler/1").json == response.json
    assert client.get("/api/kelimeler").json == [response.json]


@pytest.mark.parametrize(
    "kategori",
    [
        "Bitki",
        "Hayvan",
        "Coğrafya",
        "Tarih",
        "Müzik",
        "Sanat",
        "Edebiyat",
        "Giyim",
        "Yiyecek",
        "Kavram",
        "Eski sözcükler",
        "Genel",
    ],
)
def test_create_word_accepts_each_category(app, kategori):
    response = app.test_client().post(
        "/api/kelimeler",
        json={"kelime": "sözcük", "anlam": "anlam", "kategori": kategori},
    )

    assert response.status_code == 201
    assert response.json["kategori"] == kategori


@pytest.mark.parametrize("zorluk", ["kolay", "orta", "zor"])
def test_create_word_accepts_each_difficulty(app, zorluk):
    response = app.test_client().post(
        "/api/kelimeler",
        json={"kelime": "sözcük", "anlam": "anlam", "zorluk": zorluk},
    )

    assert response.status_code == 201
    assert response.json["zorluk"] == zorluk


def test_create_word_accepts_200_characters(app):
    kelime = "a" * 200
    response = app.test_client().post(
        "/api/kelimeler",
        json={"kelime": kelime, "anlam": "anlam"},
    )

    assert response.status_code == 201
    assert response.json["harf_sayisi"] == 200


def test_create_word_rejects_invalid_data(app):
    invalid_payloads = [
        {},
        {"kelime": " ", "anlam": "açıklama"},
        {"kelime": "kelime", "anlam": ""},
        {"kelime": "a" * 201, "anlam": "açıklama"},
        {"kelime": "kelime", "anlam": "açıklama", "kategori": "Yanlış"},
        {"kelime": "kelime", "anlam": "açıklama", "kategori": []},
        {"kelime": "kelime", "anlam": "açıklama", "zorluk": "çok zor"},
        {"kelime": "kelime", "anlam": "açıklama", "zorluk": []},
        {"kelime": "kelime", "anlam": "açıklama", "koken": 4},
    ]

    for payload in invalid_payloads:
        response = app.test_client().post("/api/kelimeler", json=payload)

        assert response.status_code == 400
        assert set(response.json) == {"hata"}
        assert response.json["hata"]


def test_create_word_rejects_malformed_or_non_json_body(app):
    client = app.test_client()

    malformed = client.post(
        "/api/kelimeler",
        data="{",
        content_type="application/json",
    )
    non_json = client.post("/api/kelimeler", data="{}")

    assert malformed.status_code == 400
    assert malformed.json == {"hata": "Geçersiz JSON."}
    assert non_json.status_code == 400
    assert non_json.json == {"hata": "İstek gövdesi JSON olmalıdır."}


def test_update_word_recalculates_letter_count(app):
    client = app.test_client()
    created = client.post(
        "/api/kelimeler",
        json={"kelime": "elma", "anlam": "meyve"},
    ).json

    response = client.put(
        f"/api/kelimeler/{created['id']}",
        json={"kelime": "çilek", "anlam": "kırmızı meyve"},
    )

    assert response.status_code == 200
    assert response.json["kelime"] == "çilek"
    assert response.json["harf_sayisi"] == 5
    assert response.json["koken"] is None


@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("get", "/api/kelimeler/99", None),
        ("put", "/api/kelimeler/99", {"kelime": "yeni", "anlam": "açıklama"}),
        ("delete", "/api/kelimeler/99", None),
    ],
)
def test_missing_word_returns_turkish_404(app, method, path, payload):
    response = getattr(app.test_client(), method)(
        path,
        json=payload,
    )

    assert response.status_code == 404
    assert response.json == {"hata": "Kelime bulunamadı."}


def test_delete_word_returns_empty_204(app):
    client = app.test_client()
    created = client.post(
        "/api/kelimeler",
        json={"kelime": "deneme", "anlam": "test"},
    ).json

    response = client.delete(f"/api/kelimeler/{created['id']}")

    assert response.status_code == 204
    assert response.data == b""
    assert client.get("/api/kelimeler").json == []


def test_words_are_preserved_when_app_is_recreated(tmp_path):
    database_path = str(tmp_path / "persistent.sqlite3")
    first_app = create_app({"DATABASE": database_path})
    created = first_app.test_client().post(
        "/api/kelimeler",
        json={"kelime": "kalıcı", "anlam": "saklanan"},
    ).json

    second_app = create_app({"DATABASE": database_path})
    response = second_app.test_client().get(
        f"/api/kelimeler/{created['id']}"
    )

    assert response.status_code == 200
    assert response.json["kelime"] == "kalıcı"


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


def test_list_words_searches_only_word_with_turkish_case_rules(app):
    client = app.test_client()
    client.post(
        "/api/kelimeler",
        json={"kelime": "Işık", "anlam": "gündüz"},
    )
    client.post(
        "/api/kelimeler",
        json={"kelime": "İzmir", "anlam": "şehir"},
    )

    dotless_result = client.get(
        "/api/kelimeler",
        query_string={"q": "ış"},
    )
    dotted_result = client.get(
        "/api/kelimeler",
        query_string={"q": "iz"},
    )
    no_false_ascii_match = client.get(
        "/api/kelimeler",
        query_string={"q": "i"},
    )
    meaning_only_match = client.get(
        "/api/kelimeler",
        query_string={"q": "gündüz"},
    )
    empty_search = client.get(
        "/api/kelimeler",
        query_string={"q": ""},
    )

    assert [word["kelime"] for word in dotless_result.json] == ["Işık"]
    assert [word["kelime"] for word in dotted_result.json] == ["İzmir"]
    assert [word["kelime"] for word in no_false_ascii_match.json] == ["İzmir"]
    assert meaning_only_match.json == []
    assert len(empty_search.json) == 2


def test_list_words_filters_by_letter_count(app):
    client = app.test_client()
    client.post(
        "/api/kelimeler",
        json={"kelime": "kedi", "anlam": "hayvan"},
    )
    client.post(
        "/api/kelimeler",
        json={"kelime": "ev", "anlam": "yuva"},
    )

    response = client.get("/api/kelimeler", query_string={"harf": "4"})

    assert [word["kelime"] for word in response.json] == ["kedi"]


def test_list_words_searches_meaning_with_turkish_case_rules(app):
    client = app.test_client()
    client.post(
        "/api/kelimeler",
        json={"kelime": "ağaç", "anlam": "Ihlamur ağacı"},
    )
    client.post(
        "/api/kelimeler",
        json={"kelime": "şehir", "anlam": "İlçe"},
    )

    dotless_result = client.get(
        "/api/kelimeler",
        query_string={"anlam": "ıHL"},
    )
    dotted_result = client.get(
        "/api/kelimeler",
        query_string={"anlam": "il"},
    )

    assert [word["kelime"] for word in dotless_result.json] == ["ağaç"]
    assert [word["kelime"] for word in dotted_result.json] == ["şehir"]


def test_list_words_matches_pattern_one_letter_per_question_mark(app):
    client = app.test_client()
    for word in ["Akis", "Akif", "A1İx", "Aki"]:
        client.post(
            "/api/kelimeler",
            json={"kelime": word, "anlam": "test"},
        )

    response = client.get(
        "/api/kelimeler",
        query_string={"kalip": "A?İ?"},
    )

    assert [word["kelime"] for word in response.json] == ["Akis", "Akif"]


def test_list_words_combines_all_filters_with_and(app):
    client = app.test_client()
    client.post(
        "/api/kelimeler",
        json={
            "kelime": "Akis",
            "anlam": "Hızlı akış",
            "kategori": "Kavram",
            "zorluk": "zor",
        },
    )
    client.post(
        "/api/kelimeler",
        json={
            "kelime": "Akisler",
            "anlam": "Hızlı akış",
            "kategori": "Kavram",
            "zorluk": "zor",
        },
    )
    client.post(
        "/api/kelimeler",
        json={
            "kelime": "Akis",
            "anlam": "Hızlı akış",
            "kategori": "Müzik",
            "zorluk": "zor",
        },
    )

    response = client.get(
        "/api/kelimeler",
        query_string={
            "q": "aki",
            "harf": "4",
            "anlam": "HIZLI",
            "kalip": "A?İ?",
            "kategori": "KAVRAM",
            "zorluk": "ZOR",
        },
    )

    assert response.status_code == 200
    assert [word["kelime"] for word in response.json] == ["Akis"]


@pytest.mark.parametrize(
    ("filter_name", "value", "expected_error"),
    [
        ("harf", "abc", "Harf sayısı pozitif bir tam sayı olmalıdır."),
        ("harf", "0", "Harf sayısı pozitif bir tam sayı olmalıdır."),
        ("harf", "-1", "Harf sayısı pozitif bir tam sayı olmalıdır."),
        ("anlam", "", "Anlam araması boş olamaz."),
        ("kalip", "", "Kalıp 1 ile 200 karakter arasında olmalıdır."),
        ("kalip", "a" * 201, "Kalıp 1 ile 200 karakter arasında olmalıdır."),
        ("kategori", "olmayan", "Kategori geçersiz."),
        (
            "zorluk",
            "imkansız",
            "Zorluk kolay, orta veya zor olmalıdır.",
        ),
    ],
)
def test_list_words_rejects_invalid_filter_values(
    app, filter_name, value, expected_error
):
    response = app.test_client().get(
        "/api/kelimeler",
        query_string={filter_name: value},
    )

    assert response.status_code == 400
    assert response.json == {"hata": expected_error}


def test_list_words_returns_empty_array_when_filters_find_no_matches(app):
    response = app.test_client().get(
        "/api/kelimeler",
        query_string={"q": "bulunamayacak"},
    )

    assert response.status_code == 200
    assert response.json == []
