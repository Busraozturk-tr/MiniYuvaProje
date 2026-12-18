"""
BARINAKLAR, BARINAK ADMİNİ BAŞVURUSU VE ADMİN ONAYLARI
======================================================

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/barinaklar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/basvuru/                     basvuru()  ->  templates/admin/barinak_admini_basvurusu.html
    /admin/basvuru/alindi               alindi()  ->  templates/admin/barinak_admini_basvurusu_alindi.html
    /admin/onaylar/                     liste()  ->  templates/admin/admin_onaylari.html
    /admin/onaylar/<int:kullanici_id>   islem()  ->  (form işlemi)
    /admin/barinaklar/                  liste()  ->  templates/admin/barinaklar.html
    /admin/barinaklar/benim             benim()  ->  (yönlendirme/dosya)
    /admin/barinaklar/<int:barinak_id>  detay()  ->  templates/admin/barinak_detayi.html

Mini Yuva birden fazla barınağı tek çatı altında toplar. Bu dosyada:
    - Barınak yetkilisinin "Barınak Admini Başvurusu" (kayıt) sayfası
    - Baş adminin başvuruları onayladığı / reddettiği "Admin Onayları" sayfası
    - Barınak listesi ve barınak bilgileri (IBAN dahil) düzenleme



Akış:
    1) Barınak yetkilisi /admin/basvuru sayfasından kendi bilgileri + BARINAK ADI ile başvurur.
       Hesap rol = 'barinak_admin', admin_durum = 'onay_bekliyor' olarak kaydedilir; giriş yapamaz.
       Barınak adı yeni ise barınak da 'onay_bekliyor' durumunda oluşturulur.
    2) Baş adminin paneline bildirim ve e-posta düşer (/admin/onaylar).
    3) Baş admin onaylarsa hesap 'onaylandi', barınak 'aktif' olur; yetkiliye e-posta gider.
       Reddederse hesap 'reddedildi' olur ve giriş yapamaz.
"""
import re
from datetime import datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from app import db
from app.yardimcilar.bildirim import adminlere_bildir, adminlere_eposta, bildir, eposta_gonder, islem_kaydet
from app.yardimcilar.guvenlik import admin_gerekli, bas_admin_gerekli, bas_admin_mi, barinak_yetkisi, benim_barinagim
from app.yardimcilar.sabitler import ETIKETLER



# Herkese açık: barınak admini başvuru formu
admin_kayit_bp = Blueprint("admin_kayit", __name__, url_prefix="/admin/basvuru")
# Sadece baş admin: başvuruları onaylama / reddetme
admin_onay_bp = Blueprint("admin_onay", __name__, url_prefix="/admin/onaylar")
# Barınak listesi (baş admin) ve barınak bilgileri (baş admin + o barınağın admini)
admin_barinak_bp = Blueprint("admin_barinak", __name__, url_prefix="/admin/barinaklar")



EMAIL_KALIBI = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# ----------------------------------------------------------------------
# IBAN kontrolü
# ----------------------------------------------------------------------
def iban_temizle(metin):
    """Boşlukları siler ve büyük harfe çevirir: 'tr12 0006 ...' -> 'TR120006...'"""
    return re.sub(r"\s+", "", metin or "").upper()


def iban_gecerli_mi(iban):
    """
    Türkiye IBAN'ı mı ve kontrol basamakları doğru mu?
    TR + 24 rakam = 26 karakter. Doğrulama (uluslararası MOD-97 kuralı):
      ilk 4 karakter sona alınır, harfler sayıya çevrilir (A=10 ... Z=35),
      oluşan büyük sayının 97'ye bölümünden kalan 1 olmalıdır.
    """
    if not re.fullmatch(r"TR\d{24}", iban):
        return False
    yeniden = iban[4:] + iban[:4]
    sayi = "".join(str(int(c, 36)) for c in yeniden)  # 'T' -> 29, 'R' -> 27, rakamlar aynı kalır
    return int(sayi) % 97 == 1


