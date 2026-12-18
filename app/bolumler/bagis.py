"""
BAĞIŞ (ziyaretçi tarafı): 3 ADIMDA KARTLA BAĞIŞ
===============================================
Bağış tamamen site içinde, büyük bağış sitelerindeki (AHBAP, Kızılay vb.) gibi adım adım yapılır.
GERÇEK PARA ÇEKİLMEZ: kart bilgisi sadece biçim olarak kontrol edilir ve HİÇBİR YERE kaydedilmez
(bağış kaydında sadece kartın son 4 hanesi tutulur, ör. "**** 1111").

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/bagis/ klasöründe, her adım ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/bagis.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /bagis/                            index()        ->  templates/bagis/bagis_yap.html     (1. adım: tutar)
    /bagis/odeme                       odeme()        ->  templates/bagis/odeme.html         (2. adım: kart)
    /bagis/tesekkurler/<int:bagis_id>  tesekkurler()  ->  templates/bagis/tesekkurler.html   (3. adım: sonuç)

Nasıl çalışır?
    1) TUTAR: barınak, tutar (hazır butonlar ya da "Diğer"), tek seferlik / aylık düzenli, ne için
       (mama, veteriner, barınak), ad soyad ve e-posta. Bilgiler oturuma (session) "taslak" olarak yazılır.
    2) KART: kart üzerindeki ad, kart numarası, son kullanma (AA/YY), CVC. kart_bilgisi_kontrol() biçimi
       kontrol eder (numara boş olmasın, tarih AA/YY, CVC 3-4 rakam; numara için başka kontrol yok). Kart numarası ve CVC kaydedilmez.
    3) SONUÇ: kart bilgileri doğruysa bağış 'odendi' olarak kaydedilir, teşekkür sayfası açılır,
       aylık hedef çubukları dolar, bağışçıya ve adminlere e-posta + site içi bildirim gider.
E-postalar config.py'deki SMTP ayarlarıyla (Python'un smtplib modülü) gönderilir.
"""
from datetime import date, datetime, timedelta

from flask import Blueprint, abort, flash, g, redirect, render_template, request, session, url_for

from app import db
from app.yardimcilar.bildirim import adminlere_bildir, adminlere_eposta, eposta_gonder
from app.yardimcilar.sabitler import ETIKETLER
from app.yardimcilar.sablon_araclari import para


bagis_bp = Blueprint("bagis", __name__, url_prefix="/bagis")


HAZIR_TUTARLAR = [100, 250, 500]   # 1. adımdaki hazır tutar butonları ("Diğer" ayrıca yazılır)


def ay_basi():
    """İçinde bulunulan ayın ilk günü (aylık bağış toplamını hesaplamak için)."""
    return date.today().replace(day=1)


def aylik_durum(barinak_id=None):
    """
    Her kategori için bu ayki hedef, toplanan miktar ve yüzde.
    barinak_id verilirse sadece o barınağa yapılan bağışlar toplanır (hedefler sitenin geneli içindir).
    """
    hedefler = {h["kategori"]: h for h in db.hepsi("SELECT * FROM bagis_hedefleri")}
    kosul, p = ("barinak_id = %s", [barinak_id]) if barinak_id else ("1 = 1", [])
    toplamlar = {t["kategori"]: float(t["toplam"] or 0) for t in db.hepsi(
        "SELECT kategori, SUM(tutar) AS toplam FROM bagislar "
        f"WHERE durum = 'odendi' AND olusturma >= %s AND {kosul} GROUP BY kategori", [ay_basi()] + p)}
    sonuc = []
    for kod, ad in ETIKETLER["bagis_kategori"].items():
        hedef = float(hedefler.get(kod, {}).get("aylik_hedef") or 0)
        toplanan = toplamlar.get(kod, 0.0)
        yuzde = min(100, round(toplanan * 100 / hedef)) if hedef else 0
        sonuc.append({"kod": kod, "ad": ad, "hedef": hedef, "toplanan": toplanan, "yuzde": yuzde,
                      "aciklama": hedefler.get(kod, {}).get("aciklama", "")})
    return sonuc


def bagis_alan_barinaklar():
    """Bağış sayfasında listelenen barınaklar: sitede AKTİF olan tüm barınaklar."""
    return db.hepsi("SELECT * FROM barinaklar WHERE durum = 'aktif' ORDER BY ad")


def tarih_araligi(args):
    """?baslangic=2026-01-01&bitis=2026-01-31 -> (datetime, datetime) ya da None"""
    try:
        bas = datetime.strptime(args.get("baslangic", ""), "%Y-%m-%d")
    except ValueError:
        bas = None
    try:
        bit = datetime.strptime(args.get("bitis", ""), "%Y-%m-%d") + timedelta(days=1)
    except ValueError:
        bit = None
    return bas, bit


