"""
MİNİ YUVA - AYARLAR
====================
Veritabanı bilgileri, e-posta ayarları ve genel site ayarları burada.
Kendi bilgisayarınıza göre sadece bu dosyayı değiştirmeniz yeterli.
"""
import os
import secrets

TEMEL_KLASOR = os.path.dirname(os.path.abspath(__file__))


def _gizli_anahtar():
    """Oturum anahtarını koda yazmadan bulur (GitHub'a gitmesin diye).
    Sıra: MINIYUVA_SECRET_KEY ortam değişkeni -> ozel_dosyalar/gizli_anahtar.txt -> yoksa yeni üretip o dosyaya kaydeder."""
    anahtar = os.environ.get("MINIYUVA_SECRET_KEY")
    if anahtar:
        return anahtar
    dosya = os.path.join(TEMEL_KLASOR, "ozel_dosyalar", "gizli_anahtar.txt")
    if os.path.exists(dosya):
        with open(dosya, encoding="utf-8") as f:
            anahtar = f.read().strip()
        if anahtar:
            return anahtar
    anahtar = secrets.token_hex(32)
    os.makedirs(os.path.dirname(dosya), exist_ok=True)
    with open(dosya, "w", encoding="utf-8") as f:
        f.write(anahtar)
    return anahtar


class Ayarlar:
    # --- Genel ---------------------------------------------------------------
    SITE_ADI = "Mini Yuva"
    # Sitenin adresi: http://localhost/miniyuva/  (değiştirirseniz C:\wamp64\alias\miniyuva.conf da değişmeli)
    URL_ON_EKI = "/miniyuva"
    # Oturum (session) şifrelemesi için gizli anahtar. Kodda durmaz: ozel_dosyalar/gizli_anahtar.txt içinde
    # saklanır (GitHub'a gitmez), yoksa ilk çalıştırmada otomatik üretilir. Değişirse herkesin oturumu kapanır.
    SECRET_KEY = _gizli_anahtar()

    # --- Veritabanı (MySQL) --------------------------------------------------
    # WAMP'ta varsayılan kullanıcı "root", şifre boştur.
    DB_HOST = os.environ.get("MINIYUVA_DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("MINIYUVA_DB_PORT", "3306"))
    DB_KULLANICI = os.environ.get("MINIYUVA_DB_KULLANICI", "root")
    DB_SIFRE = os.environ.get("MINIYUVA_DB_SIFRE", "")
    DB_ADI = os.environ.get("MINIYUVA_DB_ADI", "mini_yuva")

    # --- Dosya yükleme -------------------------------------------------------
    # Herkese açık resimler (hayvan ve kayıp ilanı fotoğrafları)
    YUKLEME_KLASORU = os.path.join(TEMEL_KLASOR, "app", "static", "yuklemeler")
    # Gizli dosyalar (takip fotoğrafları ve veteriner belgeleri) - sadece sahibi ve admin görür
    OZEL_KLASOR = os.path.join(TEMEL_KLASOR, "ozel_dosyalar")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # tek istekte en fazla 16 MB
    RESIM_UZANTILARI = {"jpg", "jpeg", "png", "webp"}
    BELGE_UZANTILARI = {"jpg", "jpeg", "png", "webp", "pdf"}

    # --- Sahiplendirme takibi ------------------------------------------------
    TAKIP_HAFTA_SAYISI = 4          # 1 ay = 4 haftalık kontrol
    KAYIP_ILAN_GUN = 60             # bu kadar gün güncellenmeyen kayıp ilanı arşive düşer
    UZUN_BEKLEYEN_GUN = 90          # "uzun süredir yuva bekliyor" sınırı

    # --- E-posta (SMTP) ------------------------------------------------------
    # Bağış bildirimi, admin başvurusu, başvuru sonuçları gibi tüm e-postalar buradan gider.
    # MAIL_AKTIF = False iken e-postalar gönderilmez, terminale yazdırılır (test için ideal).
    # Gerçek gönderim için (Gmail):
    #   1) Google hesabında 2 adımlı doğrulamayı açın
    #   2) myaccount.google.com > Güvenlik > "Uygulama şifreleri" ile 16 haneli şifre alın
    #   3) MAIL_AKTIF = True, MAIL_KULLANICI = "adres@gmail.com", MAIL_SIFRE = "uygulama şifresi" yazın
    MAIL_AKTIF = False
    MAIL_SUNUCU = "smtp.gmail.com"
    MAIL_PORT = 587
    MAIL_KULLANICI = ""
    MAIL_SIFRE = ""   # Gmail için "uygulama şifresi" kullanın
    MAIL_GONDEREN = "Mini Yuva <bilgi@miniyuva.local>"

    # --- Bağış ---------------------------------------------------------------
    # Bağış sitede 3 adımda kartla yapılır: tutar -> kart -> sonuç (app/bolumler/bagis.py).
    # GERÇEK PARA ÇEKİLMEZ: kart bilgisi sadece biçim olarak kontrol edilir ve kaydedilmez (sadece son 4 hane).