def barinak_formunu_oku(f, iban_zorunlu=False):
    """Barınak bilgileri formunu kontrol eder. (veri, hatalar) döndürür."""
    veri = {
        "ad": f.get("ad", "").strip()[:120],
        "sehir": f.get("sehir", "").strip()[:50] or None,
        "adres": f.get("adres", "").strip()[:255] or None,
        "telefon": f.get("telefon", "").strip()[:20] or None,
        "email": f.get("email", "").strip().lower()[:150] or None,
        "iban": iban_temizle(f.get("iban")) or None,
        "iban_alici": f.get("iban_alici", "").strip()[:120] or None,
        "banka": f.get("banka", "").strip()[:80] or None,
        "aciklama": f.get("aciklama", "").strip() or None,
    }
    hatalar = []
    if len(veri["ad"]) < 3:
        hatalar.append("Barınak adı en az 3 karakter olmalı.")
    if veri["email"] and not EMAIL_KALIBI.match(veri["email"]):
        hatalar.append("Barınak e-posta adresi geçersiz.")
    if veri["iban"] or iban_zorunlu:
        if not veri["iban"] or not iban_gecerli_mi(veri["iban"]):
            hatalar.append("IBAN geçersiz. TR ile başlayan 26 karakterlik IBAN'ı kontrol edin.")
        if not veri["iban_alici"]:
            hatalar.append("IBAN için alıcı adını (hesap sahibi) yazın.")
        if not veri["banka"]:
            hatalar.append("IBAN için banka adını yazın.")
    return veri, hatalar


def ad_kullanimda_mi(ad, haric_id=0):
    """Aynı isimde (büyük/küçük harf fark etmeksizin) başka bir barınak var mı?"""
    return db.tek("SELECT id FROM barinaklar WHERE LOWER(ad) = LOWER(%s) AND id <> %s", (ad, haric_id))


# ======================================================================
# BARINAK ADMİNİ BAŞVURUSU (/admin/basvuru)  - herkese açık
# ======================================================================

# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvuru/  [GET, POST]
# HTML  : templates/admin/barinak_admini_basvurusu.html
# ----------------------------------------------------------------------
@admin_kayit_bp.route("/", methods=["GET", "POST"])
def basvuru():
    """
    Barınak yetkilisi kayıt formu. Barınak Adı zorunludur.
    Kayıt 'onay_bekliyor' durumunda açılır; baş admin onaylamadan giriş yapılamaz.
    """
    if g.kullanici:
        flash("Barınak admini başvurusu için önce çıkış yapın.", "uyari")
        return redirect(url_for("anasayfa.index"))
    f = request.form
    if request.method == "POST":
        ad_soyad = f.get("ad_soyad", "").strip()[:100]
        email = f.get("email", "").strip().lower()[:150]
        sifre = f.get("sifre", "")
        barinak_adi = f.get("barinak_adi", "").strip()[:120]
        hatalar = []
        if len(ad_soyad) < 3:
            hatalar.append("Ad soyad en az 3 karakter olmalı.")
        if not EMAIL_KALIBI.match(email):
            hatalar.append("Geçerli bir e-posta adresi girin.")
        if len(sifre) < 8:
            hatalar.append("Şifre en az 8 karakter olmalı.")
        if sifre != f.get("sifre_tekrar", ""):
            hatalar.append("Şifreler eşleşmiyor.")
        if len(barinak_adi) < 3:
            hatalar.append("Barınak adı zorunludur (en az 3 karakter).")
        if not f.get("kvkk"):
            hatalar.append("Devam etmek için KVKK aydınlatma metnini onaylamalısınız.")
        if not hatalar and db.tek("SELECT id FROM kullanicilar WHERE email = %s", (email,)):
            hatalar.append("Bu e-posta adresiyle zaten bir hesap var. Farklı bir e-posta kullanın.")

        mevcut = ad_kullanimda_mi(barinak_adi) if not hatalar else None
        if mevcut:
            durum = db.deger("SELECT durum FROM barinaklar WHERE id = %s", (mevcut["id"],))
            if durum not in ("aktif", "onay_bekliyor"):
                hatalar.append("Bu isimde bir barınak kayıtlı ama şu an başvuru kabul etmiyor. "
                               "Lütfen site yöneticisiyle iletişime geçin.")

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            if mevcut:
                # Aynı isimde barınak zaten varsa yetkili o barınağa ek admin olarak başvurur
                barinak_id = mevcut["id"]
            else:
                barinak_id = db.calistir(
                    "INSERT INTO barinaklar (ad, sehir, telefon, adres, durum) VALUES (%s, %s, %s, %s, 'onay_bekliyor')",
                    (barinak_adi, f.get("sehir") or None, f.get("telefon", "").strip()[:20] or None,
                     f.get("adres", "").strip()[:255] or None))
            db.calistir(
                "INSERT INTO kullanicilar (ad_soyad, email, telefon, sehir, sifre_hash, rol, barinak_id, admin_durum, "
                "kvkk_onay) VALUES (%s, %s, %s, %s, %s, 'barinak_admin', %s, 'onay_bekliyor', 1)",
                (ad_soyad, email, f.get("telefon", "").strip()[:20] or None, f.get("sehir") or None,
                 generate_password_hash(sifre), barinak_id))
            # Baş admine bildirim + e-posta
            adminlere_bildir(f"Yeni barınak admini başvurusu: {ad_soyad} ({barinak_adi})",
                             url_for("admin_onay.liste"))
            adminlere_eposta("Yeni barınak admini başvurusu",
                             f"{ad_soyad} ({email}), \"{barinak_adi}\" barınağı için admin olmak istiyor.\n"
                             f"Başvuruyu yönetim panelindeki Admin Onayları sayfasından onaylayabilir "
                             f"ya da reddedebilirsiniz.")
            eposta_gonder(email, "Barınak admini başvurunuz alındı",
                          f"Merhaba {ad_soyad},\n\n\"{barinak_adi}\" için barınak admini başvurunuz alındı. "
                          f"Başvurunuz baş admin tarafından incelendikten sonra size e-posta ile bilgi verilecek. "
                          f"Onaylanana kadar yönetim paneline giriş yapamazsınız.\n\nMini Yuva")
            return redirect(url_for("admin_kayit.alindi"))

    return render_template("admin/barinak_admini_basvurusu.html", form=f)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/basvuru/alindi  [GET]
