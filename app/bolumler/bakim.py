"""
HAYVAN BAKIMI (ziyaretçi tarafı): BAKIM REHBERİ, KEDİ / KÖPEK / KUŞ... BAKIM SAYFALARI, IRK SAYFALARI
=====================================================================================================
Kedi, köpek gibi tür sayfalarının YAZILARI bakim_icerik.py dosyasındadır.

Bu dosyada sadece Python kodu var (adresler ve yaptıkları işler).
Sayfaların görünümü templates/ klasöründe, her sayfa ayrı bir .html dosyası.
Bu bölüme özel renk/düzen (CSS): app/static/css/bolumler/bakim.css
Hangi sayfanın hangi dosyada olduğu: proje klasöründeki HARITA.md

ADRESLER (localhost/miniyuva + adres)  ->  fonksiyon  ->  görünüm dosyası:
    /bakim/                  liste()  ->  templates/bakim/bakim_rehberi.html
    /bakim/tur/<tur>         tur()  ->  templates/bakim/tur_sayfasi.html
    /bakim/tur/<tur>/<slug>  irk()  ->  templates/bakim/irk_sayfasi.html
    /bakim/<slug>            yazi()  ->  templates/bakim/bakim_yazisi.html
"""
import os

from flask import Blueprint, abort, current_app, render_template, request

from app import db
from app.bolumler.bakim_icerik import TURLER, IRK_FARKLARI
from app.yardimcilar.sabitler import ETIKETLER


bakim_bp = Blueprint("bakim", __name__, url_prefix="/bakim")


# ======================================================================
# BAKIM REHBERİ (/bakim)
# ======================================================================


# /bakim/                      -> genel bakış: türler + tüm yazılar
# /bakim/tur/kedi              -> tür sayfası: genel bakım + ırklar + ırkların farkları + yazılar
# /bakim/tur/kedi/tekir        -> ırk sayfası (üstte fotoğraf, ayrıntılı bakım bilgisi)
# /bakim/<slug>                -> tek bakım yazısı
#
# Tür sayfalarının yazıları: bu dosyada aşağıdaki KEDI, KOPEK, KUS... sözlükleri.
# Irklar ve yazılar admin panelinden düzenlenir (aşağıdaki ADMİN kısmı).
# Irk fotoğrafı: admin panelinden yüklenir YA DA app/static/img/irklar/<slug>.jpg olarak konur.
# Tür kapak fotoğrafı (sayfanın üstündeki arka plan): app/static/img/turler/<tur>.jpg


FOTO_UZANTILARI = ("jpg", "jpeg", "png", "webp")


TR_SADE = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g", "Ü": "u", "ü": "u",
                         "Ö": "o", "ö": "o", "Ç": "c", "ç": "c", " ": "-", "_": "-"})


def dosya_adi_sadelestir(dosya):
    """'İran Kedisi.JPEG' -> 'iran-kedisi.jpeg' (Türkçe harf, boşluk ve büyük harf farkı olmasın)."""
    return dosya.translate(TR_SADE).lower()


def klasorde_foto(klasor, ad):
    """static/img/<klasor> içinde adı <ad> ile başlayan resmi bulur.
    Büyük/küçük harf ve Windows'un gizlediği çift uzantı (tekir.jpg.jpeg) sorun olmaz."""
    tam_klasor = os.path.join(current_app.static_folder, "img", klasor)
    try:
        dosyalar = sorted(os.listdir(tam_klasor))
    except OSError:
        return None
    adaylar = []
    for dosya in dosyalar:
        kucuk = dosya_adi_sadelestir(dosya)
        govde, uzanti = kucuk.split(".")[0], kucuk.rsplit(".", 1)[-1]
        if uzanti not in FOTO_UZANTILARI:
            continue
        if govde == ad:
            adaylar.insert(0, (dosya, uzanti))       # tam eşleşme önce
        elif govde.startswith(ad + "-"):
            adaylar.append((dosya, uzanti))          # aslan-bas-tavsan.jpg da aslan-bas sayılır
    if not adaylar:
        return None
    dosya, uzanti = adaylar[0]
    if not dosya.isascii():
        # Türkçe harfli adlar (İran-Kedisi.jpeg) adreste bozulabiliyor; dosya sade ada çevrilir.
        yeni_ad = f"{ad}.{uzanti}"
        try:
            os.rename(os.path.join(tam_klasor, dosya), os.path.join(tam_klasor, yeni_ad))
            dosya = yeni_ad
        except OSError:
            pass
    return f"img/{klasor}/{dosya}"


def irk_fotosu(irk):
    """Irkın fotoğrafının static içindeki yolu: önce admin yüklemesi, sonra img/irklar/<slug>.jpg. Yoksa None."""
    if irk.get("foto"):
        return irk["foto"]
    return klasorde_foto("irklar", irk["slug"])


def tur_kapagi(tur, irklar=()):
    """Tür sayfasının üstündeki arka plan fotoğrafı: img/turler/<tur>.jpg, yoksa fotoğraflı ilk ırk."""
    return klasorde_foto("turler", tur) or next((i["foto_yolu"] for i in irklar if i.get("foto_yolu")), None)


# Fotoğrafın kırpılınca hangi kısmı görünsün (admin > Irk sayfaları > Düzenle > Fotoğraf konumu).
# Seçim irklar tablosundaki foto_konum sütununda tutulur.
FOTO_KONUMLARI = {"ust": ("En üst", 0), "ust-orta": ("Üst", 25), "orta": ("Orta", 50),
                  "alt-orta": ("Alt", 70), "alt": ("En alt", 100)}


def foto_konum_yuzdesi(kod):
    """Fotoğrafın dikey konumu (%), ayar yoksa None (CSS varsayılanı kullanılır)."""
    return FOTO_KONUMLARI[kod][1] if kod in FOTO_KONUMLARI else None


