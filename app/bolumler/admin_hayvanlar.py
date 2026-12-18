"""
ADMİN: HAYVAN EKLEME / DÜZENLEME / SİLME, FOTOĞRAFLAR, SAĞLIK KAYITLARI
=======================================================================
Barınak admini sadece kendi barınağının hayvanlarını yönetir; baş admin hepsini.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/hayvanlar.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /admin/hayvanlar/                               admin_hayvan_liste()  ->  templates/admin/hayvanlar.html
    /admin/hayvanlar/yeni                           yeni()  ->  templates/admin/hayvan_formu.html
    /admin/hayvanlar/<int:hayvan_id>                duzenle()  ->  templates/admin/hayvan_formu.html
    /admin/hayvanlar/<int:hayvan_id>/sil            sil()  ->  (form işlemi)
    /admin/hayvanlar/<int:hayvan_id>/foto-yukle     foto_yukle()  ->  (form işlemi)
    /admin/hayvanlar/foto/<int:foto_id>             foto_islem()  ->  (form işlemi)
    /admin/hayvanlar/<int:hayvan_id>/saglik         saglik_ekle()  ->  (form işlemi)
    /admin/hayvanlar/saglik/<int:kayit_id>/sil      saglik_sil()  ->  (form işlemi)
    /admin/hayvanlar/saglik/<int:kayit_id>/yapildi  saglik_yapildi()  ->  (form işlemi)
"""
from datetime import date, datetime

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from app import db
from app.bolumler.hayvanlar import HAYVAN_KART_SQL
from app.yardimcilar.bildirim import bildir, islem_kaydet
from app.yardimcilar.dosya import DosyaHatasi, herkese_acik_sil, resim_kaydet, secilen_dosyalar
from app.yardimcilar.guvenlik import (admin_gerekli, barinak_kosulu, barinak_yetkisi, bas_admin_mi,
                                      benim_barinagim, guvenli_hedef)
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import sayfala, tarih


admin_hayvan_bp = Blueprint("admin_hayvan", __name__, url_prefix="/admin/hayvanlar")


# ======================================================================
# ADMİN: HAYVAN EKLEME / DÜZENLEME (/admin/hayvanlar)
# ======================================================================


# - Hayvan ekleme / düzenleme / silme (gerçek fotoğraflarla)
# - Fotoğraf yönetimi: çoklu yükleme, kapak seçme, sıralama, silme
# - Sağlık kaydı: aşı, kontrol, tedavi; "sonraki tarih" girilirse özet sayfasında uyarı çıkar
#
# ÇOKLU BARINAK YETKİSİ:
#   - Barınak admini sadece KENDİ barınağının hayvanlarını görür, ekler, düzenler, siler.
#     Formda barınak seçimi yoktur; yeni hayvan otomatik olarak kendi barınağına eklenir.
#     Başka barınağın hayvanının adresini elle yazsa bile 403 (yetkisiz) sayfası açılır.
#   - Baş admin tüm hayvanları yönetir ve formda barınağı seçer.


ALANLAR = ["ad", "tur", "cins", "cinsiyet", "yas_ay", "boyut", "renk", "asili", "kisir", "cip", "enerji",
           "cocuk_uyumu", "hayvan_uyumu", "saglik_notu", "aciklama", "durum", "barinaga_gelis"]


@admin_hayvan_bp.before_request
def _yetki_admin_hayvanlar():
    """Bu sayfalar adminlere açıktır; hangi hayvanı yönetebileceği aşağıdaki fonksiyonlarla kontrol edilir."""
    return admin_gerekli(lambda: None)()


