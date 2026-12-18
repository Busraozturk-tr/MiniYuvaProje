"""
SAHİPLENME SONRASI 4 HAFTALIK TAKİP (üye tarafı) VE SERTİFİKA
=============================================================
Sahiplenen kişinin her hafta fotoğraf/form yüklemesi, gizli dosyaların gösterilmesi, sertifika.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /takip/<int:sahiplendirme_id>            ozet()  ->  templates/hayvanlar/takip_ozeti.html
    /takip/hafta/<int:takip_id>              yukle()  ->  templates/hayvanlar/takip_yukleme.html
    /takip/dosya/<int:dosya_id>              dosya()  ->  (yönlendirme/dosya)
    /takip/<int:sahiplendirme_id>/sertifika  sertifika()  ->  templates/hayvanlar/sertifika.html
"""
from datetime import datetime, timedelta
import os

from flask import (Blueprint, abort, current_app, flash, g, redirect, render_template, request,
                   send_from_directory, url_for)

from app import db
from app.yardimcilar.bildirim import adminlere_bildir
from app.yardimcilar.dosya import DosyaHatasi, ozel_dosya_kaydet, secilen_dosyalar
from app.yardimcilar.guvenlik import admin_mi, bas_admin_mi, benim_barinagim, giris_gerekli
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import gunluk


takip_bp = Blueprint("takip", __name__, url_prefix="/takip")


# ======================================================================
# 4 HAFTALIK TAKİP VE SERTİFİKA (/takip)
# ======================================================================


# Başvuru onaylanınca 4 haftalık takip oluşur.
# Her hafta sahiplenen kişi fotoğraf + kısa form yükler, isterse veteriner belgesi ekler.
# Takip fotoğrafları ve belgeler GİZLİDİR: sadece sahibi ve adminler görebilir.
# Süreç tamamlanınca yazdırılabilir bir sahiplendirme sertifikası oluşur.


EN_FAZLA_FOTO = 6


EN_FAZLA_BELGE = 3


def takipleri_hazirla(takipler, sahiplendirme_durum="takipte"):
    """Her haftaya 'acik' (yüklenebilir mi) ve 'gecikti' bilgisini ekler."""
    bugun = datetime.now().date()
    for t in takipler:
        son = gunluk(t["son_tarih"])
        t["acik"] = (sahiplendirme_durum == "takipte" and t["durum"] == "bekliyor"
                     and bugun >= son - timedelta(days=7))
        t["gecikti"] = t["durum"] == "bekliyor" and bugun > son
    return takipler


def _hayvanin_admini_mi(hayvan_id):
    """Giriş yapan kişi bu hayvanı yönetebilen bir admin mi? (baş admin ya da hayvanın barınağının admini)"""
    if not admin_mi():
        return False
    if bas_admin_mi():
        return True
    return db.deger("SELECT barinak_id FROM hayvanlar WHERE id = %s", (hayvan_id,)) == benim_barinagim()