def _fotolu(irklar):
    """Irk listesindeki her kayda fotoğraf yolu ve fotoğraf konumu bilgisini ekler."""
    for irk in irklar:
        irk["foto_yolu"] = irk_fotosu(irk)
        irk["foto_konum"] = foto_konum_yuzdesi(irk.get("foto_konum"))
    return irklar


@bakim_bp.app_context_processor
def _menu():
    """Sol menüdeki Bakım rehberi alt sekmeleri (Kedi, Köpek...) için tür listesini tüm şablonlara verir."""
    return {"BAKIM_TURLERI": [(kod, t["ad"]) for kod, t in TURLER.items()]}


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bakim/  [GET]
# HTML  : templates/bakim/bakim_rehberi.html
# ----------------------------------------------------------------------
@bakim_bp.route("/")
def liste():
    """Bakım rehberi ana sayfası: türlerin kartları ve tüm bakım yazıları."""
    kategori = request.args.get("kategori", "")
    if kategori in ETIKETLER["bakim_kategori"]:
        yazilar = db.hepsi("SELECT * FROM bakim_yazilari WHERE yayinda = 1 AND kategori = %s "
                           "ORDER BY olusturma DESC", (kategori,))
    else:
        kategori = ""
        yazilar = db.hepsi("SELECT * FROM bakim_yazilari WHERE yayinda = 1 ORDER BY kategori = 'genel' DESC, "
                           "olusturma DESC")
    turler = []
    for kod, t in TURLER.items():
        irklar = _fotolu(db.hepsi("SELECT * FROM irklar WHERE tur = %s AND yayinda = 1 ORDER BY sira, ad", (kod,)))
        kapak = tur_kapagi(kod, irklar)
        turler.append({"kod": kod, "ad": t["ad"], "grup": t["grup"], "aciklama": t["aciklama"], "irk_sayisi": len(irklar),
                       "kapak": kapak, "irklar": irklar[:4]})
    return render_template("bakim/bakim_rehberi.html", yazilar=yazilar, kategori=kategori, turler=turler)


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bakim/tur/<tur>  [GET]
# HTML  : templates/bakim/tur_sayfasi.html
# ----------------------------------------------------------------------
@bakim_bp.route("/tur/<tur>")
def tur(tur):
    """Tür sayfası (ör. /bakim/tur/kedi): genel bakım, ırklar, ırkların farkları tablosu, yazılar."""
    bilgi = TURLER.get(tur)
    if not bilgi:
        abort(404)
    irklar = _fotolu(db.hepsi("SELECT * FROM irklar WHERE tur = %s AND yayinda = 1 ORDER BY sira, ad", (tur,)))
    for i in irklar:
        i["tuy_bakimi"], i["dikkat"] = IRK_FARKLARI.get(i["slug"], ("-", "-"))
    yazilar = db.hepsi("SELECT * FROM bakim_yazilari WHERE yayinda = 1 AND kategori IN (%s, 'genel') "
                       "ORDER BY kategori = 'genel', olusturma DESC", (tur,))
    # Sayfanın üstündeki geniş kapak: img/tur_kapaklari/<tur>.jpg (yüz sağda, net), yoksa eski kapak
    # (bu fotoğraflar scripts/tur_kapaklari_olustur.py ile ırk fotoğraflarından hazırlanır)
    return render_template("bakim/tur_sayfasi.html", tur=tur, bilgi=bilgi, irklar=irklar, yazilar=yazilar,
                           kapak=klasorde_foto("tur_kapaklari", tur) or tur_kapagi(tur, irklar))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bakim/tur/<tur>/<slug>  [GET]
# HTML  : templates/bakim/irk_sayfasi.html
# ----------------------------------------------------------------------
@bakim_bp.route("/tur/<tur>/<slug>")
def irk(tur, slug):
    """Irk sayfası (ör. /bakim/tur/kedi/tekir): üstte fotoğraf, altta ayrıntılı bakım bilgisi."""
    bilgi = TURLER.get(tur)
    i = db.tek("SELECT * FROM irklar WHERE tur = %s AND slug = %s AND yayinda = 1", (tur, slug))
    if not bilgi or not i:
        abort(404)
    i["foto_yolu"] = irk_fotosu(i)
    i["foto_konum"] = foto_konum_yuzdesi(i.get("foto_konum"))
    i["tuy_bakimi"], i["dikkat"] = IRK_FARKLARI.get(i["slug"], ("-", "-"))
    digerleri = _fotolu(db.hepsi("SELECT * FROM irklar WHERE tur = %s AND yayinda = 1 AND id <> %s "
                                 "ORDER BY sira, ad", (tur, i["id"])))
    return render_template("bakim/irk_sayfasi.html", tur=tur, bilgi=bilgi, irk=i, digerleri=digerleri,
                           kapak=tur_kapagi(tur, digerleri))


# ----------------------------------------------------------------------
# ADRES: localhost/miniyuva/bakim/<slug>  [GET]
# HTML  : templates/bakim/bakim_yazisi.html
# ----------------------------------------------------------------------
@bakim_bp.route("/<slug>")
def yazi(slug):
    """Tek bir bakım yazısının sayfası."""
    y = db.tek("SELECT * FROM bakim_yazilari WHERE slug = %s AND yayinda = 1", (slug,))
    if not y:
        abort(404)
    benzerler = db.hepsi("SELECT baslik, slug FROM bakim_yazilari WHERE yayinda = 1 AND kategori = %s "
                         "AND id <> %s ORDER BY olusturma DESC LIMIT 4", (y["kategori"], y["id"]))
    return render_template("bakim/bakim_yazisi.html", yazi=y, benzerler=benzerler)