def yetkili_hayvan(hayvan_id):
    """
    Hayvanı getirir; yoksa 404, giriş yapan barınak admininin barınağına ait değilse 403 verir.
    Admin hayvan sayfalarının HEPSİ hayvana bu fonksiyonla ulaşır.
    """
    hayvan = db.tek("SELECT h.*, br.ad AS barinak_adi FROM hayvanlar h LEFT JOIN barinaklar br ON br.id = h.barinak_id "
                    "WHERE h.id = %s", (hayvan_id,))
    if not hayvan:
        abort(404)
    barinak_yetkisi(hayvan["barinak_id"])
    return hayvan


def secilebilir_barinaklar():
    """Baş adminin hayvan formunda seçebileceği barınaklar (reddedilenler hariç)."""
    return db.hepsi("SELECT id, ad, durum FROM barinaklar WHERE durum <> 'reddedildi' ORDER BY ad")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/  [GET]
# HTML  : templates/admin/hayvanlar.html
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/", endpoint="liste")
def admin_hayvan_liste():
    """Hayvan listesi (arama, durum ve barınak filtresi ile). Barınak admini sadece kendi hayvanlarını görür."""
    durum = request.args.get("durum", "")
    kelime = request.args.get("kelime", "").strip()
    barinak = request.args.get("barinak", "")
    kosul, p = barinak_kosulu("h.barinak_id")
    kosullar = [kosul]
    if bas_admin_mi() and barinak.isdigit():
        kosullar.append("h.barinak_id = %s")
        p.append(int(barinak))
    if durum:
        kosullar.append("h.durum = %s")
        p.append(durum)
    if kelime:
        kosullar.append("(h.ad LIKE %s OR h.cins LIKE %s)")
        p += [f"%{kelime}%"] * 2
    sql = (HAYVAN_KART_SQL.replace("FROM hayvanlar h", ", (SELECT COUNT(*) FROM basvurular b WHERE b.hayvan_id = h.id "
                                   "AND b.durum IN ('beklemede', 'inceleniyor')) AS aktif_basvuru FROM hayvanlar h")
           + " WHERE " + " AND ".join(kosullar) + " ORDER BY h.id DESC")
    sayfa = sayfala(db, sql, p, request.args.get("sayfa", 1, type=int), adet=20)
    return render_template("admin/hayvanlar.html", sayfa=sayfa, durum=durum, kelime=kelime, barinak=barinak,
                  barinaklar=secilebilir_barinaklar() if bas_admin_mi() else [])