def _taslak():
    """1. adımda doldurulan bağış bilgileri (oturumda). Yoksa None."""
    return session.get("bagis_taslak")


def _taslak_ayrintilari(taslak):
    """Taslaktaki barınak ve ihtiyacı veritabanından okur (adım sayfalarında özet için)."""
    barinak = db.tek("SELECT * FROM barinaklar WHERE id = %s AND durum = 'aktif'", (taslak["barinak_id"],))
    ihtiyac = db.tek("SELECT * FROM ihtiyaclar WHERE id = %s", (taslak["ihtiyac_id"],)) if taslak.get("ihtiyac_id") else None
    return barinak, ihtiyac


# ======================================================================
# 1. ADIM: TUTAR VE BİLGİLER (/bagis)
# ======================================================================

# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bagis/?barinak=<id>&kategori=<kod>&ihtiyac=<id>  [GET, POST]
# HTML  : templates/bagis/bagis_yap.html
# ----------------------------------------------------------------------
@bagis_bp.route("/", methods=["GET", "POST"])
def index():
    """
    GET : barınak seçimi + tutar + tek seferlik/aylık + ne için + ad, e-posta
    POST: bilgileri kontrol eder, oturuma yazar ve 2. adıma (kart) geçer
    """
    barinaklar = bagis_alan_barinaklar()
    f = request.form
    taslak = _taslak() or {}

    # Seçili barınak: formdan (POST), adres çubuğundan (?barinak=3) ya da önceki taslaktan gelir.
    secilen_id = (f.get("barinak_id") if request.method == "POST" else request.args.get("barinak")) \
        or str(taslak.get("barinak_id") or "")

    # "Acil ihtiyaçlar" listesinden gelindiyse (?ihtiyac=5): barınak ve kategori o ihtiyaca göre seçilir
    ihtiyac_no = (f.get("ihtiyac_id") if request.method == "POST" else request.args.get("ihtiyac")) or ""
    secili_ihtiyac = None
    if ihtiyac_no.isdigit():
        secili_ihtiyac = db.tek("SELECT * FROM ihtiyaclar WHERE id = %s AND aktif = 1", (int(ihtiyac_no),))
        if secili_ihtiyac and request.method == "GET":
            secilen_id = str(secili_ihtiyac["barinak_id"])

    barinak = next((b for b in barinaklar if str(b["id"]) == secilen_id), None)
    if not barinak and len(barinaklar) == 1:
        barinak = barinaklar[0]
    if secili_ihtiyac and (not barinak or secili_ihtiyac["barinak_id"] != barinak["id"]):
        secili_ihtiyac = None

    if request.method == "POST":
        ad = f.get("ad", "").strip()[:100]
        email = f.get("email", "").strip().lower()[:150]
        kategori = f.get("kategori", "")
        siklik = f.get("siklik", "tek")
        try:
            # Kutuya yazılan tutar varsa o, yoksa hazır tutarlardan seçilen geçerlidir
            tutar = round(float((f.get("diger_tutar", "").strip() or f.get("tutar", "")).replace(",", ".")), 2)
        except ValueError:
            tutar = 0

        hatalar = []
        if not barinak:
            hatalar.append("Bağış yapacağınız barınağı seçin.")
        if not 10 <= tutar <= 1000000:
            hatalar.append("Bağış tutarını seçin ya da yazın (10 ₺ - 1.000.000 ₺).")
        if siklik not in ("tek", "aylik"):
            hatalar.append("Tek seferlik ya da aylık düzenli bağışı seçin.")
        if kategori not in ETIKETLER["bagis_kategori"]:
            hatalar.append("Bağışınızın ne için olduğunu seçin.")
        if len(ad) < 3:
            hatalar.append("Adınızı ve soyadınızı yazın.")
        if "@" not in email or "." not in email.split("@")[-1]:
            hatalar.append("Geçerli bir e-posta adresi yazın (bağış makbuzu gönderilecek).")

        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            session["bagis_taslak"] = {
                "barinak_id": barinak["id"], "ihtiyac_id": secili_ihtiyac["id"] if secili_ihtiyac else None,
                "tutar": tutar, "siklik": siklik, "kategori": kategori, "ad": ad, "email": email,
                "mesaj": f.get("mesaj", "").strip()[:255], "anonim": 1 if f.get("anonim") else 0,
                # formu tekrar açınca seçili görünmesi için
                "tutar_secimi": f.get("tutar", ""), "diger_tutar": f.get("diger_tutar", "").strip(),
            }
            return redirect(url_for("bagis.odeme", _anchor="adimlar"))

    # Formun ilk hali: önceki taslak, yoksa giriş yapan üyenin bilgileri
    if request.method == "POST":
        form = f
    else:
        form = {"kategori": request.args.get("kategori", ""), "siklik": "tek", "tutar": "250"}
        if g.kullanici:
            form.update(ad=g.kullanici["ad_soyad"], email=g.kullanici["email"])
        if taslak:
            form.update(kategori=taslak["kategori"], siklik=taslak["siklik"], tutar=taslak["tutar_secimi"],
                        diger_tutar=taslak["diger_tutar"], ad=taslak["ad"], email=taslak["email"],
                        mesaj=taslak["mesaj"], anonim=taslak["anonim"])
        if secili_ihtiyac:
            form["kategori"] = secili_ihtiyac["kategori"]

    kosul, p = ("i.barinak_id = %s", [barinak["id"]]) if barinak else ("br.durum = 'aktif'", [])
    ihtiyaclar = db.hepsi(
        "SELECT i.*, br.ad AS barinak_adi FROM ihtiyaclar i JOIN barinaklar br ON br.id = i.barinak_id "
        f"WHERE i.aktif = 1 AND br.durum = 'aktif' AND {kosul} "
        "ORDER BY CASE i.oncelik WHEN 'yuksek' THEN 1 WHEN 'orta' THEN 2 ELSE 3 END, i.id DESC LIMIT 12", p)
    son_bagislar = db.hepsi(
        "SELECT b.ad, b.anonim, b.kategori, b.mesaj, br.ad AS barinak_adi FROM bagislar b "
        "LEFT JOIN barinaklar br ON br.id = b.barinak_id WHERE b.durum = 'odendi' ORDER BY b.id DESC LIMIT 6")
    return render_template("bagis/bagis_yap.html", barinaklar=barinaklar, barinak=barinak, durumlar=aylik_durum(),
                           secili_ihtiyac=secili_ihtiyac, ihtiyaclar=ihtiyaclar, son_bagislar=son_bagislar,
                           tutarlar=HAZIR_TUTARLAR, form=form)


