# Kelime Atlası

Kelime Atlası, bulmaca sözlüğü verilerini sunmak için geliştirilen Flask tabanlı
bir REST API projesidir. Kelime kayıtları SQLite veritabanında saklanır.
Kelime listesi arama, filtreleme ve eksik harf kalıbı desteği sunar.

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

`GET /` adresi API adı ve kapsamlı açıklamasını, `endpointler` listesini ve
altı filtrenin açıklama/örnek adreslerini JSON olarak döndürür. SQLite
veritabanı ilk uygulama oluşturulurken otomatik hazırlanır.
Varsayılan veritabanı dosyası `kelime_atlasi.sqlite3` olarak proje klasöründe
oluşturulur.

## Web sözlük arayüzü

Flask sunucusunu çalıştırdıktan sonra `http://127.0.0.1:5000/sozluk` adresinde
web sözlüğünü açın. Sayfa mevcut REST API'ye bağlanarak arama ve filtreleme,
alfabetik sıralama, kelime ekleme/düzenleme/silme ve favorileri destekler.
Favoriler ile açık/koyu tema tercihi tarayıcının `localStorage` alanında
tutulur. Silme işleminden önce onay istenir.

## Başlangıç sözlük verileri

`data/kelimeler.json` dosyasında 200 kelimelik başlangıç veri seti bulunur.
Kelimeler 2–9 harf uzunluğundadır; 12 kategoride 16 veya 17 kayıt, zorluk
seviyelerinde ise 67 kolay, 67 orta ve 66 zor kayıt yer alır.
Verileri SQLite veritabanına eklemek için proje kök klasöründe, sanal ortam
etkinken şu komutu çalıştırın:

```shell
python seed.py
```

Yükleyici `harf_sayisi` değerini kelimeden hesaplar. Aynı kelime veritabanında
zaten varsa kaydı değiştirmez; böylece komut tekrar çalıştırıldığında
çoğaltma yapmaz ve mevcut kullanıcı kayıtlarını korur. Veri yükleme uygulama
başlangıcında otomatik çalışmaz; test veritabanları da başlangıçta boş kalır.

Kökeni doğrulanmayan kelimelerin `koken` alanı boş bırakılmıştır; doldurulan
kökenler TDK Güncel Türkçe Sözlükte kontrol edilmiştir. Bu başlangıç veri
setindeki anlamların ve sınıflandırmaların kullanımdan önce insan tarafından
doğrulanması gerekir.

## Endpoint'ler

| Yöntem | Adres | Açıklama |
| --- | --- | --- |
| GET | `/` | API adı, açıklaması ve endpoint listesini döndürür. |
| GET | `/api/kelimeler` | Tüm kelimeleri JSON dizisi olarak listeler. |
| GET | `/api/kelimeler/<id>` | Belirtilen kelimeyi getirir. |
| POST | `/api/kelimeler` | Yeni kelime oluşturur. |
| PUT | `/api/kelimeler/<id>` | Kelimeyi günceller. |
| DELETE | `/api/kelimeler/<id>` | Kelimeyi siler. |

`GET /api/kelimeler` şu isteğe bağlı filtreleri destekler. Birden fazlası
verildiğinde filtreler AND mantığıyla uygulanır:

| Parametre | Davranış |
| --- | --- |
| `q` | Kelime alanında büyük/küçük harf duyarsız kısmi arama. Boşsa yok sayılır. |
| `harf` | Pozitif tam sayı olarak harf sayısını eşleştirir. |
| `anlam` | Anlam alanında büyük/küçük harf duyarsız kısmi arama. |
| `kalip` | Her `?` bir harfi eşleştirir; ör. `A?İ?` ile `Akis`. |
| `kategori` | Kategoriye göre eşitlik filtresi. |
| `zorluk` | Zorluk seviyesine göre eşitlik filtresi. |

Metin aramalarında Türkçe `I`/`ı` ve `İ`/`i` dönüşümleri uygulanır.
Kategori ve zorluk filtreleri de büyük/küçük harf duyarsızdır. Geçersiz filtre
değerleri 400 ve Türkçe JSON hata mesajı döndürür; eşleşme bulunamazsa yanıt
200 ve boş JSON dizisidir. Örnek: `/api/kelimeler?q=akis&harf=4&kalip=A?İ?`.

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
