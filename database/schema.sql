-- =====================================================================
-- MİNİ YUVA - VERİTABANI ŞEMASI (MySQL / MariaDB)
-- phpMyAdmin > "İçe Aktar" ile ya da:  mysql -u root < database/schema.sql
-- Bölümler: 0) Barınaklar  1) Kullanıcılar  2) Hayvanlar  3) Sahiplendirme ve takip
--           4) Bağış  5) Kayıp ilanları  6) Forum, mesaj, şikayet
--           7) Geçici yuva ve gönüllü  8) Bakım rehberi  9) Sistem
--           10) Admin iç sohbet
-- =====================================================================

CREATE DATABASE IF NOT EXISTS mini_yuva CHARACTER SET utf8mb4 COLLATE utf8mb4_turkish_ci;
USE mini_yuva;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS admin_mesajlari, islem_kayitlari, bildirimler, irklar, bakim_yazilari, gonullu_basvurulari,
    gecici_yuva_basvurulari, sikayetler, mesajlar, forum_yorumlari, forum_konulari,
    kayip_fotolari, kayip_ilanlari, ihtiyaclar, bagislar, bagis_hedefleri, takip_dosyalari,
    takipler, sahiplendirmeler, basvurular, favoriler, saglik_kayitlari, hayvan_fotolari,
    hayvanlar, kullanicilar, barinaklar;
SET FOREIGN_KEY_CHECKS = 1;

-- ---------------------------------------------------------------------
-- 0) BARINAKLAR (çoklu barınak yapısı)
-- Her barınağın kendi adminleri, hayvanları, IBAN bilgisi ve ihtiyaç listesi vardır.
-- durum: onay_bekliyor / aktif / pasif / reddedildi
-- ---------------------------------------------------------------------
CREATE TABLE barinaklar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ad VARCHAR(120) NOT NULL UNIQUE,
    sehir VARCHAR(50),
    adres VARCHAR(255),
    telefon VARCHAR(20),
    email VARCHAR(150),
    iban VARCHAR(34),
    iban_alici VARCHAR(120),
    banka VARCHAR(80),
    aciklama TEXT,
    durum VARCHAR(20) NOT NULL DEFAULT 'onay_bekliyor',
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 1) KULLANICILAR
-- rol: kullanici / barinak_admin (yardımcı admin) / bas_admin (site sahibi)
-- admin_durum (sadece barinak_admin için): onay_bekliyor / onaylandi / reddedildi
-- barinak_id: barınak admininin bağlı olduğu barınak (diğerlerinde boş)
-- ---------------------------------------------------------------------
CREATE TABLE kullanicilar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ad_soyad VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    sifre_hash VARCHAR(255) NOT NULL,
    telefon VARCHAR(20),
    sehir VARCHAR(50),
    rol VARCHAR(20) NOT NULL DEFAULT 'kullanici',
    barinak_id INT,
    admin_durum VARCHAR(20),
    admin_red_nedeni VARCHAR(255),
    onay_tarihi DATETIME,
    sohbet_engelli TINYINT NOT NULL DEFAULT 0,
    engelli TINYINT NOT NULL DEFAULT 0,
    engel_nedeni VARCHAR(255),
    kvkk_onay TINYINT NOT NULL DEFAULT 0,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 2) HAYVANLAR (barinak_id: hayvanın bulunduğu barınak)
-- durum: musait / surecte / sahiplenildi / gecici_yuvada / pasif
-- ---------------------------------------------------------------------
CREATE TABLE hayvanlar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ad VARCHAR(60) NOT NULL,
    tur VARCHAR(20) NOT NULL,
    cins VARCHAR(60),
    cinsiyet VARCHAR(10) NOT NULL,
    yas_ay INT NOT NULL DEFAULT 0,
    boyut VARCHAR(10),
    renk VARCHAR(60),
    asili TINYINT NOT NULL DEFAULT 0,
    kisir TINYINT NOT NULL DEFAULT 0,
    cip TINYINT NOT NULL DEFAULT 0,
    enerji VARCHAR(10),
    cocuk_uyumu VARCHAR(10),
    hayvan_uyumu VARCHAR(10),
    saglik_notu TEXT,
    aciklama TEXT,
    durum VARCHAR(20) NOT NULL DEFAULT 'musait',
    barinaga_gelis DATE NOT NULL,
    barinak_id INT,
    ekleyen_id INT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL,
    FOREIGN KEY (ekleyen_id) REFERENCES kullanicilar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE hayvan_fotolari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hayvan_id INT NOT NULL,
    dosya VARCHAR(255) NOT NULL,
    kucuk VARCHAR(255) NOT NULL,
    sira INT NOT NULL DEFAULT 0,
    kapak TINYINT NOT NULL DEFAULT 0,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- tur: asi / kontrol / tedavi / kisirlastirma / diger
