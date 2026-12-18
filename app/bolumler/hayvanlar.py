"""
HAYVANLAR: SAHİPLENDİRİLECEK HAYVANLARIN LİSTESİ VE HAYVAN SAYFASI
==================================================================
Liste ve filtreler (barınak, tür, yaş...), hayvanın detay sayfası, favorilere ekleme.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /hayvanlar/                        liste()  ->  templates/hayvanlar/hayvan_listesi.html
    /hayvanlar/<int:hayvan_id>         detay()  ->  templates/hayvanlar/hayvan_detayi.html
    /hayvanlar/<int:hayvan_id>/favori  favori()  ->  (form işlemi)
"""
from datetime import date, timedelta

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.guvenlik import admin_mi, giris_gerekli, guvenli_hedef
from app.yardimcilar.sabitler import YAS_GRUPLARI
from app.yardimcilar.sablon_araclari import sayfala


hayvanlar_bp = Blueprint("hayvanlar", __name__, url_prefix="/hayvanlar")


# ======================================================================
# HAYVAN LİSTESİ VE HAYVAN SAYFASI (/hayvanlar)
# ======================================================================


# - Sahiplendirilecek hayvanların listesi ve filtreleme (barınağa göre filtre dahil)
# - Hayvan detay sayfası (fotoğraf galerisi, sağlık kayıtları, hangi barınakta olduğu)
# - Favorilere ekleme / çıkarma


# Hayvan kartları için ortak sorgu: kapak fotoğrafını ve hayvanın BARINAĞINI da getirir.
# (h = hayvanlar, br = barinaklar)
HAYVAN_KART_SQL = """
    SELECT h.*, br.ad AS barinak_adi, br.sehir AS barinak_sehir,
           (SELECT f.kucuk FROM hayvan_fotolari f WHERE f.hayvan_id = h.id
            ORDER BY f.kapak DESC, f.sira, f.id LIMIT 1) AS kapak
    FROM hayvanlar h
    LEFT JOIN barinaklar br ON br.id = h.barinak_id
"""

# Sitede sadece AKTİF barınakların hayvanları görünür (pasif / onaylanmamış barınaklarınki gizlenir)
AKTIF_BARINAK = "(br.id IS NULL OR br.durum = 'aktif')"


def aktif_barinaklar():
    """Filtre listeleri için aktif barınaklar (ad sırasıyla)."""
    return db.hepsi("SELECT id, ad, sehir FROM barinaklar WHERE durum = 'aktif' ORDER BY ad")


def uzun_bekleyenler(adet=4):
    """Barınakta en uzun süredir yuva bekleyen hayvanlar."""
    from flask import current_app
    sinir = date.today() - timedelta(days=current_app.config["UZUN_BEKLEYEN_GUN"])
    return db.hepsi(
        HAYVAN_KART_SQL + f" WHERE h.durum = 'musait' AND h.barinaga_gelis <= %s AND {AKTIF_BARINAK} "
        "ORDER BY h.barinaga_gelis ASC LIMIT %s", (sinir, adet))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/hayvanlar/  [GET]
# HTML  : templates/hayvanlar/hayvan_listesi.html
# ----------------------------------------------------------------------
@hayvanlar_bp.route("/")
def liste():
    """Sahiplendirilecek hayvanlar sayfası (barınak, tür, cinsiyet, yaş, boyut, durum filtreleri ve sıralama ile)."""
    secim = {
        "barinak": request.args.get("barinak", ""),
        "tur": request.args.get("tur", ""),
        "cinsiyet": request.args.get("cinsiyet", ""),
        "yas": request.args.get("yas", ""),
        "boyut": request.args.get("boyut", ""),
        "durum": request.args.get("durum", ""),
        "sirala": request.args.get("sirala", "yeni"),
    }
    kosullar, parametreler = [AKTIF_BARINAK], []

    if secim["barinak"].isdigit():  # barınak adına göre filtre (listeden seçilir, id gönderilir)
        kosullar.append("h.barinak_id = %s")
        parametreler.append(int(secim["barinak"]))
    if secim["durum"] == "sahiplenildi":
        kosullar.append("h.durum = 'sahiplenildi'")
    else:
        kosullar.append("h.durum IN ('musait', 'surecte')")
    for alan in ("tur", "cinsiyet", "boyut"):
        if secim[alan]:
            kosullar.append(f"h.{alan} = %s")
            parametreler.append(secim[alan])
    if secim["yas"] in YAS_GRUPLARI:
        _, alt, ust = YAS_GRUPLARI[secim["yas"]]
        kosullar.append("h.yas_ay BETWEEN %s AND %s")
        parametreler += [alt, ust]

    siralama = {
        "yeni": "h.olusturma DESC",
        "uzun": "h.barinaga_gelis ASC",
        "genc": "h.yas_ay ASC",
    }.get(secim["sirala"], "h.olusturma DESC")

    sql = HAYVAN_KART_SQL + " WHERE " + " AND ".join(kosullar) + f" ORDER BY {siralama}, h.id DESC"
    sayfa = sayfala(db, sql, parametreler, request.args.get("sayfa", 1, type=int))

    favoriler = set()
    if g.kullanici:
        favoriler = {f["hayvan_id"] for f in db.hepsi(
            "SELECT hayvan_id FROM favoriler WHERE kullanici_id = %s", (g.kullanici["id"],))}

    barinaklar = aktif_barinaklar()
    secili_barinak = next((b for b in barinaklar if str(b["id"]) == secim["barinak"]), None)
    return render_template("hayvanlar/hayvan_listesi.html", sayfa=sayfa, secim=secim, favoriler=favoriler,
                  barinaklar=barinaklar, secili_barinak=secili_barinak)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/hayvanlar/<int:hayvan_id>  [GET]
