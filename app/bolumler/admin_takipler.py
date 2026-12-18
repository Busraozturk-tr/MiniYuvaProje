"""
ADMİN: 4 HAFTALIK TAKİPLER
==========================
Haftalık yüklemeleri değerlendirme, hatırlatma gönderme, süreci sonuçlandırma.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/takipler/                                  admin_takip_liste()  ->  templates/admin/takipler.html
    /admin/takipler/<int:sahiplendirme_id>            admin_takip_detay()  ->  templates/admin/takip_detayi.html
    /admin/takipler/hafta/<int:takip_id>/degerlendir  degerlendir()  ->  (form işlemi)
    /admin/takipler/hafta/<int:takip_id>/hatirlat     hatirlat()  ->  (form işlemi)
    /admin/takipler/hatirlat-hepsi                    hatirlat_hepsi()  ->  (form işlemi)
    /admin/takipler/<int:sahiplendirme_id>/sonuc      sonuc()  ->  (form işlemi)
"""
from datetime import date, datetime

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.bolumler.sahiplenme_takibi import takipleri_hazirla
from app.yardimcilar.bildirim import bildir, islem_kaydet, kullaniciya_eposta
from app.yardimcilar.guvenlik import admin_gerekli, barinak_kosulu, barinak_yetkisi, bas_admin_mi
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala, tarih


admin_takip_bp = Blueprint("admin_takip", __name__, url_prefix="/admin/takipler")


# ======================================================================
# ADMİN: TAKİPLER (/admin/takipler)
# ======================================================================


# - Her haftalık yüklemeyi değerlendir: İyi / Takip gerekli / Endişe var
# - Geciken yüklemeler için hatırlatma gönder (bildirim + e-posta)
# - Süreci sonuçlandır: Tamamlandı (sertifika oluşur) veya Olumsuz
#   (isteğe bağlı: kullanıcıyı engelle, hayvanı tekrar sahiplendirmeye aç)
# - Tamamlanan süreçleri "Mutlu sonlar" sayfasında yayınla


@admin_takip_bp.before_request
def _yetki_admin_takipler():
    """Adminlere açıktır. Barınak admini sadece kendi barınağından sahiplendirilen hayvanların takibini görür."""
    return admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/  [GET]