def _formu_oku(f):
    """Formu kontrol eder. (veri, hatalar) döndürür."""
    hatalar = []
    veri = {a: f.get(a, "").strip() for a in ALANLAR}
    for a in ("asili", "kisir", "cip"):
        veri[a] = 1 if f.get(a) else 0
    if len(veri["ad"]) < 2:
        hatalar.append("Hayvanın adını yazın.")
    if veri["tur"] not in ETIKETLER["tur"]:
        hatalar.append("Tür seçin.")
    if veri["cinsiyet"] not in ETIKETLER["cinsiyet"]:
        hatalar.append("Cinsiyet seçin.")
    if veri["durum"] not in ETIKETLER["hayvan_durum"]:
        hatalar.append("Durum seçin.")
    try:
        yil = int(f.get("yas_yil") or 0)
        ay = int(f.get("yas_ayi") or 0)
        veri["yas_ay"] = yil * 12 + ay
        if not 0 <= veri["yas_ay"] <= 360:
            raise ValueError
    except ValueError:
        hatalar.append("Yaşı doğru girin.")
    try:
        veri["barinaga_gelis"] = datetime.strptime(veri["barinaga_gelis"], "%Y-%m-%d").date()
    except ValueError:
        hatalar.append("Barınağa geliş tarihini girin.")
    for a in ("boyut", "enerji", "cocuk_uyumu", "hayvan_uyumu", "cins", "renk"):
        veri[a] = veri[a] or None

    # Barınak: barınak admini için formdan OKUNMAZ, her zaman kendi barınağıdır.
    if bas_admin_mi():
        secilen = f.get("barinak_id", "")
        gecerli = {str(b["id"]) for b in secilebilir_barinaklar()}
        if secilen not in gecerli:
            hatalar.append("Hayvanın bulunduğu barınağı seçin.")
        else:
            veri["barinak_id"] = int(secilen)
    else:
        veri["barinak_id"] = benim_barinagim()
    return veri, hatalar


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/yeni  [GET, POST]
# HTML  : templates/admin/hayvan_formu.html
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/yeni", methods=["GET", "POST"])
def yeni():
    """Yeni hayvan ekleme formu. Fotoğraflar da bu formla birlikte yüklenir."""
    f = request.form
    if request.method == "POST":
        veri, hatalar = _formu_oku(f)
        fotolar = secilen_dosyalar(request.files, "fotolar")
        if not fotolar:
            hatalar.append("En az bir gerçek fotoğraf yükleyin.")
        kaydedilen = []
        if not hatalar:
            try:
                for foto in fotolar:
                    kaydedilen.append(resim_kaydet(foto, "hayvanlar"))
            except DosyaHatasi as hata:
                hatalar.append(str(hata))
                for b, k in kaydedilen:
                    herkese_acik_sil(b, k)
        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            sutunlar = ALANLAR + ["barinak_id", "ekleyen_id"]
            veri["ekleyen_id"] = g.kullanici["id"]
            hayvan_id = db.calistir(
                f"INSERT INTO hayvanlar ({', '.join(sutunlar)}) VALUES ({', '.join(['%s'] * len(sutunlar))})",
                tuple(veri[a] for a in sutunlar))
            for sira, (buyuk, kucuk) in enumerate(kaydedilen):
                db.calistir("INSERT INTO hayvan_fotolari (hayvan_id, dosya, kucuk, sira, kapak) VALUES (%s, %s, %s, %s, %s)",
                            (hayvan_id, buyuk, kucuk, sira, 1 if sira == 0 else 0))
            islem_kaydet("Hayvan eklendi", f"#{hayvan_id} {veri['ad']}", "ekleme", veri["barinak_id"])
            flash(f"{veri['ad']} eklendi. Sağlık kaydı eklemek için Hayvanlar listesinden Düzenle'ye tıklayın.", "basari")
            # Kayıttan sonra admin panelinin ana ekranına (özet) dönülür
            return redirect(url_for("admin.ozet"))
    return render_template("admin/hayvan_formu.html", hayvan=None, form=f, bugun_metin=date.today().isoformat(),
                  barinaklar=secilebilir_barinaklar() if bas_admin_mi() else [], benim=_benim_barinak_adi())


def _benim_barinak_adi():
    """Barınak admininin barınak adı (formda değiştirilemez bilgi olarak gösterilir)."""
    if bas_admin_mi():
        return None
    return db.deger("SELECT ad FROM barinaklar WHERE id = %s", (benim_barinagim(),))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/<int:hayvan_id>  [GET, POST]