# HTML  : templates/admin/barinak_admini_basvurusu_alindi.html
# ----------------------------------------------------------------------
@admin_kayit_bp.route("/alindi")
def alindi():
    """Başvuru gönderildikten sonra gösterilen bilgi sayfası."""
    return render_template("admin/barinak_admini_basvurusu_alindi.html")


# ======================================================================
# BAŞ ADMİN: ADMİN ONAYLARI (/admin/onaylar)
# ======================================================================

@admin_onay_bp.before_request
def _yetki_onaylar():
    """Bu sayfalar sadece baş admin içindir."""
    return bas_admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/onaylar/  [GET]
# HTML  : templates/admin/admin_onaylari.html
# ----------------------------------------------------------------------
@admin_onay_bp.route("/")
def liste():
    """Barınak admini başvuruları. Varsayılan: onay bekleyenler."""
    durum = request.args.get("durum", "onay_bekliyor")
    if durum not in ETIKETLER["admin_durum"]:
        durum = "onay_bekliyor"
    basvurular = db.hepsi(
        "SELECT u.*, b.ad AS barinak_adi, b.durum AS barinak_durum, b.sehir AS barinak_sehir, "
        "(SELECT COUNT(*) FROM kullanicilar x WHERE x.barinak_id = b.id AND x.rol = 'barinak_admin' "
        " AND x.admin_durum = 'onaylandi') AS barinak_admin_sayisi "
        "FROM kullanicilar u LEFT JOIN barinaklar b ON b.id = u.barinak_id "
        "WHERE u.rol = 'barinak_admin' AND u.admin_durum = %s ORDER BY u.id DESC", (durum,))
    sayilar = {d["admin_durum"]: d["adet"] for d in db.hepsi(
        "SELECT admin_durum, COUNT(*) AS adet FROM kullanicilar WHERE rol = 'barinak_admin' GROUP BY admin_durum")}
    return render_template("admin/admin_onaylari.html", basvurular=basvurular, durum=durum, sayilar=sayilar)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/onaylar/<int:kullanici_id>  [POST]