def _sahiplendirme_getir(sahiplendirme_id):
    """Sahiplendirmeyi getirir; sadece sahibi ya da admin görebilir."""
    s = db.tek(
        "SELECT s.*, h.ad AS hayvan_adi, h.tur, h.cins, h.cinsiyet, h.barinak_id, br.ad AS barinak_adi, k.ad_soyad "
        "FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
        "LEFT JOIN barinaklar br ON br.id = h.barinak_id "
        "JOIN kullanicilar k ON k.id = s.kullanici_id WHERE s.id = %s", (sahiplendirme_id,))
    if not s:
        abort(404)
    if s["kullanici_id"] != g.kullanici["id"] and not _hayvanin_admini_mi(s["hayvan_id"]):
        abort(403)
    return s


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/takip/<int:sahiplendirme_id>  [GET]
# HTML  : templates/hayvanlar/takip_ozeti.html
# ----------------------------------------------------------------------
@takip_bp.route("/<int:sahiplendirme_id>")
@giris_gerekli
def ozet(sahiplendirme_id):
    """Sahiplenen kişinin 4 haftalık takip özeti (hangi hafta yüklendi, hangisi bekliyor)."""
    s = _sahiplendirme_getir(sahiplendirme_id)
    takipler = takipleri_hazirla(db.hepsi(
        "SELECT * FROM takipler WHERE sahiplendirme_id = %s ORDER BY hafta", (sahiplendirme_id,)), s["durum"])
    dosyalar = {}
    for d in db.hepsi("SELECT d.* FROM takip_dosyalari d JOIN takipler t ON t.id = d.takip_id "
                      "WHERE t.sahiplendirme_id = %s", (sahiplendirme_id,)):
        dosyalar.setdefault(d["takip_id"], []).append(d)
    return render_template("hayvanlar/takip_ozeti.html", s=s, takipler=takipler, dosyalar=dosyalar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/takip/hafta/<int:takip_id>  [GET, POST]
# HTML  : templates/hayvanlar/takip_yukleme.html
# ----------------------------------------------------------------------
@takip_bp.route("/hafta/<int:takip_id>", methods=["GET", "POST"])
@giris_gerekli
def yukle(takip_id):
    """Haftalık takip yükleme formu: hayvanın fotoğrafları, veteriner belgesi ve durum bilgisi."""
    takip = db.tek("SELECT * FROM takipler WHERE id = %s", (takip_id,))
    if not takip:
        abort(404)
    s = _sahiplendirme_getir(takip["sahiplendirme_id"])
    if s["kullanici_id"] != g.kullanici["id"]:
        abort(403)
    takipleri_hazirla([takip], s["durum"])
    if not takip["acik"]:
        flash("Bu haftanın yüklemesi şu anda açık değil.", "uyari")
        return redirect(url_for("takip.ozet", sahiplendirme_id=s["id"]))

    f = request.form
    if request.method == "POST":
        fotolar = secilen_dosyalar(request.files, "fotolar")
        belgeler = secilen_dosyalar(request.files, "belgeler")
        hatalar = []
        if f.get("genel_durum") not in ETIKETLER["genel_durum"]:
            hatalar.append("Genel durumu seçin.")
        if len(f.get("beslenme", "").strip()) < 5:
            hatalar.append("Beslenme hakkında kısa bilgi yazın.")
        if not 1 <= len(fotolar) <= EN_FAZLA_FOTO:
            hatalar.append(f"En az 1, en fazla {EN_FAZLA_FOTO} fotoğraf yüklemelisiniz.")
        if len(belgeler) > EN_FAZLA_BELGE:
            hatalar.append(f"En fazla {EN_FAZLA_BELGE} belge yükleyebilirsiniz.")

        kaydedilenler = []
        if not hatalar:
            try:
                for foto in fotolar:
                    kaydedilenler.append(("foto",) + ozel_dosya_kaydet(foto, "takip", sadece_resim=True))
                for belge in belgeler:
                    kaydedilenler.append(("belge",) + ozel_dosya_kaydet(belge, "takip"))
            except DosyaHatasi as hata:
                hatalar.append(str(hata))
                for _, yol, _ad in kaydedilenler:  # yarım kalan yüklemeleri temizle
                    tam = os.path.join(current_app.config["OZEL_KLASOR"], yol)
                    if os.path.isfile(tam):
                        os.remove(tam)

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            for tur, yol, orijinal in kaydedilenler:
                db.calistir("INSERT INTO takip_dosyalari (takip_id, tur, dosya, orijinal_ad) "
                            "VALUES (%s, %s, %s, %s)", (takip_id, tur, yol, orijinal))
            db.calistir(
                "UPDATE takipler SET durum = 'gonderildi', genel_durum = %s, beslenme = %s, saglik = %s, "
                "notlar = %s, gonderim = %s WHERE id = %s",
                (f["genel_durum"], f["beslenme"].strip(), f.get("saglik", "").strip(),
                 f.get("notlar", "").strip(), datetime.now(), takip_id))
            adminlere_bildir(f"{s['hayvan_adi']} için {takip['hafta']}. hafta takibi yüklendi",
                             url_for("admin_takip.detay", sahiplendirme_id=s["id"]), s["barinak_id"])
            flash(f"{takip['hafta']}. hafta takibiniz gönderildi. Teşekkürler!", "basari")
            return redirect(url_for("takip.ozet", sahiplendirme_id=s["id"]))

    return render_template("hayvanlar/takip_yukleme.html", s=s, takip=takip, form=f,
                           en_fazla_foto=EN_FAZLA_FOTO, en_fazla_belge=EN_FAZLA_BELGE)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/takip/dosya/<int:dosya_id>  [GET]
# ----------------------------------------------------------------------
@takip_bp.route("/dosya/<int:dosya_id>")
@giris_gerekli
def dosya(dosya_id):
    """Gizli takip dosyasını sadece yetkili kişiye gösterir."""
    d = db.tek("SELECT d.*, s.kullanici_id, s.hayvan_id FROM takip_dosyalari d JOIN takipler t ON t.id = d.takip_id "
               "JOIN sahiplendirmeler s ON s.id = t.sahiplendirme_id WHERE d.id = %s", (dosya_id,))
    if not d:
        abort(404)
    if d["kullanici_id"] != g.kullanici["id"] and not _hayvanin_admini_mi(d["hayvan_id"]):
        abort(403)
    return send_from_directory(current_app.config["OZEL_KLASOR"], d["dosya"])


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/takip/<int:sahiplendirme_id>/sertifika  [GET]
# HTML  : templates/hayvanlar/sertifika.html
# ----------------------------------------------------------------------
@takip_bp.route("/<int:sahiplendirme_id>/sertifika")
@giris_gerekli
def sertifika(sahiplendirme_id):
    """Takip başarıyla bitince oluşan sahiplenme sertifikası (yazdırılabilir)."""
    s = _sahiplendirme_getir(sahiplendirme_id)
    if s["durum"] != "tamamlandi":
        flash("Sertifika, takip süreci tamamlandığında oluşur.", "bilgi")
        return redirect(url_for("takip.ozet", sahiplendirme_id=sahiplendirme_id))
    return render_template("hayvanlar/sertifika.html", s=s)
