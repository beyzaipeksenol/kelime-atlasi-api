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
- `q`, `harf`, `anlam`, `kalip`, `kategori` ve `zorluk` liste filtreleri.
- Türkçe `I`/`ı` ve `İ`/`i` harf eşleşmeleri, `?` kalıbı ve filtrelerin
  AND mantığıyla birleştirilmesi.
- Geçersiz filtre değerleri ve eşleşme bulunmaması.

Her test geçici bir veritabanı yolu kullandığı için proje veritabanına
bağlı değildir.

Son doğrulama: `pytest -q` komutu 42 testin tamamını başarılı çalıştırdı.
