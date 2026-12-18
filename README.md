# Mini Yuva 🏠

Hayvan sahiplendirme platformu. Bitirme projesi.

**Teknolojiler:** Python (Flask) · MySQL · HTML · CSS · WAMP (Apache + tek bir PHP başlatıcı dosyası)
**JavaScript neredeyse hiç kullanılmamıştır.** Mobil menü, açılır bölümler, galeri ve grafikler sadece HTML/CSS ile yapılmıştır. Tek istisna: bağışın kart sayfasında (`app/templates/bagis/odeme.html`) yazarken kart numarasına 4 rakamda bir boşluk ve son kullanma tarihine "/" ekleyen küçük bir kod. JavaScript kapalıysa da form çalışır.

---

## 1. Kurulum ve çalıştırma (WAMP)

Proje klasörü: **`C:\wamp64\www\MiniYuvaProje`**
Site adresi: **http://localhost/miniyuva/** · Admin: **http://localhost/miniyuva/admin**

### İlk kurulum (bir kez yapılır)

0. **Projeyi indirme (GitHub'dan alıyorsanız):** `C:\wamp64\www` klasöründe adres çubuğuna `cmd` yazıp Enter'a basın, açılan pencerede:
   `git clone <depo-adresi> MiniYuvaProje`
   Ardından `wamp_ayari\miniyuva.conf` dosyasını `C:\wamp64\alias\` klasörüne kopyalayın.
   (`venv`, yüklenen fotoğraflar ve `ozel_dosyalar` GitHub'da yoktur; aşağıdaki adımlarla oluşur.
   Oturum anahtarı `ozel_dosyalar/gizli_anahtar.txt` ilk çalıştırmada otomatik üretilir.)
1. **Veritabanı:** WAMP açıkken http://localhost/phpmyadmin → **İçe Aktar** ile önce `database/schema.sql`,
   sonra `database/ornek_veriler.sql` dosyasını yükleyin.
2. **Apache modülleri:** WAMP simgesine sol tıklayın → **Apache** → **Apache modules** →
   `proxy_module` ve `proxy_http_module` seçeneklerini işaretleyin (WAMP kendini yeniden başlatır).
3. **Python paketleri:** proje klasöründe adres çubuğuna `cmd` yazıp Enter'a basın, açılan pencerede:
   `python -m venv venv` ve ardından `venv\Scripts\pip install -r requirements.txt`
4. **Admin hesabı:** proje klasöründe adres çubuğuna `cmd` yazıp Enter'a basın, açılan pencerede:
   `venv\Scripts\python scripts\admin_olustur.py`

### Her gün kullanım

WAMP'ı açın ve tarayıcıda **http://localhost/miniyuva/** adresine gidin. Başka bir şey yapmanız gerekmez.
Python arka planda kapalıysa birkaç saniyelik "Mini Yuva başlatılıyor" sayfası çıkar ve site kendiliğinden açılır.

### Kod değiştirdiğinizde

Python dosyasını kaydettiğinizde site kendini otomatik yeniden başlatır; HTML ve CSS değişiklikleri sayfayı
yenileyince görünür. Ek bir şey yapmanız gerekmez.

### Nasıl çalışıyor?

WAMP'ın Apache'si PHP'yi çalıştırır, Python'u çalıştıramaz. Bu yüzden:
- `wamp_ayari/miniyuva.conf` (kopyası `C:\wamp64\alias\` içinde): Apache'ye `localhost/miniyuva/` adresini
  arka plandaki Python uygulamasına (127.0.0.1:5000) iletmesini söyler.
- `wamp_ayari/baslat.php` (projedeki tek PHP dosyası): Python çalışmıyorsa onu başlatır.

> MySQL şifreniz boş değilse ya da WAMP'ta MySQL 3307 portundaysa `config.py` içindeki `DB_SIFRE` / `DB_PORT` değerlerini değiştirin.
> Hata olursa ayrıntılar `ozel_dosyalar/sunucu.log` dosyasına yazılır.

---

## 2. Nerede ne var? (değişiklik yaparken buraya bakın)

> **Önce `HARITA.md` dosyasına bakın.** Sitenin her sayfası için adresini, görünüm (HTML) dosyasını,
> Python dosyasını ve CSS dosyasını tek tabloda gösterir.

Her sayfa üç parçadan oluşur, her parça ayrı bir dosyadadır:

| Ne değişecek? | Hangi klasör? | Örnek (hayvan detay sayfası) |
|---|---|---|
| Sayfada **görünen** şeyler: yazı, başlık, buton, form alanı | `app/templates/<bölüm>/` | `app/templates/hayvanlar/hayvan_detayi.html` |
| Sayfanın **rengi, boşlukları, düzeni** | `app/static/css/bolumler/<bölüm>.css` | `app/static/css/bolumler/hayvanlar.css` |
| Arka plandaki **işlem**: veritabanından ne çekiliyor, form nasıl kaydediliyor | `app/bolumler/<dosya>.py` | `app/bolumler/hayvanlar.py` → `detay()` |

**Kural:** Adresi `/admin` ile başlayan sayfaların HTML'leri `app/templates/admin/` klasöründe,
Python kodları `app/bolumler/admin_....py` dosyalarındadır (ör. admin hayvan ekleme → `admin_hayvanlar.py`).

**Örnek 1:** Hoca "hayvan detay sayfasında barınağın telefonu da yazsın" derse →
`app/templates/hayvanlar/hayvan_detayi.html` dosyasını aç.

**Örnek 2:** Hoca "kedi bakımı sayfasında beslenme kısmına şunu ekle" derse →
`app/bolumler/bakim_icerik.py` dosyasını aç, `Ctrl + F` ile `KEDI = {` arat, `"beslenme"` listesine ekle.

**Örnek 3:** Hoca "admin hayvan ekleme formuna yeni bir alan ekle" derse →
görünüm: `app/templates/admin/hayvan_formu.html`, kaydetme: `app/bolumler/admin_hayvanlar.py` → `_formu_oku()`,
veritabanı sütunu: `database/schema.sql` (`hayvanlar` tablosu).

### Ortak dosyalar

| Ne değiştirmek istiyorsunuz? | Dosya |
|---|---|
| Veritabanı şifresi, e-posta ayarları, takip süresi | `config.py` |
| **Sitenin renkleri ve yazı tipleri** | `app/static/css/temel.css` (en üstteki `:root` bölümü) |
| Butonlar, kartlar, formlar, menü | `app/static/css/bilesenler.css` |
| Birkaç sayfanın ortak kullandığı düzenler | `app/static/css/sayfalar.css` |
| Admin paneli ortak tasarımı | `app/static/css/admin.css` |
| **Bir bölümün kendi tasarımı** | `app/static/css/bolumler/<bölüm>.css` |
| Üst menü, sol menü ve alt bilgi (tüm sayfalarda) | `app/templates/base.html` |
| Admin yan menüsü | `app/templates/admin_duzeni.html` |
| Üye paneli yan menüsü | `app/templates/panel_duzeni.html` |
| Hayvan kartı, ilan kartı, sayfalama gibi tekrar eden parçalar | `app/templates/_makrolar.html` |
| Barınak bilgileri formu (yeni barınak / barınak düzenleme) | `app/templates/barinak_formu.html` |
| Açılır listelerdeki seçenekler (türler, iller, durumlar...) | `app/yardimcilar/sabitler.py` |
| Fotoğraf yükleme ve küçültme | `app/yardimcilar/dosya.py` |
| Bildirim ve e-posta gönderme, işlem geçmişi (log) | `app/yardimcilar/bildirim.py` |
| Giriş kontrolü, roller (baş admin / barınak admini), CSRF güvenliği | `app/yardimcilar/guvenlik.py` |
| Tarih, para, IBAN gibi gösterim filtreleri | `app/yardimcilar/sablon_araclari.py` |
| Veritabanı bağlantısı | `app/db.py` |
| Veritabanı tabloları | `database/schema.sql` |
| Kedi, köpek... bakım sayfalarındaki yazılar | `app/bolumler/bakim_icerik.py` içinde `KEDI`, `KOPEK`, `KUS`... |
| Bakım rehberindeki ırk bilgileri | `database/irklar.sql` (ilk yükleme), sonra admin paneli |
| Irk fotoğrafları | `app/static/img/irklar/` |
| Logo | `app/static/img/logo.svg` |

**İpucu:** VS Code'da `Ctrl + P` ile dosya adını yazarak (ör. `hayvan_detayi`) hemen açabilirsiniz.
Sayfada gördüğünüz bir yazının hangi dosyada olduğunu bulmak için `Ctrl + Shift + F` ile tüm projede arayın.

### Kodu okurken: açıklamalar nerede?

- **Her Python dosyasının en üstünde** o dosyadaki adreslerin listesi var: adres → fonksiyon → HTML dosyası.
- **Her sayfa fonksiyonunun üstünde** adresi ve HTML dosyası yazar:
  ```python
  # ----------------------------------------------------------------------
  # ADRES: localhost/miniyuva/kayip/  [GET]
  # HTML  : templates/kayip/ilan_listesi.html
  # ----------------------------------------------------------------------
  @kayip_bp.route("/")
  def liste():
      """Kayıp ve bulunan hayvan ilanları sayfası (herkes görebilir)."""
      ...
      return render_template("kayip/ilan_listesi.html", ilanlar=ilanlar)
  ```
  `GET` = sayfa açılınca, `POST` = form gönderilince çalışır. `render_template(...)` HTML dosyasını
  verilerle doldurup tarayıcıya gönderir.
- **Her HTML dosyasının ilk satırında** hangi Python dosyasının ve hangi CSS dosyasının o sayfayı kullandığı yazar:
  `{# Python kodu: app/bolumler/kayip.py  ·  Sayfaya özel stiller: static/css/bolumler/kayip.css #}`
- HTML dosyaları Jinja şablonudur: `{{ ilan.baslik }}` değişken yazdırır, `{% for ... %}` döngü kurar.
  `{% extends "base.html" %}` ortak iskeleti (üst menü, alt bilgi) kullanır.
- Python'da `"""..."""` ve `#` ile, HTML'de `{# ... #}` ile, CSS'te `/* ... */` ile yazılanlar açıklamadır.

---

## 3. Klasör yapısı

```
MiniYuvaProje/
├── HARITA.md               HANGİ SAYFA HANGİ DOSYADA (önce buraya bakın)
├── run.py                  siteyi başlatır
├── config.py               tüm ayarlar
├── requirements.txt        gerekli Python paketleri
├── wamp_ayari/             WAMP için Apache ayarı ve başlatıcı (tek PHP dosyası)
├── database/               schema.sql (tablolar), ornek_veriler.sql, irklar.sql, guncelleme_coklu_barinak.sql
├── scripts/admin_olustur.py  baş admin hesabı oluşturur / şifre yeniler
├── ozel_dosyalar/          gizli takip fotoğrafları, dekontlar, veteriner belgeleri, sunucu.log
└── app/
    ├── __init__.py         uygulama kurulumu (bölümler burada bağlanır)
    ├── db.py               veritabanı bağlantısı
    ├── bolumler/           PYTHON KODLARI: her dosya bir grup sayfa (admin_... ile başlayanlar admin paneli)
    ├── templates/          HTML'LER: her sayfa ayrı dosya, bölüm bölüm klasörlerde
    │   ├── base.html, admin_duzeni.html, panel_duzeni.html, _makrolar.html   (ortak iskeletler)
    │   ├── anasayfa/  uyelik/  hayvanlar/  bagis/  bakim/  kayip/  forum/  gonullu/  kurulum/
    │   └── admin/          admin panelinin tüm sayfaları
    ├── yardimcilar/        ortak araçlar (güvenlik, sabitler, dosya yükleme, bildirim, ödeme)
    └── static/
        ├── css/            ortak stiller (temel, bilesenler, sayfalar, admin)
        │   └── bolumler/   bölümlere özel stiller
        ├── img/            logo ve ırk fotoğrafları (img/irklar/)
        └── yuklemeler/     hayvan ve kayıp ilanı fotoğrafları
```

---

## 4. Özellikler

**Sahiplendirme**
- Hayvan profilleri: gerçek fotoğraflar (admin yükler), karakter, sağlık bilgileri
- Tür, cinsiyet, yaş, boyuta göre filtreleme ve sıralama, favoriler
- "Uzun süredir yuva bekleyenler" bölümü (90 günden uzun bekleyenler ana sayfada öne çıkar)
- Detaylı başvuru formu, KVKK onayı, başvuru durumu takibi
- Admin: inceleme, not ekleme, onay/ret (gerekçeli), aynı hayvana gelen başvuruları karşılaştırma
- **1 aylık takip:** 4 hafta boyunca haftalık fotoğraf + form + isteğe bağlı veteriner belgesi;
  admin her haftayı değerlendirir (İyi / Takip gerekli / Endişe var), geciken yüklemelere hatırlatma
- Takip tamamlanınca yazdırılabilir **sahiplendirme sertifikası** ve "Mutlu sonlar" sayfası

**Topluluk**
- Kayıp / bulunan hayvan ilanları (admin onayından sonra yayınlanır, admin kaldırabilir, 60 gün sonra arşiv, "Kavuştu" işaretleme)
- Telefon yerine site içi mesajlaşma
- Konu ve yorum mantığında forum; admin tüm yazıları görür, siler, konuyu kilitler
- Forum, ilan ve mesajlar için şikayet sistemi
- Engelli kullanıcı listesi (engellenen kişi giriş ve başvuru yapamaz)

**Destek**
- Bağış: kullanıcı barınak / mama / veteriner arasından seçer; aylık hedef çubukları; ihtiyaç listesi
- **Test modunda ödeme:** kart bilgisi alınmaz, gerçek para çekilmez
- Geçici yuva ve gönüllü başvuruları

**İçerik ve yönetim**
- Bakım rehberi: 8 tür (kedi, köpek, kuş, tavşan, kemirgen, sürüngen, balık, kaplumbağa), ırk sayfaları
  (üstte fotoğraf, site içinde büyütme), ırkların farkları tablosu; admin panelinden düzenlenir
- Sağlık kayıtları ve yaklaşan aşı uyarıları
- Admin özet ekranı: sayılar, CSS ile bağış ve aylık sahiplendirme grafikleri
- Excel (.xlsx) rapor indirme ve yazdırılabilir PDF özet rapor
- Admin işlem geçmişi (log)
- Site içi bildirimler ve e-posta (test modunda terminale yazılır)

**Güvenlik**
- Şifreler hash'lenerek saklanır (werkzeug)
- Tüm formlarda CSRF koruması
- Tüm SQL sorguları parametreli (SQL injection'a karşı)
- Dosya yüklemede tür kontrolü, resimler yeniden işlenir, dosya adları rastgele
- Takip fotoğrafları ve belgeler herkese açık klasörde değil, yetki kontrolüyle gösterilir

---

## 5. E-posta göndermeyi açmak (isteğe bağlı)

Varsayılan olarak e-postalar gönderilmez, terminalde görünür. Gerçek e-posta için `config.py`:

```python
MAIL_AKTIF = True
MAIL_KULLANICI = "adresiniz@gmail.com"
MAIL_SIFRE = "uygulama-sifresi"   # Google Hesabı > Güvenlik > Uygulama şifreleri
```

---

## Çoklu barınak sürümü (Kasım 2026)

Mini Yuva artık birden fazla barınağı tek çatı altında toplar.

**Roller**
- **Baş admin (site sahibi):** her şeyi yönetir; barınak admini başvurularını onaylar/reddeder (`/admin/onaylar`), barınakları yönetir (`/admin/barinaklar`), işlem geçmişini (log) görür (`/admin/loglar`).
- **Barınak admini (yardımcı admin):** `/admin/basvuru` sayfasından **Barınak Adı** ile başvurur. Baş admin onaylayana kadar giriş yapamaz. Onaydan sonra sadece **kendi barınağının** hayvanlarını, başvurularını, takiplerini, bağışlarını ve ihtiyaç listesini yönetir.
- **Admin sohbeti:** `/admin/sohbet` - baş admin ve onaylı barınak adminleri. Baş admin mesaj kaldırabilir, admini sohbetten uzaklaştırabilir.

**Bağış:** Bağış sitede 3 adımda kartla yapılır: (1) barınak, tutar, tek seferlik / aylık düzenli, ne için; (2) kart bilgileri; (3) sonuç ve aylık hedef çubuğu. **Gerçek para çekilmez**; kart numarası ve CVC kaydedilmez, sadece son 4 hane tutulur. Bağışçıya ve adminlere e-posta gider.
Gerçek e-posta göndermek için `config.py` içinde `MAIL_AKTIF = True` yapıp Gmail adresi ve uygulama şifresi girin.

**Güncelleme:** Eski veritabanı site ilk açıldığında otomatik güncellenir (veri silinmez): eski admin baş admin olur, mevcut hayvan/bağış/ihtiyaçlar "Mini Yuva Merkez Barınağı"na bağlanır. Aynı adımların SQL hali: `database/guncelleme_coklu_barinak.sql`.

**Yeni dosyalar:** `app/bolumler/barinaklar.py`, `app/bolumler/admin_sohbet.py`, `app/templates/barinak_formu.html`, `database/guncelleme_coklu_barinak.sql`

