"""
KAYIP VE BULUNAN HAYVAN İLANLARI (üye tarafı)
=============================================
İlan listesi, ilan sayfası, ilan verme / düzenleme.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/kayip.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /kayip/                     liste()  ->  templates/kayip/ilan_listesi.html
    /kayip/<int:ilan_id>        detay()  ->  templates/kayip/ilan_detayi.html
    /kayip/yeni                 yeni()  ->  templates/kayip/ilan_ver.html
    /kayip/<int:ilan_id>/durum  durum()  ->  (form işlemi)
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, abort, current_app, flash, g, redirect, render_template, request, url_for

from app import db
from app.yardimcilar.bildirim import adminlere_bildir
from app.yardimcilar.dosya import DosyaHatasi, herkese_acik_sil, resim_kaydet, secilen_dosyalar
from app.yardimcilar.guvenlik import bas_admin_mi, giris_gerekli
from app.yardimcilar.sabitler import ETIKETLER, ILLER
from app.yardimcilar.sablon_araclari import sayfala


kayip_bp = Blueprint("kayip", __name__, url_prefix="/kayip")


# ======================================================================
# KAYIP VE BULUNAN İLANLARI (/kayip)
# ======================================================================


# Üye olan herkes ilan verebilir. İlan önce "onay_bekliyor" olarak kaydedilir ve sayfada görünmez;
# baş admin onaylayınca yayına girer (bkz. admin_kayip.py). Kullanıcılar şikayet edebilir.
# İletişim telefon yerine site içi mesajla yapılır.
# KAYIP_ILAN_GUN (config.py) gün boyunca güncellenmeyen ilanlar arşive düşer.


EN_FAZLA_FOTO = 5


ILAN_KART_SQL = """
    SELECT i.*, (SELECT kf.kucuk FROM kayip_fotolari kf WHERE kf.ilan_id = i.id
                 ORDER BY kf.id LIMIT 1) AS kapak
    FROM kayip_ilanlari i