# ----------------------------------------------------------------------
@admin_onay_bp.route("/<int:kullanici_id>", methods=["POST"])
def islem(kullanici_id):
    """Başvuruyu onaylar, reddeder ya da onaylı bir adminin yetkisini kaldırır."""
    k = db.tek("SELECT u.*, b.ad AS barinak_adi FROM kullanicilar u LEFT JOIN barinaklar b ON b.id = u.barinak_id "
               "WHERE u.id = %s AND u.rol = 'barinak_admin'", (kullanici_id,))
    if not k:
        abort(404)
    islem_adi = request.form.get("islem")
    simdi = datetime.now()

    if islem_adi == "onayla":
        db.calistir("UPDATE kullanicilar SET admin_durum = 'onaylandi', admin_red_nedeni = NULL, onay_tarihi = %s "
                    "WHERE id = %s", (simdi, kullanici_id))
        # Barınak ilk kez onaylanıyorsa yayına alınır
        db.calistir("UPDATE barinaklar SET durum = 'aktif' WHERE id = %s AND durum IN ('onay_bekliyor', 'reddedildi')",
                    (k["barinak_id"],))
        islem_kaydet("Barınak admini onaylandı", f"{k['email']} ({k['barinak_adi']})", "onay", k["barinak_id"])
        bildir(kullanici_id, "Barınak admini başvurunuz onaylandı. Yönetim paneline giriş yapabilirsiniz.",
               url_for("admin.ozet"))
        eposta_gonder(k["email"], "Barınak admini başvurunuz onaylandı",
                      f"Merhaba {k['ad_soyad']},\n\n\"{k['barinak_adi']}\" için barınak admini başvurunuz onaylandı. "
                      f"Artık {url_for('admin.giris', _external=True)} adresinden giriş yapıp barınağınızın "
                      f"hayvanlarını ekleyebilir, IBAN bilgisini girebilirsiniz.\n\nMini Yuva")
        flash(f"{k['ad_soyad']} onaylandı.", "basari")

    elif islem_adi in ("reddet", "yetki_kaldir"):
        neden = request.form.get("neden", "").strip()[:255]
        if not neden:
            flash("Lütfen bir neden yazın.", "hata")
            return redirect(url_for("admin_onay.liste", durum=k["admin_durum"]))
        db.calistir("UPDATE kullanicilar SET admin_durum = 'reddedildi', admin_red_nedeni = %s WHERE id = %s",
                    (neden, kullanici_id))
        # Barınağın onaylı başka admini yoksa ve barınak hiç yayına alınmadıysa barınak da reddedilir
        db.calistir("UPDATE barinaklar SET durum = 'reddedildi' WHERE id = %s AND durum = 'onay_bekliyor' "
                    "AND NOT EXISTS (SELECT 1 FROM (SELECT id FROM kullanicilar WHERE barinak_id = %s "
                    "AND rol = 'barinak_admin' AND admin_durum IN ('onaylandi', 'onay_bekliyor')) AS x)",
                    (k["barinak_id"], k["barinak_id"]))
        baslik = "Barınak admini reddedildi" if islem_adi == "reddet" else "Barınak admini yetkisi kaldırıldı"
        islem_kaydet(baslik, f"{k['email']} ({k['barinak_adi']}): {neden}", "onay", k["barinak_id"])
        eposta_gonder(k["email"], "Barınak admini başvurunuz hakkında",
                      f"Merhaba {k['ad_soyad']},\n\n\"{k['barinak_adi']}\" için barınak admini "
                      f"{'başvurunuz onaylanmadı' if islem_adi == 'reddet' else 'yetkiniz kaldırıldı'}.\n"
                      f"Neden: {neden}\n\nMini Yuva")
        flash(f"{k['ad_soyad']}: {baslik.lower()}.", "basari")

    elif islem_adi == "tekrar_incele" and k["admin_durum"] == "reddedildi":
        db.calistir("UPDATE kullanicilar SET admin_durum = 'onay_bekliyor' WHERE id = %s", (kullanici_id,))
        db.calistir("UPDATE barinaklar SET durum = 'onay_bekliyor' WHERE id = %s AND durum = 'reddedildi'",
                    (k["barinak_id"],))
        flash("Başvuru tekrar onay bekleyenlere alındı.", "bilgi")

    return redirect(url_for("admin_onay.liste", durum=request.form.get("geri_durum") or "onay_bekliyor"))


# ======================================================================
# BARINAKLAR (/admin/barinaklar)
# ======================================================================
# /admin/barinaklar/          baş admin: tüm barınaklar + yeni barınak ekleme
# /admin/barinaklar/benim     barınak admini: kendi barınağının sayfasına gider
# /admin/barinaklar/<id>      barınak bilgileri + IBAN düzenleme
#                             (baş admin her barınağı, barınak admini sadece kendininkini)