# ======================================================================
# 2. ADIM: KART BİLGİLERİ (/bagis/odeme)
# ======================================================================

def kart_bilgisi_kontrol(f):
    """
    Kart formunu kontrol eder. Döndürür: (hata_listesi, kartın son 4 hanesi).
    Kart numarası ve CVC HİÇBİR YERE kaydedilmez; sadece son 4 hane bağış kaydında gösterilir.
    """
    hatalar = []
    isim = f.get("kart_isim", "").strip()
    numara = "".join(c for c in f.get("kart_no", "") if c.isdigit())
    skt = f.get("kart_skt", "").replace(" ", "")
    cvc = f.get("kart_cvc", "").strip()

    if len(isim) < 3:
        hatalar.append("Kart üzerindeki adı yazın.")
    # Kart numarası için sadece boş olmaması istenir; herhangi bir numara kabul edilir (gerçek para çekilmez)
    if not numara:
        hatalar.append("Kart numarasını yazın.")
    try:
        ay, yil = skt.split("/")
        ay, yil = int(ay), 2000 + int(yil)
        if not 1 <= ay <= 12:
            raise ValueError
        bugun = date.today()
        if (yil, ay) < (bugun.year, bugun.month):
            hatalar.append("Kartın son kullanma tarihi geçmiş.")
    except ValueError:
        hatalar.append("Son kullanma tarihini AA/YY biçiminde yazın (ör. 12/30).")
    if not (cvc.isdigit() and len(cvc) in (3, 4)):
        hatalar.append("Kartın arkasındaki 3 haneli güvenlik kodunu (CVC) yazın.")
    return hatalar, numara[-4:]


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bagis/odeme  [GET, POST]
# HTML  : templates/bagis/odeme.html
# ----------------------------------------------------------------------
@bagis_bp.route("/odeme", methods=["GET", "POST"])
def odeme():
    """GET: kart formu + bağış özeti.  POST: kartı kontrol eder, bağışı kaydeder, sonuç sayfasına geçer."""
    taslak = _taslak()
    if not taslak:
        return redirect(url_for("bagis.index"))
    barinak, ihtiyac = _taslak_ayrintilari(taslak)
    if not barinak:
        session.pop("bagis_taslak", None)
        return redirect(url_for("bagis.index"))

    kart_isim = ""
    if request.method == "POST":
        hatalar, son4 = kart_bilgisi_kontrol(request.form)
        kart_isim = request.form.get("kart_isim", "").strip()[:60]
        if hatalar:
            for h in hatalar:
                flash(h, "hata")
        else:
            # Kart doğru: bağış hemen kaydedilir ve sonuç sayfası açılır (gerçek para çekilmez)
            bagis_id = _bagisi_kaydet(taslak, barinak, ihtiyac, son4)
            session.pop("bagis_taslak", None)
            return redirect(url_for("bagis.tesekkurler", bagis_id=bagis_id, _anchor="adimlar"))
    return render_template("bagis/odeme.html", taslak=taslak, barinak=barinak, ihtiyac=ihtiyac, kart_isim=kart_isim)


