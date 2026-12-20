# Kelime Atlası

Kelime Atlası, bulmaca sözlüğü verilerini sunmak için geliştirilen Flask tabanlı
bir REST API projesidir. Kelime kayıtları SQLite veritabanında saklanır.
Arama, filtreleme ve eksik harf özellikleri henüz uygulanmamıştır.

## Gereksinimler

- Python
- Proje bağımlılıkları (`requirements.txt`)

## Çalıştırma

Sanal ortamı etkinleştirdikten sonra gerekli paketleri yükleyin:

```shell
pip install -r requirements.txt
```

Flask geliştirme sunucusunu başlatın:

```shell
flask --app app run
```

`GET /` adresi API adı, açıklaması ve planlanan endpoint'leri JSON olarak
döndürür. SQLite veritabanı ilk uygulama oluşturulurken otomatik hazırlanır.
Varsayılan veritabanı dosyası `kelime_atlasi.sqlite3` olarak proje klasöründe
oluşturulur.

## Endpoint'ler

| Yöntem | Adres | Açıklama |
| --- | --- | --- |
| GET | `/` | API adı, açıklaması ve endpoint listesini döndürür. |
| GET | `/api/kelimeler` | Tüm kelimeleri JSON dizisi olarak listeler. |
| GET | `/api/kelimeler/<id>` | Belirtilen kelimeyi getirir. |
| POST | `/api/kelimeler` | Yeni kelime oluşturur. |
| PUT | `/api/kelimeler/<id>` | Kelimeyi günceller. |
| DELETE | `/api/kelimeler/<id>` | Kelimeyi siler. |

POST ve PUT JSON gövdesinde `kelime` ve `anlam` zorunludur. `kelime` en fazla
200 karakter olmalı; `harf_sayisi`, `id` ve `olusturma` sunucu/veritabanı
tarafından oluşturulur. `koken` isteğe bağlıdır. `kategori` ve `zorluk`
alanları gönderildiğinde `kategori` için Bitki, Hayvan, Coğrafya, Tarih,
Müzik, Sanat, Edebiyat, Giyim, Yiyecek, Kavram, Eski sözcükler veya Genel;
`zorluk` için kolay, orta veya zor değerlerinden biri kullanılmalıdır.
Hatalar `{"hata": "..."}` JSON biçiminde ve 400 veya 404 durum koduyla döner.

## Testler

Testleri çalıştırmak için:

```shell
pytest
```

Testler kendi geçici SQLite veritabanı dosyalarını kullanır; varsayılan
veritabanını değiştirmez.
