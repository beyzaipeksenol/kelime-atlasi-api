# Test Notları

Testleri proje kök klasöründe `pytest` komutuyla çalıştırın.

`tests/test_app.py` aşağıdaki davranışları kontrol eder:

- `GET /` başarılı bir JSON yanıtı verir ve API bilgilerini içerir.
- SQLite şeması uygulama oluşturulurken başlatılır.
- Kelime ve anlam alanları Türkçe karakterleri saklayabilir.
- Kayıt kimliği ve oluşturulma tarihi otomatik değer alır.
- Kelimeleri listeleme, oluşturma, görüntüleme, güncelleme ve silme.
- Zorunlu alanlar, uzunluk, kategori ve zorluk doğrulaması.
- Bozuk JSON ve bulunamayan kayıtlar için hata yanıtları.
- Uygulama yeniden oluşturulduğunda verilerin kalması.

Her test geçici bir veritabanı yolu kullandığı için proje veritabanına
bağlı değildir.
