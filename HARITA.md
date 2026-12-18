# MİNİ YUVA – HARİTA: Hangi sayfa hangi dosyada?

Hoca bir sayfada değişiklik istediğinde bu tabloda o sayfayı bulun ve ilgili dosyayı açın.
VS Code'da `Ctrl + P` tuşlarına basıp dosya adını yazarsanız (ör. `hayvan_detayi`) dosya hemen açılır.

| Ne değişecek? | Hangi dosyayı açmalı? |
|---|---|
| Sayfada **görünen** bir şey (yazı, başlık, buton, form alanı, tablo sütunu) | **Görünüm (HTML)** sütunundaki dosya |
| Sayfanın **rengi, boşluğu, hizası** | **CSS** sütunundaki dosya (sitenin genel renkleri: `app/static/css/temel.css`) |
| Arka plandaki **işlem** (veritabanından ne çekiliyor, form nasıl kontrol ediliyor/kaydediliyor) | **Python** sütunundaki dosya ve fonksiyon |
| Kedi, köpek, kuş... **bakım sayfalarındaki yazılar** | `app/bolumler/bakim_icerik.py` (`KEDI = {`, `KOPEK = {`...) |
| Üst menü, alt bilgi (her sayfada aynı olan kısımlar) | `app/templates/base.html` |
| Admin panelinin sol menüsü | `app/templates/admin_duzeni.html` |
| Veritabanına yeni sütun / tablo | `database/schema.sql` |

Tüm adresler `localhost/miniyuva` ile başlar. Örnek: `/hayvanlar/` → `localhost/miniyuva/hayvanlar/`.
`<int:hayvan_id>` gibi kısımlar sayıdır, ör. `/hayvanlar/5` = 5 numaralı hayvanın sayfası.

---

## Ana sayfa ve bilgi sayfaları

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Ana sayfa: yeni gelenler, uzun süredir bekleyenler, bağış hedefleri, kayıp ilanları, bakım yazıları. | `/` | `app/templates/anasayfa/ana_sayfa.html` | `app/bolumler/anasayfa.py` → `index()` | `app/static/css/bolumler/anasayfa.css` |
| Hakkımızda sayfası (sabit metin). | `/hakkimizda` | `app/templates/anasayfa/hakkimizda.html` | `app/bolumler/anasayfa.py` → `hakkimizda()` | `app/static/css/bolumler/anasayfa.css` |
| Sıkça sorulan sorular sayfası (sabit metin). | `/sss` | `app/templates/anasayfa/sss.html` | `app/bolumler/anasayfa.py` → `sss()` | `app/static/css/bolumler/anasayfa.css` |
| Sahiplenme süreci nasıl işler? Adım adım anlatan sayfa. | `/sahiplenme-rehberi` | `app/templates/anasayfa/sahiplenme_rehberi.html` | `app/bolumler/anasayfa.py` → `sahiplenme_rehberi()` | `app/static/css/bolumler/anasayfa.css` |
| KVKK aydınlatma metni sayfası. | `/kvkk` | `app/templates/anasayfa/kvkk.html` | `app/bolumler/anasayfa.py` → `kvkk()` | `app/static/css/bolumler/anasayfa.css` |
| Takip süreci başarıyla biten sahiplendirmelerin hikayeleri. | `/mutlu-sonlar` | `app/templates/anasayfa/mutlu_sonlar.html` | `app/bolumler/anasayfa.py` → `mutlu_sonlar()` | `app/static/css/bolumler/anasayfa.css` |

---

