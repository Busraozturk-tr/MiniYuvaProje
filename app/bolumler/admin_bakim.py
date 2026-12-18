"""
ADMİN: BAKIM YAZILARI VE IRK SAYFALARI (sadece baş admin)
=========================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/bakim.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/bakim/                      admin_liste()  ->  templates/admin/bakim_yazilari.html
    /admin/bakim/yeni                  form()  ->  templates/admin/bakim_yazisi_formu.html
    /admin/bakim/<int:yazi_id>         form()  ->  templates/admin/bakim_yazisi_formu.html
    /admin/bakim/<int:yazi_id>/sil     sil()  ->  (form işlemi)
    /admin/bakim/irklar                irklar()  ->  templates/admin/irk_sayfalari.html
    /admin/bakim/irk/yeni              irk_form()  ->  templates/admin/irk_formu.html
    /admin/bakim/irk/<int:irk_id>      irk_form()  ->  templates/admin/irk_formu.html
    /admin/bakim/irk/<int:irk_id>/sil  irk_sil()  ->  (form işlemi)
"""
from datetime import datetime
import re

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.bolumler.bakim_icerik import TURLER
from app.bolumler.bakim import FOTO_KONUMLARI, irk_fotosu
from app.yardimcilar.bildirim import islem_kaydet
from app.yardimcilar.dosya import DosyaHatasi, herkese_acik_sil, resim_kaydet
from app.yardimcilar.guvenlik import bas_admin_gerekli
from app.yardimcilar.sabitler import ETIKETLER


admin_bakim_bp = Blueprint("admin_bakim", __name__, url_prefix="/admin/bakim")


# ======================================================================
# ADMİN: BAKIM YAZILARI VE IRK SAYFALARI (/admin/bakim)
# ======================================================================


# Bakım rehberi yazılarını koda dokunmadan ekleyip düzenlemek için.
# Yazım kuralı: boş satır = yeni paragraf, "## " ile başlayan satır = ara başlık, "- " = madde.
# Irk sayfaları (Kedi > Tekir gibi) da buradan yönetilir: /admin/bakim/irklar


TR_HARFLER = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")


def slug_uret(baslik, haric_id=None):
    """'Kedilerde Beslenme' -> 'kedilerde-beslenme' (benzersiz)"""
    temel = re.sub(r"[^a-z0-9]+", "-", baslik.translate(TR_HARFLER).lower()).strip("-")[:150] or "yazi"
    slug, sayac = temel, 2
    while db.tek("SELECT id FROM bakim_yazilari WHERE slug = %s AND id <> %s", (slug, haric_id or 0)):
        slug = f"{temel}-{sayac}"
        sayac += 1
    return slug


@admin_bakim_bp.before_request
def _yetki():
    """Bu bölümün yönetimi sadece baş admin içindir (barınak adminleri göremez)."""
    return bas_admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/  [GET]