CREATE TABLE saglik_kayitlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hayvan_id INT NOT NULL,
    tur VARCHAR(20) NOT NULL,
    baslik VARCHAR(120) NOT NULL,
    tarih DATE NOT NULL,
    sonraki_tarih DATE,
    veteriner VARCHAR(100),
    notlar TEXT,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE favoriler (
    kullanici_id INT NOT NULL,
    hayvan_id INT NOT NULL,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (kullanici_id, hayvan_id),
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 3) SAHİPLENDİRME BAŞVURUSU VE 1 AYLIK TAKİP
-- basvurular.durum: beklemede / inceleniyor / onaylandi / reddedildi / iptal
-- sahiplendirmeler.durum: takipte / tamamlandi / basarisiz
-- takipler.durum: bekliyor / gonderildi / degerlendirildi
-- takipler.degerlendirme: iyi / takip_gerekli / endise
-- ---------------------------------------------------------------------
CREATE TABLE basvurular (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    hayvan_id INT NOT NULL,
    ev_tipi VARCHAR(20) NOT NULL,
    ev_sahibi_izni VARCHAR(20) NOT NULL,
    evdekiler VARCHAR(255) NOT NULL,
    cocuk_var TINYINT NOT NULL DEFAULT 0,
    diger_hayvan VARCHAR(255),
    deneyim TEXT,
    calisma_duzeni VARCHAR(255) NOT NULL,
    neden TEXT NOT NULL,
    kvkk_onay TINYINT NOT NULL DEFAULT 0,
    durum VARCHAR(20) NOT NULL DEFAULT 'beklemede',
    red_nedeni VARCHAR(255),
    admin_notu TEXT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    guncelleme DATETIME,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sahiplendirmeler (
    id INT AUTO_INCREMENT PRIMARY KEY,
    basvuru_id INT NOT NULL,
    kullanici_id INT NOT NULL,
    hayvan_id INT NOT NULL,
    baslangic DATE NOT NULL,
    durum VARCHAR(20) NOT NULL DEFAULT 'takipte',
    mutlu_son TINYINT NOT NULL DEFAULT 0,
    hikaye TEXT,
    tamamlanma DATETIME,
    FOREIGN KEY (basvuru_id) REFERENCES basvurular(id) ON DELETE CASCADE,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (hayvan_id) REFERENCES hayvanlar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE takipler (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sahiplendirme_id INT NOT NULL,
    hafta INT NOT NULL,
    son_tarih DATE NOT NULL,
    durum VARCHAR(20) NOT NULL DEFAULT 'bekliyor',
    genel_durum VARCHAR(20),
    beslenme TEXT,
    saglik TEXT,
    notlar TEXT,
    degerlendirme VARCHAR(20),
    admin_notu TEXT,
    gonderim DATETIME,
    degerlendirme_tarihi DATETIME,
    hatirlatma DATETIME,
    FOREIGN KEY (sahiplendirme_id) REFERENCES sahiplendirmeler(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- tur: foto / belge
CREATE TABLE takip_dosyalari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    takip_id INT NOT NULL,
    tur VARCHAR(10) NOT NULL,
    dosya VARCHAR(255) NOT NULL,
    orijinal_ad VARCHAR(255),
    FOREIGN KEY (takip_id) REFERENCES takipler(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 4) BAĞIŞ  (kategori: barinak / mama / veteriner)
-- Bağışlar sitede kartla yapılır (3 adım: tutar, kart, sonuç). Gerçek para çekilmez.
-- bagislar.durum: beklemede (kontrol bekliyor) / odendi (hesaba geçti) / iptal (bulunamadı)
--                 odeme_bekliyor (kartla ödeme başlatıldı, iyzico'dan sonuç bekleniyor)
-- bagislar.odeme_yontemi: kart (odeme_ref = kartın son 4 hanesi, ör. **** 1111)
-- bagislar.siklik: tek (tek seferlik) / aylik (aylık düzenli)
-- dekont_dosya: gizli klasöre (ozel_dosyalar/dekont) kaydedilen dekont dosyası
-- ihtiyac_id: bağış "acil ihtiyaçlar" listesindeki bir madde için yapıldıysa o madde
-- ---------------------------------------------------------------------
CREATE TABLE bagis_hedefleri (
    kategori VARCHAR(20) PRIMARY KEY,
    aylik_hedef DECIMAL(10,2) NOT NULL DEFAULT 0,
    aciklama VARCHAR(255)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- oncelik: yuksek / orta / dusuk
CREATE TABLE ihtiyaclar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    baslik VARCHAR(120) NOT NULL,
    aciklama VARCHAR(255),
    kategori VARCHAR(20) NOT NULL,
    oncelik VARCHAR(10) NOT NULL DEFAULT 'orta',
    aktif TINYINT NOT NULL DEFAULT 1,
    barinak_id INT,
    FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE bagislar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT,
    kategori VARCHAR(20) NOT NULL,
    tutar DECIMAL(10,2) NOT NULL,
    siklik VARCHAR(10) NOT NULL DEFAULT 'tek',
    ad VARCHAR(100),
    email VARCHAR(150),
    anonim TINYINT NOT NULL DEFAULT 0,
    mesaj VARCHAR(255),
    durum VARCHAR(20) NOT NULL DEFAULT 'beklemede',
    odeme_ref VARCHAR(40),
    barinak_id INT,
    dekont_aciklama VARCHAR(255),
    dekont_dosya VARCHAR(255),
    dekont_orijinal VARCHAR(255),
    onaylayan_id INT,
    onay_tarihi DATETIME,
    ihtiyac_id INT,
    odeme_yontemi VARCHAR(10),
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE SET NULL,
    FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL,
    FOREIGN KEY (ihtiyac_id) REFERENCES ihtiyaclar(id) ON DELETE SET NULL,
    FOREIGN KEY (onaylayan_id) REFERENCES kullanicilar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 5) KAYIP / BULUNAN HAYVAN İLANLARI
-- tip: kayip / bulundu
-- durum: onay_bekliyor / yayinda / reddedildi / kavustu / arsiv
-- ---------------------------------------------------------------------
CREATE TABLE kayip_ilanlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    tip VARCHAR(10) NOT NULL,
    baslik VARCHAR(120) NOT NULL,
    tur VARCHAR(20) NOT NULL,
    cins VARCHAR(60),
    renk VARCHAR(60),
    cinsiyet VARCHAR(10),
    tasma_cip VARCHAR(120),
    ozellikler TEXT,
    olay_tarihi DATE NOT NULL,
    il VARCHAR(40) NOT NULL,
    ilce VARCHAR(60),
    semt VARCHAR(100),
    aciklama TEXT,
    durum VARCHAR(20) NOT NULL DEFAULT 'onay_bekliyor',
    red_nedeni VARCHAR(255),
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    guncelleme DATETIME,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE kayip_fotolari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    ilan_id INT NOT NULL,
    dosya VARCHAR(255) NOT NULL,
    kucuk VARCHAR(255) NOT NULL,
    FOREIGN KEY (ilan_id) REFERENCES kayip_ilanlari(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 6) FORUM, MESAJLAR, ŞİKAYETLER
-- sikayetler.hedef_tip: konu / yorum / ilan / mesaj
-- sikayetler.durum: acik / kapandi
-- ---------------------------------------------------------------------
CREATE TABLE forum_konulari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    kategori VARCHAR(30) NOT NULL,
    baslik VARCHAR(150) NOT NULL,
    icerik TEXT NOT NULL,
    kilitli TINYINT NOT NULL DEFAULT 0,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    son_hareket DATETIME,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE forum_yorumlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    konu_id INT NOT NULL,
    kullanici_id INT NOT NULL,
    icerik TEXT NOT NULL,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (konu_id) REFERENCES forum_konulari(id) ON DELETE CASCADE,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE mesajlar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gonderen_id INT NOT NULL,
    alici_id INT NOT NULL,
    ilan_id INT,
    icerik TEXT NOT NULL,
    okundu TINYINT NOT NULL DEFAULT 0,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (gonderen_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (alici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (ilan_id) REFERENCES kayip_ilanlari(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE sikayetler (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    hedef_tip VARCHAR(10) NOT NULL,
    hedef_id INT NOT NULL,
    neden VARCHAR(255) NOT NULL,
    durum VARCHAR(10) NOT NULL DEFAULT 'acik',
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 7) GEÇİCİ YUVA VE GÖNÜLLÜ BAŞVURULARI
-- durum: beklemede / onaylandi / reddedildi
-- ---------------------------------------------------------------------
CREATE TABLE gecici_yuva_basvurulari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    ev_tipi VARCHAR(20) NOT NULL,
    sure_hafta INT NOT NULL,
    tur_tercihi VARCHAR(60),
    deneyim TEXT,
    notlar TEXT,
    durum VARCHAR(20) NOT NULL DEFAULT 'beklemede',
    admin_notu TEXT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE gonullu_basvurulari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    alanlar VARCHAR(255) NOT NULL,
    gunler VARCHAR(255) NOT NULL,
    deneyim TEXT,
    notlar TEXT,
    durum VARCHAR(20) NOT NULL DEFAULT 'beklemede',
    admin_notu TEXT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 8) BAKIM REHBERİ (kategori: genel / kedi / kopek / kus / tavsan)
-- ---------------------------------------------------------------------
CREATE TABLE bakim_yazilari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kategori VARCHAR(20) NOT NULL,
    baslik VARCHAR(150) NOT NULL,
    slug VARCHAR(160) NOT NULL UNIQUE,
    ozet VARCHAR(255),
    icerik TEXT NOT NULL,
    yayinda TINYINT NOT NULL DEFAULT 1,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    guncelleme DATETIME
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Irk sayfaları (Bakım rehberi > Kedi > Tekir gibi). İlk içerik database/irklar.sql dosyasından gelir.
CREATE TABLE irklar (
    id INT AUTO_INCREMENT PRIMARY KEY,
    tur VARCHAR(20) NOT NULL,
    ad VARCHAR(100) NOT NULL,
    slug VARCHAR(120) NOT NULL UNIQUE,
    ozet VARCHAR(255),
    koken VARCHAR(120),
    omur VARCHAR(60),
    agirlik VARCHAR(60),
    tuy VARCHAR(100),
    enerji VARCHAR(10) NOT NULL DEFAULT 'orta',
    uygun VARCHAR(160),
    icerik TEXT NOT NULL,
    foto VARCHAR(255),
    foto_konum VARCHAR(10),
    sira INT NOT NULL DEFAULT 0,
    yayinda TINYINT NOT NULL DEFAULT 1,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 9) SİSTEM: BİLDİRİMLER VE ADMİN İŞLEM GEÇMİŞİ (AUDIT LOG)
-- islem_kayitlari.tur: ekleme / guncelleme / silme / onay / diger
-- islem_kayitlari.barinak_id: işlemin hangi barınakla ilgili olduğu
-- ---------------------------------------------------------------------
CREATE TABLE bildirimler (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT NOT NULL,
    mesaj VARCHAR(255) NOT NULL,
    link VARCHAR(255),
    okundu TINYINT NOT NULL DEFAULT 0,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE islem_kayitlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    kullanici_id INT,
    islem VARCHAR(100) NOT NULL,
    detay VARCHAR(255),
    barinak_id INT,
    tur VARCHAR(20),
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id) ON DELETE SET NULL,
    FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ---------------------------------------------------------------------
-- 10) ADMİN İÇ SOHBET (sadece baş admin ve onaylı barınak adminleri)
-- silindi = 1 ise mesaj baş admin tarafından kaldırılmıştır
-- ---------------------------------------------------------------------
CREATE TABLE admin_mesajlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gonderen_id INT NOT NULL,
    icerik TEXT NOT NULL,
    silindi TINYINT NOT NULL DEFAULT 0,
    silen_id INT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (gonderen_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (silen_id) REFERENCES kullanicilar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
