"""
İLK KURULUM
===========

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /kurulum/  index()  ->  templates/kurulum/kurulum.html
"""
from datetime import datetime
import os
import re

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

from app import db
from config import TEMEL_KLASOR



kurulum_bp = Blueprint("kurulum", __name__, url_prefix="/kurulum")



# ======================================================================
# İLK KURULUM (/kurulum)
# ======================================================================


# Site ilk açıldığında veritabanı tablolarını ve admin hesabını kontrol eder.
# Eksik bir şey varsa her sayfa bu kurulum sayfasına yönlenir:
#   1) "Tabloları oluştur" -> database/schema.sql ve ornek_veriler.sql otomatik çalışır
#   2) Admin hesabı formu   -> ilk admin oluşturulur
# Kurulum tamamlanınca bu sayfa kapanır (artık kimse admin oluşturamaz).


DB_KLASORU = os.path.join(TEMEL_KLASOR, "database")  # proje klasöründeki database/

# Çoklu barınak güncellemesiyle eski tablolara eklenen sütunlar.
# Veritabanında sadece BUNLAR eksikse, kurulum sayfasına gitmeden otomatik eklenir (veri silinmez).
# Aynı adımların SQL hali: database/guncelleme_coklu_barinak.sql
GUNCELLEME_SUTUNLARI = {
    "kullanicilar": {"barinak_id", "admin_durum", "admin_red_nedeni", "onay_tarihi", "sohbet_engelli"},
    "hayvanlar": {"barinak_id", "ekleyen_id"},
    "bagislar": {"barinak_id", "dekont_aciklama", "dekont_dosya", "dekont_orijinal", "onaylayan_id", "onay_tarihi",
                 "ihtiyac_id", "odeme_yontemi", "siklik"},
    "ihtiyaclar": {"barinak_id"},
    "islem_kayitlari": {"barinak_id", "tur"},
}
VARSAYILAN_BARINAK = "Mini Yuva Merkez Barınağı"


# ---------------------------------------------------------------------------
# SQL dosyalarını okuma
# ---------------------------------------------------------------------------
def sql_ifadeleri(metin):
    """SQL dosyasını tek tek ifadelere böler (tırnak içindeki ; ve -- yorumlarını dikkate alır)."""
    ifadeler, parca, tirnakta, i = [], [], False, 0
    while i < len(metin):
        c = metin[i]
        if not tirnakta and metin.startswith("--", i):
            son = metin.find("\n", i)
            i = len(metin) if son == -1 else son
            continue
        if c == "'":
            if tirnakta and metin[i + 1:i + 2] == "'":  # '' = kaçışlı tırnak
                parca.append("''")
                i += 2
                continue
            tirnakta = not tirnakta
        if c == ";" and not tirnakta:
            ifade = "".join(parca).strip()
            if ifade:
                ifadeler.append(ifade)
            parca = []
        else:
            parca.append(c)
        i += 1
    if "".join(parca).strip():
        ifadeler.append("".join(parca).strip())
    return ifadeler


def _dosya(ad):
    """database klasöründeki bir dosyanın içeriğini metin olarak okur."""
    with open(os.path.join(DB_KLASORU, ad), encoding="utf-8") as f:
        return f.read()


def beklenen_tablolar():
    """schema.sql içindeki tablolar ve sütunları -> {tablo: [sütunlar]} (sırası korunur)."""
    tablolar = {}
    for ifade in sql_ifadeleri(_dosya("schema.sql")):
        eslesme = re.match(r"CREATE TABLE\s+(\w+)\s*\((.*)\)\s*ENGINE", ifade, re.S | re.I)
        if not eslesme:
            continue
        sutunlar = []
        for satir in eslesme.group(2).split("\n"):
            kelime = satir.strip().split(" ")[0]
            if kelime and kelime.upper() not in ("PRIMARY", "FOREIGN", "UNIQUE", "KEY", "INDEX", "CONSTRAINT"):
                sutunlar.append(kelime)
        tablolar[eslesme.group(1)] = sutunlar
    return tablolar


# ---------------------------------------------------------------------------
# Durum kontrolü
# ---------------------------------------------------------------------------
def durum():
    """Veritabanını kontrol eder: hangi tablolar eksik, hangileri farklı, admin hesabı var mı?"""
    vt = current_app.config["DB_ADI"]
    beklenen = beklenen_tablolar()
    mevcut = {}
    for satir in db.hepsi("SELECT table_name AS tablo, column_name AS sutun FROM information_schema.columns "
                          "WHERE table_schema = %s", (vt,)):
        mevcut.setdefault(satir["tablo"].lower(), set()).add(satir["sutun"].lower())

    eksik = [t for t in beklenen if t not in mevcut]
    uyumsuz = {t: [s for s in sutunlar if s.lower() not in mevcut[t]]
               for t, sutunlar in beklenen.items() if t in mevcut}
    uyumsuz = {t: s for t, s in uyumsuz.items() if s}

    admin_var = False
    if "kullanicilar" not in eksik and "kullanicilar" not in uyumsuz:
        # Eski sürümde admin rolü 'admin' idi; geçişten önce de site kurulu sayılsın.
        admin_var = (db.deger("SELECT COUNT(*) AS a FROM kullanicilar "
                              "WHERE rol IN ('bas_admin', 'admin')") or 0) > 0
    elif "kullanicilar" in uyumsuz:
        admin_var = (db.deger("SELECT COUNT(*) AS a FROM kullanicilar WHERE rol = 'admin'") or 0) > 0
    return {"vt": vt, "eksik": eksik, "uyumsuz": uyumsuz, "admin_var": admin_var,
            "tablolar_tamam": not eksik and not uyumsuz,
            "tamam": not eksik and not uyumsuz and admin_var}


