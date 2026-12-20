# Kelime Atlası

Kelime Atlası, bulmaca sözlüğü verilerini sunmak için geliştirilen Flask tabanlı
bir REST API projesidir. Proje şu anda yalnızca uygulama altyapısını ve API
bilgi sayfasını içerir; kelime CRUD işlemleri ve arama filtreleri henüz
uygulanmamıştır.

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

## Testler

Testleri çalıştırmak için:

```shell
pytest
```

Testler kendi geçici SQLite veritabanı dosyalarını kullanır; varsayılan
veritabanını değiştirmez.
