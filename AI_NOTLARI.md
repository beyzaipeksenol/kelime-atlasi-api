# Yapay Zeka Kullanım Notları

Bu proje, Kelime Atlası bulmaca sözlüğü REST API'sidir.

- Flask uygulaması `create_app` fonksiyonu ile oluşturulur.
- Veritabanı bağlantısı ve şema başlatma kodları `db.py` dosyasındadır.
- Tablo tanımı `schema.sql` dosyasında tutulur.
- Ana endpoint, CRUD işlemleri ve liste filtreleri `app.py` içinde tanımlıdır.
- SQLite bağlantısında Türkçe harf normalleştirme ve eksik harf kalıbı
  eşleştirme işlevleri kaydedilir.
- Testlerde `DATABASE` ayarı ile farklı bir SQLite dosya yolu kullanılır.

## AI Kullanım Kararı