@admin_barinak_bp.before_request
def _yetki_barinaklar():
    """Bu sayfalar adminlere açıktır; hangi barınağı görebileceği her sayfada ayrıca kontrol edilir."""
    return admin_gerekli(lambda: None)()


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/barinaklar/  [GET, POST]
# HTML  : templates/admin/barinaklar.html
# ----------------------------------------------------------------------
@admin_barinak_bp.route("/", methods=["GET", "POST"])
@bas_admin_gerekli
def liste():
    """Baş admin: tüm barınaklar, sayıları ve yeni barınak ekleme formu."""
    f = request.form
    if request.method == "POST":
        veri, hatalar = barinak_formunu_oku(f)
        if not hatalar and ad_kullanimda_mi(veri["ad"]):
            hatalar.append("Bu isimde bir barınak zaten var.")
        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            yeni_id = db.calistir(
                "INSERT INTO barinaklar (ad, sehir, adres, telefon, email, iban, iban_alici, banka, aciklama, durum) "
                "VALUES (%(ad)s, %(sehir)s, %(adres)s, %(telefon)s, %(email)s, %(iban)s, %(iban_alici)s, %(banka)s, "
                "%(aciklama)s, 'aktif')", veri)
            islem_kaydet("Barınak eklendi", veri["ad"], "ekleme", yeni_id)
            flash("Barınak eklendi.", "basari")
            return redirect(url_for("admin_barinak.detay", barinak_id=yeni_id))

    barinaklar = db.hepsi(
        "SELECT b.*, "
        "(SELECT COUNT(*) FROM hayvanlar h WHERE h.barinak_id = b.id AND h.durum <> 'pasif') AS hayvan_sayisi, "
        "(SELECT COUNT(*) FROM kullanicilar u WHERE u.barinak_id = b.id AND u.rol = 'barinak_admin' "
        " AND u.admin_durum = 'onaylandi') AS admin_sayisi, "
        "(SELECT COALESCE(SUM(tutar), 0) FROM bagislar x WHERE x.barinak_id = b.id AND x.durum = 'odendi') AS bagis_toplam "
        "FROM barinaklar b ORDER BY FIELD(b.durum, 'onay_bekliyor', 'aktif', 'pasif', 'reddedildi'), b.ad")
    return render_template("admin/barinaklar.html", barinaklar=barinaklar, form=f)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/barinaklar/benim  [GET]
# ----------------------------------------------------------------------
@admin_barinak_bp.route("/benim")
def benim():
    """Barınak admini menüdeki 'Barınağım' bağlantısıyla kendi barınağına gider."""
    if bas_admin_mi():
        return redirect(url_for("admin_barinak.liste"))
    return redirect(url_for("admin_barinak.detay", barinak_id=benim_barinagim()))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/barinaklar/<int:barinak_id>  [GET, POST]
# HTML  : templates/admin/barinak_detayi.html
# ----------------------------------------------------------------------
@admin_barinak_bp.route("/<int:barinak_id>", methods=["GET", "POST"])
def detay(barinak_id):
    """
    Barınak bilgileri ve IBAN. Barınak admini sadece KENDİ barınağını görebilir/düzenleyebilir;
    barınağın durumunu (aktif/pasif) sadece baş admin değiştirir.
    """
    barinak_yetkisi(barinak_id)  # başka barınaksa 403
    barinak = db.tek("SELECT * FROM barinaklar WHERE id = %s", (barinak_id,))
    if not barinak:
        abort(404)
    f = request.form
    if request.method == "POST":
        veri, hatalar = barinak_formunu_oku(f)
        if not hatalar and ad_kullanimda_mi(veri["ad"], barinak_id):
            hatalar.append("Bu isimde başka bir barınak var.")
        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            veri["id"] = barinak_id
            db.calistir(
                "UPDATE barinaklar SET ad = %(ad)s, sehir = %(sehir)s, adres = %(adres)s, telefon = %(telefon)s, "
                "email = %(email)s, iban = %(iban)s, iban_alici = %(iban_alici)s, banka = %(banka)s, "
                "aciklama = %(aciklama)s WHERE id = %(id)s", veri)
            if bas_admin_mi() and f.get("durum") in ETIKETLER["barinak_durum"]:
                db.calistir("UPDATE barinaklar SET durum = %s WHERE id = %s", (f["durum"], barinak_id))
            degisen = "IBAN dahil" if (veri["iban"] or None) != (barinak["iban"] or None) else ""
            islem_kaydet("Barınak bilgileri güncellendi", f"{veri['ad']} {degisen}".strip(), "guncelleme", barinak_id)
            flash("Barınak bilgileri kaydedildi.", "basari")
            return redirect(url_for("admin_barinak.detay", barinak_id=barinak_id))

    adminler = db.hepsi("SELECT * FROM kullanicilar WHERE barinak_id = %s AND rol = 'barinak_admin' "
                        "ORDER BY admin_durum, ad_soyad", (barinak_id,))
    sayilar = {
        "hayvan": db.deger("SELECT COUNT(*) AS a FROM hayvanlar WHERE barinak_id = %s AND durum <> 'pasif'",
                           (barinak_id,)) or 0,
        "sahiplenilen": db.deger("SELECT COUNT(*) AS a FROM hayvanlar WHERE barinak_id = %s AND durum = 'sahiplenildi'",
                                 (barinak_id,)) or 0,
        "bagis": db.deger("SELECT COALESCE(SUM(tutar), 0) AS t FROM bagislar WHERE barinak_id = %s AND durum = 'odendi'",
                          (barinak_id,)) or 0,
    }
    return render_template("admin/barinak_detayi.html", b=barinak, adminler=adminler, sayilar=sayilar,
                  form=f if request.method == "POST" else barinak)
