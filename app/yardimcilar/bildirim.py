"""
BİLDİRİM, E-POSTA VE İŞLEM GEÇMİŞİ
==================================
bildir(kullanici_id, mesaj, link)             -> site içi bildirim (zil ikonu)
adminlere_bildir(mesaj, link, barinak_id)      -> baş adminlere (+ barinak_id verilirse o barınağın adminlerine) bildirim
adminlere_eposta(konu, metin, barinak_id)      -> aynı kişilere e-posta
eposta_gonder(alici, konu, metin)              -> e-posta (config.py'de MAIL_AKTIF kapalıysa terminale yazar)
islem_kaydet(islem, detay, tur, barinak_id)    -> admin işlem geçmişi (audit log)
"""
import smtplib
from email.message import EmailMessage

from flask import current_app, g

from app import db


def bildir(kullanici_id, mesaj, link=None):
    """Bir kullanıcıya site içi bildirim (zil simgesi) gönderir."""
    db.calistir(
        "INSERT INTO bildirimler (kullanici_id, mesaj, link) VALUES (%s, %s, %s)",
        (kullanici_id, mesaj[:255], link),
    )


def ilgili_adminler(barinak_id=None):
    """Baş adminler + (barinak_id verilirse) o barınağın onaylı adminleri."""
    return db.hepsi(
        "SELECT id, email, ad_soyad FROM kullanicilar WHERE engelli = 0 AND (rol = 'bas_admin' OR "
        "(rol = 'barinak_admin' AND admin_durum = 'onaylandi' AND barinak_id = %s))",
        (barinak_id or 0,))


def adminlere_bildir(mesaj, link=None, barinak_id=None):
    """
    Adminlere site içi bildirim gönderir.
    barinak_id verilmezse sadece baş adminlere, verilirse o barınağın adminlerine de gider.
    """
    for admin in ilgili_adminler(barinak_id):
        bildir(admin["id"], mesaj, link)


def adminlere_eposta(konu, metin, barinak_id=None):
    """Baş adminlere (ve barinak_id verilirse o barınağın adminlerine) e-posta gönderir."""
    for admin in ilgili_adminler(barinak_id):
        eposta_gonder(admin["email"], konu, f"Merhaba {admin['ad_soyad']},\n\n{metin}\n\nMini Yuva")


def eposta_gonder(alici, konu, metin):
    """E-posta gönderir. config.py'de MAIL_AKTIF = False ise sadece terminale yazar."""
    ayar = current_app.config
    if not alici:
        return
    if not ayar["MAIL_AKTIF"]:
        print(f"\n--- [E-POSTA - test modu] ---\nKime: {alici}\nKonu: {konu}\n\n{metin}\n-----------------------------\n")
        return
    mesaj = EmailMessage()
    mesaj["From"] = ayar["MAIL_GONDEREN"]
    mesaj["To"] = alici
    mesaj["Subject"] = f"{ayar['SITE_ADI']} | {konu}"
    mesaj.set_content(metin)
    try:
        with smtplib.SMTP(ayar["MAIL_SUNUCU"], ayar["MAIL_PORT"], timeout=10) as sunucu:
            sunucu.starttls()
            sunucu.login(ayar["MAIL_KULLANICI"], ayar["MAIL_SIFRE"])
            sunucu.send_message(mesaj)
    except Exception as hata:  # e-posta hatası siteyi durdurmasın
        current_app.logger.warning("E-posta gönderilemedi: %s", hata)


def kullaniciya_eposta(kullanici_id, konu, metin):
    """Kullanıcının kayıtlı e-posta adresine e-posta gönderir."""
    kullanici = db.tek("SELECT email, ad_soyad FROM kullanicilar WHERE id = %s", (kullanici_id,))
    if kullanici:
        eposta_gonder(kullanici["email"], konu, f"Merhaba {kullanici['ad_soyad']},\n\n{metin}\n\nMini Yuva")


ISLEM_TURLERI = ("ekleme", "guncelleme", "silme", "onay", "diger")


def islem_kaydet(islem, detay="", tur="diger", barinak_id=None):
    """
    Adminin yaptığı işlemi işlem geçmişine (islem_kayitlari tablosu) yazar.
    tur       : ekleme / guncelleme / silme / onay / diger  (log ekranında filtrelenir)
    barinak_id: işlemin ilgili olduğu barınak. Verilmezse barınak admininin kendi barınağı yazılır.
    """
    kullanici = getattr(g, "kullanici", None)
    kullanici_id = kullanici["id"] if kullanici else None
    if barinak_id is None and kullanici and kullanici["rol"] == "barinak_admin":
        barinak_id = kullanici["barinak_id"]
    db.calistir(
        "INSERT INTO islem_kayitlari (kullanici_id, islem, detay, tur, barinak_id) VALUES (%s, %s, %s, %s, %s)",
        (kullanici_id, islem[:100], (detay or "")[:255], tur if tur in ISLEM_TURLERI else "diger", barinak_id),
    )