# HTML  : templates/admin/bakim_yazilari.html
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/", endpoint="liste")
def admin_liste():
    """Bakım rehberi yazılarının listesi."""
    yazilar = db.hepsi("SELECT * FROM bakim_yazilari ORDER BY kategori, id DESC")
    return render_template("admin/bakim_yazilari.html", yazilar=yazilar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/yeni  [GET, POST]
# ADRES: localhost/miniyuva/admin/bakim/<int:yazi_id>  [GET, POST]
# HTML  : templates/admin/bakim_yazisi_formu.html
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/yeni", methods=["GET", "POST"])
@admin_bakim_bp.route("/<int:yazi_id>", methods=["GET", "POST"])
def form(yazi_id=None):
    """Bakım yazısı ekleme (/yeni) ve düzenleme (/<id>) sayfası. GET formu gösterir, POST kaydeder."""
    yazi = None
    if yazi_id:
        yazi = db.tek("SELECT * FROM bakim_yazilari WHERE id = %s", (yazi_id,))
        if not yazi:
            abort(404)
    if request.method == "POST":
        f = request.form
        baslik, icerik = f.get("baslik", "").strip(), f.get("icerik", "").strip()
        if f.get("kategori") not in ETIKETLER["bakim_kategori"] or len(baslik) < 3 or len(icerik) < 20:
            flash("Kategori, başlık ve en az 20 karakterlik içerik zorunlu.", "hata")
            return render_template("admin/bakim_yazisi_formu.html", yazi=yazi, form=f)
        veri = (f["kategori"], baslik[:150], f.get("ozet", "").strip()[:255], icerik, 1 if f.get("yayinda") else 0)
        if yazi:
            db.calistir("UPDATE bakim_yazilari SET kategori = %s, baslik = %s, ozet = %s, icerik = %s, yayinda = %s, "
                        "slug = %s, guncelleme = %s WHERE id = %s",
                        veri + (slug_uret(baslik, yazi_id), datetime.now(), yazi_id))
            islem_kaydet("Bakım yazısı güncellendi", baslik)
        else:
            db.calistir("INSERT INTO bakim_yazilari (kategori, baslik, ozet, icerik, yayinda, slug) "
                        "VALUES (%s, %s, %s, %s, %s, %s)", veri + (slug_uret(baslik),))
            islem_kaydet("Bakım yazısı eklendi", baslik)
        flash("Yazı kaydedildi.", "basari")
        return redirect(url_for("admin_bakim.liste"))
    return render_template("admin/bakim_yazisi_formu.html", yazi=yazi, form=yazi or {"yayinda": 1})


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/<int:yazi_id>/sil  [POST]
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/<int:yazi_id>/sil", methods=["POST"])
def sil(yazi_id):
    """Bakım yazısını siler."""
    yazi = db.tek("SELECT baslik FROM bakim_yazilari WHERE id = %s", (yazi_id,))
    if yazi:
        db.calistir("DELETE FROM bakim_yazilari WHERE id = %s", (yazi_id,))
        islem_kaydet("Bakım yazısı silindi", yazi["baslik"])
        flash("Yazı silindi.", "bilgi")
    return redirect(url_for("admin_bakim.liste"))


# ---------------------------------------------------------------------------
# IRK SAYFALARI
# ---------------------------------------------------------------------------
IRK_ALANLARI = ("ad", "ozet", "koken", "omur", "agirlik", "tuy", "uygun")


def irk_slug_uret(ad, haric_id=None):
    """Irk adından adres üretir: "Van Kedisi" -> "van-kedisi". Aynısı varsa sonuna -2, -3 ekler."""
    temel = re.sub(r"[^a-z0-9]+", "-", ad.translate(TR_HARFLER).lower()).strip("-")[:110] or "irk"
    slug, sayac = temel, 2
    while db.tek("SELECT id FROM irklar WHERE slug = %s AND id <> %s", (slug, haric_id or 0)):
        slug = f"{temel}-{sayac}"
        sayac += 1
    return slug


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/irklar  [GET]
# HTML  : templates/admin/irk_sayfalari.html
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/irklar")
def irklar():
    """Irk/tür sayfalarının listesi (fotoğraf durumu ile birlikte)."""
    kayitlar = db.hepsi("SELECT * FROM irklar ORDER BY tur, sira, ad")
    for i in kayitlar:
        i["foto_yolu"] = irk_fotosu(i)
    return render_template("admin/irk_sayfalari.html", irklar=kayitlar, turler=TURLER)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/irk/yeni  [GET, POST]
# ADRES: localhost/miniyuva/admin/bakim/irk/<int:irk_id>  [GET, POST]
# HTML  : templates/admin/irk_formu.html
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/irk/yeni", methods=["GET", "POST"])
@admin_bakim_bp.route("/irk/<int:irk_id>", methods=["GET", "POST"])
def irk_form(irk_id=None):
    """Irk sayfası ekleme ve düzenleme. Fotoğraf yükleme ve fotoğraf konumu da buradan yapılır."""
    irk = None
    if irk_id:
        irk = db.tek("SELECT * FROM irklar WHERE id = %s", (irk_id,))
        if not irk:
            abort(404)
        irk["foto_yolu"] = irk_fotosu(irk)
    if request.method == "POST":
        f = request.form
        ad, icerik = f.get("ad", "").strip(), f.get("icerik", "").strip()
        if f.get("tur") not in TURLER or len(ad) < 2 or len(icerik) < 20:
            flash("Tür, ırk adı ve en az 20 karakterlik içerik zorunlu.", "hata")
            return render_template("admin/irk_formu.html", irk=irk, form=f, turler=TURLER,
                                       konumlar=FOTO_KONUMLARI, secili_konum=f.get("foto_konum", ""))

        foto = irk["foto"] if irk else None
        yeni_foto = request.files.get("foto")
        if yeni_foto and yeni_foto.filename:
            try:
                buyuk, kucuk = resim_kaydet(yeni_foto, "irklar")
            except DosyaHatasi as hata:
                flash(str(hata), "hata")
                return render_template("admin/irk_formu.html", irk=irk, form=f, turler=TURLER,
                                       konumlar=FOTO_KONUMLARI, secili_konum=f.get("foto_konum", ""))
            herkese_acik_sil(kucuk)  # ırk sayfasında sadece büyük fotoğraf kullanılır
            if foto:
                herkese_acik_sil(foto)
            foto = buyuk
        elif f.get("foto_kaldir") and foto:
            herkese_acik_sil(foto)
            foto = None

        degerler = [f.get(a, "").strip()[:255] or None for a in IRK_ALANLARI]
        degerler[0] = ad[:100]
        enerji = f.get("enerji") if f.get("enerji") in ("dusuk", "orta", "yuksek") else "orta"
        foto_konum = f.get("foto_konum") if f.get("foto_konum") in FOTO_KONUMLARI else None
        veri = (f["tur"], *degerler, enerji, icerik, foto, foto_konum, f.get("sira", 0, type=int),
                1 if f.get("yayinda") else 0)
        if irk:
            db.calistir("UPDATE irklar SET tur = %s, ad = %s, ozet = %s, koken = %s, omur = %s, agirlik = %s, tuy = %s, "
                        "uygun = %s, enerji = %s, icerik = %s, foto = %s, foto_konum = %s, sira = %s, yayinda = %s, slug = %s "
                        "WHERE id = %s",
                        veri + (irk_slug_uret(ad, irk_id), irk_id))
            islem_kaydet("Irk sayfası güncellendi", ad)
        else:
            db.calistir("INSERT INTO irklar (tur, ad, ozet, koken, omur, agirlik, tuy, uygun, enerji, icerik, foto, "
                        "foto_konum, sira, yayinda, slug) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        veri + (irk_slug_uret(ad),))
            islem_kaydet("Irk sayfası eklendi", ad)
        flash("Irk sayfası kaydedildi.", "basari")
        return redirect(url_for("admin_bakim.irklar"))
    return render_template("admin/irk_formu.html", irk=irk, form=irk or {"yayinda": 1, "enerji": "orta"},
                           turler=TURLER, konumlar=FOTO_KONUMLARI,
                           secili_konum=(irk or {}).get("foto_konum") or "")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bakim/irk/<int:irk_id>/sil  [POST]
# ----------------------------------------------------------------------
@admin_bakim_bp.route("/irk/<int:irk_id>/sil", methods=["POST"])
def irk_sil(irk_id):
    """Irk sayfasını ve yüklenmiş fotoğrafını siler."""
    irk = db.tek("SELECT ad, foto FROM irklar WHERE id = %s", (irk_id,))
    if irk:
        if irk["foto"]:
            herkese_acik_sil(irk["foto"])
        db.calistir("DELETE FROM irklar WHERE id = %s", (irk_id,))
        islem_kaydet("Irk sayfası silindi", irk["ad"])
        flash("Irk sayfası silindi.", "bilgi")
    return redirect(url_for("admin_bakim.irklar"))
