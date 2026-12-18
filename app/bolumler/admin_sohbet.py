"""
ADMİN İÇ SOHBET
===============

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/admin_sohbet.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/sohbet/                              oda()  ->  templates/admin/sohbet.html
    /admin/sohbet/mesaj/<int:mesaj_id>          mesaj_islem()  ->  (form işlemi)
    /admin/sohbet/katilimci/<int:kullanici_id>  katilimci()  ->  (form işlemi)

Baş admin ve ONAYLI barınak adminlerinin birbirine yazdığı ortak sohbet odası.
Normal üyeler ve onay bekleyen adminler bu sayfayı göremez.

Baş adminin denetim yetkileri:
    - Her mesajı silebilir (mesaj veritabanından silinmez, "kaldırıldı" olarak işaretlenir; baş admin
      kaldırılan mesajın içeriğini görmeye devam eder)
    - Bir barınak adminini sohbetten uzaklaştırabilir (mesaj yazamaz, okuyabilir) ve geri alabilir
    - Bu işlemler işlem geçmişine (log) yazılır

Site JavaScript kullanmadığı için sohbet "canlı" değildir: yeni mesajları görmek için
"Yenile" butonuna basılır (ya da mesaj gönderince sayfa zaten yenilenir).
"""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for

from app import db
from app.yardimcilar.bildirim import islem_kaydet
from app.yardimcilar.guvenlik import admin_gerekli, bas_admin_gerekli, bas_admin_mi



admin_sohbet_bp = Blueprint("admin_sohbet", __name__, url_prefix="/admin/sohbet")

GOSTERILEN_MESAJ = 100   # sayfada en son kaç mesaj gösterilir
EN_UZUN_MESAJ = 1000     # bir mesaj en fazla kaç karakter olabilir



@admin_sohbet_bp.before_request
def _yetki_sohbet():
    """Sohbet sadece baş admin ve onaylı barınak adminlerine açıktır."""
    return admin_gerekli(lambda: None)()


def okunmamis_sayisi():
    """Admin menüsündeki sayaç: bu oturumda sohbet en son açıldığından beri gelen mesaj sayısı."""
    son_gorulen = session.get("sohbet_son_id", 0)
    return db.deger("SELECT COUNT(*) AS a FROM admin_mesajlari WHERE id > %s AND silindi = 0 AND gonderen_id <> %s",
                    (son_gorulen, g.kullanici["id"])) or 0


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/sohbet/  [GET, POST]
# HTML  : templates/admin/sohbet.html
# ----------------------------------------------------------------------
@admin_sohbet_bp.route("/", methods=["GET", "POST"])
def oda():
    """GET: son mesajlar ve katılımcılar. POST: yeni mesaj gönderir."""
    if request.method == "POST":
        icerik = request.form.get("icerik", "").strip()
        if g.kullanici["sohbet_engelli"]:
            flash("Baş admin sizi sohbetten uzaklaştırdı; mesaj yazamazsınız.", "hata")
        elif not icerik:
            flash("Boş mesaj gönderilemez.", "uyari")
        else:
            db.calistir("INSERT INTO admin_mesajlari (gonderen_id, icerik) VALUES (%s, %s)",
                        (g.kullanici["id"], icerik[:EN_UZUN_MESAJ]))
        return redirect(url_for("admin_sohbet.oda") + "#son")

    # En son mesajlar (eskiden yeniye sıralı gösterilir)
    mesajlar = db.hepsi(
        "SELECT * FROM (SELECT m.*, k.ad_soyad, k.rol, b.ad AS barinak_adi, s.ad_soyad AS silen "
        "FROM admin_mesajlari m JOIN kullanicilar k ON k.id = m.gonderen_id "
        "LEFT JOIN barinaklar b ON b.id = k.barinak_id LEFT JOIN kullanicilar s ON s.id = m.silen_id "
        "ORDER BY m.id DESC LIMIT %s) AS son ORDER BY id", (GOSTERILEN_MESAJ,))
    if mesajlar:
        session["sohbet_son_id"] = mesajlar[-1]["id"]  # okunmamış sayacını sıfırlar
    katilimcilar = db.hepsi(
        "SELECT k.id, k.ad_soyad, k.rol, k.sohbet_engelli, b.ad AS barinak_adi FROM kullanicilar k "
        "LEFT JOIN barinaklar b ON b.id = k.barinak_id WHERE k.engelli = 0 AND "
        "(k.rol = 'bas_admin' OR (k.rol = 'barinak_admin' AND k.admin_durum = 'onaylandi')) "
        "ORDER BY k.rol = 'bas_admin' DESC, k.ad_soyad")
    return render_template("admin/sohbet.html", mesajlar=mesajlar, katilimcilar=katilimcilar, en_uzun=EN_UZUN_MESAJ)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/sohbet/mesaj/<int:mesaj_id>  [POST]  - sadece baş admin
# ----------------------------------------------------------------------
@admin_sohbet_bp.route("/mesaj/<int:mesaj_id>", methods=["POST"])
@bas_admin_gerekli
def mesaj_islem(mesaj_id):
    """Baş admin bir mesajı kaldırır ya da kaldırmayı geri alır."""
    m = db.tek("SELECT m.*, k.ad_soyad FROM admin_mesajlari m JOIN kullanicilar k ON k.id = m.gonderen_id "
               "WHERE m.id = %s", (mesaj_id,))
    if not m:
        abort(404)
    if request.form.get("islem") == "geri_al":
        db.calistir("UPDATE admin_mesajlari SET silindi = 0, silen_id = NULL WHERE id = %s", (mesaj_id,))
        islem_kaydet("Sohbet mesajı geri alındı", f"{m['ad_soyad']}: {m['icerik'][:80]}", "guncelleme")
    else:
        db.calistir("UPDATE admin_mesajlari SET silindi = 1, silen_id = %s WHERE id = %s", (g.kullanici["id"], mesaj_id))
        islem_kaydet("Sohbet mesajı kaldırıldı", f"{m['ad_soyad']}: {m['icerik'][:80]}", "silme")
    return redirect(url_for("admin_sohbet.oda") + f"#m{mesaj_id}")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/sohbet/katilimci/<int:kullanici_id>  [POST]  - sadece baş admin
# ----------------------------------------------------------------------
@admin_sohbet_bp.route("/katilimci/<int:kullanici_id>", methods=["POST"])
@bas_admin_gerekli
def katilimci(kullanici_id):
    """Baş admin bir barınak adminini sohbetten uzaklaştırır ya da tekrar yazabilir hale getirir."""
    k = db.tek("SELECT * FROM kullanicilar WHERE id = %s AND rol = 'barinak_admin'", (kullanici_id,))
    if not k:
        abort(404)
    yeni = 0 if k["sohbet_engelli"] else 1
    db.calistir("UPDATE kullanicilar SET sohbet_engelli = %s WHERE id = %s", (yeni, kullanici_id))
    islem_kaydet("Sohbetten uzaklaştırıldı" if yeni else "Sohbet yasağı kaldırıldı", k["email"], "guncelleme",
                 k["barinak_id"])
    flash(f"{k['ad_soyad']} {'artık sohbete yazamaz' if yeni else 'tekrar sohbete yazabilir'}.", "basari")
    return redirect(url_for("admin_sohbet.oda"))
