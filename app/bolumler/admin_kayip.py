"""
ADMİN: KAYIP İLANLARI (sadece baş admin)
========================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/kayip.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/kayip/               admin_liste()  ->  templates/admin/kayip_ilanlari.html
    /admin/kayip/<int:ilan_id>  islem()  ->  (form işlemi)
"""
from datetime import datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.bolumler.kayip import ILAN_KART_SQL
from app.yardimcilar.bildirim import bildir, islem_kaydet
from app.yardimcilar.dosya import herkese_acik_sil
from app.yardimcilar.guvenlik import bas_admin_gerekli, guvenli_hedef
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala


admin_kayip_bp = Blueprint("admin_kayip", __name__, url_prefix="/admin/kayip")


# ======================================================================
# ADMİN: KAYIP İLANLARI (/admin/kayip)
# ======================================================================


# Kullanıcıların ilanları önce burada onaylanır ("Onay bekliyor" sekmesi), sonra sayfada görünür.
# Yayındaki uygunsuz ilanlar da buradan kaldırılır veya arşive alınır.


@admin_kayip_bp.before_request
def _yetki():
    """Bu bölümün yönetimi sadece baş admin içindir (barınak adminleri göremez)."""
    return bas_admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/kayip/  [GET]
# HTML  : templates/admin/kayip_ilanlari.html
# ----------------------------------------------------------------------
@admin_kayip_bp.route("/", endpoint="liste")
def admin_liste():
    """Kayıp/bulunan ilanlarının listesi."""
    durum = request.args.get("durum", "onay_bekliyor")
    kosul, p = ("i.durum = %s", [durum]) if durum in ETIKETLER["ilan_durum"] else ("1 = 1", [])
    sql = (ILAN_KART_SQL.replace("FROM kayip_ilanlari i", ", k.ad_soyad FROM kayip_ilanlari i "
                                 "JOIN kullanicilar k ON k.id = i.kullanici_id")
           + f" WHERE {kosul} ORDER BY i.id DESC")
    sayfa = sayfala(db, sql, p, request.args.get("sayfa", 1, type=int), adet=20)
    return render_template("admin/kayip_ilanlari.html", sayfa=sayfa, durum=durum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/kayip/<int:ilan_id>  [POST]
# ----------------------------------------------------------------------
@admin_kayip_bp.route("/<int:ilan_id>", methods=["POST"])
def islem(ilan_id):
    """İlanı yayına alır, yayından kaldırır, arşive alır ya da siler."""
    ilan = db.tek("SELECT * FROM kayip_ilanlari WHERE id = %s", (ilan_id,))
    if not ilan:
        abort(404)
    islem_adi = request.form.get("islem")
    simdi = datetime.now()
    if islem_adi == "onayla":
        db.calistir("UPDATE kayip_ilanlari SET durum = 'yayinda', guncelleme = %s WHERE id = %s", (simdi, ilan_id))
        bildir(ilan["kullanici_id"], f"'{ilan['baslik']}' ilanınız yayına alındı",
               url_for("kayip.detay", ilan_id=ilan_id))
        flash("İlan yayına alındı.", "basari")
    elif islem_adi == "reddet":
        neden = request.form.get("neden", "").strip() or "Site kurallarına uygun değil"
        db.calistir("UPDATE kayip_ilanlari SET durum = 'reddedildi', red_nedeni = %s, guncelleme = %s WHERE id = %s",
                    (neden[:255], simdi, ilan_id))
        sonuc = "onaylanmadı" if ilan["durum"] == "onay_bekliyor" else "yayından kaldırıldı"
        bildir(ilan["kullanici_id"], f"'{ilan['baslik']}' ilanınız {sonuc}: {neden}", url_for("panel.ilanlarim"))
        flash(f"İlan {sonuc} ve kullanıcıya bildirildi.", "bilgi")
    elif islem_adi == "arsiv":
        db.calistir("UPDATE kayip_ilanlari SET durum = 'arsiv', guncelleme = %s WHERE id = %s", (simdi, ilan_id))
        flash("İlan arşive alındı.", "bilgi")
    elif islem_adi == "sil":
        for foto in db.hepsi("SELECT * FROM kayip_fotolari WHERE ilan_id = %s", (ilan_id,)):
            herkese_acik_sil(foto["dosya"], foto["kucuk"])
        db.calistir("DELETE FROM kayip_ilanlari WHERE id = %s", (ilan_id,))
        flash("İlan tamamen silindi.", "bilgi")
    islem_kaydet(f"Kayıp ilanı: {islem_adi}", f"#{ilan_id} {ilan['baslik']}")
    return redirect(guvenli_hedef(request.form.get("geri"), url_for("admin_kayip.liste"), on_ek="/admin"))
