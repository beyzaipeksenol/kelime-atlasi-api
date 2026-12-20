# Yapay Zeka Kullanım Notları

Bu proje, Kelime Atlası bulmaca sözlüğü REST API'si için başlangıç altyapısı
olarak hazırlanmıştır.

- Flask uygulaması `create_app` fonksiyonu ile oluşturulur.
- Veritabanı bağlantısı ve şema başlatma kodları `db.py` dosyasındadır.
- Tablo tanımı `schema.sql` dosyasında tutulur.
- Ana endpoint API bilgilerini JSON olarak sunar; kelime CRUD endpoint'leri
  `app.py` içinde tanımlıdır.
- Testlerde `DATABASE` ayarı ile farklı bir SQLite dosya yolu kullanılır.
- Arama, filtreleme ve eksik harf özellikleri henüz eklenmemiştir.