def kurulum_tamam_mi():
    """Her istekte çağrılır; kurulum bir kez tamamlanınca bir daha veritabanına sormaz."""
    if current_app.config.get("_KURULUM_TAMAM"):
        return True
    d = durum()
    # 1) Güncellemeyle var olan bir tabloya yeni sütun geldiyse o sütun eklenir (veriler silinmez).
    if d["uyumsuz"] and guncelleme_sutunlari_mi(d["uyumsuz"]) and sutunlari_tamamla(d["uyumsuz"]):
        d = durum()
    # 2) Site zaten kuruluysa ve güncellemeyle yeni bir tablo geldiyse (ör. barinaklar) sessizce oluşturulur.
    if d["admin_var"] and d["eksik"] and not d["uyumsuz"]:
        tablolari_olustur(False)
        d = durum()
    if d["tamam"]:
        coklu_barinak_gecisi()
        irklari_ekle()
        current_app.config["_KURULUM_TAMAM"] = True
        return True
    return False


def irklari_ekle():
    """Irk sayfaları tablosu boşsa database/irklar.sql dosyasındaki kayıtları yükler."""
    if db.deger("SELECT COUNT(*) AS a FROM irklar"):
        return
    for ifade in sql_ifadeleri(_dosya("irklar.sql")):
        db.calistir(ifade.replace("%", "%%"))


def guncelleme_sutunlari_mi(uyumsuz):
    """Eksik sütunlar sadece Mini Yuva güncellemesinden mi geliyor? (Başka projenin tablosuna dokunmamak için)"""
    for tablo, sutunlar in uyumsuz.items():
        if tablo == "irklar":
            continue
        if not set(sutunlar) <= GUNCELLEME_SUTUNLARI.get(tablo, set()):
            return False
    return True


def coklu_barinak_gecisi():
    """
    Tek barınaklı eski verileri çoklu barınak yapısına taşır. Her açılışta bir kez çalışır,
    yapılacak bir şey kalmadıysa hiçbir şeyi değiştirmez:
      - hiç barınak yoksa "Mini Yuva Merkez Barınağı" oluşturulur
      - barınağı boş olan hayvan, bağış ve ihtiyaçlar bu barınağa bağlanır
      - eski 'admin' rolündeki hesaplar baş admin (bas_admin) olur
    """
    merkez = db.deger("SELECT MIN(id) AS id FROM barinaklar")
    if not merkez:
        merkez = db.calistir("INSERT INTO barinaklar (ad, sehir, durum, aciklama) VALUES (%s, %s, 'aktif', %s)",
                             (VARSAYILAN_BARINAK, "Gaziantep", "Mini Yuva platformunun ilk barınağı"))
    for tablo in ("hayvanlar", "bagislar", "ihtiyaclar"):
        db.calistir(f"UPDATE `{tablo}` SET barinak_id = %s WHERE barinak_id IS NULL", (merkez,))
    db.calistir("UPDATE kullanicilar SET rol = 'bas_admin', admin_durum = 'onaylandi' WHERE rol = 'admin'")


def sutunlari_tamamla(uyumsuz):
    """
    Güncellemeyle bir tabloya yeni sütun geldiyse (schema.sql'de var, veritabanında yok)
    ALTER TABLE ile eklenir. Veriler silinmez.
    """
    tanimlar = {}
    for ifade in sql_ifadeleri(_dosya("schema.sql")):
        eslesme = re.match(r"CREATE TABLE\s+(\w+)\s*\((.*)\)\s*ENGINE", ifade, re.S | re.I)
        if eslesme:
            for satir in eslesme.group(2).split("\n"):
                satir = satir.strip().rstrip(",")
                if satir:
                    tanimlar[(eslesme.group(1), satir.split(" ")[0])] = satir
    for tablo, sutunlar in uyumsuz.items():
        for sutun in sutunlar:
            if (tablo, sutun) not in tanimlar:
                return False
    for tablo, sutunlar in uyumsuz.items():
        for sutun in sutunlar:
            db.calistir(f"ALTER TABLE `{tablo}` ADD COLUMN {tanimlar[(tablo, sutun)]}")
    return True


