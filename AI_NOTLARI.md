# Yapay Zeka Kullanım Notları

Bu proje, Kelime Atlası bulmaca sözlüğü REST API'si için başlangıç altyapısı
olarak hazırlanmıştır.

- Flask uygulaması `create_app` fonksiyonu ile oluşturulur.
- Veritabanı bağlantısı ve şema başlatma kodları `db.py` dosyasındadır.
- Tablo tanımı `schema.sql` dosyasında tutulur.
- Ana endpoint yalnızca API bilgilerini JSON olarak sunar.
- Testlerde `DATABASE` ayarı ile farklı bir SQLite dosya yolu kullanılır.
- CRUD işlemleri ve arama filtreleri henüz eklenmemiştir.
