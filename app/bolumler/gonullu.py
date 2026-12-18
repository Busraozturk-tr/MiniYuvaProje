"""
GEÇİCİ YUVA VE GÖNÜLLÜ BAŞVURUSU (üye tarafı)
=============================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/gonullu.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /gecici-yuva/  index()  ->  templates/gonullu/gecici_yuva.html
    /gonullu/      gonullu_index()  ->  templates/gonullu/gonullu_ol.html
"""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import adminlere_bildir
from app.yardimcilar.sabitler import ETIKETLER


gecici_yuva_bp = Blueprint("gecici_yuva", __name__, url_prefix="/gecici-yuva")

gonullu_bp = Blueprint("gonullu", __name__, url_prefix="/gonullu")


# ======================================================================
# GEÇİCİ YUVA BAŞVURUSU (/gecici-yuva)
# ======================================================================


# Sahiplenemeyen ama birkaç hafta hayvana bakabilecek kişilerin başvurusu.
# Admin tarafı: bu dosyada aşağıdaki ADMİN kısmı


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/gecici-yuva/  [GET, POST]
# HTML  : templates/gonullu/gecici_yuva.html
# ----------------------------------------------------------------------
@gecici_yuva_bp.route("/", methods=["GET", "POST"])
def index():
    """Geçici yuva başvuru sayfası. GET bilgi ve formu gösterir, POST başvuruyu kaydeder."""
    f = request.form
    if request.method == "POST":
        if not g.kullanici:
            return redirect(url_for("hesap.giris", sonraki=request.path))
        try:
            sure = int(f.get("sure_hafta", 0))
        except ValueError:
            sure = 0
        if f.get("ev_tipi") not in ETIKETLER["ev_tipi"]:
            flash("Ev tipini seçin.", "hata")
        elif not 1 <= sure <= 26:
            flash("Bakabileceğiniz süre 1-26 hafta arasında olmalı.", "hata")
        elif not f.get("kvkk"):
            flash("Kişisel verilerinizin işlenmesine onay vermelisiniz.", "hata")
        else:
            db.calistir(
                "INSERT INTO gecici_yuva_basvurulari (kullanici_id, ev_tipi, sure_hafta, tur_tercihi, deneyim, notlar) "
                "VALUES (%s, %s, %s, %s, %s, %s)",
                (g.kullanici["id"], f["ev_tipi"], sure, ", ".join(request.form.getlist("tur"))[:60],
                 f.get("deneyim", "").strip(), f.get("notlar", "").strip()))
            adminlere_bildir("Yeni geçici yuva başvurusu", url_for("admin_gy.gecici_yuva"))
            flash("Geçici yuva başvurunuz alındı. Sizinle iletişime geçeceğiz.", "basari")
            return redirect(url_for("panel.ozet"))
    return render_template("gonullu/gecici_yuva.html", form=f)


# ======================================================================
# GÖNÜLLÜ BAŞVURUSU (/gonullu)
# ======================================================================


# Barınakta yürüyüş, temizlik, etkinlik gibi işlerde yardım etmek isteyenler.
# Admin tarafı: bu dosyada aşağıdaki ADMİN kısmı


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/gonullu/  [GET, POST]
# HTML  : templates/gonullu/gonullu_ol.html
# ----------------------------------------------------------------------
@gonullu_bp.route("/", methods=["GET", "POST"], endpoint="index")
def gonullu_index():
    """Gönüllü başvuru sayfası. GET bilgi ve formu gösterir, POST başvuruyu kaydeder."""
    f = request.form
    if request.method == "POST":
        if not g.kullanici:
            return redirect(url_for("hesap.giris", sonraki=request.path))
        alanlar = [a for a in f.getlist("alanlar") if a in ETIKETLER["gonullu_alan"]]
        gunler = [d for d in f.getlist("gunler") if d in ETIKETLER["gun"]]
        if not alanlar:
            flash("Yardım etmek istediğiniz en az bir alan seçin.", "hata")
        elif not gunler:
            flash("Uygun olduğunuz en az bir gün seçin.", "hata")
        elif not f.get("kvkk"):
            flash("Kişisel verilerinizin işlenmesine onay vermelisiniz.", "hata")
        else:
            db.calistir("INSERT INTO gonullu_basvurulari (kullanici_id, alanlar, gunler, deneyim, notlar) "
                        "VALUES (%s, %s, %s, %s, %s)",
                        (g.kullanici["id"], ",".join(alanlar), ",".join(gunler),
                         f.get("deneyim", "").strip(), f.get("notlar", "").strip()))
            adminlere_bildir("Yeni gönüllü başvurusu", url_for("admin_gy.gonullu"))
            flash("Gönüllü başvurunuz alındı. Aramıza hoş geldiniz!", "basari")
            return redirect(url_for("panel.ozet"))
    return render_template("gonullu/gonullu_ol.html", form=f)
