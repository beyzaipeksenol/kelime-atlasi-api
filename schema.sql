CREATE TABLE IF NOT EXISTS kelimeler (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kelime TEXT NOT NULL,
    anlam TEXT NOT NULL,
    harf_sayisi INTEGER NOT NULL,
    koken TEXT,
    kategori TEXT,
    zorluk TEXT,
    olusturma TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
