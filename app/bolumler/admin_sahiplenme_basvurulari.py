"""
ADMİN: SAHİPLENME BAŞVURULARI
=============================
Başvuruları inceleme, onaylama (4 haftalık takip başlar) ve reddetme.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/basvurular/                        admin_basvuru_liste()  ->  templates/admin/sahiplenme_basvurulari.html
    /admin/basvurular/<int:basvuru_id>        admin_basvuru_detay()  ->  templates/admin/sahiplenme_basvurusu_detayi.html
    /admin/basvurular/<int:basvuru_id>/islem  islem()  ->  (form işlemi)
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from app import db
from app.bolumler.admin_hayvanlar import yetkili_hayvan
from app.bolumler.sahiplenme_basvurusu import hayvan_durumunu_guncelle
from app.yardimcilar.bildirim import bildir, islem_kaydet, kullaniciya_eposta
from app.yardimcilar.guvenlik import admin_gerekli, barinak_kosulu, barinak_yetkisi
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala


admin_basvuru_bp = Blueprint("admin_basvuru", __name__, url_prefix="/admin/basvurular")


# ======================================================================
# ADMİN: BAŞVURULAR (/admin/basvurular)
# ======================================================================


# Başvuru akışı:  beklemede -> inceleniyor -> onaylandi / reddedildi
# Onaylanınca:
#   - sahiplendirme kaydı ve 4 haftalık takip oluşur
#   - hayvan 'sahiplenildi' olur
#   - aynı hayvana yapılmış diğer aktif başvurular gerekçeyle reddedilir


HAZIR_RED_NEDENLERI = [
    "Yaşam koşulları bu hayvanın ihtiyaçlarına uygun değil",
    "Hayvan evde uzun süre yalnız kalacak",
    "Ev sahibi izni bulunmuyor",
    "Başvuru bilgileri eksik veya tutarsız",
    "Hayvan başka bir aileye sahiplendirildi",
]


@admin_basvuru_bp.before_request
def _yetki_admin_basvurular():
    """
    Adminlere açıktır. Barınak admini sadece KENDİ barınağındaki hayvanlara gelen başvuruları
    görür ve sonuçlandırır (yetkili_hayvan ile kontrol edilir).
    """
    return admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvurular/  [GET]
# HTML  : templates/admin/sahiplenme_basvurulari.html
# ----------------------------------------------------------------------
@admin_basvuru_bp.route("/", endpoint="liste")
def admin_basvuru_liste():
    """Sahiplenme başvurularının listesi (duruma göre filtrelenebilir)."""
    durum = request.args.get("durum", "aktif")
    kosul, p = barinak_kosulu("h.barinak_id")
    kosullar = [kosul]
    if durum == "aktif":
        kosullar.append("b.durum IN ('beklemede', 'inceleniyor')")
    elif durum in ETIKETLER["basvuru_durum"]:
        kosullar.append("b.durum = %s")
        p.append(durum)
    else:
        kosullar.append("1 = 1")
    sql = ("SELECT b.*, h.ad AS hayvan_adi, h.tur, br.ad AS barinak_adi, k.ad_soyad, k.engelli FROM basvurular b "
           "JOIN hayvanlar h ON h.id = b.hayvan_id LEFT JOIN barinaklar br ON br.id = h.barinak_id "
           "JOIN kullanicilar k ON k.id = b.kullanici_id "
           "WHERE " + " AND ".join(kosullar) + " ORDER BY b.id DESC")
    sayfa = sayfala(db, sql, p, request.args.get("sayfa", 1, type=int), adet=20)
    return render_template("admin/sahiplenme_basvurulari.html", sayfa=sayfa, durum=durum)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvurular/<int:basvuru_id>  [GET]
# HTML  : templates/admin/sahiplenme_basvurusu_detayi.html
# ----------------------------------------------------------------------
@admin_basvuru_bp.route("/<int:basvuru_id>", endpoint="detay")
def admin_basvuru_detay(basvuru_id):
    """Tek bir başvurunun tüm bilgileri, başvuranın diğer başvuruları ve işlem butonları."""
    b = db.tek("SELECT * FROM basvurular WHERE id = %s", (basvuru_id,))
    if not b:
        abort(404)
    hayvan = yetkili_hayvan(b["hayvan_id"])  # başka barınağın başvurusuysa 403
    kullanici = db.tek("SELECT * FROM kullanicilar WHERE id = %s", (b["kullanici_id"],))
    rakipler = db.hepsi(  # aynı hayvana yapılan diğer başvurular (karşılaştırma için)
        "SELECT b.*, k.ad_soyad FROM basvurular b JOIN kullanicilar k ON k.id = b.kullanici_id "
        "WHERE b.hayvan_id = %s AND b.id <> %s ORDER BY b.id", (b["hayvan_id"], basvuru_id))
    gecmis = db.hepsi(  # bu kişinin önceki sahiplendirmeleri
        "SELECT s.*, h.ad AS hayvan_adi FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
        "WHERE s.kullanici_id = %s ORDER BY s.id DESC", (b["kullanici_id"],))
    return render_template("admin/sahiplenme_basvurusu_detayi.html", b=b, hayvan=hayvan, kullanici=kullanici,
                           rakipler=rakipler, gecmis=gecmis, red_nedenleri=HAZIR_RED_NEDENLERI)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvurular/<int:basvuru_id>/islem  [POST]
# ----------------------------------------------------------------------
@admin_basvuru_bp.route("/<int:basvuru_id>/islem", methods=["POST"])
def islem(basvuru_id):
    """Başvuru üzerinde işlem: not kaydet, incelemeye al, onayla ya da reddet."""
    b = db.tek("SELECT b.*, h.ad AS hayvan_adi, h.durum AS hayvan_durum, h.barinak_id FROM basvurular b "
               "JOIN hayvanlar h ON h.id = b.hayvan_id WHERE b.id = %s", (basvuru_id,))
    if not b:
        abort(404)
    barinak_yetkisi(b["barinak_id"])
    islem_adi = request.form.get("islem")
    simdi = datetime.now()
    geri = redirect(url_for("admin_basvuru.detay", basvuru_id=basvuru_id))

    if islem_adi == "not":
        db.calistir("UPDATE basvurular SET admin_notu = %s WHERE id = %s",
                    (request.form.get("admin_notu", "").strip(), basvuru_id))
        flash("Not kaydedildi.", "basari")
        return geri

    if b["durum"] not in ("beklemede", "inceleniyor"):
        flash("Bu başvuru zaten sonuçlanmış.", "uyari")
        return geri

    if islem_adi == "inceleniyor":
        db.calistir("UPDATE basvurular SET durum = 'inceleniyor', guncelleme = %s WHERE id = %s", (simdi, basvuru_id))
        bildir(b["kullanici_id"], f"{b['hayvan_adi']} için başvurunuz incelemeye alındı",
               url_for("panel.basvurularim"))
        islem_kaydet("Başvuru incelemeye alındı", f"#{basvuru_id} {b['hayvan_adi']}", "guncelleme", b["barinak_id"])
        flash("Başvuru 'İnceleniyor' durumuna alındı.", "basari")

    elif islem_adi == "reddet":
        neden = request.form.get("red_nedeni_ozel", "").strip() or request.form.get("red_nedeni", "")
        if not neden:
            flash("Ret gerekçesi yazmalısınız.", "hata")
            return geri
        _reddet(basvuru_id, b["kullanici_id"], b["hayvan_adi"], neden, simdi)
        hayvan_durumunu_guncelle(b["hayvan_id"])
        islem_kaydet("Başvuru reddedildi", f"#{basvuru_id} {b['hayvan_adi']}: {neden}", "onay", b["barinak_id"])
        flash("Başvuru reddedildi ve kullanıcıya bildirildi.", "bilgi")

    elif islem_adi == "onayla":
        if b["hayvan_durum"] not in ("musait", "surecte"):
            flash("Bu hayvan şu anda sahiplendirilemez (durumunu kontrol edin).", "hata")
            return geri
        sahiplendirme_id = _onayla(b, simdi)
        flash("Başvuru onaylandı. 4 haftalık takip süreci başladı.", "basari")
        return redirect(url_for("admin_takip.detay", sahiplendirme_id=sahiplendirme_id))
    return geri


def _reddet(basvuru_id, kullanici_id, hayvan_adi, neden, simdi):
    """Başvuruyu reddeder ve başvurana bildirim + e-posta gönderir."""
    db.calistir("UPDATE basvurular SET durum = 'reddedildi', red_nedeni = %s, guncelleme = %s WHERE id = %s",
                (neden[:255], simdi, basvuru_id))
    bildir(kullanici_id, f"{hayvan_adi} için başvurunuz olumsuz sonuçlandı", url_for("panel.basvurularim"))
    kullaniciya_eposta(kullanici_id, "Başvurunuz hakkında",
                       f"{hayvan_adi} için yaptığınız başvuru maalesef olumsuz sonuçlandı.\nGerekçe: {neden}\n\n"
                       f"Yuva bekleyen diğer dostlarımıza göz atmayı unutmayın.")


def _onayla(b, simdi):
    """Başvuruyu onaylar: sahiplendirme kaydı ve 4 haftalık takip kayıtları oluşturulur, hayvanın diğer başvuruları kapatılır."""
    hafta_sayisi = current_app.config["TAKIP_HAFTA_SAYISI"]
    bugun = date.today()
    db.calistir("UPDATE basvurular SET durum = 'onaylandi', guncelleme = %s WHERE id = %s", (simdi, b["id"]))
    sahiplendirme_id = db.calistir(
        "INSERT INTO sahiplendirmeler (basvuru_id, kullanici_id, hayvan_id, baslangic) VALUES (%s, %s, %s, %s)",
        (b["id"], b["kullanici_id"], b["hayvan_id"], bugun))
    for hafta in range(1, hafta_sayisi + 1):
        db.calistir("INSERT INTO takipler (sahiplendirme_id, hafta, son_tarih) VALUES (%s, %s, %s)",
                    (sahiplendirme_id, hafta, bugun + timedelta(days=7 * hafta)))
    db.calistir("UPDATE hayvanlar SET durum = 'sahiplenildi' WHERE id = %s", (b["hayvan_id"],))

    # Aynı hayvana yapılmış diğer aktif başvuruları kapat
    for diger in db.hepsi("SELECT id, kullanici_id FROM basvurular WHERE hayvan_id = %s AND id <> %s "
                          "AND durum IN ('beklemede', 'inceleniyor')", (b["hayvan_id"], b["id"])):
        _reddet(diger["id"], diger["kullanici_id"], b["hayvan_adi"], "Hayvan başka bir aileye sahiplendirildi", simdi)

    link = url_for("takip.ozet", sahiplendirme_id=sahiplendirme_id)
    bildir(b["kullanici_id"], f"Tebrikler! {b['hayvan_adi']} için başvurunuz onaylandı", link)
    kullaniciya_eposta(b["kullanici_id"], "Başvurunuz onaylandı!",
                       f"{b['hayvan_adi']} için başvurunuz onaylandı. Yeni dostunuzla mutlu bir hayat dileriz.\n\n"
                       f"Önümüzdeki {hafta_sayisi} hafta boyunca her hafta fotoğraf ve kısa bir form yüklemeniz "
                       f"gerekiyor. Yükleme tarihlerinizi panelinizdeki 'Sahiplendiklerim' bölümünden görebilirsiniz.")
    islem_kaydet("Başvuru onaylandı", f"#{b['id']} {b['hayvan_adi']} -> sahiplendirme #{sahiplendirme_id}", "onay",
                 b["barinak_id"])
    return sahiplendirme_id