def _bagisi_kaydet(taslak, barinak, ihtiyac, son4):
    """Kartı kontrol edilen bağışı 'odendi' olarak kaydeder, e-postaları gönderir, bağış numarasını döndürür."""
    bagis_id = db.calistir(
        "INSERT INTO bagislar (kullanici_id, barinak_id, ihtiyac_id, kategori, tutar, siklik, ad, email, anonim, mesaj, "
        "durum, odeme_yontemi, odeme_ref, onay_tarihi) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'odendi', 'kart', %s, %s)",
        (g.kullanici["id"] if g.kullanici else None, barinak["id"], ihtiyac["id"] if ihtiyac else None,
         taslak["kategori"], taslak["tutar"], taslak["siklik"], taslak["ad"], taslak["email"], taslak["anonim"],
         taslak["mesaj"] or None, f"**** {son4}", datetime.now()))
    session["bagislarim"] = (session.get("bagislarim", []) + [bagis_id])[-20:]
    _bildirim_epostalari(bagis_id)
    return bagis_id


def _bildirim_epostalari(bagis_id):
    """Yeni bağıştan sonra bağışçıya teşekkür, adminlere ve barınağa e-posta + site içi bildirim gönderir."""
    b = db.tek("SELECT b.*, br.ad AS barinak_adi, br.email AS barinak_email, i.baslik AS ihtiyac_baslik "
               "FROM bagislar b JOIN barinaklar br ON br.id = b.barinak_id "
               "LEFT JOIN ihtiyaclar i ON i.id = b.ihtiyac_id WHERE b.id = %s", (bagis_id,))
    kategori = ETIKETLER["bagis_kategori"][b["kategori"]]
    siklik = "Aylık düzenli" if b["siklik"] == "aylik" else "Tek seferlik"
    ozet = (f"Barınak      : {b['barinak_adi']}\n"
            f"Tutar        : {para(b['tutar'])} ({siklik})\n"
            f"Alan         : {kategori}\n"
            + (f"İhtiyaç      : {b['ihtiyac_baslik']}\n" if b["ihtiyac_baslik"] else "") +
            f"Bağışçı      : {b['ad']} ({b['email']})\n"
            f"Kart         : {b['odeme_ref']}\n"
            f"Bağış no     : MY-B{b['id']:05d}")

    eposta_gonder(b["email"], "Bağışınız alındı - teşekkürler!",
                  f"Merhaba {b['ad']},\n\n{b['barinak_adi']} için yaptığınız bağış başarıyla alındı. "
                  f"Desteğiniz için çok teşekkür ederiz!\n\n{ozet}\n\nMini Yuva")
    metin = f"{b['barinak_adi']} için yeni bir bağış yapıldı.\n\n{ozet}"
    adminlere_eposta(f"Yeni Bağış: {para(b['tutar'])} ({b['barinak_adi']})", metin, b["barinak_id"])
    adminlere_bildir(f"Yeni bağış: {para(b['tutar'])} - {b['barinak_adi']}",
                     url_for("admin_bagis.liste"), b["barinak_id"])
    if b["barinak_email"]:
        eposta_gonder(b["barinak_email"], f"Yeni Bağış: {para(b['tutar'])}", metin)


# ======================================================================
# 3. ADIM: SONUÇ (/bagis/tesekkurler/<id>)
# ======================================================================

def _benim_bagisim(bagis_id):
    """Bağış sadece onu yapan tarayıcı oturumunda görülebilir."""
    if bagis_id not in session.get("bagislarim", []):
        abort(404)
    bagis = db.tek("SELECT b.*, br.ad AS barinak_adi FROM bagislar b LEFT JOIN barinaklar br ON br.id = b.barinak_id "
                   "WHERE b.id = %s", (bagis_id,))
    if not bagis:
        abort(404)
    return bagis


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bagis/tesekkurler/<int:bagis_id>  [GET]
# HTML  : templates/bagis/tesekkurler.html
# ----------------------------------------------------------------------
@bagis_bp.route("/tesekkurler/<int:bagis_id>")
def tesekkurler(bagis_id):
    """Bağış tamamlandıktan sonra açılan sonuç sayfası (bağış no + o kategorinin aylık hedef çubuğu)."""
    bagis = _benim_bagisim(bagis_id)
    hedef = next((d for d in aylik_durum() if d["kod"] == bagis["kategori"]), None)
    return render_template("bagis/tesekkurler.html", bagis=bagis, hedef=hedef)
