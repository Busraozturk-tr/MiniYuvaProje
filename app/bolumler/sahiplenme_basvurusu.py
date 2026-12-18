"""
SAHİPLENME BAŞVURUSU (üye tarafı)
=================================
Üyenin bir hayvan için doldurduğu başvuru formu ve başvuruyu iptal etmesi.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /basvuru/<int:hayvan_id>         form()  ->  templates/hayvanlar/basvuru_formu.html
    /basvuru/<int:basvuru_id>/iptal  iptal()  ->  (form işlemi)
"""
from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import adminlere_bildir, kullaniciya_eposta
from app.yardimcilar.guvenlik import giris_gerekli
from app.yardimcilar.sabitler import ETIKETLER


basvuru_bp = Blueprint("basvuru", __name__, url_prefix="/basvuru")


# ======================================================================
# SAHİPLENME BAŞVURUSU (/basvuru)
# ======================================================================


# Kullanıcı bir hayvan için başvuru formu doldurur. Başvuru admin
# panelinde değerlendirilir.
# Kullanıcı başvurularının durumunu /panel/basvurularim sayfasından görür.


AKTIF_DURUMLAR = ("beklemede", "inceleniyor")


def hayvan_durumunu_guncelle(hayvan_id):
    """Aktif başvuru varsa hayvanı 'başvuru sürecinde', yoksa 'yuva arıyor' yapar."""
    hayvan = db.tek("SELECT durum FROM hayvanlar WHERE id = %s", (hayvan_id,))
    if not hayvan or hayvan["durum"] not in ("musait", "surecte"):
        return
    aktif = db.deger("SELECT COUNT(*) AS adet FROM basvurular WHERE hayvan_id = %s "
                     "AND durum IN ('beklemede', 'inceleniyor')", (hayvan_id,)) or 0
    db.calistir("UPDATE hayvanlar SET durum = %s WHERE id = %s",
                ("surecte" if aktif else "musait", hayvan_id))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/basvuru/<int:hayvan_id>  [GET, POST]
# HTML  : templates/hayvanlar/basvuru_formu.html
# ----------------------------------------------------------------------
@basvuru_bp.route("/<int:hayvan_id>", methods=["GET", "POST"])
@giris_gerekli
def form(hayvan_id):
    """Sahiplenme başvuru formu. GET formu gösterir, POST başvuruyu kaydeder ve adminlere bildirir."""
    hayvan = db.tek("SELECT * FROM hayvanlar WHERE id = %s", (hayvan_id,))
    if not hayvan:
        abort(404)
    if hayvan["durum"] not in ("musait", "surecte"):
        flash(f"{hayvan['ad']} şu anda başvuruya açık değil.", "uyari")
        return redirect(url_for("hayvanlar.detay", hayvan_id=hayvan_id))

    onceki = db.tek("SELECT id FROM basvurular WHERE kullanici_id = %s AND hayvan_id = %s "
                    "AND durum IN ('beklemede', 'inceleniyor')", (g.kullanici["id"], hayvan_id))
    if onceki:
        flash("Bu hayvan için zaten değerlendirmede olan bir başvurunuz var.", "bilgi")
        return redirect(url_for("panel.basvurularim"))

    f = request.form
    if request.method == "POST":
        hatalar = []
        if f.get("ev_tipi") not in ETIKETLER["ev_tipi"]:
            hatalar.append("Ev tipini seçin.")
        if f.get("ev_sahibi_izni") not in ETIKETLER["ev_sahibi_izni"]:
            hatalar.append("Ev sahibi iznini belirtin.")
        if len(f.get("evdekiler", "").strip()) < 3:
            hatalar.append("Evde kimlerin yaşadığını yazın.")
        if len(f.get("calisma_duzeni", "").strip()) < 3:
            hatalar.append("Çalışma düzeninizi ve hayvanın evde yalnız kalacağı süreyi yazın.")
        if len(f.get("neden", "").strip()) < 30:
            hatalar.append("Neden sahiplenmek istediğinizi en az 30 karakterle anlatın.")
        if not f.get("kvkk"):
            hatalar.append("Kişisel verilerinizin işlenmesine onay vermelisiniz.")
        if not f.get("taahhut"):
            hatalar.append("1 aylık takip sürecini kabul etmelisiniz.")

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            basvuru_id = db.calistir(
                "INSERT INTO basvurular (kullanici_id, hayvan_id, ev_tipi, ev_sahibi_izni, evdekiler, "
                "cocuk_var, diger_hayvan, deneyim, calisma_duzeni, neden, kvkk_onay, guncelleme) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1, %s)",
                (g.kullanici["id"], hayvan_id, f["ev_tipi"], f["ev_sahibi_izni"],
                 f["evdekiler"].strip()[:255], 1 if f.get("cocuk_var") else 0,
                 f.get("diger_hayvan", "").strip()[:255], f.get("deneyim", "").strip(),
                 f["calisma_duzeni"].strip()[:255], f["neden"].strip(), datetime.now()))
            hayvan_durumunu_guncelle(hayvan_id)
            # Baş adminlere ve hayvanın barınağının adminlerine bildirim
            adminlere_bildir(f"{hayvan['ad']} için yeni sahiplenme başvurusu",
                             url_for("admin_basvuru.detay", basvuru_id=basvuru_id), hayvan["barinak_id"])
            kullaniciya_eposta(g.kullanici["id"], "Başvurunuz alındı",
                               f"{hayvan['ad']} için başvurunuz bize ulaştı. Başvurunuzun durumunu "
                               f"panelinizden takip edebilirsiniz.")
            flash("Başvurunuz alındı! Durumunu bu sayfadan takip edebilirsiniz.", "basari")
            return redirect(url_for("panel.basvurularim"))

    return render_template("hayvanlar/basvuru_formu.html", hayvan=hayvan, form=f)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/basvuru/<int:basvuru_id>/iptal  [POST]
# ----------------------------------------------------------------------
@basvuru_bp.route("/<int:basvuru_id>/iptal", methods=["POST"])
@giris_gerekli
def iptal(basvuru_id):
    """Kullanıcı kendi başvurusunu iptal eder (sadece sonuçlanmamış başvurular)."""
    basvuru = db.tek("SELECT * FROM basvurular WHERE id = %s AND kullanici_id = %s",
                     (basvuru_id, g.kullanici["id"]))
    if not basvuru:
        abort(404)
    if basvuru["durum"] in AKTIF_DURUMLAR:
        db.calistir("UPDATE basvurular SET durum = 'iptal', guncelleme = %s WHERE id = %s",
                    (datetime.now(), basvuru_id))
        hayvan_durumunu_guncelle(basvuru["hayvan_id"])
        flash("Başvurunuz iptal edildi.", "bilgi")
    return redirect(url_for("panel.basvurularim"))
