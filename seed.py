import json
from pathlib import Path

from app import create_app
from db import get_db, turkish_fold


DATA_FILE = Path(__file__).resolve().parent / "data" / "kelimeler.json"


def seed_database(app=None):
    if app is None:
        app = create_app()

    with DATA_FILE.open(encoding="utf-8") as data_file:
        words = json.load(data_file)

    if not isinstance(words, list):
        raise ValueError("Sözlük veri dosyası bir JSON listesi olmalıdır.")

    with app.app_context():
        database = get_db()
        existing_rows = database.execute(
            "SELECT kelime FROM kelimeler"
        ).fetchall()
        existing_words = {
            turkish_fold(row["kelime"]) for row in existing_rows
        }
        added_count = 0

        for word in words:
            normalized_word = turkish_fold(word["kelime"])
            if normalized_word in existing_words:
                continue

            database.execute(
                """
                INSERT INTO kelimeler
                    (kelime, anlam, harf_sayisi, koken, kategori, zorluk)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    word["kelime"],
                    word["anlam"],
                    len(word["kelime"]),
                    word["koken"],
                    word["kategori"],
                    word["zorluk"],
                ),
            )
            existing_words.add(normalized_word)
            added_count += 1

        database.commit()

    return added_count


def main():
    added_count = seed_database()
    print(f"{added_count} kelime veritabanına eklendi.")


if __name__ == "__main__":
    main()
