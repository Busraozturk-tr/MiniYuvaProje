"""
ADMİN: BAĞIŞLAR
===============
Sitede kartla yapılan bağışların listesi ve toplamları, aylık hedefler, ihtiyaç listesi.
Bağışlar 3 adımlı bağış sayfasında (app/bolumler/bagis.py) kart bilgisi girilince otomatik "Ödendi" olur;
burada elle onaylama yoktur. Gerçek para çekilmez.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/bagis.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/bagislar/                          liste()  ->  templates/admin/bagislar.html
    /admin/bagislar/hedefler                  hedefler()  ->  (form işlemi)
    /admin/bagislar/ihtiyac                   ihtiyac_ekle()  ->  (form işlemi)
    /admin/bagislar/ihtiyac/<int:ihtiyac_id>  ihtiyac_islem()  ->  (form işlemi)
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.bolumler.bagis import aylik_durum, tarih_araligi
from app.yardimcilar.bildirim import islem_kaydet
from app.yardimcilar.guvenlik import (admin_gerekli, barinak_kosulu, barinak_yetkisi, bas_admin_gerekli,
                                      bas_admin_mi, benim_barinagim)
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala


admin_bagis_bp = Blueprint("admin_bagis", __name__, url_prefix="/admin/bagislar")


# ======================================================================
# ADMİN: BAĞIŞLAR (/admin/bagislar)
# ======================================================================
# - Bağış listesi (barınak, kategori, durum, tarih filtresi) ve toplamlar
# - Aylık bağış hedefleri (sadece baş admin)
# - İhtiyaç listesi (her barınak kendi listesini yönetir)
# Barınak admini sadece KENDİ barınağına gelen bağışları görür.

@admin_bagis_bp.before_request
def _yetki():
    """Adminlere açıktır; barınak admini sadece kendi barınağının kayıtlarını görür."""
    return admin_gerekli(lambda: None)()

# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bagislar/  [GET]
# HTML  : templates/admin/bagislar.html
# ----------------------------------------------------------------------
@admin_bagis_bp.route("/")
def liste():
    """Bağış bildirimleri, toplamlar, aylık hedefler ve ihtiyaç listesi."""
    secim = {k: request.args.get(k, "") for k in ("barinak", "kategori", "durum", "baslangic", "bitis")}
    kosul, p = barinak_kosulu("b.barinak_id")
    kosullar = [kosul]
    if bas_admin_mi() and secim["barinak"].isdigit():
        kosullar.append("b.barinak_id = %s")
        p.append(int(secim["barinak"]))
    if secim["kategori"] in ETIKETLER["bagis_kategori"]:
        kosullar.append("b.kategori = %s")
        p.append(secim["kategori"])
    if secim["durum"] in ETIKETLER["bagis_durum"]:
        kosullar.append("b.durum = %s")
        p.append(secim["durum"])
    bas, bit = tarih_araligi(request.args)
    if bas:
        kosullar.append("b.olusturma >= %s")
        p.append(bas)
    if bit:
        kosullar.append("b.olusturma < %s")
        p.append(bit)
    where = " AND ".join(kosullar)
    sayfa = sayfala(db, "SELECT b.*, br.ad AS barinak_adi, o.ad_soyad AS onaylayan, i.baslik AS ihtiyac_baslik "
                        "FROM bagislar b LEFT JOIN barinaklar br ON br.id = b.barinak_id "
                        "LEFT JOIN kullanicilar o ON o.id = b.onaylayan_id LEFT JOIN ihtiyaclar i ON i.id = b.ihtiyac_id "
                        f"WHERE {where} ORDER BY b.id DESC", p, request.args.get("sayfa", 1, type=int), adet=25)
    toplamlar = db.hepsi(f"SELECT b.kategori, COUNT(*) AS adet, SUM(b.tutar) AS toplam FROM bagislar b WHERE {where} "
                         "GROUP BY b.kategori", p)

    ih_kosul, ip = barinak_kosulu("i.barinak_id")
    ihtiyaclar = db.hepsi("SELECT i.*, br.ad AS barinak_adi FROM ihtiyaclar i LEFT JOIN barinaklar br "
                          f"ON br.id = i.barinak_id WHERE {ih_kosul} ORDER BY i.aktif DESC, i.id DESC", ip)
    barinaklar = db.hepsi("SELECT id, ad FROM barinaklar WHERE durum <> 'reddedildi' ORDER BY ad") if bas_admin_mi() else []
    return render_template("admin/bagislar.html", sayfa=sayfa, secim=secim, toplamlar=toplamlar,
                  genel_toplam=sum(float(t["toplam"] or 0) for t in toplamlar),
                  ihtiyaclar=ihtiyaclar, aylik=aylik_durum(benim_barinagim()), barinaklar=barinaklar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bagislar/hedefler  [POST]  - sadece baş admin
# ----------------------------------------------------------------------
@admin_bagis_bp.route("/hedefler", methods=["POST"])
@bas_admin_gerekli
def hedefler():
    """Formdan gelen aylık bağış hedeflerini (barınak, mama, veteriner) kaydeder."""
    for kod in ETIKETLER["bagis_kategori"]:
        try:
            hedef = max(0.0, float(request.form.get(f"hedef_{kod}", "0").replace(",", ".")))
        except ValueError:
            continue
        aciklama = request.form.get(f"aciklama_{kod}", "").strip()[:255]
        if db.tek("SELECT kategori FROM bagis_hedefleri WHERE kategori = %s", (kod,)):
            db.calistir("UPDATE bagis_hedefleri SET aylik_hedef = %s, aciklama = %s WHERE kategori = %s",
                        (hedef, aciklama, kod))
        else:
            db.calistir("INSERT INTO bagis_hedefleri (kategori, aylik_hedef, aciklama) VALUES (%s, %s, %s)",
                        (kod, hedef, aciklama))
    islem_kaydet("Bağış hedefleri güncellendi", "", "guncelleme")
    flash("Aylık hedefler güncellendi.", "basari")
    return redirect(url_for("admin_bagis.liste") + "#hedefler")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bagislar/ihtiyac  [POST]
# ----------------------------------------------------------------------
@admin_bagis_bp.route("/ihtiyac", methods=["POST"])
def ihtiyac_ekle():
    """Barınağın ihtiyaç listesine yeni bir madde ekler (barınak admini: kendi barınağına)."""
    f = request.form
    barinak_id = benim_barinagim()
    if barinak_id is None:  # baş admin barınağı formdan seçer
        barinak_id = int(f["barinak_id"]) if f.get("barinak_id", "").isdigit() else None
    if not f.get("baslik", "").strip() or f.get("kategori") not in ETIKETLER["bagis_kategori"] \
            or f.get("oncelik") not in ETIKETLER["oncelik"] or not barinak_id:
        flash("İhtiyaç için başlık, kategori, öncelik ve barınak zorunlu.", "hata")
    else:
        db.calistir("INSERT INTO ihtiyaclar (baslik, aciklama, kategori, oncelik, barinak_id) VALUES (%s, %s, %s, %s, %s)",
                    (f["baslik"].strip()[:120], f.get("aciklama", "").strip()[:255], f["kategori"], f["oncelik"],
                     barinak_id))
        islem_kaydet("İhtiyaç eklendi", f["baslik"].strip()[:120], "ekleme", barinak_id)
        flash("İhtiyaç eklendi.", "basari")
    return redirect(url_for("admin_bagis.liste") + "#ihtiyaclar")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/bagislar/ihtiyac/<int:ihtiyac_id>  [POST]
# ----------------------------------------------------------------------
@admin_bagis_bp.route("/ihtiyac/<int:ihtiyac_id>", methods=["POST"])
def ihtiyac_islem(ihtiyac_id):
    """İhtiyaç maddesini siler ya da aktif/pasif yapar (sadece kendi barınağınınkini)."""
    ihtiyac = db.tek("SELECT * FROM ihtiyaclar WHERE id = %s", (ihtiyac_id,))
    if not ihtiyac:
        abort(404)
    barinak_yetkisi(ihtiyac["barinak_id"])
    islem = request.form.get("islem")
    if islem == "sil":
        db.calistir("DELETE FROM ihtiyaclar WHERE id = %s", (ihtiyac_id,))
        islem_kaydet("İhtiyaç silindi", ihtiyac["baslik"], "silme", ihtiyac["barinak_id"])
    elif islem == "degistir":
        db.calistir("UPDATE ihtiyaclar SET aktif = 1 - aktif WHERE id = %s", (ihtiyac_id,))
        islem_kaydet("İhtiyaç gizlendi/gösterildi", ihtiyac["baslik"], "guncelleme", ihtiyac["barinak_id"])
    return redirect(url_for("admin_bagis.liste") + "#ihtiyaclar")
