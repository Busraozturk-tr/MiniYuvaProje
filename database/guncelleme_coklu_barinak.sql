-- =====================================================================
-- MİNİ YUVA - ÇOKLU BARINAK GÜNCELLEMESİ
-- ---------------------------------------------------------------------
-- Bu dosyayı ELLE çalıştırmanıza GEREK YOK: site açılırken kurulum.py
-- aynı adımları otomatik yapar (veriler silinmez).
-- Bu dosya, tek barınaklı eski veritabanının çoklu barınak yapısına
-- nasıl geçirildiğini göstermek (ve istenirse phpMyAdmin'den elle
-- çalıştırmak) için hazırlandı.
-- =====================================================================
USE mini_yuva;

-- 1) Yeni tablo: barınaklar
CREATE TABLE IF NOT EXISTS barinaklar (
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

-- 2) Kullanıcılar: barınak bağlantısı ve admin onay durumu
ALTER TABLE kullanicilar
    ADD COLUMN barinak_id INT,
    ADD COLUMN admin_durum VARCHAR(20),
    ADD COLUMN admin_red_nedeni VARCHAR(255),
    ADD COLUMN onay_tarihi DATETIME,
    ADD COLUMN sohbet_engelli TINYINT NOT NULL DEFAULT 0,
    ADD FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL;

-- 3) Hayvanlar: hangi barınakta olduğu ve kimin eklediği
ALTER TABLE hayvanlar
    ADD COLUMN barinak_id INT,
    ADD COLUMN ekleyen_id INT,
    ADD FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL,
    ADD FOREIGN KEY (ekleyen_id) REFERENCES kullanicilar(id) ON DELETE SET NULL;

-- 4) Bağışlar: IBAN ile bağış bildirimi
ALTER TABLE bagislar
    ADD COLUMN barinak_id INT,
    ADD COLUMN dekont_aciklama VARCHAR(255),
    ADD COLUMN dekont_dosya VARCHAR(255),
    ADD COLUMN dekont_orijinal VARCHAR(255),
    ADD COLUMN onaylayan_id INT,
    ADD COLUMN onay_tarihi DATETIME,
    ADD COLUMN ihtiyac_id INT,   -- "acil ihtiyaçlar" listesinden yapılan bağışlarda hangi ihtiyaç için olduğu
    ADD COLUMN odeme_yontemi VARCHAR(10),   -- havale / kart (iyzico)
    ADD FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL,
    ADD FOREIGN KEY (onaylayan_id) REFERENCES kullanicilar(id) ON DELETE SET NULL;

-- 5) İhtiyaç listesi barınağa özel
ALTER TABLE ihtiyaclar
    ADD COLUMN barinak_id INT,
    ADD FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE CASCADE;

ALTER TABLE bagislar
    ADD FOREIGN KEY (ihtiyac_id) REFERENCES ihtiyaclar(id) ON DELETE SET NULL;

-- 6) İşlem geçmişi (audit log): barınak ve işlem türü
ALTER TABLE islem_kayitlari
    ADD COLUMN barinak_id INT,
    ADD COLUMN tur VARCHAR(20),
    ADD FOREIGN KEY (barinak_id) REFERENCES barinaklar(id) ON DELETE SET NULL;

-- 7) Yeni tablo: admin iç sohbet
CREATE TABLE IF NOT EXISTS admin_mesajlari (
    id INT AUTO_INCREMENT PRIMARY KEY,
    gonderen_id INT NOT NULL,
    icerik TEXT NOT NULL,
    silindi TINYINT NOT NULL DEFAULT 0,
    silen_id INT,
    olusturma DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (gonderen_id) REFERENCES kullanicilar(id) ON DELETE CASCADE,
    FOREIGN KEY (silen_id) REFERENCES kullanicilar(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8) Eski veriler: varsayılan barınak oluşur, eski kayıtlar ona bağlanır
INSERT INTO barinaklar (ad, sehir, durum, aciklama)
SELECT 'Mini Yuva Merkez Barınağı', 'Gaziantep', 'aktif', 'Mini Yuva platformunun ilk barınağı'
FROM DUAL WHERE NOT EXISTS (SELECT 1 FROM barinaklar);

SET @merkez = (SELECT MIN(id) FROM barinaklar);
UPDATE hayvanlar   SET barinak_id = @merkez WHERE barinak_id IS NULL;
UPDATE bagislar    SET barinak_id = @merkez WHERE barinak_id IS NULL;
UPDATE ihtiyaclar  SET barinak_id = @merkez WHERE barinak_id IS NULL;

-- 9) Eski adminler baş admin olur
UPDATE kullanicilar SET rol = 'bas_admin', admin_durum = 'onaylandi' WHERE rol = 'admin';