## Üyelik ve üye paneli

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Üye olma formu. POST: bilgileri kontrol eder, şifreyi şifreleyerek kaydeder ve giriş yaptırır. | `/kayit` | `app/templates/uyelik/uye_ol.html` | `app/bolumler/uyelik.py` → `kayit()` | `app/static/css/bolumler/uyelik.css` |
| Üye giriş formu. Doğru e-posta ve şifrede kullanıcı oturuma (session) yazılır. | `/giris` | `app/templates/uyelik/giris.html` | `app/bolumler/uyelik.py` → `giris()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcı paneli ana sayfası (özet). | `/panel/` | `app/templates/uyelik/panel_ozeti.html` | `app/bolumler/uyelik.py` → `ozet()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcının sahiplenme başvuruları. | `/panel/basvurularim` | `app/templates/uyelik/basvurularim.html` | `app/bolumler/uyelik.py` → `basvurularim()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcının sahiplendiği hayvanlar ve 1 aylık takip durumu. | `/panel/sahiplendiklerim` | `app/templates/uyelik/sahiplendiklerim.html` | `app/bolumler/uyelik.py` → `sahiplendiklerim()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcının favoriye eklediği hayvanlar. | `/panel/favorilerim` | `app/templates/uyelik/favorilerim.html` | `app/bolumler/uyelik.py` → `favorilerim()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcının kayıp/bulunan ilanları. | `/panel/ilanlarim` | `app/templates/uyelik/ilanlarim.html` | `app/bolumler/uyelik.py` → `ilanlarim()` | `app/static/css/bolumler/uyelik.css` |
| Kullanıcının gönderdiği bağış bildirimleri (kontrol bekleyenler dahil). | `/panel/bagislarim` | `app/templates/uyelik/bagislarim.html` | `app/bolumler/uyelik.py` → `bagislarim()` | `app/static/css/bolumler/uyelik.css` |
| Bildirimler sayfası. POST ile hepsi okundu yapılır. | `/panel/bildirimler` | `app/templates/uyelik/bildirimler.html` | `app/bolumler/uyelik.py` → `bildirimler()` | `app/static/css/bolumler/uyelik.css` |
| Profil sayfası: bilgileri ve şifreyi değiştirme. | `/panel/profil` | `app/templates/uyelik/profil.html` | `app/bolumler/uyelik.py` → `profil()` | `app/static/css/bolumler/uyelik.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/cikis` (POST) → `app/bolumler/uyelik.py` → `cikis()`: Oturumu kapatır.
- `/panel/bildirim/<int:bildirim_id>` (GET) → `app/bolumler/uyelik.py` → `bildirim_ac()`: Bildirime tıklanınca okundu yapar ve ilgili sayfaya yönlendirir.

</details>

---

## Sahiplenme: hayvanlar, başvuru, takip

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Sahiplendirilecek hayvanlar sayfası (barınak, tür, cinsiyet, yaş, boyut, durum filtreleri ve sıralama ile). | `/hayvanlar/` | `app/templates/hayvanlar/hayvan_listesi.html` | `app/bolumler/hayvanlar.py` → `liste()` | `app/static/css/bolumler/hayvanlar.css` |
| Tek bir hayvanın sayfası: fotoğraflar, bilgiler, sağlık kayıtları, başvuru butonu. | `/hayvanlar/<int:hayvan_id>` | `app/templates/hayvanlar/hayvan_detayi.html` | `app/bolumler/hayvanlar.py` → `detay()` | `app/static/css/bolumler/hayvanlar.css` |
| Sahiplenme başvuru formu. GET formu gösterir, POST başvuruyu kaydeder ve adminlere bildirir. | `/basvuru/<int:hayvan_id>` | `app/templates/hayvanlar/basvuru_formu.html` | `app/bolumler/sahiplenme_basvurusu.py` → `form()` | `app/static/css/bolumler/hayvanlar.css` |
| Sahiplenen kişinin 4 haftalık takip özeti (hangi hafta yüklendi, hangisi bekliyor). | `/takip/<int:sahiplendirme_id>` | `app/templates/hayvanlar/takip_ozeti.html` | `app/bolumler/sahiplenme_takibi.py` → `ozet()` | `app/static/css/bolumler/hayvanlar.css` |
| Haftalık takip yükleme formu: hayvanın fotoğrafları, veteriner belgesi ve durum bilgisi. | `/takip/hafta/<int:takip_id>` | `app/templates/hayvanlar/takip_yukleme.html` | `app/bolumler/sahiplenme_takibi.py` → `yukle()` | `app/static/css/bolumler/hayvanlar.css` |
| Takip başarıyla bitince oluşan sahiplenme sertifikası (yazdırılabilir). | `/takip/<int:sahiplendirme_id>/sertifika` | `app/templates/hayvanlar/sertifika.html` | `app/bolumler/sahiplenme_takibi.py` → `sertifika()` | `app/static/css/bolumler/hayvanlar.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/hayvanlar/<int:hayvan_id>/favori` (POST) → `app/bolumler/hayvanlar.py` → `favori()`: Hayvanı favorilere ekler ya da favorilerden çıkarır.
- `/basvuru/<int:basvuru_id>/iptal` (POST) → `app/bolumler/sahiplenme_basvurusu.py` → `iptal()`: Kullanıcı kendi başvurusunu iptal eder (sadece sonuçlanmamış başvurular).
- `/takip/dosya/<int:dosya_id>` (GET) → `app/bolumler/sahiplenme_takibi.py` → `dosya()`: Gizli takip dosyasını sadece yetkili kişiye gösterir.

</details>

---

## Bağış

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| 1. adım: barınak, tutar, tek seferlik / aylık, ne için, ad ve e-posta | `/bagis/` | `app/templates/bagis/bagis_yap.html` | `app/bolumler/bagis.py` → `index()` | `app/static/css/bolumler/bagis.css` |
| 2. adım: kart bilgileri (kaydedilmez) | `/bagis/odeme` | `app/templates/bagis/odeme.html` | `app/bolumler/bagis.py` → `odeme()` | `app/static/css/bolumler/bagis.css` |
| 3. adım: sonuç / teşekkür sayfası | `/bagis/tesekkurler/<int:bagis_id>` | `app/templates/bagis/tesekkurler.html` | `app/bolumler/bagis.py` → `tesekkurler()` | `app/static/css/bolumler/bagis.css` |

Adım göstergesi (1-2-3): `app/templates/bagis/_adimlar.html`

---

## Hayvan bakımı

> **Kedi, köpek, kuş... bakım sayfalarındaki YAZILAR** `app/bolumler/bakim_icerik.py` dosyasındadır (ör. kedi bakımı için `KEDI = {` arayın). Aşağıdaki `tur_sayfasi.html` sadece bu yazıların nasıl göründüğünü belirler. Irk sayfalarının (Tekir, Golden...) yazıları ise admin panelinden düzenlenir.

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Bakım rehberi ana sayfası: türlerin kartları ve tüm bakım yazıları. | `/bakim/` | `app/templates/bakim/bakim_rehberi.html` | `app/bolumler/bakim.py` → `liste()` | `app/static/css/bolumler/bakim.css` |
| Tür sayfası (ör. /bakim/tur/kedi): genel bakım, ırklar, ırkların farkları tablosu, yazılar. | `/bakim/tur/<tur>` | `app/templates/bakim/tur_sayfasi.html` | `app/bolumler/bakim.py` → `tur()` | `app/static/css/bolumler/bakim.css` |
| Irk sayfası (ör. /bakim/tur/kedi/tekir): üstte fotoğraf, altta ayrıntılı bakım bilgisi. | `/bakim/tur/<tur>/<slug>` | `app/templates/bakim/irk_sayfasi.html` | `app/bolumler/bakim.py` → `irk()` | `app/static/css/bolumler/bakim.css` |
| Tek bir bakım yazısının sayfası. | `/bakim/<slug>` | `app/templates/bakim/bakim_yazisi.html` | `app/bolumler/bakim.py` → `yazi()` | `app/static/css/bolumler/bakim.css` |

---

## Kayıp ilanları

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Kayıp ve bulunan hayvan ilanları sayfası (herkes görebilir). | `/kayip/` | `app/templates/kayip/ilan_listesi.html` | `app/bolumler/kayip.py` → `liste()` | `app/static/css/bolumler/kayip.css` |
| Tek bir kayıp/bulunan ilanının sayfası. | `/kayip/<int:ilan_id>` | `app/templates/kayip/ilan_detayi.html` | `app/bolumler/kayip.py` → `detay()` | `app/static/css/bolumler/kayip.css` |
| Yeni kayıp/bulunan ilanı formu (sadece üyeler). İlan admin onayından sonra yayınlanır. | `/kayip/yeni` | `app/templates/kayip/ilan_ver.html` | `app/bolumler/kayip.py` → `yeni()` | `app/static/css/bolumler/kayip.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/kayip/<int:ilan_id>/durum` (POST) → `app/bolumler/kayip.py` → `durum()`: İlan sahibinin işlemleri: kavuştu, yenile (süreyi uzat), yayından kaldır.

</details>

---

## Forum, mesajlar, şikayet

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Forum ana sayfası: konular (kategori filtresi ve arama ile). | `/forum/` | `app/templates/forum/forum_konulari.html` | `app/bolumler/forum.py` → `liste()` | `app/static/css/bolumler/forum.css` |
| Yeni forum konusu açma formu (sadece üyeler). | `/forum/yeni` | `app/templates/forum/konu_ac.html` | `app/bolumler/forum.py` → `yeni()` | `app/static/css/bolumler/forum.css` |
| Konu sayfası: konu ve yorumlar. POST ile yeni yorum eklenir. | `/forum/<int:konu_id>` | `app/templates/forum/konu_sayfasi.html` | `app/bolumler/forum.py` → `konu()` | `app/static/css/bolumler/forum.css` |
| Kullanıcının konuşmalarının listesi. | `/mesajlar/` | `app/templates/forum/mesaj_kutusu.html` | `app/bolumler/forum.py` → `gelen_kutusu()` | `app/static/css/bolumler/forum.css` |
| İki kullanıcı arasındaki mesajlaşma sayfası. POST ile yeni mesaj gönderilir. | `/mesajlar/<int:kisi_id>` | `app/templates/forum/mesajlasma.html` | `app/bolumler/forum.py` → `konusma()` | `app/static/css/bolumler/forum.css` |
| Şikayet formu: forum konusu, yorum, ilan ya da kullanıcı şikayet edilebilir. | `/sikayet/<tip>/<int:hedef_id>` | `app/templates/forum/sikayet_et.html` | `app/bolumler/forum.py` → `form()` | `app/static/css/bolumler/forum.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/forum/yorum/<int:yorum_id>/sil` (POST) → `app/bolumler/forum.py` → `yorum_sil()`: Kullanıcı kendi yorumunu silebilir (admin hepsini siler: aşağıdaki ADMİN kısmı).
- `/mesajlar/ilan/<int:ilan_id>` (GET) → `app/bolumler/forum.py` → `ilandan()`: Kayıp ilanındaki "Mesaj gönder" butonu: ilan sahibiyle konuşmayı açar.

</details>

---

## Geçici yuva ve gönüllü

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Geçici yuva başvuru sayfası. GET bilgi ve formu gösterir, POST başvuruyu kaydeder. | `/gecici-yuva/` | `app/templates/gonullu/gecici_yuva.html` | `app/bolumler/gonullu.py` → `index()` | `app/static/css/bolumler/gonullu.css` |
| Gönüllü başvuru sayfası. GET bilgi ve formu gösterir, POST başvuruyu kaydeder. | `/gonullu/` | `app/templates/gonullu/gonullu_ol.html` | `app/bolumler/gonullu.py` → `gonullu_index()` | `app/static/css/bolumler/gonullu.css` |

---

## Kurulum

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Kurulum sayfası: tabloları oluşturma butonu ve ilk admin hesabını oluşturma formu. | `/kurulum/` | `app/templates/kurulum/kurulum.html` | `app/bolumler/kurulum.py` → `index()` | – |

---

## ADMİN: giriş, özet, işlem geçmişi, kullanıcılar, raporlar

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Admin giriş sayfası (baş admin ve barınak adminleri). | `/admin/giris` | `app/templates/admin/giris.html` | `app/bolumler/admin.py` → `giris()` | `app/static/css/bolumler/admin.css` |
| Admin ana sayfası (dashboard): sayılar, bekleyen işler, yaklaşan aşılar. | `/admin/` | `app/templates/admin/ozet.html` | `app/bolumler/admin.py` → `ozet()` | `app/static/css/bolumler/admin.css` |
| İşlem geçmişi (audit log) - sadece baş admin. | `/admin/loglar` | `app/templates/admin/islem_gecmisi.html` | `app/bolumler/admin.py` → `loglar()` | `app/static/css/bolumler/admin.css` |
| Üye listesi (arama ve filtre ile). | `/admin/kullanicilar/` | `app/templates/admin/kullanicilar.html` | `app/bolumler/admin.py` → `liste()` | `app/static/css/bolumler/admin.css` |
| Tek bir üyenin bilgileri, başvuruları, ilanları ve bağışları. | `/admin/kullanicilar/<int:kullanici_id>` | `app/templates/admin/kullanici_detayi.html` | `app/bolumler/admin.py` → `detay()` | `app/static/css/bolumler/admin.css` |
| Raporlar sayfası: tarih aralığı seçilir, Excel indirme ve yazdırma (PDF) bağlantıları buradadır. | `/admin/raporlar/` | `app/templates/admin/raporlar.html` | `app/bolumler/admin.py` → `index()` | `app/static/css/bolumler/admin.css` |
| Yazdırılabilir özet rapor (tarayıcıdan PDF olarak kaydedilir). | `/admin/raporlar/yazdir` | `app/templates/admin/rapor_yazdir.html` | `app/bolumler/admin.py` → `yazdir()` | `app/static/css/bolumler/admin.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/kullanicilar/<int:kullanici_id>/islem` (POST) → `app/bolumler/admin.py` → `islem()`: Üyeyi engeller, engelini kaldırır ya da rolünü değiştirir (üye <-> baş admin).
- `/admin/raporlar/excel/<tur>` (GET) → `app/bolumler/admin.py` → `excel()`: Seçilen raporu Excel (.xlsx) dosyası olarak indirir (openpyxl kütüphanesi ile).

</details>

---

## ADMİN: barınaklar, barınak admini başvurusu, admin onayları

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Barınak yetkilisi kayıt formu. Barınak Adı zorunludur. | `/admin/basvuru/` | `app/templates/admin/barinak_admini_basvurusu.html` | `app/bolumler/barinaklar.py` → `basvuru()` | `app/static/css/bolumler/barinaklar.css` |
| Başvuru gönderildikten sonra gösterilen bilgi sayfası. | `/admin/basvuru/alindi` | `app/templates/admin/barinak_admini_basvurusu_alindi.html` | `app/bolumler/barinaklar.py` → `alindi()` | `app/static/css/bolumler/barinaklar.css` |
| Barınak admini başvuruları. Varsayılan: onay bekleyenler. | `/admin/onaylar/` | `app/templates/admin/admin_onaylari.html` | `app/bolumler/barinaklar.py` → `liste()` | `app/static/css/bolumler/barinaklar.css` |
| Baş admin: tüm barınaklar, sayıları ve yeni barınak ekleme formu. | `/admin/barinaklar/` | `app/templates/admin/barinaklar.html` | `app/bolumler/barinaklar.py` → `liste()` | `app/static/css/bolumler/barinaklar.css` |
| Barınak bilgileri ve IBAN. Barınak admini sadece KENDİ barınağını görebilir/düzenleyebilir; | `/admin/barinaklar/<int:barinak_id>` | `app/templates/admin/barinak_detayi.html` | `app/bolumler/barinaklar.py` → `detay()` | `app/static/css/bolumler/barinaklar.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/onaylar/<int:kullanici_id>` (POST) → `app/bolumler/barinaklar.py` → `islem()`: Başvuruyu onaylar, reddeder ya da onaylı bir adminin yetkisini kaldırır.
- `/admin/barinaklar/benim` (GET) → `app/bolumler/barinaklar.py` → `benim()`: Barınak admini menüdeki 'Barınağım' bağlantısıyla kendi barınağına gider.

</details>

---

## ADMİN: hayvanlar, sahiplenme başvuruları, takipler

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Hayvan listesi (arama, durum ve barınak filtresi ile). Barınak admini sadece kendi hayvanlarını görür. | `/admin/hayvanlar/` | `app/templates/admin/hayvanlar.html` | `app/bolumler/admin_hayvanlar.py` → `admin_hayvan_liste()` | `app/static/css/bolumler/hayvanlar.css` |
| Yeni hayvan ekleme formu. Fotoğraflar da bu formla birlikte yüklenir. | `/admin/hayvanlar/yeni` | `app/templates/admin/hayvan_formu.html` | `app/bolumler/admin_hayvanlar.py` → `yeni()` | `app/static/css/bolumler/hayvanlar.css` |
| Hayvan bilgilerini düzenleme sayfası (fotoğraflar ve sağlık kayıtları da burada). | `/admin/hayvanlar/<int:hayvan_id>` | `app/templates/admin/hayvan_formu.html` | `app/bolumler/admin_hayvanlar.py` → `duzenle()` | `app/static/css/bolumler/hayvanlar.css` |
| Sahiplenme başvurularının listesi (duruma göre filtrelenebilir). | `/admin/basvurular/` | `app/templates/admin/sahiplenme_basvurulari.html` | `app/bolumler/admin_sahiplenme_basvurulari.py` → `admin_basvuru_liste()` | `app/static/css/bolumler/hayvanlar.css` |
| Tek bir başvurunun tüm bilgileri, başvuranın diğer başvuruları ve işlem butonları. | `/admin/basvurular/<int:basvuru_id>` | `app/templates/admin/sahiplenme_basvurusu_detayi.html` | `app/bolumler/admin_sahiplenme_basvurulari.py` → `admin_basvuru_detay()` | `app/static/css/bolumler/hayvanlar.css` |
| Devam eden ve biten 1 aylık takiplerin listesi. | `/admin/takipler/` | `app/templates/admin/takipler.html` | `app/bolumler/admin_takipler.py` → `admin_takip_liste()` | `app/static/css/bolumler/hayvanlar.css` |
| Bir sahiplendirmenin 4 haftalık takip detayı: yüklenen fotoğraf ve belgeler. | `/admin/takipler/<int:sahiplendirme_id>` | `app/templates/admin/takip_detayi.html` | `app/bolumler/admin_takipler.py` → `admin_takip_detay()` | `app/static/css/bolumler/hayvanlar.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/hayvanlar/<int:hayvan_id>/sil` (POST) → `app/bolumler/admin_hayvanlar.py` → `sil()`: Hayvanı ve fotoğraflarını tamamen siler (işlem geçmişine 'silme' olarak yazılır).
- `/admin/hayvanlar/<int:hayvan_id>/foto-yukle` (POST) → `app/bolumler/admin_hayvanlar.py` → `foto_yukle()`: Var olan hayvana yeni fotoğraf ekler.
- `/admin/hayvanlar/foto/<int:foto_id>` (POST) → `app/bolumler/admin_hayvanlar.py` → `foto_islem()`: Fotoğrafı kapak yapar, sırasını değiştirir (geri/ileri) ya da siler.
- `/admin/hayvanlar/<int:hayvan_id>/saglik` (POST) → `app/bolumler/admin_hayvanlar.py` → `saglik_ekle()`: Hayvana sağlık kaydı (aşı, muayene, kısırlaştırma...) ekler.
- `/admin/hayvanlar/saglik/<int:kayit_id>/sil` (POST) → `app/bolumler/admin_hayvanlar.py` → `saglik_sil()`: Sağlık kaydını siler.
- `/admin/hayvanlar/saglik/<int:kayit_id>/yapildi` (POST) → `app/bolumler/admin_hayvanlar.py` → `saglik_yapildi()`: Yaklaşan aşı yapıldığında: uyarıyı kapatır ve bugünün tarihiyle yeni bir kayıt açar.
- `/admin/basvurular/<int:basvuru_id>/islem` (POST) → `app/bolumler/admin_sahiplenme_basvurulari.py` → `islem()`: Başvuru üzerinde işlem: not kaydet, incelemeye al, onayla ya da reddet.
- `/admin/takipler/hafta/<int:takip_id>/degerlendir` (POST) → `app/bolumler/admin_takipler.py` → `degerlendir()`: Bir haftanın yüklemesini değerlendirir (iyi / dikkat / sorunlu) ve sahibine bildirir.
- `/admin/takipler/hafta/<int:takip_id>/hatirlat` (POST) → `app/bolumler/admin_takipler.py` → `hatirlat()`: Tek bir haftalık takip için hatırlatma gönderir.
- `/admin/takipler/hatirlat-hepsi` (POST) → `app/bolumler/admin_takipler.py` → `hatirlat_hepsi()`: Süresi gelmiş ama yükleme yapılmamış tüm takipler için hatırlatma gönderir.
- `/admin/takipler/<int:sahiplendirme_id>/sonuc` (POST) → `app/bolumler/admin_takipler.py` → `sonuc()`: Takip sürecini bitirir: başarılı (sertifika oluşur) ya da başarısız.

</details>

---

## ADMİN: bağışlar ve IBAN

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Bağışlar, toplamlar, aylık hedefler ve ihtiyaç listesi. | `/admin/bagislar/` | `app/templates/admin/bagislar.html` | `app/bolumler/admin_bagislar.py` → `liste()` | `app/static/css/bolumler/bagis.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/bagislar/hedefler` (POST) → `app/bolumler/admin_bagislar.py` → `hedefler()`: Formdan gelen aylık bağış hedeflerini (barınak, mama, veteriner) kaydeder.
- `/admin/bagislar/ihtiyac` (POST) → `app/bolumler/admin_bagislar.py` → `ihtiyac_ekle()`: Barınağın ihtiyaç listesine yeni bir madde ekler (barınak admini: kendi barınağına).
- `/admin/bagislar/ihtiyac/<int:ihtiyac_id>` (POST) → `app/bolumler/admin_bagislar.py` → `ihtiyac_islem()`: İhtiyaç maddesini siler ya da aktif/pasif yapar (sadece kendi barınağınınkini).

</details>

---

## ADMİN: bakım yazıları ve ırk sayfaları

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Bakım rehberi yazılarının listesi. | `/admin/bakim/` | `app/templates/admin/bakim_yazilari.html` | `app/bolumler/admin_bakim.py` → `admin_liste()` | `app/static/css/bolumler/bakim.css` |
| Bakım yazısı ekleme (/yeni) ve düzenleme (/<id>) sayfası. GET formu gösterir, POST kaydeder. | `/admin/bakim/yeni` | `app/templates/admin/bakim_yazisi_formu.html` | `app/bolumler/admin_bakim.py` → `form()` | `app/static/css/bolumler/bakim.css` |
| Bakım yazısı ekleme (/yeni) ve düzenleme (/<id>) sayfası. GET formu gösterir, POST kaydeder. | `/admin/bakim/<int:yazi_id>` | `app/templates/admin/bakim_yazisi_formu.html` | `app/bolumler/admin_bakim.py` → `form()` | `app/static/css/bolumler/bakim.css` |
| Irk/tür sayfalarının listesi (fotoğraf durumu ile birlikte). | `/admin/bakim/irklar` | `app/templates/admin/irk_sayfalari.html` | `app/bolumler/admin_bakim.py` → `irklar()` | `app/static/css/bolumler/bakim.css` |
| Irk sayfası ekleme ve düzenleme. Fotoğraf yükleme ve fotoğraf konumu da buradan yapılır. | `/admin/bakim/irk/yeni` | `app/templates/admin/irk_formu.html` | `app/bolumler/admin_bakim.py` → `irk_form()` | `app/static/css/bolumler/bakim.css` |
| Irk sayfası ekleme ve düzenleme. Fotoğraf yükleme ve fotoğraf konumu da buradan yapılır. | `/admin/bakim/irk/<int:irk_id>` | `app/templates/admin/irk_formu.html` | `app/bolumler/admin_bakim.py` → `irk_form()` | `app/static/css/bolumler/bakim.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/bakim/<int:yazi_id>/sil` (POST) → `app/bolumler/admin_bakim.py` → `sil()`: Bakım yazısını siler.
- `/admin/bakim/irk/<int:irk_id>/sil` (POST) → `app/bolumler/admin_bakim.py` → `irk_sil()`: Irk sayfasını ve yüklenmiş fotoğrafını siler.

</details>

---

## ADMİN: kayıp ilanları, forum, gönüllüler

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| Kayıp/bulunan ilanlarının listesi. | `/admin/kayip/` | `app/templates/admin/kayip_ilanlari.html` | `app/bolumler/admin_kayip.py` → `admin_liste()` | `app/static/css/bolumler/kayip.css` |
| Forumdaki tüm konuların listesi (admin her şeyi görür). | `/admin/forum/` | `app/templates/admin/forum_konulari.html` | `app/bolumler/admin_forum.py` → `konular()` | `app/static/css/bolumler/forum.css` |
| Kullanıcıların gönderdiği şikayetlerin listesi. | `/admin/forum/sikayetler` | `app/templates/admin/sikayetler.html` | `app/bolumler/admin_forum.py` → `sikayetler()` | `app/static/css/bolumler/forum.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/kayip/<int:ilan_id>` (POST) → `app/bolumler/admin_kayip.py` → `islem()`: İlanı yayına alır, yayından kaldırır, arşive alır ya da siler.
- `/admin/forum/konu/<int:konu_id>` (POST) → `app/bolumler/admin_forum.py` → `konu_islem()`: Forum konusunu kilitler/açar ya da yorumlarıyla birlikte siler.
- `/admin/forum/sikayet/<int:sikayet_id>` (POST) → `app/bolumler/admin_forum.py` → `sikayet_islem()`: Şikayeti sonuçlandırır: yoksay, içeriği sil ya da kullanıcıyı engelle.
- `/admin/gecici-yuva` (GET) → `app/bolumler/admin_gonullu.py` → `gecici_yuva()`: Geçici yuva başvuruları sayfası.
- `/admin/gonullu` (GET) → `app/bolumler/admin_gonullu.py` → `gonullu()`: Gönüllü başvuruları sayfası.
- `/admin/basvuru/<tip>/<int:basvuru_id>` (POST) → `app/bolumler/admin_gonullu.py` → `islem()`: Geçici yuva / gönüllü başvurusunun durumunu değiştirir (onayla, reddet...).

</details>

---

## ADMİN: adminler arası sohbet

| Sayfa | Adres | Görünüm (HTML) | Python (dosya → fonksiyon) | CSS |
|---|---|---|---|---|
| GET: son mesajlar ve katılımcılar. POST: yeni mesaj gönderir. | `/admin/sohbet/` | `app/templates/admin/sohbet.html` | `app/bolumler/admin_sohbet.py` → `oda()` | `app/static/css/bolumler/admin_sohbet.css` |

<details><summary>Bu bölümün form işlemleri (butonlara basılınca çalışan, kendi sayfası olmayan adresler)</summary>

- `/admin/sohbet/mesaj/<int:mesaj_id>` (POST) → `app/bolumler/admin_sohbet.py` → `mesaj_islem()`: Baş admin bir mesajı kaldırır ya da kaldırmayı geri alır.
- `/admin/sohbet/katilimci/<int:kullanici_id>` (POST) → `app/bolumler/admin_sohbet.py` → `katilimci()`: Baş admin bir barınak adminini sohbetten uzaklaştırır ya da tekrar yazabilir hale getirir.

</details>

---

## Ortak dosyalar

Renkler, menüler, ayarlar gibi her sayfayı etkileyen dosyalar için `README.md` → **2. Nerede ne var?** bölümüne bakın.
