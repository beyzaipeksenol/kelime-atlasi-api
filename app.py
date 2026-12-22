import os

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import BadRequest

from db import get_db, init_app, init_db, turkish_fold


KATEGORILER = {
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
ZORLUKLAR = {"kolay", "orta", "zor"}
KATEGORI_NORMALIZE = {turkish_fold(kategori) for kategori in KATEGORILER}
ZORLUK_NORMALIZE = {turkish_fold(zorluk) for zorluk in ZORLUKLAR}


def validate_word(data):
    if not isinstance(data, dict):
        return None, "İstek gövdesi JSON nesnesi olmalıdır."

    kelime = data.get("kelime")
    anlam = data.get("anlam")

    if not isinstance(kelime, str) or not kelime.strip():
        return None, "Kelime boş olmayan bir metin olmalıdır."
    if len(kelime.strip()) > 200:
        return None, "Kelime en fazla 200 karakter olabilir."
    if not isinstance(anlam, str) or not anlam.strip():
        return None, "Anlam boş olmayan bir metin olmalıdır."

    koken = data.get("koken")
    if koken is not None and not isinstance(koken, str):
        return None, "Köken metin olmalıdır."

    kategori = data.get("kategori")
    if kategori is not None and (
        not isinstance(kategori, str) or kategori not in KATEGORILER
    ):
        return None, "Kategori geçersiz."

    zorluk = data.get("zorluk")
    if zorluk is not None and (
        not isinstance(zorluk, str) or zorluk not in ZORLUKLAR
    ):
        return None, "Zorluk kolay, orta veya zor olmalıdır."

    return {
        "kelime": kelime.strip(),
        "anlam": anlam.strip(),
        "harf_sayisi": len(kelime.strip()),
        "koken": koken,
        "kategori": kategori,
        "zorluk": zorluk,
    }, None


def read_json_body():
    if not request.is_json:
        return None, "İstek gövdesi JSON olmalıdır."

    try:
        data = request.get_json()
    except BadRequest:
        return None, "Geçersiz JSON."

    return data, None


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
                "aciklama": (
                    "Kelime Atlası, bulmaca sözlüğü kelimelerini SQLite "
                    "veritabanında saklayan; kelime kayıtları üzerinde CRUD "
                    "işlemleri ve Türkçe duyarlı arama, kalıp ve filtreleme "
                    "sunan bir REST API'dir. Filtreler birlikte "
                    "kullanıldığında AND mantığıyla uygulanır."
                ),
                "endpointler": [
                    "GET /api/kelimeler",
                    "GET /api/kelimeler/<int:id>",
                    "POST /api/kelimeler",
                    "PUT /api/kelimeler/<int:id>",
                    "DELETE /api/kelimeler/<int:id>",
                ],
                "filtreler": [
                    {
                        "parametre": "q",
                        "aciklama": (
                            "Kelime alanında büyük/küçük harf duyarsız kısmi "
                            "arama yapar. Boş değer aramayı kısıtlamaz."
                        ),
                        "ornek": "/api/kelimeler?q=ış",
                    },
                    {
                        "parametre": "harf",
                        "aciklama": "Belirtilen harf sayısına göre filtreler.",
                        "ornek": "/api/kelimeler?harf=4",
                    },
                    {
                        "parametre": "anlam",
                        "aciklama": (
                            "Anlam alanında büyük/küçük harf duyarsız kısmi "
                            "arama yapar."
                        ),
                        "ornek": "/api/kelimeler?anlam=akış",
                    },
                    {
                        "parametre": "kalip",
                        "aciklama": (
                            "Her ? işareti bir bilinmeyen harfi temsil eder."
                        ),
                        "ornek": "/api/kelimeler?kalip=A?İ?",
                    },
                    {
                        "parametre": "kategori",
                        "aciklama": "Kelime kategorisine göre filtreler.",
                        "ornek": "/api/kelimeler?kategori=Bitki",
                    },
                    {
                        "parametre": "zorluk",
                        "aciklama": "Kelime zorluk seviyesine göre filtreler.",
                        "ornek": "/api/kelimeler?zorluk=kolay",
                    },
                ],
            }
        )

    @app.get("/sozluk")
    def dictionary():
        return render_template(
            "sozluk.html",
            kategoriler=sorted(KATEGORILER),
            zorluklar=sorted(ZORLUKLAR),
        )

    @app.get("/api/kelimeler")
    def list_words():
        filters = request.args
        conditions = []
        parameters = []

        q = filters.get("q", "")
        if q:
            conditions.append(
                "instr(turkish_fold(kelime), turkish_fold(?)) > 0"
            )
            parameters.append(q)

        if "harf" in filters:
            try:
                letter_count = int(filters["harf"])
            except ValueError:
                return (
                    jsonify({"hata": "Harf sayısı pozitif bir tam sayı olmalıdır."}),
                    400,
                )

            if letter_count < 1:
                return (
                    jsonify({"hata": "Harf sayısı pozitif bir tam sayı olmalıdır."}),
                    400,
                )

            conditions.append("harf_sayisi = ?")
            parameters.append(letter_count)

        if "anlam" in filters:
            meaning = filters["anlam"]
            if not meaning:
                return jsonify({"hata": "Anlam araması boş olamaz."}), 400

            conditions.append("instr(turkish_fold(anlam), turkish_fold(?)) > 0")
            parameters.append(meaning)

        if "kalip" in filters:
            pattern = filters["kalip"]
            if not pattern or len(pattern) > 200:
                return (
                    jsonify({"hata": "Kalıp 1 ile 200 karakter arasında olmalıdır."}),
                    400,
                )

            conditions.append("matches_word_pattern(kelime, ?) = 1")
            parameters.append(pattern)

        if "kategori" in filters:
            category = turkish_fold(filters["kategori"])
            if category not in KATEGORI_NORMALIZE:
                return jsonify({"hata": "Kategori geçersiz."}), 400

            conditions.append("turkish_fold(kategori) = ?")
            parameters.append(category)

        if "zorluk" in filters:
            difficulty = turkish_fold(filters["zorluk"])
            if difficulty not in ZORLUK_NORMALIZE:
                return (
                    jsonify({"hata": "Zorluk kolay, orta veya zor olmalıdır."}),
                    400,
                )

            conditions.append("turkish_fold(zorluk) = ?")
            parameters.append(difficulty)

        query = "SELECT * FROM kelimeler"
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY id"

        database = get_db()
        rows = database.execute(query, parameters).fetchall()
        return jsonify([dict(row) for row in rows])

    @app.get("/api/kelimeler/<int:id>")
    def get_word(id):
        database = get_db()
        row = database.execute(
            "SELECT * FROM kelimeler WHERE id = ?",
            (id,),
        ).fetchone()

        if row is None:
            return jsonify({"hata": "Kelime bulunamadı."}), 404

        return jsonify(dict(row))

    @app.post("/api/kelimeler")
    def create_word():
        data, error = read_json_body()
        if error:
            return jsonify({"hata": error}), 400

        word, error = validate_word(data)
        if error:
            return jsonify({"hata": error}), 400

        database = get_db()
        cursor = database.execute(
            """
            INSERT INTO kelimeler
                (kelime, anlam, harf_sayisi, koken, kategori, zorluk)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                word["kelime"],
                word["anlam"],
                word["harf_sayisi"],
                word["koken"],
                word["kategori"],
                word["zorluk"],
            ),
        )
        database.commit()
        row = database.execute(
            "SELECT * FROM kelimeler WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return jsonify(dict(row)), 201

    @app.put("/api/kelimeler/<int:id>")
    def update_word(id):
        data, error = read_json_body()
        if error:
            return jsonify({"hata": error}), 400

        word, error = validate_word(data)
        if error:
            return jsonify({"hata": error}), 400

        database = get_db()
        cursor = database.execute(
            """
            UPDATE kelimeler
            SET kelime = ?, anlam = ?, harf_sayisi = ?, koken = ?,
                kategori = ?, zorluk = ?
            WHERE id = ?
            """,
            (
                word["kelime"],
                word["anlam"],
                word["harf_sayisi"],
                word["koken"],
                word["kategori"],
                word["zorluk"],
                id,
            ),
        )

        if cursor.rowcount == 0:
            return jsonify({"hata": "Kelime bulunamadı."}), 404

        database.commit()
        row = database.execute(
            "SELECT * FROM kelimeler WHERE id = ?",
            (id,),
        ).fetchone()

        return jsonify(dict(row))

    @app.delete("/api/kelimeler/<int:id>")
    def delete_word(id):
        database = get_db()
        cursor = database.execute(
            "DELETE FROM kelimeler WHERE id = ?",
            (id,),
        )

        if cursor.rowcount == 0:
            return jsonify({"hata": "Kelime bulunamadı."}), 404

        database.commit()
        return "", 204

    with app.app_context():
        init_db()

    return app