"""


def eski_ilanlari_arsivle():
    """KAYIP_ILAN_GUN (config.py) günden eski ilanları otomatik arşive alır."""
    sinir = datetime.now() - timedelta(days=current_app.config["KAYIP_ILAN_GUN"])
    db.calistir("UPDATE kayip_ilanlari SET durum = 'arsiv' WHERE durum = 'yayinda' AND guncelleme < %s",
                (sinir,))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kayip/  [GET]
# HTML  : templates/kayip/ilan_listesi.html
# ----------------------------------------------------------------------
@kayip_bp.route("/")
def liste():
    """Kayıp ve bulunan hayvan ilanları sayfası (herkes görebilir)."""
    eski_ilanlari_arsivle()
    secim = {k: request.args.get(k, "") for k in ("tip", "tur", "il", "kelime")}
    secim["kavusanlar"] = request.args.get("kavusanlar", "")
    kosullar = ["i.durum = %s"]
    parametreler = ["kavustu" if secim["kavusanlar"] else "yayinda"]
    for alan in ("tip", "tur", "il"):
        if secim[alan]:
            kosullar.append(f"i.{alan} = %s")
            parametreler.append(secim[alan])
    if secim["kelime"]:
        kosullar.append("(i.baslik LIKE %s OR i.ilce LIKE %s OR i.semt LIKE %s OR i.renk LIKE %s)")
        parametreler += [f"%{secim['kelime']}%"] * 4
    sql = ILAN_KART_SQL + " WHERE " + " AND ".join(kosullar) + " ORDER BY i.olay_tarihi DESC, i.id DESC"
    sayfa = sayfala(db, sql, parametreler, request.args.get("sayfa", 1, type=int))
    return render_template("kayip/ilan_listesi.html", sayfa=sayfa, secim=secim)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kayip/<int:ilan_id>  [GET]
# HTML  : templates/kayip/ilan_detayi.html
# ----------------------------------------------------------------------
@kayip_bp.route("/<int:ilan_id>")
def detay(ilan_id):
    """Tek bir kayıp/bulunan ilanının sayfası."""
    ilan = db.tek("SELECT i.*, k.ad_soyad FROM kayip_ilanlari i JOIN kullanicilar k ON k.id = i.kullanici_id "
                  "WHERE i.id = %s", (ilan_id,))
    if not ilan:
        abort(404)
    sahibi_mi = g.kullanici and g.kullanici["id"] == ilan["kullanici_id"]
    yonetici_mi = bas_admin_mi()  # kayıp ilanlarını sadece baş admin yönetir
    if ilan["durum"] not in ("yayinda", "kavustu") and not (sahibi_mi or yonetici_mi):
        abort(404)
    fotolar = db.hepsi("SELECT * FROM kayip_fotolari WHERE ilan_id = %s ORDER BY id", (ilan_id,))
    secili_id = request.args.get("foto", type=int)
    secili = next((f for f in fotolar if f["id"] == secili_id), fotolar[0] if fotolar else None)
    return render_template("kayip/ilan_detayi.html", ilan=ilan, fotolar=fotolar, secili=secili, sahibi_mi=sahibi_mi)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kayip/yeni  [GET, POST]
# HTML  : templates/kayip/ilan_ver.html
# ----------------------------------------------------------------------
@kayip_bp.route("/yeni", methods=["GET", "POST"])
@giris_gerekli
def yeni():
    """Yeni kayıp/bulunan ilanı formu (sadece üyeler). İlan admin onayından sonra yayınlanır."""
    f = request.form
    if request.method == "POST":
        fotolar = secilen_dosyalar(request.files, "fotolar")
        hatalar = []
        if f.get("tip") not in ETIKETLER["ilan_tip"]:
            hatalar.append("İlan türünü seçin (kayıp / bulundu).")
        if len(f.get("baslik", "").strip()) < 5:
            hatalar.append("Başlık en az 5 karakter olmalı.")
        if f.get("tur") not in ETIKETLER["tur"]:
            hatalar.append("Hayvanın türünü seçin.")
        if f.get("il") not in ILLER:
            hatalar.append("İl seçin.")
        try:
            olay_tarihi = datetime.strptime(f.get("olay_tarihi", ""), "%Y-%m-%d").date()
            if olay_tarihi > date.today():
                hatalar.append("Tarih ileri bir gün olamaz.")
        except ValueError:
            olay_tarihi = None
            hatalar.append("Kaybolma / bulunma tarihini girin.")
        if not 1 <= len(fotolar) <= EN_FAZLA_FOTO:
            hatalar.append(f"En az 1, en fazla {EN_FAZLA_FOTO} fotoğraf yükleyin.")

        kaydedilen = []
        if not hatalar:
            try:
                for foto in fotolar:
                    kaydedilen.append(resim_kaydet(foto, "kayip"))
            except DosyaHatasi as hata:
                hatalar.append(str(hata))
                for buyuk, kucuk in kaydedilen:
                    herkese_acik_sil(buyuk, kucuk)

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            simdi = datetime.now()
            ilan_id = db.calistir(
                "INSERT INTO kayip_ilanlari (kullanici_id, tip, baslik, tur, cins, renk, cinsiyet, tasma_cip, "
                "ozellikler, olay_tarihi, il, ilce, semt, aciklama, guncelleme, durum) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'onay_bekliyor')",
                (g.kullanici["id"], f["tip"], f["baslik"].strip()[:120], f["tur"], f.get("cins", "").strip()[:60],
                 f.get("renk", "").strip()[:60], f.get("cinsiyet") or None, f.get("tasma_cip", "").strip()[:120],
                 f.get("ozellikler", "").strip(), olay_tarihi, f["il"], f.get("ilce", "").strip()[:60],
                 f.get("semt", "").strip()[:100], f.get("aciklama", "").strip(), simdi))
            for buyuk, kucuk in kaydedilen:
                db.calistir("INSERT INTO kayip_fotolari (ilan_id, dosya, kucuk) VALUES (%s, %s, %s)",
                            (ilan_id, buyuk, kucuk))
            adminlere_bildir("Onay bekleyen yeni kayıp ilanı", url_for("admin_kayip.liste"))
            flash("İlanınız alındı. Admin onayından sonra yayınlanacak.", "basari")
            return redirect(url_for("panel.ilanlarim"))

    return render_template("kayip/ilan_ver.html", form=f, en_fazla_foto=EN_FAZLA_FOTO)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kayip/<int:ilan_id>/durum  [POST]
# ----------------------------------------------------------------------
@kayip_bp.route("/<int:ilan_id>/durum", methods=["POST"])
@giris_gerekli
def durum(ilan_id):
    """İlan sahibinin işlemleri: kavuştu, yenile (süreyi uzat), yayından kaldır.
    Kullanıcı bir ilanı admin onayı olmadan sayfaya geri getiremez:
    arşivdeki ilan yenilenirse tekrar admin onayına gider."""
    ilan = db.tek("SELECT * FROM kayip_ilanlari WHERE id = %s AND kullanici_id = %s",
                  (ilan_id, g.kullanici["id"]))
    if not ilan:
        abort(404)
    islem = request.form.get("islem")
    simdi = datetime.now()
    if islem == "kavustu" and ilan["durum"] == "yayinda":
        db.calistir("UPDATE kayip_ilanlari SET durum = 'kavustu', guncelleme = %s WHERE id = %s", (simdi, ilan_id))
        flash("Ne güzel bir haber! İlan 'Kavuştu' olarak işaretlendi.", "basari")
    elif islem == "yenile" and ilan["durum"] == "yayinda":
        db.calistir("UPDATE kayip_ilanlari SET guncelleme = %s WHERE id = %s", (simdi, ilan_id))
        flash("İlanınız yenilendi, yayın süresi baştan başladı.", "basari")
    elif islem == "yenile" and ilan["durum"] == "arsiv":
        db.calistir("UPDATE kayip_ilanlari SET durum = 'onay_bekliyor', guncelleme = %s WHERE id = %s",
                    (simdi, ilan_id))
        adminlere_bildir("Onay bekleyen yenilenmiş kayıp ilanı", url_for("admin_kayip.liste"))
        flash("İlanınız tekrar admin onayına gönderildi. Onaylanınca yayınlanacak.", "basari")
    elif islem == "kaldir" and ilan["durum"] in ("yayinda", "onay_bekliyor"):
        db.calistir("UPDATE kayip_ilanlari SET durum = 'arsiv', guncelleme = %s WHERE id = %s", (simdi, ilan_id))
        flash("İlan yayından kaldırıldı.", "bilgi")
    return redirect(url_for("panel.ilanlarim"))
