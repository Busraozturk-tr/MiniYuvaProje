"""
ADMİN PANELİ: GİRİŞ, ÖZET, KULLANICILAR, RAPORLAR
=================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/admin.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/giris                                  giris()  ->  templates/admin/giris.html
    /admin/                                       ozet()  ->  templates/admin/ozet.html
    /admin/loglar                                 loglar()  ->  templates/admin/islem_gecmisi.html
    /admin/kullanicilar/                          liste()  ->  templates/admin/kullanicilar.html
    /admin/kullanicilar/<int:kullanici_id>        detay()  ->  templates/admin/kullanici_detayi.html
    /admin/kullanicilar/<int:kullanici_id>/islem  islem()  ->  (form işlemi)
    /admin/raporlar/                              index()  ->  templates/admin/raporlar.html
    /admin/raporlar/excel/<tur>                   excel()  ->  (yönlendirme/dosya)
    /admin/raporlar/yazdir                        yazdir()  ->  templates/admin/rapor_yazdir.html

Barınak admini başvurusu, admin onayları ve barınak yönetimi: app/bolumler/barinaklar.py
Admin iç sohbet: app/bolumler/admin_sohbet.py
"""
from datetime import date, datetime, timedelta
from io import BytesIO

from flask import Blueprint, abort, flash, g, redirect, render_template, request, send_file, session, url_for
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.bolumler.bagis import ay_basi, aylik_durum, tarih_araligi
from app.yardimcilar.bildirim import eposta_gonder, islem_kaydet
from app.yardimcilar.guvenlik import (admin_gerekli, admin_mi, barinak_kosulu, bas_admin_gerekli, bas_admin_mi,
                                     benim_barinagim, giris_engeli, guvenli_hedef)
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import etiket, gunluk, sayfala, tarih, tarihsaat



admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

admin_kullanici_bp = Blueprint("admin_kullanici", __name__, url_prefix="/admin/kullanicilar")

admin_rapor_bp = Blueprint("admin_rapor", __name__, url_prefix="/admin/raporlar")



# ======================================================================
# ADMİN: GİRİŞ, ÖZET, İŞLEM GEÇMİŞİ (/admin)
# ======================================================================


# /admin/giris    admin girişi (baş admin + ONAYLI barınak adminleri)
# /admin          özet: sayılar, bağış çubukları, aylık sahiplendirme grafiği,
#                 yaklaşan aşılar, gecikmiş takipler
#                 (barınak admini sadece kendi barınağının sayılarını görür)
# /admin/loglar   işlem geçmişi (audit log): hangi admin ne zaman ne yaptı - SADECE baş admin


AY_ADLARI = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]


@admin_bp.before_request
def _yetki_admin_panel():
    """Giriş sayfası dışındaki tüm sayfalar sadece admin içindir; işlem geçmişi sadece baş admine açıktır."""
    if request.endpoint == "admin.giris":
        return None
    if request.endpoint == "admin.loglar":
        return bas_admin_gerekli(lambda: None)()
    return admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/giris  [GET, POST]
