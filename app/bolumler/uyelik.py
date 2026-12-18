"""
ÜYELİK: ÜYE OL, GİRİŞ VE KULLANICI PANELİ
=========================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/uyelik.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /kayit                             kayit()  ->  templates/uyelik/uye_ol.html
    /giris                             giris()  ->  templates/uyelik/giris.html
    /cikis                             cikis()  ->  (form işlemi)
    /panel/                            ozet()  ->  templates/uyelik/panel_ozeti.html
    /panel/basvurularim                basvurularim()  ->  templates/uyelik/basvurularim.html
    /panel/sahiplendiklerim            sahiplendiklerim()  ->  templates/uyelik/sahiplendiklerim.html
    /panel/favorilerim                 favorilerim()  ->  templates/uyelik/favorilerim.html
    /panel/ilanlarim                   ilanlarim()  ->  templates/uyelik/ilanlarim.html
    /panel/bagislarim                  bagislarim()  ->  templates/uyelik/bagislarim.html
    /panel/bildirimler                 bildirimler()  ->  templates/uyelik/bildirimler.html
    /panel/bildirim/<int:bildirim_id>  bildirim_ac()  ->  (yönlendirme/dosya)
    /panel/profil                      profil()  ->  templates/uyelik/profil.html
"""
import re

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.bolumler.hayvanlar import HAYVAN_KART_SQL
from app.bolumler.sahiplenme_takibi import takipleri_hazirla
from app.bolumler.kayip import ILAN_KART_SQL
from app.yardimcilar.guvenlik import admin_mi, giris_engeli, giris_gerekli, guvenli_hedef



hesap_bp = Blueprint("hesap", __name__)

panel_bp = Blueprint("panel", __name__, url_prefix="/panel")



# ======================================================================
# ÜYE OL, GİRİŞ, ÇIKIŞ
# ======================================================================


# Üye olma, giriş ve çıkış. Şifreler veritabanında açık halde değil,
# hash'lenmiş (geri çevrilemez) halde saklanır.


EMAIL_KALIBI = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kayit  [GET, POST]
# HTML  : templates/uyelik/uye_ol.html
# ----------------------------------------------------------------------
@hesap_bp.route("/kayit", methods=["GET", "POST"])
def kayit():
    """Üye olma formu. POST: bilgileri kontrol eder, şifreyi şifreleyerek kaydeder ve giriş yaptırır."""
    if g.kullanici:
        return redirect(url_for("panel.ozet"))
    form = request.form
    if request.method == "POST":
        ad = form.get("ad_soyad", "").strip()
        email = form.get("email", "").strip().lower()
        telefon = form.get("telefon", "").strip()
        sehir = form.get("sehir", "")
        sifre = form.get("sifre", "")
        hatalar = []
        if len(ad) < 3:
            hatalar.append("Ad soyad en az 3 karakter olmalı.")
        if not EMAIL_KALIBI.match(email):
            hatalar.append("Geçerli bir e-posta adresi girin.")
        if len(sifre) < 8:
            hatalar.append("Şifre en az 8 karakter olmalı.")
        if sifre != form.get("sifre_tekrar", ""):
            hatalar.append("Şifreler eşleşmiyor.")
        if not form.get("kvkk"):
            hatalar.append("Devam etmek için KVKK aydınlatma metnini onaylamalısınız.")
        if not hatalar and db.tek("SELECT id FROM kullanicilar WHERE email = %s", (email,)):
            hatalar.append("Bu e-posta adresiyle zaten bir hesap var.")

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            yeni_id = db.calistir(
                "INSERT INTO kullanicilar (ad_soyad, email, telefon, sehir, sifre_hash, kvkk_onay) "
                "VALUES (%s, %s, %s, %s, %s, 1)",
                (ad, email, telefon, sehir, generate_password_hash(sifre)))
            session.clear()
            session["kullanici_id"] = yeni_id
            flash(f"Hoş geldiniz {ad}! Hesabınız oluşturuldu.", "basari")
            return redirect(url_for("panel.ozet"))
    return render_template("uyelik/uye_ol.html", form=form)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/giris  [GET, POST]
