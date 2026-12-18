"""
ANA SAYFA VE BİLGİ SAYFALARI
============================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/anasayfa.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /                    index()  ->  templates/anasayfa/ana_sayfa.html
    /hakkimizda          hakkimizda()  ->  templates/anasayfa/hakkimizda.html
    /sss                 sss()  ->  templates/anasayfa/sss.html
    /sahiplenme-rehberi  sahiplenme_rehberi()  ->  templates/anasayfa/sahiplenme_rehberi.html
    /kvkk                kvkk()  ->  templates/anasayfa/kvkk.html
    /mutlu-sonlar        mutlu_sonlar()  ->  templates/anasayfa/mutlu_sonlar.html
    /tema                tema()  ->  sayfa yok; gece/gündüz modunu değiştirip geri döner
"""
from datetime import date, timedelta

from urllib.parse import urlparse

from flask import Blueprint, current_app, make_response, redirect, render_template, request, url_for

from app import db
from app.bolumler.bagis import aylik_durum
from app.bolumler.hayvanlar import AKTIF_BARINAK, HAYVAN_KART_SQL, uzun_bekleyenler



anasayfa_bp = Blueprint("anasayfa", __name__)



# ======================================================================
# ANA SAYFA VE BİLGİ SAYFALARI
# ======================================================================


# /                    ana sayfa
# /hakkimizda          hakkımızda
# /sss                 sıkça sorulan sorular
# /sahiplenme-rehberi  sahiplenme süreci nasıl işler
# /kvkk                KVKK aydınlatma metni
# /mutlu-sonlar        takibi tamamlanan sahiplendirmelerden hikayeler


MUTLU_SON_SQL = """
    SELECT s.id, s.hikaye, s.tamamlanma, h.ad AS hayvan_adi, h.tur, k.ad_soyad,
           (SELECT f.kucuk FROM hayvan_fotolari f WHERE f.hayvan_id = h.id
            ORDER BY f.kapak DESC, f.sira, f.id LIMIT 1) AS kapak
    FROM sahiplendirmeler s
    JOIN hayvanlar h ON h.id = s.hayvan_id
    JOIN kullanicilar k ON k.id = s.kullanici_id
    WHERE s.mutlu_son = 1
    ORDER BY s.tamamlanma DESC
"""


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/  [GET]
# HTML  : templates/anasayfa/ana_sayfa.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/")
def index():
    """Ana sayfa: yeni gelenler, uzun süredir bekleyenler, bağış hedefleri, kayıp ilanları, bakım yazıları."""
    yeni_gelenler = db.hepsi(HAYVAN_KART_SQL + f" WHERE h.durum IN ('musait', 'surecte') AND {AKTIF_BARINAK} "
                             "ORDER BY h.olusturma DESC LIMIT 8")
    sinir = date.today() - timedelta(days=current_app.config["KAYIP_ILAN_GUN"])
    kayiplar = db.hepsi(
        "SELECT i.*, (SELECT kf.kucuk FROM kayip_fotolari kf WHERE kf.ilan_id = i.id "
        "ORDER BY kf.id LIMIT 1) AS kapak FROM kayip_ilanlari i "
        "WHERE i.durum = 'yayinda' AND i.guncelleme >= %s ORDER BY i.olusturma DESC LIMIT 4", (sinir,))
    istatistik = {
        "yuva_arayan": db.deger("SELECT COUNT(*) AS adet FROM hayvanlar WHERE durum IN ('musait', 'surecte')") or 0,
        "sahiplenilen": db.deger("SELECT COUNT(*) AS adet FROM hayvanlar WHERE durum = 'sahiplenildi'") or 0,
        "kavusan": db.deger("SELECT COUNT(*) AS adet FROM kayip_ilanlari WHERE durum = 'kavustu'") or 0,
    }
    # Karşılama alanındaki kemerli çerçeveler için en yeni 3 hayvanın büyük fotoğrafı
    vitrin = db.hepsi(
        "SELECT h.id, h.ad, (SELECT f.dosya FROM hayvan_fotolari f WHERE f.hayvan_id = h.id "
        "ORDER BY f.kapak DESC, f.sira, f.id LIMIT 1) AS foto FROM hayvanlar h "
        "WHERE h.durum IN ('musait', 'surecte') ORDER BY h.olusturma DESC LIMIT 6")
    vitrin = [v for v in vitrin if v["foto"]][:3]
    # Kategori kutuları: her türde kaç dost yuva bekliyor
    tur_sayilari = {r["tur"]: r["adet"] for r in db.hepsi(
        "SELECT tur, COUNT(*) AS adet FROM hayvanlar WHERE durum IN ('musait', 'surecte') GROUP BY tur")}
    bakim_yazilari = db.hepsi("SELECT baslik, slug, ozet, kategori FROM bakim_yazilari WHERE yayinda = 1 "
                              "ORDER BY olusturma DESC LIMIT 3")
    forum_konulari = db.hepsi(
        "SELECT k.id, k.baslik, k.kategori, u.ad_soyad, "
        "(SELECT COUNT(*) FROM forum_yorumlari y WHERE y.konu_id = k.id) AS yorum_sayisi "
        "FROM forum_konulari k JOIN kullanicilar u ON u.id = k.kullanici_id ORDER BY k.son_hareket DESC LIMIT 4")
    return render_template("anasayfa/ana_sayfa.html", uzun_bekleyenler=uzun_bekleyenler(6), vitrin=vitrin,
                           tur_sayilari=tur_sayilari, bakim_yazilari=bakim_yazilari, forum_konulari=forum_konulari,
                           yeni_gelenler=yeni_gelenler, kayiplar=kayiplar, istatistik=istatistik,
                           bagis_durumlari=aylik_durum(),
                           mutlu_sonlar=db.hepsi(MUTLU_SON_SQL + " LIMIT 3"))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/hakkimizda  [GET]