# HTML  : templates/admin/hayvan_formu.html
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/<int:hayvan_id>", methods=["GET", "POST"])
def duzenle(hayvan_id):
    """Hayvan bilgilerini düzenleme sayfası (fotoğraflar ve sağlık kayıtları da burada)."""
    hayvan = yetkili_hayvan(hayvan_id)  # başka barınağın hayvanıysa 403
    if request.method == "POST":
        veri, hatalar = _formu_oku(request.form)
        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            sutunlar = ALANLAR + ["barinak_id"]
            db.calistir(f"UPDATE hayvanlar SET {', '.join(a + ' = %s' for a in sutunlar)} WHERE id = %s",
                        tuple(veri[a] for a in sutunlar) + (hayvan_id,))
            detay = f"#{hayvan_id} {veri['ad']}"
            if veri["barinak_id"] != hayvan["barinak_id"]:
                detay += " (barınağı değiştirildi)"
            islem_kaydet("Hayvan güncellendi", detay, "guncelleme", veri["barinak_id"])
            flash("Bilgiler kaydedildi.", "basari")
        return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hayvan_id))

    fotolar = db.hepsi("SELECT * FROM hayvan_fotolari WHERE hayvan_id = %s ORDER BY kapak DESC, sira, id", (hayvan_id,))
    saglik = db.hepsi("SELECT * FROM saglik_kayitlari WHERE hayvan_id = %s ORDER BY tarih DESC", (hayvan_id,))
    basvurular = db.hepsi("SELECT b.*, k.ad_soyad FROM basvurular b JOIN kullanicilar k ON k.id = b.kullanici_id "
                          "WHERE b.hayvan_id = %s ORDER BY b.id DESC", (hayvan_id,))
    sahiplendirme_var = db.deger("SELECT COUNT(*) AS a FROM sahiplendirmeler WHERE hayvan_id = %s", (hayvan_id,)) or 0
    return render_template("admin/hayvan_formu.html", hayvan=hayvan, form=hayvan, fotolar=fotolar,
                  saglik=saglik, basvurular=basvurular, bugun_metin=date.today().isoformat(),
                  barinaklar=secilebilir_barinaklar() if bas_admin_mi() else [], benim=_benim_barinak_adi(),
                  sahiplendirme_var=sahiplendirme_var)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/<int:hayvan_id>/sil  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/<int:hayvan_id>/sil", methods=["POST"])
def sil(hayvan_id):
    """
    Hayvanı ve fotoğraflarını tamamen siler (işlem geçmişine 'silme' olarak yazılır).
    Sahiplendirilmiş (takip kaydı olan) hayvan silinmez; geçmiş kaybolmasın diye 'Yayında değil' yapılmalı.
    """
    hayvan = yetkili_hayvan(hayvan_id)
    if db.deger("SELECT COUNT(*) AS a FROM sahiplendirmeler WHERE hayvan_id = %s", (hayvan_id,)):
        flash("Bu hayvanın sahiplendirme ve takip kaydı var; silinemez. Durumunu 'Yayında değil' yapabilirsiniz.", "hata")
        return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hayvan_id))
    if request.form.get("onay") != "evet":
        flash("Silmek için onay kutusunu işaretleyin.", "uyari")
        return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hayvan_id) + "#sil")
    fotolar = db.hepsi("SELECT dosya, kucuk FROM hayvan_fotolari WHERE hayvan_id = %s", (hayvan_id,))
    # Bekleyen başvuru sahiplerine haber verilir (başvurular hayvanla birlikte silinir)
    for b in db.hepsi("SELECT kullanici_id FROM basvurular WHERE hayvan_id = %s AND durum IN ('beklemede', 'inceleniyor')",
                      (hayvan_id,)):
        bildir(b["kullanici_id"], f"{hayvan['ad']} artık sahiplendirme listesinde değil; başvurunuz kapatıldı.",
               url_for("hayvanlar.liste"))
    db.calistir("DELETE FROM hayvanlar WHERE id = %s", (hayvan_id,))  # fotoğraf, sağlık, başvuru kayıtları da silinir
    for foto in fotolar:
        herkese_acik_sil(foto["dosya"], foto["kucuk"])
    islem_kaydet("Hayvan silindi", f"#{hayvan_id} {hayvan['ad']} ({hayvan['barinak_adi'] or '-'})", "silme",
                 hayvan["barinak_id"])
    flash(f"{hayvan['ad']} silindi.", "bilgi")
    return redirect(url_for("admin_hayvan.liste"))


