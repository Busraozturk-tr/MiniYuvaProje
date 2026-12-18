"""
ADMİN: GEÇİCİ YUVA VE GÖNÜLLÜ BAŞVURULARI (sadece baş admin)
============================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/gonullu.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/gecici-yuva                     gecici_yuva()  ->  (yönlendirme/dosya)
    /admin/gonullu                         gonullu()  ->  (yönlendirme/dosya)
    /admin/basvuru/<tip>/<int:basvuru_id>  islem()  ->  (form işlemi)
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import bildir, islem_kaydet
from app.yardimcilar.guvenlik import bas_admin_gerekli


admin_gy_bp = Blueprint("admin_gy", __name__, url_prefix="/admin")


# ======================================================================
# ADMİN: GEÇİCİ YUVA VE GÖNÜLLÜ BAŞVURULARI
# ======================================================================


# /admin/gecici-yuva   geçici yuva başvuruları
# /admin/gonullu       gönüllü başvuruları
# Her ikisinde de: onayla / reddet + admin notu, kullanıcıya bildirim gider.


TABLOLAR = {"gecici": ("gecici_yuva_basvurulari", "Geçici yuva"), "gonullu": ("gonullu_basvurulari", "Gönüllü")}


@admin_gy_bp.before_request
def _yetki():
    """Bu bölümün yönetimi sadece baş admin içindir (barınak adminleri göremez)."""
    return bas_admin_gerekli(lambda: None)()


def _liste(tip):
    """Geçici yuva ve gönüllü sayfaları aynı şablonu kullanır; bu fonksiyon ortak listeyi hazırlar."""
    tablo, baslik = TABLOLAR[tip]
    durum = request.args.get("durum", "beklemede")
    kosul, p = ("b.durum = %s", (durum,)) if durum in ("beklemede", "onaylandi", "reddedildi") else ("1 = 1", ())
    basvurular = db.hepsi(f"SELECT b.*, k.ad_soyad, k.email, k.telefon, k.sehir FROM {tablo} b "
                          f"JOIN kullanicilar k ON k.id = b.kullanici_id WHERE {kosul} ORDER BY b.id DESC", p)
    return render_template("admin/gonullu_basvurulari.html", tip=tip, baslik=baslik, basvurular=basvurular, durum=durum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/gecici-yuva  [GET]
# ----------------------------------------------------------------------
@admin_gy_bp.route("/gecici-yuva")
def gecici_yuva():
    """Geçici yuva başvuruları sayfası."""
    return _liste("gecici")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/gonullu  [GET]
# ----------------------------------------------------------------------
@admin_gy_bp.route("/gonullu")
def gonullu():
    """Gönüllü başvuruları sayfası."""
    return _liste("gonullu")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvuru/<tip>/<int:basvuru_id>  [POST]
# ----------------------------------------------------------------------
@admin_gy_bp.route("/basvuru/<tip>/<int:basvuru_id>", methods=["POST"])
def islem(tip, basvuru_id):
    """Geçici yuva / gönüllü başvurusunun durumunu değiştirir (onayla, reddet...)."""
    if tip not in TABLOLAR:
        abort(404)
    tablo, baslik = TABLOLAR[tip]
    b = db.tek(f"SELECT * FROM {tablo} WHERE id = %s", (basvuru_id,))
    if not b:
        abort(404)
    durum = request.form.get("durum")
    if durum not in ("beklemede", "onaylandi", "reddedildi"):
        abort(400)
    db.calistir(f"UPDATE {tablo} SET durum = %s, admin_notu = %s WHERE id = %s",
                (durum, request.form.get("admin_notu", "").strip(), basvuru_id))
    if durum != "beklemede":
        sonuc = "onaylandı, sizinle iletişime geçeceğiz" if durum == "onaylandi" else "bu kez olumsuz sonuçlandı"
        bildir(b["kullanici_id"], f"{baslik} başvurunuz {sonuc}", url_for("panel.ozet"))
    islem_kaydet(f"{baslik} başvurusu: {durum}", f"#{basvuru_id}")
    flash("Başvuru güncellendi.", "basari")
    return redirect(url_for("admin_gy.gecici_yuva" if tip == "gecici" else "admin_gy.gonullu"))