# HTML  : templates/anasayfa/hakkimizda.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/hakkimizda")
def hakkimizda():
    """Hakkımızda sayfası (sabit metin)."""
    return render_template("anasayfa/hakkimizda.html")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/sss  [GET]
# HTML  : templates/anasayfa/sss.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/sss")
def sss():
    """Sıkça sorulan sorular sayfası (sabit metin)."""
    return render_template("anasayfa/sss.html")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/sahiplenme-rehberi  [GET]
# HTML  : templates/anasayfa/sahiplenme_rehberi.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/sahiplenme-rehberi")
def sahiplenme_rehberi():
    """Sahiplenme süreci nasıl işler? Adım adım anlatan sayfa."""
    return render_template("anasayfa/sahiplenme_rehberi.html")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kvkk  [GET]
# HTML  : templates/anasayfa/kvkk.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/kvkk")
def kvkk():
    """KVKK aydınlatma metni sayfası."""
    return render_template("anasayfa/kvkk.html")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/mutlu-sonlar  [GET]
# HTML  : templates/anasayfa/mutlu_sonlar.html
# ----------------------------------------------------------------------
@anasayfa_bp.route("/mutlu-sonlar")
def mutlu_sonlar():
    """Takip süreci başarıyla biten sahiplendirmelerin hikayeleri."""
    return render_template("anasayfa/mutlu_sonlar.html", hikayeler=db.hepsi(MUTLU_SON_SQL))

# ---------------------------------------------------------------------------
# GECE MODU: JavaScript yok. Üstteki ay/güneş simgesi bu adrese gider;
# tercih "tema" çerezine yazılır ve kullanıcı geldiği sayfaya geri döner.
# base.html, <html data-tema="..."> ile bu çerezi okur; renkler temel.css'te.
# ---------------------------------------------------------------------------
@anasayfa_bp.route("/tema")
def tema():
    yeni = "acik" if request.cookies.get("tema") == "koyu" else "koyu"
    # Geri dönülecek yer: sadece aynı sitedeki yol (başka siteye yönlendirme olmasın)
    onceki = urlparse(request.referrer or "")
    hedef = (onceki.path + ("?" + onceki.query if onceki.query else "")) if onceki.path.startswith("/") and not onceki.path.startswith("//") else url_for("anasayfa.index")
    yanit = make_response(redirect(hedef))
    yanit.set_cookie("tema", yeni, max_age=60 * 60 * 24 * 365, samesite="Lax")
    return yanit
