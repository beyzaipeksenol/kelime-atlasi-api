# Test Notları

Testleri proje kök klasöründe `pytest` komutuyla çalıştırın.

`tests/test_app.py` şu başlangıç davranışlarını kontrol eder:

- `GET /` başarılı bir JSON yanıtı verir ve API bilgilerini içerir.
- SQLite şeması uygulama oluşturulurken başlatılır.
- Kelime ve anlam alanları Türkçe karakterleri saklayabilir.
- Kayıt kimliği ve oluşturulma tarihi otomatik değer alır.

Her test geçici bir veritabanı yolu kullandığı için proje veritabanına
bağlı değildir.