# --------------------------------------------------------------------------
# FOTOĞRAFLAR
# --------------------------------------------------------------------------
# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/<int:hayvan_id>/foto-yukle  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/<int:hayvan_id>/foto-yukle", methods=["POST"])
def foto_yukle(hayvan_id):
    """Var olan hayvana yeni fotoğraf ekler."""
    hayvan = yetkili_hayvan(hayvan_id)
    fotolar = secilen_dosyalar(request.files, "fotolar")
    if not fotolar:
        flash("Fotoğraf seçmediniz.", "uyari")
    sira = db.deger("SELECT COALESCE(MAX(sira), -1) AS s FROM hayvan_fotolari WHERE hayvan_id = %s", (hayvan_id,))
    kapak_var = db.deger("SELECT COUNT(*) AS a FROM hayvan_fotolari WHERE hayvan_id = %s AND kapak = 1", (hayvan_id,))
    eklenen = 0
    for foto in fotolar:
        try:
            buyuk, kucuk = resim_kaydet(foto, "hayvanlar")
        except DosyaHatasi as hata:
            flash(str(hata), "hata")
            continue
        sira += 1
        db.calistir("INSERT INTO hayvan_fotolari (hayvan_id, dosya, kucuk, sira, kapak) VALUES (%s, %s, %s, %s, %s)",
                    (hayvan_id, buyuk, kucuk, sira, 0 if kapak_var or eklenen else 1))
        eklenen += 1
    if eklenen:
        islem_kaydet("Hayvana fotoğraf eklendi", f"#{hayvan_id} {hayvan['ad']} ({eklenen} adet)", "guncelleme",
                     hayvan["barinak_id"])
        flash(f"{eklenen} fotoğraf eklendi.", "basari")
    return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hayvan_id) + "#fotograflar")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/foto/<int:foto_id>  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/foto/<int:foto_id>", methods=["POST"])
def foto_islem(foto_id):
    """Fotoğrafı kapak yapar, sırasını değiştirir (geri/ileri) ya da siler."""
    foto = db.tek("SELECT * FROM hayvan_fotolari WHERE id = %s", (foto_id,))
    if not foto:
        abort(404)
    hid = foto["hayvan_id"]
    hayvan = yetkili_hayvan(hid)
    islem = request.form.get("islem")
    if islem == "kapak":
        db.calistir("UPDATE hayvan_fotolari SET kapak = 0 WHERE hayvan_id = %s", (hid,))
        db.calistir("UPDATE hayvan_fotolari SET kapak = 1 WHERE id = %s", (foto_id,))
    elif islem in ("geri", "ileri"):
        liste = db.hepsi("SELECT id, sira FROM hayvan_fotolari WHERE hayvan_id = %s ORDER BY sira, id", (hid,))
        konum = next(i for i, x in enumerate(liste) if x["id"] == foto_id)
        hedef = konum - 1 if islem == "geri" else konum + 1
        if 0 <= hedef < len(liste):
            liste[konum], liste[hedef] = liste[hedef], liste[konum]
            for yeni_sira, x in enumerate(liste):
                db.calistir("UPDATE hayvan_fotolari SET sira = %s WHERE id = %s", (yeni_sira, x["id"]))
    elif islem == "sil":
        adet = db.deger("SELECT COUNT(*) AS a FROM hayvan_fotolari WHERE hayvan_id = %s", (hid,))
        if adet <= 1:
            flash("Hayvanın en az bir fotoğrafı olmalı.", "uyari")
        else:
            db.calistir("DELETE FROM hayvan_fotolari WHERE id = %s", (foto_id,))
            herkese_acik_sil(foto["dosya"], foto["kucuk"])
            islem_kaydet("Hayvan fotoğrafı silindi", f"#{hid} {hayvan['ad']}", "silme", hayvan["barinak_id"])
            if foto["kapak"]:
                ilk = db.tek("SELECT id FROM hayvan_fotolari WHERE hayvan_id = %s ORDER BY sira, id LIMIT 1", (hid,))
                db.calistir("UPDATE hayvan_fotolari SET kapak = 1 WHERE id = %s", (ilk["id"],))
            flash("Fotoğraf silindi.", "bilgi")
    return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hid) + "#fotograflar")