# ---------------------------------------------------------------------------
# Tablo oluşturma
# ---------------------------------------------------------------------------
def tablolari_olustur(uyumsuzlari_tasi):
    """schema.sql'deki tabloları oluşturur ve tablolar boşsa başlangıç verilerini yükler."""
    d = durum()
    # Başka projeye ait, sütunları farklı tablolar silinmez; adı değiştirilip kenara alınır.
    if d["uyumsuz"]:
        if not uyumsuzlari_tasi:
            raise ValueError("uyumsuz")
        ek = datetime.now().strftime("%Y%m%d%H%M%S")
        db.calistir("SET FOREIGN_KEY_CHECKS = 0")
        for tablo in d["uyumsuz"]:
            db.calistir(f"RENAME TABLE `{tablo}` TO `eski_{tablo}_{ek}`")
        db.calistir("SET FOREIGN_KEY_CHECKS = 1")

    for ifade in sql_ifadeleri(_dosya("schema.sql")):
        ust = ifade.upper()
        if ust.startswith("CREATE TABLE"):
            db.calistir(re.sub(r"^CREATE TABLE\s+", "CREATE TABLE IF NOT EXISTS ", ifade, flags=re.I))

    # Başlangıç verileri: sadece ilgili tablo boşsa eklenir
    for ifade in sql_ifadeleri(_dosya("ornek_veriler.sql")):
        eslesme = re.match(r"INSERT INTO\s+(\w+)", ifade, re.I)
        if eslesme and not db.deger(f"SELECT COUNT(*) AS a FROM `{eslesme.group(1)}`"):
            db.calistir(ifade.replace("%", "%%"))
    irklari_ekle()


# ---------------------------------------------------------------------------
# Sayfa
# ---------------------------------------------------------------------------
# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/kurulum/  [GET, POST]
# HTML  : templates/kurulum/kurulum.html
# ----------------------------------------------------------------------
@kurulum_bp.route("/", methods=["GET", "POST"])
def index():
    """Kurulum sayfası: tabloları oluşturma butonu ve ilk admin hesabını oluşturma formu."""
    try:
        # Eski sürümden güncelleniyorsa önce otomatik geçiş denenir (eksik sütun/tablo eklenir)
        if kurulum_tamam_mi():
            return redirect(url_for("anasayfa.index"))
        d = durum()
    except Exception as hata:  # MySQL kapalı, şifre yanlış vb.
        return render_template("kurulum/kurulum.html", baglanti_hatasi=str(hata), d=None)
    if d["tamam"]:
        current_app.config["_KURULUM_TAMAM"] = True
        return redirect(url_for("anasayfa.index"))

    if request.method == "POST":
        islem = request.form.get("islem")
        if islem == "tablolar":
            try:
                tablolari_olustur(bool(request.form.get("tasi")))
                flash("Tablolar ve başlangıç verileri oluşturuldu.", "basari")
            except ValueError:
                flash("Devam etmek için uyumsuz tabloların kenara alınmasını onaylayın.", "hata")
            except Exception as hata:
                flash(f"Tablolar oluşturulamadı: {hata}", "hata")
        elif islem == "admin" and d["tablolar_tamam"] and not d["admin_var"]:
            ad = request.form.get("ad_soyad", "").strip()
            email = request.form.get("email", "").strip().lower()
            sifre = request.form.get("sifre", "")
            if len(ad) < 3 or "@" not in email or len(sifre) < 8:
                flash("Ad soyad (en az 3 karakter), geçerli e-posta ve en az 8 karakterli şifre girin.", "hata")
            elif sifre != request.form.get("sifre_tekrar"):
                flash("Şifreler eşleşmiyor.", "hata")
            else:
                var = db.tek("SELECT id FROM kullanicilar WHERE email = %s", (email,))
                if var:
                    db.calistir("UPDATE kullanicilar SET rol = 'bas_admin', admin_durum = 'onaylandi', "
                                "ad_soyad = %s, sifre_hash = %s WHERE id = %s",
                                (ad, generate_password_hash(sifre), var["id"]))
                    yeni_id = var["id"]
                else:
                    yeni_id = db.calistir("INSERT INTO kullanicilar (ad_soyad, email, sifre_hash, rol, admin_durum, kvkk_onay) "
                                          "VALUES (%s, %s, %s, 'bas_admin', 'onaylandi', 1)",
                                          (ad, email, generate_password_hash(sifre)))
                coklu_barinak_gecisi()
                current_app.config["_KURULUM_TAMAM"] = True
                session.clear()
                session["kullanici_id"] = yeni_id
                flash("Kurulum tamamlandı! Admin paneline hoş geldiniz.", "basari")
                return redirect(url_for("admin.ozet"))
        return redirect(url_for("kurulum.index"))

    return render_template("kurulum/kurulum.html", d=d, baglanti_hatasi=None)