# HTML  : templates/uyelik/giris.html
# ----------------------------------------------------------------------
@hesap_bp.route("/giris", methods=["GET", "POST"])
def giris():
    """Üye giriş formu. Doğru e-posta ve şifrede kullanıcı oturuma (session) yazılır."""
    if g.kullanici:
        return redirect(url_for("panel.ozet"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        sifre = request.form.get("sifre", "")
        kullanici = db.tek("SELECT * FROM kullanicilar WHERE email = %s", (email,))
        if not kullanici or not check_password_hash(kullanici["sifre_hash"], sifre):
            flash("E-posta ya da şifre hatalı.", "hata")
        elif giris_engeli(kullanici):
            flash(giris_engeli(kullanici), "hata")
        else:
            session.clear()
            session["kullanici_id"] = kullanici["id"]
            flash(f"Tekrar hoş geldiniz, {kullanici['ad_soyad']}.", "basari")
            varsayilan = url_for("admin.ozet") if admin_mi(kullanici) else url_for("panel.ozet")
            return redirect(guvenli_hedef(request.args.get("sonraki"), varsayilan))
    return render_template("uyelik/giris.html")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/cikis  [POST]
# ----------------------------------------------------------------------
@hesap_bp.route("/cikis", methods=["POST"])
def cikis():
    """Oturumu kapatır."""
    session.clear()
    flash("Çıkış yaptınız.", "bilgi")
    return redirect(url_for("anasayfa.index"))


# ======================================================================
# KULLANICI PANELİ (/panel)
# ======================================================================


# /panel                  özet: yaklaşan takipler, son bildirimler
# /panel/basvurularim     sahiplenme başvuruları ve durumları
# /panel/sahiplendiklerim sahiplendiği hayvanlar ve takip süreci
# /panel/favorilerim      favori hayvanlar
# /panel/ilanlarim        kayıp/bulunan ilanları
# /panel/bagislarim       yaptığı bağışlar
# /panel/bildirimler      tüm bildirimler
# /panel/profil           bilgileri ve şifreyi güncelleme


def _sahiplendirmelerim():
    """Giriş yapan kullanıcının sahiplendiği hayvanları ve takip durumlarını getirir."""
    liste = db.hepsi(
        "SELECT s.*, h.ad AS hayvan_adi, "
        "(SELECT f.kucuk FROM hayvan_fotolari f WHERE f.hayvan_id = h.id ORDER BY f.kapak DESC, f.sira, f.id LIMIT 1) AS kapak "
        "FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id WHERE s.kullanici_id = %s "
        "ORDER BY s.id DESC", (g.kullanici["id"],))
    for s in liste:
        s["takipler"] = takipleri_hazirla(db.hepsi(
            "SELECT * FROM takipler WHERE sahiplendirme_id = %s ORDER BY hafta", (s["id"],)), s["durum"])
        s["tamamlanan"] = sum(1 for t in s["takipler"] if t["durum"] != "bekliyor")
    return liste


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/  [GET]
# HTML  : templates/uyelik/panel_ozeti.html
# ----------------------------------------------------------------------
@panel_bp.route("/")
@giris_gerekli
def ozet():
    """Kullanıcı paneli ana sayfası (özet)."""
    ben = g.kullanici["id"]
    sahiplendirmeler = [s for s in _sahiplendirmelerim() if s["durum"] == "takipte"]
    basvurular = db.hepsi(
        "SELECT b.*, h.ad AS hayvan_adi FROM basvurular b JOIN hayvanlar h ON h.id = b.hayvan_id "
        "WHERE b.kullanici_id = %s AND b.durum IN ('beklemede', 'inceleniyor') ORDER BY b.id DESC", (ben,))
    bildirimler = db.hepsi("SELECT * FROM bildirimler WHERE kullanici_id = %s ORDER BY id DESC LIMIT 5", (ben,))
    gecici = db.hepsi("SELECT * FROM gecici_yuva_basvurulari WHERE kullanici_id = %s ORDER BY id DESC", (ben,))
    gonullu = db.hepsi("SELECT * FROM gonullu_basvurulari WHERE kullanici_id = %s ORDER BY id DESC", (ben,))
    return render_template("uyelik/panel_ozeti.html", sahiplendirmeler=sahiplendirmeler, basvurular=basvurular,
                           bildirimler=bildirimler, gecici=gecici, gonullu=gonullu)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/basvurularim  [GET]
# HTML  : templates/uyelik/basvurularim.html
# ----------------------------------------------------------------------
@panel_bp.route("/basvurularim")
@giris_gerekli
def basvurularim():
    """Kullanıcının sahiplenme başvuruları."""
    basvurular = db.hepsi(
        "SELECT b.*, h.ad AS hayvan_adi, h.id AS hayvan_id FROM basvurular b JOIN hayvanlar h ON h.id = b.hayvan_id "
        "WHERE b.kullanici_id = %s ORDER BY b.id DESC", (g.kullanici["id"],))
    return render_template("uyelik/basvurularim.html", basvurular=basvurular)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/sahiplendiklerim  [GET]
# HTML  : templates/uyelik/sahiplendiklerim.html
# ----------------------------------------------------------------------
@panel_bp.route("/sahiplendiklerim")
@giris_gerekli
def sahiplendiklerim():
    """Kullanıcının sahiplendiği hayvanlar ve 1 aylık takip durumu."""
    return render_template("uyelik/sahiplendiklerim.html", sahiplendirmeler=_sahiplendirmelerim())


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/favorilerim  [GET]
# HTML  : templates/uyelik/favorilerim.html
# ----------------------------------------------------------------------
@panel_bp.route("/favorilerim")
@giris_gerekli
def favorilerim():
    """Kullanıcının favoriye eklediği hayvanlar."""
    hayvanlar = db.hepsi(HAYVAN_KART_SQL + " JOIN favoriler fv ON fv.hayvan_id = h.id "
                         "WHERE fv.kullanici_id = %s AND h.durum <> 'pasif' ORDER BY fv.olusturma DESC",
                         (g.kullanici["id"],))
    return render_template("uyelik/favorilerim.html", hayvanlar=hayvanlar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/ilanlarim  [GET]
# HTML  : templates/uyelik/ilanlarim.html
# ----------------------------------------------------------------------
@panel_bp.route("/ilanlarim")
@giris_gerekli
def ilanlarim():
    """Kullanıcının kayıp/bulunan ilanları."""
    ilanlar = db.hepsi(ILAN_KART_SQL + " WHERE i.kullanici_id = %s ORDER BY i.id DESC", (g.kullanici["id"],))
    return render_template("uyelik/ilanlarim.html", ilanlar=ilanlar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/bagislarim  [GET]
# HTML  : templates/uyelik/bagislarim.html
# ----------------------------------------------------------------------
@panel_bp.route("/bagislarim")
@giris_gerekli
def bagislarim():
    """Kullanıcının gönderdiği bağış bildirimleri (kontrol bekleyenler dahil)."""
    bagislar = db.hepsi("SELECT b.*, br.ad AS barinak_adi FROM bagislar b LEFT JOIN barinaklar br ON br.id = b.barinak_id "
                        "WHERE b.kullanici_id = %s AND b.durum IN ('odendi', 'beklemede') ORDER BY b.id DESC",
                        (g.kullanici["id"],))
    toplam = sum(float(b["tutar"]) for b in bagislar if b["durum"] == "odendi")
    return render_template("uyelik/bagislarim.html", bagislar=bagislar, toplam=toplam)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/bildirimler  [GET, POST]
# HTML  : templates/uyelik/bildirimler.html
# ----------------------------------------------------------------------
@panel_bp.route("/bildirimler", methods=["GET", "POST"])
@giris_gerekli
def bildirimler():
    """Bildirimler sayfası. POST ile hepsi okundu yapılır."""
    if request.method == "POST":
        db.calistir("UPDATE bildirimler SET okundu = 1 WHERE kullanici_id = %s", (g.kullanici["id"],))
        return redirect(url_for("panel.bildirimler"))
    liste = db.hepsi("SELECT * FROM bildirimler WHERE kullanici_id = %s ORDER BY id DESC LIMIT 100",
                     (g.kullanici["id"],))
    return render_template("uyelik/bildirimler.html", bildirimler=liste)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/bildirim/<int:bildirim_id>  [GET]
# ----------------------------------------------------------------------
@panel_bp.route("/bildirim/<int:bildirim_id>")
@giris_gerekli
def bildirim_ac(bildirim_id):
    """Bildirime tıklanınca okundu yapar ve ilgili sayfaya yönlendirir."""
    b = db.tek("SELECT * FROM bildirimler WHERE id = %s AND kullanici_id = %s", (bildirim_id, g.kullanici["id"]))
    if not b:
        abort(404)
    db.calistir("UPDATE bildirimler SET okundu = 1 WHERE id = %s", (bildirim_id,))
    return redirect(b["link"] if b["link"] and b["link"].startswith("/") else url_for("panel.bildirimler"))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/panel/profil  [GET, POST]
# HTML  : templates/uyelik/profil.html
# ----------------------------------------------------------------------
@panel_bp.route("/profil", methods=["GET", "POST"])
@giris_gerekli
def profil():
    """Profil sayfası: bilgileri ve şifreyi değiştirme."""
    if request.method == "POST":
        f = request.form
        if f.get("islem") == "bilgi":
            ad = f.get("ad_soyad", "").strip()
            if len(ad) < 3:
                flash("Ad soyad en az 3 karakter olmalı.", "hata")
            else:
                db.calistir("UPDATE kullanicilar SET ad_soyad = %s, telefon = %s, sehir = %s WHERE id = %s",
                            (ad, f.get("telefon", "").strip()[:20], f.get("sehir", ""), g.kullanici["id"]))
                flash("Bilgileriniz güncellendi.", "basari")
        elif f.get("islem") == "sifre":
            if not check_password_hash(g.kullanici["sifre_hash"], f.get("mevcut", "")):
                flash("Mevcut şifreniz hatalı.", "hata")
            elif len(f.get("yeni", "")) < 8:
                flash("Yeni şifre en az 8 karakter olmalı.", "hata")
            elif f.get("yeni") != f.get("yeni_tekrar"):
                flash("Yeni şifreler eşleşmiyor.", "hata")
            else:
                db.calistir("UPDATE kullanicilar SET sifre_hash = %s WHERE id = %s",
                            (generate_password_hash(f["yeni"]), g.kullanici["id"]))
                flash("Şifreniz değiştirildi.", "basari")
        return redirect(url_for("panel.profil"))
    return render_template("uyelik/profil.html")