# --------------------------------------------------------------------------
# SAĞLIK KAYITLARI
# --------------------------------------------------------------------------
# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/<int:hayvan_id>/saglik  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/<int:hayvan_id>/saglik", methods=["POST"])
def saglik_ekle(hayvan_id):
    """Hayvana sağlık kaydı (aşı, muayene, kısırlaştırma...) ekler."""
    hayvan = yetkili_hayvan(hayvan_id)
    f = request.form
    try:
        tarih = datetime.strptime(f.get("tarih", ""), "%Y-%m-%d").date()
        sonraki = datetime.strptime(f["sonraki_tarih"], "%Y-%m-%d").date() if f.get("sonraki_tarih") else None
    except ValueError:
        tarih = None
    if f.get("tur") not in ETIKETLER["saglik_tur"] or not f.get("baslik", "").strip() or not tarih:
        flash("Sağlık kaydı için tür, başlık ve tarih zorunlu.", "hata")
    else:
        db.calistir("INSERT INTO saglik_kayitlari (hayvan_id, tur, baslik, tarih, sonraki_tarih, veteriner, notlar) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s)",
                    (hayvan_id, f["tur"], f["baslik"].strip()[:120], tarih, sonraki,
                     f.get("veteriner", "").strip()[:100], f.get("notlar", "").strip()))
        islem_kaydet("Sağlık kaydı eklendi", f"#{hayvan_id} {hayvan['ad']}: {f['baslik'].strip()[:60]}", "ekleme",
                     hayvan["barinak_id"])
        flash("Sağlık kaydı eklendi.", "basari")
    return redirect(url_for("admin_hayvan.duzenle", hayvan_id=hayvan_id) + "#saglik")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/saglik/<int:kayit_id>/sil  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/saglik/<int:kayit_id>/sil", methods=["POST"])
def saglik_sil(kayit_id):
    """Sağlık kaydını siler."""
    kayit = db.tek("SELECT * FROM saglik_kayitlari WHERE id = %s", (kayit_id,))
    if not kayit:
        abort(404)
    hayvan = yetkili_hayvan(kayit["hayvan_id"])
    db.calistir("DELETE FROM saglik_kayitlari WHERE id = %s", (kayit_id,))
    islem_kaydet("Sağlık kaydı silindi", f"#{hayvan['id']} {hayvan['ad']}: {kayit['baslik']}", "silme",
                 hayvan["barinak_id"])
    flash("Sağlık kaydı silindi.", "bilgi")
    return redirect(url_for("admin_hayvan.duzenle", hayvan_id=kayit["hayvan_id"]) + "#saglik")


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/admin/hayvanlar/saglik/<int:kayit_id>/yapildi  [POST]
# ----------------------------------------------------------------------
@admin_hayvan_bp.route("/saglik/<int:kayit_id>/yapildi", methods=["POST"])
def saglik_yapildi(kayit_id):
    """Yaklaşan aşı yapıldığında: uyarıyı kapatır ve bugünün tarihiyle yeni bir kayıt açar."""
    kayit = db.tek("SELECT * FROM saglik_kayitlari WHERE id = %s", (kayit_id,))
    if not kayit:
        abort(404)
    yetkili_hayvan(kayit["hayvan_id"])
    db.calistir("UPDATE saglik_kayitlari SET sonraki_tarih = NULL WHERE id = %s", (kayit_id,))
    db.calistir("INSERT INTO saglik_kayitlari (hayvan_id, tur, baslik, tarih, veteriner) VALUES (%s, %s, %s, %s, %s)",
                (kayit["hayvan_id"], kayit["tur"], kayit["baslik"], date.today(), kayit["veteriner"]))
    flash("Kayıt yapıldı olarak işaretlendi. Bir sonraki tarihi hayvanın sayfasından ekleyebilirsiniz.", "basari")
    return redirect(guvenli_hedef(request.form.get("geri"), url_for("admin.ozet"), on_ek="/admin"))
