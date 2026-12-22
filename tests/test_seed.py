import json
from collections import Counter

import pytest

from app import create_app
from db import turkish_fold
from seed import DATA_FILE, seed_database


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "seed-test.sqlite3"),
        }
    )


def test_app_startup_does_not_load_seed_data(app):
    response = app.test_client().get("/api/kelimeler")

    assert response.status_code == 200
    assert response.json == []


def test_seed_imports_200_words_and_calculates_letter_count(app):
    added_count = seed_database(app)
    words = app.test_client().get("/api/kelimeler").json

    assert added_count == 200
    assert len(words) == 200
    assert all(word["harf_sayisi"] == len(word["kelime"]) for word in words)
    assert all(word["olusturma"] for word in words)


def test_dataset_has_balanced_unique_words_and_valid_fields():
    dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    categories = {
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
    }

    assert len(dataset) == 200
    word_lengths = {len(word["kelime"]) for word in dataset}
    assert min(word_lengths) == 2
    assert max(word_lengths) == 9
    assert len(word_lengths) >= 7
    assert all(
        set(word) == {"kelime", "anlam", "koken", "kategori", "zorluk"}
        for word in dataset
    )
    assert len({turkish_fold(word["kelime"]) for word in dataset}) == 200
    assert set(Counter(word["kategori"] for word in dataset)) == categories
    assert max(Counter(word["kategori"] for word in dataset).values()) - min(
        Counter(word["kategori"] for word in dataset).values()
    ) <= 1
    assert Counter(word["zorluk"] for word in dataset) == {
        "kolay": 67,
        "orta": 67,
        "zor": 66,
    }


def test_seed_is_idempotent(app):
    assert seed_database(app) == 200
    assert seed_database(app) == 0
    assert len(app.test_client().get("/api/kelimeler").json) == 200


def test_seed_preserves_existing_user_word(app):
    dataset = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    first_word = dataset[0]["kelime"]
    client = app.test_client()
    response = client.post(
        "/api/kelimeler",
        json={
            "kelime": first_word.upper(),
            "anlam": "Kullanıcı tarafından eklenen anlam.",
            "koken": "Kullanıcı köken bilgisi",
            "kategori": "Genel",
            "zorluk": "zor",
        },
    )
    assert response.status_code == 201
    existing_id = response.json["id"]
    assert seed_database(app) == 199
    assert seed_database(app) == 0

    existing_word = client.get(f"/api/kelimeler/{existing_id}").json
    all_words = client.get("/api/kelimeler").json

    assert len(all_words) == 200
    assert existing_word["kelime"] == first_word.upper()
    assert existing_word["anlam"] == "Kullanıcı tarafından eklenen anlam."
    assert existing_word["koken"] == "Kullanıcı köken bilgisi"
