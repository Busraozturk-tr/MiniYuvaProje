"""
ADMİN: FORUM KONULARI VE ŞİKAYETLER (sadece baş admin)
======================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/forum.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/forum/                          konular()  ->  templates/admin/forum_konulari.html
    /admin/forum/konu/<int:konu_id>        konu_islem()  ->  (form işlemi)
    /admin/forum/sikayetler                sikayetler()  ->  templates/admin/sikayetler.html
    /admin/forum/sikayet/<int:sikayet_id>  sikayet_islem()  ->  (form işlemi)
"""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import islem_kaydet
from app.yardimcilar.guvenlik import bas_admin_gerekli, guvenli_hedef
from app.yardimcilar.sablon_araclari import sayfala


admin_forum_bp = Blueprint("admin_forum", __name__, url_prefix="/admin/forum")


# ======================================================================
# ADMİN: FORUM VE ŞİKAYETLER (/admin/forum)
# ======================================================================


# - Tüm forum konularını görme, kilitleme, silme (yorum silme forum sayfasından da yapılır)
# - Şikayetler: şikayet edilen içeriği görme, içeriği silme, yazanı engelleme, şikayeti kapatma


# şikayet hedefi -> (tablo, yazan kullanıcının sütunu)
HEDEF_TABLOLARI = {
    "konu": ("forum_konulari", "kullanici_id"),
    "yorum": ("forum_yorumlari", "kullanici_id"),
    "ilan": ("kayip_ilanlari", "kullanici_id"),
    "mesaj": ("mesajlar", "gonderen_id"),
}


@admin_forum_bp.before_request
def _yetki():
    """Bu bölümün yönetimi sadece baş admin içindir (barınak adminleri göremez)."""
    return bas_admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/forum/  [GET]
# HTML  : templates/admin/forum_konulari.html
# ----------------------------------------------------------------------
@admin_forum_bp.route("/")
def konular():
    """Forumdaki tüm konuların listesi (admin her şeyi görür)."""
    sql = ("SELECT k.*, u.ad_soyad, (SELECT COUNT(*) FROM forum_yorumlari y WHERE y.konu_id = k.id) AS yorum_sayisi "
           "FROM forum_konulari k JOIN kullanicilar u ON u.id = k.kullanici_id ORDER BY k.son_hareket DESC, k.id DESC")
    sayfa = sayfala(db, sql, (), request.args.get("sayfa", 1, type=int), adet=25)
    return render_template("admin/forum_konulari.html", sayfa=sayfa)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/forum/konu/<int:konu_id>  [POST]
# ----------------------------------------------------------------------
@admin_forum_bp.route("/konu/<int:konu_id>", methods=["POST"])
def konu_islem(konu_id):
    """Forum konusunu kilitler/açar ya da yorumlarıyla birlikte siler."""
    konu = db.tek("SELECT * FROM forum_konulari WHERE id = %s", (konu_id,))
    if not konu:
        abort(404)
    if request.form.get("islem") == "kilit":
        db.calistir("UPDATE forum_konulari SET kilitli = 1 - kilitli WHERE id = %s", (konu_id,))
        flash("Konunun kilit durumu değişti.", "basari")
        islem_kaydet("Forum konusu kilit", f"#{konu_id} {konu['baslik']}")
        return redirect(guvenli_hedef(request.form.get("geri"), url_for("admin_forum.konular")))
    if request.form.get("islem") == "sil":
        db.calistir("DELETE FROM forum_konulari WHERE id = %s", (konu_id,))
        islem_kaydet("Forum konusu silindi", f"#{konu_id} {konu['baslik']}")
        flash("Konu ve tüm yorumları silindi.", "bilgi")
    return redirect(url_for("admin_forum.konular"))


def _hedef_getir(tip, hedef_id):
    """Şikayet edilen içeriği (konu, yorum, ilan, kullanıcı) veritabanından bulur."""
    tablo, _ = HEDEF_TABLOLARI[tip]
    return db.tek(f"SELECT * FROM {tablo} WHERE id = %s", (hedef_id,))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/forum/sikayetler  [GET]
# HTML  : templates/admin/sikayetler.html
# ----------------------------------------------------------------------
@admin_forum_bp.route("/sikayetler")
def sikayetler():
    """Kullanıcıların gönderdiği şikayetlerin listesi."""
    durum = request.args.get("durum", "acik")
    liste = db.hepsi("SELECT s.*, k.ad_soyad AS sikayet_eden FROM sikayetler s JOIN kullanicilar k ON k.id = s.kullanici_id "
                     "WHERE s.durum = %s ORDER BY s.id DESC LIMIT 100", (durum if durum in ("acik", "kapandi") else "acik",))
    for s in liste:  # şikayet edilen içeriği ve yazanını ekle
        hedef = _hedef_getir(s["hedef_tip"], s["hedef_id"])
        s["hedef"] = hedef
        if hedef:
            yazan_id = hedef[HEDEF_TABLOLARI[s["hedef_tip"]][1]]
            s["yazan"] = db.tek("SELECT id, ad_soyad, engelli FROM kullanicilar WHERE id = %s", (yazan_id,))
            s["metin"] = hedef.get("icerik") or hedef.get("aciklama") or hedef.get("baslik") or ""
            s["baslik"] = hedef.get("baslik", "")
    return render_template("admin/sikayetler.html", sikayetler=liste, durum=durum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/forum/sikayet/<int:sikayet_id>  [POST]
# ----------------------------------------------------------------------
@admin_forum_bp.route("/sikayet/<int:sikayet_id>", methods=["POST"])
def sikayet_islem(sikayet_id):
    """Şikayeti sonuçlandırır: yoksay, içeriği sil ya da kullanıcıyı engelle."""
    s = db.tek("SELECT * FROM sikayetler WHERE id = %s", (sikayet_id,))
    if not s:
        abort(404)
    islem = request.form.get("islem")
    hedef = _hedef_getir(s["hedef_tip"], s["hedef_id"])
    tablo, yazan_sutun = HEDEF_TABLOLARI[s["hedef_tip"]]

    if islem in ("icerik_sil", "sil_engelle") and hedef:
        db.calistir(f"DELETE FROM {tablo} WHERE id = %s", (s["hedef_id"],))
        islem_kaydet("Şikayet edilen içerik silindi", f"{s['hedef_tip']} #{s['hedef_id']}")
    if islem == "sil_engelle" and hedef:
        db.calistir("UPDATE kullanicilar SET engelli = 1, engel_nedeni = %s WHERE id = %s AND rol = 'kullanici'",
                    (f"Kural ihlali: {s['neden']}"[:255], hedef[yazan_sutun]))
        islem_kaydet("Kullanıcı engellendi (şikayet)", f"kullanıcı #{hedef[yazan_sutun]}")
    # Aynı içeriğe yapılan tüm şikayetleri kapat
    db.calistir("UPDATE sikayetler SET durum = 'kapandi' WHERE hedef_tip = %s AND hedef_id = %s",
                (s["hedef_tip"], s["hedef_id"]))
    flash("Şikayet sonuçlandırıldı.", "basari")
    return redirect(url_for("admin_forum.sikayetler"))