# HTML  : templates/hayvanlar/hayvan_detayi.html
# ----------------------------------------------------------------------
@hayvanlar_bp.route("/<int:hayvan_id>")
def detay(hayvan_id):
    """Tek bir hayvanın sayfası: fotoğraflar, bilgiler, sağlık kayıtları, başvuru butonu."""
    hayvan = db.tek("SELECT h.*, br.ad AS barinak_adi, br.sehir AS barinak_sehir, br.adres AS barinak_adres, "
                    "br.telefon AS barinak_telefon, br.durum AS barinak_durum, br.iban AS barinak_iban "
                    "FROM hayvanlar h LEFT JOIN barinaklar br ON br.id = h.barinak_id WHERE h.id = %s", (hayvan_id,))
    gizli = hayvan and (hayvan["durum"] == "pasif" or (hayvan["barinak_durum"] or "aktif") != "aktif")
    if not hayvan or (gizli and not admin_mi()):
        abort(404)

    fotolar = db.hepsi(
        "SELECT * FROM hayvan_fotolari WHERE hayvan_id = %s ORDER BY kapak DESC, sira, id", (hayvan_id,))
    secili_id = request.args.get("foto", type=int)
    secili = next((f for f in fotolar if f["id"] == secili_id), fotolar[0] if fotolar else None)

    saglik = db.hepsi(
        "SELECT * FROM saglik_kayitlari WHERE hayvan_id = %s ORDER BY tarih DESC", (hayvan_id,))
    bekleyen_basvuru = db.deger(
        "SELECT COUNT(*) AS adet FROM basvurular WHERE hayvan_id = %s AND durum IN ('beklemede', 'inceleniyor')",
        (hayvan_id,)) or 0

    favori = False
    benim_basvurum = None
    if g.kullanici:
        favori = db.tek("SELECT 1 AS var FROM favoriler WHERE kullanici_id = %s AND hayvan_id = %s",
                        (g.kullanici["id"], hayvan_id)) is not None
        benim_basvurum = db.tek(
            "SELECT * FROM basvurular WHERE kullanici_id = %s AND hayvan_id = %s "
            "ORDER BY id DESC LIMIT 1", (g.kullanici["id"], hayvan_id))

    return render_template("hayvanlar/hayvan_detayi.html", hayvan=hayvan, fotolar=fotolar, secili=secili,
                           saglik=saglik, bekleyen_basvuru=bekleyen_basvuru, favori=favori,
                           benim_basvurum=benim_basvurum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/hayvanlar/<int:hayvan_id>/favori  [POST]
# ----------------------------------------------------------------------
@hayvanlar_bp.route("/<int:hayvan_id>/favori", methods=["POST"])
@giris_gerekli
def favori(hayvan_id):
    """Hayvanı favorilere ekler ya da favorilerden çıkarır."""
    if not db.tek("SELECT id FROM hayvanlar WHERE id = %s", (hayvan_id,)):
        abort(404)
    var = db.tek("SELECT 1 AS var FROM favoriler WHERE kullanici_id = %s AND hayvan_id = %s",
                 (g.kullanici["id"], hayvan_id))
    if var:
        db.calistir("DELETE FROM favoriler WHERE kullanici_id = %s AND hayvan_id = %s",
                    (g.kullanici["id"], hayvan_id))
        flash("Favorilerden çıkarıldı.", "bilgi")
    else:
        db.calistir("INSERT INTO favoriler (kullanici_id, hayvan_id) VALUES (%s, %s)",
                    (g.kullanici["id"], hayvan_id))
        flash("Favorilere eklendi.", "basari")
    return redirect(guvenli_hedef(request.form.get("geri"), url_for("hayvanlar.detay", hayvan_id=hayvan_id)))