# HTML  : templates/admin/giris.html
# ----------------------------------------------------------------------
@admin_bp.route("/giris", methods=["GET", "POST"])
def giris():
    """
    Admin giriş sayfası (baş admin ve barınak adminleri).
    Onay bekleyen ya da reddedilen barınak adminleri giriş yapamaz; nedeni ekranda yazar.
    """
    if admin_mi():
        return redirect(url_for("admin.ozet"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        kullanici = db.tek("SELECT * FROM kullanicilar WHERE email = %s "
                           "AND rol IN ('bas_admin', 'barinak_admin')", (email,))
        if not kullanici or not check_password_hash(kullanici["sifre_hash"], request.form.get("sifre", "")):
            flash("E-posta ya da şifre hatalı.", "hata")
        elif giris_engeli(kullanici):
            flash(giris_engeli(kullanici), "hata")
        else:
            session.clear()
            session["kullanici_id"] = kullanici["id"]
            g.kullanici = kullanici
            islem_kaydet("Admin girişi", kullanici["email"])
            return redirect(guvenli_hedef(request.args.get("sonraki"), url_for("admin.ozet")))
    return render_template("admin/giris.html")


def _son_alti_ay():
    """Son 6 ayın sahiplendirme sayıları -> [{'ad': 'Kas', 'sayi': 3, 'yuzde': 60}, ...]"""
    bugun = date.today()
    aylar = []
    yil, ay = bugun.year, bugun.month
    for _ in range(6):
        aylar.insert(0, (yil, ay))
        ay -= 1
        if ay == 0:
            yil, ay = yil - 1, 12
    baslangic = date(aylar[0][0], aylar[0][1], 1)
    sayac = {a: 0 for a in aylar}
    kosul, p = barinak_kosulu("h.barinak_id")
    for s in db.hepsi("SELECT s.baslangic FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
                      f"WHERE s.baslangic >= %s AND {kosul}", [baslangic] + p):
        d = gunluk(s["baslangic"])
        if (d.year, d.month) in sayac:
            sayac[(d.year, d.month)] += 1
    en_cok = max(sayac.values()) or 1
    return [{"ad": AY_ADLARI[m - 1], "sayi": n, "yuzde": round(n * 100 / en_cok)} for (y, m), n in sayac.items()]


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/  [GET]
# HTML  : templates/admin/ozet.html
# ----------------------------------------------------------------------
@admin_bp.route("/")
def ozet():
    """
    Admin ana sayfası (dashboard): sayılar, bekleyen işler, yaklaşan aşılar.
    Barınak admini sadece kendi barınağının rakamlarını görür (h = hayvanlar tablosu).
    """
    bugun = date.today()
    kosul, p = barinak_kosulu("h.barinak_id")          # baş admin: "1 = 1"
    bagis_kosul, bp = barinak_kosulu("barinak_id")

    def say(sql, ek=()):
        """Kısa yardımcı: verilen COUNT sorgusunun sonucunu sayı olarak döndürür."""
        return db.deger(sql, list(ek)) or 0

    sayilar = {
        "musait": say(f"SELECT COUNT(*) AS a FROM hayvanlar h WHERE durum IN ('musait', 'surecte') AND {kosul}", p),
        "bekleyen_basvuru": say("SELECT COUNT(*) AS a FROM basvurular b JOIN hayvanlar h ON h.id = b.hayvan_id "
                                f"WHERE b.durum IN ('beklemede', 'inceleniyor') AND {kosul}", p),
        "aktif_takip": say("SELECT COUNT(*) AS a FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
                           f"WHERE s.durum = 'takipte' AND {kosul}", p),
        "degerlendirilecek": say("SELECT COUNT(*) AS a FROM takipler t JOIN sahiplendirmeler s ON s.id = t.sahiplendirme_id "
                                 f"JOIN hayvanlar h ON h.id = s.hayvan_id WHERE t.durum = 'gonderildi' AND {kosul}", p),
        "geciken": say("SELECT COUNT(*) AS a FROM takipler t JOIN sahiplendirmeler s ON s.id = t.sahiplendirme_id "
                       "JOIN hayvanlar h ON h.id = s.hayvan_id "
                       f"WHERE s.durum = 'takipte' AND t.durum = 'bekliyor' AND t.son_tarih < %s AND {kosul}",
                       [bugun] + p),
        "bu_ay_bagis": float(db.deger("SELECT COALESCE(SUM(tutar), 0) AS t FROM bagislar WHERE durum = 'odendi' "
                                      f"AND olusturma >= %s AND {bagis_kosul}", [ay_basi()] + bp) or 0),
        "toplam_sahiplenen": say("SELECT COUNT(*) AS a FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
                                 f"WHERE s.durum <> 'basarisiz' AND {kosul}", p),
    }
    if bas_admin_mi():  # bu sayılar sadece baş admini ilgilendirir
        sayilar.update({
            "onay_ilan": say("SELECT COUNT(*) AS a FROM kayip_ilanlari WHERE durum = 'onay_bekliyor'"),
            "sikayet": say("SELECT COUNT(*) AS a FROM sikayetler WHERE durum = 'acik'"),
            "gonullu": say("SELECT COUNT(*) AS a FROM gonullu_basvurulari WHERE durum = 'beklemede'")
                       + say("SELECT COUNT(*) AS a FROM gecici_yuva_basvurulari WHERE durum = 'beklemede'"),
            "barinak": say("SELECT COUNT(*) AS a FROM barinaklar WHERE durum = 'aktif'"),
        })
    asilar = db.hepsi(
        "SELECT sk.*, h.ad AS hayvan_adi FROM saglik_kayitlari sk JOIN hayvanlar h ON h.id = sk.hayvan_id "
        "WHERE sk.sonraki_tarih IS NOT NULL AND sk.sonraki_tarih <= %s AND h.durum IN ('musait', 'surecte', 'gecici_yuvada') "
        f"AND {kosul} ORDER BY sk.sonraki_tarih LIMIT 10", [bugun + timedelta(days=14)] + p)
    gecikenler = db.hepsi(
        "SELECT t.*, s.id AS sid, h.ad AS hayvan_adi, k.ad_soyad FROM takipler t "
        "JOIN sahiplendirmeler s ON s.id = t.sahiplendirme_id JOIN hayvanlar h ON h.id = s.hayvan_id "
        "JOIN kullanicilar k ON k.id = s.kullanici_id "
        f"WHERE s.durum = 'takipte' AND t.durum = 'bekliyor' AND t.son_tarih < %s AND {kosul} "
        "ORDER BY t.son_tarih LIMIT 10", [bugun] + p)
    log_kosul, lp = barinak_kosulu("l.barinak_id")
    loglar = db.hepsi("SELECT l.*, k.ad_soyad FROM islem_kayitlari l LEFT JOIN kullanicilar k ON k.id = l.kullanici_id "
                      f"WHERE {log_kosul} ORDER BY l.id DESC LIMIT 8", lp)
    barinak = None
    if not bas_admin_mi():
        barinak = db.tek("SELECT * FROM barinaklar WHERE id = %s", (benim_barinagim(),))
    return render_template("admin/ozet.html", sayilar=sayilar, bagis=aylik_durum(benim_barinagim()), aylar=_son_alti_ay(),
                  asilar=asilar, gecikenler=gecikenler, loglar=loglar, barinak=barinak)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/loglar  [GET]
# HTML  : templates/admin/islem_gecmisi.html
# ----------------------------------------------------------------------
@admin_bp.route("/loglar")
def loglar():
    """
    İşlem geçmişi (audit log) - sadece baş admin.
    Barınak adminlerinin yaptığı ekleme, silme ve güncellemeler burada görünür.
    Filtreler: barınak, admin, işlem türü, tarih aralığı.
    """
    secim = {k: request.args.get(k, "") for k in ("barinak", "admin", "tur", "baslangic", "bitis")}
    kosullar, p = ["1 = 1"], []
    if secim["barinak"].isdigit():
        kosullar.append("l.barinak_id = %s")
        p.append(int(secim["barinak"]))
    if secim["admin"].isdigit():
        kosullar.append("l.kullanici_id = %s")
        p.append(int(secim["admin"]))
    if secim["tur"] in ETIKETLER["islem_tur"]:
        kosullar.append("l.tur = %s")
        p.append(secim["tur"])
    bas, bit = tarih_araligi(request.args)
    if bas:
        kosullar.append("l.olusturma >= %s")
        p.append(bas)
    if bit:
        kosullar.append("l.olusturma < %s")
        p.append(bit)
    sql = ("SELECT l.*, k.ad_soyad, k.rol, b.ad AS barinak_adi FROM islem_kayitlari l "
           "LEFT JOIN kullanicilar k ON k.id = l.kullanici_id LEFT JOIN barinaklar b ON b.id = l.barinak_id "
           "WHERE " + " AND ".join(kosullar) + " ORDER BY l.id DESC")
    sayfa = sayfala(db, sql, p, request.args.get("sayfa", 1, type=int), adet=30)
    barinaklar = db.hepsi("SELECT id, ad FROM barinaklar ORDER BY ad")
    adminler = db.hepsi("SELECT id, ad_soyad, rol FROM kullanicilar WHERE rol IN ('bas_admin', 'barinak_admin') "
                        "ORDER BY ad_soyad")
    return render_template("admin/islem_gecmisi.html", sayfa=sayfa, secim=secim, barinaklar=barinaklar, adminler=adminler)


# ======================================================================
# ADMİN: KULLANICILAR (/admin/kullanicilar)
# ======================================================================


# - Kullanıcı listesi ve arama
# - Kullanıcı detayı: başvuruları, sahiplendirmeleri, ilanları
# - Engelleme / engeli kaldırma (engelli kullanıcı giriş yapamaz, başvuru yapamaz)
# - Şifre yenileme: üye ya da barınak admini şifresini unutursa baş admin yeni şifre belirler
#   (şifre veritabanına yine hash'lenerek yazılır; kişiye e-postayla bilgi gider)
# - Baş admin yapma / baş adminliği kaldırma
#   (barınak adminleri burada değil, Admin Onayları sayfasında yönetilir)
# Bu sayfalar SADECE baş admine açıktır.


@admin_kullanici_bp.before_request
def _yetki_admin_kullanicilar():
    """Bu sayfalar sadece baş admin içindir; her istekten önce kontrol edilir."""
    return bas_admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/kullanicilar/  [GET]
# HTML  : templates/admin/kullanicilar.html
# ----------------------------------------------------------------------
@admin_kullanici_bp.route("/")
def liste():
    """Üye listesi (arama ve filtre ile)."""
    kelime = request.args.get("kelime", "").strip()
    filtre = request.args.get("filtre", "")
    kosullar, p = ["1 = 1"], []
    if kelime:
        kosullar.append("(u.ad_soyad LIKE %s OR u.email LIKE %s)")
        p += [f"%{kelime}%"] * 2
    if filtre == "engelli":
        kosullar.append("u.engelli = 1")
    elif filtre in ("bas_admin", "barinak_admin"):
        kosullar.append("rol = %s")
        p.append(filtre)
    sql = ("SELECT u.*, b.ad AS barinak_adi FROM kullanicilar u LEFT JOIN barinaklar b ON b.id = u.barinak_id "
           "WHERE " + " AND ".join(kosullar) + " ORDER BY u.id DESC")
    sayfa = sayfala(db, sql, p, request.args.get("sayfa", 1, type=int), adet=25)
    return render_template("admin/kullanicilar.html", sayfa=sayfa, kelime=kelime, filtre=filtre)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/kullanicilar/<int:kullanici_id>  [GET]
# HTML  : templates/admin/kullanici_detayi.html
# ----------------------------------------------------------------------
@admin_kullanici_bp.route("/<int:kullanici_id>")
def detay(kullanici_id):
    """Tek bir üyenin bilgileri, başvuruları, ilanları ve bağışları."""
    k = db.tek("SELECT u.*, b.ad AS barinak_adi FROM kullanicilar u LEFT JOIN barinaklar b ON b.id = u.barinak_id "
               "WHERE u.id = %s", (kullanici_id,))
    if not k:
        abort(404)
    basvurular = db.hepsi("SELECT b.*, h.ad AS hayvan_adi FROM basvurular b JOIN hayvanlar h ON h.id = b.hayvan_id "
                          "WHERE b.kullanici_id = %s ORDER BY b.id DESC", (kullanici_id,))
    sahiplendirmeler = db.hepsi("SELECT s.*, h.ad AS hayvan_adi FROM sahiplendirmeler s JOIN hayvanlar h "
                                "ON h.id = s.hayvan_id WHERE s.kullanici_id = %s ORDER BY s.id DESC", (kullanici_id,))
    ilanlar = db.hepsi("SELECT * FROM kayip_ilanlari WHERE kullanici_id = %s ORDER BY id DESC", (kullanici_id,))
    sikayet_sayisi = db.deger(
        "SELECT COUNT(*) AS a FROM sikayetler s WHERE "
        "(s.hedef_tip = 'konu' AND s.hedef_id IN (SELECT id FROM forum_konulari WHERE kullanici_id = %s)) OR "
        "(s.hedef_tip = 'yorum' AND s.hedef_id IN (SELECT id FROM forum_yorumlari WHERE kullanici_id = %s)) OR "
        "(s.hedef_tip = 'ilan' AND s.hedef_id IN (SELECT id FROM kayip_ilanlari WHERE kullanici_id = %s)) OR "
        "(s.hedef_tip = 'mesaj' AND s.hedef_id IN (SELECT id FROM mesajlar WHERE gonderen_id = %s))",
        (kullanici_id,) * 4) or 0
    return render_template("admin/kullanici_detayi.html", k=k, basvurular=basvurular,
                           sahiplendirmeler=sahiplendirmeler, ilanlar=ilanlar, sikayet_sayisi=sikayet_sayisi)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/kullanicilar/<int:kullanici_id>/islem  [POST]
# ----------------------------------------------------------------------
@admin_kullanici_bp.route("/<int:kullanici_id>/islem", methods=["POST"])
def islem(kullanici_id):
    """Üyeyi engeller, engelini kaldırır ya da rolünü değiştirir (üye <-> baş admin)."""
    k = db.tek("SELECT * FROM kullanicilar WHERE id = %s", (kullanici_id,))
    if not k:
        abort(404)
    if kullanici_id == g.kullanici["id"]:
        flash("Kendi hesabınız üzerinde bu işlemi yapamazsınız.", "uyari")
        return redirect(url_for("admin_kullanici.detay", kullanici_id=kullanici_id))
    islem_adi = request.form.get("islem")
    if islem_adi == "engelle":
        neden = request.form.get("neden", "").strip()
        if not neden:
            flash("Engelleme nedeni yazın.", "hata")
        else:
            db.calistir("UPDATE kullanicilar SET engelli = 1, engel_nedeni = %s WHERE id = %s",
                        (neden[:255], kullanici_id))
            # engellenen kişinin bekleyen başvuruları iptal edilir
            db.calistir("UPDATE basvurular SET durum = 'iptal' WHERE kullanici_id = %s "
                        "AND durum IN ('beklemede', 'inceleniyor')", (kullanici_id,))
            islem_kaydet("Kullanıcı engellendi", f"{k['email']}: {neden}", "guncelleme")
            flash("Kullanıcı engellendi.", "basari")
    elif islem_adi == "sifre":
        yeni = request.form.get("yeni_sifre", "")
        if len(yeni) < 8:
            flash("Yeni şifre en az 8 karakter olmalı.", "hata")
        elif yeni != request.form.get("yeni_sifre_tekrar", ""):
            flash("Şifreler eşleşmiyor.", "hata")
        else:
            db.calistir("UPDATE kullanicilar SET sifre_hash = %s WHERE id = %s",
                        (generate_password_hash(yeni), kullanici_id))
            # Şifrenin kendisi log'a ve e-postaya YAZILMAZ; sadece değiştiği bilgisi gider.
            islem_kaydet("Kullanıcının şifresi yenilendi", k["email"], "guncelleme", k["barinak_id"])
            eposta_gonder(k["email"], "Şifreniz yenilendi",
                          f"Merhaba {k['ad_soyad']},\n\nMini Yuva hesabınızın şifresi site yöneticisi tarafından "
                          f"yenilendi. Yeni şifrenizi yöneticiden öğrenebilirsiniz. Giriş yaptıktan sonra "
                          f"Profil sayfasından kendi şifrenizi belirlemenizi öneririz.\n\nMini Yuva")
            flash(f"{k['ad_soyad']} kullanıcısının şifresi yenilendi. Yeni şifreyi kişiye siz iletin.", "basari")
    elif islem_adi == "engeli_kaldir":
        db.calistir("UPDATE kullanicilar SET engelli = 0, engel_nedeni = NULL WHERE id = %s", (kullanici_id,))
        islem_kaydet("Kullanıcı engeli kaldırıldı", k["email"], "guncelleme")
        flash("Engel kaldırıldı.", "basari")
    elif islem_adi == "rol":
        if k["rol"] == "barinak_admin":
            flash("Barınak adminleri Admin Onayları sayfasından yönetilir.", "uyari")
        else:
            yeni = "kullanici" if k["rol"] == "bas_admin" else "bas_admin"
            db.calistir("UPDATE kullanicilar SET rol = %s, admin_durum = %s, barinak_id = NULL WHERE id = %s",
                        (yeni, "onaylandi" if yeni == "bas_admin" else None, kullanici_id))
            islem_kaydet("Kullanıcı rolü değişti", f"{k['email']} -> {yeni}", "guncelleme")
            flash("Kullanıcının rolü değiştirildi.", "basari")
    return redirect(url_for("admin_kullanici.detay", kullanici_id=kullanici_id))


# ======================================================================
# ADMİN: RAPORLAR (/admin/raporlar)
# ======================================================================


# - Excel (.xlsx) indirme: hayvanlar, başvurular, sahiplendirmeler, bağışlar, kayıp ilanları
# - Yazdırılabilir özet rapor: tarayıcıda Ctrl+P -> "PDF olarak kaydet" ile PDF alınır
# Tarih aralığı seçilebilir.


@admin_rapor_bp.before_request
def _yetki_admin_raporlar():
    """Raporlar tüm barınakları kapsadığı için sadece baş admine açıktır."""
    return bas_admin_gerekli(lambda: None)()


def _aralik_kosulu(sutun):
    """Formdaki başlangıç-bitiş tarihine göre SQL'e eklenecek WHERE koşulunu hazırlar."""
    bas, bit = tarih_araligi(request.args)
    kosullar, p = [], []
    if bas:
        kosullar.append(f"{sutun} >= %s")
        p.append(bas)
    if bit:
        kosullar.append(f"{sutun} < %s")
        p.append(bit)
    return (" AND ".join(kosullar) or "1 = 1"), p


# Her rapor: başlık, sütun başlıkları, veri getiren fonksiyon
def _hayvanlar():
    """Hayvanlar raporunun satırları."""
    kosul, p = _aralik_kosulu("h.olusturma")
    satirlar = db.hepsi("SELECT h.*, br.ad AS barinak_adi FROM hayvanlar h LEFT JOIN barinaklar br ON br.id = h.barinak_id "
                        f"WHERE {kosul} ORDER BY h.id", p)
    return [[h["id"], h["ad"], h["barinak_adi"] or "", etiket(h["tur"], "tur"), h["cins"] or "", etiket(h["cinsiyet"], "cinsiyet"),
             h["yas_ay"], etiket(h["durum"], "hayvan_durum"), "Evet" if h["asili"] else "Hayır",
             "Evet" if h["kisir"] else "Hayır", tarih(h["barinaga_gelis"])] for h in satirlar]


def _basvurular():
    """Başvurular raporunun satırları."""
    kosul, p = _aralik_kosulu("b.olusturma")
    satirlar = db.hepsi("SELECT b.*, h.ad AS hayvan_adi, k.ad_soyad, k.email FROM basvurular b "
                        "JOIN hayvanlar h ON h.id = b.hayvan_id JOIN kullanicilar k ON k.id = b.kullanici_id "
                        f"WHERE {kosul} ORDER BY b.id", p)
    return [[b["id"], tarihsaat(b["olusturma"]), b["hayvan_adi"], b["ad_soyad"], b["email"],
             etiket(b["ev_tipi"], "ev_tipi"), etiket(b["durum"], "basvuru_durum"), b["red_nedeni"] or ""]
            for b in satirlar]


def _sahiplendirmeler():
    """Sahiplendirmeler raporunun satırları."""
    kosul, p = _aralik_kosulu("s.baslangic")
    satirlar = db.hepsi("SELECT s.*, h.ad AS hayvan_adi, k.ad_soyad, "
                        "(SELECT COUNT(*) FROM takipler t WHERE t.sahiplendirme_id = s.id AND t.durum <> 'bekliyor') AS yuklenen "
                        "FROM sahiplendirmeler s JOIN hayvanlar h ON h.id = s.hayvan_id "
                        f"JOIN kullanicilar k ON k.id = s.kullanici_id WHERE {kosul} ORDER BY s.id", p)
    return [[s["id"], tarih(s["baslangic"]), s["hayvan_adi"], s["ad_soyad"], f"{s['yuklenen']}/4",
             etiket(s["durum"], "sahiplendirme_durum"), tarih(s["tamamlanma"]) if s["tamamlanma"] else ""]
            for s in satirlar]


def _bagislar():
    """Bağışlar raporunun satırları."""
    kosul, p = _aralik_kosulu("b.olusturma")
    satirlar = db.hepsi("SELECT b.*, br.ad AS barinak_adi FROM bagislar b LEFT JOIN barinaklar br ON br.id = b.barinak_id "
                        f"WHERE b.durum = 'odendi' AND {kosul} ORDER BY b.id", p)
    return [[b["id"], tarihsaat(b["olusturma"]), b["barinak_adi"] or "", etiket(b["kategori"], "bagis_kategori"),
             float(b["tutar"]), "Anonim" if b["anonim"] else (b["ad"] or ""), b["email"] or "",
             "Aylık düzenli" if b["siklik"] == "aylik" else "Tek seferlik", b["odeme_ref"] or ""] for b in satirlar]


def _kayip():
    """Kayıp ilanları raporunun satırları."""
    kosul, p = _aralik_kosulu("olusturma")
    satirlar = db.hepsi(f"SELECT * FROM kayip_ilanlari WHERE {kosul} ORDER BY id", p)
    return [[i["id"], tarih(i["olay_tarihi"]), etiket(i["tip"], "ilan_tip"), i["baslik"], etiket(i["tur"], "tur"),
             i["il"], i["ilce"] or "", etiket(i["durum"], "ilan_durum")] for i in satirlar]


RAPORLAR = {
    "hayvanlar": ("Hayvanlar", ["No", "Ad", "Barınak", "Tür", "Cins", "Cinsiyet", "Yaş (ay)", "Durum", "Aşılı", "Kısır",
                                "Barınağa geliş"], _hayvanlar),
    "basvurular": ("Başvurular", ["No", "Tarih", "Hayvan", "Başvuran", "E-posta", "Ev tipi", "Durum",
                                  "Ret nedeni"], _basvurular),
    "sahiplendirmeler": ("Sahiplendirmeler", ["No", "Başlangıç", "Hayvan", "Sahiplenen", "Takip",
                                              "Durum", "Bitiş"], _sahiplendirmeler),
    "bagislar": ("Bağışlar", ["No", "Tarih", "Barınak", "Kategori", "Tutar (TL)", "Bağışçı", "E-posta",
                              "Sıklık", "Kart"], _bagislar),
    "kayip": ("Kayıp İlanları", ["No", "Olay tarihi", "Tip", "Başlık", "Tür", "İl", "İlçe", "Durum"], _kayip),
}


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/raporlar/  [GET]
# HTML  : templates/admin/raporlar.html
# ----------------------------------------------------------------------
@admin_rapor_bp.route("/")
def index():
    """Raporlar sayfası: tarih aralığı seçilir, Excel indirme ve yazdırma (PDF) bağlantıları buradadır."""
    return render_template("admin/raporlar.html", raporlar=RAPORLAR,
                           baslangic=request.args.get("baslangic", ""), bitis=request.args.get("bitis", ""))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/raporlar/excel/<tur>  [GET]
# ----------------------------------------------------------------------
@admin_rapor_bp.route("/excel/<tur>")
def excel(tur):
    """Seçilen raporu Excel (.xlsx) dosyası olarak indirir (openpyxl kütüphanesi ile)."""
    if tur not in RAPORLAR:
        abort(404)
    baslik, sutunlar, getir = RAPORLAR[tur]
    satirlar = getir()

    kitap = Workbook()
    sayfa = kitap.active
    sayfa.title = baslik[:30]
    sayfa.append([f"Mini Yuva - {baslik} Raporu ({date.today().strftime('%d.%m.%Y')})"])
    sayfa["A1"].font = Font(bold=True, size=13)
    sayfa.append(sutunlar)
    for hucre in sayfa[2]:
        hucre.font = Font(bold=True, color="FFFFFF")
        hucre.fill = PatternFill("solid", fgColor="B07784")
        hucre.alignment = Alignment(horizontal="center")
    for satir in satirlar:
        sayfa.append(satir)
    for i, sutun in enumerate(sutunlar, start=1):  # sütun genişliklerini içeriğe göre ayarla
        en_uzun = max([len(str(sutun))] + [len(str(s[i - 1])) for s in satirlar])
        sayfa.column_dimensions[get_column_letter(i)].width = min(45, en_uzun + 3)
    sayfa.freeze_panes = "A3"

    tampon = BytesIO()
    kitap.save(tampon)
    tampon.seek(0)
    islem_kaydet("Excel raporu indirildi", baslik)
    return send_file(tampon, as_attachment=True, download_name=f"miniyuva_{tur}_{date.today().isoformat()}.xlsx",
                     mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/raporlar/yazdir  [GET]
# HTML  : templates/admin/rapor_yazdir.html
# ----------------------------------------------------------------------
@admin_rapor_bp.route("/yazdir")
def yazdir():
    """Yazdırılabilir özet rapor (tarayıcıdan PDF olarak kaydedilir)."""
    kosul_b, p_b = _aralik_kosulu("olusturma")
    bagis_toplam = db.hepsi(f"SELECT kategori, COUNT(*) AS adet, SUM(tutar) AS toplam FROM bagislar "
                            f"WHERE durum = 'odendi' AND {kosul_b} GROUP BY kategori", p_b)
    basvuru_ozet = db.hepsi(f"SELECT durum, COUNT(*) AS adet FROM basvurular WHERE {kosul_b} GROUP BY durum", p_b)
    kosul_s, p_s = _aralik_kosulu("baslangic")
    sahiplendirme_ozet = db.hepsi(f"SELECT durum, COUNT(*) AS adet FROM sahiplendirmeler WHERE {kosul_s} "
                                  "GROUP BY durum", p_s)
    ilan_ozet = db.hepsi(f"SELECT tip, durum, COUNT(*) AS adet FROM kayip_ilanlari WHERE {kosul_b} "
                         "GROUP BY tip, durum", p_b)
    return render_template("admin/rapor_yazdir.html", bagis_toplam=bagis_toplam, basvuru_ozet=basvuru_ozet,
                           sahiplendirme_ozet=sahiplendirme_ozet, ilan_ozet=ilan_ozet,
                           sahiplendirmeler=_sahiplendirmeler(), baslangic=request.args.get("baslangic", ""),
                           bitis=request.args.get("bitis", ""), olusturma=datetime.now(),
                           genel_bagis=sum(float(b["toplam"] or 0) for b in bagis_toplam), ETIKETLER=ETIKETLER)