# HTML  : templates/admin/takipler.html
# ----------------------------------------------------------------------
@admin_takip_bp.route("/", endpoint="liste")
def admin_takip_liste():
    """Devam eden ve biten 1 aylık takiplerin listesi."""
    durum = request.args.get("durum", "takipte")
    kosul, p = ("s.durum = %s", [durum]) if durum in ETIKETLER["sahiplendirme_durum"] else ("1 = 1", [])
    barinak_k, bp = barinak_kosulu("h.barinak_id")
    kosul, p = f"{kosul} AND {barinak_k}", p + bp
    sql = ("SELECT s.*, h.ad AS hayvan_adi, k.ad_soyad, "
           "(SELECT COUNT(*) FROM takipler t WHERE t.sahiplendirme_id = s.id AND t.durum = 'gonderildi') AS bekleyen, "
           "(SELECT COUNT(*) FROM takipler t WHERE t.sahiplendirme_id = s.id AND t.durum = 'degerlendirildi') AS biten, "
           "(SELECT COUNT(*) FROM takipler t WHERE t.sahiplendirme_id = s.id AND t.degerlendirme = 'endise') AS endise, "
           "(SELECT COUNT(*) FROM takipler t WHERE t.sahiplendirme_id = s.id AND t.durum = 'bekliyor' AND t.son_tarih < %s) AS geciken "
           "FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id JOIN kullanicilar k ON k.id = s.kullanici_id "
           f"WHERE {kosul} ORDER BY s.id DESC")
    sayfa = sayfala(db, sql, [date.today()] + p, request.args.get("sayfa", 1, type=int), adet=20)
    return render_template("admin/takipler.html", sayfa=sayfa, durum=durum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/<int:sahiplendirme_id>  [GET]
# HTML  : templates/admin/takip_detayi.html
# ----------------------------------------------------------------------
@admin_takip_bp.route("/<int:sahiplendirme_id>", endpoint="detay")
def admin_takip_detay(sahiplendirme_id):
    """Bir sahiplendirmenin 4 haftalık takip detayı: yüklenen fotoğraf ve belgeler."""
    s = db.tek("SELECT s.*, h.ad AS hayvan_adi, h.barinak_id, br.ad AS barinak_adi, k.ad_soyad, k.email, k.telefon, "
               "k.engelli FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
               "LEFT JOIN barinaklar br ON br.id = h.barinak_id "
               "JOIN kullanicilar k ON k.id = s.kullanici_id WHERE s.id = %s", (sahiplendirme_id,))
    if not s:
        abort(404)
    barinak_yetkisi(s["barinak_id"])
    takipler = takipleri_hazirla(db.hepsi("SELECT * FROM takipler WHERE sahiplendirme_id = %s ORDER BY hafta",
                                          (sahiplendirme_id,)), s["durum"])
    dosyalar = {}
    for d in db.hepsi("SELECT d.* FROM takip_dosyalari d JOIN takipler t ON t.id = d.takip_id "
                      "WHERE t.sahiplendirme_id = %s ORDER BY d.id", (sahiplendirme_id,)):
        dosyalar.setdefault(d["takip_id"], []).append(d)
    hepsi_degerlendi = all(t["durum"] == "degerlendirildi" for t in takipler)
    return render_template("admin/takip_detayi.html", s=s, takipler=takipler, dosyalar=dosyalar,
                           hepsi_degerlendi=hepsi_degerlendi)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/hafta/<int:takip_id>/degerlendir  [POST]
# ----------------------------------------------------------------------
@admin_takip_bp.route("/hafta/<int:takip_id>/degerlendir", methods=["POST"])
def degerlendir(takip_id):
    """Bir haftanın yüklemesini değerlendirir (iyi / dikkat / sorunlu) ve sahibine bildirir."""
    t = db.tek(TAKIP_KISI_SQL + "WHERE t.id = %s", (takip_id,))
    if not t:
        abort(404)
    barinak_yetkisi(t["barinak_id"])
    sonuc = request.form.get("degerlendirme")
    if t["durum"] == "bekliyor":
        flash("Bu hafta için henüz yükleme yapılmadı.", "uyari")
    elif sonuc not in ETIKETLER["degerlendirme"]:
        flash("Değerlendirme seçin.", "hata")
    else:
        notu = request.form.get("admin_notu", "").strip()
        db.calistir("UPDATE takipler SET durum = 'degerlendirildi', degerlendirme = %s, admin_notu = %s, "
                    "degerlendirme_tarihi = %s WHERE id = %s", (sonuc, notu, datetime.now(), takip_id))
        mesaj = {"iyi": "harika görünüyor, teşekkürler!",
                 "takip_gerekli": "değerlendirildi; yöneticinin notunu okumanızı rica ederiz.",
                 "endise": "değerlendirildi; sizinle iletişime geçeceğiz."}[sonuc]
        bildir(t["kullanici_id"], f"{t['hayvan_adi']} - {t['hafta']}. hafta takibi {mesaj}",
               url_for("takip.ozet", sahiplendirme_id=t["sahiplendirme_id"]))
        islem_kaydet("Takip değerlendirildi", f"{t['hayvan_adi']} {t['hafta']}. hafta: {ETIKETLER['degerlendirme'][sonuc]}",
                     "guncelleme", t["barinak_id"])
        flash("Değerlendirme kaydedildi.", "basari")
    return redirect(url_for("admin_takip.detay", sahiplendirme_id=t["sahiplendirme_id"]) + f"#hafta{t['hafta']}")


def _hatirlatma_gonder(t):
    """Yükleme yapmayan sahibe hatırlatma bildirimi ve e-postası gönderir."""
    link = url_for("takip.yukle", takip_id=t["id"])
    bildir(t["kullanici_id"], f"Hatırlatma: {t['hayvan_adi']} için {t['hafta']}. hafta takibi bekleniyor", link)
    kullaniciya_eposta(t["kullanici_id"], "Takip hatırlatması",
                       f"{t['hayvan_adi']} için {t['hafta']}. hafta takip yüklemesinin son tarihi "
                       f"{tarih(t['son_tarih'])} idi. Lütfen en kısa sürede panelinizden fotoğraf ve formu yükleyin.")
    db.calistir("UPDATE takipler SET hatirlatma = %s WHERE id = %s", (datetime.now(), t["id"]))


TAKIP_KISI_SQL = ("SELECT t.*, s.kullanici_id, h.ad AS hayvan_adi, h.barinak_id FROM takipler t "
                  "JOIN sahiplendirmeler s ON s.id = t.sahiplendirme_id JOIN hayvanlar h ON h.id = s.hayvan_id ")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/hafta/<int:takip_id>/hatirlat  [POST]
# ----------------------------------------------------------------------
@admin_takip_bp.route("/hafta/<int:takip_id>/hatirlat", methods=["POST"])
def hatirlat(takip_id):
    """Tek bir haftalık takip için hatırlatma gönderir."""
    t = db.tek(TAKIP_KISI_SQL + "WHERE t.id = %s", (takip_id,))
    if not t:
        abort(404)
    barinak_yetkisi(t["barinak_id"])
    _hatirlatma_gonder(t)
    flash("Hatırlatma gönderildi.", "basari")
    return redirect(url_for("admin_takip.detay", sahiplendirme_id=t["sahiplendirme_id"]))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/hatirlat-hepsi  [POST]
# ----------------------------------------------------------------------
@admin_takip_bp.route("/hatirlat-hepsi", methods=["POST"])
def hatirlat_hepsi():
    """Süresi gelmiş ama yükleme yapılmamış tüm takipler için hatırlatma gönderir."""
    kosul, p = barinak_kosulu("h.barinak_id")  # barınak admini sadece kendi takiplerine hatırlatır
    gecikenler = db.hepsi(TAKIP_KISI_SQL + f"WHERE s.durum = 'takipte' AND t.durum = 'bekliyor' AND t.son_tarih < %s "
                          f"AND {kosul}", [date.today()] + p)
    for t in gecikenler:
        _hatirlatma_gonder(t)
    islem_kaydet("Toplu takip hatırlatması", f"{len(gecikenler)} kişi")
    flash(f"{len(gecikenler)} geciken takip için hatırlatma gönderildi.", "basari")
    return redirect(url_for("admin.ozet"))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/takipler/<int:sahiplendirme_id>/sonuc  [POST]
# ----------------------------------------------------------------------
@admin_takip_bp.route("/<int:sahiplendirme_id>/sonuc", methods=["POST"])
def sonuc(sahiplendirme_id):
    """Takip sürecini bitirir: başarılı (sertifika oluşur) ya da başarısız."""
    s = db.tek("SELECT s.*, h.ad AS hayvan_adi, h.barinak_id FROM sahiplendirmeler s "
               "JOIN hayvanlar h ON h.id = s.hayvan_id WHERE s.id = %s", (sahiplendirme_id,))
    if not s:
        abort(404)
    barinak_yetkisi(s["barinak_id"])
    islem = request.form.get("islem")
    geri = redirect(url_for("admin_takip.detay", sahiplendirme_id=sahiplendirme_id))

    if islem == "tamamla" and s["durum"] == "takipte":
        eksik = db.deger("SELECT COUNT(*) AS a FROM takipler WHERE sahiplendirme_id = %s AND durum <> 'degerlendirildi'",
                         (sahiplendirme_id,))
        if eksik:
            flash("Tüm haftalar değerlendirilmeden süreç tamamlanamaz.", "hata")
            return geri
        db.calistir("UPDATE sahiplendirmeler SET durum = 'tamamlandi', tamamlanma = %s WHERE id = %s",
                    (datetime.now(), sahiplendirme_id))
        link = url_for("takip.sertifika", sahiplendirme_id=sahiplendirme_id)
        bildir(s["kullanici_id"], f"{s['hayvan_adi']} için takip süreci tamamlandı! Sertifikanız hazır.", link)
        kullaniciya_eposta(s["kullanici_id"], "Sahiplendirme süreci tamamlandı",
                           f"{s['hayvan_adi']} için 1 aylık takip süreci başarıyla tamamlandı. "
                           f"Sahiplendirme sertifikanızı panelinizden görüntüleyip yazdırabilirsiniz.")
        islem_kaydet("Sahiplendirme tamamlandı", f"#{sahiplendirme_id} {s['hayvan_adi']}", "onay", s["barinak_id"])
        flash("Süreç tamamlandı, sertifika oluşturuldu.", "basari")

    elif islem == "basarisiz" and s["durum"] == "takipte":
        neden = request.form.get("neden", "").strip()
        if not neden:
            flash("Olumsuz sonuç için açıklama yazın.", "hata")
            return geri
        db.calistir("UPDATE sahiplendirmeler SET durum = 'basarisiz', tamamlanma = %s, hikaye = %s WHERE id = %s",
                    (datetime.now(), neden, sahiplendirme_id))
        if request.form.get("hayvan_geri"):
            db.calistir("UPDATE hayvanlar SET durum = 'musait' WHERE id = %s", (s["hayvan_id"],))
        if request.form.get("engelle") and bas_admin_mi():  # üyeyi tüm siteden engellemek baş adminin işi
            db.calistir("UPDATE kullanicilar SET engelli = 1, engel_nedeni = %s WHERE id = %s",
                        (f"Sahiplendirme takibi olumsuz sonuçlandı: {neden}"[:255], s["kullanici_id"]))
        islem_kaydet("Sahiplendirme olumsuz", f"#{sahiplendirme_id} {s['hayvan_adi']}: {neden}", "onay",
                     s["barinak_id"])
        flash("Süreç olumsuz olarak kapatıldı.", "bilgi")

    elif islem == "mutlu_son" and s["durum"] == "tamamlandi":
        db.calistir("UPDATE sahiplendirmeler SET mutlu_son = %s, hikaye = %s WHERE id = %s",
                    (1 if request.form.get("yayinla") else 0, request.form.get("hikaye", "").strip(), sahiplendirme_id))
        flash("Mutlu son bilgisi kaydedildi.", "basari")
    return geri
